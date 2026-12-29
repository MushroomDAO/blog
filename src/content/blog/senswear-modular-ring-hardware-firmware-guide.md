---
title: "SensWear：模块可以换，功能组合还要看固件"
titleEn: "SensWear: Modular Hardware Still Needs Firmware Choices"
description: "SensWear公开硬件、Zephyr固件和SDK，能读取动作数据并控制振动，但模块化不代表所有功能可同时启用。本文静态核对MIT许可、Altium工程、共享电源与固件能力标记，拆解拍照后振动需要补齐的手机应用逻辑，并给出从资料核对到功能配置的工程学习路径。"
descriptionEn: "A static SensWear review: open hardware, MIT notices, firmware module limits, capability metadata and a proposed camera-to-haptic feedback workflow."
wechatTitle: "SensWear：模块能换，固件要配"
wechatDigest: "从模块限制和能力标记出发，拆解拍照后振动还需补齐的应用逻辑。"
pubDate: "2026-12-29"
updatedDate: "2026-12-29"
category: "Tech-News"
tags: ["SensWear", "开源硬件", "智能戒指", "Zephyr", "蓝牙开发"]
heroImage: "../../assets/images/senswear-modular-ring-hardware-firmware-guide-banner.jpg"
lastPublishedAt: "2026-12-29T08:19:18Z"
---

> **一句话结论**：SensWear提供可复用的主板、子板、固件和数据接口；想实现“拍完照再震一下”，还需要选择兼容配置，并补齐相机应用与结果确认逻辑。

它适合用来理解可穿戴设备怎样把动作输入、传感器和反馈组合起来。戒指是一种外形，主板与子板才是平台的核心；复用到手环时，结构与佩戴方案仍需要另外设计。

本文截至2026年12月29日，静态核对官方仓库、构建说明、SDK文档和许可证。未安装或运行SDK、固件或应用，未扫描连接设备、烧录、采集数据或制作样机，未调用模型验证。下文的拍照闭环是本文提出的开发设计，不是已复现示例。

## 开源到了哪一层？

SensWear的硬件仓库提供V1R1主板、调试板和功能子板的Altium工程，以及库、原理图和制造输出。仓库明确把Altium源文件作为权威设计来源，PDF、BOM、贴片与制板输出属于特定版本生成的产物，修改源文件后需要重新核对。

这比只有一张装配图更方便追溯，但不能把“文件存在”直接写成“已经适合下单生产”。没有Altium时可以先读公开PDF；需要编辑原始工程时，还要考虑兼容工具。硬件开源许可也不会附送EDA软件许可或实体套件。

本次直接读取了硬件、固件和Python SDK根目录的MIT许可证：它们允许使用、修改和分发，包括商业用途，同时要求保留版权与许可声明。依赖及第三方材料仍应按各自条款核对，不能只看组织首页一句MIT就结束检查。

OSHWA的FI000005条目也列出硬件、软件和文档采用MIT。这个条目用于确认开源硬件登记信息，不代表本文做过电气、佩戴或医疗用途验证。

## “换模块”有哪些现成边界？

主板承担运动感知、蓝牙、供电等基础能力，子板再提供PPG、触摸、温度与振动等功能。模块化让板级职责更清楚，也使同一套平台有机会适配不同外形。

关键限制藏在固件BUILD.md中：触摸、振动和PPG这几类器件依赖同一条可调子板电源轨，当前构建规则限制同时启用的相关器件，并通过Kconfig选择对应服务。温度采用独立的shield选择，可以与PPG共存。

因此，不能把“有四种子板”理解成“当前固件可以把它们全部同时打开”。也不要把可更换模块自动理解成支持带电热插拔。本文没有验证连接器或电源切换行为。

![主板、功能子板与固件配置共同决定实际可用能力](../../assets/images/senswear-modular-ring-hardware-firmware-guide-fig-01.jpg)

