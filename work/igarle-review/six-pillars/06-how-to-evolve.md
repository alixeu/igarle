# Pillar 6｜igarle 怎么自我调整与进化

核查日期 2026-11-26。近期证据覆盖 2024–2026 年，经典文献用于交代方法来源。论文回测、通用 Agent 基准、监管指导和 igarle 的设计提案各有适用范围。下文的节奏、样本要求和晋级规则是工程建议，具体阈值由 §9 的责任人在试验前登记。

## 1. 适用范围

快回路更新预先批准的统计参数，中回路验证候选，慢回路评估底座和后训练。 [产品设计 §9](../../../docs/design.md)

## 2. 六大流派横向对比

速度是适合 igarle 的迭代节奏。样本列描述证据需求，评估按独立日期或事件块估算功效，并保留各期限和市场环境的有效覆盖。证券格数、重复模型 rollout 和同一事件的多条提示不能当作独立标签。

| 流派 | 进化对象 | 进化速度 | 所需样本量 | 过拟合／中毒风险 | 成本与工程难度 | 一手 URL |
|---|---|---|---|---|---|---|
| A 在线统计与策略集成 | 权重、校准参数、风险缩放与休眠状态 | 日监测，周更新 | 低至中。少参数校准也需足够成熟日期和正负标签，状态切换需多个真实状态段 | 中。跟随短期噪声、专家同质化、频繁切换、把数据故障判成市场变化 | 低至中。需要点时台账、状态滞回、确定性复算和版本控制 | [AdaHedge](https://jmlr.org/papers/v15/rooij14a.html) · [在线窗口选择 2026](https://arxiv.org/abs/2609.29887) · [Markov switching](https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html) · [概率校准](https://scikit-learn.org/stable/modules/calibration.html) |
| B 自动量化研发 | 假设、因子表达式、特征集、模型与评估代码 | 周产候选，月／季验证 | 高。探索消耗大量可复算开发样本，独立前瞻块决定晋级 | 很高。多轮试验、幸存者偏差、成本模型漏洞、模型记住历史 | 高。隔离运行、点时数据、代码复核和实验账本 | [RD-Agent(Q)](https://arxiv.org/abs/2505.15155) · [AlphaEvolve](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) · [QuantaAlpha](https://arxiv.org/abs/2602.07085) · [Alpha-GPT](https://arxiv.org/abs/2308.00016) |
| C 免训练优化 | 提示、示例、检索规则、可表达为参数的角色路由 | 天／周产候选，月验证 | 低至中。轨迹和任务反馈可筛选，金融效应需独立前瞻块 | 中至高。指标投机、验证集反复使用、检索跨期泄漏、覆盖下降 | 中。需要固定预算、轨迹记录、评估器与候选配置 | [DSPy MIPRO](https://arxiv.org/abs/2406.11695) · [GEPA](https://arxiv.org/abs/2507.19457) · [TextGrad](https://arxiv.org/abs/2406.07496) |
| D 反思与经验库 | 证据绑定的经验块、检索和呈现策略 | 启用期限的标签成熟后产草案，月／季更新 | 中至高。需成败配对，块越多、交互越强，估计所需独立机会越多 | 高。结果倒推、模型自评偏差、经验递归传播、上下文坍塌或膨胀 | 中至高。需版本化、来源权限、随机消融、复审与撤回 | [Reflexion](https://arxiv.org/abs/2303.11366) · [FinCon](https://arxiv.org/abs/2407.06567) · [ReasoningBank](https://arxiv.org/abs/2509.25140) · [ACE](https://arxiv.org/abs/2510.04618) · [RBC](https://arxiv.org/abs/2610.18427) |
| E 预测后训练 | 底座模型权重、推理策略、概率或分布输出 | 半年／年评估，标签不足则延期 | 最高。需要跨状态真实结算事件、训练 rollout 和独立的未来保留期 | 很高。训练污染、单状态专精、奖励格式投机、极端置信度 | 高至很高。推理采样、训练算力、数据溯源、基线和复验 | [Outcome-based RL 2025](https://arxiv.org/abs/2505.17989) · [Future-as-Label 2026](https://arxiv.org/abs/2601.06336) · [Proper Scoring Rules 2026](https://arxiv.org/abs/2608.28482) |
| F 工业治理 | 晋级资格、生产版本、隔离与回退 | 持续监控，批次裁决 | 依最难检测的主指标和候选族大小定功效。风险硬故障可立即阻断 | 控制风险的机制本身也会失效。常见原因是影子串写、频繁窥视与漏记试验 | 中至高。需要独立验证、点时数据、权限隔离和可演练回退 | [WRC](https://doi.org/10.1111/1468-0262.00152) · [Romano–Wolf](https://doi.org/10.1111/j.1468-0262.2005.00615.x) · [AWS 影子](https://docs.aws.amazon.com/sagemaker/latest/dg/shadow-tests.html) · [Fed SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm) |

## 3. 一手证据与可迁移机制

### A｜在线权重、市场状态与衰减

乘法权重／Hedge 在看见成熟损失后按 `wᵢ ← wᵢ exp(−ηℓᵢ)` 更新再归一化。AdaHedge 自适应调节学习率。2026 年《Cost-Sensitive Online Window Size Selection for Portfolio Management》把不同估计窗口当作专家、把换手放进损失，区分追踪切换基线的 Fixed Share 和静态 Hedge。遗憾界依赖论文假设和比较器，对收益水平没有保证。igarle 可先影子比较固定权重与少数预注册窗口，等延迟标签成熟再按版本更新；发生漏交时用冻结的交付政策计分，避免奖励弃权或择易格。回撤和交易成本另做经济验收。[JMLR AdaHedge](https://jmlr.org/papers/v15/rooij14a.html) · [2026 年预印本](https://arxiv.org/abs/2609.29887)

用可在当时计算的波动率状态机控制风险，设置上下阈值、滞回和最短驻留期。Markov switching／隐状态模型可作影子，运行时只用过滤概率，平滑状态会引入未来信息。Moreira 与 Muir 的波动率管理研究是缩放的历史依据，McLean 与 Pontiff 对 97 个已发表因子的研究支持观察样本外及发表后衰减，不能把其结果外推成单个 igarle 策略的寿命。相对固定基线监控滚动净效用、评分差、换手、覆盖与数据健康，预注册降权、休眠及人工复核条件。某个 Regime 又变常见时先恢复影子取证。[Markov 示例](https://www.statsmodels.org/stable/examples/notebooks/generated/markov_regression.html) · [Volatility Managed Portfolios](https://www.nber.org/papers/w22208) · [McLean–Pontiff 论文 DOI，出版商元数据核实](https://doi.org/10.1111/jofi.12365)

### B｜由自动研发生成候选

Microsoft 的 RD-Agent(Q) 论文于 2025 年 5 月发布，官方仓库记录 NeurIPS 2025 接收。Research 生成假设，Development 通过 Co-STEER 实现并跑金融回测，反馈用于下一轮，调度器用多臂老虎机分配探索方向。DeepMind 2025 年 AlphaEvolve 以 Gemini 生成程序，自动评估后写入程序库，再演化下一轮；评估器主要作用于数学和计算问题。QuantaAlpha 2026 年预印本在量化挖掘轨迹上做变异和交叉，并约束复杂度、冗余和语义一致性。Alpha-GPT 的可核实原始论文是 2023 年的人机交互挖掘，可作谱系对照。igarle 可借用假设生成、可执行表达式、独立评估和试验账本，量化论文的作者回测及跨市场迁移结果仅支持继续验证候选。[RD-Agent(Q) 论文](https://arxiv.org/abs/2505.15155) · [Microsoft 仓库](https://github.com/microsoft/RD-Agent) · [DeepMind 官方发布](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/) · [QuantaAlpha](https://arxiv.org/abs/2602.07085) · [Alpha-GPT](https://arxiv.org/abs/2308.00016)

### C｜冻结模型，优化提示与工作流

DSPy 的 2024 年 MIPRO 论文优化多阶段程序各模块的指令和 few-shot 示例，使用下游指标与小批量评估处理模块贡献归因。MIPROv2 是 DSPy 的优化器。2025 年 GEPA 利用工具调用和失败轨迹作语言反思，沿 Pareto 前沿保留互补提示候选。2024 年 TextGrad 以语言反馈沿复合计算图传播修改建议，可把多 Agent 的模块提示或显式路由规则建成优化变量；路由效果仍需项目实验。优先优化可自动核查的缺证据率、引文核对和按时有效覆盖，最终与同场预测和风险结果联验。模型、检索语料时点、预算和路由权限随各次比较冻结。[MIPRO 论文](https://arxiv.org/abs/2406.11695) · [MIPROv2 文档](https://dspy.ai/api/optimizers/MIPROv2/) · [GEPA](https://arxiv.org/abs/2507.19457) · [TextGrad](https://arxiv.org/abs/2406.07496)

### D｜有证据的反思和经验库治理

Reflexion（2023）把轨迹反馈转成可供下一次尝试检索的语言反思。FinCon（2024）使用风险触发、分回合的 CVRF 概念级自我批评，更新投资信念。ReasoningBank（2025 预印本、OpenReview 标记为 ICLR 2026 Poster）从自评的成败轨迹双向提炼可复用策略，论文证据来自浏览和软件工程任务；igarle 应用已结算标签和风险事实给复盘定锚。ACE（2025）把上下文维护为增量条目，分生成、反思、编辑，以减少反复压缩造成的细节损失。ACE 的金融任务结果属于论文基准。[Reflexion](https://arxiv.org/abs/2303.11366) · [FinCon](https://arxiv.org/abs/2407.06567) · [ReasoningBank](https://arxiv.org/abs/2509.25140) · [ICLR 2026 记录，OpenReview 官方索引](https://api2.openreview.net/notes/search?term=ReasoningBank&limit=10) · [ACE](https://arxiv.org/abs/2510.04618)

2026 年 10 月预印本《Reliable Memory from Unstable Growth》直接研究 Randomized Block Curation。方法把相关经验分块，在练习任务上随机呈现或隐藏各块，估计块的平均边际效应，再用新练习样本比较整个经验库、筛后经验库和无经验版本。实验证据来自论文的 Agent 基准，支持把经验效果交给独立测量。平均边际效应取决于其他块的呈现分布；强交互时需事前把冲突或依赖条目绑在同块，或登记少数交互检验。在线经验库还需 §9 的证据、时效、权限及发布审批。[RBC 论文及实验](https://arxiv.org/html/2610.18427v1) · [产品设计 §9](../../../docs/design.md)

### E｜真实结果作为后训练信号

2025 年 Turtel 等《Outcome-based Reinforcement Learning to Predict the Future》在预测市场问题和新闻上，以负 Brier 为结果奖励，比较标准 GRPO、取消组内标准差缩放的 Modified-GRPO、ReMax 与 DPO 基线。论文报告标准 GRPO 可出现极端过度自信和训练崩塌。2026 年《Future-as-Label》用严格时点遮蔽的输入和真实结算事件做 Foresight Learning。2026 年《How Proper Scoring Rules Shape LLM Forecasting》在同一 Dr. GRPO 训练设定中比较五种适当评分规则，发现 Brier 与 Log 等选择会影响概率使用和校准表现。2025 年《LLMs Can Teach Themselves to Better Predict the Future》则按结果排序模型生成的轨迹再做 DPO，提供可比较的后训练路线。[2025 年 RL 论文全文](https://arxiv.org/html/2505.17989v1) · [Future-as-Label](https://arxiv.org/abs/2601.06336) · [2026 年评分规则对照全文](https://arxiv.org/html/2608.28482v1) · [DPO 论文](https://arxiv.org/abs/2502.05253)

OpenAI 的 o1 官方文章支持用 RL 改善通用推理。它公开的是数学、编程、科学等评估。Turtel 等把 o1 用作预测比较基线，直接公开金融／事件预测奖励证据来自上述论文。2024 年《Approaching Human-Level Forecasting with Language Models》和 2025 年《AIA Forecaster》提供检索、聚合和校准的冻结模型对照，可先检验训练复杂度是否带来增益。[OpenAI o1](https://openai.com/index/learning-to-reason-with-llms/) · [2024 年检索聚合](https://arxiv.org/abs/2402.18563) · [AIA Forecaster 技术报告](https://arxiv.org/abs/2511.07678)

### F｜工业门禁与过拟合治理

“90% 死于过拟合与反馈回路中毒”缺少公开可复核的行业分母、失败定义和观察窗口，不能作为行业失败率。机制有明确证据：搜索次数上升会放大择优偏差，重叠期限和共享市场冲击提高观测相关性，后验资料与模型参数中的历史记忆都可能泄漏，经验作者还可能把运气归因给自己并把错误写回。PBO 是指定候选集和验证设计下的回测过拟合度量。2026 年两篇预印本用点时新闻、去标识／保留标识、因子归因和简单策略对照检验 LLM 交易，具体发现限于论文市场和样本。把因子暴露、净效用和前瞻概率表现分别报告。[PBO 原论文](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) · [点时交易基准](https://arxiv.org/abs/2611.19530) · [财报与训练记忆预印本](https://arxiv.org/abs/2611.22177) · [RBC](https://arxiv.org/abs/2610.18427)

工业证据来自公开控制机制。金融的 Purged CV 清除交叠标签；若探索折把测试后观测纳入训练，再按依赖边界设置 embargo。igarle 最终采用 §9 的纯向前、成熟标签切分与独立未来保留期。White Reality Check 对候选族中最优者相对基准的表现做整体检验；Romano–Wolf stepdown 用联合重采样控制家族错误率，并定位哪些候选通过。两者都需要与序列依赖匹配的重采样和明确的检验族。AWS 文档给出生产请求镜像隔离和预设告警回退的工业实现。美联储、OCC、FDIC 的 2026 年 SR 26-2 已取代 SR 11-7，强调按模型风险和机构复杂度定治理强度。可以借鉴其治理思想；公开资料无法认定某家头部机构采用相同参数或完整组合。[López de Prado 原著](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086) · [White 原论文](https://doi.org/10.1111/1468-0262.00152) · [Romano–Wolf 原论文](https://doi.org/10.1111/j.1468-0262.2005.00615.x) · [AWS 影子测试](https://docs.aws.amazon.com/sagemaker/latest/dg/shadow-tests.html) · [AWS 回退](https://docs.aws.amazon.com/sagemaker/latest/dg/deployment-guardrails.html) · [Fed SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/SR2602.htm)

## 4. igarle 三速安全自进化引擎

三个回路共用同一套点时证据和实验记录。正式预测锁定 `机会、证券和期限、信息截止、原始输出、校准与策略版本、交付时点、模型知识截止或版本证据、标签可得时刻`。每次试验再锁候选配置和父版本、变化项、点时数据版本、训练与保留边界、假设成交配置、比较族、预算及责任人。正式、影子、历史回放、合成任务按现有资格分别入账。更正追加版本。由确定性任务依成熟标签推进，Agent 只提交待评审差异。各回路复用 §9 的同场配对和全计划口径。[产品设计 §9](../../../docs/design.md)

### Fast Loop｜天–周级，纯统计与确定性动作

| 触发 | 动作 | 护栏 |
|---|---|---|
| 周期到达且有新增成熟标签 | 分模式、期限滚动拟合低自由度校准器。以恒等映射或冻结基准对照，样本稀疏时用向基线收缩的逻辑校准。保存原始 p、校准 p、拟合窗口、标签水位和版本 | 上涨标签保持原价格合同。按时点做逐折样本外检验，报配对 Brier、Log 和可靠性图、覆盖与独立块数。资格不足继续使用已批准基线。等距或等频分箱等诊断随比较冻结 |
| 日度波动率或 Regime 越过已登记阈值 | 确定性状态机限速缩放风险，记迁移理由、过滤概率或波动率估计、驻留时长和当日目标差异。已验证的专家权重可在批准边界内随成熟损失变化 | 始终检查账户已有风控边界、换手预算和授权。紧急规则可降险，超出批准边界走中回路。先影子验证 HMM、Fixed Share 或新增专家 |
| 数据／模型静默漂移哨兵触发 | 区分输入缺失、字段语义或时点异常、模型输出结构／弃权率漂移，以及有标签后才可判定的真实损失漂移。软触发先缩小曝险、降权或休眠；硬触发阻断受影响格和新增目标 | 对模型版本和固定哨兵输入做差分，输入与性能分开告警。自动回到仍合法、兼容且健康的已批版本；否则无目标观察。对已送在途单按原账户授权和职责对账 |

自动动作限于事先批准的统计递推、阈值、回退范围与权限，**零 LLM 改写**。重跑以策略版本、标签水位和窗口唯一标识同一更新，发布前复查停发状态和授权，回退记录保留触发证据。窗口、阈值、风险升档规则和校准器类型变更作为独立候选入中回路。[校准文档](https://scikit-learn.org/stable/modules/calibration.html) · [Volatility Managed Portfolios](https://www.nber.org/papers/w22208) · [产品设计 §9](../../../docs/design.md)

### Medium Loop｜月–季级，假设生成、随机块消融、影子赛马

1. **从成熟成败复盘提候选。** 取已启用期限的合格标签、风险真值和原证据，并列记录好结果／差结果与好过程／差过程。ReasoningBank 式反思生成 `问题、证据、反例、适用期限／Regime、拟改项、预期机制、失效条件、成本、责任人`。GEPA／DSPy 生成提示、检索或路由变体；RD-Agent(Q) 式流程提出可复算特征；ACE 只作有来源的经验条目增删。模型运行在隔离的研究环境，由独立评估器评分，记录全部参数搜索、失败和重试。首批可选择一个改动与现行版本比较。[ReasoningBank](https://arxiv.org/abs/2509.25140) · [GEPA](https://arxiv.org/abs/2507.19457) · [RD-Agent(Q)](https://arxiv.org/abs/2505.15155) · [ACE](https://arxiv.org/abs/2510.04618)
2. **离线防污染复算与随机块消融。** 用点时新闻、价格、候选池和检索快照，保留退市和漏发。按日期／共享事件分组，清除重叠窗及尚不可得标签，并列模型可能记住历史的时期。对经验先冻结同一份提示、模型、预算及检索候选，在开发机会依日期／事件块随机呈现经验块，保存随机种子和呈现、引用、结果差。冲突经验整组随机，每次最多四条。配额使呈现相关时，记录分配概率与约束，并按该分配设计估计；对样本稀少的块保持待定。另用独立练习块比较无经验、全合格经验和筛后经验三个政策，三者执行同一呈现上限。重复采样的同日结果先按日期／事件归并。[RBC 全文](https://arxiv.org/html/2610.18427v1) · [点时交易基准](https://arxiv.org/abs/2611.19530) · [产品设计 §9](../../../docs/design.md)
3. **同场前瞻影子。** 现行版与冻结候选同一机会、信息集、预算约束、发布截止、标签窗及 R/P 假设成交规则。影子隔离写入，无券商订单。双边完整格报配对差，全计划有标签且有预冻结基线的格用共同回退政策评估，原格的迟到、漏发和弃权仍计覆盖损失。按模式、期限和市场环境报分，并检查成本、尾部、及时覆盖和适用范围。Paper 实际成交归原承担方法。[产品设计 §9](../../../docs/design.md) · [AWS 影子测试](https://docs.aws.amazon.com/sagemaker/latest/dg/shadow-tests.html)
4. **多重检验与人工启用。** 冻结主指标、净改善下限、覆盖、最小有效日期块、族定义和裁决时点。候选较多时可先用 WRC 检验族内最佳策略是否有增益，再用预登记的 Romano–Wolf stepdown 定位通过的候选；若仅有一个候选，按预登记块级配对检验执行。重采样时让同日、共享事件、重叠期限和各候选差值一起移动，块长做事前登记及敏感性检查。市场结构变化或有效块过少时延期。反复查看同一未来窗口须预注册序贯规则或留到冻结裁决点；看过的窗口转开发，修改版另找未来窗口。按冻结口径审统计与复算，独立风控校验适用边界，策略候选另经获批有限 Paper 试用与终审，负责人启用于未来场次。经验块独立审批和失效，交易仍按账户授权。[White](https://doi.org/10.1111/1468-0262.00152) · [Romano–Wolf](https://doi.org/10.1111/j.1468-0262.2005.00615.x) · [产品设计 §9](../../../docs/design.md)

**首次前瞻裁决。** §11 的混合预测试验共用 LLM 冻结名单和基线。按事前基线波动尺度归一化 CRPS 改善，拟启用路线及高低波动层各验覆盖和下界。日期块共同抽样并保留缺格日，空抽样计入下界。改发现策略时另登记同目录、同预算的规则对照，以独立事件集核选样。根据规则组漏根比例、数量和日期分流，补题空间不足时按预登记附加催化剂复核增量。预测试验另报检出正增益和达到启用线的能力。 [产品设计 §1.1、§11](../../../docs/design.md)

### Slow Loop｜半年–年级，底座模型与范式升级

**以真实前瞻标签与跨 Regime 功效触发。** 先测「现行冻结底座＋校准」与「新底座＋同一流程／预算」；资料足够时增加 SFT／DPO 及 RLVR 候选，分别量化底座升级、流程和后训练贡献。训练集只接收来源有效、按原时点输入可复现、已结算的结果，模型生成的轨迹可提供动作与候选，但奖励由独立结果核验器计算。同一市场事件的多个证券、新闻变体和同题多 rollout 归事件块。按时间和环境做开发与独立前瞻留出，保留发行人、波动、方向和期限分层；检查候选底座训练截止的可证程度，证据缺失时以真正未来窗口为主。独立块数按效应量、相关性和市场环境估算。 [Future-as-Label](https://arxiv.org/abs/2601.06336) · [DPO](https://arxiv.org/abs/2502.05253)

**奖励、验证和实用价值分别登记。** 上涨概率用 `−(p−y)²` 或 `y log p + (1−y) log(1−p)`。Brier 有界，Log 对自信错误惩罚更强。有穷 Log 分数要求事先登记共同概率区间，并在同一受约束域使用。CRPS 适用于冻结完整收益分布 `F` 的任务，奖励为 `−∫(F(z)−1{z≥y})² dz`；现有收益点估计继续用幅度误差。对无效格式、无标签、弃权和超时先冻结处理及覆盖合同，防止靠未给概率规避损失。GRPO 变体有独立试验臂，监控输出有效率、极端概率、校准、尾部和 Regime 失衡；经济验证按相同 R/P 假设、费用、回撤、覆盖和每份及时报告成本执行。前瞻主指标与风险门槛均通过后才走有限 Paper 与人工启用；性能告警触发复核或回退，标签不足时保留现行策略并继续观察。[严格适当评分规则](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf) · [预测 RL](https://arxiv.org/html/2505.17989v1) · [评分规则对照](https://arxiv.org/html/2608.28482v1) · [产品设计 §9](../../../docs/design.md)

**首轮落地顺序。** 先把正式标签水位、版本化评分、哨兵和回退链做成可演练流程。第一项中回路实验在「现行经验政策、无经验、随机块筛后经验」中预注册一项主比较，其余作已登记的次要比较，先用离线机会验证流程，再拿新前瞻窗口裁决。慢回路先积累标签并评估冻结底座，训练资源随独立标签和环境覆盖过线后启用。
