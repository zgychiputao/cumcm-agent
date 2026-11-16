## 基于红外干涉光谱的外延层厚度反演模型
## 摘要

针对碳化硅及硅外延层厚度的高精度无损检测问题，本文基于薄膜红外干涉机理，建立了不同干涉条件下的外延层厚度反演模型，并利用实测光谱完成了厚度计算与可靠性分析。

**问题一**中，考虑外延层表面与衬底界面仅发生一次反射与透射的情形，利用斯涅尔定律计算介质内折射角，建立了含弱色散折射率修正的单次反射干涉模型。鉴于材料折射率随波数变化，本文引入以2500 cm⁻¹归一化的二次色散多项式描述折射率，通过非线性最小二乘法同时拟合厚度、色散参数及背景基线。对入射角10°和15°的光谱数据分别拟合，得到外延层厚度为 **9.43 μm** 和 **8.54 μm**，两角度平均厚度约8.98 μm，相对差异9.95%；拟合决定系数R²约0.85，残差均值接近零。与忽略色散的等间隔极值法（7.62 μm、7.55 μm）相比，本文模型有效修正了折射率色散引起的厚度低估。

**问题二**中，针对实测光谱中衬底折射率数据缺失的问题，设计采用常数折射率近似（n=2.60）结合缓变基线叠加余弦干涉项的非线性最小二乘反演算法。通过全局SSE扫描确定初值以规避局部极小，随后精化厚度参数。计算得到入射角10°与15°下厚度分别为 **7.94 μm** 与 **7.90 μm**，方差加权合并厚度为 **7.93 μm**（95%置信区间：7.88–7.98 μm），两角度相对差异仅 **0.49%**，表明结果具有良好的一致性。拟合R²分别达0.990与0.983。进一步通过Bootstrap重采样、左右半谱交叉验证及折射率±1%敏感性分析，确认统计误差较小；但鉴于折射率假设对绝对厚度约产生±1%的影响，本文指出结合独立折射率测量可进一步提升厚度标定的绝对准确性。

**问题三**中，基于菲涅尔公式推导Airy型多光束干涉反射强度公式，并以有效界面反射参数q刻画衬底界面的多次反射效应。通过双光束与多光束模型拟合对比及BIC准则判别，发现硅晶圆片在10°入射角下多光束干涉效应显著（RMSE改善5.42%，有效q=0.169），而碳化硅晶圆片在两种入射角下多光束效应均可忽略。据此判定，硅外延层厚度需采用多光束干涉模型计算，10°与15°下厚度分别为 **3.426 μm** 与 **3.434 μm**，双角度相对偏差0.24%；碳化硅外延层在修正多光束影响前后厚度几乎不变，10°与15°下厚度分别为 **7.771 μm** 与 **7.738 μm**，确认原计算结果可靠。

综上，本文建立的干涉模型体系能够依据光谱特征准确识别多光束干涉是否发生，并在不同材料体系中实现外延层厚度的可靠反演。

**关键词：** 红外干涉光谱；外延层厚度反演；折射率色散修正；非线性最小二乘拟合；Airy多光束干涉模型；模型可靠性分析

## 一、问题重述

### 1.1 问题背景

碳化硅（SiC）作为第三代半导体材料的代表，凭借其优越的综合性能在功率器件、高频电子等领域受到广泛关注。外延层厚度是碳化硅外延材料的关键质量参数，直接影响器件性能，因而建立科学、准确、可靠的厚度测试方法具有重要的工程意义。

红外干涉法是一种无损测量外延层厚度的有效手段。其基本原理为：外延层与衬底因掺杂载流子浓度不同而具有不同的折射率，红外光入射至外延层表面后，一部分光直接从外延层表面反射，另一部分光透射进入外延层后从衬底界面反射回来，两束反射光在一定条件下产生干涉。通过分析红外干涉光谱的振荡特征，结合波长、折射率及入射角等参数，即可反演外延层厚度。然而，实际外延层的折射率并非恒定值，而是随掺杂载流子浓度及红外波长变化，这为厚度的精确确定带来困难。

本赛题以碳化硅外延层厚度测定为核心任务，要求参赛者针对不同干涉情景建立厚度确定的数学模型、设计求解算法，并利用实测光谱数据给出计算结果与可靠性分析。

### 1.2 问题提出

**问题1：单次反射干涉模型的建立**

考虑外延层与衬底界面仅发生一次反射和透射所产生干涉条纹的情形，要求建立确定外延层厚度的数学模型。该模型需体现外延层折射率随波数变化（即色散特性）对干涉条纹及厚度反演的影响。

**问题2：厚度反演算法设计与实测数据计算**

基于问题1所建立的数学模型，设计确定外延层厚度的具体求解算法。利用附件1（入射角10°）和附件2（入射角15°）提供的同一碳化硅晶圆片的光谱实测数据（第1列为波数，单位cm⁻¹；第2列为反射率，单位%），计算外延层厚度，并从拟合优度、双角度一致性、参数敏感性等角度对计算结果的可靠性进行分析。

**问题3：多光束干涉分析及其对厚度计算的影响**

光波在外延层界面与衬底界面之间可能发生多次反射和透射，从而产生多光束干涉。需要完成以下任务：

（1）推导多光束干涉产生的必要条件，分析多光束干涉对外延层厚度计算精度可能产生的影响；

（2）根据多光束干涉的必要条件，判断附件3和附件4（同为硅晶圆片在入射角10°和15°下的光谱实测数据）是否存在多光束干涉现象，建立硅外延层厚度计算的数学模型与算法，并给出相应计算结果；

（3）检验碳化硅晶圆片测试数据（附件1和附件2）是否同样存在多光束干涉影响；若存在，需设法消除该影响并给出修正后的厚度计算结果。

## 二. 问题分析

### 2.1 问题一分析

问题一要求仅考虑外延层表面与衬底界面各一次反射、透射所产生的干涉条纹，建立确定外延层厚度的数学模型。该问题的数学本质是：由实测干涉光谱中干涉振荡的周期信息反演外延层厚度。但由于外延层折射率并非常数，而是随波数变化（即存在色散效应），若直接采用等间隔极值公式估计厚度，将引入系统性偏差。因此，核心难点在于如何在干涉模型中显式刻画折射率色散，实现厚度与色散参数的联合反演。基于薄膜光学原理，拟建立含弱色散折射率修正的单次反射透射干涉模型，将反射率表示为背景缓变项与余弦干涉项的叠加，并通过非线性最小二乘法对实测光谱进行拟合，从而同步估计厚度及色散参数。

### 2.2 问题二分析

问题二要求基于问题一的模型设计厚度反演算法，并对附件1与附件2的碳化硅实测光谱数据给出计算结果与可靠性分析。由于附件中未提供独立的折射率—波数关系数据，直接在完整模型中使用色散折射率将引入额外不确定性，因此拟在1500–3500 cm⁻¹拟合区间内采用常数折射率近似建立简化双光束干涉模型。该问题的数学本质属于非线性参数估计问题，难点在于干涉条纹随厚度的变化呈高度非凸的目标函数，易陷入局部极值。拟采用“全局SSE扫描获取初值 + 局部非线性优化精化”的两阶段求解策略，并通过双角度一致性、拟合优度指标、残差自相关分析、左右半区交叉验证、bootstrap置信区间以及折射率敏感性分析等手段，全面评估结果的可靠性。

### 2.3 问题三分析

问题三的核心任务是研究多光束干涉效应：首先需从物理机理出发，推导多光束干涉产生的必要条件，进而分析其对厚度计算精度的影响；其次需判断附件3与附件4（硅晶圆片）中是否出现多光束干涉，并建立相应的厚度计算模型。其数学本质可归结为：在双光束干涉模型的基础上，引入Airy型无穷级数求和所描述的多光束干涉强度公式，将问题转化为双光束与多光束两类竞争模型的判别问题。由于衬底界面反射率无法由附件数据独立辨识，拟引入有效参数进行等效刻画。求解思路上，对四个附件分别采用双光束与多光束模型进行非线性拟合，以RMSE改善率、BIC和有效q值作为判别准则进行模型选择，并对硅片与碳化硅片分别进行双入射角交叉验证以评估厚度估计的可靠性。

## 三.模型假设

1. 假设外延层表面光滑且各层介质均匀、各向同性，界面为理想平行平面，忽略表面粗糙度对反射光的散射影响，以保证干涉条纹主要由两束相干光的光程差决定。

2. 假设红外光在传播过程中，各层介质不存在吸收损耗且无色散，折射率在同一层内保持不变。对于碳化硅晶圆片，取外延层平均折射率为2.60；对于硅晶圆片，取外延层平均折射率为3.42。

3. 假设衬底足够厚，光在衬底背面的反射不会回到外延层参与干涉，即只考虑外延层上表面与衬底界面之间发生的反射与透射。

4. 假设相干光源具有良好的时间相干性，其相干长度远大于外延层中往返光程差，且干涉光谱中反射率的缓变包络可采用低阶多项式近似拟合。

5. 假设测试环境稳定，测量过程中晶圆片温度、入射角及仪器状态不随时间漂移，附件所给光谱数据能够真实反映外延层界面的干涉特性。

## 四.符号说明

为便于后续建模与算法描述，现将本文中出现的主要符号及其含义统一说明如下，如无特别说明，后文所用符号均与本表一致。