对于原素材的拍照需求，这个限制会影响交互选择：主板动作事件与振动配置可以作为应用设计的起点；若坚持触摸触发并在同一设备上振动，就不能略过当前固件组合约束。这里给出的是规划方向，没有证明某个终端组合已经正常工作。

## 手机显示“支持”，就证明模块接好了吗？

SDK 0.4.0提供固件版本与构建能力信息。官方说明反复强调，这些标记描述编译进去的shield和服务，并不是物理连接检测，也不是传感器初始化或健康检查。

Python客户端即使暴露了某个模块属性，实际GATT操作仍可能因为固件不含服务或硬件不可用而失败。移动应用则根据能力信息开放相应页面；元数据缺失或读取失败时会禁用相关功能，断线后重新读取。

这对可扩展工具很有启发：模块目录、已编译能力、实际通信结果和有效数据，是不同层次的信息。应用应记录自己究竟知道哪一层，避免把界面上的一张卡片当作硬件验证结果。

![模块目录、固件声明与实际数据证据应分别记录](../../assets/images/senswear-modular-ring-hardware-firmware-guide-fig-02.jpg)

采集数据也有类似细节：订阅回调不一定已经启动采样，部分流需要另行启用。设备时间戳、主机接收时间和单位应按文档保留。这里没有进行采样率、同步误差或丢包测试。

## “拍照后震一下”，还差哪一段？

本轮核对到动作数据订阅、LED和振动控制接口，以及移动应用的传感器与反馈页面；没有核验到完整的“相机确认拍照成功后再反馈”现成示例。官方创意列表也把许多应用标成需要开发App，而不是已经交付的产品功能。

可以把它规划成四步：收到一个动作事件；手机应用发起相机操作；相机应用按约定返回成功或失败；成功后向振动模块提交一次反馈。这里的照片来自手机，不能把平台的动作输入说成戒指自带摄像头。

Mycelium Protocol建议，开发时先明确“成功”指曝光完成、照片写入文件，还是相册保存成功，然后只在对应回执到达后触发成功反馈。权限拒绝、拍照失败和蓝牙断线应有各自状态；连续手势也需要去重，避免重复拍摄。这些都是待实现的应用逻辑，本文没有调用相机或实际控制执行器。

![动作、相机结果与振动命令组成待开发的反馈闭环](../../assets/images/senswear-modular-ring-hardware-firmware-guide-fig-03.jpg)

振动端也有自己的节奏。Python SDK文档规定一次只接受一个正在播放的实时振动模式，忙时的新请求可能被拒绝。写入命令的响应不能代替照片保存证据，振动强度参数也不是校准后的物理力。应用需要处理这些不同阶段的结果。

## 想从哪里开始看资料？

先从硬件README确认主板与所需子板，再用固件构建说明核对可同时存在的服务，最后选择对应SDK。Python适合理解数据对象；手机路线还涉及原生蓝牙环境，官方移动应用要求Expo开发构建，不能直接把Expo Go当成完整运行环境。

对准备采购或修改结构的人，先固定硬件、固件和SDK版本，整理需要的模块、外壳和电池规格。复用主板做手环，是平台层面的可扩展性，不代表原戒指外壳、电池曲率与佩戴结构都能直接照搬。

本文建议的第一份交付物是一张配置表：选什么输入、需要什么输出、哪份固件包含服务、应用还缺哪段逻辑、失败时如何提示。把这些写清楚，再决定是否制作或采购，能减少“模块买齐了才发现组合不支持”的返工。

原始PPG数据、温度和运动数据也应保留各自含义。项目定位研究与原型平台，SDK并不直接交付经过验证的心率、血氧或睡眠结论；这篇文章同样没有进行相关效果评估。

## 常见问题

### 触摸、振动和PPG能在同一固件里随意组合吗？

当前构建规则对共用子板电源轨的相关器件与服务有约束。温度与PPG是文档给出的共存配置之一，应以对应版本说明为准。

