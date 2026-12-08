# Boot, deployment and recovery — Steam Deck / x86 UEFI reference

## 1. Select external boot safely

A USB device cannot force arbitrary UEFI firmware to boot it. Prepare a spare removable test medium with a tested loader for the specific target OS. The standard x86-64 removable UEFI path is EFI/BOOT/BOOTX64.EFI on a FAT ESP. Preserve Secure Boot policy, the original loader and a separate known-good recovery medium. Do not overwrite an installed OS loader, flash BIOS or modify internal SSD partitions.

Steam Deck: shut down, connect the approved external media, hold Volume Down and press Power to enter Boot Manager; choose the positively identified external EFI device. A one-time choice is not a persistent boot preference. See https://help.steampowered.com/en/faqs/view/65B4-2AA3-5F37-4227 .

On UEFI Linux, efibootmgr -v is an optional read-only inspection if EFI variables are available. The first release does not write BootOrder/BootNext, run grub-install, or delete Windows/SteamOS entries. If persistent external-first boot is desired, use only the machine's documented firmware controls after the external boot is accepted, record its original order, select the identified external entry, verify warm and cold boots separately, restore the original order on failure. If not supported, retain the one-time menu.

## 2. Prepare a compatible target update

The 4 MiB capsule is **not a complete Linux disk**. It requires the target's matching x86 EFI/ELF runtime, DAICAT01 catalogue and CDC DLOG receipts (or the separately implemented DSDNEXT2 fixed-entry Dev adapter). The target OS/selector/compiler/weights are not included. Build and boot-test in that target project first.

For an existing compatible model-bearing test card:

    python3 tools/package_runtime.py --loader /path/to/BOOTX64.EFI --kernel /path/to/KERNEL.ELF --source-commit EXACT_40_HEX_COMMIT --out runtime.zip --profile avx2
    python3 -m deckbridge.host.ram_media enroll-card --card /path/to/mounted-test-card --out card-config
    python3 -m deckbridge.host.ram_media build --runtime-zip runtime.zip --config-root card-config --out candidate --allow-reboot

Enrollment writes a new identity marker on the specifically chosen compatible removable model card. Back up and verify the test card first. Candidate is a regular file. Inspect manifest.json and independently approve the exact image SHA-256 after target-specific QEMU/functional tests.

## 3. Stage, expose, verify

Pair CoreS3 locally, enable RAM boot, verify USB power/data and keep recovery media. Target must be safely idle at boot manager. Board BOOT -> ARM:

    python3 -m deckbridge.host.cli boot-status
    python3 -m deckbridge.host.cli boot-stage --candidate candidate --approve-sha256 EXACT_SHA256

Compare the hidden candidate digest. Only when the target is not reading media, tap EXPOSE; choose its USB entry in Boot Manager. MSC is read-only in RAM mode. Verify actual compatible native target reply:

    python3 -m deckbridge.host.cli boot-verify --candidate candidate --approve-sha256 EXACT_SHA256

A missing reply or mismatching build is not acceptance. Do not infer boot from USB enumeration.

## 4. Continuous updates

One authoritative enrolled development host and private journal:

    python3 -m deckbridge.host.release_loop adopt --state-dir "$HOME/hwb-journal" --candidate candidate --approve-sha256 EXACT_SHA256
    python3 -m deckbridge.host.release_loop deploy --state-dir "$HOME/hwb-journal" --candidate next-candidate --approve-sha256 NEXT_SHA256
    python3 -m deckbridge.host.release_loop status --state-dir "$HOME/hwb-journal"

Uncertain mutation: observe only; rollback only a responsive verified target to a previously approved exact digest.

    python3 -m deckbridge.host.release_loop reconcile --state-dir "$HOME/hwb-journal"
    python3 -m deckbridge.host.release_loop rollback --state-dir "$HOME/hwb-journal" --approve-sha256 PREVIOUS_SHA256

For MCP, privately set DECKBRIDGE_RELEASE_DIR, DECKBRIDGE_BOOT_DIR, DECKBRIDGE_BOOT_SHA256 and explicitly DECKBRIDGE_ENABLE_RELEASE_DEPLOY=1. No agent-provided approval override. STOP, connection loss, missing nonce or power loss: never blindly retry. Restore the known-good external medium, then re-enroll/recover explicitly. A hard hang cannot be reset through an idle-runtime nonce.

## 5. Board compatibility

CoreS3: https://docs.m5stack.com/en/core/CoreS3
ESP32-S3 TinyUSB CDC/HID/MSC: https://docs.espressif.com/projects/esp-usb/en/latest/esp32s3/usb_device.html

Generic S3 needs its own native USB, PSRAM, flash, power, local authorization and SD/camera BSP. Classic ESP32 and C3 are not interchangeable USB OTG targets.
