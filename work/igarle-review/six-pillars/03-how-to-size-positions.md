# Pillar 3 · 怎么确定仓位

**igarle 采用单账户滚动目标。** 每场三日预测独立封存、独立评分。账户从动态发现的合格对象中，经可执行收益和权限校验后接管一份有效目标。基础档用收缩净期望、分组预算、波动缩放和缓冲调仓。进阶档加入 HRP、联合尾部约束与整股优化。NCO、稳健 Kelly、多期优化及三批轮动子账进入影子比较。

## 1. 适用范围

账户采用滚动的唯一活跃目标。基础档以整股运行，进阶优化和碎股按阶段验证。 [产品设计 §5](../../../docs/design.md)

## 2. 六大仓位流派横向对比

抗估计误差和抗重叠的评级是面向 igarle 的判断，取决于数据、约束和实现。工程阶段指下文三级路线。

| 流派 | 输入需求 | 抗估计误差 | 抗相关性重叠 | 换手控制 | 工程复杂度 | 适用阶段 | 一手 URL |
|---|---|---|---|---|---|---|---|
| A 波动率目标、风险平价 | 波动预测、风险预算。等风险贡献另需协方差 | 中高，省去逐票均值估计，仍有波动跳变和滞后 | 倒波动低，协方差及因子预算中高 | 本身弱，可加缓冲和缩放速率上限 | 低至中 | 一级基线 | [Bridgewater](https://www.bridgewater.com/research-and-insights/the-all-weather-story) · [Man Group / AHL](https://www.man.com/insights/the-impact-of-volatility-targeting) · [Moreira–Muir](https://www.nber.org/papers/w22208) · [Maillard 等](https://www.pm-research.com/content/iijpormgmt/36/4/60) |
| B Kelly、分数 Kelly、分布稳健 Kelly | 联合净收益分布及现金条款，稳健变体另需分布集合 | 全 Kelly 低，收缩和分数化后中，取决于尾部口径 | 有联合情景时中高，逐票各算再相加时低 | 本身弱，可加交易成本及换手约束 | 中至高 | 一级仅借鉴收缩，三级影子 | [Kelly 1956 原文](https://www.princeton.edu/~wbialek/rome/refs/kelly_56.pdf) · [Thorp](https://www.edwardothorp.com/articles/) · [MacLean–Thorp–Ziemba](https://doi.org/10.1142/7598) · [Baker–McHale](https://doi.org/10.1287/deca.2013.0271) · [Sun–Boyd](https://web.stanford.edu/~boyd/papers/robust_kelly.html) |
| C MVO、Black–Litterman、多期凸优化 | 均值/协方差，BL 另需先验、观点和误差，多期另需成交/成本和未来各步输入 | 裸 MVO 低，协方差收缩、置信度及硬约束可提升 | 中高，依赖因子、穿透及协方差 | 强，直接建模单期及多期交易成本 | 中至高 | 二级单期，三级多期 | [Markowitz](https://doi.org/10.1111/j.1540-6261.1952.tb01525.x) · [Black–Litterman](https://doi.org/10.2469/faj.v48.n5.28) · [Boyd 等](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html) · [cvxportfolio](https://www.cvxportfolio.com/en/stable/optimization_policies.html) · [Grinold](https://www.pm-research.com/content/iijpormgmt/15/3/30) |
| D HRP、NCO | 收缩协方差、稳定聚类，NCO 另需簇内外目标 | HRP 中高，NCO 中高且依赖簇稳定性及子优化输入 | 高，同类争同一簇预算，再叠加穿透硬限额 | 本身弱，簇冻结与成本项可改善 | 中至高 | 二级 HRP，三级 NCO | [López de Prado 2016](https://www.pm-research.com/content/iijpormgmt/42/4/59) · [作者的 HRP/NCO 方法页](https://www.quantresearch.org/Innovations.htm) · [NCO 2019](https://doi.org/10.2139/ssrn.3469961) · [Ledoit–Wolf](https://www.pm-research.com/content/iijpormgmt/30/4/110) |
| E 多策略风险预算、Aim Portfolio、无交易带 | 策略/信号组合、现仓、风险预算、预测衰减与边际成本 | 中，可抑制目标抖动，风险预算和衰减仍须验证 | 中高，前提是账户总风险按标的、发行人和因子合并 | 强，可同时控制步长、小单以及账户总换手 | 中至高 | 一级缓冲，二级受约束平滑，三级动态预算 | [Millennium](https://www.mlp.com/approach/) · [Gârleanu–Pedersen](https://www.nber.org/papers/w15205) · [Davis–Norman](https://doi.org/10.1287/moor.15.4.676) |
| F 整股 MILP、碎股、参与率、CVaR | 报价/量、可动用资金、股数及精度、券商资格、联合损失情景 | 整股/碎股对预测误差中性，CVaR 依赖尾部数据 | 取决于联合情景和穿透硬约束 | 中高，可限成交量、换手、最小单和成本 | 中至高 | 一级整股基线，二级开始比较 MILP 与碎股 | [MOSEK](https://docs.mosek.com/portfolio-cookbook/transaction.html) · [PyPortfolioOpt](https://pyportfolioopt.readthedocs.io/en/latest/Postprocessing.html) · [Alpaca](https://docs.alpaca.markets/us/docs/fractional-trading) · [IBKR](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=percentVolumeModal) · [Rockafellar–Uryasev](https://sites.math.washington.edu/~rtr/papers/rtr179-CVaR1.pdf) |

- **A**　Bridgewater 的公开 All Weather 说明强调增长和通胀环境下的风险平衡。倒波动权重 `w_i ∝ 1/σ_i` 是简单基线，等风险贡献要求 `w_i(Σw)_i/(wᵀΣw)=b_i`，其中 `Σ_i b_i=1`。组合波动目标缩放为 `min(g_max, σ*/√(wᵀΣw))`。Moreira–Muir 在 2017 年刊文的构造用上一月实现**方差**的倒数缩放月收益，Man 的目标波动实践讨论用**波动率**口径做缩放。一级采用无借款、只向下压风险的版本。 [All Weather](https://www.bridgewater.com/research-and-insights/the-all-weather-story) · [Man](https://www.man.com/insights/the-impact-of-volatility-targeting) · [Moreira–Muir 原文](https://www.nber.org/system/files/working_papers/w22208/w22208.pdf) · [等风险贡献论文](https://www.pm-research.com/content/iijpormgmt/36/4/60)
- **B**　Kelly 最大化期望对数财富增长。二元固定赔率 `b`（每下注 1 的净赢额）、胜率 `p` 下，内点解 `f*=(bp−(1−p))/b`，资产涨跌幅分布须按实际幅度建模。多资产用延续财富 `1+wᵀR−C(Δw)>0` 的联合情景最大化期望对数，分数 Kelly 可沿可行现金锚点向最优仓位只移动 `κ∈(0,1)`。小收益近似用 `μ̃ᵀw−½wᵀE[RRᵀ]w`，`E[RRᵀ]=Σ+μμᵀ`，忽略均值外积需说明近似。igarle 候选先将 `μ̂` 向零收缩，同时收缩协方差并约束换手，再比较对估计误差的处理。Sun–Boyd 用一组可能的分布求最坏期望对数增长，Baker–McHale 的单注胜率参数结果支持对估计误差缩注，多资产收缩组合是本文的工程候选。 [Kelly](https://www.princeton.edu/~wbialek/rome/refs/kelly_56.pdf) · [Thorp 的 Kelly 与分数 Kelly 著述](https://www.edwardothorp.com/articles/) · [MacLean–Thorp–Ziemba](https://doi.org/10.1142/7598) · [Baker–McHale 登记摘要](https://api.crossref.org/works/10.1287/deca.2013.0271) · [Sun–Boyd](https://web.stanford.edu/~boyd/papers/robust_kelly.html)
- **C**　MVO 将估计收益与组合方差权衡。BL 以市场均衡先验 `π` 为锚，按观点矩阵 `P_v`、观点收益 `Q` 和观点误差 `Ω` 更新，常用写法为 `μ_BL=π+τΣP_vᵀ(P_vτΣP_vᵀ+Ω)⁻¹(Q−P_vπ)`。Boyd 等把预期收益、风险、交易及持仓成本写进滚动凸优化，每次执行第一步后重算。Grinold–Kahn 主动管理框架用主动预测、风险和实现约束判断组合价值。Grinold 的原始基本定律给出理想化 `IR≈IC√BR`，日更三日预测与同类证券的有效广度应按相关性折扣。 [Black–Litterman 出版登记](https://api.crossref.org/works/10.2469/faj.v48.n5.28) · [Boyd 等](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html) · [cvxportfolio 成本](https://www.cvxportfolio.com/en/stable/costs.html) · [Grinold 原论文](https://www.pm-research.com/content/iijpormgmt/15/3/30)
- **D**　HRP 按相关距离层次聚类、准对角排序、递归二分配风险，避开全矩阵求逆。2019 NCO 工作论文先优化簇内组合，再优化簇间组合，旨在削弱噪声及病态结构对解的放大。NVDA/AMD/AVGO 可共享半导体预算，QQQ/SPY 应另外按当时成分穿透检查；两组均为方法示例，具体重叠须按决策快照核实。树的切分会随估计变化，危机时跨簇相关性会上升。 [HRP 论文页](https://www.pm-research.com/content/iijpormgmt/42/4/59) · [作者方法与论文索引](https://www.quantresearch.org/Innovations.htm) · [NCO 登记摘要](https://api.crossref.org/works/10.2139/ssrn.3469961)
- **E**　Millennium 官网证实多策略业务与严格风险框架。Citadel 官方页面在本次核查返回 403，具体资金分配、回撤止损或按 Pod 配额没有核实。以 Pod-Shop 集中看总风险的组织思路为参考，可在研究侧为策略 `k` 登记风险上限 `b_k`，按 `min(1,b_k/σ_k)` 压缩提案，再汇总到账户重验相关敞口和现金，限制此规则的适用范围为同一有授权账户。Gârleanu–Pedersen Proposition 2–3 在二次交易成本模型中构造面向当前与未来目标的 Aim Portfolio，然后只移一部分。比例成本下的无交易区域另有 Davis–Norman 理论依据，工程中的有限窗口与绝对阈值需单独验证。 [Millennium](https://www.mlp.com/approach/) · [Citadel 官网，本次访问受限](https://www.citadel.com/what-we-do/) · [Gârleanu–Pedersen 原稿](https://www.nber.org/system/files/working_papers/w15205/w15205.pdf) · [Davis–Norman 登记摘要](https://api.crossref.org/works/10.1287/moor.15.4.676)
- **F**　整股把权重目标映射为整数股数，碎股可压低最小仓位及跟踪偏差。Alpaca 当前官方文档列出合资格标的、最低名义金额、`qty` 与 `notional` 二选一和 DAY 等条件，实际下单按账户、资产、订单类型、时段和产品授权重核。参与率约束针对可用交易窗口的成交量，IBKR 文档是参与率机制的例证。Rockafellar–Uryasev 给出了基于联合情景的 CVaR 线性化。 [Alpaca 碎股](https://docs.alpaca.markets/us/docs/fractional-trading) · [IBKR 参与率](https://www.interactivebrokers.com/en/trading/ordertypes.php?m=percentVolumeModal) · [CVaR 原文](https://sites.math.washington.edu/~rtr/papers/rtr179-CVaR1.pdf)

## 3. igarle 三级演进式仓位引擎

账户按 **事前终值情景 → 风险调整净期望 → 股数映射 → 执行风控与对账** 推进。基础档在 `B` 封存可回放的历史路径，对提前接管、到期复决、成交和未退出余仓逐步估值至 `C₃`。研究 `O→C₃` 单独评分。联合风险用共同日期情景或协方差。账户现金、现仓及在途以接管快照为基准，R 与 P 在同一起点分别核算。 [产品设计 §5–7](../../../docs/design.md)

### 一级 · 可复算基线，单账户滚动调仓

1. **从预测到风险调整净期望。** 在接管快照上重放 §6.1 的持有政策，以路径中各次实际假设持股及现金计算毛收益分布 `F_i`，按同一参考中价列毛值，价差和费用在 `c_i` 单计。路径不足以复算提前复决和受阻状态时停该项新增。对历史预测均值 `m_j` 和同口径成熟收益 `r_j`，取 `ρ=clip(Σ_j m_j r_j/(Σ_j m_j²+λ_ρ),0,1)`。`λ_ρ≥0` 与窗口事前冻结。数据不足时沿已批准共用池回退或停新增。令 `μ_i=E_F[R_i]`、`ℓ_i=E_F[max(−R_i,0)]`、`n_i=ρ μ_i−c_i`、`e_i=n_i−λℓ_i`。成本 `c_i` 相对同一参考中价估算双边点差、费用及滑点，`λ≥0`。新增须有研究支持且 `n_i>0`、`e_i>0`。筛选代理只用于判断，实际成本依主文 §6–7 单计。
2. **先按因子/穿透分组，再在组内配权。** 以三日同窗风险估计 `σ_i` 加预登记下限 `σ_floor>0`，设 `s_i=max(e_i,0)/max(σ_i,σ_floor)`。用当时发行人、行业和指数身份建立互斥的主分组 `G`，用当时可得的基金实仓文件建立穿透矩阵 `A`，按主文 §10.1 核余量上界、失效和缺行。版本固定每组权重上限 `b_G`，令 `s_G=max_{i∈G}s_i`、`g_G=b_G min(1,s_G/s_ref)`，其中 `s_ref>0` 为冻结尺度且 `Σ_G b_G≤1`。组内 `a_i=g_G s_i/Σ_{j∈G}s_j`，空组为零。组规模取最大合格分数，重复相似信号可以分走同组预算，无权按标的数扩大预算。用全部风险敞口（含旧仓）核目标波动，无旧仓时直接用 A 派组合缩放，旧仓显式存在时沿 `w_lock+z a` 选使三日风险低于批准上限的最大可行 `z∈[0,1]`，限额同解或交给下游投影重验。余额留现金。旧仓及已有超限时进入核准的降险流程。
3. **先把连续目标转成换手意图。** 一级取当前无成本目标 `a_t` 为 Aim 的基线，已核权重 `w^0` 作为基点。`h_i=η(a_{t,i}−w_i^0)`，`η∈(0,1]`，示例可先影子比较固定步长与同口径直接追目标。若 `|h_i|≤δ_i` 不调，否则交易 `sign(h_i)(|h_i|−δ_i)`。这是 `min_z ½(z−h_i)^2+δ_i|z|` 的软阈值解。`δ_i` 以账户权重计，固定最小调仓差额和按点差增加的成本缓冲可预登记。硬风险、授权及禁止增持条件在下一步重验。离散执行另有券商最小下单量。连续目标的成本缓冲用于择时，经济账按实际或共同模型价费记一次。
4. **硬约束与执行。** 将候选投影到长仓、无借款、现金、单票、发行人、行业、换手和容量约束内。接管快照提供现仓和资金。所有旧仓都入风险，按持有计划和授权决定是否可变更。固定头寸的市值扣除只用于映射可配置资本，购买依实证现金和额度。整股化后再校验。研究弃权可产生无新增目标，持仓到期和证伪仍各自推进。有效零权重须有明确裁决、权限及可卖量。

**各档共用的执行检查。** 以已证仓位加全部在途可能成交量及新委托，核每个可达部分成交状态的现金、可卖量、产业穿透和其他硬上限。从行业初始 30% 调成等量换仓时，先成的 15% 买单会造成 45% 敞口。先证实卖出释放足量额度，再重算买单。撤中和未知余量纳入最坏占用。已超限且比例限额因成本无法通过常规降险时，独立授权的只减仓按同组盯市价核费后权重、加回可证成本的权重和累计预算。无可行股数时登记待处置及不可行约束。 [产品设计 §6.2](../../../docs/design.md)

### 二级 · HRP 去重、前瞻 Aim、尾部硬限额、整数/碎股映射

**HRP 与因子去重。** 统一收益频率和回看窗，用已知的同日期联合收益算 `S`，例如 `Σ̃=(1−λΣ)S+λΣ diag(S)`，`λΣ` 用冻结的收缩估计或少量登记候选。`D_ij=√((1−corr_ij)/2)`，固定层次聚类连接法、重算频率和稳定证券 ID 破同分。HRP 对二分的两侧 `L,R` 分别用倒方差权重 `v_C∝1/diag(Σ̃_C)` 算 `V_C=v_CᵀΣ̃_C v_C`，左分配比例 `V_R/(V_L+V_R)`，右边取余，递归得到 `h_i^{HRP}`。工程组合可沿用一级有现金锚的组规模 `g_G`，用 `a_i=g_G h_i^{HRP}s_i / Σ_{j∈G}(h_j^{HRP}s_j)` 在组内分配，再做账户波动缩放。对同主风险标签的证券，组预算按组最大分数计算一次。`Aw` 同时核发行人、行业、指数重合及 ETF 的杠杆方向敞口。未获核准的穿透缺失不能视作零暴露。 [López de Prado](https://www.quantresearch.org/Innovations.htm) · [Ledoit–Wolf](https://www.pm-research.com/content/iijpormgmt/30/4/110)

**Aim Portfolio 与受限无交易带。** 令 `a_{t,0}` 为本场连续目标，`a_{t,k}` 为决策 `t` 时用冻结衰减规则推算的 `t+k` 无成本目标。初版令净优势在第 `k` 步缩为 `φ^k max(e_i,0)`，沿用上述含现金的构造重算，`φ∈[0,1]`。停止采信后该场信号的未来贡献归零，风险数据或资格缺失仍按无目标规则处理。取 `a_t^aim=Σ_{k=0}^K ω_k a_{t,k}`，`ω_k=β^k/Σ_{j=0}^K β^j`，`β∈[0,1]`，`K` 固定为至多该场剩余有效日数对应的未来决策步数。只用 t 时所知数据推算，禁止读入后续真实报告。令 `y=w^0+η(a_t^aim−w^0)`，连续执行目标解 `min_{w∈F} Σ_i ½ d_i(w_i−y_i)^2+κ_i|w_i−w_i^0|`，`d_i>0`，`κ_i≥0`。逐资产无耦合时无交易条件为 `|y_i−w_i^0|≤κ_i/d_i`。账户有预算与尾部耦合时，以联合可行解为准，记录哪些成交由硬风险约束驱动。若要对可选调仓硬性禁动，可先固定带内坐标；若现持仓已超限，只走获准的降险裁决。该式取 GP 的前瞻及部分调仓思想，步长、有限衰减和附加 `L1` 成本是 igarle 候选。 [Gârleanu–Pedersen，Propositions 2–3](https://www.nber.org/system/files/working_papers/w15205/w15205.pdf) · [Davis–Norman](https://api.crossref.org/works/10.1287/moor.15.4.676)

**硬约束集 `F`。** 权重以接管快照净值为分母，已证旧仓也按该快照估值。现金及成本留足，单票 `0≤w_i≤u_i`，同发行人、行业与穿透敞口为 `Aw≤b`。日换手用 `Σ_i |w_i−w_i^0|≤T_max`。库存、可卖、停牌、财报窗、现金、授权和停发在相应层生效。联合情景按同日起止构造，纳入旧仓、共同冲击和已登记财报跳空。声明窗口、最小有效尾部日期块、场景权重与口径。现金计零收益时，损失 `L_s(w)=−r_sᵀw` 可另加一次费用上界。对 `p_s≥0` 且 `Σ_s p_s=1`，引入自由阈值 `v` 与 `u_s≥max(0,L_s−v)`，以 `v+Σ_s p_s u_s/(1−α)≤L_max` 约束尾损。样本不足按登记回退。旧仓导致硬限额不可行时由独立降险授权裁决。 [Rockafellar–Uryasev，§2](https://sites.math.washington.edu/~rtr/papers/rtr179-CVaR1.pdf)

**小账户整股 MILP。** 设 `q_i^0` 为已核股数，最终股数 `q_i=q_i^0+n_i^+−n_i^-`，`n_i^±` 为非负整数交易量，必要时用方向二元量禁止同票同批买卖。把连续目标 `w_i*` 转成目标美元 `Vw_i*`，冻结中间价 `m_i`，以 `e_i^q≥|m_iq_i−Vw_i*|` 线性化跟踪偏差。求解 `min Σ_i a_i^q e_i^q + κ_cost C + κ_turn Σ_i m_i(n_i^++n_i^-)`，其中 `a_i^q>0`，`C` 为可计算的费用及冲击项，可使用分段线性保守成本。约束包括：

- `q_i≥0` 且 `n_i^-≤q_i^sellable`。仅管理旧仓按授权保持或减持。停牌、缺授权及无合格报价的方向交易量为零。
- 冻结买入按卖价/买单限价上界、卖出按买价/保守卖出所得。合格买入金额加费用上界受真实现金、购买力与预留控制。首轮买单仅用已核可动用资金；需先卖时，计划标为分阶段，核卖出成交、资金及新报价后重解，剩余卖出意向不作买入对价。
- 方向分别裁剪到 `min(该侧可执行股数, floor(ρ_part × 该获准窗口预估市场股数))`，按离散单位折算。对有批准能力的实时参与率，在窗口内依已观测市场量更新；薄量和浅盘口都可能阻断。Paper 成交事实不足以证明容量。
- 股数映射回 `w_i=m_iq_i/V` 重验限额、CVaR 和换手，然后进入共用的部分成交检查。若限额按成交后净值计算，使用扣除该状态费用后的净值校验，或对净值建立可证明覆盖全部状态的保守界。
- `L1` 目标、线性费用和情景 CVaR 下可写成 MILP。二次跟踪误差或精确的方差限制会改变问题类别，整股版本可保留线性的硬尾限额，在最终复核使用已批准的波动门槛。求解超时仅接受预登记误差内且通过独立可行性校验的解；无可用解回到已批准、同样通过硬限额的映射或阻断。按稳定标识做同值解的字典序裁决，冻结求解器、精度和终止规则。

**碎股分支。** 对已获授权且支持的资产，用券商数量步长定义 `q_i` 的可行网格，未支持资产仍保留整股。先解连续问题再向获准精度映射并重验现金、CVaR、最小金额及各限额，需要时在混合步长模型中一起求解。可行性校验和 §6 发单顺序共用。MILP/碎股作为新策略或执行政策另行获批，§8 当前整股按比例向下取整的共同 R/P/影子假设成交版本继续承担同场公平对照；若比较新的成交政策，预登记新版并各跑成对对照，明确是权重改进还是映射改进。 [MOSEK 成本与整数构造](https://docs.mosek.com/portfolio-cookbook/transaction.html) · [PyPortfolioOpt 交易后处理](https://pyportfolioopt.readthedocs.io/en/latest/Postprocessing.html) · [Alpaca](https://docs.alpaca.markets/us/docs/fractional-trading) · [产品设计 §7](../../../docs/design.md)

### 三级 · 受控比较 NCO、BL、稳健 Kelly 与多期凸优化

- **替换去重或权重模块做消融。** NCO 对每簇算约束内最小方差或收缩净收益解，以簇组合为列组成矩阵 `U`，簇间风险 `UᵀΣ̃U`、期望 `Uᵀμ̃`，再解簇权重 `v`，得标的仓位 `Uv`。BL 把可用的基准和观点置信度引入收益先验。分布稳健 Kelly 则影子比较 `max_{w∈F} min_{p∈P} Σ_s p_s log(1+wᵀr_s−C)`，对每个入选情景设置严格正的财富下界，`P` 按历史可复算扰动或少量压力分布预登记。三者沿用同一合规和离散执行边界，逐项与二级配对。 [NCO](https://doi.org/10.2139/ssrn.3469961) · [Black–Litterman](https://doi.org/10.2469/faj.v48.n5.28) · [Sun–Boyd](https://web.stanford.edu/~boyd/papers/robust_kelly.html)
- **用实际持仓滚动优化。** 若上游已有一致的各步边际收益预测，可在每个决策解 `max Σ_k [μ_kᵀ w_k−γ w_kᵀΣ_k w_k−C_k(z_k)−θ||z_k||_1]−C_terminal(w_K)`，其中 `z_k` 为相对该步预测交易前仓位的交易，冻结现金自融资、旧仓、各步风险/成交约束及终端条件，只执行首步。若只有 T+3 总收益分布，先沿用二级 Aim，或预登记一致的期限结构和衰减模型再推算边际收益。不可在连续三步各塞一遍同一 T+3 总收益。换手项计入额外偏好或冲击，避免与 `C_k` 重复扣同一预测成本。 [Boyd 等](https://web.stanford.edu/~boyd/papers/cvx_portfolio.html) · [cvxportfolio 成本](https://www.cvxportfolio.com/en/stable/costs.html)
- **晋级及复算。** 固化输入分布版本、行情锚点 `B`、接管快照、成熟标签窗、风险矩阵和聚类树、成分穿透日期、成本和报价、授权与收缩参数、各阶段权重和现金、限额余量、被拒原因、求解器状态、原单归属及最终股数。比较基线至少含 H 原仓不动、整股等权、一级规则与二级。从同一接管财富和终点评估 `R−H`、`P−R`、`F_window−P`，另报越窗项及全账户真实成本和净值。按 §9 逐时向前，只用当时已成熟数据，清除边界重叠标签，按日期块估计区间并与非重叠窗口做敏感性比较。事前登记尾损、换手、求解无解率、成交可达率和费用后相对 H 的改善门槛。每个候选走离线、前瞻影子、受控 Paper 和批准。 [产品设计 §7](../../../docs/design.md) · [产品设计 §9](../../../docs/design.md)

## 4. 单账户滚动平滑 vs 3 子账 Tranche

按交易日历，假设第一场在第 `d` 个交易日的常规开盘前按时发布，其 O 是 `d` 开盘，C₃ 是 `d+2` 收盘。后两场各顺延一个交易日。因此 `d+2` 同时是三场的第 3、2、1 日。分别记研究 O、市场锚点 B 和接管生效估值。 [产品设计 §2、§7](../../../docs/design.md)

| 取舍 | 单账户滚动平滑 | 3 个 Tranche 轮动子账 |
|---|---|---|
| 资金与时钟 | 全部可配置资本共用。正常情况下每天最多一次有效目标接管，按核实持仓与最新信号调向 Aim | 启动时等额划分可配置资本，各子账自融资，随后随各自收益漂移。交易日 `d,d+1,d+2` 分别启一个批次，单批研究窗口止于第三个常规收盘。初始未启批及漏场份额留现金，账户统一核风险 |
| 到期与订单 | 研究沿原题窗评分。实仓自首笔实成会话计第 1 日，默认第 3 个常规会话复核。到期缺续持依据进入退出待办，按 §6.2 的授权与盘中到期窗重验 | A 的窗口于 `d+2` 收盘结束。若有获准收盘执行并实际成交，可按批退出；若等到 `d+3` 常规盘才能换仓，隔夜风险与执行差额必须另记。下一批待资金/股数核实再开始，第三日收盘本身不释放现金、不保证成交 |
| 权重与冲突 | 当日统一净差，只有账户持仓差额能生成订单。新信号可早于旧三日窗口结束接管，可能提前退出仍有价值的旧信号 | 三个批次的总权重为 `w=Σ_j(V_j/V)w_j`（另加适用的锁定持仓）。若各为同口径 `V/3`，就是平均值。不同批次若同持一票，其当期敞口相加，会出现同股同因子集中。刻意隔离的虚拟子账也须经统一账户策略校验，避免独立发单竞争 |
| 换手与资金利用 | 同票目标先归并，直接面对账户净交易成本，统一现金、整数股及波动预算。缓冲过宽会错过短半衰期信号 | 有固定龄期和单批资金上限，归因清楚。到期总是触发复决，资金池小使整股退化更明显。若实体分账，每票需交易的绝对量为 `Σ_j \|Δq_ij\|`；获准在同一个账户先汇总需求时，净交易量为 `\|Σ_j Δq_ij\|`，可能更低。内部结转须按冻结规则记账，§5 禁止跨账户净额交易 |
| 可回答的问题 | 账户采用日更预测、扣除实际成本后比 H 多赚了多少，近端信号更新是否值得交易 | 若独立信号按固定三日龄期占用约一份预算，持有纪律、损益与重叠程度如何。两臂共享 `B` 的价格路径，分别重放批次退出与滚动接管 |

**简例。** 在零成本、无价格漂移、三批各占账户三分之一且可依时轮换的条件下，同票四个新批依次给满该批目标、零、满、零，账户该票敞口为 `1/3、1/3、2/3、1/3`，第四日是第一批退出后的持仓。单账户若取当日目标 `1、0、1、0`，`η=1/3`、无交易带宽为零且从零持仓开始，敞口依次 `1/3、2/9、13/27、26/81`。相同步长得到不同路径，Tranche 锁定一批的龄期，滚动目标每天以实仓为基点按当前机会复决。遇到审批、到期可卖量、未决订单或现金占用时，两条路径都需按实况调整。

**采用方式。** Paper 用单账户滚动策略和唯一目标接管。单场六列以原复核终点和下一改变仓位的授权决策生效点之较早者截断。批次策略另建连续影子账。固定批次起点、退出窗口、隔夜估值、成本分摊及未满额原因，并以相同报价、资金约束和日期块比较。 [产品设计 §5–7](../../../docs/design.md)

## 5. 核查边界

联网核查分两批并发，每个请求设置 10 秒超时。Bridgewater、Man、Millennium、Stanford、Alpaca 与 IBKR 的官方网页可读取，Moreira–Muir、Gârleanu–Pedersen、Kelly 与 CVaR 查到原文。NCO 的 SSRN 正文与 Black–Litterman、MacLean–Thorp–Ziemba 等部分出版落地页受访问限制，分别用作者页、出版登记或登记摘要交叉核对，文中仅给其证据支持的归因。Grinold–Kahn 教材出版社的候选地址跳转到通用页面，主动管理部分以核到的 Grinold 原论文为核心引文。Citadel 私有配资规则未核实。所有 igarle 参数、样本门槛和求解方案均为待验证设计，本次交付未运行历史收益或实盘容量评估。
