# Pillar 1 · igarle 怎么分析

2026-11-26 核查。建议先把分析做成**逐证券、逐期限、可重放的证据裁决**。指数组合用宏观传导解释指数、再用产品结构解释 ETF；个股组合用公司事件、市场预期和相对价格解释具体股类。两条路线共用时点准入、根证据去重、同期限反证、概率估计和弃权规则。MVP 优先交付这套合同，研究复杂度再随影子验证结果增加。

## 1. 适用范围

分析按指数 ETF 与普通股两条路线组织。两种视角各自锁定首判，解封后用竞争假设和受限补证裁决。 [产品设计 §3](../../../docs/design.md)

## 2. 五大流派横向对比

| 流派 | 核心思想 | 输入信号 | 推理结构 | 优点 | 致命局限 | 一手 URL |
|---|---|---|---|---|---|---|
| **A · 宏观因果与买方基本面** | Bridgewater AIA 公开描述把人工因果理解编码进专家系统，并探索可解释的 AI 基本面研究。Point72 公开描述研究团队结合基本面、机器学习、宏观、卖方和量化方法，其 2026 年培训实例包含会计、估值、研究项目与反馈。 | 政策和经济变量、公司经营和估值、研究数据、市场定价。 | 宏观用机制链解释资产；个股用财务、行业与估值交叉检验。igarle 将其形式化为「催化剂 → 可观测预期差 → 传导 → 证伪」。 | 对短期价格判断提出明确理由，能说明哪些情境会改变判断。 | 机制合理也可能已被定价，传导时滞可能超出五日；公开材料无法核实交易台的私有规则。 | [Bridgewater AIA Labs，含 2025 研究条目](https://www.bridgewater.com/aia-labs) · [Point72 Fundamental Equities，2026 页面快照](https://point72.com/fundamental-equities/) · [Point72，2026 培训实例](https://point72.com/blog/point72-academys-tokyo-insight-week-preparing-the-next-generation-of-hedge-fund-investors/) |
| **B · 多因子与特征工程** | Qlib 提供量化研发平台；2025 RD-Agent(Q) 联合迭代因子和模型。 | 价格、量、趋势和波动先做基底；点时基本面、情绪、宏观、另类和期权是 igarle 按许可及增量价值接入的候选特征族。 | 提假设 → 生成因子或模型实现 → 回测 → 反馈；将样本外效果、相关性和成本纳入取舍。 | 对相同口径做可重复实验，检验新特征是否贡献已有价格基线之外的信息。 | 自动试验会放大多重选择、时间泄漏与幸存者偏差；文中的 CSI 300 与补充 CSI 500、NASDAQ 100 实验不能直接外推到个别 ETF/股票的开盘至第 1/3/5 日价格预测。 | [Microsoft Qlib](https://github.com/microsoft/qlib) · [RD-Agent(Q)，2025 修订版全文](https://arxiv.org/html/2505.15155) |
| **C · AI 金融多智能体与文档矩阵** | TradingAgents 设基本面、情绪、新闻、技术四类分析角色，后接多空研究员、交易与风险角色；FinRobot 用金融任务拆解和分层工作流；Hebbia 将同一问题批量应用到文档、公司或证券。 | 财务、新闻、社交文本、价量指标、申报、可授权的电话会与研究资料。 | 专职抽取结构化小报告 → 多空质疑 → 汇总；矩阵把对象或文档放在行、统一研究问题放在列。 | 并行覆盖异质资料，跨公司核对同一指标或风险项。 | 多角色容易共享数据和模型盲点，反复转述会放大假共识。厂商工作流说明和论文回测不足以建立 igarle 的独立性、正确率或净收益。 | [TradingAgents，2024 初稿／2025 v7，角色见 §3](https://arxiv.org/html/2412.20138v7) · [FinRobot，2024，§3–4](https://arxiv.org/html/2405.14767v2) · [Hebbia Matrix 2.0，2026-08-26](https://www.hebbia.com/blog/introducing-matrix-2-0) |
| **D · 结构化情报分析（SATs）** | ACH 看证据能排除哪些解释，事前验尸预设判断已失败并倒推路径，红队给出原结论最难应对的替代解释。 | 多种机制的预期观察、同期限反例、可观察却缺失的信号、来源可信度及覆盖缺口。 | 并列假设 → 按证据对各假设的区分力填矩阵 → 复核关键不一致项 → 写下失效与更新条件。2025 TradingAgents 的多空质疑是金融近例，2025 FinSearchComp 则直接检验金融冲突材料的查找与归并难题。 | 让反方提交可以测试的主张，防止从一个故事出发只搜支持。 | 矩阵无法纠正漏掉的解释、共因或缺失数据。近年金融近例支持研究分工和冲突核查的价值，未直接验证 ACH 或事前验尸能提高短期预测收益。 | [CIA Heuer，1999，原书第 8 章](https://www.cia.gov/resources/csi/books-monographs/psychology-of-intelligence-analysis-2/) · [CIA 结构化分析 Primer，2009](https://www.cia.gov/resources/csi/static/Tradecraft-Primer-apr09.pdf) · [Klein，2007，事前验尸](https://hbr.org/2007/09/performing-a-project-premortem) · [TradingAgents，2025 v7](https://arxiv.org/html/2412.20138v7) · [FinSearchComp，2025](https://arxiv.org/html/2509.13160) |
| **E · 主张级核证与证据血缘** | VeriScore 拆出可核实的主张；FinSearchComp 强调时效、跨源核对、单位和报告期；Regulation G 为适用的公开披露提供 GAAP 对照与调节要求。 | 原始申报、表格单元、公告、会计调节表、独立行情序列、转载及版本。 | 主张 → 精确引用 → 原始观察与版本 → 归一化 → 支持、反驳或口径待核；igarle 增加根节点和共因分组。 | 能定位幻觉或错口径发生的位置，解释为什么多篇材料只贡献一个根。 | 引用存在不保证主张被引文支持；多个物理来源可能共享同一观察。口径无法对齐时，数字的预期差不可识别。 | [ACL VeriScore，2024](https://aclanthology.org/2024.findings-emnlp.552/) · [FinSearchComp，2025](https://arxiv.org/html/2509.13160) · [eCFR 17 CFR §244.100，2025 年末版本](https://www.ecfr.gov/api/versioner/v1/full/2025-12-31/title-17.xml?part=244) |

公开归因边界。催化剂、预期差和证伪三字段是本文给 igarle 的模板。Point72 公开页没有披露固定的 Variant Perception 工作流，Citadel 目标页本次未能访问。FinRobot 原文是 Financial AI Agents、Financial LLMs Algorithms、LLMOps、DataOps 四层，其代理内部另有 Perception、Brain、Action，本文的「事实 → 解释 → 投资判断」是产品接口。MarketSenseAI 2.0 未取得可确认的一手正文，未用于论证。AlphaSense 官网可核实它宣称支持句级引文；表中的跨文档矩阵以 Hebbia 的第一方页面为据。Root–Claim Lineage Graph 指下文拟建的血缘模型，VeriScore 支持的是可核实主张拆解。Regulation G §244.100 在适用情形要求列示最直接可比的 GAAP 指标及调节；前瞻信息的量化调节以无需不合理努力即可取得为限。 [Point72](https://point72.com/fundamental-equities/) · [FinRobot](https://arxiv.org/html/2405.14767v2) · [AlphaSense](https://www.alpha-sense.com/) · [Hebbia](https://www.hebbia.com/matrix) · [ACL VeriScore](https://aclanthology.org/2024.findings-emnlp.552/) · [eCFR](https://www.ecfr.gov/current/title-17/chapter-II/part-244/section-244.100)

## 3. 「集百家之所长」igarle 终极分析引擎蓝图

**执行顺序**。`排定机会 → 只读发现与数据准入 → 冻结名单 → 按模式抽取事实与预期 → 双轨盲审 → ACH 合并 → 根证据复核与一轮 VoI 补证 → 逐格裁决 → 发布并绑定到期任务`。抽取时即登记文档和暂定根，合并后再核跨轨根和共因。补证完成后重算受影响的矩阵行。每步留存输入与输出。场次锁定候选、证券身份、实际启用期限、资料截止、采集关门、交付截止及估计方法。正式价格题由原合同构造，证据和配置引用题号。

### 3.1 数据层与两条分析路线

每日先运行只读发现。LLM 从当时的美股指数、ETF 与普通股目录出发，调用行情扫描、财报和公告检索，再沿行业与事件关系追查。每条候选保存检索轨迹、入选理由、原始出处和反例。确定性校验将指数映射到已证合格 ETF，并核普通股的发行人、股类与主上市地。关注列表只影响排序。默认每场最多 10 个正式标的，可少选。两条路线共享机会时钟和检索预算。

主预测启动前锁定目录快照、数据层覆盖凭据、候选、排除理由、入选证券及期限。首期从上市地日批和官方公告生成可搜索范围，查询预取的官方端点确认历史资格。覆盖凭据逐路线校验来源、必需分区或同一切面的全量游标、数据截至时刻及缺口。完成扫描和发现后零入选可以登记完整空集。缺页、时效未证或超时记该路线名单未知及冻结失败。无合格映射或价源能力的发现保留为观察。初判和补证从已选名单工作。 [产品设计 §1.1–2、§10.1](../../../docs/design.md)

发现策略前瞻对照共用目录、时点、事件输入与预算。评分端独立归集指数变更、发行人业绩披露和附加催化剂参考集，名单封存后按根事件核命中和无支持主张。用本实验日历归集参考事件。规则组剩余可补的根数、比例或日期不足时，须保全规则组全部常规命中，再按预登记的附加催化剂裁决。首期交付分别核机会留痕、逐路线成功冻结与非空实测日。 [产品设计 §1.1、§11](../../../docs/design.md)

| 层次 | 指数组合 | 个股组合 |
|---|---|---|
| **身份与原始输入** | 锁指数提供商、变体及其方法版本，区分指数成分权重与 ETF 实际持仓；锁 ETF 股份、跟踪目标及方向、费用、杠杆倍数和有效期。取当期价量、利率和实际利率、波动、宏观发布及可得共识、调样信息；基金跟踪差、价差与流动性分开。 | 锁发行人、股类、主上市地及行业对照。取该股价量、拆股及其他公司行动、原始财报和申报、公告、已知财报窗口、当时行业或市场价格；可授权时加电话会、历史一致预期及修订、期权指示数据。 |
| **拆解与比较** | 事件或宏观意外 → 实际利率／盈利预期／风险溢价 → 成分权重、久期敏感度和市场广度 → 指数方向 → ETF 跟踪、流动性与路径。日杠杆按情景逐日复合，并把融资成本、费用和偏离另列。组合层按时点权重计算 ETF 间持仓重叠和行业共因。 | 事件 → 收入量价、毛利、费用、现金流、资本结构或估值驱动 → 相对同口径共识与修订 → 行业／市场对照和个股残差 → 该股份额价格。风险拆出公告跳空、流动性与公司行动。多股类各跑预测，敞口在发行人层归集。 |
| **观察与期限** | 第 1 日看开盘之后的冲击延续或回吐；第 3 日看传导是否伴随市场广度与权重板块确认；第 5 日看传导延续、反向宏观日程或调样风险。ETF 若因跟踪或路径与指数结论不同，分别保存。 | 第 1 日看公告消化和同行残差；第 3 日看指引、分析师修订和同行验证；第 5 日看第二催化剂或修订扩散。窗口外的事件只作背景。已知公告时间可登记，未发布数字不可抽取。 |
| **基本证据不足** | 价格或宏观必要证据缺失、ETF 映射待核或指数机制缺当期支持时，影响格依冻结合同弃权或待核；指数无产品映射走观察。 | 必需的该股价格、公司披露或相对比较缺失时，影响格按同一份合同处理；有可交易证券不代表所有期限能出数。缺一致预期单列，若有完整的其他事前估计路径可继续。 |

每类资料采用点时合同。`available_at` 必须有可复验的依据和时刻，`first_published_at`、`fetched_at` 分存；按 `available_at ≤ data_cutoff` 且 `fetched_at ≤ collection_close` 准入，发布前完成核验。保存版本、内容哈希、查询口径、许可证、时区和稳定证券或序列 ID。修订依版本生效时刻回放，权限按引用和受众核。期权缺合格时戳、到期和执行价口径时留空；有数据时 ATM 隐含波动、偏斜与期限结构用于风险与分布特征，方向概率由独立估计方法给出。新闻按现有 14 天回看，保留发现和核实轨迹，原站更新无法证明当期原正文时排除对应引文。 [产品设计 §3](../../../docs/design.md)

### 3.2 抽取事实、催化剂和预期差

1. **事实是原子记录。** 每条保存主体、指标、值、单位、币种、期间与计算口径；引用到申报项目、段落、表格行列、电话会发言或数据字段。区分 `observed`、`derived` 和 `inferred`，派生值保存公式与输入，因果链标为可检验的推断。文件里的指令始终作为引文处理。
2. **催化剂有时钟。** 记录事件源、发布时间或计划时间、确定性、预计传导、落入哪些预测格。状态区分已排期、已披露和待证。已在开盘前发生的事件仍可解释开盘后的走势，但已实现的跳空排除在主价格收益之外。收盘后事件按实际会话判断它能影响哪一格。
3. **预期差有两个时间点。** 优先取事件前已留档且获授权的共识快照，并锁定来源、统计方式、样本数（如供应商提供）、时间和目标指标。结果按 `实际值−基准值` 保存方向、中性带与单位；百分比指标用百分点或基点，只有分母有意义且预注册时才给相对变动。区分 `reported_consensus`、`issuer_guidance`、`model_proxy` 和 `unavailable`。公司指引或价格反推须明确标作参照或模型代理。只有已合格的数字和同口径共识才标 `consensus_surprise`；公告前的实际值及差值均为 `null`。即便业绩高于共识，也要单独提出「有多少已定价」的假设，并说明可观察的检验。
4. **会计口径是计算闸门。** 标注 GAAP/Non-GAAP、基本/稀释、公司定义及调整项目、季度/FY/TTM、持续经营范围及币种。在适用期内用发行人调节表核对符号、税效应和份额分母，并保留原值及调节出处。调节无法覆盖差异时标 `incomparable`，差值为空。相同名称的自由现金流也可能各自定义。 [eCFR §244.100](https://www.ecfr.gov/current/title-17/chapter-II/part-244/section-244.100) · [FinSearchComp](https://arxiv.org/html/2509.13160)

### 3.3 ACH 与盲态双轨

- **共用锁定输入，分别提交判断。** A 轨从驱动出发，先写传导与该迹象应出现的时间。B 轨从价格、相对表现和基线出发，独立构造已定价、反向与共因解释。两轨均可核阅同一批准证据池，自行选取支持与反例；没有互读草稿、方向、概率或仓位建议的权限。提交以不可覆写的版本号、时间和哈希锁定，随后互开给终审。MVP 用两次隔离调用或两位研究者即可；共享模型或输入的依赖在输出记录。
- **每格默认比较三个机制。** 指数举例为「利率冲击持续」「冲击已定价／环境中性」「利率反转或市场风险导致反向」；个股举例为「公司意外驱动增量修订」「利好已被定价／过往趋势主导」「行业共因或公司下修抵消」。按证券和期限改写各自应见、应不见的观测。矩阵行是经根去重的观察，列是假设；每格写 `consistent`、`inconsistent`、`non_diagnostic` 或 `unknown`，附判据和是否足以否决。预期信号缺席只有在能证明采样覆盖、观察窗口已经成熟时才可作反证。终审比较决定性冲突与尚可成立的解释，禁止把一致项简单投票成上涨概率。
- **事前验尸与红队各产出一项可验结果。** 每格选最危险的失败路径，写出阈值、时限、证据源及复核动作。入场前已观察到的事实可触发当期裁决；发布后才出现的失效信号用于另次研究，原预测及其到期结算保留。两轨冲突先分事实矛盾、同期限机制冲突、跨期限差异，再按逐格盲审规则终审。 [产品设计 §3 盲审](../../../docs/design.md) · [CIA Heuer](https://www.cia.gov/resources/csi/books-monographs/psychology-of-intelligence-analysis-2/) · [Klein](https://hbr.org/2007/09/performing-a-project-premortem)

### 3.4 根证据去重与 VoI 补证

采用关系表即可表达根证据图。`source_version` 绑定原始文档、定位和内容哈希；`observation` 表示原始观测或披露事件；边记录 `quotes`、`revises`、`derived_from`、`supports`、`refutes`。对同一数字或主张，新闻、电话会转述、转载及分析师复述继承该数字的原始观测根；同一文档的多个单元可以是不同主张，共享采集主体或驱动时保留 `dependency_group`。同一观测修订是版本链。包含多输入的派生特征保留根集合，不增加独立根数；无法确认血缘的材料可供导航，标 `root_unknown`，不满足独立依据门槛。原新闻最早报导时间单存，用于评估信息消化速度，独立性按事实起源算。比如财报、引用该数字的新闻和券商摘要为一根；同行独立申报可以检验行业共因，是否独立仍取决于所核查的主张。

**整场 VoI（信息价值）队列。** 每个请求先回答「哪种结果会改变哪些预测格的裁决、估计区间、失效判断或配置资格」。以 `资料身份＋口径＋窗口＋版本要求` 去重，绑定影响的格和假设。权限、原截止可得凭据、采集关门和资源余量先做硬门槛。依次处理能解除必要输入缺口或推翻方向、会改变估计或风险、仅补解释的请求；同档优先区分力强、覆盖关键格多、可及时回收且费用低的请求，按解锁的不同决策计价值，避免同一驱动机械重复计权。有可校验数据后，可用 `预计决策损失减少 × 按时取得概率 − 请求成本` 排序，按格聚合时折扣共享依赖。停止条件为剩余请求不可能改变裁决，或用尽轮次、时限、权限或费用。默认全场 8 项、一轮、所有角色共用；启动或结果未知占原项，重试同项，合并请求与扣账原子化。门前取得的旧版内容还需证明其在资料截止前已可得。 [产品设计 §3 补证预算](../../../docs/design.md)

### 3.5 结构化分析输出 Schema

下列字段定义第一版接口边界。时间用带时区的时间戳，收益按小数，`p_up` 指预登记题目的 `P(C > O)`。

```text
Run
  opportunity_id, run_id, mode, member_snapshot_id, method_version
  data_cutoff, selection_deadline, collection_close, publish_deadline, calendar_version
  evidence_snapshot_id, budget_ledger_id, adjudication_id
  enabled_horizons[], cells[], delivery_status, visibility_proof_ref?

Discovery
  opportunity_id, route, catalog_snapshot_id, scan_receipts[], query_log_ref, frozen_at
  candidates[{identity, evidence_refs, rationale, counterexample_ref?, disposition, reason}]
  selected_listing_ids[], selection_status: complete | empty | unknown

ScanReceipt
  source_id, scope_ref, planned_partitions_or_cursor_contract
  fetched_partitions_or_final_cursor, distinct_listing_count
  available_through, acquired_at, gaps[], coverage_status

EvidenceRef
  evidence_id, source_version_id, content_hash, exact_locator, raw_quote_ref
  observation_ids[], dependency_groups[], lineage_status
  observed_at, first_published_at, available_at, availability_proof_ref
  fetched_at, license_scope, admission_status, exclusion_reason?

Claim
  claim_id, subject_id, kind: observed | derived | inferred
  metric, value?, period?, unit?, currency?, accounting_basis?, formula_ref?
  evidence_links[{evidence_id, relation: support | refute | context}]
  root_ids[], verification_status, unmet_requirements[]

ExpectationGap
  metric_key, event_id, actual_claim_id?, baseline_claim_id?
  baseline_kind: reported_consensus | issuer_guidance | model_proxy | unavailable
  baseline_as_of?, comparability: comparable | incomparable | pending
  delta?, unit?, normalization_ref?, reason_code?

ForecastCell
  cell_id, opportunity_id, listing_id, horizon_sessions, price_contract_id
  start_session, end_session, mode_driver_claim_ids[], catalyst_ids[], gap_ids[]
  hypotheses[{id, expected_observables[], horizon, role}], ach_matrix_ref
  track_submissions[{track, submission_id, locked_at, content_hash}]
  key_counterexample_claim_id?, falsifier{predicate, deadline, source_ref, action}?
  publication_status: numeric | abstained | timed_out | unreported
  settlement_status: awaiting_open | awaiting_close | awaiting_official_price | settled | unscorable
  scoring_eligibility, eligibility_reason?, direction?
  distribution_ref?, baseline_ref?, baseline_sigma_bp?, p_up?, expected_price_return?
  estimator_version?, estimator_input_ref?
  unresolved_items[], evidence_ids[], root_ids[], decision_reason, reviewer_id

Allocation
  holding_plan, weight_rule_version?, positions[{security_id, weight, reason}]
  cash_weight, same_horizon_forecast_refs[], review_at, configuration_status
```

**裁决校验。** 上涨概率、期望与分位数从封存的完整分布同源推导。首期每只正式标的占一个三日格。后续按实际启用的期限计算分母。数值中性保留实际分布，弃权和超时保留原因。结算和评分资格分别更新，原报告仍指向冻结的分布与交付凭据。研究入选和方向输出由账户另外按可执行收益与权限复核。 [产品设计 §2–4](../../../docs/design.md)

**演示 · 个股业绩超共识，却未获得三日看多。** 模拟公告在起点开盘前发布。发行人的调整后 EPS 为 1.20，事前同口径共识为 1.10，事实差为 +0.10 美元；同场披露的 GAAP EPS 另存并链接调节表。两篇新闻均引发行人数字，在 ACH 只贡献同一个根。A 轨预期利润率惊喜带来后续上修；B 轨提出上行已通过开盘缺口消化，且指引可能抵消。盘前开盘缺口仍未知，终审按时点记录两种解释。若可合规补取前瞻指引，优先做同口径比较；若仍无足够独立估计依据，三日格弃权。若有充分估计依据但无方向优势，则保存数值中性。到期只判断该股从正式开盘到第 3 日收盘的价格。

**演示 · 指数的利率利好与增长担忧。** 假设实际利率已下行、指数期货盘前上涨。A 轨提出折现率下降支持高久期权重股；B 轨提出利率下行由增长担忧驱动，且盘前涨幅可能已消化折现率变化。对三日格，终审优先核对截至资料截止已存在的板块广度和周期股相对表现，检查上涨是广泛扩散还是集中在少数权重股。无可区分的当期观察时，既有利率变化与盘前涨幅不能直接推出 ETF 开盘后的正期望。若同指数采用日杠杆产品，则另算该 ETF 在两条机制对应的不同日收益路径下的分布。

## 4. 分期与验收

第一阶段完整走通自主发现、身份核验、动态冻结、三日量化基线和到期回看。第二阶段在同一冻结名单上验证 AI 残差，再逐项影子验证盲态双轨、交换盲审和单轮补证。 [产品设计 §11](../../../docs/design.md)

发布与预测质量分开验收。先验证越权材料、文档注入、时间泄漏、错误会计差额、弱证据重复计数、跨期限误合并和补证超时等机制。影子基线用当时成熟标签上的同资产同期限历史上涨率，并列 50% 作参照；按模式和期限报告全计划覆盖及成熟配对值，避免只在容易格上出数带来的优势。先比较现行方法和一个候选；随后测试 ACH、分工及新增特征各自的边际贡献。运行预算、质量与晋级阈值由计划事前登记。 [产品设计 §9](../../../docs/design.md)
