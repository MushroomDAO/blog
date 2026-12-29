---
title: "Aura Ring设计入口已下线，自制智能戒指从哪开始？"
titleEn: "Aura Ring: Unavailable Designs and a Fit-Planning Guide"
description: "HeyPCB的Aura Ring曾公开戒指与充电盒设计，但本次核对发现项目页和两份设计均已取消公开。本文区分历史报道、当前文件状态与未实施的工程建议，说明改指围为何要同时检查电池、柔性板、线圈和充电座，并给出获取版本资料、机械占位检查与零件清单整理的起步路径。"
descriptionEn: "Aura Ring's public design pages are unavailable. Check source access, component envelopes and ring-to-dock fit before planning a smart-ring prototype."
wechatTitle: "Aura Ring：设计下线后如何起步"
wechatDigest: "先确认设计文件能否取得，再检查戒圈、电池与充电座的尺寸关系。"
pubDate: "2026-12-29"
updatedDate: "2026-12-29"
category: "Tech-News"
tags: ["Aura Ring", "HeyPCB", "开源硬件", "智能戒指", "机械设计"]
heroImage: "../../assets/images/hardwarebridge-ai-cores3-agent-hardware-loop-review-banner.jpg"
lastPublishedAt: "2026-12-29T08:07:31Z"
---

> **一句话结论**：截至2026年12月29日，Aura Ring项目与戒指、充电盒设计页均已不可公开访问；自制起步应先取得可核验的设计包，再讨论缩圈和采购。

“复制设计、修改指围、看三维模型、准备零件”是一条直观路径，但现在第一步就遇到了变化。我们找到了一手入口，也实际读取了页面：它们返回的是不可用提示，而不是可以编辑或下载的工程。

本文保留原素材的学习目标，同时修正入口状态。以下工程路径是未实施的设计建议，不是Aura实物复现教程。未取得或编辑CAD、PCB、BOM、固件；未制作、通电、充电或佩戴样机，也未安装项目或调用模型验证。

## 现在还能打开哪些页面？

| 入口 | 本轮读取结果 | 能据此确认什么 |
| --- | --- | --- |
| Aura专题：heypcb.ai/ring | 项目已不可用 | 当前不能从此进入设计 |
| 戒指：world/b/394eec42a145 | 设计不再公开 | 原公开设计页已撤下 |
| 充电盒：world/b/8a6829f2fefd | 设计不再公开 | 充电盒也不是可用下载入口 |
| 官方旧介绍：blog/design-your-own-oura-ring | HTTP 404 | 搜索索引中的旧内容不等于当前页面 |

前三个入口能返回HTML，但页面正文明确说明不可用。这也是为什么不能只检查HTTP是否成功，就把链接标成“设计已找到”。搜索结果仍保留官方旧介绍，不能用那个摘要证明当前文件可下载。

本轮搜索尚未找到可核验的官方替代入口。这里没有推断撤下原因，也不把当前状态写成“永远不会再开放”。它只是一次带日期的公开页面核对。

![历史介绍、当前入口状态与实际设计包是三类不同证据](../../assets/images/aura-ring-design-availability-fit-guide-fig-01.jpg)

## 旧报道中的Aura究竟是什么？

RuntimeWire在12月20日发布、21日更新的报道，将其描述为HeyPCB独立设计的戒指与充电座概念，包含板级、机械和装配资料；当时的两个项目被标为尚未实物构建的原型。它不是Oura公司公开自己的产品文件。

报道还提到HeyPCB原创部分的MIT许可，以及KiCad库贡献的独立条款。本轮没有取得原始设计包内的许可证与归属文件，因此这些只能作为当时报道的记录，不能冒充我们已经核验过某份下载包。

这段历史值得保留：戒指与充电盒应一起理解，而不是把盒子当作任意通用充电器。但“曾公开过概念设计”和“今天拿到一套可复现产品资料”，仍是两件事。

历史报道：
https://runtimewire.com/article/heypcb-aura-ring-open-source-browser-design

## 戒圈缩小，为什么不能把所有东西一起缩放？

内径改变，会同时改变周向空间、部件相对位置和充电座的配合。芯片封装、采购到的电芯、连接点与板材厚度，并不会跟着CAD缩放命令一起变小。

用理想圆做一个纸面例子：内周长C＝πD。内径减少1毫米，内周长就减少约3.14毫米。这只是几何关系，不是Aura的尺寸测量，更没有证明少掉的空间会落在哪个部件上。

真正要检查的是一组相互约束的外形：目标内径、外径、戒宽，电池与柔性板的占位，线圈和光学窗口的位置，以及充电座接触或定位结构。若仍想保持外形尺寸，内部空间如何重新分配，也需要明确记录。

