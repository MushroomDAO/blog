# Pinned static documentation excerpts

See source-evidence.json for per-repository commit pins. No builds, tests, imports, SDK or device actions were executed.

## firmware/BUILD.md

```text
138: - `Kconfig.defconfig` — `default`s the Kconfig symbols the shield needs (only
139:   while its `SHIELD_*` symbol is set).
140: - `senswear_<name>.overlay` — devicetree nodes for the daughter device on the
141:   shared `&sys_i2c_peripheral` bus.
142: - `drivers/shield_drivers.cmake` — the shield's driver source(s).
143: 
144: Selecting a shield also drives the `SENSWEAR_DAUGHTER_BOARD` choice in `Kconfig`
145: (e.g. `SHIELD_SENSWEAR_PPG` ⇒ `default SENSWEAR_DAUGHTER_PPG`).
146: `src/bluetooth/services/services.cmake` gates the haptic, PPG, and touch GATT
147: services on that choice. Temperature is gated independently on its shield, so
148: the PPG application preset includes both PPG and temperature services. Core
149: services include firmware identity and capabilities; their feature mask follows
150: both these service gates and the supporting device-manager drivers.
151: 
152: | Shield | Daughter device | `Kconfig.defconfig` turns on | Shield driver source |
153: | --- | --- | --- | --- |
154: | `senswear_haptic` | DRV2605 haptics (I²C `0x5a`) | `I2C`, `SYS_I2C`, `GPIO`, `TPSM83102_DRIVER`, `DAUGHTER_IF_DRIVER`, `DEVICE_DRIVER_EVENTS`, + `drv2605` Kconfig | `haptic/drv2605/drv2605.c` |
155: | `senswear_ppg` | MAX30101 PPG (I²C `0x57`) | `I2C`, `SYS_I2C`, `GPIO`, `SENSOR`, `REGULATOR`, `TPSM83102_DRIVER`, `DAUGHTER_IF_DRIVER`, `DEVICE_DRIVER_EVENTS` | `ppg/max30101/max30101.c` |
156: | `senswear_temperature` | MAX30208 temperature (I²C `0x50`) | `I2C`, `SYS_I2C`, `GPIO`, `SENSOR`, `TPSM83102_DRIVER` | `temperature/max30208/max30208.c` |
157: | `senswear_touch` | MTCH6102 touch (I²C `0x25`) | `I2C`, `SYS_I2C`, `GPIO`, `SENSOR`, `REGULATOR`, `TPSM83102_DRIVER`, `DAUGHTER_IF_DRIVER`, `DEVICE_DRIVER_EVENTS` | `touch/mtch6102/mtch6102.c` |
158: 
159: ## What the build validates
160: 
161: All checks run in the top-level `CMakeLists.txt` after `find_package(Zephyr)`:
162: 
163: 1. **At most one device on the shared daughter rail.** The daughter connector
164:    exposes a single regulated rail (TPSM83102 / `VDD_DAUGHTER`). CMake checks
165:    the known daughter-device node labels in the parsed devicetree and counts
166:    the `okay` devices whose `vin-supply` resolves to the `tpsm83102` node.
167:    **More than one is a `FATAL_ERROR`.** Separately, `SENSWEAR_NUM_SHIELDS`
168:    counts selected `CONFIG_SHIELD_SENSWEAR_*` flags; this can be two for PPG
169:    plus temperature without violating regulator ownership.
170: 
171: 2. **Exactly one bring-up test.** A board-driver test and a shield test both
172:    defining `main()` is a `FATAL_ERROR`. Within `tests/drivers/tests.cmake` and
173:    `tests/shields/tests.cmake`, selecting more than one test of the same kind —
174:    or, for board tests, `TEST_DRIVERS` on with none selected — is also fatal.
175: 
176: The driver subsystems do **not** perform consistency checks; presence is purely
177: the `if(CONFIG_…)` gate, so Kconfig's own `depends on` / `select` rules are the
178: only constraint there.
179: 
180: ## When may more than one shield be enabled?
181: 
182: For portable Windows/Linux builds, pass multiple shields as one CMake list
183: argument, for example `-DSHIELD=senswear_ppg;senswear_temperature`. In a shell,
184: quote the whole argument (`'-DSHIELD=senswear_ppg;senswear_temperature'`) so the
185: semicolon is not interpreted by the shell. Do not use commas: Zephyr does not
186: split `SHIELD` on commas. The build counts shields rather than forbidding
187: multiples outright. The real constraint is
188: validation check #1: **at most one enabled `okay` device may draw on the shared
189: `tpsm83102` rail.**
190: 
191: Haptic, PPG, and touch declare `vin-supply = <&tpsm83102>`, so selecting more
192: than one of those regulator-dependent devices trips the fatal check. The
193: temperature overlay deliberately declares no regulator ownership. It may
194: coexist with PPG, and `senswear_nrf54l15_cpuapp_ppg` selects both shields for
195: the MAX30101 and MAX30208 on that daughter board.
196: 
197: The `SENSWEAR_DAUGHTER_BOARD` Kconfig `choice` still allows only one
198: `SENSWEAR_DAUGHTER_*` selection for the haptic/PPG/touch services; the
199: temperature service follows its independent shield flag. The metadata shield
```

