# Continuous development architecture

Host AI → build and test the target project → local exact digest approval → pinned HTTPS → CoreS3 → USB → target.

The target's compatible runtime emits actual build-bound DLOG receipts and a one-use reboot nonce. The MCU stages a hidden immutable 4 MiB capsule; sparse pages are hashed as a full disk. Activation is bound to the current capsule, bridge boot and USB link. Observe a fresh target reply before advancing current/previous. An uncertain mutation leaves a pending durable INTENT; reconcile by observation, never blindly replay. Rollback requires a responsive runtime and an approved retained version.

The host SQLite lease coordinates processes of one trusted host; it is not distributed fencing. STOP is authoritative. PSRAM is volatile. The bridge does not control arbitrary BIOS/EFI settings or provide an independent hard-reset/power actuator.

The provided reference transport retains DAICAT01 catalogue and DSDNEXT2 experimental fixed-SD manifest plus native DLOG protocol. Build/boot-test compatible targets externally. The legacy prepare command explicitly refuses because the target compiler and QEMU fixtures are not bundled; use external tests, package_runtime and ram_media build. Physical READY, not an image build or USB enumeration, is the acceptance gate.

Linux roadmap: maintain a tested external loader and Valve hardware stack; add a restricted target agent, immutable app releases, health checks, rollback, Wi-Fi/SSH data transport and CoreS3 fallback observation. Generic ESP32-S3 needs board abstraction. Neither is completed in V0.1.
