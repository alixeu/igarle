# Pillar 5｜怎么保存与组织关键信息

核查日 2026-11-26。下文用金融 PIT（point-in-time）重放约束事实，用 Agent Memory 方法组织检索和上下文。论文结果、产品文档和 igarle 的设计选择分别注明。

## 1. 适用范围

五层记忆共用点时记录。已封存事实、证据和决策可按原时点复查，经验与策略经验证及本人确认后用于未来机会。 [产品设计 §8](../../../docs/design.md)

## 2. 五大信息存储与记忆流派

| 流派 | 数据模型 | 时间语义 | 检索机制 | 防篡改／防污染能力与边界 | 适用信息类型 | 一手 URL |
|---|---|---|---|---|---|---|
| A · 机构金融 PIT、双时态与事件溯源 | 版本化行情、公司行动、财报和宏观 vintage。XTDB 提供双时间查询；Datomic 的事务历史、`as-of` 和一致数据库值提供事务时间参考。事件流追加，快照及物化投影服务查询。 | Valid/effective time 表示现实适用期；system/transaction time 表示数据库获知并提交的时间。供应方公开时刻与本系统提交时间单独留存。 | 稳定证券／序列键＋版本、业务时间和 `AS OF`；投影带提交水位，快照后续放事件。 | 有原始版本才可避免修订前视。追加写可审计，凭据、原件授权和受保护的校验锚点仍要独立落实。Datomic 引用页证明事务历史；金融有效时间需自行建模。 | 官方行情、更正、财报、宏观数据、历史证券成员、账户状态。 | [XTDB](https://docs.xtdb.com/about/time-in-xtdb.html) · [Datomic](https://docs.datomic.com/peer-tutorial/see-historic-data.html) · [FactSet PIT 产品页](https://www.factset.com/marketplace/catalog/product/factset-fundamentals-point-in-time) · [Azure Event Sourcing](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) |
| B · 时序知识图谱与混合记忆 | Zep／Graphiti 从 episode 抽取实体和带版本的关系。Mem0 论文基线抽取并合并向量记忆，图变体抽取实体关系并处理冲突。Cognee 把源资料经管道变成图和向量检索资产。 | Zep 论文区分现实有效与失效时间、图中记录与过期时间。Mem0／Cognee 的抽取与检索能力可参考，金融 PIT 约束需逐部署验证。 | Graphiti 语义＋BM25＋图遍历；Mem0 当前平台把图相关性、向量和 BM25 计入统一排序；Cognee 提供图及向量等检索。 | Graphiti 可为时间重叠的冲突自动标记旧边失效；LLM 判冲突可能出错。Mem0 合并和冲突处理的写入策略不能直接作为金融原账规则。图边及摘要须能回到已核版本和根证据。 | 实体关系变化、论点与反例、事件关联、证据导航、同源归并。 | [Zep 论文正文](https://arxiv.org/html/2501.13956v1) · [Graphiti](https://github.com/getzep/graphiti) · [Mem0 论文正文](https://arxiv.org/html/2504.19413v1) · [Mem0 平台文档](https://docs.mem0.ai/platform/features/graph-memory) · [Cognee](https://github.com/topoteretes/cognee) |
| C · OS 式上下文与 Agent 自管记忆 | MemGPT 区分当前上下文、可召回的对话历史和长存档；Letta 以 core blocks 常驻、archival memory 外置，支持只读块。Anthropic 建议压缩、外置结构化笔记和按需加载。OpenAI Cookbook 用会话与全局结构化状态合并。 | 工作上下文按运行／会话，持久笔记分会话与跨会话；晋升时间、来源可得时间和双时态由应用维护。 | 常驻少量只读约束；按工具查历史或语义档案。上下文压缩保留关键状态、出处和未决问题。 | 只读策略块、候选笔记与受控合并能缩小写入范围。持久文件可写可删，金融真值和已批准策略必须由应用控制。 | 工作记忆、任务续跑、事件摘要、稳定事实的索引及程序引用。 | [MemGPT（2024 修订）](https://arxiv.org/abs/2310.08560) · [Letta Core](https://docs.letta.com/v1-sdk/memory/memory-blocks) · [Letta Archival](https://docs.letta.com/v1-sdk/memory/archival-memory) · [Anthropic Context Engineering（2025）](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) · [Anthropic Memory Tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool) · [OpenAI Cookbook（2026）](https://developers.openai.com/cookbook/examples/agents_sdk/context_personalization) · [CoALA](https://arxiv.org/html/2309.02427) |
| D · 金融多时间尺度衰减与原子卡片 | FinMem 使用浅／中／深三档长时记忆；FinCon 从风险监控和自我批评更新投资信念；A-MEM 按 Zettelkasten 生成带标签、关键词和链接的卡片，并演化旧卡表示。 | 相关性随时间衰减，各层速率不同；事件发生、证据可得、复盘成熟和卡片生成时间单独记录。衰减属于排序，事实有效性另判。 | 按时间尺度和事件类型筛选，再以相关性、时效、影响和链接检索；随新证据生成卡片版本。 | 短时噪声减少后续召回。模型总结、信念更新、高频相似观点和试验结果均需要根证据及审核，论文回测支持方法探索，生产效果待验证。 | 瞬时新闻、季度基本面情景、结构性市场制度与复盘候选。 | [FinMem 全文](https://arxiv.org/html/2311.13743) · [2024 出版 DOI](https://doi.org/10.1609/aaaiss.v3i1.31290) · [FinCon（2024）](https://arxiv.org/html/2407.06567v3) · [A-MEM（NeurIPS 2025）](https://arxiv.org/abs/2502.12110) |
| E · 事前决策日志与数据血缘 | 固定决策、依据和可选行动版本；W3C PROV 将实体、活动、责任主体及派生关系建成图。OpenLineage 补上作业、运行和数据集事件。 | 事前封存与事实有效期独立；事后追加结果、纠正和失效事件。血缘表示依赖及活动，由应用实现 PIT 与访问控制。 | 决策键或机会键精确查封存清单；从主张逆向追根，从源撤回正向查受影响的派生物。 | 签名、受保护的时间戳与追加记录可验证事前封存。独立性按根源裁决；摘要、转载与模型复述继承原根，同源不重复计票。 | 反事实、研究和授权依据、原文引文、人工裁决、供应方修订影响面。 | [Bridgewater](https://www.bridgewater.com/research-and-insights/the-all-weather-story) · [Kahneman、Lovallo、Sibony（2011）](https://hbr.org/2011/06/the-big-idea-before-you-make-that-big-decision) · [W3C PROV-O](https://www.w3.org/TR/prov-o/) · [OpenLineage](https://openlineage.io/docs/spec/object-model/) |

### 一手材料的适用边界

- **金融 PIT。** FactSet 官方页可核实产品名称，抓取正文未提供字段与 SLA，无法确认版本粒度、时间字段和机构内部实现。本次 ALFRED 请求超时、SEC 接口文档拒绝访问；上线验收须拿到具体产品的保存权、修订链、时间粒度及样本。仅有日期的 vintage 无法证明日内可得。 [FactSet](https://www.factset.com/marketplace/catalog/product/factset-fundamentals-point-in-time) · [产品设计 §12](../../../docs/design.md)
- **图记忆。** Zep 论文给出 `t_valid/t_invalid` 与 `t_created/t_expired` 两条轴，并描述对时间重叠冲突的处理。Mem0 2025 论文图变体与现行平台分别核实，开源旧说明链接目前重定向至平台文档，部署能力需按发行版本确认。Cognee 仓库可核实 2026 年仍在迭代，图与向量可作为派生层。 [Zep §3](https://arxiv.org/html/2501.13956v1) · [Mem0 论文](https://arxiv.org/html/2504.19413v1) · [Mem0 平台](https://docs.mem0.ai/platform/features/graph-memory) · [Cognee 仓库](https://github.com/topoteretes/cognee)
- **上下文与知识门槛。** Working／Episodic／Semantic／Procedural 的划分来自 CoALA 的认知架构。MemGPT 的 Core／Recall／Archival 描述的是记忆驻留和访问方式，两种划分可组合。Anthropic 提供长期笔记及应用端控制的文件工具，OpenAI 提供结构化笔记和冲突归并示例。未经核证的模型猜测只进临时上下文或待核区，是 igarle 的晋升规则。 [CoALA](https://arxiv.org/html/2309.02427) · [MemGPT](https://arxiv.org/abs/2310.08560) · [Anthropic Memory Tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool) · [OpenAI Session Memory（2025）](https://developers.openai.com/cookbook/examples/agents_sdk/session_memory)
- **时效与证据强度。** FinMem 预印本始于 2023，2024 会议与 2025 IEEE 版本的书目由 Crossref 返回，三档及衰减机制由作者全文核实。FinCon 提供反思生成投资信念的实践，A-MEM 提供版本化卡片可借鉴的索引与关联机制。 [FinMem 全文](https://arxiv.org/html/2311.13743) · [2025 IEEE DOI](https://doi.org/10.1109/tbdata.2025.3593370) · [FinCon](https://arxiv.org/html/2407.06567v3) · [A-MEM](https://arxiv.org/abs/2502.12110)
- **决策日志出处。** Bridgewater 一手文说明把因果判断写成决策规则并用于历史检验。Kahneman 等作者的公开页支持事前排查决策偏差，本次只读到公开节选。「预先锁定假设、置信度、反例和失效信号」是 igarle 的日志模板，未核实两者公开采用完全相同的字段或内部账本。PROV-O 是 2013 年基础标准，官方页本次返回 403，保留标准入口并以成功读取的 OpenLineage 一手文档补证当代工程实践。 [Bridgewater](https://www.bridgewater.com/research-and-insights/the-all-weather-story) · [作者原文](https://hbr.org/2011/06/the-big-idea-before-you-make-that-big-decision) · [W3C PROV-O](https://www.w3.org/TR/prov-o/) · [OpenLineage 对象模型](https://openlineage.io/docs/spec/object-model/)

## 3. igarle 五层双时态信息与记忆架构

### 共用版本、时钟和写入契约

所有权威记录有稳定领域键和不可变版本 ID。记录 `valid_from/to`（现实有效区间 `[from,to)`，点观测另存 `observed_at`）与数据库分配的 `recorded_at`、可排序的 `commit_seq`。当前投影的事务区间 `[system_from,system_to)` 从后续更正、失效或替换事件推导。源修订自身也有 `source_version_id`、`source_revised_at`、`source_published_at`、`available_at`、时间精度与可得凭据，另存 `acquired_at`。系统提交时间、源可得时间与系统实际取得时间都可以不同。时间统一 UTC，保留交易所会话、源时区和日历版本；未知与无穷远分开表示。同刻并发用稳定序号消歧，源序号和业务键确定幂等重试，预计流版本防止并发覆盖。已公告的未来事件可以在截止前作为「已宣布」被知晓，查询其生效状态时仍看未来实际生效的区间。

提供两种明确的读取入口。`PIT(valid_time, source_cutoff, system_cursor)` 查询指定业务时间、资料截止与系统提交水位的证据。正式研究额外验证 `acquired_at ≤ 采集关门`、首发前完成审阅及当时有权使用，并以封存清单确认原稿实际看到的版本。研究可在资料截止后、关门前补取同一当时可得版本；事后重建的 PIT 数据集必须标「历史重建」，独立于原稿和实时样本。月日级时间只在其粒度足以证明截止顺序时通过。别把对应日期的最新修订投回原稿，评分与策略训练另查各自的标签成熟及可得水位。

每场先封存动态发现的目录、查询记录、扫描覆盖、候选与正式格。报告摘要提交后，经正式读入口读回并记录可信 UTC 证明上界。重启可复用已有可核凭据。缺凭据的首次可见时点保持未证，推送记录独立。目标接管和归因截断保存独立的事件水位和估值快照。 [产品设计 §1.1、§2、§7](../../../docs/design.md)

### 五层存储与生命周期

| 层 | 存什么、主键与时态 | 怎么检索 | 何时失效／如何删除 |
|---|---|---|---|
| **① 不可变市场／财务双时态事实库** | 权威追加事件保存官方开收盘、拆股、宏观 vintage、财报修订、证券主档和指数成员。逻辑键使用 `(source_contract_id, stable_entity_or_series_id, field_or_concept_id, observation_key, dimensions)`。`observation_key` 区分会话／端点或申报期间；`dimensions` 固定币种、单位、口径及必要的财报维度。版本主键 `fact_version_id`，源版本／事件身份幂等。提交时同步登记可得凭据、来源权利和更正指针。 | 先按身份、来源合同、会话和双时间过滤，再按经批准的源版本规则选值。以 `snapshot_id + through_commit_seq + projection_version` 固定投影切面，从水位重放增量。价格合同和调整因子逐版本绑定；识别不了官方价格或冲突未决时返回类型化缺口。 | 新修订生成 `supersedes`，业务区间变更追加更正，保留旧切面的读法。权利到期或合法删除时遮蔽且清除受限原始值、缓存和投影；若合同连衍生数值也覆盖，一并失效，历史评分显示无法复取或复算。 |
| **② 根证据血缘与引文快照图** | 根来源 `root_evidence_id` 对应独立原发材料；版本主键 `evidence_version_id`，记录供应方原版标识、内容哈希、抓取时间、可得证明、许可范围、原件指针。引文 `citation_id` 指向具体版本及段落／表格单元／申报项目。`derivation_id` 串接输入、活动、输出和责任人，记录工具、模型及提取版本。节点和边使用共用时态，留 `withdrawn/reviewed` 事件。 | 直接解析引文，再沿 `wasDerivedFrom`／`hadPrimarySource` 逆查根源并合并同根。可用图、关键词或向量寻找候选，展示阶段复验版本、权限和原文。根缺失或独立性无法证实则标待核。源更正时正向遍历定位预测格、卡片和策略依赖。 | 更正边与撤回边追加，冻结引文的原版本定位保留到许可期限。授权撤回先停读，再清除 blob、OCR、摘要、嵌入、图索引或可还原派生物；合法可保留的引用只展示最小撤回状态。 |
| **③ 事前冻结决策日志与反事实快照** | 领域键为 `formal_opportunity_id + decision_scope_id`，后者区分研究与账户实例。版本主键 `decision_version_id`。封存预定机会、逐路线扫描凭据与冻结状态、发现轨迹、名单和期限、预测格、假设与反例、失效信号、发布读回凭据。账户场次分存行情锚点 `B` 与接管快照，后者含已对账持仓、资金、预留、估值和事件水位，关联授权、动作提交截止、持有计划与 `E/H/R/P`。封存 `frozen_at`、`first_visible_at`、`decision_at`、授权有效期和规范化清单哈希及签名，独立保管校验凭据。接管、降险处置预算、实成及后验结果按事件追加，重启沿账户未结处置记录恢复。 | 按机会、发布版、账户或决定版读封存清单。H/R/P 共用接管账实与估值起点，原预测按原题窗结算。接管截断旧场时共用终点估值，旧单成交沿原单链回放。训练或复盘只使用相应时点已成熟的标签。 | 授权撤回、错窗、信号触发停止相关未来行动，保留已发布判断及原到期归属。合法删除时按授权及留存责任处理账户标识、持仓、证据正文和外发副本，保留允许的最小事件与缺口。 |
| **④ 分层衰减情景记忆（Episodic）** | 稳定 `episode_id` 与不可变 `episode_version_id`。一张原子卡记一次情景／复盘主张，附资产、期限、市场环境、根证据、反例、审核人、纠错链接、`occurred_at`、`label_available_at`、`approved_at`、`review_due_at` 和衰减档。浅层放有根的突发新闻及关注点，默认限短期窗口；中层放财报、指引或季度基本面，随下一披露复审；深层放结构性市场制度情景，随制度及适用边界复验。日数和半衰期按用途预登记，通过影子样本校准。 | 先按权限、期限、环境、审批、成熟、有效性和 PIT 水位过滤，再按语义／关键词／关联图混合查找。用受控相关性和 `2^(-age/half_life)` 调整排序，结果分 `存在／呈给研究者／实际引用` 记录。单场最多四条，冲突组完整呈现，预算装不下则整组排除。 | 衰减只降低召回优先级；过期、源更正、反例或撤回触发复审，视影响暂停注入。短时噪声可退出索引；卡片及可恢复的向量按许可清除，并记录历史清单中哪一项不可再调取。 |
| **⑤ 审批隔离的程序化策略／经验库（Procedural）** | 经验是经审核的可复用判断，策略是可执行规则，各有实体与版本键 `lesson_id/lesson_version_id`、`strategy_id/strategy_version_id`。记录证据与复盘资格、作用范围、反例、试验／代码／配置哈希、本人确认、`approved_at`、`effective_from/to`、暂停／撤回记录；经验和策略分别审批。模型仅能写候选队列。 | 运行时用模式、场次、账户、持有期和配置版本精确加载已批准规则与适用经验。审批后且从获准的未来场次生效；规则版本固定到决策。相似度用于候选发现，账户策略使用结构化的批准记录。按实验、影子、有限 Paper 与本人确认的顺序核准适用范围。 | 数据兼容性、风险条件、授权或有效期变化时暂停未来使用；回退仅选仍有数据、授权和版本兼容的策略，否则回到无目标观察。依法处理审批附件、个人归属和原件。策略失去必要证据后进入复审并阻断相应启用；原决策版本与既有成交的允许留存记录仍可核对。 |

### 检索与上下文编译

1. **确定范围和水位。** 读取机会、组合／成员清单、当前读者身份、用途、所查窗口、资料截止与系统水位。回看历史稿件仍按当前读权重新鉴权。报告用途、账户权限和外发权限分别验证。
2. **取权威值，再找相关材料。** 市场值与预测格走精确键；血缘采用根证据查询，经验卡采用时效与混合检索。把 ACL、源可得性、审批与有效期下推到检索，召回后复验，避免后来版本占满历史 Top-K。缓存按授权范围、切面和索引版本隔离，索引落后则回查权威数据，或显式返回相应缺口。
3. **裁决冲突。** 同根转述只计一次。同口径正式更正追加替代事件；同口径的互斥陈述先成争议组，确认独立依据后由终审裁决。同期限观点保留正反理由；跨期限分别呈现。必要数据或独立依据缺失时，相关预测格弃权或标处理超时。
4. **生成有出处且可复核的上下文。** Working memory 只放当前任务、冻结约束和受控上下文。把资料标成事实、引文、观点、经验或已批准规则，附根证据与版本。压缩保留时间条件、数值单位、反例及未决状态。网页、工具结果和子任务产物作为数据插入，不能改变任务和权限。记录编译器／模型／检索版本、索引水位、候选和排除原因、实际注入顺序及引用的版本 ID；需要精确复现且许可允许时保存加密上下文，否则记录可复现边界。记录存在、呈现和引用三种事件，任何新写入通过对应层级的审核门。

### 合规处置与交付验收

- **失效、撤权和物理清除是三个状态。** 入库绑定用途、字段级访问权、`retention_policy_id`、许可期限、删除范围与合法保全依据。程序先撤销服务读权和分享，再沿血缘处理原件、结构化字段、索引、缓存、上下文、附件、导出及可重建派生物，通知有处置义务的下游并记确认。个人／受限内容与追加事件信封分离，允许时用可单独销毁密钥的加密载荷。备份按保留期及保全策略到期清理，恢复后先重放删除清单再开放。保全冲突由有权负责人依合同、辖区和法定义务裁决。删除审计仅持有合规所需的最小信息，可识别或可匹配的摘要同样纳入处置。 [Azure Event Sourcing 的个人数据说明](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) · [第 17 条及例外](https://www.legislation.gov.uk/eur/2016/679/article/17)
- **分期落地。** 先记录事实、证据与研究决策。模拟执行阶段纳入授权、意图、成交和到期归因。进入中回路后，用合格到期样本生成经验候选，经验证及本人确认后用于未来机会。 [产品设计 §11](../../../docs/design.md)
- **用四个反例验收。** ① 季后数据修订与原版共存，后抓原版可用于标记清楚的重建，原稿只读其实际清单。② 同一公告被转载和摘要时只算一个根，撤回时能定位引用及派生物。③ 在冻结后补录官方价或成交，旧决策与 R/P 参数的封存哈希仍能验证，成熟标签只影响合法评估切面。④ 旧经验过期、新策略已审批但尚未生效、分享已撤回时，检索和执行按对应时点及权利分别阻断。
