# 《奇迹暖暖》游戏测试与测试开发作品集

[![QA Automation](https://github.com/0101xiayingluo/miracle-nikki-game-qa-portfolio/actions/workflows/qa-automation.yml/badge.svg)](https://github.com/0101xiayingluo/miracle-nikki-game-qa-portfolio/actions/workflows/qa-automation.yml)
![Test cases](https://img.shields.io/badge/Test%20Cases-120-594A8C)
![Weak network](https://img.shields.io/badge/Weak%20Network-16-3B82F6)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Unity](https://img.shields.io/badge/Unity-2022.3.62f1-000000?logo=unity&logoColor=white)

这是一个围绕《奇迹暖暖》手游核心业务构建的个人 QA 作品集，重点验证**玩家资产不丢失、结算正确、活动稳定、弱网重试只产生一次业务效果**，并将测试实践扩展为可运行的 Unity/NUnit、Mock API 压测、ADB 性能采集和 CI 质量门禁。

> [!IMPORTANT]
> 本仓库为非官方个人学习项目，与《奇迹暖暖》开发商、发行商及运营团队无关。仓库不包含官方源码、私有接口、账号凭据或商业机密。示例缺陷、模拟执行数据和合成性能数据不代表官方已确认问题或线上质量结论。

## 项目总览

```mermaid
flowchart LR
    A["客户端专项测试<br/>【真实动手】"] --> B["用例设计与缺陷闭环<br/>真实实践 + 扩展设计"]
    B --> C["自动化 Demo + Mock 压测 + 性能采集<br/>【模拟演练 / 工具链实跑】"]
    C --> D["GitHub Actions CI 门禁<br/>【脚本真实运行】"]
```

> **阅读标签说明**：`【真实动手】` 表示实际客户端测试实践；`【模拟演练】` 表示使用自建 Mock、示例缺陷、推演清单或合成数据；`【脚本真实运行】` 表示代码和质量门禁确实执行过，但测试对象不是《奇迹暖暖》官方服务端或官方性能数据。

## 项目基础信息

| 项目项 | 说明 |
|---|---|
| 实践周期 | 2026.04–2026.05 |
| 角色 | 个人独立完成：风险分析、用例设计、探索执行、缺陷记录、自动化 Demo、性能分析和文档沉淀 |
| 原始实践 | 累计约 30 小时客户端黑盒测试；Android/iOS 双端；Charles 请求观察；ADB 日志；弱网复现 |
| 核心目标 | 资产守恒、结算幂等、活动时间可信、异常可恢复、发布风险可审计 |
| 目标岗位 | 游戏测试、客户端测试、游戏测试开发、质量工程 |
| 项目边界 | 非官方、非商业、只对本地自建 Mock 服务压测 |

详细边界与资产地图见 [`docs/project-overview.md`](docs/project-overview.md)。

## 作品集成果

| 资产 | 数量/范围 | 重点能力 |
|---|---:|---|
| 功能与业务用例 | 72 | 登录更新、关卡结算、搭配评分、衣柜、资产、活动、支付、抽取 |
| 接口与数据一致性用例 | 24 | 契约、鉴权、幂等键、并发冲突、订单状态机、最终一致性 |
| 兼容/性能/稳定性用例 | 24 | Android/iOS、分辨率、生命周期、低存储、长稳与资源基线 |
| 弱网与故障注入记录 | 16 | 延迟、丢包、限速、断网、切网、恢复和账本核对 |
| 示例缺陷 | 4 | 复现证据、影响分析、根因方向和扩散回归 |
| 自动化 Demo | 3 组 | Unity/NUnit、Mock API + Locust、ADB 性能采集与门禁 |
| 发布演练清单 | 24 项 | 冒烟、核心、专项、稳定性、灰度监控和 Go/No-Go |

完整 Excel 资料包：[`test-assets/miracle-nikki-game-qa-portfolio.xlsx`](test-assets/miracle-nikki-game-qa-portfolio.xlsx)

![测试资料包 Dashboard](docs/images/workbook-dashboard.png)

## 真实实践与扩展资产边界

| 类型 | 内容 | 可在面试中如何表述 |
|---|---|---|
| 真实个人实践 | 约 30 小时客户端黑盒探索；登录/更新、主线、搭配、衣柜、资产和活动；Charles 抓包；ADB 日志；Android/iOS 兼容与弱网复现 | “我完成了客户端层实践，并沉淀了高风险流程的验证方法。” |
| 作品集扩展设计 | 120 条用例、追踪矩阵、发布门禁、Mock API、Locust、Unity 测试、性能脚本 | “我将实践扩展为可评审、可自动化、可持续集成的测试工程方案。” |
| 模拟/合成数据 | 执行统计、弱网结果、缺陷样例、性能 CSV | “用于展示报告闭环，不代表官方版本实测结果。” |

## 仓库结构

```text
.
├─ README.md
├─ docs/
│  ├─ project-overview.md             # 项目简介、边界和资产地图
│  ├─ environment-and-runbook.md       # 设备矩阵、工具版本、运行手册
│  ├─ test-strategy.md                 # 风险模型、范围与准入准出
│  ├─ test-models.md                   # 领奖、结算、断线重试流程图
│  ├─ execution-and-results.md         # 执行、缺陷、性能、回归结果
│  └─ retrospective-and-roadmap.md     # 局限与改进路线
├─ test-assets/
│  ├─ miracle-nikki-game-qa-portfolio.xlsx
│  ├─ execution-summary.csv
│  └─ regression-checklist.csv
├─ automation/
│  ├─ unity-economy-demo/              # Unity Test Framework + NUnit
│  ├─ api-load-test/                    # Mock API、Locust、并发执行器
│  └─ android-performance/              # ADB 采集、统计与阈值门禁
├─ evidence/                            # 六类证据占位与脱敏规范
└─ .github/workflows/qa-automation.yml  # 自动化校验与报告归档
```

## 测试策略与范围

测试采用风险驱动方式。P0/P1 资源优先投入支付与资产、登录更新、活动奖励、关卡结算、兼容阻断和弱网恢复，因为这些问题通常具有用户损失大、不可逆、影响范围广或上线后难补偿的特征。

### 核心不变量

- **资产守恒**：金币、体力、钻石和道具的前后快照与账本差量一致，不出现负数、重复扣减或重复发放。
- **幂等与去重**：`requestId`、`rewardId`、`orderId` 在超时、重试、连点和并发下只产生一次业务效果。
- **状态机完整**：订单、领奖、更新和结算只能沿合法状态迁移，未知状态必须查询终态后再处理。
- **时间可信**：活动资格依赖服务端时间，覆盖 T-1s / T / T+1s、跨日和本地改时钟。
- **最终一致**：当前页面、重登快照、服务端终态和资产账本必须一致。
- **可观测**：请求时间线、错误码、Charles、ADB、资产快照和关联用例可串成复现链路。

### 包含范围

登录/更新、主线、搭配、衣柜、资产、活动、商店/支付、制作/抽取、邮件/社交、Android/iOS 兼容、生命周期、低存储、弱网、性能、接口契约和规则层自动化。

### 不测试范围

不访问真实官方服务端、数据库、管理后台或生产支付；不做逆向、扫描、注入或线上压力测试；不验证服务端底层源码、真实概率和全量美术资源；不宣称覆盖所有设备、渠道、地区服与活动。

完整策略见 [`docs/test-strategy.md`](docs/test-strategy.md)。

## 核心测试模型

### 活动领奖与幂等

```mermaid
flowchart LR
    A[进入活动页] --> B{服务端资格有效?}
    B -->|是| C[提交 requestId + rewardId]
    C --> D{原子去重}
    D -->|首次| E[写奖励账本]
    D -->|重复| F[返回原结果/already_claimed]
    E --> G[刷新按钮、背包和活动货币]
    F --> G
    G --> H{响应丢失?}
    H -->|是| I[复用业务键查询/重试]
    I --> D
```

### 关卡结算与资产守恒

```mermaid
sequenceDiagram
    participant C as 客户端
    participant S as 结算服务
    participant L as 资产账本
    C->>S: sessionId + requestId + score
    S->>S: 校验会话/评分/幂等键
    alt 首次合法结算
        S->>L: 原子扣体力并发奖励
        S-->>C: 结算结果与新资产版本
    else 重复 requestId
        S-->>C: 原结果/duplicate，资产差量为0
    else 非法请求
        S-->>C: 明确错误码，不改变资产
    end
```

### 断线重试状态机

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Sending
    Sending --> Confirmed: 成功响应
    Sending --> Failed: 明确失败
    Sending --> Unknown: 超时/断网/进程退出
    Unknown --> Querying: 恢复后查询终态
    Querying --> Confirmed: 已处理
    Querying --> Failed: 未处理
    Querying --> Retrying: 状态仍未知
    Retrying --> Sending: 复用幂等键
```

详细断言见 [`docs/test-models.md`](docs/test-models.md)。

## 环境与依赖

原始实践确认覆盖 Android/iOS 双端，但没有保留完整实机型号清单。仓库提供的是目标覆盖矩阵，不把推荐设备虚构为已实测设备。

| 维度 | 基线 |
|---|---|
| Android | Android 11–15；低/中/高端；小屏/全面屏/挖孔/异常宽高比 |
| iOS | iOS 16–18；小屏、刘海、灵动岛和主流机型 |
| Charles | 4.6.x 建议基线 |
| ADB | Android Platform Tools 34+ 建议基线 |
| Python | 3.11+；CI 使用 3.12 |
| Locust | `>=2.20,<3` |
| Unity | 2022.3.62f1 LTS |
| Unity Test Framework | 1.1.33 |
| GitHub Actions | `ubuntu-latest` |

完整设备矩阵和运行手册见 [`docs/environment-and-runbook.md`](docs/environment-and-runbook.md)。

## 自动化 Demo（按数据性质标注）

### 1. Unity 规则层自动化【模拟演练｜自建代码】

[`automation/unity-economy-demo`](automation/unity-economy-demo) 使用 Unity Test Framework + NUnit，覆盖体力扣减、余额不足、关卡结算幂等、奖励去重、活动时间边界、订单去重及快速连点防抖。

当前优先保证资产、幂等和时间边界等业务规则校验，UI 自动化作为后续扩展方向。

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

### 2. 本地 Mock 接口压测与契约校验【模拟演练｜脚本真实运行】

[`automation/api-load-test`](automation/api-load-test) 提供自建 Mock 游戏服务、Locust 5:3:2 权重负载，以及一个不依赖第三方库的并发冒烟执行器。所有请求只访问 localhost。

```bash
python automation/api-load-test/run_smoke_load.py \
  --concurrency 20 \
  --iterations 40 \
  --output-report automation/api-load-test/sample-results/api-load-report.md \
  --output-json automation/api-load-test/sample-results/api-load-summary.json \
  --fail-on-error
```

### 3. Android 性能采集【真实工具链】与门禁【合成数据演练】

[`automation/android-performance`](automation/android-performance) 通过 `adb dumpsys` 采集 PSS、CPU、gfx/jank 与温度，输出 CSV；分析器计算 Average、Maximum、P95、首末变化和阈值结论。

```bash
python automation/android-performance/adb_perf_collector.py \
  --package com.example.game \
  --duration 300 \
  --interval 5 \
  --reset-gfx \
  --output perf_output/perf_samples.csv

python automation/android-performance/analyze_perf.py \
  perf_output/perf_samples.csv \
  --fail-on-threshold
```

## 执行与结果摘要

### 用例设计分布【作品集扩展设计】

| 优先级 | 数量 | 占比 |
|---|---:|---:|
| P0 | 22 | 18.3% |
| P1 | 77 | 64.2% |
| P2 | 20 | 16.7% |
| P3 | 1 | 0.8% |

### 回归执行统计【模拟演练】

该统计用于展示测试报告结构，不代表官方版本执行结果。

| 设计总数 | 纳入演练 | 通过 | 失败 | 阻塞 | 未执行 | 已判定通过率 |
|---:|---:|---:|---:|---:|---:|---:|
| 120 | 83 | 73 | 7 | 3 | 37 | 91.3% |

P0 演练中仍有 1 个失败和 1 个阻塞，因此发布结论为 `NO-GO`。本次演练的目的是验证发布准入流程能否正确识别并拦截风险，不是证明《奇迹暖暖》官方版本存在对应线上缺陷。数据源：[`execution-summary.csv`](test-assets/execution-summary.csv)。

### 示例缺陷与根因【模拟演练】

| 模块 | 数量 | 典型根因方向 |
|---|---:|---|
| 活动奖励 | 1 | 接口幂等、客户端状态刷新 |
| 支付到账 | 1 | 订单状态机、回调与补单 |
| 活动时间 | 1 | serverTime 校准和边界刷新 |
| 资源更新 | 1 | 文件事务、低存储失败回滚 |

### 本地 Mock API 结果【模拟演练｜脚本真实运行】

2026-12-06 本地运行一次并发冒烟，结果只代表仓库内存 Mock 服务：

| 并发 | 请求数 | 吞吐 | Avg | P95 | P99 | 错误率 | 幂等断言 |
|---:|---:|---:|---:|---:|---:|---:|---|
| 20 | 1,233 | 500.32 req/s | 15.46 ms | 3.86 ms | 631.24 ms | 0.0% | PASS |

P99 长尾主要集中在并发首波登录和本地服务连接排队，说明平均值和 P95 不足以代表全部体验。完整报告：[`api-load-report.md`](automation/api-load-test/sample-results/api-load-report.md)。

### Android 性能结果【模拟演练｜合成数据】

| 指标 | Average | Maximum | P95 | 首末变化 | 门禁 |
|---|---:|---:|---:|---:|---|
| PSS (MB) | 464.59 | 493.80 | 491.88 | +65.40 | PASS |
| CPU (%) | 37.39 | 51.70 | 49.77 | +16.90 | PASS |
| Jank (%) | 3.41 | 4.37 | 4.31 | +2.29 | PASS |
| 温度 (°C) | 37.98 | 40.40 | 40.23 | +5.20 | PASS |

CSV 为合成数据，分析器和报告生成链路为真实执行。短样本中内存与温度上涨，需要 30–120 分钟场景循环和 GC/降频数据确认，不能直接判断真实客户端存在泄漏或发热问题。完整报告：[`performance-report.md`](automation/android-performance/sample-results/performance-report.md)。

### 灰度回归清单【模拟演练】

24 项回归清单的演练结果为 18 通过、2 失败、2 阻塞、2 未执行。活动领奖幂等、低存储更新回滚、支付沙箱、iOS 资源、2 小时稳定性和上线监控尚未闭环，因此结论为 `NO-GO`。

> 该 `NO-GO` 用于证明发布准入流程能够在失败、阻塞和证据不足时停止放行，不代表《奇迹暖暖》官方版本存在这些线上问题。

清单：[`regression-checklist.csv`](test-assets/regression-checklist.csv)。详细分析：[`docs/execution-and-results.md`](docs/execution-and-results.md)。

## 质量门禁

- P0 缺陷必须为 0；P1 必须修复或有负责人、影响隔离、监控和回滚条件的正式豁免。
- 登录更新、主线结算、活动奖励、支付订单、资产一致性和弱网恢复属于发布阻断链路。
- 修复回归采用“缺陷点 + 同模块 + 上下游数据链 + 同类风险”四层扩散。
- 回归结论必须追溯到版本、环境、测试数据、证据、关联用例和缺陷。
- 平均性能指标通过不等于质量通过，还需检查 P95/P99、最大值、趋势和设备档位。

## 本地验证【脚本真实运行】

```bash
python -m compileall -q automation
python -m unittest discover automation/api-load-test/tests -v

python automation/api-load-test/run_smoke_load.py \
  --concurrency 20 \
  --iterations 40 \
  --fail-on-error

python automation/android-performance/analyze_perf.py \
  automation/android-performance/sample-data/synthetic_perf_samples.csv \
  --fail-on-threshold
```

GitHub Actions 会执行 Python 编译、Mock API 单元/契约测试、本地并发冒烟和合成性能门禁，并上传报告产物。Unity 测试因 Editor 安装和许可证要求保留为本地可运行项目。

## 截图与附件预留

[`evidence/`](evidence) 已建立六类证据位置和脱敏规范：

- `evidence/charles/`：登录、结算、领奖与重复请求时间线；
- `evidence/weak-network/`：延迟、丢包、限速和切网配置；
- `evidence/adb/`：logcat、dumpsys、性能 CSV 和异常时间窗；
- `evidence/load-test/`：Locust 页面、CSV/HTML 和长尾分析；
- `evidence/automation/`：Unity Test Runner、GitHub Actions 和失败日志；
- `evidence/defects/`：脱敏缺陷报告、复现证据与修复对比。

## 当前局限与改进

### 当前局限

- Unity Demo 自动化覆盖主要集中在规则层，没有覆盖真实客户端完整 UI；当前优先保证业务规则校验，UI 自动化作为后续扩展方向；
- 未接入真实服务端、数据库、缓存、支付渠道和线上监控；
- 原始实践机型记录不完整，目标设备矩阵不能当作全量实测；
- 性能 CSV 为合成样例，缺少真实 30–120 分钟长稳数据；
- 尚未提交持续 Monkey、崩溃平台、ANR 和功耗结果。

### 改进路线

- 增加 Appium/Unity UI 自动化和失败截图、录屏、日志自动归档；
- 增加 2–8 小时 Monkey/场景循环与内存回落判断；
- 增加 Locust 阶梯加压、容量拐点和服务端资源监控；
- 接入 Prometheus/Grafana 或日志告警，关联客户端 requestId 与服务端 traceId；
- 建立按机型、场景和版本的性能基线与相对退化门禁；
- 完善灰度告警、回滚、补偿和数据修复演练。

完整复盘见 [`docs/retrospective-and-roadmap.md`](docs/retrospective-and-roadmap.md)。

## 面试可展开的技术点

1. 为什么支付到账、关卡结算和奖励领取必须同时验证接口响应、资产差量和重登后的最终账本。
2. 如何用唯一业务键区分网络重试、客户端连点和真正的新交易。
3. 为什么未知状态不能直接失败重试，以及订单查询、补单和补偿如何避免重复发货。
4. 如何把弱网问题拆成可用性、幂等、超时策略、恢复能力和可观测性。
5. 为什么平均 FPS/平均内存不足以做门禁，以及 P95/P99、最大值、趋势和机型档位如何配合。
6. 如何从风险追踪矩阵生成版本回归集，并让 CI 只承担稳定、确定、低成本的自动化层。
7. 为什么本次 Mock 压测 P99 明显高于 P95，以及如何设计预热、阶梯加压和稳态阶段验证长尾。

## 文档导航

- [项目基础信息与资产地图](docs/project-overview.md)
- [环境矩阵、依赖与运行手册](docs/environment-and-runbook.md)
- [测试策略与风险模型](docs/test-strategy.md)
- [核心业务测试模型](docs/test-models.md)
- [测试用例设计说明](docs/test-case-design.md)
- [弱网、兼容与性能](docs/weak-network-and-performance.md)
- [缺陷、回归与发布准入](docs/defect-and-release.md)
- [自动化设计说明](docs/automation-design.md)
- [执行、缺陷、性能与回归结果](docs/execution-and-results.md)
- [复盘、局限与改进路线](docs/retrospective-and-roadmap.md)

## 版权、许可与联系

代码与文档按 [MIT License](LICENSE) 提供。项目名称和游戏相关描述仅用于说明个人测试学习对象，相关商标、角色、美术和产品权利归其权利人所有。本项目仅用于学习、作品集展示和技术交流。

联系与反馈：GitHub 主页 [`0101xiayingluo`](https://github.com/0101xiayingluo)，或在本仓库提交 Issue。