## firmware/src/bluetooth/services/device_info/README.md

```text
1: # Firmware identity and capabilities
2: 
3: The application registers these read-only services before sensor bring-up. Values
4: describe the running firmware image and stay unchanged until it is replaced.
5: They do **not** detect a physically attached daughter board or guarantee that a
6: compiled sensor has initialized successfully.
7: 
8: ## Firmware version
9: 
10: | Service | Characteristic | Properties | Value |
11: | --- | --- | --- | --- |
12: | Device Information `180a` | Firmware Revision String `2a26` | Read | UTF-8 application version, without a NUL terminator |
13: 
14: The repository-root `VERSION` file is the sole source for release numbering.
15: Zephyr generates `APP_VERSION_EXTENDED_STRING`, which is returned directly;
16: with the initial version this is `0.1.0+0`. The format is
17: `major.minor.patch[-extra]+tweak`. Update `VERSION` for subsequent firmware
18: releases, then rebuild. This is the application version, independent of the
19: Nordic SDK and Zephyr kernel versions. The application's DIS implementation
20: must not be combined with Zephyr's optional `CONFIG_BT_DIS` service.
21: 
22: ## Compiled capabilities, schema 1
23: 
24: Service: `9b8e0001-6b7d-4e9f-9b0d-2d7f6e5a4c30`.
25: 
26: Characteristic: `9b8e0002-6b7d-4e9f-9b0d-2d7f6e5a4c30`, **Read only** (no write,
27: notification, or CCC descriptor). The value is exactly 9 bytes, with no padding:
28: 
29: | Offset | Size | Type | Meaning |
30: | --- | --- | --- | --- |
31: | 0 | 1 | unsigned byte | Schema version, `1` |
32: | 1 | 4 | unsigned 32-bit little-endian | Compiled shield mask |
33: | 5 | 4 | unsigned 32-bit little-endian | Supported feature mask |
34: 
35: These are flags, not enums containing a single selected value. The PPG app preset
36: includes both the PPG and temperature shields because its daughter board has
37: both sensors. A client must not infer shield selection solely from discovered
38: service UUIDs; core GATT services can remain present with disabled drivers.
39: 
40: | Shield | Bit | Mask | Build gate |
```

## python-sdk/README.md

```text
1: # SensWear Python SDK
2: 
3: The SensWear Python SDK is an asynchronous Bluetooth Low Energy (BLE) client for
4: applications that communicate with the current SensWear firmware. It uses
5: [Bleak](https://github.com/hbldh/bleak) and supports Python 3.10 or newer.
6: 
7: The SDK provides typed Python objects for:
8: 
9: - firmware revision and compiled daughter-board/feature support;
10: - battery level and charging state;
11: - UTC clock synchronization;
12: - body-temperature measurements;
13: - quaternion, acceleration, gyroscope, gesture, and activity data;
14: - red, infrared, and green PPG samples;
15: - touch position and gesture data;
16: - RGB LED control; and
17: - real-time haptic patterns.
18: 
19: This document describes both the high-level Python API and the data carried by
20: each Bluetooth characteristic. Application code should normally use the
21: high-level modules on `SenswearClient`; the wire-format sections are useful when
22: debugging or implementing a client in another language.
23: 
24: > **Hardware-dependent services**
25: >
26: > A firmware build can omit daughter boards or shields. The Python client always
27: > exposes all module properties, but a GATT operation fails if the connected
28: > firmware does not contain that service or its hardware is unavailable. An
```

