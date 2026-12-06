# Android 性能采集【真实工具链】与门禁 Demo【合成数据演练】

该 Demo 使用 Python 标准库调用 `adb dumpsys`，采集 PSS、进程 CPU、累计帧/卡顿帧和电池温度，并生成 Average / Maximum / P95 统计与阈值结论。

## 采集

连接 Android 测试机并开启 USB 调试：

```bash
python adb_perf_collector.py \
  --package com.example.game \
  --duration 300 \
  --interval 5 \
  --reset-gfx \
  --output results/perf_samples.csv
```

不同 Android 版本和 ROM 的 `dumpsys` 字段可能缺失，采集器会把异常写入 `errors` 列，不会用 0 掩盖缺失数据。

## 分析与质量门禁

```bash
python analyze_perf.py results/perf_samples.csv \
  --output-report results/performance-report.md \
  --output-json results/performance-summary.json \
  --max-pss-p95 800 \
  --max-cpu-p95 65 \
  --max-jank 8 \
  --max-temperature 45 \
  --fail-on-threshold
```

`sample-data/synthetic_perf_samples.csv` 是明确标注的合成数据，只用于展示分析器和 CI 门禁，不代表官方客户端实测指标。真实项目应按低/中/高端机、冷启动/主城/关卡/衣柜等场景建立独立基线。

仓库同时保留由该合成数据生成的 [`sample-results/performance-report.md`](sample-results/performance-report.md) 与 JSON 摘要，便于面试官直接检查 P95、阈值和趋势结论。报告中的内存上涨和升温只代表合成样例，不能据此判断真实客户端存在泄漏或发热问题。
