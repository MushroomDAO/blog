# HardwareBridge AI — AI 硬件自动开发与部署桥

[English](README.md) · [启动与恢复](docs/BOOT.zh-CN.md) · [架构](docs/ARCHITECTURE.zh-CN.md)

让 Codex、Claude Code 等 AI Agent 在电脑上持续开发、编译、测试并控制自有真实设备。CoreS3 负责 Wi-Fi、USB HID/CDC/MSC 与物理控制，而不是在 MCU 上运行大模型。

## V0.1 首发范围

CoreS3 Arduino 固件、局域网 HTTPS、独立配对、证书固定、物理 ARM/STOP、可选摄像头、有限键盘导航、CDC 回执、可选 4MiB 只读 RAM capsule。保留主机 MCP、持久部署日志、设备租约、摘要校验、响应正常时的回滚与不确定状态只读核对。

现有 capsule 面向兼容 x86 UEFI/ELF 运行时，不是任意 OS 或 Linux 镜像；目标 OS、选择器、构建环境、模型及原实机日志不随本仓库发布。本源码预览需独立构建验收。Linux 通用部署代理、普通 S3 板级移植及硬死机自动恢复仍待完成。

## CoreS3 使用

1. 初次刷写前与目标设备断开，确认是自己的 CoreS3，备份固件设置并核对供电。
2. 安装 Arduino CLI 1.6.0、Arduino ESP32 3.2.1、M5CoreS3 1.0.0、M5Unified 0.3.1、M5GFX 0.3.1。
3. 在仓库之外生成独立私密凭据：

       python3 tools/provision_cores3.py --out "$HOME/hwb-local" --ram-boot

4. 编译自己的私有 sketch：

       arduino-cli compile --fqbn esp32:esp32:m5stack_cores3:USBMode=default,CDCOnBoot=default,PSRAM=enabled "$HOME/hwb-local/DeckBridge"

   核对 Quad PSRAM 实际分配与板卡选项。按照[官方 CoreS3 说明](https://docs.m5stack.com/zh_CN/core/CoreS3)进入下载模式，确认串口后上传。不要发布生成的密钥、token、头文件或包含凭据的固件。默认关闭自动启动授权；恢复模式可选 --skip-camera。
5. 板上 SETUP 选择自己的 Wi-Fi 并输入密码连接；读取屏幕 IP。密码保存在设备，不进入 Git。
6. 主机配置：

       python3 -m venv .venv
       source .venv/bin/activate
       pip install -r deckbridge/requirements-host.txt
       export DECKBRIDGE_URL=https://YOUR_BOARD_IP
       export DECKBRIDGE_PAIRING_DIR="$HOME/hwb-local/pairing"
       python3 -m deckbridge.host.cli status

7. 注册 MCP（在仓库目录执行）：

       codex mcp add hardwarebridge -- "$(pwd)/.venv/bin/python" -m deckbridge.host.mcp_server
       claude mcp add --scope local --transport stdio hardwarebridge -- "$(pwd)/.venv/bin/python" -m deckbridge.host.mcp_server

   通过本地私密配置向 MCP 进程传递前述两个变量。仅操作受权设备，物理 ARM/STOP 和本地批准的精确摘要不能被 Agent 绕过。

## ESP32 支持

CoreS3 是 ESP32-S3、8MB PSRAM、16MB Flash 加上触摸、摄像头、SD 和电源管理。普通 S3 可复用协议与 TinyUSB/TLS，但需要自己的 BSP、USB 供电、授权按键和 PSRAM 配置。普通 ESP32 无原生 USB-OTG，C3 的 Serial/JTAG 不等于 HID/MSC OTG。先发布 CoreS3 版，不直接刷其他型号。

## 测试与许可

    python3 -m unittest discover -s deckbridge/tests -p 'test_*.py' -v
    bash tools/test_firmware_units.sh

需 Python 3.11+、mtools、dosfstools、binutils、C++ 和 OpenSSL。主机 fixture 不等于实机验收。MIT，保留 THIRD_PARTY.md 原始许可。本项目独立于上述厂商。