```text
54: python -m pip install -e ".[dev]"
55: python -m pytest
56: ```
57: 
58: ## Programming model
59: 
60: All BLE operations are `async` methods and must run in an `asyncio` event loop.
61: Using the client as an asynchronous context manager is recommended because it
62: disconnects even if application code raises an exception:
63: 
64: ```python
65: import asyncio
66: 
67: from senswear import SenswearClient
68: 
69: 
70: async def main() -> None:
71:     async with SenswearClient() as device:
72:         level = await device.battery.read()
73:         print(f"Connected to {device.address}; battery={level.percent}%")
74: 
75: 
76: asyncio.run(main())
77: ```
78: 
79: The client exposes these modules:
80: 
```

```text
1002: ## Haptic actuator
1003: 
1004: `device.haptic` sends real-time playback patterns to the DRV2605 haptic
1005: actuator.
1006: 
1007: ### Single vibration
1008: 
1009: ```python
1010: await device.haptic.vibrate(duration_ms=150, intensity=255)
1011: ```
1012: 
1013: ### Multi-frame pattern
1014: 
1015: ```python
1016: from senswear import HapticFrame, HapticPattern
1017: 
1018: pattern = HapticPattern.from_frames(
1019:     [
1020:         HapticFrame(duration_ms=80, intensity=220),
1021:         HapticFrame(duration_ms=60, intensity=0),   # pause/off frame
1022:         HapticFrame(duration_ms=120, intensity=180),
1023:     ]
1024: )
1025: 
1026: print(pattern.total_duration_ms)
1027: await device.haptic.play(pattern)
1028: ```
1029: 
1030: `play()` also accepts an iterable of `(duration_ms, intensity)` tuples:
1031: 
1032: ```python
1033: await device.haptic.play([(80, 220), (60, 0), (120, 180)])
1034: ```
1035: 
1036: ### Frame constraints
1037: 
1038: | Field | Range | Meaning |
1039: | --- | --- | --- |
1040: | `duration_ms` | 1–65535 ms | Time to hold the frame |
1041: | `intensity` | 0–255 | DRV2605 RTP amplitude; 0 is off/pause |
1042: | frames per pattern | 1–32 | Number of sequential frames |
1043: 
1044: `intensity` is an actuator command, not a calibrated force or acceleration.
1045: Perceived strength depends on the actuator and mechanics. The total requested
1046: duration is the sum of all frame durations.
1047: 
1048: The firmware accepts only one active real-time pattern. A new command sent while
1049: a previous pattern is still playing is rejected by GATT. Wait at least
1050: `pattern.total_duration_ms` before sending the next pattern, or handle the Bleak
1051: write error and retry later.
```

## mobile-app/README.md

```text
24: 
25: - Node.js 18+
26: - npm
27: - Android Studio or Xcode for a native development build
28: - A SensWear device running the current firmware
29: 
30: `react-native-ble-plx` requires native code, so use an Expo development build rather than
31: Expo Go.
32: 
```

```text
110:   persistence, and disconnect handling.
111: - `hooks/BleSessionProvider.tsx` exposes the session to every route.
112: - `app/(tabs)/sensors.tsx` shows battery/power state and routes to each hardware module.
113: - `app/imu`, `app/ppg`, `app/temperature`, and `app/touch` subscribe through SDK modules.
114: - `app/led` and `app/vibration` use SDK validation and binary encoders for writes.
115: - `ble/bleManager.ts` contains the one native `BleManager` passed into the SDK.
116: 
117: The session reads the firmware's Device Information revision and versioned capability record
118: through `client.deviceInfo`. Settings shows the fixed catalog of available daughter boards
119: separately from the shields compiled into the connected firmware. These flags describe firmware
120: support, not physical attachment detection or a sensor health test. PPG firmware can enable
121: both PPG and temperature shields.
122: 
123: Dashboard cards and direct feature routes require a reported feature flag and, for daughter
124: modules, the corresponding shield flag. Missing, unsupported, or unreadable metadata keeps
125: modules disabled and offers a refresh action; older firmware needs the new metadata service.
126: Capabilities are cleared on disconnect and read again on every connection. No existing sensor
127: payload UUIDs/layouts were changed by this additive metadata interface.
128: 
129: The mobile version label uses the installed native application version via `expo-application`,
130: with the Expo config version as a development/web fallback. The current configured app version
131: is 1.0.0. Rebuild the native app after installing this new native module.
132: 
133: ## CSV exports
134: 
135: Use the share icon on each feature page, or **Export power readings** in Settings. Capture data
136: or perform an interaction first. Each CSV has a header, a monotonically increasing record number,
```
