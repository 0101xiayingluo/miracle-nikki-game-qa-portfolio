# 本地 Mock API 与 Locust 压测 Demo【模拟演练｜脚本真实运行】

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

## 无依赖并发冒烟压测

如果面试环境暂未安装 Locust，可先运行仓库自带的标准库压测执行器。它会自动启动本地 Mock 服务，生成并发、吞吐、P95/P99、错误率和幂等断言报告：

```bash
python run_smoke_load.py \
  --concurrency 20 \
  --iterations 40 \
  --output-report sample-results/api-load-report.md \
  --output-json sample-results/api-load-summary.json \
  --fail-on-error
```

已提交的 [`sample-results/api-load-report.md`](sample-results/api-load-report.md) 是一次本地脚本实际运行结果，仅用于证明执行链路可复现，不代表官方接口容量或线上性能。

Locust 任务按 5:3:2 权重执行钱包查询、结算、领奖。每个结算和领奖任务会主动重放请求，验证网络重试不会重复扣减或发放。服务启动时使用大额合成余额，避免短时压测被测试数据耗尽干扰；这不是正式容量模型。
