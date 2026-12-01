# 三场历史回放中，哪些任务可以并行？

## QuantConnect LEAN 的参数回测与事件时间

网格搜索为每组参数安排一次完整回测，多台优化节点可以同时跑不同组合。单次回测内部，算法时钟到达数据的 `EndTime` 时，LEAN 才将它交给 `OnData`。选股也可开启异步，但官方要求异步过滤函数避开历史查询，以及持仓、证券和订单状态，因为这些读取依赖当时的算法时钟。[网格搜索与并发节点](https://www.quantconnect.com/docs/v2/cloud-platform/optimization/strategies#02-Grid-Search) · [事件时间](https://www.quantconnect.com/docs/v2/writing-algorithms/key-concepts/time-modeling/timeslices#02-Time-Frontier) · [异步选股约束](https://www.quantconnect.com/docs/v2/writing-algorithms/universes/settings#09-Asynchronous-Selection)

**对 igarle 的借鉴。** 两个已冻结的版本可以同时回放同一批只读资料。检验预测改动时共同等当场名单封存，检验发现改动时各自选题。二者分开保存响应、查询历史和预算消耗。同一版本的「开盘 → 盘中 → 尾盘 → 下一交易日开盘」有前后依赖。盘中 AI 可能根据开盘报告追查同一家公司，次日还可能依赖新成熟的案例。前一场的截止时间可以从日历预先算出，前一场实际写出的报告则要等封存。[igarle 设计 §13.2.5、§13.3.3](../../../docs/design.md) · [LEAN 本地优化的并发回测数选项](https://www.quantconnect.com/docs/v2/lean-cli/api-reference/lean-optimize)

## backtrader 的多进程优化与数据复用

官方示例 `optstrategy(MyStrategy, period=(15, 25))` 指定两次策略运行，周期分别为 15 和 25。多进程优化把这些运行交给进程池。`optdatas=True` 且 `preload`、`runonce` 均生效时，主进程只预载一次数据。`optreturn=True` 时，子进程回传含参数和分析器的轻量结果。[策略参数示例](https://www.backtrader.com/docu/cerebro/#optstrategystrategy-args-kwargs) · [两个优化开关](https://www.backtrader.com/blog/posts/2016-09-05-optimization-improvements/optimization-improvements/) · [预载与进程池源码](https://github.com/mementum/backtrader/blob/2571371f2c21c70a0cc52147fda226a9acb92932/backtrader/cerebro.py#L1137-L1153)

**对 igarle 的借鉴。** 可复用已归档的原件，各场按自己的资料截止和可见版本取数。名单冻结后，可并发计算各证券的价格基线，回传基线和输入版本，原始证据留在场次档案。验收时固定输入和模型响应，比较串行与并行的名单、引文版本和预测。常规日若有公告在美东时间 12:26 首次可得，当天最早可读到它的是 15:25 截止的尾盘场。即使尾盘资料已预载，12:25 盘中场的结果也应与物理截到 12:25 的串行回放一致。[igarle 设计 §13.2.1、§13.2.5](../../../docs/design.md)

## 一台机器上怎样安排线程、进程和模型调用

| 工作 | 一手资料 | igarle 的设计取舍 |
|---|---|---|
| 取行情、原件、远程模型响应 | 以 CPython 3.12 为例，线程适合同时等待多个 I/O 操作。纯 Python 字节码受 GIL 限制。进程池可并行占用多个核，往返参数和结果需可序列化。[Python 线程](https://docs.python.org/3.12/library/threading.html) · [Python 执行器](https://docs.python.org/3.12/library/concurrent.futures.html#processpoolexecutor) | 独立外部调用可用 `ThreadPoolExecutor`，显式设置并发上限。若基线或评分确实耗 CPU，用 `ProcessPoolExecutor` 按一批证券或预测格分工，只传只读快照标识和任务参数，避免为每条报价复制整季归档。 |
| 远程模型并发上限 | 例如 OpenAI 对请求数和 token 分别限速，失败的请求也消耗分钟限额。HTTP 429 可附 `Retry-After`。[模型 API 的速率限制](https://developers.openai.com/api/docs/guides/rate-limits) · [HTTP 429 规范](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) | 同一账户及共享配额的模型共用限流器，父子版本按相同预算公平派发，避免一方占满全部调用位置。发出前预留请求和 token，结算实耗和重试费用。遇到 429 时尊重服务方等待时间，缺该字段时按有上限的退避加随机抖动。本次回放中为配额排队的实耗单列。 |
| 本地模型与数据落盘 | ONNX Runtime 的算子可在一个会话内使用多个 CPU 核，官方也记录了多会话线程池的竞争。SQLite 的 WAL 允许同时读写，同一时刻只有一个写者。[ONNX Runtime 线程配置](https://onnxruntime.ai/docs/performance/tune-performance/threading.html) · [SQLite WAL 并发语义](https://www.sqlite.org/wal.html#concurrency) | 使用本地文本模型时先试单会话小批量，再调算子线程和外层进程，观察峰值内存。若使用 SQLite 实验账，工作线程只交结果，协调器短事务封存。监控写锁等待后再决定是否需要改存储。 |

估算远程调用的起测档位时，可以先算账户的持续吞吐。设该实验每分钟可分得 `R` 个请求、`M` 个 token，按供应方口径预计单次占 `k` 个 token，平均响应花 `L` 秒。稳定负载下，每秒可派发约 `min(R, M/k) / 60` 个请求，乘以 `L` 即为大致需要同时在途的请求数。实测时为突发流量、响应波动和共享账户的其他请求留出余量。该估算用于选择试验档位，实际以服务方限额和计时为准。[限额维度与计量](https://developers.openai.com/api/docs/guides/rate-limits)

## 在三场流程里检验收益

假设一个开盘场冻结了 6 只证券，且启用了两个独立盲评视角。各自输入齐备后，共有 12 个可以同时等回复的请求。4 个调用位置在各次耗时相等、配额充足时可分 3 轮完成这一步。选题中的追问、统一分配的 8 个补证名额和报告封存仍有各自的先后顺序。这个算例说明可重叠的是哪段等待，实际整季耗时需要计时。[日常分析与三场排期](../../../docs/design.md)

- **找出最长的等待链。** 分别计下载、索引、模型排队及响应、特征计算、封存和评分的起止。串行与并行使用同一日期范围、同一机器、模型等级、预算、超时规则和资料完整度，分列冷归档、新推理、封存响应重放。报告实际并发、总耗时、每场交卷耗时的中位数与第 95 百分位、429 次数、token、费用和内存峰值。线程从 1 调到 2、4 后，若限流等待增加且吞吐持平，保留较低档。[速率限制](https://developers.openai.com/api/docs/guides/rate-limits)
- **确定性重放。** 原件可按内容摘要共享。派生缓存绑定资料清单、截止、水位、可用通道和计算版本，模型响应还须匹配实验组、模型、提示、工具权限、可见经验和完整请求。按封存响应及原到达顺序重放，覆盖乱序返回、两个线程争最后一个补证名额、重启后重试和未来缓存已预热。逐格比对可见证据、完整模型请求、截止判定、冻结名单、预测、覆盖及评分。同一逻辑任务只提交一次，实际调用和费用逐笔留痕。回执不明时先核对原请求，无法确认的尝试保留未知状态。[资料与预算合同](../../../docs/design.md)
