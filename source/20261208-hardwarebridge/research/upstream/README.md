# HardwareBridge AI

**Open-source AI-agent hardware-in-the-loop development, testing and deployment via ESP32-S3.**

[中文](README.zh-CN.md) · [Boot guide](docs/BOOT.md) · [Architecture](docs/ARCHITECTURE.md) · [Security](SECURITY.md)

Run Codex CLI, Claude Code or another MCP client on a development computer; a M5Stack CoreS3 provides the physical hardware connection. The MCU does not run the LLM.

```mermaid
flowchart LR
 A["Codex / Claude Code / MCP"] --> H["Build, test, approve, journal"]
 H -->|"Pinned HTTPS / Wi-Fi"| B["CoreS3 / ESP32-S3"]
 B -->|"USB HID / CDC / read-only MSC"| T["Owned hardware target"]
 T -->|"Fresh build and session receipt"| B
 B --> H
```

## V0.1 source preview

- CoreS3 Arduino firmware: local Wi-Fi setup, opt-in camera, physical-armed bounded USB navigation, CDC, optional volatile 4 MiB read-only boot capsule.
- Host: pinned certificate, per-board token, CLI, stdio MCP, UART receive-only option, SQLite operation lease and durable release journal.
- Deployment: stage an approved capsule, validate its digest, activate with a fresh target nonce, observe new build/USB session, reconcile an uncertain outcome, or rollback a responsive target.
- Existing target protocol is a reference x86 UEFI/ELF runtime, **not arbitrary firmware or Linux**. Target OS, selector, build environment and weights are not bundled. The generic Linux deployment agent and generic ESP32-S3 BSP remain future work.
- This source preview must be built and tested independently. Original lab receipts are not redistributed; no claim that the exported revision has passed physical tests.

## CoreS3 setup

Use an owned board; disconnect from the target for initial flashing, back up firmware/settings and check power/data wiring. Install Arduino CLI 1.6.0, Arduino ESP32 3.2.1, M5CoreS3 1.0.0, M5Unified 0.3.1 and M5GFX 0.3.1.

Generate per-device private credentials outside the source tree:

    python3 tools/provision_cores3.py --out "$HOME/hwb-local" --ram-boot

Compile the private sketch:

    arduino-cli compile --fqbn esp32:esp32:m5stack_cores3:USBMode=default,CDCOnBoot=default,PSRAM=enabled "$HOME/hwb-local/DeckBridge"

Verify the board/core options and actual 8 MB Quad PSRAM allocation. Use --skip-camera for a recovery-only private build. Automatic digest enrollment is off by default. Confirm the board's serial port and official download mode before uploading; see [CoreS3 documentation](https://docs.m5stack.com/en/core/CoreS3). Never publish the private header, keys, tokens or compiled credential-bearing firmware.

Tap SETUP, select your own Wi-Fi, enter the password locally and JOIN. Read the board IP. Then:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r deckbridge/requirements-host.txt
    export DECKBRIDGE_URL=https://YOUR_BOARD_IP
    export DECKBRIDGE_PAIRING_DIR="$HOME/hwb-local/pairing"
    python3 -m deckbridge.host.cli status

Verify the device identity out of band; do not expose the board to the Internet.

## MCP

From the repository directory:

    codex mcp add hardwarebridge -- "$(pwd)/.venv/bin/python" -m deckbridge.host.mcp_server
    claude mcp add --scope local --transport stdio hardwarebridge -- "$(pwd)/.venv/bin/python" -m deckbridge.host.mcp_server

Pass the two local environment variables through the client's private MCP configuration. Tools are bounded; no unrestricted remote shell. Physical ARM/STOP and exact locally approved release digest remain authoritative. See [boot and deployment guide](docs/BOOT.md).

## Board support

CoreS3 is the first reference board. ESP32-S3 native USB OTG, 8 MB PSRAM class, flash layout, local ARM/STOP, VBUS, storage and optional camera need board-specific validation. Classic ESP32 lacks native USB OTG; ESP32-C3 Serial/JTAG is not equivalent. Do not flash this firmware onto another board unchanged.

## Testing

Linux: Python 3.11+, mtools, dosfstools, binutils, C++ compiler, OpenSSL.

    python3 -m unittest discover -s deckbridge/tests -p 'test_*.py' -v
    bash tools/test_firmware_units.sh

These host tests and fixtures do not flash hardware. Read CI results for the exact revision. Missing FAT tools cause explicit skips.

MIT: see LICENSE and THIRD_PARTY.md. Independent project; not affiliated with M5Stack, Espressif, Valve, OpenAI or Anthropic.