![指围变化必须连同部件占位与充电座配合一起考虑](../../assets/images/aura-ring-design-availability-fit-guide-fig-02.jpg)

电池尤其不能当成一块可以任意压缩的几何体。曲面电芯供应商Grepow的公开资料，将厚度、宽度、长度、内弧半径与电气参数分别列出，并要求提供设备内部空间或图纸做评估。这支持的工程做法是按供应商规格选择和确认电芯，而不是为了适应新戒圈自行挤压或重新弯折现有电芯。

这里引用供应商资料只是说明参数维度，不代表Grepow是Aura的供应商，也没有推荐某个型号或核实购买可得性。三维视图可以发现明显干涉，但不能单独证明电池安全、装配公差、充电表现或佩戴舒适度。

参数参考：
https://www.grepow.com/shaped-battery/curved-battery.html

## 如果想动手，第一份清单应该写什么？

Mycelium Protocol建议先做“资料清单”，暂缓把它变成购物车。下面三步是一般硬件项目的起步安排，本轮没有执行。

1. 取得能追溯版本的资料：可编辑PCB与机械文件、零件清单、装配说明、许可证和第三方归属信息。分别注明固件、应用与校准资料是否实际包含，缺少的就标成缺失。
2. 建立不通电的机械占位检查：固定目标尺寸，按真实部件外形检查电池、柔性板、线圈、窗口及充电座的位置。先识别需要向供应商确认的公差与弯曲条件，不把渲染图当作检验报告。
3. 再整理可采购的零件：逐项记录完整型号、封装、外形、电气条件、供应来源与替代限制。无法确认的关键件，作为阻塞项保留，不凭旧报道里的名称凑出一份BOM。

![先取得资料，再规划机械占位，最后整理可核验的采购清单](../../assets/images/aura-ring-design-availability-fit-guide-fig-03.jpg)

这份清单还需要把“板子能装进去”与“系统能工作”分开。无线连接、传感器驱动、功耗管理、充电和软件数据链路，都需要各自的证据。拥有光学或温度传感器，也不等于已经具备可信的健康测量能力。

含电芯的贴肤设备，在进入通电和佩戴阶段前还需要具备相应能力的工程人员复核。本文没有给出接线、充电参数或带电装配步骤，也不把纸面检查升级成安全结论。

## 从Aura能学到的工程顺序

这次核对的价值不是提供一条已经失效的“立刻复制”按钮路径，而是把准备顺序摆正：文件状态先于尺寸修改，真实部件外形先于缩放，系统验证先于可用性宣传。

如果官方以后恢复公开，可从同一入口重新检查版本与文件内容；如果暂时没有资料，先停在需求和占位设计层，不急着采购电池或下单定制板。这样仍然能学习智能戒指的结构约束，同时避免把未知细节补成事实。

## 常见问题

### 现在可以直接复制Aura Ring设计吗？

本次不能。官方专题不可用，戒指与充电盒页面均显示不再公开，旧介绍文章返回404。搜索摘要不能替代实际工程文件。

### 改小指围，原来的电池还能用吗？

目前无法判断。没有可核验设计包、目标尺寸和电芯规格，就不能给出能否容纳的结论；也不应通过改变现有电芯形状来强行适配。

### 有三维模型，就能照着制造吗？

不能仅凭模型下结论。还需匹配板材、部件、装配公差、电气设计与验证资料。本轮没有取得设计包或制作样机。

## 核对入口与范围

Aura项目：
https://heypcb.ai/ring

戒指设计原入口：
https://heypcb.ai/world/b/394eec42a145

充电盒设计原入口：
https://heypcb.ai/world/b/8a6829f2fefd

旧官方介绍原地址，目前404：
https://heypcb.ai/blog/design-your-own-oura-ring

本文依据2026年12月29日公开页面快照、注明日期的报道及供应商参数资料。没有取得设计压缩包、PCB/CAD/BOM或许可证原件；未登录编辑器、复制工程、调用AI设计功能、运行仿真或进行硬件实验。封面是既有电子原型主题示意照片，不是Aura实物；正文三图是原创静态分析图，不是项目装配图。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: As checked on December 29, 2026, Aura Ring's project and both public design listings are unavailable. Obtain verifiable source packages before resizing a ring or planning purchases.

The proposed workflow—copy a design, change the size, inspect it in 3D and source parts—now stops at source access. The public pages return unavailable notices rather than editable projects.

This article separates current access, historical reporting and our unimplemented planning suggestions. No CAD, PCB, BOM, firmware or project package was obtained. No editor login, fork, fabrication, powered prototype, charging, wearing or model experiment was performed.

