#!/usr/bin/env python3
"""Summarize Android performance CSV data and evaluate quality thresholds."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from pathlib import Path


METRICS = {
    "pss_mb": "PSS memory (MB)",
    "cpu_percent": "CPU (%)",
    "jank_percent": "Jank (%)",
    "temperature_c": "Temperature (°C)",
}


def percentile(values: list[float], percent: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("cannot calculate percentile for an empty sequence")
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * percent / 100.0
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


def load_values(path: Path) -> tuple[int, dict[str, list[float]], int]:
    values = {name: [] for name in METRICS}
    sample_count = 0
    error_count = 0
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            sample_count += 1
            if row.get("errors", "").strip():
                error_count += 1
            for name in METRICS:
                raw = row.get(name, "").strip()
                if raw:
                    values[name].append(float(raw))
    if sample_count == 0:
        raise ValueError("input CSV has no data rows")
    return sample_count, values, error_count


def summarize(values: dict[str, list[float]]) -> dict[str, dict[str, float | int]]:
    result: dict[str, dict[str, float | int]] = {}
    for name, rows in values.items():
        if rows:
            result[name] = {
                "count": len(rows),
                "first": round(rows[0], 2),
                "last": round(rows[-1], 2),
                "delta": round(rows[-1] - rows[0], 2),
                "average": round(statistics.fmean(rows), 2),
                "maximum": round(max(rows), 2),
                "p95": round(percentile(rows, 95), 2),
            }
        else:
            result[name] = {"count": 0}
    return result


def build_verdict(summary: dict[str, dict[str, float | int]], thresholds: dict[str, float]) -> list[dict[str, object]]:
    checks = [
        ("pss_mb", "p95", thresholds["pss_mb"]),
        ("cpu_percent", "p95", thresholds["cpu_percent"]),
        ("jank_percent", "maximum", thresholds["jank_percent"]),
        ("temperature_c", "maximum", thresholds["temperature_c"]),
    ]
    verdicts = []
    for metric, statistic, limit in checks:
        observed = summary[metric].get(statistic)
        passed = observed is not None and float(observed) <= limit
        verdicts.append(
            {
                "metric": metric,
                "statistic": statistic,
                "observed": observed,
                "limit": limit,
                "status": "PASS" if passed else "FAIL",
            }
        )
    return verdicts


def markdown_report(source: Path, sample_count: int, error_count: int, summary, verdicts) -> str:
    lines = [
        "# Android 性能测试摘要",
        "",
        f"- 数据源：`{source.name}`",
        f"- 样本数：{sample_count}",
        f"- 含采集错误的样本：{error_count}",
        f"- 综合结论：**{'PASS' if all(v['status'] == 'PASS' for v in verdicts) else 'FAIL'}**",
        "",
        "## 指标统计",
        "",
        "| 指标 | 有效样本 | Average | Maximum | P95 | 首末变化 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for metric, label in METRICS.items():
        data = summary[metric]
        lines.append(
            f"| {label} | {data.get('count', 0)} | {data.get('average', '-')} | "
            f"{data.get('maximum', '-')} | {data.get('p95', '-')} | {data.get('delta', '-')} |"
        )
    lines.extend(["", "## 阈值判定", "", "| 指标 | 统计口径 | 观测值 | 阈值 | 结果 |", "|---|---|---:|---:|---|"])
    for row in verdicts:
        lines.append(
            f"| {METRICS[row['metric']]} | {row['statistic']} | {row['observed']} | "
            f"≤ {row['limit']} | {row['status']} |"
        )
    pss = summary["pss_mb"]
    temperature = summary["temperature_c"]
    lines.extend(
        [
            "",
            "## 趋势观察",
            "",
            f"- PSS 从 {pss.get('first', '-')} MB 变化至 {pss.get('last', '-')} MB，样本窗口内增量 {pss.get('delta', '-')} MB。持续上涨需要扩大到 30–120 分钟并结合 GC/场景循环确认，不能仅凭短样本判定内存泄漏。",
            f"- 温度从 {temperature.get('first', '-')} °C 变化至 {temperature.get('last', '-')} °C，样本窗口内增量 {temperature.get('delta', '-')} °C。真实测试需同时记录环境温度、电量、充电状态和是否触发降频。",
        ]
    )
    lines.extend(
        [
            "",
            "> 阈值为作品集示例基线。真实项目应按机型档位、场景和版本基线分层，并结合 Perfetto、功耗与服务端指标定位。",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze Android performance samples")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output-report", type=Path)
    parser.add_argument("--output-json", type=Path)
    parser.add_argument("--max-pss-p95", type=float, default=800.0)
    parser.add_argument("--max-cpu-p95", type=float, default=65.0)
    parser.add_argument("--max-jank", type=float, default=8.0)
    parser.add_argument("--max-temperature", type=float, default=45.0)
    parser.add_argument("--fail-on-threshold", action="store_true")
    args = parser.parse_args()

    sample_count, values, error_count = load_values(args.input)
    summary = summarize(values)
    thresholds = {
        "pss_mb": args.max_pss_p95,
        "cpu_percent": args.max_cpu_p95,
        "jank_percent": args.max_jank,
        "temperature_c": args.max_temperature,
    }
    verdicts = build_verdict(summary, thresholds)
    passed = all(row["status"] == "PASS" for row in verdicts)
    payload = {
        "source": str(args.input),
        "samples": sample_count,
        "samples_with_errors": error_count,
        "metrics": summary,
        "checks": verdicts,
        "overall": "PASS" if passed else "FAIL",
    }
    report = markdown_report(args.input, sample_count, error_count, summary, verdicts)
    print(report)

    if args.output_report:
        args.output_report.parent.mkdir(parents=True, exist_ok=True)
        args.output_report.write_text(report, encoding="utf-8")
    if args.output_json:
        args.output_json.parent.mkdir(parents=True, exist_ok=True)
        args.output_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.fail_on_threshold and not passed:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
