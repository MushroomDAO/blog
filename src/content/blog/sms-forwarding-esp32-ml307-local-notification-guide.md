---
title: "sms_forwarding：用小硬件接短信，WiFi负责送达"
titleEn: "SMS Forwarding: ESP32-C3, ML307 and Delivery Boundaries"
description: "sms_forwarding用ESP32-C3和ML307接收手机卡短信，再通过WiFi发送到邮件或推送平台。核对MIT许可、ESP-IDF主线、硬件与服务成本，以及设备端eSIM管理和电脑端lpac下载的分工；结合九个主机解码样本，说明实际验证范围和首次烧录、旧设备升级、管理入口与通知送达的边界。"
descriptionEn: "Review sms_forwarding: ESP32-C3 and ML307 hardware, WiFi delivery, eSIM and PC responsibilities, update paths, and nine scoped host-side PDU decoding checks."
wechatTitle: "短信转发器：接收、推送与eSIM各有分工"
wechatDigest: "小硬件接收手机卡短信，经WiFi推送；看清成本、eSIM和升级分工。"
pubDate: "2026-12-02"
updatedDate: "2026-12-02"
category: "Tech-News"
tags: ["开源硬件", "ESP32", "短信转发", "eSIM", "物联网"]
heroImage: "../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-banner.jpg"
lastPublishedAt: "2026-12-02T01:29:04Z"
---

> **一句话结论**：sms_forwarding把一张手机卡留在ESP32-C3与ML307组成的小设备里，用WiFi把收到的短信送往邮件或推送平台。适合减少备用手机的挂机负担，但它仍需要供电、信号、网络与自己的接收通道，eSIM下载也有电脑端分工。

## 这套小硬件替代了什么？

项目由chenxuuu维护，仓库采用MIT许可。当前主线是idf目录下的ESP-IDF实现，code目录保留Arduino历史版本；不能把旧教程中的编译依赖直接套到主线。本篇固定核对2026年12月2日提交de84cd719bc58c0261647113f050c1507badfbf4。

基本链路是手机卡收到短信，ML307模组通过串口交给ESP32-C3，后者解码、按配置处理，再经WiFi发送通知。它把接收号码与日常使用的手机分开，手机不必一直插着这张卡，也不必长期运行短信转发App。

仓库：https://github.com/chenxuuu/sms_forwarding
固定源码：https://github.com/chenxuuu/sms_forwarding/tree/de84cd719bc58c0261647113f050c1507badfbf4

作者给出的DIY物料参考约27.8元，包含开发板、模组及天线。这不是我们的采购实测，也不包含手机卡套餐、长期供电和推送服务可能产生的费用。不同模组、运营商、漫游地区与供电条件，都可能改变可用性。

![小M把手机卡收到的短信从小硬件转交到WiFi通知通道](../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-fig-01.png)

## “不需要服务器”，是不是完全不依赖云？

不需要自建中转服务器或公网IP，是它对个人用户很实际的优点：设备主动连接配置好的邮件服务器或推送服务，无需先架一个公网接收入口。但内容仍会交给这些接收服务；选择Telegram、飞书、钉钉或其他平台，就要考虑各平台的账号、接口和网络条件。

源码中推送支持HTTP请求和多种平台模板。HTTP成功响应与平台业务成功是两层结果，固件会检查部分平台的响应体；重试主要针对网络错误、5xx和429，避免对已经得到2xx的请求重复发送。它是有针对性的重试策略，不是保证每条消息恰好送达一次的消息系统。

Mycelium Protocol的判断是：选型时先画清三段路径——运营商到模组、模组到设备、设备到通知服务。后台能打开，只证明管理页可访问；SIM驻网、短信解析和通知送达仍要分别验证。尤其不要把“WiFi正常”当成“4G一定能收短信”。

## eSIM为什么还要一台电脑？

项目支持通过插入的eUICC卡读取EID、列出配置并切换或删除。这里的eSIM能力不是让普通实体SIM凭空变成eUICC，也不是让一块模组同时维持多张卡待机。

