# 首次只读取样与预测基线复算

2026-12-01。取样回答三个实施问题：公开原件能否定位到证券和申报，基金文件有哪些容易误读的字段，以及只用过去净值的简单规则能把预测评分改善多少。下列记录用于个人本机开发。官方竞价成交、供应商使用许可、本人每天的使用时长和券商回执均需独立验收。[产品设计](../../../docs/design.md) · [个人立项复评](../07-whole-plan-and-market.md)

## 从来源读到了什么

| 来源 | 实际读到的记录 | 对方案的影响 |
|---|---|---|
| Nasdaq Trader 当日上市目录 | 文件尾标 `File Creation Time: 1201202606:01`。AAPL 场地 Q、ETF 标记 N，IVV 场地 P、ETF 标记 Y。两只证券的整手单位均为 40 股，测试证券标记均为 N。 | 按证券、日期和场地读整手单位。用 IVV 的 39 股与 40 股做数量分支例，官方收盘资格另查 Arca 规则和实际消息。普通股资格另核股类。[目录](https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqtraded.txt) · [字段定义](https://www.nasdaqtrader.com/trader.aspx?id=symboldirdefs) · [Arca 收盘说明](https://www.nyse.com/data-insights/product-innovation-nyse-arca-official-closing-price-calculation) |
| SEC Apple 提交索引与 Apple 原文 | CIK 0000320193，8-K 号 `0000320193-24-000080`，项目 2.02、9.01，受理时刻 2024-08-01 20:30:26 UTC，主件 `aapl-20240801.htm`。本次取 SEC Archives 主件返回 HTTP 403。Apple 官方新闻稿可读，披露该财季营收 858 亿美元、稀释每股收益 1.40 美元。 | 将受理时刻、发行人披露、各路径实际获取状态分别留痕。此次下载发生在 2026 年，历史实时接收时间仍缺证。[SEC 索引](https://data.sec.gov/submissions/CIK0000320193.json) · [申报主件](https://www.sec.gov/Archives/edgar/data/320193/000032019324000080/aapl-20240801.htm) · [Apple 新闻稿](https://www.apple.com/newsroom/2024/08/apple-reports-third-quarter-results/) |
| iShares IVV 发行人工作簿 | 核到基金全名、持仓日 2026-11-30、509 行持仓明细（含现金和衍生品）及 6,678 条份额 NAV。ESZ6 期货行的市值为 0，名义价值为 1,311,418,400 美元。文件含 8 个裸 `&`，复算器在解析副本上转义，散列取自原始字节。 | 值得保留市值和名义敞口两列。只保留正市值行会漏掉这张期货合约。要确定组合能否增仓，还需合约映射、完整权重、时点和限额。[产品页](https://www.ishares.com/us/products/239726/ishares-core-sp-500-etf) · [发行人工作簿](https://www.blackrock.com/varnish-api/blk-one01-product-data/product-data/api/v1/get-fund-document?appType=PRODUCT_PAGE&appSubType=ISHARES&targetSite=us-ishares&locale=en_US&portfolioId=239726&component=fundDownload&userType=individual) |
| IVV 旧 CSV 下载入口 | 请求基金 239726，响应 HTTP 200、内容类型 text/csv，正文却以 HTML 文档声明开头。实测复算器拒收。 | 接入时核格式、基金身份、日期和字段，再记录已取得的能力。同一发行人网站的另一个地址不构成独立价源。[旧入口](https://www.ishares.com/us/products/239726/ishares-core-sp-500-etf/1467271812596.ajax?fileType=csv&fileName=IVV_holdings&dataType=fund) |

## 用同一只基金检验廉价基线

以工作簿实际具备的 NAV 日期排序。对起点 i，在 i 日净值出现前只使用截至 i−1 的观测。三期代理收益取 NAV(i+2)／NAV(i−1)−1。两组共用最近至多 252 个已过终点且有 20 期波动预热的起点，至少须有 60 个，上涨与未涨两侧都要出现。第一组用等权历史收益，第二组把各段收益按当前和历史起点各自事前的 20 期样本波动率之比缩放。波动率下限 10 bp，倍率限定在 0.5 至 2，收益下限 −100%。两组均未使用文本或 AI。

评分用完整经验分布的 CRPS，值越小，预测分布与揭晓结果越接近。1 bp 为 0.01 个百分点。下表的改善值按未舍入的配对损失相减，再平均、四舍五入。末两笔按每次选定窗口的终点标待结。按起点分组，月末、年末跨组到期的起点仍归原组。

| IVV 窗口 | NAV 观测起点 | 到期可评 | 窗末待结 | 到期缺基线 | 经验 CRPS，bp | 波动调整 CRPS，bp | 改善，bp |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-09-01 至 11-30 | 63 | 61 | 2 | 0 | 99.7792 | 96.0020 | +3.7773 |
| 2001-01-01 至 2025-12-31 | 6,289 | 6,287 | 2 | 0 | 100.0260 | 97.3351 | +2.6910 |

最近季度的改善高度集中。9 月 21 个成熟起点平均改善 0.0476 bp，10 月 22 个为 0.0619 bp，11 月 18 个为 12.6696 bp。为检查这一个季度是否特殊，再取工作簿内此前有完整公历年的 2001 至 2025 年，使用相同参数。25 年中 23 年的年均差为正，2001 年与 2006 年为负；2008 年改善约 11.55 bp。长窗和短窗都使用这次下载的同一版基金净值。连续起点的三期结果有重叠，年份也不构成独立重复实验。

**能支持的判断**是波动调整足以成为值得挑战的低成本预测器。它保留上涨样本的比例，改善反映分布幅度。NAV 是每份基金的会计净值，本次未另核完整交易日历、每个历史发布版本、拆股和分红事件链。正式研究按主上市地开盘到第三个会话收盘计价，AI 的增益还要比较同一波动基线加或不加 AI。账户盈亏另需实际可成交价格、仓位、费用和现金流。[预测与正式验收](../../../docs/design.md#11-五阶段上线节奏与过关验收)

## 离线复算

本机目录 `work/igarle-review/.local-evidence/2026-12-01/` 保存下表前三份输入，Git 忽略该目录。UTC 时间取本机文件写入记录。源站随时间更新，重新下载后先核 SHA-256，摘要不同时应记作另一次取样。原件是否可跨日用于正式产品、转发外部模型或分发，须按各来源条款和账户权益另核。

| 本机文件或请求 | 本机写入 UTC，2026-12-01 | 原件 SHA-256 |
|---|---|---|
| directory | 11:50:28 | `0e56866e7d42bdf93c9a4a238db7dc066f52e35321c4c1778cd46dd54d1266ad` |
| sec | 11:50:28 | `a599a55f39ee0b4162c5635a9910e3a8926f6d5da1e11f509345a43911b741c3` |
| ivvfile | 11:51:49 | `5bf011739fbcd4756b04dde021c3d52e7fc5e18b7d1c5bce77af59c4ab15b7ba` |
| 旧 CSV 入口响应 | 11:51:42 | `45f34347d93689aca907c8dea4341ec568ee18a47d195cd5b8b8a1ce6a72b530` |
| SEC Archives 403 响应 | 11:51:40 | `e59651604e96ec6d04c3df1003a92a8a198b6a26c20cdb5cbafcf538c3f6e128` |
| Apple 新闻稿 | 11:52:57 | `522e15f0e12056b3355c53c0c37089df38b32a4b8863fba4de1ac561612d1a44` |

在项目根目录运行，使用 Python 标准库。

```sh
pilot_dir=work/igarle-review/.local-evidence/2026-12-01
python3 -B work/igarle-review/check_public_pilot.py "$pilot_dir/directory" "$pilot_dir/sec" "$pilot_dir/ivvfile" --expected-holdings-date 2026-11-30
python3 -B work/igarle-review/check_public_pilot.py "$pilot_dir/directory" "$pilot_dir/sec" "$pilot_dir/ivvfile" --start 2001-01-01 --end 2025-12-31
python3 -B work/igarle-review/check_design_examples.py
```

回归覆盖 59／60 个成熟起点、252 个样本上限、波动地板和倍率边界、错误响应、遗漏字段与未来净值变动。另对短窗两组共 122 个实际评分逐个按定义 `E|X−y| − E|X−X′|/2` 展开双重求和，与排序公式对拍，最大绝对误差小于 0.00000001 bp。用真实旧下载响应、替换基金名和非法日期分别重跑解析，三种情况均拒收。[数据复算器](../check_public_pilot.py) · [回归用例](../check_design_examples.py)