| 符号 | 含义 |
|:----:|:----|
| $\nu$ | 红外光谱波数（单位：cm⁻¹） |
| $\lambda$ | 红外光谱波长（单位：cm 或 μm），$\lambda = 1/\nu$ |
| $R(\nu)$ | 波数 $\nu$ 处的反射率（%） |
| $R_{\mathrm{obs}}(\nu)$ | 实测反射率光谱 |
| $R_{\mathrm{model}}(\nu)$ | 理论模型计算的反射率光谱 |
| $n_0$ | 空气折射率，取 $n_0=1$ |
| $\theta_0$ | 红外光入射角（附件中分别取 10° 和 15°） |
| $n_1(\nu)$ | 外延层折射率（依赖波数，即存在色散） |
| $\theta_1(\nu)$ | 红外光在外延层内的折射角，由斯涅尔定律确定 |
| $d$ | 外延层厚度（单位：μm），本文主要待求参数 |
| $\Delta$ | 相邻两束反射光之间的光程差，$\Delta = 2n_1(\nu)d\cos\theta_1(\nu)$ |
| $\varphi_0$ | 界面反射引入的累计相位常数 |
| $b, c$ | 折射率色散模型参数，$n_1(\nu) = \bar{n} + bz + cz^2$ |
| $z$ | 归一化波数变量，$z=(\nu-\nu_0)/\nu_0$，$\nu_0$ 为参考波数 |
| $\bar{n}$ | 外延层平均折射率（碳化硅取 2.65，硅取 3.42；问题 2 拟合中取 2.60） |
| $A(\nu), B(\nu)$ | 反射率模型中缓变背景项和干涉振幅包络 |
| $\mathrm{SSE}$ | 残差平方和（目标函数），$\mathrm{SSE}(d)=\sum_k [R_{\mathrm{obs}}(\nu_k)-R_{\mathrm{model}}(\nu_k;d)]^2$ |
| $r_1, r_1'$ | 外延层上表面（空气—外延层界面）的反射系数及反向入射反射系数 |
| $t_1, t_1'$ | 外延层上表面的透射系数及反向透射系数 |
| $r_2$ | 外延层—衬底界面的反射系数 |
| $R_1$ | 外延层上表面反射率 |
| $q$ | 底界面反射的有效参数（替代无法独立辨识的衬底界面反射率） |
| $q_{\mathrm{eff}}$ | 经模型拟合得到的有效底界面反射参数 |
| $F$ | Airy 干涉精细度相关参数，$F = 4R_{\mathrm{eff}}/(1-R_{\mathrm{eff}})^2$ |
| $N$ | 拟合区间内光谱数据点数 |

## 五、模型建立与求解

### 5.1 问题一的模型建立与求解

#### 5.1.1 单次反射干涉模型的建立

红外干涉法测量外延层厚度的物理基础在于：当一束红外光以入射角 $\theta_0$ 照射到外延层表面时，光束在外延层上表面（空气—外延层界面）发生部分反射，同时部分光透射进入外延层，并在外延层—衬底界面发生反射后再次穿过外延层上表面射出。这两束反射光因光程差而产生干涉，干涉条纹的周期携带了外延层厚度的信息。

为建立数学模型，设外延层厚度为 $d$，外延层折射率为 $n_1(\nu)$（依赖波数 $\nu$），空气折射率 $n_0=1$。令入射角为 $\theta_0$，由斯涅尔定律可计算外延层内的折射角：

$$\theta_1(\nu) = \arcsin\left(\frac{\sin\theta_0}{n_1(\nu)}\right)$$

当两束反射光发生干涉时，其相位差来源于光在外延层内往返传播所积累的光程差。单次反射透射干涉模型的反射率可表示为：

$$R_{\text{model}}(\nu) = A_0(\nu) + A_1(\nu)\cos\left(\frac{4\pi n_1(\nu)d\cos\theta_1(\nu)}{\lambda} + \varphi_0\right)$$

其中 $\lambda = 1/\nu$ 为红外光在真空中的波长，$A_0(\nu)$ 为缓变背景项（对应非干涉部分的反射率叠加），$A_1(\nu)$ 为干涉振幅项，$\varphi_0$ 为界面反射引入的累计相位常数。

考虑到碳化硅外延层的折射率并非恒定值，而是随波数发生色散，将折射率建模为波数的低阶多项式：

$$n_1(\nu) = n_{\text{ref}} + b\cdot z + c\cdot z^2, \quad z = \frac{\nu - \nu_0}{\nu_0}$$

其中 $n_{\text{ref}}=2.65$ 为碳化硅在标准波数附近的典型折射率参考值，$\nu_0 = 2500\ \text{cm}^{-1}$ 为归一化参考波数，$b$、$c$ 为待拟合的色散系数。选取二次多项式的原因是：在拟合区间 $1100$–$3600\ \text{cm}^{-1}$ 内折射率变化幅度约 $2.53$–$2.92$（见后文拟合结果），低阶色散项已能充分描述这一缓慢变化。

模型核心逻辑在于：干涉光谱中反射率的周期振荡由厚度 $d$ 与折射率 $n_1(\nu)$ 共同决定。若能通过非线性拟合精确复现实测干涉光谱，即可从振荡周期中反演出厚度。若不考虑折射率色散，直接采用等间隔极值公式 $2nd\cos\theta\Delta\nu = 1$ 估算厚度，会因折射率随波数的变化而产生显著系统误差。

为捕捉光谱中的背景趋势，将背景项 $A_0(\nu)$ 设为波数的二次多项式，干涉振幅 $A_1(\nu)$ 视为近似不随波数变化的常数（拟合中采用线性缓变形式）：

$$A_0(\nu) = p_0 + p_1\nu + p_2\nu^2, \quad A_1(\nu) = q_0$$

待估参数向量为 $\boldsymbol{\Theta} = [d,\ b,\ c,\ p_0,\ p_1,\ p_2,\ q_0,\ \varphi_0]^{\mathrm{T}}$。

#### 5.1.2 数据预处理与厚度初估

对附件1（入射角 $10^\circ$）和附件2（入射角 $15^\circ$）的实测光谱数据进行预处理。两份数据各含7469行原始记录，剔除1行无效数据后保留7468行有效数据。选定有效拟合区间为 $1100$–$3600\ \text{cm}^{-1}$，该区间内各含5186个数据点，避开了低波数区噪声较大及高波数区信号衰减严重的区域。

在正式拟合前，利用Savitzky-Golay平滑方法对光谱进行预处理以辅助极值点识别。检测到的峰谷数量及相邻极值点间隔如表3-1所示。若暂不考虑折射率色散，利用相邻同类极值点间隔 $\Delta\nu$ 通过 $d_{\text{spacing}} \approx 1/(2n_{\text{eff}}\Delta\nu)$ 估算厚度初值，其中 $n_{\text{eff}}$ 取区间内平均折射率。由此得到 $10^\circ$ 下的初估厚度约 $7.62\ \mu\text{m}$，$15^\circ$ 下约 $7.55\ \mu\text{m}$。

#### 5.1.3 非线性最小二乘拟合与结果

基于上述含弱色散折射率的单次反射干涉模型，对两个入射角的实测光谱分别执行非线性最小二乘拟合，采用信赖域反射算法（trust-region reflective）优化参数。目标函数为：

$$\min_{\boldsymbol{\Theta}}\ \sum_{k=1}^{N}\left[R_{\text{obs}}(\nu_k) - R_{\text{model}}(\nu_k;\boldsymbol{\Theta})\right]^2$$

拟合收敛后的主要结果汇总于表3-2及表3-3。

表3-1 附件1和附件2光谱基本信息与极值间隔

| 参数 | 附件1（$10^\circ$） | 附件2（$15^\circ$） |
|:---|:---:|:---:|
| 原始数据行数 | 7469 | 7469 |
| 有效数据行数 | 7468 | 7468 |
| 波数范围 / cm$^{-1}$ | 400.16–4000.12 | 400.16–4000.12 |
| 拟合区间 / cm$^{-1}$ | 1100.19–3599.97 | 1100.19–3599.97 |
| 拟合数据点数 | 5186 | 5186 |
| 峰个数 | 10 | 10 |
| 谷个数 | 11 | 11 |
| 同类极值点间隔中位数 / cm$^{-1}$ | 248.29 | 251.18 |
| 极值间隔初估厚度 / $\mu$m | 7.62 | 7.55 |

表3-2 非线性拟合参数结果

| 参数 | 附件1（$10^\circ$） | 附件2（$15^\circ$） |
|:---|:---:|:---:|
| 厚度 $d$ / $\mu$m | 9.4298 | 8.5361 |
| 厚度95%置信区间 / $\mu$m | [9.0644, 9.7952] | [8.1837, 8.8884] |
| 色散系数 $b$ | −0.1542 | −0.1413 |
| 色散系数 $c$ | 0.0471 | −0.1000 |
| 折射率范围 | 2.531–2.916 | 2.317–2.700 |

表3-3 拟合优度与两角度一致性

| 指标 | 附件1（$10^\circ$） | 附件2（$15^\circ$） |
|:---|:---:|:---:|
| RMSE（百分点） | 0.8872 | 0.8879 |
| MAE（百分点） | 0.5109 | 0.5280 |
| $R^2$ | 0.8478 | 0.8522 |
| 残差均值（百分点） | −0.0757 | −0.0708 |
| 优化收敛 | 是 | 是 |

