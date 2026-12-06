# 测试证据目录

该目录预留面试展示所需的截图、日志和报告位置。当前仓库不包含真实账号、Cookie、Token、订单号、设备序列号或官方私有接口数据。

| 目录 | 应放内容 | 推荐命名 |
|---|---|---|
| `charles/` | 登录、结算、领奖、活动配置请求时间线与脱敏响应 | `charles-场景-日期-序号.png` |
| `weak-network/` | 延迟/丢包/限速配置和断线恢复录屏截图 | `weak-参数-场景-结果.png` |
| `adb/` | logcat、dumpsys、性能 CSV 和关键异常片段 | `adb-版本-设备-场景.txt` |
| `load-test/` | Locust 页面、CSV/HTML、并发与长尾分析 | `load-并发-时长-日期.png` |
| `automation/` | Unity Test Runner、GitHub Actions、测试日志 | `automation-层级-结果.png` |
| `defects/` | 脱敏缺陷报告、复现步骤和修复前后对比 | `BUG-DEMO-XXX-evidence.png` |

## 脱敏检查

- 删除账号、手机号、邮箱、Cookie、Token、签名、设备序列号和支付订单；
- URL 只保留域名占位和接口路径，不公开官方内网、测试服或私有参数；
- 截图裁掉好友信息、聊天信息、用户 ID 和通知栏隐私；
- 日志只保留问题时间窗和必要上下文；
- 在附件说明中注明版本、设备、网络、时间和关联用例/缺陷。