| 操作 | 主要执行位置 | 需要准备什么 |
|---|---|---|
| 接收短信、网页管理 | ESP32-C3与ML307 | 支持的卡、供电、信号与WiFi |
| 读取EID、查看及切换配置 | 设备通过模组访问卡 | eUICC卡及可用配置 |
| 解析运营商二维码 | 浏览器本地 | 有效二维码或激活码 |
| 下载并安装新配置 | 电脑端lpac，经桥接访问卡 | 电脑、lpac、设备连接和运营商服务 |

仓库的tools/esim_bridge.py将lpac的APDU请求转成对设备的请求；SGP.22下载、证书与安装包处理主要交给电脑。这个边界比“一键在小板上写入所有运营商eSIM”更准确。配置能否下载，还取决于激活码、运营商限制和外部工具兼容性。

![小M把设备上的卡管理与电脑上的新配置下载分开安排](../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-fig-02.png)

## 上手时，哪些选择会影响现有数据？

新设备可以按主线文档烧录合并固件，再完成配网与通知通道测试；已有配置的设备应特别区分合并固件和OTA包。项目明确提醒：整包写入会覆盖NVS区域，旧设备应使用对应的分段烧录方式或网页OTA，不能把“更新固件”当作所有文件都可互换。

网页管理和电脑桥接使用账号密码认证；源码中的桥接默认是HTTP加Basic认证。首次部署要修改默认账号信息，并把管理入口留在自己控制的网络内。无需公网IP本来就是这里的便利，不必为了远程查看而直接把设备管理端口暴露出去。

作者明确限制多卡并行、通话、拨号和通用自动化接口的方向。现有的网页内部接口、管理员短信命令和定时任务，不能据此包装成一个已经承诺长期兼容的Agent控制API。它最适合承担窄职责：收短信、按配置转发和有限的设备维护。

## 我们实际验证到了哪一层？

这次没有连接ESP32、ML307、SIM或eSIM卡，也没有发送短信、访问运营商账号或进行真实推送。我们把固定版本的完整pdu.c和原始头文件在Mac上编译为主机动态库，唯一外部辅助函数util_hex_val从原文件原样提取；使用独立构造的SMS-DELIVER样本调用公开解码函数。

九个样本检查通过：GSM7英文、UCS2中文、8位和16位长短信参考号头部，以及空输入、非法十六进制、错误消息类型、截断UCS2和不应视作文本的8位数据。正常样本的号码、时间、文字及分段头字段也做了核对。

这只验证了这些样本上的解码行为，未验证长短信拼接器、无线接收、固件完整构建、真实平台响应或长期稳定性。README中的“几秒到达”和低成本描述，仍应视为作者提供的使用定位，不能写成本次硬件实测。

![小M把桌面解码检查与需要真机的信号接收和通知送达分开核验](../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-fig-03.png)

## 常见问题

### 能不用备用手机接收自己的卡短信吗？

这是项目的主要用途，但仍要保留手机卡、兼容模组、供电和网络，不能仅安装一段软件就替代硬件。

### 支持eSIM就能在板上完成新配置下载吗？

不能这样理解。设备负责卡侧管理和APDU桥接，新配置下载由电脑上的lpac与运营商服务完成。

### 本篇验证了真实收短信和推送速度吗？

没有。本次是固定源码的九个主机解码样本检查，未连接无线硬件、未发送短信，也没有做送达速度测试。

eSIM导入文档：https://github.com/chenxuuu/sms_forwarding/blob/de84cd719bc58c0261647113f050c1507badfbf4/idf/docs/esim-import.md

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: sms_forwarding keeps a SIM in a small ESP32-C3 and ML307 device and forwards incoming messages over WiFi. It can reduce dependence on an always-on spare phone, but power, cellular reception and notification services remain separate dependencies. New eSIM profile downloads also involve a computer.

## What does the hardware replace?

Maintained by chenxuuu under MIT, the project now uses the ESP-IDF implementation in idf as its main line; code contains the historical Arduino version. This review pins revision de84cd719bc58c0261647113f050c1507badfbf4, checked on December 2, 2026.

A cellular module receives the message and passes it over a serial connection to the ESP32-C3. The controller decodes and processes it, then sends a notification over WiFi. The SIM can therefore remain in this device rather than in the phone you carry every day.

Repository: https://github.com/chenxuuu/sms_forwarding
Pinned source: https://github.com/chenxuuu/sms_forwarding/tree/de84cd719bc58c0261647113f050c1507badfbf4

