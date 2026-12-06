#!/usr/bin/env python3
"""Run a dependency-free concurrent smoke load against the local mock API."""

from __future__ import annotations

import argparse
from http.client import HTTPException
import json
import math
import random
import statistics
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from mock_server import create_server


@dataclass(frozen=True)
class RequestResult:
    name: str
    elapsed_ms: float
    status_code: int
    passed: bool
    error: str = ""


def percentile(values: list[float], percent: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * percent / 100.0
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def request_json(
    base_url: str,
    method: str,
    path: str,
    *,
    payload: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 5.0,
    retries: int = 2,
) -> tuple[int, dict[str, Any], float, str]:
    request_headers = {"Accept": "application/json", **(headers or {})}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    request = Request(f"{base_url}{path}", data=body, headers=request_headers, method=method)
    started = time.perf_counter()
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
                return response.status, json.loads(raw), (time.perf_counter() - started) * 1000, ""
        except HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = {"raw": raw}
            return exc.code, data, (time.perf_counter() - started) * 1000, f"HTTP {exc.code}"
        except (URLError, OSError, HTTPException, json.JSONDecodeError) as exc:
            if attempt == retries:
                return 0, {}, (time.perf_counter() - started) * 1000, str(exc)
            time.sleep(0.05 * (attempt + 1))
    raise AssertionError("unreachable")


def execute_worker(worker_id: int, iterations: int, seed: int, base_url: str) -> list[RequestResult]:
    rng = random.Random(seed + worker_id)
    results: list[RequestResult] = []
    status, login, elapsed, error = request_json(
        base_url,
        "POST",
        "/api/v1/login",
        payload={"username": f"qa-user-{worker_id}", "password": "demo"},
    )
    login_passed = status == 200 and isinstance(login.get("token"), str)
    results.append(RequestResult("POST /login", elapsed, status, login_passed, error or ("contract mismatch" if not login_passed else "")))
    if not login_passed:
        return results

    headers = {"Authorization": f"Bearer {login['token']}"}
    weighted_operations = ["wallet"] * 5 + ["settle"] * 3 + ["reward"] * 2
    for iteration in range(iterations):
        operation = rng.choice(weighted_operations)
        if operation == "wallet":
            status, data, elapsed, error = request_json(base_url, "GET", "/api/v1/wallet", headers=headers)
            passed = status == 200 and all(isinstance(data.get(key), int) for key in ("stamina", "coins"))
            results.append(RequestResult("GET /wallet", elapsed, status, passed, error or ("contract mismatch" if not passed else "")))
            continue

        if operation == "settle":
            request_id = f"settle-{worker_id}-{iteration}-{uuid.uuid4()}"
            payload = {"requestId": request_id, "staminaCost": 1, "coinReward": 2}
            status, first, elapsed, error = request_json(base_url, "POST", "/api/v1/levels/settle", payload=payload, headers=headers)
            passed = status == 200 and first.get("duplicate") is False
            results.append(RequestResult("POST /levels/settle", elapsed, status, passed, error or ("first settlement failed" if not passed else "")))
            status, duplicate, elapsed, error = request_json(base_url, "POST", "/api/v1/levels/settle", payload=payload, headers=headers)
            passed = status == 200 and duplicate.get("duplicate") is True and duplicate.get("coins") == first.get("coins")
            results.append(RequestResult("POST /levels/settle duplicate", elapsed, status, passed, error or ("idempotency mismatch" if not passed else "")))
            continue

        reward_id = f"reward-{worker_id}-{iteration}-{uuid.uuid4()}"
        payload = {"requestId": f"claim-{uuid.uuid4()}", "rewardId": reward_id, "itemId": "diamond", "amount": 1}
        status, first, elapsed, error = request_json(base_url, "POST", "/api/v1/rewards/claim", payload=payload, headers=headers)
        passed = status == 200 and first.get("status") == "claimed" and first.get("duplicate") is False
        results.append(RequestResult("POST /rewards/claim", elapsed, status, passed, error or ("first reward claim failed" if not passed else "")))
        payload["requestId"] = f"claim-{uuid.uuid4()}"
        status, duplicate, elapsed, error = request_json(base_url, "POST", "/api/v1/rewards/claim", payload=payload, headers=headers)
        passed = status == 200 and duplicate.get("status") == "already_claimed" and duplicate.get("duplicate") is True
        results.append(RequestResult("POST /rewards/claim duplicate", elapsed, status, passed, error or ("reward deduplication mismatch" if not passed else "")))
    return results


def summarize(results: list[RequestResult], duration_s: float, concurrency: int, iterations: int) -> dict[str, Any]:
    grouped: dict[str, list[RequestResult]] = {}
    for result in results:
        grouped.setdefault(result.name, []).append(result)

    def stats(rows: list[RequestResult]) -> dict[str, Any]:
        latencies = [row.elapsed_ms for row in rows]
        failures = sum(not row.passed for row in rows)
        return {
            "requests": len(rows),
            "failures": failures,
            "failure_rate": round(failures / len(rows) * 100, 3) if rows else 0.0,
            "average_ms": round(statistics.fmean(latencies), 2) if latencies else 0.0,
            "p50_ms": round(percentile(latencies, 50), 2),
            "p95_ms": round(percentile(latencies, 95), 2),
            "p99_ms": round(percentile(latencies, 99), 2),
            "maximum_ms": round(max(latencies), 2) if latencies else 0.0,
        }

    total = stats(results)
    total.update(
        {
            "duration_s": round(duration_s, 3),
            "throughput_rps": round(len(results) / duration_s, 2) if duration_s else 0.0,
            "concurrency": concurrency,
            "iterations_per_worker": iterations,
            "overall": "PASS" if total["failures"] == 0 else "FAIL",
        }
    )
    return {
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "scope": "Local in-memory mock API only; no real game service was contacted.",
        "total": total,
        "endpoints": {name: stats(rows) for name, rows in sorted(grouped.items())},
        "failure_samples": [
            {"name": row.name, "status_code": row.status_code, "error": row.error}
            for row in results
            if not row.passed
        ][:20],
    }


def markdown_report(summary: dict[str, Any]) -> str:
    total = summary["total"]
    lines = [
        "# 本地 Mock API 并发压测摘要",
        "",
        "> 本报告由仓库内 `run_smoke_load.py` 实际运行生成，仅针对本地内存 Mock 服务，不代表《奇迹暖暖》官方接口容量或线上性能。",
        "",
        "## 总体结果",
        "",
        f"- 并发工作线程：{total['concurrency']}",
        f"- 每线程业务迭代：{total['iterations_per_worker']}",
        f"- HTTP 请求总数：{total['requests']}",
        f"- 测试耗时：{total['duration_s']} s",
        f"- 吞吐：{total['throughput_rps']} req/s",
        f"- 平均响应：{total['average_ms']} ms",
        f"- P95 / P99：{total['p95_ms']} / {total['p99_ms']} ms",
        f"- 最大响应：{total['maximum_ms']} ms",
        f"- 错误率：{total['failure_rate']}%",
        f"- 契约与幂等断言：**{total['overall']}**",
        "",
        "## 接口明细",
        "",
        "| 请求 | 数量 | 失败 | 错误率 | Avg(ms) | P95(ms) | P99(ms) | Max(ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in summary["endpoints"].items():
        lines.append(
            f"| `{name}` | {row['requests']} | {row['failures']} | {row['failure_rate']}% | "
            f"{row['average_ms']} | {row['p95_ms']} | {row['p99_ms']} | {row['maximum_ms']} |"
        )
    lines.extend(
        [
            "",
            "## 结论与边界",
            "",
            "- 本次运行同时校验关卡结算 `requestId` 幂等和奖励 `rewardId` 业务去重；重复请求不得产生第二次资产变化。",
            "- 结果适合证明压测脚本、指标采集和断言闭环可运行，不适合推导真实服务端容量。",
            "- 正式项目还需接入服务端 CPU、内存、线程池、连接池、数据库、缓存命中率和错误码分布，并进行阶梯加压与容量拐点分析。",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local concurrent smoke load test")
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--iterations", type=int, default=40)
    parser.add_argument("--seed", type=int, default=202604)
    parser.add_argument("--output-json", type=Path)
    parser.add_argument("--output-report", type=Path)
    parser.add_argument("--fail-on-error", action="store_true")
    args = parser.parse_args()
    if args.concurrency <= 0 or args.iterations <= 0:
        parser.error("concurrency and iterations must be positive")

    server = create_server(port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_address[1]}"
    started = time.perf_counter()
    try:
        with ThreadPoolExecutor(max_workers=args.concurrency) as executor:
            batches = executor.map(
                lambda worker_id: execute_worker(worker_id, args.iterations, args.seed, base_url),
                range(args.concurrency),
            )
            results = [result for batch in batches for result in batch]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    summary = summarize(results, time.perf_counter() - started, args.concurrency, args.iterations)
    report = markdown_report(summary)
    print(report)
    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.output_report:
        args.output_report.parent.mkdir(parents=True, exist_ok=True)
        args.output_report.write_text(report, encoding="utf-8")
    if args.fail_on_error and summary["total"]["overall"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
