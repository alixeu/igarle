# 美股个人 AI 投研与自动化竞品证据

**核查日为 2026-12-01。** 八个产品分别覆盖选股、因子研究、信号评分与自动交易。对 Igarle 首期最直接的参照是 TradingAgents 的决策后结算、Numerai Signals 的前瞻提交，以及 Trade Ideas 的盘中发现和信号历史。它们评的题目各不相同。只有把决策时点、证券范围、预测终点和基准对齐，才有可解释的胜负。

本次重新读取官网、官方帮助、官方人员公开答疑及指定版本源码。下文价格均为美元，按单个个人账户的公开报价列示。「已核」指读到条款、公式或实现。「厂商披露」指该方对数据、历史或执行能力的陈述。没有购买付费计划、提交参赛预测、逐笔复算曲线或取得客户成交单。Portfolio123 当前注册页的年价通过该网址的文本渲染读取，月价另从官方公布的原始价表图交叉核对。

## 个人成本与可替代环节

| 产品 | 月付 | 年付一次支付 | 对 Igarle 可替代的环节及购买条件 |
|---|---:|---:|---|
| Danelfin | Free $0，Plus $29，Pro $79，Elite $179 | Plus $264，Pro $708，Elite $1,608 | 三个月相对强弱评分、分项解释与标的发现。Pro 提供交易参考参数，Plus 起列有美券商持仓同步。[月价及权益](https://danelfin.com/pricing/monthly) · [年价](https://danelfin.com/pricing/annual) |
| Seeking Alpha Alpha Picks | 独立月付金额未核 | 独立订阅常规 $499，约合 $41.58/月 | 长线候选清单、理由、卖出通知与模型组合。帮助中心将其与另售的 Premium 分列。首年优惠和下期续订以届时条款为准。[独立年价](https://help.seekingalpha.com/how-does-the-bundle-work) · [交付内容](https://help.seekingalpha.com/what-is-alpha-picks) |
| Portfolio123 | Screener $35，Backtest $116，Portfolio $174，Ultimate $278，来自 2025-09 官方价表，当前月付结账额未核 | 同序 $300／$1,000／$1,500／$2,400，当前个人注册页核到 | 自定义因子、历史模拟、前向跟踪和账户执行。自定义排名从 Backtest 起，Live & Simulated Strategies 及另计费 AI Factor 从 Portfolio 起。第二数据区域加收基础价 40%。[现行个人套餐](https://www.portfolio123.com/sv/register/retail) · [官方月／年价表原图](https://community.portfolio123.com/uploads/default/original/2X/c/cb3fb85db17ae97c8d0716f612241c26365aeee0.png) · [价表日期与适用人群](https://community.portfolio123.com/t/upcoming-pricing-updates-consistent-discounts-easier-access/73726/10) |
| Composer by SoFi | Starter $0，Advanced $10，Pro 常规 $40 | Pro 常规 $384，折合 $32/月；Advanced 独立年价未核 | 自然语言建策略、回测、券商自动调仓。免费档可自动化一项策略，Pro 含 API。符合条款者在 2026-12-07 美东 23:59 前开通，Pro 首个账期可为 $20/月或 $192/年；续期按届时常规价。卖出监管费等另计。[档位及费用](https://www.composer.trade/pricing) · [活动期限、适用地区与续价](https://help.composer.trade/article/257-composer-pro-black-friday) |
| Trade Ideas / Holly | TI Premium $254 | $2,136，折合 $178/月 | 美股盘中扫描、实时多空信号、策略回测、模拟及券商下单。免费延迟行情不含 Holly。[Holly 的价格与权限](https://www.trade-ideas.com/features/ai-stock-picker/) · [套餐表](https://www.trade-ideas.com/pricing/) |
| Numerai Signals | 未见固定月费；评分可不质押 | 未见固定年费 | 为自带股票信号作外部前瞻评估。数据准备、计算由参赛者承担；自愿质押 NMR 可能获得奖励或损失质押资产。[参与方式](https://docs.numer.ai/numerai-signals/signals-overview) · [质押条款](https://docs.numer.ai/numerai-signals/staking) |
| TradingAgents v1.0.1 | Apache-2.0 代码无订阅费，模型、数据和计算另计 | 未核到组合服务的固定年价 | 多代理带源研究、决策留存与到期核算。可用已有 ChatGPT 订阅、第三方 API 或自托管模型。Tauric 标准账户按日分别给数据和 AI 积分，文档未给积分的美元换算。[版本与许可证](https://github.com/TauricResearch/TradingAgents/tree/v1.0.1) · [模型接入](https://github.com/TauricResearch/TradingAgents/blob/v1.0.1/docs/models.md) · [Tauric 用量](https://docs.tauric.ai/get-started/limits-and-usage) |
| Public AI Agents | 帮助页称使用 Agents 无需 Public Premium，未列 Agents 专项月费 | 未列专项年费 | 自然语言编排账户动作、授权和运行留痕。美国上市股票及 ETF 常规时段交易栏为 $0，特定路由、监管及账户费用另按费表，资格依账户而定。[Agents 费用与限制](https://help.public.com/en/articles/15435737-agents-sharing-pricing-and-limits) · [券商费表](https://public.com/disclosures/fee-schedule) |

## 方法、预测期限与记录的含义

### 1. Danelfin · 三个月相对评分已有公开前瞻切点

技术、基本面、情绪特征输入决策树，综合输出 1–10 分，目标为未来三个月跑赢市场。Danelfin 自行发布的审计页明示未经外部审计。美股基准为 SPY，每周按已知分数组合建组并持有指定期限。厂商把 **2025-07-07** 设为界点，此前分数由当前模型重算，此后才使用当时发布的分数。审计页全美股 Strong Buy 三个月的发布后样本只计 **3 个独立持有期**。厂商也披露其 API 已无法返回停止交易的证券。可直接借鉴日期切分、独立窗口数和幸存者偏差披露，分组组合表现无法证明个人成交或 Igarle 三日方向预测效果。[评分定义](https://help.danelfin.com/en/articles/what-is-the-ai-score-how-it-rates-stocks-and-etfs) · [审计的 All US stocks、Live period only 与 Limits](https://audit.danelfin.com/ai-score-results.html)

### 2. Seeking Alpha Alpha Picks · 同一厂商披露了两种入账价

从美国普通股中筛除 ADR、REIT 等，要求连续至少 75 天为 Strong Buy，并考察价值、成长、盈利、盈利预测修订和动量。每月首个交易日及 15 日或随后的首个交易日各选一只。75 天是入选条件，持有期按后续规则确定。可替代低频选股与持续跟踪。[资格及频率](https://help.seekingalpha.com/what-criteria-does-alpha-picks-use-to-select-its-top-performers) · [退出规则](https://help.seekingalpha.com/how-does-alpha-picks-handle-changes-in-stock-ratings)

帮助中心称从 **2022-07-01** 计模型账，推荐日开盘买、卖日收盘卖，股息再投，每次用同期同额买入 SPY 作比较。另在 2026 年官方问答，团队明确说明推荐已改为**美东中午 12 点**发布，并用当日成交量加权均价（VWAP）入账，另一场答疑再次确认 Alpha Picks 使用 VWAP。核到两套表述，未取得逐笔方法版本、生效日期、SPY 随版本的定价或订户成交单。适合拿来比较发布后模型账的透明度，无法按一套公式贯穿全历史，更不能把中午获知的信号按早盘价格计为可实现收益。[帮助中心公式](https://help.seekingalpha.com/how-is-the-alpha-picks-performance-calculated) · [发布时间与 VWAP 答疑](https://seekingalpha.com/article/4865925-top-10-ai-stocks-for-2026) · [团队再次确认入账价](https://seekingalpha.com/article/4912112-plus-55-percent-in-year-one-exploring-the-success-of-pro-quant-portfolio)

### 3. Portfolio123 · 自选因子与券商回报已有连续工作流

用户定义股票池、排名、调仓频率和买卖规则，持有期随策略而定。筛选器和模拟可指定基准，官方语言手册列出标普 500 默认值。官网称其时点数据涵盖财报、估计、公司行动、行业分类，历史模拟可加入滑点和佣金，AI Factor 支持自建机器学习因子。策略上线可以向前生成买卖建议；Manage 单独提供向券商送单、自动同步实际成交与持仓。注册页另列 paper accounts。由此可替代因子回放、前向模拟和成交接入；把某条策略标为 Live，仍需查券商回报才能确认账户成交。[研究数据与回测](https://www.portfolio123.com/research) · [基准设置，见第 11 页](https://www.portfolio123.com/doc/P123AcronymsAndFunctions.pdf#page=11) · [上线跟踪](https://invest.portfolio123.com/quant-research/) · [账户与成交](https://www.portfolio123.com/invest)

### 4. Composer · 回测收盘价与实盘交易时段有明示差异

用户用自然语言生成或编辑规则树 Symphony，定义筛选、条件、权重和调仓。预测窗口由规则决定，官网展示与 SPY 比较的例子。回测用复权日收盘价，默认滑点 1 个基点，可更改，默认未扣订阅费。券商实盘按交易时段的实时行情决定动作，同一策略可能因行情而取得不同持仓。它可替代免代码策略编辑、历史基准比较和自动调仓；账户真实交易的支持范围不能用展示页的回测曲线代替验证。[策略与 SPY 示例](https://www.composer.trade/) · [回测假设、交易时段与成本](https://help.composer.trade/article/67-backtest-basics) · [券商及清算披露](https://www.composer.trade/pricing)

### 5. Trade Ideas / Holly · 夜间选择策略，盘中触发并留存输赢

官方称 Holly 每晚用近期行情重测策略，入围策略次日在盘中发出代码、多空方向、入场和止损。Holly 自己跟踪的交易在当日结束前退出，用户可自行决定持有期。History 支持按日期选全部信号或单看盈利、亏损；本次未核到该记录统一对 SPY 计算超额或由客户逐笔成交生成。用户可另送模拟器，或通过 Brokerage Plus 送往券商。可替代盘中事件发现、交易计划和履历入口；评估信号应取 All，不能用最佳个案概括整个策略。[夜测、日内时限、模拟与券商](https://www.trade-ideas.com/features/ai-stock-picker/) · [History 三种视图](https://www.trade-ideas.com/hollyguide/Holly_Performance_History.html)

### 6. Numerai Signals · 可提交自己的信号，评分针对中性化收益

参赛者在有时限的轮次提交股票与分数。股票池约 5,000 只全球股票，每个有效 live 文件至少覆盖 100 只，分数介于 0 与 1，端点除外。该分数表达横截面信号，目标是剔除市场、国家、行业和常见因子影响后的股票成分。v3.1 提供 Jupiter 20 日、60 日目标，默认 target 为 60 日；评分文档用 20D2L、60D2L 标记目标及其滞后。历史诊断、当轮实时报送、可选 NMR 奖惩各有独立记录，未质押模型也可显示理论回报。能替代自定义信号的外部样本外检验；至少 100 只的相对排序，与少量美股三日涨跌概率及 SPY 超额有不同分母和评价对象。[提交约束](https://docs.numer.ai/numerai-signals/submissions) · [v3.1 数据与目标](https://docs.numer.ai/numerai-signals/data) · [评分与历史诊断](https://docs.numer.ai/numerai-signals/scoring/) · [未质押模型的理论回报](https://blog.numer.ai/numerai-monthly-updates-to-signals-staking-and-mobile-support/)

### 7. TradingAgents · 开源版本已能记录决策并按同窗 SPY 结算

核对 **2026-11-25 发布的 v1.0.1**。主代理可调用股票、宏观、量化、风险四类研究代理，结果列出工具、来源和数据日期。源码中 `record_decision` 把观察窗和基准写入记录。默认用决策时刻之后第一个已最终确认的收盘作起点，再过 **5 个交易时段**取终点；按同一日期计算标的收益、SPY 收益及两者之差。行情不足保留未成熟或缺价状态。该固定观察窗描述决策之后的市场变化，研究论点自身的期限可以不同。仓库明示仅做研究，不下单。代码已覆盖带源研究和到期复核；本次没有运行模型，也未核到逐次公开发布、不可改写的外部实绩账。[发布版本](https://github.com/TauricResearch/TradingAgents/releases/tag/v1.0.1) · [架构与下单边界](https://github.com/TauricResearch/TradingAgents/blob/v1.0.1/README.md) · [引用字段](https://github.com/TauricResearch/TradingAgents/blob/v1.0.1/docs/usage.md#sources) · [记录实现](https://github.com/TauricResearch/TradingAgents/blob/v1.0.1/src/engine/memory.ts#L147-L192) · [期限、基准与结算实现](https://github.com/TauricResearch/TradingAgents/blob/v1.0.1/src/engine/settlement.ts#L4-L115)

### 8. Public AI Agents · 已有显式授权、条件未触发日志与订单明细

自然语言生成可预览的工作流，用户批准后按市场事件、价格、组合变化或日程执行。官网披露可暂停、编辑和关闭，活动流记录检查过但未命中的条件，交易账列账户、状态、价格和数量。题目与触发条件由个人指定，未见服务统一给出固定期限或 SPY 战绩。帮助中心称 Agents 的历史回测尚在路线图中，上线后才保留运行记录；此次未核到原生 Paper 撮合。可替代授权式账户自动化、条件日志和交易明细。[触发机制](https://help.public.com/en/articles/15435640-agents-the-basics) · [授权、运行日志与逐单字段](https://public.com/ai-agents) · [回测现状](https://help.public.com/en/articles/15435737-agents-sharing-pricing-and-limits)

## 对 Igarle 方案评分的影响

| 已有同类能力 | 可用于检验 Igarle 的比较问题 |
|---|---|
| 分离历史重算与发布后评分，列独立持有期；记录研究决策并结算同窗超额 | 首期三日开至收的决策，有多少按时冻结、成熟、可判分？与同题量价规则相比，增加事件研究后改善多少？Danelfin 三个月和 TradingAgents 五日收至收适合作为方法参照，结果须按同题重算才能比较。[Danelfin](https://audit.danelfin.com/ai-score-results.html) · [TradingAgents](https://github.com/TauricResearch/TradingAgents/blob/v1.0.1/src/engine/settlement.ts#L4-L115) |
| 按轮提交、区分历史诊断与前瞻成绩；展示发布后模型组合 | Igarle 能否逐条重建发布时刻、模型版本、适用价格与当时能成交的时间窗？同一产品的官网口径也可能随版本变化。[Numerai](https://docs.numer.ai/numerai-signals/scoring/) · [Alpha Picks 公式](https://help.seekingalpha.com/how-is-the-alpha-picks-performance-calculated) · [Alpha Picks 团队答疑](https://seekingalpha.com/article/4865925-top-10-ai-stocks-for-2026) |
| 可编辑策略、盘中候选、回测、按授权下单、持仓及成交同步 | Igarle 能否由一条事前预测还原研究目标、批准目标和券商回报，并分别量化它们的偏差？只有自己的同窗前瞻样本、实际费用与对应账户记录，才能回答这项增量是否值得个人成本。[Portfolio123](https://www.portfolio123.com/invest) · [Composer](https://help.composer.trade/article/67-backtest-basics) · [Holly](https://www.trade-ideas.com/features/ai-stock-picker/) · [Public](https://public.com/ai-agents) |
