# igarle · 券商与交易日历核查

核查日为 **2026-11-26**。适用范围为两类组合持有的美国交易所上市、美元交易且跟踪美股股票指数的合格 ETF 份额，或在同一市场上市并以美元交易的普通股份额、美元现金，以及 Alpaca 个人 **Trading API 的 Paper 环境**。资料来自券商与交易所公开文档，本次未登录、调用账户接口或提交订单。下文 ET 以 `America/New_York` 解释，北京时间以 `Asia/Shanghai` 换算。

## 动态成员如何接入 Paper

指数组合交给券商的是已确认的 ETF 资产 ID，个股组合交给券商的是已确认股类的资产 ID。每次校验绑定组合的专用账户、符号有效区间和当期资产状态；隔夜资格另查。证券分类还要结合上市目录、发行人或基金目标文件。指数组合须同时通过 ETF 上市/币种检查和底层美股股票指数检查。美国交易所挂牌且券商标为可交易的海外、全球或非股票指数 ETF 仍超出本产品范围。个股组合须校验具体普通股类的美国上市身份，排除 ADR 和 OTC。类型未确认可进入人工核对，进入目录或能返回报价均不能自动生成订单。股票并购、分拆、注销或改名按原股份、对价与继承股份分别核实；账户实际活动与研究经济权益对账，明确给付前的应收及不可估部分。证据和服务覆盖见[双模式调研](./portfolio-modes-research.md)。

## 2026 年感恩节怎样运行

**11 月 26 日周四，美股常规盘休市。11 月 27 日周五，常规盘为 09:30–13:00 ET，即北京时间 11 月 27 日 22:30 至 28 日 02:00。** 用常规收盘价生成信号的流程，周四跳过日线，周五改用 13:00 收盘；等数据源给出该时段完整数据后再运行。收盘后才生成的信号，其首个可用常规盘是 11 月 30 日周一 09:30 ET。若策略允许隔夜，须另外满足下述时段、标的和报价条件。[NYSE 年度日历][nyse] · [Nasdaq 11 月 13 日交易公告][nasdaq] · [Nasdaq 11 月 11 日 UTP/SIP 公告][utp]

| 美东时段 | 北京时间 | 对两类组合的含义 |
| --- | --- | --- |
| 11/25 周三 20:00 起 | 11/26 周四 09:00 起 | 原应归入周四交易日的隔夜盘取消。周四也没有常规盘。 |
| 11/26 周四 20:00–11/27 周五 04:00 | 11/27 周五 09:00–17:00 | 按 Alpaca 假期规则，恢复归入**周五交易日**的 8 小时隔夜盘。此规则不证明任一具体证券当晚可成交。 |
| 11/27 周五 04:00–09:30、09:30–13:00 | 11/27 周五 17:00–22:30、22:30–11/28 周六 02:00 | 依次为盘前、常规盘。13:00 是股票及 ETF 份额的常规收盘，13:15 是部分期权的例外。 |
| 11/27 周五 13:00 后 | 11/28 周六 02:00 后 | Nasdaq 主市场和 NYSE Arca 的延长时段在 17:00 ET 结束。Alpaca **Broker API** FAQ 的感恩节例子写明周五盘后不开；个人 Trading API/Paper 的实际截止时间未获当日专门公告确认，igarle 不预排这段交易。 |

**可直接引用。** Nasdaq UTP 公告的提前收市栏列出 “9:30 a.m. to 1:00 p.m.”。Alpaca Trading API 写明 “the overnight session runs for a full 8 hours on market half-days”；其 Broker API FAQ 明确举例，“the overnight session will be closed on the Wednesday evening before US Thanksgiving (8:00 PM ET) and will resume on Thursday evening at 8:00 PM ET.” 周五的隔夜盘指周四夜里开始的那一段。[Nasdaq UTP 公告][utp] · [Alpaca Trading API 24/5，11 月 24 日更新][overnight] · [Alpaca Broker API 24/5，同日更新][broker-overnight]

**运行时日历。** `GET /v2/calendar` 文档给出交易日期和实际 `open`、`close`，并注明 “taking into account early closures”；当前文档覆盖 1970–2029 年。`GET /v2/clock` 提供当前时间、是否开市和下一次开收盘。用交易所日历核对常规盘，关键截止点相对当日 `close` 计算；用券商对应时段规则判断盘前、盘后、隔夜。夜间收到报价并不能证明 Paper 可下单。两份日历不一致时保留差异并暂停该时段新单。[Alpaca US Market Calendar，4 月 20 日更新][calendar] · [US Market Clock，同日更新][clock] · [Nasdaq 交易公告][nasdaq]