### 支持商业用途，是否代表实体硬件和工具都免费？

MIT允许相应使用与分发，但仍需保留声明。实体硬件、EDA工具及第三方依赖是另外的事项，本轮没有核对报价或完成制造验证。

### 能直接拿来“拍完照再震一下”吗？

已经有动作输入与振动控制接口，但本轮没有核验完整拍照闭环示例。还需开发相机权限、结果确认、去重与反馈逻辑，并选择兼容模块配置。

## 一手资料与版本

硬件与源工程：
https://github.com/Sens-Wear/hardware

固件构建规则：
https://github.com/Sens-Wear/firmware/blob/893e43cde79a5a9133b8173e5523687470f19613/BUILD.md

Python SDK：
https://github.com/Sens-Wear/python-sdk/tree/fa77328320926e12e99463965b96cd5b8cdfa4a4

移动应用：
https://github.com/Sens-Wear/mobile-app/tree/d92a2da4bab500bcf82c334fc0610dbb765d8671

官方SDK与功能边界：
https://sens-wear.com/smart-ring-sdk/

官方创意可实现性说明：
https://sens-wear.com/smart-ring-ideas/

OSHWA登记：
https://certification.oshwa.org/fi000005.html

硬件固定于030ee0325b793be5cffb2b210a33a075e362ae47；其余关键版本见以上链接。仅静态核对文档、许可证和仓库树元数据，没有下载完整制板工程、固件二进制或模型，没有运行构建、测试、SDK、演示App或硬件。封面采用官网产品渲染图，并非本轮实拍；正文三图为原创静态工程示意。

封面原图：
https://sens-wear.com/wp-content/themes/senswear-xtra/assets/pose-4.webp

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: SensWear exposes reusable boards, firmware and data interfaces. A camera-success-to-vibration workflow still needs a compatible configuration and application logic.

The platform separates a flexible hub from sensing and feedback boards. Rings and wristbands are possible forms, while enclosure and wearing arrangements remain design work.

This review checks pinned public documentation, licenses and repository metadata as of December 29, 2026. No SDK, firmware, app or model was installed or run. No device was scanned, connected, flashed or tested. The camera feedback workflow below is our unimplemented proposal.

## What is open?

The V1R1 hardware repository contains Altium sources, component libraries and generated review and manufacturing resources. Its README identifies the editable sources as authoritative; generated PDFs, BOM and fabrication outputs belong to specific revisions and require review after changes.

Public PDFs offer a reading path without first editing the original engineering project. Source availability does not establish manufacturing readiness or provide an EDA tool license or physical kit.

Root MIT notices were read in the hardware, firmware and Python SDK repositories. They permit relevant use and distribution, including commercial use, with copyright and permission notices retained. Dependencies and other materials require their own checks. OSHWA entry FI000005 also lists MIT for hardware, software and documentation; that is not an electrical or medical validation performed by this review.

## Modularity includes firmware choices

The hub supplies core motion, Bluetooth and power functions. Daughter boards add optical sensing, touch, temperature or haptics.

Firmware BUILD.md documents a shared daughter power rail and service-selection constraints for haptic, PPG and touch devices. Temperature has an independent shield selection and can coexist with PPG. Available board types therefore do not establish that every feature can run together. Hot-plug behavior was not verified.

![Hub, daughter boards and firmware configuration determine usable features](../../assets/images/senswear-modular-ring-hardware-firmware-guide-fig-01.jpg)

Main-board motion plus a haptic configuration is a possible starting point for our proposed interaction. Touch-triggered vibration on the same device must account for the present configuration constraints. Neither arrangement was physically validated here.

## Capabilities describe a build, not attached hardware

SDK 0.4.0 exposes firmware identity and compiled capabilities. Documentation states that these flags do not detect physical attachment, prove successful initialization or establish sensor health.

