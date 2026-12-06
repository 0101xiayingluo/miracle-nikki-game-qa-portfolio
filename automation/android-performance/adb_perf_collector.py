#!/usr/bin/env python3
"""Collect lightweight Android performance samples through adb/dumpsys."""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import re
import subprocess
import time
from pathlib import Path
from typing import Iterable


FIELDS = [
    "timestamp",
    "elapsed_s",
    "pss_mb",
    "cpu_percent",
    "total_frames",
    "janky_frames",
    "jank_percent",
    "temperature_c",
    "errors",
]


class AdbClient:
    def __init__(self, adb: str = "adb", serial: str | None = None) -> None:
        self.prefix = [adb]
        if serial:
            self.prefix.extend(["-s", serial])

    def run(self, *args: str, timeout: float = 15.0) -> str:
        result = subprocess.run(
            [*self.prefix, *args],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip() or f"adb exited {result.returncode}"
            raise RuntimeError(message)
        return result.stdout


def first_number(patterns: Iterable[str], text: str) -> float | None:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
        if match:
            return float(match.group(1).replace(",", ""))
    return None


def parse_pss_mb(text: str) -> float | None:
    value_kb = first_number(
        [r"^\s*TOTAL\s+(\d[\d,]*)\s+", r"TOTAL PSS:\s*(\d[\d,]*)"],
        text,
    )
    return round(value_kb / 1024.0, 2) if value_kb is not None else None


def parse_cpu_percent(text: str, package: str) -> float | None:
    for line in text.splitlines():
        if package in line:
            value = first_number([r"^\s*([\d.]+)%"], line)
            if value is not None:
                return round(value, 2)
    return None


def parse_gfx(text: str) -> tuple[int | None, int | None, float | None]:
    total = first_number([r"Total frames rendered:\s*(\d+)", r"Total frames:\s*(\d+)"], text)
    janky = first_number([r"Janky frames:\s*(\d+)"], text)
    if total is None or janky is None:
        return None, None, None
    percent = round(janky * 100.0 / total, 2) if total else 0.0
    return int(total), int(janky), percent


def parse_temperature_c(text: str) -> float | None:
    value = first_number([r"^\s*temperature:\s*(-?\d+)"], text)
    return round(value / 10.0, 1) if value is not None else None


def safe_metric(name: str, operation, errors: list[str]):
    try:
        return operation()
    except (RuntimeError, subprocess.TimeoutExpired, ValueError) as exc:
        errors.append(f"{name}:{exc}")
        return None


def collect_sample(adb: AdbClient, package: str, started: float) -> dict[str, object]:
    errors: list[str] = []
    meminfo = safe_metric("meminfo", lambda: adb.run("shell", "dumpsys", "meminfo", package), errors)
    cpuinfo = safe_metric("cpuinfo", lambda: adb.run("shell", "dumpsys", "cpuinfo"), errors)
    gfxinfo = safe_metric("gfxinfo", lambda: adb.run("shell", "dumpsys", "gfxinfo", package), errors)
    battery = safe_metric("battery", lambda: adb.run("shell", "dumpsys", "battery"), errors)

    total_frames, janky_frames, jank_percent = parse_gfx(gfxinfo or "")
    return {
        "timestamp": dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds"),
        "elapsed_s": round(time.monotonic() - started, 2),
        "pss_mb": parse_pss_mb(meminfo or ""),
        "cpu_percent": parse_cpu_percent(cpuinfo or "", package),
        "total_frames": total_frames,
        "janky_frames": janky_frames,
        "jank_percent": jank_percent,
        "temperature_c": parse_temperature_c(battery or ""),
        "errors": " | ".join(errors),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect PSS, CPU, gfx/jank and battery temperature through adb")
    parser.add_argument("--package", required=True, help="Android application package name")
    parser.add_argument("--duration", type=float, default=60.0, help="Collection duration in seconds")
    parser.add_argument("--interval", type=float, default=5.0, help="Sampling interval in seconds")
    parser.add_argument("--output", type=Path, default=Path("perf_samples.csv"))
    parser.add_argument("--serial", help="adb device serial")
    parser.add_argument("--adb", default="adb", help="adb executable path")
    parser.add_argument("--reset-gfx", action="store_true", help="reset gfx counters before collection")
    args = parser.parse_args()

    if args.duration <= 0 or args.interval <= 0:
        parser.error("duration and interval must be positive")

    adb = AdbClient(args.adb, args.serial)
    adb.run("get-state")
    if not adb.run("shell", "pm", "path", args.package).strip():
        raise SystemExit(f"package not found: {args.package}")
    if args.reset_gfx:
        adb.run("shell", "dumpsys", "gfxinfo", args.package, "reset")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    next_sample = started
    count = 0
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        while time.monotonic() - started <= args.duration:
            now = time.monotonic()
            if now < next_sample:
                time.sleep(min(next_sample - now, 0.25))
                continue
            row = collect_sample(adb, args.package, started)
            writer.writerow(row)
            handle.flush()
            count += 1
            print(
                f"[{count:03d}] elapsed={row['elapsed_s']}s "
                f"PSS={row['pss_mb']}MB CPU={row['cpu_percent']}% "
                f"jank={row['jank_percent']}% temp={row['temperature_c']}C"
            )
            next_sample += args.interval

    print(f"saved {count} samples to {args.output}")


if __name__ == "__main__":
    main()
