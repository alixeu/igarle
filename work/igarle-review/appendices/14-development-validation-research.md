# 一次历史回测能验证什么

核查日期为 2026-12-01。一次回测可以回答“给定这些输入和成交假设，这版程序在这段历史上产生了什么”。如果运行前已有独立写明的期望值，还能判断这条路径是否发生回归。要判断系统有没有偷看未来、能不能外推到未来、订单能否按所报价格成交，各自需要不同的对照证据。以下六个产品或框架和一篇原始研究给出了具体例子。

LEAN 和 Freqtrade 的维护方仓库可见测试代码，Qlib 公开了研究配置和任务生成器。TradingView、NinjaTrader 和 Alpaca 的资料说明开发者或用户可调用的模拟行为。各厂商完整的内部发布门槛、测试覆盖率及每次上线是否执行这些检查，仍缺乏公开证据。下文数值取自固定源码声明或官方示范，本文只核查资料，未运行 Igarle 或复跑厂商用例。

## 1. QuantConnect / LEAN 用固定订单检验程序改动

公开回归用例 `BasicTemplateAlgorithm` 订阅 SPY 分钟线，日期固定为 2013-10-07 至 10-11，初始现金 100,000 美元，空仓时把目标仓位设为 100%。维护方写入的期望值包括 3,943 个数据点、1 笔订单、3.44 美元费用、期末权益 101,691.92 美元，以及整份订单列表的散列值。测试入口把期望统计传给本地回测，并核对数据点数。执行器逐项检查统计键和值。对一次回测而言，总收益相同仍可能掩盖订单变化，订单散列提供了独立于总收益的对照项。即使全部吻合，得到的也是这五个交易日、该输入与该算法的回归证据。[固定输入与持仓逻辑](https://github.com/QuantConnect/Lean/blob/c1c7ef32ed2cbcf65c7b81ad73d7f70bce97a3fb/Algorithm.CSharp/BasicTemplateAlgorithm.cs#L29-L61) · [期望值](https://github.com/QuantConnect/Lean/blob/c1c7ef32ed2cbcf65c7b81ad73d7f70bce97a3fb/Algorithm.CSharp/BasicTemplateAlgorithm.cs#L75-L123) · [回归入口](https://github.com/QuantConnect/Lean/blob/c1c7ef32ed2cbcf65c7b81ad73d7f70bce97a3fb/Tests/RegressionTests.cs#L30-L69) · [逐项断言](https://github.com/QuantConnect/Lean/blob/c1c7ef32ed2cbcf65c7b81ad73d7f70bce97a3fb/Tests/AlgorithmRunner.cs#L275-L306)

LEAN 处理美股收盘市价单时，若订阅了逐笔数据（tick），会优先找主上市交易所带 `OfficialClose` 或 `ClosingPrints` 条件的成交。缺标记时可退回其他 tick，并留下说明。若订阅的是成交 K 线（TradeBar），则读取该线的收盘价。模型随后考虑滑点，并假设全量成交。对按第三个交易日收盘核算的美股预测，主上市交易所带标记的成交可以定位市场参考价，普通 K 线收盘只能提供代理估值。要确定个人账户的实得价，还需要券商成交回报。[收盘价来源与回退分支](https://github.com/QuantConnect/Lean/blob/c1c7ef32ed2cbcf65c7b81ad73d7f70bce97a3fb/Common/Orders/Fills/EquityFillModel.cs#L641-L695) · [滑点及成交量假设](https://github.com/QuantConnect/Lean/blob/c1c7ef32ed2cbcf65c7b81ad73d7f70bce97a3fb/Common/Orders/Fills/EquityFillModel.cs#L697-L727)

## 2. Freqtrade 用两种对照查两类时序错误

**前视偏差。** 回测开始时完整 K 线表已在内存。维护方的五分钟测试策略在一个分支用 `close.shift(-10)` 读取后十根 K 线的收盘价，另一个分支只取前十根。公开的 `lookahead-analysis` 先跑完整基线，再围绕单个已触发的进出场信号、单个交易对截断重跑，比较指标值与信号位置。基线交易过少会取消分析，未触发的分支也得不到检查。单交易对与完整候选集的横截面排名本来就可能不同，官方为此列出误报条件。对个人选股产品，收紧未来数据、同时保留该时刻的整个候选集，才能把“见过未来”与“换了排名对手”区分开。[维护方的带偏差与对照分支](https://github.com/freqtrade/freqtrade/blob/e0ccc1c9e514cd6fa7720ccc632f1160ae872e3c/tests/strategy/strats/lookahead_bias/strategy_test_v3_with_lookahead_bias.py#L18-L51) · [基线与截断比较](https://github.com/freqtrade/freqtrade/blob/e0ccc1c9e514cd6fa7720ccc632f1160ae872e3c/docs/lookahead-analysis.md#L45-L59) · [漏检与横截面误报](https://github.com/freqtrade/freqtrade/blob/e0ccc1c9e514cd6fa7720ccc632f1160ae872e3c/docs/lookahead-analysis.md#L98-L112)

**预热长度。** `recursive-analysis` 固定结束时刻，改变送入指标的历史长度，与长历史基准的最后一行比较。文档示例中，30 期 RSI 在 20 根预热时无法计算，在 40 根时相对基准低 6.025%，80 根时反而高 0.612%。工具只比较末行指标，交易阈值有没有被穿越还需查决策。即使输入全属于过去，长历史一次回测与真实冷启动也可能给出不同的信号。这套诊断源于加密交易框架，可借用其对照方法，美股交易时段及成交参数须另取证。[官方示例表及检查边界](https://github.com/freqtrade/freqtrade/blob/e0ccc1c9e514cd6fa7720ccc632f1160ae872e3c/docs/recursive-analysis.md#L46-L74)

## 3. TradingView 用同一组限价单展示 K 线内部的路径歧义

Pine 官方示例用 `NASDAQ:MSFT` 周线，设定下单时间阈值为 2024-04-08，同时创建买入及出场限价单。默认模拟器根据开盘更靠近最高价还是最低价推定高低点顺序。示例中买入周的开盘更靠近最高价，模拟路径为“开 → 高 → 低 → 收”，直到数周后才卖出。开启 `use_bar_magnifier` 后，同一案例取日线判定周内路径，模拟买入和卖出发生在同一周。更细周期最多可请求 200,000 根 K 线，早期缺覆盖的部分仍采用默认假设。[默认路径与跳空规则](https://www.tradingview.com/pine-script-docs/concepts/strategies/#broker-emulator) · [微软案例、两段脚本与覆盖上限](https://www.tradingview.com/pine-script-docs/concepts/strategies/#adjusting-historical-bar-detail)

对一次盘中回测，如果涨跌两道触发价都落在同一根 K 线的最高与最低之间，四个价格通常不足以还原先后顺序。在上述案例中，从周线细化到日线就改变了退出日期。解释单笔收益时，须知道那一笔用了哪种粒度，细周期在哪一天有覆盖。用户订单的排队位置和实得数量还需要订单记录。[微软案例的逐图对照](https://www.tradingview.com/pine-script-docs/concepts/strategies/#adjusting-historical-bar-detail)

## 4. NinjaTrader 将行情顺序与订单处理分开说明

NinjaTrader 8 的 Market Replay 文件把同一合约或证券的一级行情与二级深度事件一起保存，时间精度受数据提供方制约。另一种 Historical 播放只用历史 tick，没有二级深度。当数据提供方未附当时的买卖报价时，软件用最近成交价或在附近随机偏一档来模拟报价。播放控件还能从所选时刻才开始使用 Market Replay，此前用历史数据，或从滑块起点逐日播放录制事件。两种起点处理对依赖逐笔顺序的策略具有不同含义。[Playback 数据与报价模拟](https://static.ninjatrader.com/support/helpGuides/nt8/playback.htm#UnderstandingHowThePlaybackWorks) · [播放起点选项](https://static.ninjatrader.com/support/helpGuides/nt8/playback.htm#HowToWorkWithReplayData)

即使使用录制的市场事件，`Playback101` 也同步、立即处理订单，省去网络延迟。一次回放可检查“程序收到报价更新后是否才发出提示”，还原用户本单在交易所的排队位置或真实往返延迟则需要另外的订单记录。仅凭“逐笔回放”这个标签，甚至无法判断报价是历史记录还是模拟值。[订单处理与数据来源差异](https://static.ninjatrader.com/support/helpGuides/nt8/playback.htm#UnderstandingHowThePlaybackWorks)

## 5. Microsoft Qlib 用日期区分拟合、选型和时间外检验

公开的 LightGBM + Alpha158 配置将数据处理器的拟合截止设为 2014-12-31。训练段为 2008-01-01 至 2014-12-31，验证段为 2015-01-01 至 2016-12-31，测试段为 2017-01-01 至 2020-08-01。配置把信号输出、信号分析和组合分析写成独立记录，组合回测只取测试段。原例使用中国沪深 300 与本地市场成本参数，可迁移的是时间划分与记录方式，原例没有给出美股收益证据。[市场、拟合截止与回测口径](https://github.com/microsoft/qlib/blob/54355232463878d2eebb91fe0ee5fa7fa1f5976c/examples/benchmarks/LightGBM/workflow_config_lightgbm_Alpha158.yaml#L1-L30) · [训练、验证、测试和记录](https://github.com/microsoft/qlib/blob/54355232463878d2eebb91fe0ee5fa7fa1f5976c/examples/benchmarks/LightGBM/workflow_config_lightgbm_Alpha158.yaml#L45-L71)

日期切开后还要看标签何时揭晓。该处理器的默认标签用后第二个交易日收盘价除以后第一个交易日收盘价再减一。Qlib 另有滚动任务生成器，可扩展或滑动训练窗，并可用 `trunc_days` 相对测试起点截短其他区段，该参数默认为 `None`。因此只看配置中的日期，无法断定每个训练或验证起点的标签都在下一阶段开始前成熟。对 Igarle 的三交易日预测也是如此。反复查看同一测试段来选提示词，也会使该段实际参与选型，再跑同一段只能复核选定结果。[Alpha158 标签](https://github.com/microsoft/qlib/blob/54355232463878d2eebb91fe0ee5fa7fa1f5976c/qlib/contrib/data/handler.py#L149-L152) · [截断函数及默认参数](https://github.com/microsoft/qlib/blob/54355232463878d2eebb91fe0ee5fa7fa1f5976c/qlib/workflow/task/gen.py#L128-L169) · [窗口移动](https://github.com/microsoft/qlib/blob/54355232463878d2eebb91fe0ee5fa7fa1f5976c/qlib/workflow/task/gen.py#L206-L219) · [首次生成时按参数截断](https://github.com/microsoft/qlib/blob/54355232463878d2eebb91fe0ee5fa7fa1f5976c/qlib/workflow/task/gen.py#L286-L297)

## 6. Alpaca 明确给出 Paper 成交量的模拟边界

Alpaca Paper 依据实时行情模拟订单，订单不会送至真实交易所。官方规则写明按全国最佳买卖报价（NBBO）匹配，但不核订单数量是否超过 NBBO 显示数量。订单满足成交条件时，有 10% 的机会被随机分配部分成交量。官方还列明模拟省去了市场冲击、传输延迟引起的滑点、非立即可成交限价单的队列位置及股息。[Paper 与实盘的差异](https://docs.alpaca.markets/us/docs/paper-trading#paper-vs-live) · [数量、部分成交与匹配规则](https://docs.alpaca.markets/us/docs/paper-trading#rules-and-assumptions)

观察到一次 Paper 的部分成交，可以用这笔模拟回报检查应用是否更新了订单状态和持仓。要估计给定数量按该价成交的概率，还缺市场可用深度、排队及真实订单回执。Paper 使用实时输入，本身也无法作为任意过去一日的离线重放。[Paper 撮合规则](https://docs.alpaca.markets/us/docs/paper-trading#rules-and-assumptions)

## AI 投研另有一条时间边界

Glasserman 与 Lin 用原新闻标题和删除公司标识后的标题比较 GPT 情绪信号。在模型训练期覆盖的历史样本里，匿名标题表现反而更好。作者将此解释为其样本中公司背景知识对情绪判断的干扰超过提前获知后续回报的影响。这个结果仅针对论文中的模型、任务和样本。对 Igarle，一次用今天的模型读取旧新闻的回放，即使严格过滤了未来文档，仍无法隔离模型参数中已有的后续知识。要支持“当时可做出这条预测”，还要能核对当时可用的模型，或查到结果揭晓前已存下的原预测。[Glasserman 与 Lin，固定论文版本及作者摘要](https://arxiv.org/abs/2309.17322v1)
