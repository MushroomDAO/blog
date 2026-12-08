# 启动、部署及恢复 — Steam Deck / x86 UEFI 参考

## 1. 如何修改 Boot

Boot Manager 选择启动介质不是刷 BIOS。准备独立备用 microSD 或 USB，使用针对目标 OS 已验收的加载器。x86-64 可移动 UEFI 标准入口为 FAT ESP 的 EFI/BOOT/BOOTX64.EFI。保留 Secure Boot 策略、原系统加载器和独立恢复盘，不覆盖内部系统 EFI，不改 SSD 分区或刷 BIOS。

Steam Deck 关机，接入已批准外部介质，按住音量减键并按电源，进入 Boot Manager，选择确认好的外部 EFI 设备。一次性选择不代表以后默认启动。官方恢复说明：https://help.steampowered.com/en/faqs/view/65B4-2AA3-5F37-4227 。

UEFI Linux 可用 efibootmgr -v 只读检查（环境须支持 EFI 变量）。本版不写 BootOrder/BootNext，不执行 grub-install。若要持久化默认外置启动，仅在设备官方支持的固件设置中记录原顺序、选择已验收外部入口，分别验证热重启和断电冷启动，失败即恢复顺序，不删除 Windows/SteamOS 项。不支持时继续一次性菜单。

## 2. 兼容目标更新包

4MiB capsule 不是完整 Linux 系统盘。目标需提供匹配的 x86 EFI/ELF、DAICAT01、CDC DLOG 回执（或另行实现 DSDNEXT2 固定入口 Dev 适配器）。目标 OS、选择器、编译器及模型不随本仓库发布。先在目标项目独立编译测试。

对已有兼容备用模型卡：

    python3 tools/package_runtime.py --loader /path/to/BOOTX64.EFI --kernel /path/to/KERNEL.ELF --source-commit EXACT_40_HEX_COMMIT --out runtime.zip --profile avx2
    python3 -m deckbridge.host.ram_media enroll-card --card /path/to/mounted-test-card --out card-config
    python3 -m deckbridge.host.ram_media build --runtime-zip runtime.zip --config-root card-config --out candidate --allow-reboot

enroll-card 仅在选定的兼容备用卡创建新身份标识；先备份、核对。输出普通文件。检查 manifest.json、真实目标编译/QEMU/功能测试及精确 SHA-256，批准后才部署。

## 3. 部署及验证

本地配对、启用 RAM boot、确认 USB/电源安全，目标在 Boot Manager 静止，板上 BOOT → ARM：

    python3 -m deckbridge.host.cli boot-status
    python3 -m deckbridge.host.cli boot-stage --candidate candidate --approve-sha256 EXACT_SHA256

校验隐藏候选摘要；只有目标不读盘时才 EXPOSE，目标选择 USB 启动项。RAM 模式 MSC 只读。验证真实兼容目标回执：

    python3 -m deckbridge.host.cli boot-verify --candidate candidate --approve-sha256 EXACT_SHA256

回执缺失、版本不符停止，不以 USB 枚举冒充启动成功。

## 4. 持续部署

一个可信开发主机及私有日志目录：

    python3 -m deckbridge.host.release_loop adopt --state-dir "$HOME/hwb-journal" --candidate candidate --approve-sha256 EXACT_SHA256
    python3 -m deckbridge.host.release_loop deploy --state-dir "$HOME/hwb-journal" --candidate next-candidate --approve-sha256 NEXT_SHA256
    python3 -m deckbridge.host.release_loop status --state-dir "$HOME/hwb-journal"

不确定时只读 reconcile；响应正常且上一版本精确批准才回滚：

    python3 -m deckbridge.host.release_loop reconcile --state-dir "$HOME/hwb-journal"
    python3 -m deckbridge.host.release_loop rollback --state-dir "$HOME/hwb-journal" --approve-sha256 PREVIOUS_SHA256

MCP 部署需本地配置 DECKBRIDGE_RELEASE_DIR、DECKBRIDGE_BOOT_DIR、DECKBRIDGE_BOOT_SHA256 和显式 DECKBRIDGE_ENABLE_RELEASE_DEPLOY=1。Agent 不能覆盖批准。STOP、断线、nonce 无效、断电时不盲目重试。保留已知良好外置恢复介质。PSRAM 断电丢失，硬死机不能用软件 nonce 重启恢复。

## 5. ESP32 支持

CoreS3 官方：https://docs.m5stack.com/zh_CN/core/CoreS3
ESP32-S3 USB OTG：https://docs.espressif.com/projects/esp-usb/en/latest/esp32s3/usb_device.html

普通 S3 需要独立 BSP、原生 USB、PSRAM、Flash、供电及本地授权按键；普通 ESP32/C3 不可直接刷 CoreS3 固件。
