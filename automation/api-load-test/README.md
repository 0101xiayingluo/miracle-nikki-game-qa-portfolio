# 本地 Mock API 与 Locust 压测 Demo

该 Demo 使用自建、依赖最小的本地游戏服务，绝不连接真实游戏接口。服务端实现登录、钱包、关卡结算和奖励领取，并使用锁与唯一业务键模拟并发下的资产一致性。

## 运行

```bash
python mock_server.py --port 8000
pip install -r requirements.txt
locust -f locustfile.py --host http://127.0.0.1:8000
```

## 覆盖风险

- 关卡结算 `requestId` 幂等；
- 不同请求 ID 下同一 `rewardId` 的业务去重；
- 钱包字段与资产不变量；
- 无效鉴权、非法参数和体力不足；
- 并发下的响应时间、失败率与业务断言。

## 正确性测试

单元/契约测试只使用 Python 标准库：

```bash
python -m unittest discover tests -v
```

Locust 任务按 5:3:2 权重执行钱包查询、结算、领奖。每个结算和领奖任务会主动重放请求，验证网络重试不会重复扣减或发放。服务启动时使用大额合成余额，避免短时压测被测试数据耗尽干扰；这不是正式容量模型。