The author’s roughly RMB 27.8 DIY parts estimate is a reference, not our purchase result. It excludes the SIM plan, power and any notification-service charges. Module variants, carrier support, roaming and power quality still require checks in the intended location.

![Little M passes an incoming SIM message from hardware to WiFi notification channels](../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-fig-01.png)

## Does serverless mean there are no external services?

No self-hosted relay or public inbound IP is needed for ordinary forwarding: the device makes outbound connections to configured mail or notification services. Those recipients still receive the content. A platform integration retains its account, API and connectivity requirements.

The push implementation separates HTTP delivery status from some platforms’ business-level responses. Retries target network errors, 5xx and 429; it avoids retrying a 2xx response even when the business result fails. This is a bounded retry policy, not an exactly-once delivery guarantee.

Mycelium Protocol would evaluate three links separately: carrier to modem, modem to controller and controller to notification service. A working management page does not establish that the SIM is registered or that a message has arrived at its destination.

## Why is a computer still involved in eSIM?

An inserted eUICC card provides the profile storage and management capability. An ordinary SIM is not turned into an eUICC by installing the firmware, and storing several profiles does not establish simultaneous multi-SIM standby.

| Operation | Main execution location | Dependency |
|---|---|---|
| Receive and forward messages | ESP32-C3 and ML307 | Card, signal, power and WiFi |
| Read EID or switch profiles | Device accesses the card through the modem | Compatible eUICC and profiles |
| Decode an activation QR code | Local browser | Valid code or activation string |
| Download a new profile | PC lpac through the APDU bridge | Computer, device and carrier service |

The tools/esim_bridge.py script carries lpac APDU requests to the device. The computer handles the heavier SGP.22 download and installation-package workflow. Activation-code validity, carrier restrictions and tool compatibility still matter.

![Little M separates device-side profile management from PC-side profile downloading](../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-fig-02.png)

## Which setup choices affect existing data?

Distinguish a merged first-flash image from an OTA image. The project warns that writing the merged package over an existing installation can erase NVS configuration. Follow the documented segmented update or web OTA path for configured devices; firmware files are not interchangeable just because they have a bin extension.

Management and the PC bridge use credentials; the bridge defaults to HTTP with Basic authentication. Change default credentials and keep management within a network you control. The lack of a public inbound-IP requirement is useful precisely because normal forwarding does not require exposing the management port.

The maintainer limits the project’s direction: no parallel multi-card control, calling, dialing or general automation API. Existing browser endpoints, administrator SMS commands and scheduled actions do not establish a supported general-purpose Agent interface.

## What did we actually verify?

We did not connect an ESP32, modem, SIM or eUICC; no SMS was sent and no notification account was used. We compiled the complete pinned pdu.c and original headers into a host library on a Mac, with its sole external helper copied verbatim from the original util source. Independent synthetic SMS-DELIVER fixtures exercised the public decoder.

Nine cases passed: GSM7 English, UCS2 Chinese, 8-bit and 16-bit concatenation headers, empty input, invalid hex, a wrong message type, truncated UCS2 and binary 8-bit data that should not be treated as text. Valid fixtures also checked sender, timestamp, text and concatenation-header fields.

This does not exercise the multipart assembler, cellular reception, a complete firmware build, actual notification services or long-term reliability. The author’s quick-delivery positioning is not a hardware speed result from this review.

![Little M separates host decoding checks from hardware reception and service delivery checks](../../assets/images/sms-forwarding-esp32-ml307-local-notification-guide-fig-03.png)

## FAQ

### Can it receive messages without a spare phone?

That is its intended role, with the SIM, compatible modem, power and network still required. Installing software alone does not replace the hardware.

### Can the board download every new eSIM profile itself?

No. The documented split uses device-side card access and a computer running lpac for the download workflow, subject to carrier requirements.

### Did we test real reception or delivery latency?

No. Our nine host-side decoding fixtures did not use a radio, SIM or push service, and establish no delivery-speed result.

Import documentation: https://github.com/chenxuuu/sms_forwarding/blob/de84cd719bc58c0261647113f050c1507badfbf4/idf/docs/esim-import.md

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