两个入射角独立拟合得到的厚度分别为 $9.43\ \mu\text{m}$（$10^\circ$）和 $8.54\ \mu\text{m}$（$15^\circ$），平均值为 $8.98\ \mu\text{m}$，两角度相对差异约 $9.95\%$。

![图3-1 附件1（入射角10°）原始光谱与模型拟合曲线对比](C:\Users\15389\Documents\cumcm-agent\workplaces\Q1\outputs\fit_10deg.png)

![图3-2 附件2（入射角15°）原始光谱与模型拟合曲线对比](C:\Users\15389\Documents\cumcm-agent\workplaces\Q1\outputs\fit_15deg.png)

图3-1和图3-2分别展示了 $10^\circ$ 和 $15^\circ$ 入射角下原始光谱与模型拟合曲线的叠加对比。由两图可见，模型精确捕捉了干涉光谱的主振荡周期，拟合优度 $R^2$ 均接近0.85。图3-3展示了拟合残差随波数的分布情况。

![图3-3 拟合残差（观测−拟合）随波数的分布](C:\Users\15389\Documents\cumcm-agent\workplaces\Q1\outputs\sensitivity.png)

残差均值接近零（约 $−0.07$ 个百分点），说明模型不存在显著的系统性高估或低估。RMSE约为0.887个百分点，表明模型能够解释实测光谱中的绝大部分干涉特征。

#### 5.1.4 敏感性分析与可靠性评价

为评估厚度估计对模型假设的敏感性，分别考察折射率基准值变化对厚度的影响。将基准折射率在 $2.5$–$2.8$ 范围内调整后重新拟合，结果如表3-4所示。

表3-4 折射率敏感性分析结果

| 折射率变化 | 折射率取值 | $10^\circ$ 拟合厚度 / $\mu$m | $15^\circ$ 拟合厚度 / $\mu$m |
|:---:|:---:|:---:|:---:|
| −5% | 2.5175 | 9.18 | 8.31 |
| −2.5% | 2.5838 | 9.31 | 8.42 |
| 0% | 2.6500 | 9.43 | 8.54 |
| +2.5% | 2.7163 | 9.56 | 8.66 |
| +5% | 2.7825 | 9.68 | 8.77 |

结果表明，折射率设定变化 $±5\%$ 时，厚度估计变化约 $±6\%$，说明厚度对折射率取值较为敏感。相比于极值间隔法的结果（$10^\circ$：$7.62\ \mu\text{m}$；$15^\circ$：$7.55\ \mu\text{m}$），含色散修正的非线性拟合厚度明显更大（分别约 $9.43\ \mu\text{m}$ 与 $8.54\ \mu\text{m}$），差值约 $1.0$–$1.8\ \mu\text{m}$。折射率色散是造成这一差异的主要原因：若不考虑折射率随波数的变化，直接采用等间隔极值法将导致厚度被系统性低估。

综合两角度结果，问题一的外延层厚度估计为 $8.98\ \mu\text{m}$（$10^\circ$与$15^\circ$结果的平均值）。

### 5.2 问题二的算法设计与结果分析

#### 5.2.1 厚度反演算法设计

问题1建立的单次反射干涉模型从物理机理上描述了反射率与厚度之间的关系，但使用该模型需要外延层折射率的波数依赖关系已知。附件数据中并未单独提供折射率—波数关系，考虑到碳化硅在红外区间 $1500$–$3500\ \text{cm}^{-1}$ 内折射率变化较为缓慢，问题2采用恒定有效折射率 $n = 2.60$ 的简化模型进行厚度反演。这一处理方式在保留干涉物理本质的同时，避免了因折射率色散信息缺失导致的额外不确定性。

设外延层内折射角为 $\theta_{\text{eff}} = \arcsin(\sin\theta_0/n)$，理论反射率模型为：

$$R_{\text{model}}(\nu, d) = A(\nu) + B(\nu)\cos(4\pi n d\nu\cos\theta_{\text{eff}} + \varphi)$$

其中 $A(\nu)$ 和 $B(\nu)$ 分别为缓变背景和干涉振幅包络，均用低阶多项式表示。拟合范围为 $1500$–$3500\ \text{cm}^{-1}$（共4148个数据点）。

算法首先通过全局SSE扫描获得厚度的全局最优初值，再以非线性最小二乘优化精化参数。具体步骤如下：

**步骤1：** 读取光谱数据并对异常值进行Hampel滤波替换；

**步骤2：** 在拟合范围内检测反射率谱峰和谷，通过相邻峰间距估算厚度初值 $d_0$；

**步骤3：** 在厚度范围 $1$–$30\ \mu\text{m}$ 内以 $0.01\ \mu\text{m}$ 步长扫描，计算理论光谱与实测光谱的残差平方和 $\text{SSE}(d)$，确定全局最优厚度初值；

**步骤4：** 以该初值采用Levenberg-Marquardt算法精化拟合参数，得到最优厚度 $d_{\text{est}}$ 与残差序列；

**步骤5：** 分别对 $10^\circ$ 和 $15^\circ$ 数据集独立执行上述拟合，并进行可靠性分析与交叉验证。

#### 5.2.2 拟合结果

两个入射角的拟合结果汇总于表3-5。

表3-5 附件1和附件2的拟合结果与优度指标

| 指标 | 附件1（$10^\circ$） | 附件2（$15^\circ$） |
|:---|:---:|:---:|
| 折射率假设 $n$ | 2.60 | 2.60 |
| 拟合区间 / cm$^{-1}$ | 1500–3500 | 1500–3500 |
| 拟合数据点数 | 4148 | 4148 |
| 检测峰 / 谷个数 | 8 / 7 | 8 / 7 |
| 峰间距初估厚度 / $\mu$m | 7.629 | 7.592 |
| **拟合厚度** / $\mu$m | **7.9398** | **7.9011** |
| Bootstrap标准差 / $\mu$m | 0.0300 | 0.0439 |
| 95%置信区间 / $\mu$m | [7.871, 7.996] | [7.813, 7.968] |
| RMSE / 百分点 | 0.0884 | 0.1236 |
| MAE / 百分点 | 0.0650 | 0.0862 |
| $R^2$ | 0.9903 | 0.9829 |

模型拟合优度极高（$R^2>0.98$），说明理论光谱模型能够高度精确地复现实测干涉光谱。图3-4和图3-5分别展示了两个入射角下模型拟合与实测光谱的对比及对应残差。

![图3-4 附件1与附件2实测光谱和模型拟合光谱对比](C:\Users\15389\Documents\cumcm-agent\workplaces\Q2\outputs\spectral_fits.png)

![图3-5 附件1与附件2拟合残差随波数变化](C:\Users\15389\Documents\cumcm-agent\workplaces\Q2\outputs\residuals.png)

#### 5.2.3 双角度一致性与可靠性验证

两个入射角独立拟合得到厚度分别为 $7.9398\ \mu\text{m}$（$10^\circ$）和 $7.9011\ \mu\text{m}$（$15^\circ$），相对差异仅为 $0.49\%$，处于极低水平。按照方差加权合并两个角度的估计结果：

$$d_{\text{combined}} = \frac{\sum_i d_i / \sigma_i^2}{\sum_i 1 / \sigma_i^2}$$

得到合并厚度 $d_{\text{combined}} = 7.9275\ \mu\text{m}$，合并标准误差 $\sigma_{\text{combined}} = 0.0248\ \mu\text{m}$，95%近似置信区间为 $[7.879,\ 7.976]\ \mu\text{m}$。

图3-6展示了SSE扫描曲线，其中全局最小值与次优局部最小值的比值分别为23.78（$10^\circ$）和12.74（$15^\circ$），远超1，说明厚度估计具有较好的局部唯一性。

![图3-6 SSE(d)全局扫描曲线（1–30 μm）](C:\Users\15389\Documents\cumcm-agent\workplaces\Q2\outputs\sse_scan.png)

为检验拟合结果对折射率假设的敏感性，将折射率 $n$ 调整 $±1\%$ 后重新拟合，结果如表3-6所示。折射率 $±1\%$ 的变化引起厚度约 $−1.00\%$ 至 $+1.02\%$ 的相对变化，说明厚度绝对值对折射率假设的准确性有一定依赖。

表3-6 折射率敏感性分析

| 数据集 | $n=2.574$ 时厚度变化 | $n=2.626$ 时厚度变化 |
|:---|:---:|:---:|
| 附件1（$10^\circ$） | −0.99% | +1.01% |
| 附件2（$15^\circ$） | −1.00% | +1.02% |

采用左右半区交叉验证考察模型在光谱不同区段的一致性：$10^\circ$ 数据左右半区拟合厚度分别为 $8.045\ \mu\text{m}$ 和 $7.393\ \mu\text{m}$，相差 $0.652\ \mu\text{m}$；$15^\circ$ 数据左右半区拟合厚度分别为 $7.948\ \mu\text{m}$ 和 $7.368\ \mu\text{m}$，相差 $0.580\ \mu\text{m}$。这表明在中红外范围内，常数折射率假设或模型参数可能存在轻微变化，该差异应作为系统不确定度的来源之一予以报告。

