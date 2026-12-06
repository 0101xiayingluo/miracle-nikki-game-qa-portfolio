# Unity 自动化 Demo【模拟演练｜自建规则层】：资产与幂等规则

这是一个最小 Unity Test Framework 项目，用纯 C# 领域服务演示游戏经济系统的可测试设计。代码为作品集自建示例，不来源于《奇迹暖暖》官方源码。

现阶段优先保证业务规则校验，UI 自动化作为后续扩展方向。

## 覆盖风险

- 体力准确扣减与余额不足保护；
- 关卡结算 `requestId` 幂等，避免重复扣体力/发金币；
- 奖励 `rewardId` 去重；
- 活动时间开始包含、结束不包含的边界规则；
- 商店订单去重，防止重复扣费或重复发货；
- PlayMode 快速连点防抖与冷却恢复。

## 运行

1. 使用 Unity 2022.3 LTS 打开本目录。
2. 打开 `Window > General > Test Runner`。
3. 分别运行 EditMode 与 PlayMode 测试。

也可以在已安装 Unity Editor 且具备有效许可证的环境执行：

```bash
Unity -batchmode \
  -projectPath . \
  -runTests \
  -testPlatform EditMode \
  -testResults editmode.xml \
  -quit

Unity -batchmode \
  -projectPath . \
  -runTests \
  -testPlatform PlayMode \
  -testResults playmode.xml \
  -quit
```

仓库 CI 不自动运行 Unity，是为了避免把许可证、安装路径和平台差异伪装成业务测试失败；Python 层自动化会在 GitHub Actions 中持续校验。
