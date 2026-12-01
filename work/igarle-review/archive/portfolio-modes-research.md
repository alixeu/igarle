# 指数组合与个股组合的标的、证据和收益口径

扩大可选范围要分别解决三个问题。用户研究的对象是什么，账户实际能持有什么，到期用哪条时间序列验算。指数、基金份额和公司股份有不同的身份。组合成员也会变化，事后能查到的代码和申报不等于当时可用的证据。

## 指数、跟踪产品与可验证的结论

SEC 的表述是 “You cannot invest directly in a market index”。指数基金可能完整复制，也可能抽样持有成分；费用、交易成本和跟踪误差会让表现偏离指数。同一指数可以有多个产品。State Street 对 SPY 的目标写为费用前大致对应 S&P 500 的价格和收益表现；iShares 对 IVV 也列 S&P 500 为基准，并分别披露交易所、买卖价差和溢折价。基金市价、净值、指数点位分别有来源及其时刻。[1](#r1) [2](#r2) [3](#r3)

ProShares 将 TQQQ 的目标写为费用前三倍的**每日** Nasdaq-100 表现，并说明超过一天时结果可能显著偏离三倍。把普通路线更换为每日杠杆路线，改变了持有工具和题目。不同提供商或不同收益版本即使日常简称相近，也应分别识别。[4](#r4)

**设计落点。** 产品只纳入美股股票指数，以提供方编制方法及选样市场核定底层敞口；从跟踪该指数的美国交易所上市、美元交易的合格 ETF 中确认一条路线。海外、全球跨市场和非股票指数即使有美股挂牌 ETF，也按底层敞口排除。保存提供商、指数身份、收益变体、币种、ETF 身份、投资目标和生效时间。指数环境可研究；主预测、执行和证券成绩始终用所选 ETF。可使用官方指数序列另行评价指数判断。没有合格产品时保留观察；没有指数行情授权时保留缺口。指数价格收益、含分红的指数收益、ETF 拆股可比价格收益及账户经济权益各有专列。只有同窗、同币种、同收益处理的序列才计算跟踪差；跟踪误差若展示，采用事前固定频率、样本窗及年化因子，对各期收益差取标准差。

## 普通股身份、时间和公司事件

Nasdaq 的上市目录定义证券名称、测试证券标志、部分文件中的 ETF 标志和文件生成时刻。Alpaca 的资产清单按资产类、交易所、代码组织，个人 Paper 的单资产接口支持按 ID 或 symbol 查询。两者回答的是不同问题。`us_equity` 或 `ETF=N` 单独不足以证实普通股。SEC 的 Alphabet submissions 同一发行人列有包括 GOOGL 和 GOOG 在内的多个代码，足以说明发行人身份不能充当一只股票的价格键。[5](#r5) [6](#r6) [7](#r7)

SEC 将 10-K、10-Q 分别定义为年度和季度报告，并说明非美国公司通常使用不同表格。8-K 的第 2.02 项涉及经营业绩，业绩新闻稿及其后会议可能先于完整定期报告。Microsoft 的公开 submissions 数据分别提供 `accessionNumber`、`reportDate`、`filingDate` 和 `acceptanceDateTime`。这些字段可用于识别文档和受理时间；财季期末、新闻稿发布时间、EDGAR 受理、系统实际取得及用于当场分析是不同事实。[8](#r8) [9](#r9) [10](#r10)

**设计落点。** 在同一发行人下记录证券、股份类别、主上市地、代码有效区间及企业事件继承关系。每格绑定美国交易所上市、美元交易的具体普通股类，每份申报绑定发行人和文档版本。上市地与证券类型是准入依据。发行人注册地仅作身份信息；仅境外上市、美国 OTC 报价和 ADR 分别按适用的市场或类型规则排除。若公司投资者关系页先公开了可核实的数字，保存原文和时间证据，仅使用该版本已披露内容；不能提前借用后来申报的附注。修订报告保留独立的披露时间与编号。披露类型或发布时间不能确认时，受影响的研究格写明原因，其他可核实的证券继续出报告。

## 当时的成分与后来消失的证券

CRSP 的美国股票数据产品明确涵盖 active and inactive securities，证券永久标识可跨代码或名称变更使用。Nasdaq 目录的生成时间能说明那份文件的新鲜度，不能据此重建任意一天当时可见的上市状态。Nasdaq Trader 的当前停牌页面明示时间为 ET，同时提供历史查询入口。Alpaca 的公司行动接口列有拆股、现金或股票并购、分拆、改名等事件，并明示不保证事件记录创建时间。[5](#r5) [11](#r11) [12](#r12) [13](#r13)

FTSE Russell 为 2026 年 12 月调样列出了不同的时点：10 月 30 日排序，11 月 13 日起发布初步名单，计划于 12 月 11 日美股收盘后生效。以本次核查日 11 月 26 日为例，已公布的候选变动可进入研究证据；若筛选条件是「当前指数成分」，仍须使用当日有效的成分名单。[15](#r15)

**设计落点。** 选样冻结候选、落选、排序、快照及生效时间。新股可以入研究名单但缺历史的比较显示不可估。退市股保留老题和资金权益。并购终止旧证券时，若原合同规定的终点失去可比价，原格不可评分；可证的现金、换股对价和待结权益仍进入经济账。对来源延迟、合并重复和代码复用，分别以可得时刻、事件身份和股份身份核对。指数提供方的成分文件、基金持仓及券商可交易目录不能互相推导；未取得历史许可的规则回放显示缺口。

## 执行能力与方案取舍

Alpaca Paper 公开规则明确排除分红、市场冲击、订单排队等因素。个人 Trading API 的当前资产／时段资格和报价订阅仍须按账户、标的和时点核实。公开发行人页面只能确认产品目标，无法替用户确认能否在指定账户成交。[6](#r6) [14](#r14) [券商与交易日历核查](./broker-and-market-calendar.md)

| 产品决定 | 采用的做法 | 代价与适用范围 |
|---|---|---|
| 指数用什么作为主预测 | 记录所选 ETF 的可比市价，对指数本身另开可选观察题 | 多维护一层映射，用户可以逐格看见预测和 Paper 持有的是同一份额。变更跟踪产品从下一期生效 |
| 怎样开放标的 | 手选与可复现筛选共用美股市场、底层敞口与证券类型校验；持久化每期名单，按证券及期限计数 | 每次选样需保存资料和排除理由。只有今天的成分表时，旧时期的回放无法完整验证 |
| 两种模式如何用钱 | 执行起步阶段仅绑定 1 个个人 Paper 账户且同时只允许 1 个活跃组合下单，另一模式并行研究或影子；双账户并行执行留作高阶扩展 | 单账户起步显著降低个人维护与对账复杂度；切换绑定组合须先停发、核清旧仓与在途单并显式归属旧持仓 |
| 业绩如何比较 | 两种模式先对各自原仓，再对事前锁定的宽基、行业或 ETF 篮子、现金与当期等权 | 需要保存基准版本及分红、整股和费用假设。样本及窗口不共同时只并排展示 |

## 一手来源

公开资料核对日为 2026 年 11 月 26 日。产品页面与目录均可变化。报告采用其字段或机制，未据此声称取得历史数据、再分发授权或特定账户权限。

<a id="r1"></a>1. SEC Office of Investor Education and Assistance，2018-08-06。[Investor Bulletin: Index Funds](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-26)

<a id="r2"></a>2. State Street，投资目标与费前基准。[SPDR S&P 500 ETF Trust](https://www.ssga.com/us/en/intermediary/etfs/state-street-spdr-sp-500-etf-trust-spy)

<a id="r3"></a>3. iShares，基准、基金份额和市场特征。[iShares Core S&P 500 ETF](https://www.ishares.com/us/products/239726/ishares-core-sp-500-etf)

<a id="r4"></a>4. ProShares，Daily Target 与多日持有说明。[UltraPro QQQ](https://www.proshares.com/our-etfs/leveraged-and-inverse/tqqq)

<a id="r5"></a>5. Nasdaq Trader，证券和时间戳字段。[Symbol Directory Definitions](https://www.nasdaqtrader.com/trader.aspx?id=symboldirdefs)

<a id="r6"></a>6. Alpaca，个人 Trading API 资产清单及查找。[Get Assets](https://docs.alpaca.markets/us/reference/get-v2-assets-1) · [Get an Asset by ID or Symbol](https://docs.alpaca.markets/us/reference/get-v2-assets-symbol_or_asset_id)

<a id="r7"></a>7. SEC EDGAR，Alphabet 发行人记录中的 `tickers`。[Alphabet submissions](https://data.sec.gov/submissions/CIK0001652044.json)

<a id="r8"></a>8. SEC Investor.gov，2021-01-25，企业经营、风险和定期报告。[How to Read a 10-K/10-Q](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/how-read)

<a id="r9"></a>9. SEC Investor.gov，Item 2.02 与业绩新闻稿。[How to Read an 8-K](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins/how-read-8)

<a id="r10"></a>10. SEC EDGAR，Microsoft 的 submissions 记录及近期文件时间字段。[Microsoft submissions](https://data.sec.gov/submissions/CIK0000789019.json)

<a id="r11"></a>11. Morningstar/CRSP，活跃和非活跃证券及永久标识。[CRSP US Stock Databases](https://indexes.morningstar.com/research-data-products/crsp-us-stock-databases)

<a id="r12"></a>12. Nasdaq Trader，停牌时间与历史入口。[Trading Halts](https://www.nasdaqtrader.com/Trader.aspx?id=TradeHalts)

<a id="r13"></a>13. Alpaca，公司行动类型、处理日期与延迟声明。[Corporate Actions](https://docs.alpaca.markets/us/reference/corporateactions-1)

<a id="r14"></a>14. Alpaca，Paper 撮合与未模拟项目。[Paper Trading](https://docs.alpaca.markets/us/docs/paper-trading)

<a id="r15"></a>15. FTSE Russell，2026 年 12 月美国指数重构的排序、预告、更新与计划生效日期。[Russell US Indexes Reconstitution](https://www.lseg.com/en/ftse-russell/russell-reconstitution)