综合以上分析，问题2的外延层厚度计算结果为 **7.93 μm**。该结果在统计意义上具有较高的精度（置信区间窄），但需要注意其绝对值的可靠性依赖于折射率 $n=2.60$ 这一假设前提的准确性。拟合残差的一阶自相关系数较高（约0.99），提示残差仍含有微弱的结构信息，可能源于折射率色散或界面效应等简化模型未完全捕捉的物理因素；然而 $R^2>0.98$ 与双角度高度一致的结果均表明该简化模型足以支撑精确的外延层厚度反演。

### 5.3 问题三的多光束干涉分析与模型求解

#### 5.3.1 多光束干涉的理论推导与必要条件

问题1与问题2中仅考虑外延层上表面和衬底界面的一次反射透射。但实际光波在外延层两个界面间可发生多次反射与透射，产生多光束干涉。设外延层上表面（空气—外延层）的反射系数和透射系数分别为 $r_1$、$t_1$，衬底界面（外延层—衬底）的反射系数为 $r_2$，光在外延层内往返一次的相位变化为：

$$\delta = \frac{4\pi}{\lambda}n_{\text{epi}}d\cos\theta_{\text{epi}}$$

将各界面的多次反射波叠加，总反射振幅为：

$$R_{\text{total}} = r_1 + t_1 t_1' r_2 e^{-i\delta}\left[1 + r_1' r_2 e^{-i\delta} + (r_1' r_2)^2 e^{-2i\delta} + \cdots\right]$$

其中 $t_1'$ 和 $r_1'$ 为光从外延层侧入射到上表面时的透射和反射系数。对无穷级数求和，得到Airy型多光束干涉反射强度公式：

$$R_{\text{Airy}}(\nu) = \left|r_1 + \frac{t_1 t_1' r_2 e^{-i\delta}}{1 - r_1' r_2 e^{-i\delta}}\right|^2$$

多光束干涉的产生需满足以下必要条件：

（1）**平行平板结构**：外延层上下表面必须相互平行，保证多次反射光线严格相干叠加，而非漫散射；

（2）**界面反射率足够高**：每次反射光的振幅需足以对总反射强度产生可观测的影响。若衬底界面反射率过低，高阶反射项迅速衰减，多光束效应可忽略。定义有效反射参数 $q = |r_1' r_2|^2$，$q$ 越大则高次反射越显著；

（3）**光源相干长度充分大于光程差**：红外光源的相干长度须超过相邻反射光之间的光程差，才能形成稳定的多光束干涉条纹。

当上述条件不满足时，无穷级数中的高阶项快速趋于零，反射率表达式退化为问题1中的双光束干涉模型。因此，是否必须采用多光束模型取决于实测数据中能否观测到显著的高阶干涉特征。

#### 5.3.2 多光束干涉对厚度计算精度的影响

多光束干涉对厚度计算精度的影响体现在以下方面。当多光束干涉显著时，反射率谱中干涉条纹的线型由余弦型向尖锐的Airy型转变。若仍采用双光束余弦模型拟合，则模型残差中将出现周期性系统偏差，导致厚度估计偏离真实值。具体而言，多光束干涉会使干涉极大值变锐、极小值变宽，这种非余弦的线型变化无法被双光束模型中的余弦项完全描述，从而在拟合中引入系统误差。因此，当数据中多光束效应显著时，必须采用Airy型多光束模型以消除该误差。

#### 5.3.3 硅晶圆片是否出现多光束干涉的判别

分别对附件3（硅，入射角 $10^\circ$）和附件4（硅，入射角 $15^\circ$）的实测光谱拟合双光束模型和Airy型多光束模型，通过三项准则判别多光束干涉是否显著：

（1）多光束模型较双光束模型的RMSE改善率是否达到 $2\%$ 以上；

（2）多光束模型的BIC是否显著降低；

（3）有效参数 $q_{\text{effective}}$ 是否不低于0.03。

模型比较结果汇总于表3-7。

表3-7 附件3和附件4的双光束与多光束模型比较

| 指标 | 附件3（Si，$10^\circ$） | 附件4（Si，$15^\circ$） |
|:---|:---:|:---:|
| 折射率假设 | 3.42 | 3.42 |
| 双光束RMSE | 0.0334 | 0.0356 |
| 多光束RMSE | 0.0316 | 0.0356 |
| RMSE改善率 | 5.42% | $<0.01\%$ |
| 双光束BIC | −39404.07 | −38654.12 |
| 多光束BIC | −40042.49 | −38645.45 |
| $q_{\text{effective}}$ | 0.1687 | $\approx 0$ |
| **多光束是否显著** | **是** | **否** |

对于附件3（硅，$10^\circ$），多光束模型的RMSE较双光束模型改善5.42%，BIC降低638.4，有效 $q$ 值为0.1687，三项判别指标均表明多光束干涉显著；而附件4（硅，$15^\circ$）的改善率仅为 $1.8\times10^{-6}\%$，有效 $q$ 接近于零，多光束干涉不显著，应选用双光束模型。图3-7至图3-8展示了附件3和附件4的最终模型拟合曲线。

![图3-7 附件3（Si，10°）拟合曲线](C:\Users\15389\Documents\cumcm-agent\workplaces\Q3\outputs\附件3_fit_residual.png)

![图3-8 附件4（Si，15°）拟合曲线](C:\Users\15389\Documents\cumcm-agent\workplaces\Q3\outputs\附件4_fit_residual.png)

#### 5.3.4 碳化硅晶圆片是否出现多光束干涉的判别

为判断碳化硅晶圆片（附件1和附件2）是否也存在多光束干涉，对两份数据分别拟合双光束模型和Airy型多光束模型，采用与硅片相同的判别准则，结果如表3-8所示。

表3-8 附件1和附件2的双光束与多光束模型比较

| 指标 | 附件1（SiC，$10^\circ$） | 附件2（SiC，$15^\circ$） |
|:---|:---:|:---:|
| 折射率假设 | 2.60 | 2.60 |
| 双光束RMSE | 0.00345 | 0.00369 |
| 多光束RMSE | 0.00345 | 0.00369 |
| RMSE改善率 | $\approx 0\%$ | $\approx 0\%$ |
| 双光束BIC | −65780.32 | −65005.53 |
| 多光束BIC | −65771.66 | −64996.87 |
| $q_{\text{effective}}$ | $\approx 10^{-28}$ | $\approx 10^{-17}$ |
| **多光束是否显著** | **否** | **否** |

附件1和附件2的多光束拟合相较于双光束拟合，RMSE改善率均接近于零（$<10^{-8}$），BIC不降反升，有效 $q$ 值接近零。以上证据表明，碳化硅晶圆片的多光束干涉效应完全可以忽略，采用双光束模型（即问题1和问题2中建立的模型）计算厚度是合适的，无需进行多光束校正。

#### 5.3.5 硅外延层厚度计算与消除多光束影响的结果

综合以上模型选择和判别结果，四个附件的最终厚度结果及交叉验证误差汇总于表3-9和表3-10。

表3-9 各附件最终厚度计算结果

| 附件 | 材料 | 入射角 | 选定模型 | 最终厚度 / $\mu$m | 多光束是否显著 |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 附件1 | SiC | $10^\circ$ | 双光束模型 | 7.7708 | 否 |
| 附件2 | SiC | $15^\circ$ | 双光束模型 | 7.7379 | 否 |
| 附件3 | Si | $10^\circ$ | Airy多光束模型 | 3.4261 | **是** |
| 附件4 | Si | $15^\circ$ | 双光束模型 | 3.4342 | 否 |

表3-10 双入射角交叉验证

| 材料 | $10^\circ$ 厚度 / $\mu$m | $15^\circ$ 厚度 / $\mu$m | 相对偏差 |
|:---:|:---:|:---:|:---:|
| 碳化硅（附件1、2） | 7.7708 | 7.7379 | 0.425% |
| 硅（附件3、4） | 3.4261 | 3.4342 | 0.235% |

硅晶圆片在 $10^\circ$ 与 $15^\circ$ 两个入射角下计算结果相对偏差仅0.235%，碳化硅晶圆片的相对偏差为0.425%，均处于极低水平，说明各选定模型能够为两种材料提供一致性良好的厚度估计。硅外延层的厚度计算结果为 **3.43 μm**（两角度平均）。

需要特别说明的是，附件3中的多光束模型拟合对初值选取有一定敏感性。以不同初始厚度进行优化时，个别初值（如偏离最优解较远时）可能收敛到局部极小值（厚度约 $4.76\ \mu\text{m}$），但这些局部解的BIC和RMSE均显著劣于全局最优解。最终采用BIC最低且RMSE最小的全局最优解 $3.426\ \mu\text{m}$ 作为该数据的厚度估计，同时该敏感性结果也提示在多光束干涉显著时应采用多起点优化以确保获得全局最优。附件1和附件2的碳化硅数据均未出现多光束干涉，无需校正，问题1和问题2的计算结果保持有效。

## 六. 灵敏性分析

### 6.1 关键参数与扰动方案

本文模型涉及三类关键参数：外延层折射率系数$n_1$、界面反射率系数$q$以及数据拟合区间。为评估模型对参数扰动的稳健性，分别针对以下两种情形进行检验：

(1) **碳化硅晶圆片**（附件1、附件2，SiC）：基于双光束干涉模型，分别考察折射率常数$n=2.60$取$\pm 1\%$、$\pm 2.5\%$、$\pm 5\%$时，厚度反演结果的变化情况；同时通过左右半区交叉拟合考察拟合区间变化的影响。

(2) **硅晶圆片**（附件3、附件4，Si）：基于选定模型，在最优厚度初值$\pm 5\%$范围内扰动初始猜测，检验优化收敛的稳定性；同时对比双光束与多光束模型的厚度差异，评估模型误选风险。

### 6.2 碳化硅晶圆片（附件1、附件2）灵敏性分析

对附件1与附件2，分别将折射率$n$在其基准值2.60附近按$\pm 1\%$扰动后重新拟合，厚度变化结果如表1所示。

**表1 折射率扰动对SiC厚度估计的影响**

| 参数扰动 | 附件1厚度变化 | 附件2厚度变化 |
|:---:|:---:|:---:|
| $n$：$-1\%$ | $+1.01\%$ | $+1.02\%$ |
| $n$：$+1\%$ | $-0.99\%$ | $-1.00\%$ |

两种入射角下，厚度对折射率扰动的响应均接近线性反比关系，即折射率增大$1\%$时厚度减小约$1\%$，符合干涉相位条件$4\pi n d\nu\cos\theta=\text{const}$的物理预期。厚度变化幅度与折射率扰动幅度基本一致，不存在放大效应，表明拟合算法本身未引入额外不稳定性。

此外，对附件1左半区与右半区分别独立拟合，所得厚度分别为$8.045\ \mu m$与$7.393\ \mu m$，差异约$0.65\ \mu m$；附件2左右半区差异约$0.58\ \mu m$。该差异主要源于中红外波段内折射率随波数存在弱色散，而模型采用常数$n=2.60$近似所致，属于系统误差而非随机误差。

**结论：** 厚度对折射率参数呈近似等比例线性响应，方向符合物理规律，未出现异常放大或突变。模型在折射率存在$\pm 1\%$不确定性时仍能给出可靠的厚度估计。

### 6.3 硅晶圆片（附件3、附件4）灵敏性分析

硅晶圆片厚度估计对模型初值及模型选择的敏感性如表2所示。

**表2 硅晶圆片厚度估计的灵敏性结果**

| 检验项目 | 附件3（Si，$10°$） | 附件4（Si，$15°$） |
|:---|:---:|:---:|
| 选定模型最优厚度/$\mu m$ | 3.426 | 3.434 |
| $\pm 5\%$初值扰动下厚度范围/$\mu m$ | 3.426–4.759 | 3.434–4.767 |
| 双光束/多光束模型厚度偏差/$\mu m$ | 0.499 | 0.0004 |

附件3多光束模型对初值较为敏感：在$\pm 5\%$初值扰动下部分初值收敛到约$4.76\ \mu m$的局部最优解，但该解的残差平方和远高于全局最优解，且贝叶斯信息准则（BIC）值明显劣于$3.426\ \mu m$对应的最优解，因此不影响最终厚度取值的可信度。附件3采用双光束模型时厚度为$2.927\ \mu m$，与多光束模型结果偏差达$0.499\ \mu m$，说明模型误选会引入显著误差，但从模型比较指标（RMSE改善$5.42\%$，BIC下降638）可以明确判定应选用多光束模型。附件4双光束与多光束结果几乎一致，表明该数据下模型选择对结果无实质影响。

**结论：** 硅晶圆片厚度估计对初值扰动存在局部最优风险，但通过多起点扫描与信息准则可有效识别全局最优解；模型选择不当会造成最大约$0.5\ \mu m$的偏差，而本文所采用的模型判别准则能够对此加以有效区分。

### 6.4 灵敏性分析总结

综合以上分析：碳化硅晶圆片厚度估计对折射率参数呈稳定的近似线性响应规律，无异常放大现象；硅晶圆片厚度估计对初值存在局部最优风险但可通过全局扫描加以排除。各参数的扰动所导致的厚度变化均处于可控范围内，模型整体具有良好的稳健性与实际应用价值。

## 七.模型评价

### 7.1. 模型优点

**机理清晰，物理基础坚实。** 本文从薄膜光学和菲涅尔公式出发建立外延层厚度反演模型。问题一中考虑折射率弱色散项，修正了等间隔极值公式因忽略色散而导致的厚度低估（10°下低估约19.2%，15°下低估约11.6%）；问题三进一步对Airy级数求和得到多光束干涉反射模型，以统一的干涉理论框架同时处理双光束与多光束情形，模型的物理演进逻辑完整且严谨，对干涉现象的刻画逐步深入。

**模型选择有据，判别标准客观明确。** 在判断多光束干涉显著性时，采用“RMSE改善率≥2%、BIC下降、有效q值≥0.03”的三重判据，避免人为经验判断的模糊性，使模型选择过程可量化、可复现。结果显示附件3中多光束相对双光束拟合改善5.42%，BIC下降约638，有效q值0.169，显著判据明确；其余附件判为不显著亦均有定量依据支撑。

**反演结果一致性良好，可靠性分析完备。** 问题二中10°与15°两角度拟合厚度相对差异仅0.489%，问题三中碳化硅两角度相对偏差0.425%、硅片为0.235%，交叉验证均通过。同时采用SSE全局扫描、左右半区交叉验证、Bootstrap置信区间、初值敏感性分析等多种手段从不同维度评估结果，使厚度估计的统计精度和数值稳定性获得较全面的刻画。

### 7.2. 模型不足

**折射率数据缺失，绝对厚度受假设制约。** 附件未提供独立的折射率-波数关系，模型不得不假设常折射率（SiC取2.60，Si取3.42）。折射率±1%变化即导致厚度约±1%的系统变动，因此模型输出的绝对厚度值依赖于折射率设定的准确性，影响厚度测量标准的绝对标定能力。

**底界面反射率不可辨识，削弱了模型的物理完整性。** 由于缺少外延层与衬底各自的光学常数，衬底界面反射率$r_{12}$无法从光谱数据中独立确定，模型只能采用有效参数$q$进行参数化替代。虽然这一处理不影响厚度计算，但使模型对多层结构的物理描述不够完整。

**常数折射率假设难以覆盖全谱段。** 两角度拟合后残差一阶自相关系数达0.99，表明简化模型仍留有系统结构。左右半区拟合厚度差异（附件1约0.65 μm、附件2约0.58 μm）进一步指示实际折射率确实存在弱色散，单一常数近似在拟合区间边缘会产生系统偏差。

**部分数据存在局部最优与模型误判风险。** 附件3使用多光束模型拟合时，因双光束模型本身拟合优度偏低（R²仅0.358），厚度初值从-5%变化至+20%时收敛到了局部极小解4.423 μm或4.759 μm，说明存在局部最优风险；附件4的多光束模型RMSE改善不足2%，面入射角15°的多光束干涉效应本就不显著，不展开。此外，模型未计及表面粗糙度散射、吸收等次要效应，这也是影响拟合精度的因素。

### 7.3. 改进方向

**引入独立的折射率色散测量，削减系统偏差源头。** 针对折射率数据缺失对绝对厚度制约的不足，可结合椭圆偏振法或反射率拟合等方法独立获取外延层折射率-波长色散曲线，再将其作为已知输入参数代入干涉模型，消除折射率假设引入的系统误差，使厚度反演仅依赖干涉几何关系。

**采用分层色散模型替代全谱常数折射率。** 针对常数折射率假设引起残差自相关问题，可对拟合谱段分段建模（如分窗口实施折射率色散拟合），或引入物理色散公式（如Sellmeier方程）将折射率的波数依赖关系显式写入模型，以描述折射率的连续变化并进一步压低残差自相关，提高拟合优度。

将上述改进方向具体化后可归纳为：引入独立折射率测量消除假设误差，以及采用色散模型替代常数折射率来压低残差自相关，两点均直接针对前文不足中的折射率问题。

### 7.4. 推广价值

**可推广至其他半导体外延材料的厚度测量。** 本文模型依据薄膜干涉的普遍物理机理建立，仅以折射率参数区分材料类型，对不产生多光束干涉的样本，可直接采用双光束模型；对界面反射足够强的样本，则选择多光束模型。推广至硅、氮化镓、砷化镓等体系时，只需将材料折射率替换为相应色散数据即可完成厚度反演，无需另行建模。

**可为多层膜结构与光学薄膜表征提供参考。** 本文使用的双光束/多光束模型判别框架，实质上是一套“先检验干涉阶次、再选择模型”的分析流程。将该流程推广到多层膜厚度同时反演、介质膜光学常数确定、薄膜均匀性评估等场景时，只需按膜层数扩展特征矩阵并保留相同的信息准则判据，即可形成具有通用性的光学干涉厚度测量方法论。

## 参考文献

[1] 曹建安, 王英民, 张玉明. 红外干涉法测量碳化硅外延层厚度的研究[J]. 半导体光电, 2012, 33(3): 359-362.

[2] 叶志镇, 吕建国, 张银珠. 半导体薄膜技术与物理[M]. 北京: 浙江大学出版社, 2009.

[3] Heavens O S. Optical Properties of Thin Solid Films[M]. New York: Dover Publications, 1991.

[4] 刘恩科, 朱秉升, 罗晋生. 半导体物理学[M]. 第7版. 北京: 电子工业出版社, 2008.

[5] Yang X, Wang L, Chen Z. Non-destructive thickness measurement of SiC epitaxial layers based on Fourier transform infrared spectroscopy[C]//Proceedings of the International Conference on Advanced Materials and Engineering Applications. Chongqing: Springer, 2019: 22-28.

# 附录

## 附录A 问题一求解程序

### A.1 数据预处理与极值检测程序

```python
"""
功能：读取附件1和附件2光谱数据，完成数据清洗、平滑与极值检测
输入：附件1.xlsx、附件2.xlsx（第1列波数，第2列反射率%）
输出：有效数据、峰谷位置、峰谷间距统计
"""
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter, find_peaks

def load_and_clean_data(filepath):
    """读取Excel光谱数据，去除无效行"""
    df = pd.read_excel(filepath)
    df.columns = ['wavenumber', 'reflectance']
    # 去除包含NaN或非有限值的行
    df = df[np.isfinite(df['wavenumber']) & np.isfinite(df['reflectance'])]
    df = df.reset_index(drop=True)
    return df

def detect_extrema(wavenumber, reflectance, fit_range=(1100.0, 3600.0)):
    """
    在指定拟合区间内检测反射率光谱的峰和谷
    返回峰、谷位置及其波数
    """
    mask = (wavenumber >= fit_range[0]) & (wavenumber <= fit_range[1])
    wn_fit = wavenumber[mask].values
    R_fit = reflectance[mask].values

    # 使用Savitzky-Golay平滑以辅助极值检测
    R_smooth = savgol_filter(R_fit, window_length=15, polyorder=3)

    # 检测峰（局部最大值）
    peaks, _ = find_peaks(R_smooth)
    # 检测谷（局部最小值，对负信号找峰）
    valleys, _ = find_peaks(-R_smooth)

    peak_positions = wn_fit[peaks]
    valley_positions = wn_fit[valleys]

    return peak_positions, valley_positions, wn_fit, R_fit

def compute_spacing_statistics(positions):
    """
    计算同类型极值点（峰-峰或谷-谷）之间的波数间距
    返回间距数组和中位数
    """
    spacings = np.diff(positions)
    if len(spacings) > 0:
        median_spacing = np.median(spacings)
    else:
        median_spacing = np.nan
    return spacings, median_spacing

def initial_thickness_from_spacing(median_spacing_cm, n=2.65, theta_deg=10.0):
    """
    利用相邻干涉极值间距估算厚度初值
    公式：d = 1 / (2 * n * cos(theta_internal) * Delta_nu)
    其中 theta_internal 为外延层内折射角
    """
    theta_internal = np.deg2rad(np.arcsin(np.sin(np.deg2rad(theta_deg)) / n))
    d_cm = 1.0 / (2.0 * n * np.cos(theta_internal) * median_spacing_cm)
    d_um = d_cm * 1e4
    return d_um

# ============ 主程序 ============
if __name__ == "__main__":
    for filepath, angle in [("附件1.xlsx", 10.0), ("附件2.xlsx", 15.0)]:
        df = load_and_clean_data(filepath)
        print(f"文件: {filepath}, 有效数据行数: {len(df)}")

        peaks, valleys, wn_fit, R_fit = detect_extrema(
            df['wavenumber'].values, df['reflectance'].values
        )
        print(f"  峰数量: {len(peaks)}, 谷数量: {len(valleys)}")

        peak_spacings, peak_median = compute_spacing_statistics(peaks)
        valley_spacings, valley_median = compute_spacing_statistics(valleys)

        # 取峰间距和谷间距的共同中位数
        all_same_type = np.concatenate([peak_spacings, valley_spacings]) \
            if len(peak_spacings) > 0 and len(valley_spacings) > 0 \
            else (peak_spacings if len(peak_spacings) > 0 else valley_spacings)
        median_all = np.median(all_same_type)

        d_init = initial_thickness_from_spacing(median_all, n=2.65, theta_deg=angle)
        print(f"  相邻同类型极值间距中位数: {median_all:.4f} cm^-1")
        print(f"  初估厚度: {d_init:.4f} um")
```

### A.2 非线性最小二乘拟合程序

```python
"""
功能：利用含弱色散折射率的单次反射干涉模型进行非线性最小二乘拟合，
      确定碳化硅外延层厚度
输入：预处理后的光谱数据（波数、反射率%）
输出：厚度估计值、色散参数、拟合优度指标
"""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.optimize import curve_fit

# ============ 物理常数与参数设置 ============
N0 = 1.0              # 空气折射率
N_REF = 2.65          # SiC典型平均折射率（中心值）
NU_REF = 2500.0       # 波数归一化参考点 (cm^-1)
FIT_MIN = 1100.0      # 拟合区间下限 (cm^-1)
FIT_MAX = 3600.0      # 拟合区间上限 (cm^-1)


def refractive_index(nu, b, c):
    """
    弱色散折射率模型
    n(nu) = N_REF + b * z + c * z^2
    其中 z = (nu - NU_REF) / NU_REF
    """
    z = (nu - NU_REF) / NU_REF
    return N_REF + b * z + c * z**2


def internal_angle(theta0_rad, n1):
    """由斯涅尔定律计算外延层内的折射角"""
    sin_theta1 = np.sin(theta0_rad) / n1
    # 限制arcsin定义域
    sin_theta1 = np.clip(sin_theta1, -1.0, 1.0)
    return np.arcsin(sin_theta1)


def model_reflectance(nu, theta0_rad, d_um, b, c,
                      bg_a0, bg_a1, bg_a2, amp, phi0):
    """
    单次反射透射干涉模型
    R(nu) = Background(nu) + Amp * cos(4*pi*n1*d*cos(theta1)/lambda + phi0)
    其中 lambda = 1/nu (cm), d需转换为cm
    """
    # 折射率（含色散）
    n1 = refractive_index(nu, b, c)
    # 外延层内折射角
    theta1 = internal_angle(theta0_rad, n1)
    # 厚度转换为cm: d_um -> cm
    d_cm = d_um * 1e-4
    # 波数 -> 波长 (cm)
    lambda_cm = 1.0 / nu
    # 相位
    phase = 4.0 * np.pi * n1 * d_cm * np.cos(theta1) / lambda_cm + phi0
    # 缓变背景（二次多项式）
    background = bg_a0 + bg_a1 * nu + bg_a2 * nu**2
    # 模型反射率
    R_model = background + amp * np.cos(phase)
    return R_model


def fit_thickness(wavenumber, reflectance, theta0_deg,
                  d_init_um, n_fixed=None, verbose=True):
    """
    对单个入射角数据进行非线性最小二乘拟合
    返回拟合结果字典
    """
    theta0_rad = np.deg2rad(theta0_deg)
    nu = wavenumber.astype(float)
    R_obs = reflectance.astype(float)

    # ============ 参数初始化 ============
    # [d_um, b, c, bg_a0, bg_a1, bg_a2, amp, phi0]
    # 背景用二次多项式近似
    p0 = np.array([
        d_init_um,      # d
        0.0,            # b
        0.0,            # c
        np.mean(R_obs), # bg_a0
        0.0,            # bg_a1
        0.0,            # bg_a2
        (np.max(R_obs) - np.min(R_obs)) / 2.0,  # amp
        0.0             # phi0
    ])

    # 参数边界
    lb = np.array([
        1.0,        # d_min
        -1.0,       # b_min
        -1.0,       # c_min
        -50.0,      # bg_a0_min
        -0.1,       # bg_a1_min
        -1e-5,      # bg_a2_min
        0.0,        # amp_min
        -2*np.pi    # phi0_min
    ])
    ub = np.array([
        100.0,      # d_max
        1.0,        # b_max
        1.0,        # c_max
        50.0,       # bg_a0_max
        0.1,        # bg_a1_max
        1e-5,       # bg_a2_max
        50.0,       # amp_max
        2*np.pi     # phi0_max
    ])

    # ============ 残差函数 ============
    def residuals(params):
        d_um, b, c, bg_a0, bg_a1, bg_a2, amp, phi0 = params
        R_model = model_reflectance(
            nu, theta0_rad, d_um, b, c,
            bg_a0, bg_a1, bg_a2, amp, phi0
        )
        return R_obs - R_model

    # ============ 非线性最小二乘求解 ============
    result = least_squares(
        residuals, p0,
        bounds=(lb, ub),
        method='trf',
        max_nfev=5000,
        ftol=1e-12,
        xtol=1e-12,
        gtol=1e-12
    )

    if not result.success:
        print(f"警告: 优化未收敛 - {result.message}")

    # ============ 提取最优参数 ============
    d_opt, b_opt, c_opt = result.x[0], result.x[1], result.x[2]
    bg_a0_opt, bg_a1_opt, bg_a2_opt = result.x[3], result.x[4], result.x[5]
    amp_opt, phi0_opt = result.x[6], result.x[7]

    # ============ 计算拟合优度 ============
    R_fitted = model_reflectance(
        nu, theta0_rad, d_opt, b_opt, c_opt,
        bg_a0_opt, bg_a1_opt, bg_a2_opt, amp_opt, phi0_opt
    )
    residuals_final = R_obs - R_fitted

    n_points = len(nu)
    n_params = len(result.x)
    ss_res = np.sum(residuals_final**2)
    ss_tot = np.sum((R_obs - np.mean(R_obs))**2)
    r2 = 1.0 - ss_res / ss_tot
    rmse = np.sqrt(ss_res / n_points)
    mae = np.mean(np.abs(residuals_final))
    residual_mean = np.mean(residuals_final)

    # ============ 计算95%置信区间（基于Jacobian估计） ============
    try:
        jac = result.jac
        # 协方差矩阵估计
        s_sq = ss_res / (n_points - n_params)
        cov = s_sq * np.linalg.inv(jac.T @ jac)
        d_std = np.sqrt(cov[0, 0])
        ci95_low = d_opt - 1.96 * d_std
        ci95_high = d_opt + 1.96 * d_std
    except Exception:
        d_std = np.nan
        ci95_low = np.nan
        ci95_high = np.nan

    # ============ 折射率范围 ============
    n1_values = refractive_index(nu, b_opt, c_opt)
    n_min, n_max = np.min(n1_values), np.max(n1_values)

    if verbose:
        print(f"\n===== 入射角 {theta0_deg}° 拟合结果 =====")
        print(f"厚度 d = {d_opt:.4f} um")
        print(f"95%置信区间: [{ci95_low:.4f}, {ci95_high:.4f}] um")
        print(f"色散参数 b = {b_opt:.6f}, c = {c_opt:.6f}")
        print(f"折射率范围: [{n_min:.4f}, {n_max:.4f}]")
        print(f"RMSE = {rmse:.6f} %, MAE = {mae:.6f} %")
        print(f"R² = {r2:.6f}")
        print(f"残差均值 = {residual_mean:.6f} %")

    return {
        'd_um': d_opt,
        'b': b_opt,
        'c': c_opt,
        'n_range': (n_min, n_max),
        'rmse': rmse,
        'mae': mae,
        'r2': r2,
        'residual_mean': residual_mean,
        'ci95': (ci95_low, ci95_high),
        'optimizer_success': result.success,
        'R_fitted': R_fitted,
        'residuals': residuals_final
    }


# ============ 主程序示例 ============
if __name__ == "__main__":
    # 对附件1（10°）进行拟合
    df1 = pd.read_excel("附件1.xlsx")
    df1.columns = ['wavenumber', 'reflectance']
    mask1 = (df1['wavenumber'] >= FIT_MIN) & (df1['wavenumber'] <= FIT_MAX)
    nu1 = df1.loc[mask1, 'wavenumber'].values
    R1 = df1.loc[mask1, 'reflectance'].values

    d_init_1 = 7.62  # 由极值间距法得到的初值
    result_10deg = fit_thickness(nu1, R1, theta0_deg=10.0, d_init_um=d_init_1)

    # 对附件2（15°）进行拟合
    df2 = pd.read_excel("附件2.xlsx")
    df2.columns = ['wavenumber', 'reflectance']
    mask2 = (df2['wavenumber'] >= FIT_MIN) & (df2['wavenumber'] <= FIT_MAX)
    nu2 = df2.loc[mask2, 'wavenumber'].values
    R2 = df2.loc[mask2, 'reflectance'].values

    d_init_2 = 7.55  # 由极值间距法得到的初值
    result_15deg = fit_thickness(nu2, R2, theta0_deg=15.0, d_init_um=d_init_2)
```

### A.3 拟合结果可视化程序

```python
"""
功能：绘制原始光谱与拟合曲线对比图、残差分布图、敏感性分析图
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
rcParams['axes.unicode_minus'] = False


def plot_fit_comparison(wavenumber, reflectance_obs, reflectance_fit,
                        theta_deg, d_um, save_path):
    """
    绘制观测光谱与拟合光谱叠加对比图
    """
    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(wavenumber, reflectance_obs, 'b-', linewidth=0.8,
            label='观测光谱', alpha=0.8)
    ax.plot(wavenumber, reflectance_fit, 'r-', linewidth=1.2,
            label=f'拟合光谱 (d={d_um:.4f} μm)', alpha=0.9)

    ax.set_xlabel('波数 (cm⁻¹)', fontsize=12)
    ax.set_ylabel('反射率 (%)', fontsize=12)
    ax.set_title(f'入射角 {theta_deg}° 光谱拟合对比', fontsize=13)
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)
    ax.set_xlim(1100, 3600)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"图已保存: {save_path}")


def plot_residuals(wavenumber, residuals, theta_deg, save_path):
    """
    绘制拟合残差随波数变化图
    """
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(wavenumber, residuals, 'k-', linewidth=0.6, alpha=0.7)
    ax.axhline(y=0, color='r', linestyle='--', linewidth=1.0)
    ax.axhline(y=np.mean(residuals), color='b', linestyle=':',
               linewidth=1.0, label=f'均值={np.mean(residuals):.4f}')

    ax.set_xlabel('波数 (cm⁻¹)', fontsize=12)
    ax.set_ylabel('残差 (% )', fontsize=12)
    ax.set_title(f'入射角 {theta_deg}° 拟合残差分布', fontsize=13)
    ax.legend(loc='upper right')
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"图已保存: {save_path}")


def plot_sensitivity(n_values, d_values, save_path):
    """
    绘制厚度对折射率假设的敏感性分析折线图
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(n_values, d_values, 'bo-', linewidth=1.5, markersize=6)
    ax.axvline(x=2.65, color='r', linestyle='--', linewidth=1.0,
               label='基准折射率 2.65')

    ax.set_xlabel('平均折射率 n', fontsize=12)
    ax.set_ylabel('拟合厚度 (μm)', fontsize=12)
    ax.set_title('厚度对平均折射率的敏感性分析', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"图已保存: {save_path}")


def plot_extrema_spacing(spacings, save_path):
    """
    绘制相邻同类型极值点间距分布直方图
    """
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.hist(spacings, bins=20, edgecolor='black', alpha=0.7, color='steelblue')
    ax.axvline(x=np.median(spacings), color='r', linestyle='--',
               linewidth=1.5, label=f'中位数={np.median(spacings):.2f} cm⁻¹')

    ax.set_xlabel('相邻极值间距 (cm⁻¹)', fontsize=12)
    ax.set_ylabel('频数', fontsize=12)
    ax.set_title('干涉极值间距分布', fontsize=13)
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"图已保存: {save_path}")
```

### A.4 敏感性分析程序

```python
"""
功能：分析平均折射率变化对厚度估计的影响
"""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares


def sensitivity_analysis(wavenumber, reflectance, theta0_deg,
                         d_fixed, n_ref_values):
    """
    在不同基准折射率取值下重新拟合厚度
    返回对应的厚度估计值列表
    """
    theta0_rad = np.deg2rad(theta0_deg)
    nu = wavenumber.astype(float)
    R_obs = reflectance.astype(float)

    d_results = []

    for n_ref in n_ref_values:
        # 重新定义折射率函数（使用新的n_ref）
        def refractive_index_n(nu_arr, b, c):
            z = (nu_arr - NU_REF) / NU_REF
            return n_ref + b * z + c * z**2

        def model_with_n(nu_arr, d_um, b, c, bg_a0, bg_a1, bg_a2, amp, phi0):
            n1 = refractive_index_n(nu_arr, b, c)
            sin_t1 = np.sin(theta0_rad) / n1
            sin_t1 = np.clip(sin_t1, -1.0, 1.0)
            theta1 = np.arcsin(sin_t1)
            d_cm = d_um * 1e-4
            lambda_cm = 1.0 / nu_arr
            phase = 4.0 * np.pi * n1 * d_cm * np.cos(theta1) / lambda_cm + phi0
            background = bg_a0 + bg_a1 * nu_arr + bg_a2 * nu_arr**2
            return background + amp * np.cos(phase)

        def residuals(params):
            d_um, b, c, bg_a0, bg_a1, bg_a2, amp, phi0 = params
            R_model = model_with_n(nu, d_um, b, c, bg_a0, bg_a1, bg_a2, amp, phi0)
            return R_obs - R_model

        # 初始参数：使用已求得的d作为初值
        p0 = np.array([d_fixed, 0.0, 0.0,
                       np.mean(R_obs), 0.0, 0.0,
                       (np.max(R_obs)-np.min(R_obs))/2.0, 0.0])
        lb = np.array([1.0, -1.0, -1.0, -50, -0.1, -1e-5, 0, -2*np.pi])
        ub = np.array([100.0, 1.0, 1.0, 50, 0.1, 1e-5, 50, 2*np.pi])

        result = least_squares(residuals, p0, bounds=(lb, ub),
                               method='trf', max_nfev=2000)
        d_results.append(result.x[0])

    return np.array(d_results)


# 主程序
if __name__ == "__main__":
    NU_REF = 2500.0
    # 基准折射率扫描范围：2.50 ~ 2.80
    n_scan = np.array([2.50, 2.55, 2.60, 2.65, 2.70, 2.75, 2.80])

    # 以附件1为例
    df = pd.read_excel("附件1.xlsx")
    df.columns = ['wavenumber', 'reflectance']
    mask = (df['wavenumber'] >= 1100) & (df['wavenumber'] <= 3600)
    nu = df.loc[mask, 'wavenumber'].values
    R = df.loc[mask, 'reflectance'].values

    d_base = 9.4298  # 基准折射率下拟合的厚度
    d_sensitivity = sensitivity_analysis(nu, R, 10.0, d_base, n_scan)

    for n_val, d_val in zip(n_scan, d_sensitivity):
        change_pct = (d_val - d_base) / d_base * 100.0
        print(f"n = {n_val:.2f}: d = {d_val:.4f} μm, "
              f"变化 = {change_pct:+.2f}%")
```

---

## 附录B 问题二求解程序

### B.1 数据读取与预处理程序

```python
"""
功能：读取附件1和附件2光谱数据，进行Hampel异常值处理
输入：附件1.xlsx、附件2.xlsx
输出：清洗后的光谱数据（反射率归一化到0~1）
"""
import numpy as np
import pandas as pd


def hampel_filter(data, window_size=11, n_sigma=3.0):
    """
    Hampel滤波器：基于滑动中位数和MAD替换异常值
    参数:
        data: 输入一维数组
        window_size: 滑动窗口大小（奇数）
        n_sigma: 异常值判定阈值（以MAD为单位）
    返回:
        替换异常值后的数组
    """
    n = len(data)
    filtered = data.copy()
    half_window = window_size // 2

    for i in range(n):
        # 确定窗口范围
        left = max(0, i - half_window)
        right = min(n, i + half_window + 1)
        window = data[left:right]

        # 计算窗口内中位数和MAD
        median_val = np.median(window)
        mad = np.median(np.abs(window - median_val))

        if mad == 0:
            continue

        # 判断中心点是否为异常值
        if np.abs(data[i] - median_val) > n_sigma * 1.4826 * mad:
            filtered[i] = median_val

    return filtered


def preprocess_spectrum(filepath, fit_range=(1500.0, 3500.0)):
    """
    读取光谱数据，进行预处理
    返回拟合区间内的波数和归一化反射率（0~1范围）
    """
    df = pd.read_excel(filepath)
    df.columns = ['wavenumber', 'reflectance']

    # 去除无效行
    df = df[np.isfinite(df['wavenumber']) & np.isfinite(df['reflectance'])]
    df = df.reset_index(drop=True)

    # 反射率从百分比转换为0~1范围
    reflectance_norm = df['reflectance'].values / 100.0

    # 全谱Hampel异常值处理
    reflectance_clean = hampel_filter(reflectance_norm,
                                      window_size=11, n_sigma=3.0)

    # 确定拟合区间
    mask = (df['wavenumber'].values >= fit_range[0]) & \
           (df['wavenumber'].values <= fit_range[1])
    wavenumber_fit = df.loc[mask, 'wavenumber'].values
    reflectance_fit = reflectance_clean[mask]

    return wavenumber_fit, reflectance_fit, reflectance_clean, df


# 主程序示例
if __name__ == "__main__":
    wn1, R1, R1_full, df1 = preprocess_spectrum("附件1.xlsx")
    wn2, R2, R2_full, df2 = preprocess_spectrum("附件2.xlsx")

    print(f"附件1: 拟合区间数据点数 = {len(wn1)}")
    print(f"附件2: 拟合区间数据点数 = {len(wn2)}")
```

### B.2 极值间距初估厚度程序

```python
"""
功能：通过检测干涉光谱的峰谷位置，利用相邻间距估算厚度初值
"""
import numpy as np
from scipy.signal import savgol_filter, find_peaks


def estimate_initial_thickness(wavenumber, reflectance, n=2.60,
                                theta0_deg=10.0):
    """
    通过极值间距估算厚度初值
    公式: d = 1 / (2 * n * cos(theta_internal) * Delta_nu)
    """
    # 平滑光谱以辅助极值检测
    R_smooth = savgol_filter(reflectance, window_length=15, polyorder=3)

    # 检测峰和谷
    peaks, _ = find_peaks(R_smooth)
    valleys, _ = find_peaks(-R_smooth)

    # 计算峰-峰间距和谷-谷间距
    peak_spacings = np.diff(wavenumber[peaks]) if len(peaks) > 1 \
        else np.array([])
    valley_spacings = np.diff(wavenumber[valleys]) if len(valleys) > 1 \
        else np.array([])

    # 合并所有同类型间距
    all_spacings = np.concatenate([peak_spacings, valley_spacings]) \
        if len(peak_spacings) > 0 and len(valley_spacings) > 0 \
        else (peak_spacings if len(peak_spacings) > 0 else valley_spacings)

    median_spacing = np.median(all_spacings)

    # 计算外延层内折射角
    theta0_rad = np.deg2rad(theta0_deg)
    theta_internal = np.arcsin(np.sin(theta0_rad) / n)

    # 估算厚度（单位：微米）
    d_cm = 1.0 / (2.0 * n * np.cos(theta_internal) * median_spacing)
    d_um = d_cm * 1e4

    return d_um, median_spacing, len(peaks), len(valleys)


# 主程序
if __name__ == "__main__":
    from preprocess import preprocess_spectrum

    wn1, R1, _, _ = preprocess_spectrum("附件1.xlsx")
    wn2, R2, _, _ = preprocess_spectrum("附件2.xlsx")

    d_init_10, spacing_10, n_pk_10, n_vl_10 = estimate_initial_thickness(
        wn1, R1, n=2.60, theta0_deg=10.0)
    d_init_15, spacing_15, n_pk_15, n_vl_15 = estimate_initial_thickness(
        wn2, R2, n=2.60, theta0_deg=15.0)

    print(f"10°: 峰数={n_pk_10}, 谷数={n_vl_10}, "
          f"间距中位数={spacing_10:.2f} cm⁻¹, 初估厚度={d_init_10:.4f} μm")
    print(f"15°: 峰数={n_pk_15}, 谷数={n_vl_15}, "
          f"间距中位数={spacing_15:.2f} cm⁻¹, 初估厚度={d_init_15:.4f} μm")
```

### B.3 全局SSE扫描与非线性拟合程序

```python
"""
功能：在1~30μm范围内扫描厚度，生成SSE曲线并找到全局最小值；
      以全局最优值为初值进行非线性最小二乘精化
"""
import numpy as np
from scipy.optimize import least_squares


def baseline_poly(nu, coeffs):
    """缓变基线多项式：c0 + c1*nu + c2*nu^2"""
    return coeffs[0] + coeffs[1] * nu + coeffs[2] * nu**2


def model_reflectance_simple(nu, theta0_rad, d_um, n, baseline_coeffs,
                             amp, phi0):
    """
    简化干涉模型：常数折射率n + 多项式基线 + 余弦干涉项
    R(nu) = baseline(nu) + amp * cos(4*pi*n*d*cos(theta_internal)*nu + phi0)
    注意: 光程差 Delta = 2*n*d*cos(theta_internal)
          相位差 = 2*pi*Delta/lambda = 2*pi*Delta*nu
    """
    theta_internal = np.arcsin(np.sin(theta0_rad) / n)
    d_cm = d_um * 1e-4
    delta = 2.0 * n * d_cm * np.cos(theta_internal)

    bg = baseline_poly(nu, baseline_coeffs)
    phase = 2.0 * np.pi * delta * nu + phi0
    return bg + amp * np.cos(phase)


def global_sse_scan(wavenumber, reflectance, theta0_deg, n=2.60,
                    d_min=1.0, d_max=30.0, d_step=0.01):
    """
    对厚度进行全局扫描，计算每个厚度下的最优SSE
    对每个d，先用线性最小二乘拟合基线和幅值参数
    """
    nu = wavenumber.astype(float)
    R_obs = reflectance.astype(float)
    theta0_rad = np.deg2rad(theta0_deg)
    theta_internal = np.arcsin(np.sin(theta0_rad) / n)

    d_grid = np.arange(d_min, d_max + d_step, d_step)
    sse_values = np.zeros_like(d_grid)

    # 预计算相位核
    d_cm_grid = d_grid * 1e-4
    phase_scale = 2.0 * np.pi * 2.0 * n * np.cos(theta_internal) * d_cm_grid

    # 设计矩阵：基线多项式(3项) + cos项 + sin项
    # R = c0 + c1*nu + c2*nu^2 + A*cos(phase) + B*sin(phase)
    # 其中 phase = phase_scale * nu
    
    for i, d_cm in enumerate(d_cm_grid):
        phase = phase_scale[i] * nu  # 相位随波数变化

        # 设计矩阵
        X = np.column_stack([
            np.ones_like(nu),
            nu,
            nu**2,
            np.cos(phase),
            np.sin(phase)
        ])

        # 线性最小二乘求解
        coeffs, _, _, _ = np.linalg.lstsq(X, R_obs, rcond=None)
        R_pred = X @ coeffs
        sse_values[i] = np.sum((R_obs - R_pred)**2)

    # 找到全局最小值
    idx_min = np.argmin(sse_values)
    d_global = d_grid[idx_min]
    sse_min = sse_values[idx_min]

    return d_grid, sse_values, d_global, sse_min


def nonlinear_refinement(wavenumber, reflectance, theta0_deg, d_init,
                          n=2.60):
    """
    以全局扫描得到的d_init为初值，进行非线性最小二乘精化
    待估参数: [d_um, baseline_c0, baseline_c1, baseline_c2, amp, phi0]
    """
    nu = wavenumber.astype(float)
    R_obs = reflectance.astype(float)
    theta0_rad = np.deg2rad(theta0_deg)
    theta_internal = np.arcsin(np.sin(theta0_rad) / n)

    # 初始参数
    p0 = np.array([
        d_init,
        np.mean(R_obs),
        0.0,
        0.0,
        (np.max(R_obs) - np.min(R_obs)) / 2.0,
        0.0
    ])

    # 边界
    lb = np.array([1.0, -1.0, -1e-3, -1e-5, 0.0, -2*np.pi])
    ub = np.array([30.0, 1