## Paper 账户、现金与订单

| 核实事项 | igarle 的执行含义 |
| --- | --- |
| Paper 使用独立凭据，交易基址为 `https://paper-api.alpaca.markets`。Paper 规格允许融资和卖空，`GET /v2/account` 分列 `cash`、`buying_power`。 | 固定 Paper 交易主机；现金仓位按美元记账，无须对「现金」下单。若流程规定全额现金买入，以现金余额扣除在途买单占用后约束预算，并受券商可买额限制；卖单以已持有且未被占用的份额为上限。`cash` 字段定义为 “Cash Balance”，不能由此推断账户类型或已结算资金。 [Paper Trading，7 月 7 日更新][paper] · [Get Account][account] · [购买力与订单][orders] |
| Paper 根据实时价格模拟撮合。文档称 “all orders submitted in paper trading will be matched against the best available current market price (NBBO).” 模型不按 NBBO 挂单量限制订单数量，也不模拟队列位置、延迟滑点、市场冲击和分红。 | 用 Paper 成交回报记录模拟成交，保留输入行情来源；不能从 IEX 单场报价重建每次模拟成交，也不能用 Paper 大额成交证明市场深度。 [Paper Trading][paper] |
| `accepted` 表示已收到，`partially_filled` 表示部分成交，`pending_cancel` 表示正在撤单。未成交买单持续占用购买力。 | 下单前持久化稳定的 `client_order_id`；超时先按该 ID 查订单，按成交增量记账并对齐持仓，再处理余量。撤单回执和部分成交都须保留，等确认终态再释放剩余占用。 [Placing Orders，11 月 24 日更新][orders] · [Working with Orders，8 月 18 日更新][working-orders] · [Account Activities，10 月 16 日更新][activities] |
| Alpaca 的订单生命周期把 `done_for_day`、`pending_cancel` 和 `canceled` 各列为不同状态。`pending_replace` 等待替换时会拒绝撤单请求，`replaced` 对应替换或公司行动引起的更新。 | 等待期间核原单、替换链及已成份额。查清哪笔仍有效后由有权人处置余量，直到终态凭据齐全才释放未成占用。发送超时继续查同一个客户订单号。 [Placing Orders][orders] · [Get Order by Client Order ID](https://docs.alpaca.markets/us/reference/getorderbyclientorderid) |

## 常规、延长和隔夜时段

截至核查日，普通完整交易日的盘前为 04:00–09:30 ET、常规为 09:30–16:00、盘后为 16:00–20:00；隔夜为上一自然日 20:00 至交易日 04:00，每周从周日晚上开始。隔夜成交按接下来的交易日归属，Alpaca 给出的例子是周一 21:00 成交、周二为交易日、周三按 T+1 结算。在系统里分别保存实际成交时间和交易日；两者跨日时尤其重要。[Alpaca Trading API 24/5][overnight] · [NYSE 交易时段][nyse]

| 订单情境 | 官方证据与设计取舍 |
| --- | --- |
| 常规盘专用 | `extended_hours` 默认为 `false`。普通 `day` 单在有效交易日常规盘执行；收盘后提交可排到下一交易日。需要当日执行的意图在本地设最晚提交时间，避免跨日意外释放。 [Create an Order，5 月 27 日更新][order-api] · [Placing Orders][orders] |
| 整股扩展/隔夜 | `extended_hours=true`，`type=limit`，给出 `limit_price`。个人 24/5 专页现写 “The only TIF currently supported is `day` and `gtc`.” 下单接口和下单指南同样写 DAY/GTC，不能把隔夜一概写成仅 DAY。普通完整交易日的隔夜 DAY 单可留到当天盘前、常规和盘后，通常 20:00 ET 到期；GTC 专页写 90 天到期，公司行动可能使其提前取消。若策略只允许某个短窗口，窗口末尾须主动撤余量并核实结果。 [Trading API 24/5][overnight] · [Create an Order][order-api] · [Placing Orders][orders] |
| 碎股或按金额 | 碎股交易指南明确写 `time_in_force=day`，并说明 `qty`、`notional` 同传会被拒绝；下单接口的 `qty`/`notional` 字段说明仅列出 market + DAY 用法，Broker API 的隔夜 FAQ 又列出部分 fractional GTC 组合。不能把机构伙伴矩阵套给个人 Paper。设计基线可选**整股限价 DAY**；若要用碎股、按金额或碎股 GTC，须逐一核实目标账户的具体组合。 [Fractional Trading，11 月 24 日更新][fractional] · [Create an Order][order-api] · [Broker API 24/5][broker-overnight] |
| 逐标的资格 | 个人 Trading API 专页说明隔夜默认启用且可关闭。使用个人接口 `GET /v2/assets/{symbol_or_asset_id}` 复核每只拟交易证券的 `status`、`tradable`、必要时 `fractionable`，并查看 `attributes` 中的 `overnight_tradable` 和 `overnight_halted`。停牌时系统仍可能返回 `accepted` 并将单挂起。具体资产的当日返回值需在获准账户逐笔复核。 [Trading API Asset 接口，5 月 27 日更新][asset] · [Trading API 24/5][overnight] |

`E` 是经日历核验的常规收盘，研究单的提交与存续截止 `W` 见主文 §6.2。发前须具独立撤单授权，到 `W` 撤余并持续核对原单，分别保留本地出站、券商受理、撤余请求、执行与回报时刻。撤中成交按执行时刻核窗，迟成照实入账。到期退出和保护性减仓用各自提交窗及授权。碎股与扩展/隔夜执行留作高阶验证分支。 [Placing Orders][orders] · [产品设计 §6.2](../../../docs/design.md)

**后续生效日。** Alpaca 在 11 月 24 日更新的 **Broker API** 公告中预告 2026-12-06 NMS 交易所加入隔夜交易、NMS 每日 20:00–21:00 ET 维护。公告亦说明 ATS 与 NMS 数据流仍分开。该计划不能回填至感恩节周；覆盖 12 月之后时应复核个人 Paper 路由与实际时段，避免把 NMS 暂停直接套给所有 ATS。[Alpaca 23/5 变更公告][nms]

## 行情、公司行动与收益

| 事项 | 已核实的限制 | 对数据和收益计算的影响 |
| --- | --- | --- |
| 日间行情 | Paper Only 页写仅有 IEX 行情权益。套餐页明确 Basic 美股实时覆盖为 IEX，Algo Trader Plus 覆盖全美交易所。无实时 SIP 订阅时，FAQ 要求历史 SIP 查询的 `end` 至少早于当前 15 分钟；最新 SIP 端点需要相应订阅。 | 固定并记录 `feed`、数据时间和取得时间。IEX 的收盘、量能可能与综合行情不同。若在 13:00 ET 早收盘后要用免费历史 SIP，至少留出 15 分钟并检查数据覆盖；只有 IEX 时明示 IEX 口径。 [Paper Trading][paper] · [Market Data Plans，11 月 24 日更新][market-data] · [Market Data FAQ，9 月 21 日更新][data-faq] |
| 隔夜行情 | 个人 24/5 专页对免费计划写明 `feed=overnight` 的最新报价为实时**指示价**、最新成交延迟 15 分钟；历史 Bars/Quotes/Trades 使用 `feed=boats`，免费历史数据延迟 15 分钟。付费计划列出 BOATS 最新报价、最新成交和历史端点。 | 按端点和套餐选择 feed，单独记录指示价、延迟和实际权限。隔夜行情权限与日间 SIP、下单权限分别验证；依赖实时报价的路径若只收到延迟/指示行情，应跳过该信号或按已声明的模拟规则处理。 [Trading API 24/5][overnight] · [Real-time Stock Data，11 月 24 日更新][stream] |
| 拆股、分红与基金分配 | 新行情接口 `GET /v1/corporate-actions` 可查正向/反向拆股、现金分红及资本利得分配。默认 `data_quality=complete` 排除部分未处理且字段不全事件，可显式查询 `all`；日期筛选按 `process_date`，结果分页。官方原文为 “Currently Alpaca has no guarantees on the creation time of corporate actions.” 旧 Trading API 公告接口已弃用。 | 按冻结成员、在途单及仅管理旧仓的证券身份与历史代码滚动回查、翻页、按事件 ID 去重并接收修订。分别记录发现时间、处理日、除权日和支付日等可用字段。空响应不能证明没有待处理事件；异常价格跳变应先核实拆股再决定能否发单。 [Corporate Actions，5 月 27 日更新][actions] · [旧公告接口，同日更新][old-actions] |
| 复权与账户收益 | 股票 Bars 的默认 `adjustment=raw`；`split` 按拆股调整历史价格与成交量，`dividend` 调整现金分红价格，`all` 包含拆股、分红及分拆。Paper 明列不模拟 “Dividends”；通用账户活动枚举里有 `DIV`，不构成 Paper 派现承诺。 | 执行与对账使用当时的未复权价格及实际持仓；策略收益明确复权口径。若展示含分红总回报，单列研究账本，同一分红只能计一次。只按 Paper 实际活动更改可买现金；对拆股导致的份额、成本或挂单变化进行对账。 [Historical Bars，5 月 27 日更新][bars] · [Paper Trading][paper] · [Account Activities][activities] |

**面向未来实盘迁移的结算与保证金制度核查（进阶阶段同步落地影子账）。**
- **SEC T+1 与现金账户 GFV**：美股自 2024-05-28 起按 T+1 交割；现金账户用未交割卖款同日买入并在卖款交割前卖出可触发 Good Faith Violation。影子账本分记已结算现金、未结算卖款与在途占用并标注潜在 GFV。[SEC T+1][sec-t1]
- **IRS 30 天 Wash Sale**：应税账户亏损卖出前后 30 个日历日内回补实质相同证券会递延当期亏损抵税；高频 1–3 日调仓需同步记录税后影子收益。[IRS Pub. 550][irs-wash]
- **2026 SEC 日内保证金新规（91 FR 20729）替代旧 $25,000 PDT**：截至 2026-11-26，SEC 已批准以日内保证金标准替代 FINRA 旧 Rule 4210 的 $25,000 PDT 门槛（监管通知发布后 45 日生效，券商享有 18 个月分阶段切换窗口），Alpaca 已上线 Intraday Margin 与 1× 保证金说明。系统按账户与日期持久化 `margin_regime`（`CASH | LEGACY_PDT_25K | INTRADAY_MARGIN_2026`），不在 Paper 阶段假设实盘保证金规则一致。[SEC 91 FR 20729][sec-margin] · [Alpaca Intraday Margin][alpaca-margin]

**公开资料仍不能确定的账户事实**包括所选 ETF 和普通股当晚的可交易与停牌状态、账户设置和行情订阅、11 月 27 日 13:00 后个人 Paper 是否接单与能否成交，以及特定拆股在该账户的实际处理时间。验收时分别保留资产快照、订阅/feed 结果、订单回报和账户活动；公开市场日历可独立核实常规开收盘。

[nyse]: https://www.nyse.com/trade/hours-calendars
[nasdaq]: https://www.nasdaqtrader.com/TraderNews.aspx?id=ETA2026-69
[utp]: https://www.nasdaqtrader.com/TraderNews.aspx?id=UTP2026-34
[calendar]: https://docs.alpaca.markets/us/reference/legacycalendar
[clock]: https://docs.alpaca.markets/us/reference/legacyclock
[paper]: https://docs.alpaca.markets/us/docs/paper-trading
[account]: https://docs.alpaca.markets/us/reference/getaccount-1
[orders]: https://docs.alpaca.markets/us/docs/orders-at-alpaca
[order-api]: https://docs.alpaca.markets/us/reference/postorder
[working-orders]: https://docs.alpaca.markets/us/docs/working-with-orders
[activities]: https://docs.alpaca.markets/us/docs/account-activities
[overnight]: https://docs.alpaca.markets/us/docs/245-trading-for-trading-api
[broker-overnight]: https://docs.alpaca.markets/us/docs/245-trading
[fractional]: https://docs.alpaca.markets/us/docs/fractional-trading
[asset]: https://docs.alpaca.markets/us/reference/get-v2-assets-symbol_or_asset_id
[nms]: https://docs.alpaca.markets/us/docs/nms-exchanges-235-overnight-dec-6-2026
[market-data]: https://docs.alpaca.markets/us/docs/about-market-data-api
[data-faq]: https://docs.alpaca.markets/us/docs/market-data-faq
[stream]: https://docs.alpaca.markets/us/docs/real-time-stock-pricing-data
[actions]: https://docs.alpaca.markets/us/reference/corporateactions-1
[old-actions]: https://docs.alpaca.markets/us/reference/get-v2-corporate_actions-announcements-1
[bars]: https://docs.alpaca.markets/us/reference/stockbars
[sec-t1]: https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/new-t1-settlement-cycle-what-investors-need-know-investor-bulletin
[irs-wash]: https://www.irs.gov/publications/p550#en_US_2025_publink100010601
[sec-margin]: https://www.federalregister.gov/d/2026-07485
[alpaca-margin]: https://docs.alpaca.markets/us/docs/the-intraday-margin-rule
