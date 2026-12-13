# CLCA（PRJCA002666）受控数据访问核实与申请指南

> 核实日期：2026-12-13。所有编号、链接、DAC 信息均来自 NGDC 官方页面与 Nature 原文，非估算。

## 一、数据身份核实（已确认）

- 项目：Chinese Liver Cancer Atlas（中国肝癌图谱，CLCA）
- BioProject：**PRJCA002666**（标题 "liver cancer"；数据类型 WGS + Transcriptome；1118 个 BioSample；发布日期 2022-05-11）
- 对应两个受控研究（GSA-Human）：
  - **HRA000169** "HCC WGS data research"（release 2021-05-16；494 例深度 WGS，平均 120×，NovaSeq 6000）
  - **HRA001185** "HCC WGS data research2"（release 2021-08-25；含 bulkRNA-Seq，130 个个体分页）
- 提交单位：东方肝胆外科医院（Eastern Hepatobiliary Surgery Hospital）
- 提交者/联系人：陈磊（chenlein39@hotmail.com）
- 资助：科技部 MOST 2018ZX10732202
- 权威文献：Chen L, Zhang C, Xue R, et al. Deep whole-genome analysis of 494 hepatocellular carcinomas. *Nature* 2024;627:586–593. PMID 38355797；doi:10.1038/s41586-024-07054-3
- 交互网站：lifeome.net（肝脏肿瘤数据库门户）

## 二、数据访问委员会（DAC，已确认）

两个研究共用同一个 DAC：

- DAC 编号：**HDAC000104**
- DAC 名称：**berryoncology_DAC**
- 联系人：陈磊
- 邮箱：chenlein39@hotmail.com
- 说明：实际数据文件的访问权限不由 NGDC 管理，而由该 DAC 决定。

## 三、字段/样本结构（已确认）

- 个体（Individual，HRI 编号）下挂样本（Sample，HRS 编号）。
- 每个个体通常含配对样本：
  - 肿瘤：如 CLCA_0001**T**（liver tissue，肿瘤）
  - 对照/癌旁：如 CLCA_0001**W** 或 CLCA_0001**N**（癌旁肝组织）
- 测序文件（Run，HRR 编号）：成对 fastq（f1/r2），WGS 单文件常达 20–100 GB；平台 Illumina NovaSeq 6000。
- 因数据体量巨大且受中国人类遗传资源法规约束，不允许本地再分发，仅能在获批后通过 GSA 指定的 FTP/Aspera 下载。

## 四、申请前提（硬性）

1. 申请者须为**研究组负责人（PI / group leader）**，先在 GSA-Human 注册账号并完整填写 PI 信息（尤其 Personal Homepage，身份存疑会被驳回）。
2. 若多个单位协作，**每个单位须分别单独提交申请**。
3. 用途须限定在申请书中承诺的研究范围内，不得跨用途、不得转交第三方。

## 五、在线申请步骤（Request 向导，5 步）

入口：登录 NGDC → Browse 检索 HRA000169（如需转录组再检索 HRA001185）→ 点击 **"Request Data / Request"** 新建数据下载请求。

1. **Basic Information（基本信息）**：填写本次申请标题。
2. **Research Information（研究信息）**：研究活动名称、研究周期、研究目的、拟使用的方法与技术。
3. **Study Information（数据集信息）**：核对数据集名称、使用用途与限制（Use and Limitation）、数据访问协议（DAA）。
4. **Overview（概况）**：整体核对申请信息。
5. **Agreement（签署 DAA）**，二选一：
   - 在线签名：上传签名图片 / 鼠标签名 / 自动生成签名。
   - 离线手写签名：下载 DAA → 国内用户须本人签名 + 机构签名 + **加盖机构公章**，上传扫描件。

## 六、审核与下载流程

1. **System Review（系统管理员形式审查）**：核实申请者身份与材料完整性；不全或存疑即驳回。提交后状态为 "Finished | Waiting for Curation"。
2. **DAC Review（数据管理委员会审核）**：系统管理员通过后转 DAC；DAC 讨论并在系统内签署 DAA、设置下载限期（最长一般不超过 2 年），通过后邮件通知申请者。若 DAC 两周未处理，系统自动提醒；可主动去邮件 chenlein39@hotmail.com 说明必要性与紧迫性。
3. **下载**：获批后通过 GSA 指定的 **FTP / Aspera** 下载，权限到期自动失效。

## 七、对本手稿的合规处理建议

- 在手稿 **Data availability** 写明：原始 CLCA 数据为受控访问，存于 GSA-Human（PRJCA002666；HRA000169/HRA001185），须经 DAC（HDAC000104，berryoncology_DAC）审批后获取；本研究不持有再分发权限，不随代码仓库提供原始数据。
- 引用 Chen L et al., Nature 2024（PMID 38355797）。
- 仅使用已公开的汇总/交互信息（lifeome.net）与论文已发表统计，不声称已下载受控原始数据，直至申请获批。
- 申请动作本身需用户本人以 PI 身份、机构材料与公章完成，助手无法代为提交。
