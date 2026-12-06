# 环境矩阵、依赖与运行手册

## 环境声明

原始个人实践确认覆盖 Android/iOS 双端，但没有保留完整实机型号清单。为避免虚构，以下设备表是作品集中的**目标覆盖矩阵**，用于说明如何分层选机；投递前应把“可用方式”替换为自己的真实设备或云真机资源。

## 客户端目标覆盖矩阵

| 平台 | 代表设备 | 系统范围 | 档位/特征 | 主要风险 | 可用方式 |
|---|---|---|---|---|---|
| Android | Redmi Note 11 或同档 | Android 11–13 | 4 GB、低/中端 GPU | 内存压力、资源加载、掉帧 | 目标矩阵，按真实资源替换 |
| Android | Xiaomi 13 或同档 | Android 13–15 | 主流高刷、8 GB | 高刷适配、生命周期、ROM 权限 | 目标矩阵，按真实资源替换 |
| Android | Pixel 8 或同档 | Android 14–15 | 原生系统、挖孔屏 | 新系统行为、安全区、后台限制 | 目标矩阵，按真实资源替换 |
| Android | 折叠屏/平板代表机 | Android 13–15 | 宽高比变化、多窗口 | 布局裁切、点击偏移、恢复 | 扩展项 |
| iOS | iPhone SE（第二代）或同档 | iOS 16–17 | 小屏、较低性能 | 安全区、字号、资源压力 | 目标矩阵，按真实资源替换 |
| iOS | iPhone 13 或同档 | iOS 17–18 | 主流刘海屏 | 主流程、支付中断、通知 | 目标矩阵，按真实资源替换 |
| iOS | iPhone 15 Pro 或同档 | iOS 17–18 | 灵动岛、高性能 | 安全区、高帧率、温升 | 目标矩阵，按真实资源替换 |

### 设备选择原则

- 至少覆盖低、中、高三个性能档位，而不是只看系统版本；
- 同时覆盖小屏、主流全面屏、挖孔/刘海/灵动岛及异常宽高比；
- Android 关注 ROM、电池策略、权限与后台回收；iOS 关注安全区、系统中断和支付回调；
- 每次发布固定一组基线机，新增系统版本与问题高发机进入扩展回归池。

## 工具与依赖基线

| 工具 | 版本/范围 | 用途 |
|---|---|---|
| Python | 3.11+；GitHub Actions 使用 3.12 | Mock 服务、接口测试、压测执行器、ADB 采集与分析 |
| Charles Proxy | 4.6.x 建议基线 | HTTPS 请求时间线、弱网配置、重试/重复请求分析 |
| Android Platform Tools / ADB | 34+ 建议基线 | logcat、dumpsys meminfo/cpuinfo/gfxinfo/battery |
| Locust | `>=2.20,<3` | 权重场景、并发用户、响应时间与失败率 |
| Unity Editor | 2022.3.62f1 LTS | 打开最小项目并运行 EditMode/PlayMode |
| Unity Test Framework | 1.1.33 | NUnit 风格规则层与 PlayMode 测试 |
| GitHub Actions | `ubuntu-latest` + Python 3.12 | 编译检查、契约测试、压测冒烟、性能门禁和报告归档 |

## 一键本地校验

在仓库根目录执行：

```bash
python -m compileall -q automation
python -m unittest discover automation/api-load-test/tests -v

python automation/api-load-test/run_smoke_load.py \
  --concurrency 20 \
  --iterations 40 \
  --output-report automation/api-load-test/sample-results/api-load-report.md \
  --output-json automation/api-load-test/sample-results/api-load-summary.json \
  --fail-on-error

python automation/android-performance/analyze_perf.py \
  automation/android-performance/sample-data/synthetic_perf_samples.csv \
  --output-report automation/android-performance/sample-results/performance-report.md \
  --output-json automation/android-performance/sample-results/performance-summary.json \
  --fail-on-threshold
```

## 启动 Mock 服务与 Locust【模拟演练】

终端 A：

```bash
cd automation/api-load-test
python mock_server.py --port 8000
```

终端 B：

```bash
cd automation/api-load-test
python -m pip install -r requirements.txt
locust -f locustfile.py --host http://127.0.0.1:8000
```

打开 Locust Web 页面后设置并发用户数和增长速率。只允许使用仓库内本地 Mock 地址，不得把脚本指向真实游戏服务。

## 运行 Unity/NUnit 自动化【模拟演练｜自建规则层】

图形界面方式：使用 Unity 2022.3.62f1 打开 `automation/unity-economy-demo`，进入 `Window > General > Test Runner`，分别运行 EditMode 和 PlayMode。

现阶段优先保证业务规则校验，UI 自动化作为后续扩展方向。

命令行方式：

```bash
Unity -batchmode \
  -projectPath automation/unity-economy-demo \
  -runTests \
  -testPlatform EditMode \
  -testResults editmode.xml \
  -quit

Unity -batchmode \
  -projectPath automation/unity-economy-demo \
  -runTests \
  -testPlatform PlayMode \
  -testResults playmode.xml \
  -quit
```

## 采集 Android 性能数据【真实工具链】

连接设备并开启 USB 调试：

```bash
python automation/android-performance/adb_perf_collector.py \
  --package com.example.game \
  --duration 300 \
  --interval 5 \
  --reset-gfx \
  --output perf_output/perf_samples.csv
```

分析并设置门禁【合成样例可用于演练】：

```bash
python automation/android-performance/analyze_perf.py \
  perf_output/perf_samples.csv \
  --output-report perf_output/performance-report.md \
  --output-json perf_output/performance-summary.json \
  --max-pss-p95 800 \
  --max-cpu-p95 65 \
  --max-jank 8 \
  --max-temperature 45 \
  --fail-on-threshold
```

阈值只是演示值。真实项目应按机型档位、业务场景和历史版本基线分别配置。

