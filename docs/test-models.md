# 核心业务测试模型

## 模型一：活动领奖与幂等

```mermaid
flowchart TD
    A[进入活动页] --> B{服务端时间与资格有效?}
    B -->|否| C[展示不可领取/活动结束]
    B -->|是| D[生成 requestId 并提交 rewardId]
    D --> E{服务端原子去重}
    E -->|首次成功| F[写奖励账本并返回资产快照]
    E -->|重复请求| G[返回 already_claimed/原结果]
    F --> H[客户端刷新按钮、背包和活动货币]
    G --> H
    H --> I{断网/响应丢失?}
    I -->|是| J[使用同一业务键重试并查询终态]
    I -->|否| K[完成]
    J --> E
```

关键断言：

- 同一 `rewardId` 只产生一次奖励账本；
- 网络层重试和用户再次点击不能被当成新的业务领取；
- 客户端按钮状态、活动货币、背包和重登后最终状态一致；
- 资格判断依赖服务端时间，覆盖 T-1s、T、T+1s。

## 模型二：关卡结算与资产守恒

```mermaid
sequenceDiagram
    participant P as 玩家/客户端
    participant C as 关卡结算接口
    participant L as 资产账本
    participant S as 存档/进度
    P->>C: submit(sessionId, requestId, score)
    C->>C: 校验会话、关卡、评分与 requestId
    alt 首次合法结算
        C->>L: 原子扣体力并发放金币/道具
        C->>S: 更新星级、章节与任务进度
        C-->>P: 返回结算结果和新版本号
    else 重复 requestId
        C-->>P: 返回原结果/duplicate，不重复扣发
    else 非法或冲突
        C-->>P: 明确错误码，不改变资产
    end
    P->>C: 重登或主动同步
    C-->>P: 返回服务端最终快照
```

资产守恒校验：

```text
结算后体力 = 结算前体力 - 合法消耗
结算后金币 = 结算前金币 + 首次有效奖励
重复结算造成的体力差量 = 0
重复结算造成的奖励差量 = 0
```

## 模型三：断线、超时与安全重试

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Sending: 用户提交高风险操作
    Sending --> Confirmed: 收到成功响应
    Sending --> Failed: 收到明确失败
    Sending --> Unknown: 超时/断网/进程退出
    Unknown --> Querying: 恢复网络后查询业务终态
    Querying --> Confirmed: 已成功，刷新本地状态
    Querying --> Failed: 服务端明确未处理
    Querying --> Retrying: 无终态且策略允许
    Retrying --> Sending: 复用幂等键
    Confirmed --> [*]
    Failed --> [*]
```

测试要点：

- 区分“请求失败”和“结果未知”，禁止未知状态直接重复创建新订单或新领奖；
- 重试复用 `requestId/orderId/rewardId`，服务端执行原子去重；
- 客户端必须提供可理解的 Loading、重试、查询或恢复提示；
- 最终用重登、全量同步或账本查询确认数据，而不是只看当前页面。

## 测试数据快照模型

每次高风险操作建议记录以下字段：

| 阶段 | 字段 |
|---|---|
| 操作前 | 账号、客户端版本、设备、网络、服务端时间、资产与进度快照 |
| 请求中 | requestId/orderId/rewardId、接口、时间戳、重试次数、Charles 会话 |
| 操作后 | 响应码、业务码、资产差量、页面状态、任务/进度变化 |
| 恢复后 | 重登全量快照、最终账本、是否补偿、是否产生重复业务效果 |