## What is available today?

The Aura landing page says the project is no longer available. The ring listing, 394eec42a145, and charger listing, 8a6829f2fefd, both say the board is no longer published. The old official announcement returns HTTP 404, although its previous text remains in search results.

An HTTP-success response containing an unavailable notice is not a successful design download. No verifiable current official replacement was found in this review. That does not establish why access changed or whether it will return.

![Historical descriptions, current access and downloadable files are separate evidence](../../assets/images/aura-ring-design-availability-fit-guide-fig-01.jpg)

## What did earlier reporting describe?

RuntimeWire's December 20 report, updated December 21, described an independent HeyPCB ring-and-dock concept with board, mechanical and assembly material, labelled as unbuilt prototypes. This was not Oura publishing its own product files.

The report described MIT terms for original HeyPCB work and separate KiCad library terms. Those are historical reporting claims here: no package-level license or attribution files were obtained for independent verification.

The useful concept is to consider the ring and dock together. It does not establish a currently accessible, reproducible finished product.

Historical report: https://runtimewire.com/article/heypcb-aura-ring-open-source-browser-design

## Why shrinking a ring is not uniform scaling

Changing inner diameter changes circumferential space and the relationship between components and the dock. Purchased cells, chip packages, joints and board thickness do not shrink with a CAD scaling command.

For an ideal circle, C = pi D. A 1 mm reduction in diameter reduces circumference by approximately 3.14 mm. This is elementary geometry, not an Aura measurement or a conclusion about which component would lose space.

Treat target diameter, outer dimensions, band width, battery envelope, flexible board, coil, optical window and dock positioning as coupled constraints. Decide explicitly what remains fixed while the size changes.

![Ring dimensions, component envelopes and dock fit must be considered together](../../assets/images/aura-ring-design-availability-fit-guide-fig-02.jpg)

A curved cell is not an arbitrary deformable solid. Grepow's public curved-cell documentation separates dimensions, arc radius and electrical parameters, and requests internal-space information for evaluation. Use the selected manufacturer's specifications; do not force a cell into a new shape to make the geometry fit.

This reference does not establish that Grepow supplies Aura or recommend a particular available part. A 3D view can expose obvious interference without proving charging safety, assembly tolerance, comfort or performance.

Reference: https://www.grepow.com/shaped-battery/curved-battery.html

## Start with a document list, then a parts list

Mycelium Protocol proposes three planning stages; none was executed here.

1. Obtain versioned editable PCB and mechanical files, BOM, assembly instructions, license and attribution records. Record whether firmware, application and calibration material are actually included.
2. Plan an unpowered mechanical envelope review using real component dimensions. Identify tolerance and bend-condition questions for suppliers. Do not treat rendering as an inspection report.
3. Build a purchasing list only after the design is understood: exact parts, packages, physical and electrical requirements, sources and substitution constraints. Keep unresolved critical items visible instead of inventing a BOM from news coverage.

![Source verification precedes fit planning and procurement](../../assets/images/aura-ring-design-availability-fit-guide-fig-03.jpg)

Physical fit is also separate from system function. Connectivity, drivers, power management, charging and software need their own evidence. Including optical or temperature sensors does not establish validated health measurements.

A cell-powered skin-contact prototype requires appropriate engineering review before powered or wearable use. No wiring, charging settings or live assembly procedure is supplied here.

## A useful starting point despite unavailable files

The practical sequence is source verification, component-envelope planning and documented validation. If access returns, recheck the version and package contents. Until then, requirements and conceptual fit studies are more supportable than ordering custom boards or batteries from an incomplete description.

## FAQ

### Can I copy the public Aura design now?

Not through the checked entries. The project and boards are unavailable, and the old announcement returns 404. Search excerpts are not source files.

### Will the original battery fit a smaller size?

That cannot be determined without the design, target dimensions and actual cell specifications. Do not reshape a cell to resolve a packaging problem.

### Does a 3D model prove manufacturability?

No. Materials, component specifications, tolerances, electrical design and validation remain necessary. No package or physical prototype was examined here.

## Sources and scope

Project: https://heypcb.ai/ring

Ring listing: https://heypcb.ai/world/b/394eec42a145

Charger listing: https://heypcb.ai/world/b/8a6829f2fefd

Old announcement, currently 404: https://heypcb.ai/blog/design-your-own-oura-ring

This review uses dated public-page snapshots, historical reporting and supplier documentation. No project files, firmware or package-level licenses were acquired, no editor or AI design functions were used, and no simulation or hardware tests were run. The existing electronics-prototyping cover is illustrative, not an Aura photograph. Three original static diagrams explain our reasoning; they are not project assembly drawings.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
