# 《奇迹暖暖》游戏测试与测试开发作品集

[![QA Automation](https://github.com/0101xiayingluo/miracle-nikki-game-qa-portfolio/actions/workflows/qa-automation.yml/badge.svg)](https://github.com/0101xiayingluo/miracle-nikki-game-qa-portfolio/actions/workflows/qa-automation.yml)
![Test cases](https://img.shields.io/badge/Test%20Cases-120-594A8C)
![Weak network](https://img.shields.io/badge/Weak%20Network-16-3B82F6)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Unity](https://img.shields.io/badge/Unity-2022.3%20LTS-000000?logo=unity&logoColor=white)

面向游戏测试、客户端测试、测试开发与质量工程岗位的个人作品集。项目从我在 **2026.04–2026.05 累计约 30 小时的客户端黑盒测试实践**出发，进一步补充风险模型、数据一致性、自动化分层、性能门禁与发布准入设计。

> [!IMPORTANT]
> 本仓库为非官方个人学习项目，不包含《奇迹暖暖》源码、私有接口、账号凭据或商业机密。120 条用例及自动化代码中包含作品集扩展设计；示例缺陷不代表官方已确认问题；Mock/压测只针对本地自建服务。

## 项目成果

| 资产 | 数量/范围 | 重点能力 |
|---|---:|---|
| 功能与业务用例 | 72 | 登录更新、关卡结算、搭配评分、衣柜、资产、活动、支付、抽取 |
| 接口与数据一致性用例 | 24 | 契约、鉴权、幂等键、并发冲突、订单状态机、最终一致性 |
| 兼容/性能/稳定性用例 | 24 | Android/iOS、分辨率、生命周期、低存储、长稳与资源基线 |
| 弱网与故障注入记录 | 16 | 延迟、丢包、限速、断网、切网、超时重试、恢复与账本核对 |
| 示例缺陷 | 4 | 复现证据、影响分析、根因方向、回归范围（均为作品集示例） |
| 自动化 Demo | 3 组 | Unity/NUnit、Mock API + Locust、ADB 性能采集与质量门禁 |

完整资料包：[`test-assets/miracle-nikki-game-qa-portfolio.xlsx`](test-assets/miracle-nikki-game-qa-portfolio.xlsx)

![测试资料包 Dashboard](docs/images/workbook-dashboard.png)

## 真实实践与扩展资产边界

| 类型 | 内容 | 可在面试中如何表述 |
|---|---|---|
| 真实个人实践 | 约 30 小时客户端黑盒探索；登录/更新、主线、搭配、衣柜、资产和活动；Charles 抓包；ADB 日志；Android/iOS 兼容与弱网复现 | “我实际完成了客户端层实践，并沉淀了测试思路和复现路径。” |
| 作品集扩展设计 | 120 条系统化用例、追踪矩阵、发布门禁、Mock API、Locust、Unity 测试、性能脚本 | “我把真实实践扩展成可评审、可自动化、可持续集成的 QA 工程方案。” |

## 测试架构

```mermaid
flowchart LR
    R[需求/活动配置] --> K[风险识别 P0-P3]
    K --> T[需求-风险-用例追踪]
    T --> U[Unity 规则层测试]
    T --> A[接口契约/幂等/压测]
    T --> C[客户端功能/兼容测试]
    C --> N[弱网与故障注入]
    C --> P[ADB 性能与稳定性]
    U --> E[证据与指标]
    A --> E
    N --> E
    P --> E
    E --> D[缺陷分级与回归]
    D --> G{发布门禁}
    G -->|达标| GO[GO]
    G -->|未达标| NG[NO-GO / 风险豁免]
```

核心思路不是“堆测试点”，而是把高风险业务建模为可验证的不变量：

- **资产守恒**：金币、体力、道具的前后快照与账本差量一致，不出现负数、重复扣减或重复发放。
- **幂等与去重**：`requestId`、`rewardId`、`orderId` 在重试、连点、断线和并发下只产生一次业务效果。
- **状态机完整性**：订单、领奖、更新和关卡结算只能沿合法状态迁移，超时后可查询、补偿或安全恢复。
- **时间可信**：活动资格以服务端时间为准，覆盖 T-1s / T / T+1s、跨时区与本地改时钟。
- **可观测性**：请求时间线、错误码、ADB/Charles 证据和资产快照可串联成复现链路。

## 自动化 Demo

### 1. Unity 规则层自动化

[`automation/unity-economy-demo`](automation/unity-economy-demo) 使用 Unity Test Framework + NUnit，覆盖体力扣减、余额不足、关卡结算幂等、领奖去重、活动时间边界、订单去重及快速连点防抖。

### 2. 本地接口压测与契约校验

[`automation/api-load-test`](automation/api-load-test) 提供依赖最小的本地 Mock 游戏服务和 Locust 场景。不会连接任何真实游戏接口。

```bash
cd automation/api-load-test
python mock_server.py --port 8000
pip install -r requirements.txt
locust -f locustfile.py --host http://127.0.0.1:8000
```

Locust 任务按 5:3:2 权重模拟钱包查询、关卡结算与活动领奖，并在并发重试中校验资产契约和幂等语义。

### 3. Android 性能采集与门禁

[`automation/android-performance`](automation/android-performance) 通过 `adb dumpsys` 采集 PSS、CPU、gfx/jank 与温度，输出 CSV；分析器计算 Average / Maximum / P95，并可在阈值失败时返回非零退出码。

```bash
cd automation/android-performance
python adb_perf_collector.py --package com.example.game --duration 300 --interval 5 --reset-gfx
python analyze_perf.py perf_samples.csv --fail-on-threshold
```

仓库中的 sample CSV 是合成数据，仅用于验证分析器和 CI。

## 质量门禁与回归策略

- P0 缺陷必须为 0；P1 必须有修复/延期依据、负责人和影响隔离方案。
- 登录更新、主线结算、活动奖励、支付订单、资产一致性与弱网恢复为发布阻断链路。
- 修复回归使用“缺陷点 + 同模块 + 上下游数据链 + 同类风险”四层扩散，而非只复测原步骤。
- 回归结论必须能追溯到版本、环境、测试数据、证据和关联用例。

详见：[测试策略](docs/test-strategy.md) · [用例设计](docs/test-case-design.md) · [弱网与性能](docs/weak-network-and-performance.md) · [缺陷与发布](docs/defect-and-release.md) · [自动化设计](docs/automation-design.md)

## 仓库结构

```text
.
├─ test-assets/                         # Excel：用例、弱网、缺陷、追踪矩阵、发布门禁
├─ docs/                                # 测试策略与面试讲解材料
├─ automation/
│  ├─ unity-economy-demo/               # Unity EditMode / PlayMode 测试
│  ├─ api-load-test/                    # Mock API、契约测试、Locust 压测
│  └─ android-performance/              # ADB 采集、统计分析、阈值判定
└─ .github/workflows/qa-automation.yml  # Python 自动化与静态编译检查
```

## 本地验证

```bash
python -m unittest discover automation/api-load-test/tests -v
python -m compileall -q automation
python automation/android-performance/analyze_perf.py \
  automation/android-performance/sample-data/synthetic_perf_samples.csv \
  --fail-on-threshold
```

## 面试可展开的技术点

1. 为什么支付成功到账、关卡结算中断和奖励重复领取需要同时验证“请求结果”和“最终账本”。
2. 如何用唯一业务键区分网络重试、客户端连点和真正的新交易。
3. 如何把弱网问题分成可用性、数据一致性、超时策略、恢复能力和可观测性五类。
4. 为什么平均 FPS/平均内存不足以做性能门禁，以及 P95、机型档位和场景基线如何配合。
5. 如何从需求追踪矩阵生成版本回归集，并让 CI 只承担稳定、确定、低成本的自动化层。

## 许可与声明

代码与文档按 [MIT License](LICENSE) 提供。项目名称仅用于说明个人测试学习对象；所有商标和产品权利归其权利人所有。