Python module properties can exist while a GATT operation fails because the connected firmware omits a service or hardware is unavailable. The mobile app gates feature pages using metadata, disables unavailable features and refreshes capability information across connections.

![Module catalogs, firmware capabilities and actual data are different evidence](../../assets/images/senswear-modular-ring-hardware-firmware-guide-fig-02.jpg)

This separation is useful for any extensible application: record whether a feature is listed, compiled, reachable or delivering meaningful data. Subscribing also need not enable sampling. Preserve documented units and device and host timestamps. No streaming, synchronization or packet-loss measurement was performed.

## Design the photo-result feedback loop explicitly

Reviewed materials provide motion subscriptions, LED and haptic control, plus mobile sensor and feedback screens. A complete camera-success-to-haptic example was not verified. The official ideas page distinguishes existing demonstrations from ideas that still need application development.

Our proposed flow receives one motion event, asks a phone application to capture a photo, receives its agreed result, then requests a vibration on success. This uses the phone camera; it does not establish a camera module in the ring.

Mycelium Protocol recommends defining whether success means exposure, file creation or gallery save. Permission rejection, camera failure, disconnection and duplicate gestures need explicit handling. These are application-design requirements, not implemented behavior in this review.

![Motion, camera outcome and a haptic request form a proposed application loop](../../assets/images/senswear-modular-ring-hardware-firmware-guide-fig-03.jpg)

The haptic SDK documentation accepts one active real-time pattern and describes rejection while busy. A command response is separate from photo-save evidence or physical feedback verification. Intensity is an actuator command, not a calibrated force.

## A source-first learning path

Identify the required boards, check the firmware combination, then select an SDK. Python is a route for understanding data objects. The mobile app needs native BLE support and an Expo development build rather than Expo Go.

Before procurement or enclosure changes, pin hardware, firmware and SDK revisions. Reusing the platform for a wristband does not establish that ring enclosure geometry and cell curvature transfer unchanged.

Start with a configuration table: input, output, firmware support, missing app logic and failure behavior. This is a proposed planning artifact, not a shopping list or manufacturing result.

Raw optical, temperature and motion data retain their own meanings. The platform is for research and prototyping; raw PPG does not itself supply validated heart-rate, oxygen or sleep conclusions. No such evaluation was performed here.

## FAQ

### Can touch, haptics and PPG be freely combined?

Current firmware constrains relevant devices on the shared daughter rail and selects their services accordingly. Temperature with PPG is one documented coexistence case.

### Does commercial permission make the whole build free?

MIT permission requires retaining notices. Physical hardware, EDA tools and dependency terms remain separate. No quotation or manufacturing validation was performed.

### Is photo capture followed by vibration turnkey?

Motion and haptic interfaces are documented, but a complete photo-result workflow was not verified. Compatible configuration, camera permissions, result handling and duplicate suppression still need application work.

## Primary sources

Hardware: https://github.com/Sens-Wear/hardware

Firmware: https://github.com/Sens-Wear/firmware/blob/893e43cde79a5a9133b8173e5523687470f19613/BUILD.md

Python SDK: https://github.com/Sens-Wear/python-sdk/tree/fa77328320926e12e99463965b96cd5b8cdfa4a4

Mobile app: https://github.com/Sens-Wear/mobile-app/tree/d92a2da4bab500bcf82c334fc0610dbb765d8671

Official guides: https://sens-wear.com/smart-ring-sdk/

Ideas and limits: https://sens-wear.com/smart-ring-ideas/

OSHWA: https://certification.oshwa.org/fi000005.html

Hardware pin: 030ee0325b793be5cffb2b210a33a075e362ae47. Other key revisions appear in the links above. No complete fabrication project, firmware binary or model was downloaded, and no build, test, SDK, demo app or hardware operation was run. The cover adopts an official product render, not our photograph; three original diagrams are static explanations.

Cover source: https://sens-wear.com/wp-content/themes/senswear-xtra/assets/pose-4.webp

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
