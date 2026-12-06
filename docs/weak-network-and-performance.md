# 弱网、兼容与性能测试

## 弱网模型

| 模型 | 建议参数 | 重点观察 |
|---|---|---|
| 高延迟 | 200 / 500 / 1000 ms | Loading、超时、重复点击、请求乱序 |
| 丢包 | 2% / 5% / 10% | 重试策略、资源下载、长连接恢复 |
| 限速 | 256 Kbps / 1 Mbps | 首屏、图片资源、更新耗时与降级 |
| 断网 | 请求前/中/响应后 | 中间状态、提示、恢复与幂等 |
| 切网 | Wi-Fi ↔ 4G/5G | 会话、DNS/TCP 重建、重复请求 |

每个场景不只记录“成功/失败”，还要记录恢复时间、用户是否可继续、是否出现重复业务效果、重登后最终数据，以及 Charles/ADB 时间点。

## 关键故障注入点

- 登录请求已发出但响应未到达时断网。
- 资源更新 50% 时切后台、断网或触发低存储。
- 关卡结算提交后立即强杀。
- 奖励领取响应丢失后自动重试。
- 订单支付成功但渠道回调延迟。
- 十连抽请求成功但结果页未展示。

这些场景的判定核心是“业务效果是否恰好一次”，而不是某一次 HTTP 请求是否返回 200。

## Android 性能方法

轻量采集器记录：

- PSS：观察进程内存水位与长期增长；
- CPU：观察关卡、衣柜滚动和资源解压峰值；
- gfx/jank：观察累计卡顿帧比例；
- 温度：辅助识别持续高负载和降频风险。

报告同时输出 Average、Maximum 和 P95。平均值可能掩盖尖峰，最大值又容易受单次噪声影响，因此门禁应结合 P95、最大值、场景和机型档位判断。

## 性能基线设计

建议按“低/中/高端机 × 冷启动/主界面/关卡/衣柜/活动页 × 首次/缓存后”建立版本基线，比较绝对阈值和相对退化率。若发现回归，再使用 Perfetto、Android Studio Profiler、Unity Profiler 或系统 trace 深入定位主线程、GC、I/O、资源加载和渲染瓶颈。

仓库合成样例的阈值只用于演示 CI，不应直接套用到商业项目。

## 已提交样例结果

- Android 性能分析报告：[`../automation/android-performance/sample-results/performance-report.md`](../automation/android-performance/sample-results/performance-report.md)
- JSON 指标摘要：[`../automation/android-performance/sample-results/performance-summary.json`](../automation/android-performance/sample-results/performance-summary.json)

合成样例中 PSS 从 428.4 MB 上升到 493.8 MB，温度从 35.2 °C 上升到 40.4 °C。该趋势只能说明分析器能识别持续变化，不能据此判断真实客户端存在泄漏或发热问题；正式结论需要更长时间、真实设备和 GC/降频证据。
