# TAE32G58XX JLink Setup — Complete Rule Reference

> **Version:** 1.0.0 | **Organization:** Tai-Action | **Date:** 2026-03-31
>
> **Abstract:** TAE32G58XX JLink debugger configuration and troubleshooting guide. Covers Device Support Kit installation, Device.xml authoring, Flash algorithm deployment, and common connection issue diagnosis. This document contains the full content of all `rules/` files merged into a single document for platforms that support one-file loading.
>
> **Note:** This is an auto-compiled version. The canonical source for each rule is the individual file in `rules/`. When in doubt, refer to the source files.

---

## Table of Contents

1. [JLink Device Configuration Setup Flow](#1-jlink-device-configuration-setup-flow) (HIGH)
2. [JLink Connection Troubleshooting Flow](#2-jlink-connection-troubleshooting-flow) (HIGH)

---

## 1. JLink Device Configuration Setup Flow

**Impact: HIGH** — Incorrect device configuration will prevent JLink from recognizing TAE32G5800, making flash programming and debugging completely non-functional.

### JLink Device Configuration Setup Flow

Step-by-step guide for configuring JLink to work with TAE32G58XX series MCUs.

#### Prerequisites

1. **Download and install JLink software** from https://www.segger.com/downloads/jlink/
2. Minimum recommended version: V7.80 or later
3. Reference: https://kb.segger.com/J-Link_Device_Support_Kit

#### Step 1: Locate JLinkDevices Directory

The JLink Device Support Kit uses a user-writable directory for custom device definitions. Locate it based on your platform:

| Platform | Path |
|----------|------|
| Windows | `C:\Users\<USER>\AppData\Roaming\SEGGER\JLinkDevices` |
| Linux | `$HOME/.config/SEGGER/JLinkDevices` |
| macOS | `$HOME/Library/Application Support/SEGGER/JLinkDevices` |

If the directory does not exist, create it:

**Linux:**
```bash
mkdir -p "$HOME/.config/SEGGER/JLinkDevices"
```

**macOS:**
```bash
mkdir -p "$HOME/Library/Application Support/SEGGER/JLinkDevices"
```

#### Step 2: Create Device XML

Create the device definition file at the root of JLinkDevices directory.

**Linux path:** `$HOME/.config/SEGGER/JLinkDevices/TAE32G5800.xml`
**macOS path:** `$HOME/Library/Application Support/SEGGER/JLinkDevices/Tai-Action/TAE32G58xx/Devices.xml`
**Windows path:** `C:\Users\<USER>\AppData\Roaming\SEGGER\JLinkDevices\TAE32G5800.xml`

**File content:**
```xml
<!--
  TAE32G5800 J-Link Device Definition
  Tai-Action TAE32G58xx Series - Cortex-M4 MCU
-->
<DataBase>
  <Device>
    <ChipInfo Vendor="Tai-Action" Name="TAE32G5800" Core="JLINK_CORE_CORTEX_M4" WorkRAMAddr="0x20000000" WorkRAMSize="0x10000"/>
    <FlashBankInfo Name="Internal Flash" BaseAddr="0x08000000" MaxSize="0x40000" Loader="Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM" LoaderType="FLASH_ALGO_TYPE_OPEN" AlwaysPresent="1"/>
  </Device>
</DataBase>
```

**Parameter explanation:**

| Attribute | Value | Description |
|-----------|-------|-------------|
| `Vendor` | `Tai-Action` | Chip vendor name |
| `Name` | `TAE32G5800` | Device name shown in JLink tools |
| `Core` | `JLINK_CORE_CORTEX_M4` | CPU core type |
| `WorkRAMAddr` | `0x20000000` | SRAM base address used by JLink for flash algorithm execution |
| `WorkRAMSize` | `0x10000` | SRAM size (64KB) available for flash algorithm |
| `BaseAddr` | `0x08000000` | Internal flash base address |
| `MaxSize` | `0x40000` | Maximum flash size (256KB). Use `0x20000` for 128KB variant |
| `Loader` | `Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM` | Relative path to flash algorithm file |
| `LoaderType` | `FLASH_ALGO_TYPE_OPEN` | Open flash algorithm format (CMSIS standard) |

**For 128KB flash variant**, change these two attributes:
```xml
<FlashBankInfo ... MaxSize="0x20000" Loader="Tai-Action/TAE32G5800/TAE32G58xx_128kB.FLM" .../>
```

#### Step 3: Deploy Flash Algorithm Files

Create the flash algorithm directory structure and place FLM files:

**Required directory structure (Linux):**
```
$HOME/.config/SEGGER/JLinkDevices/
├── TAE32G5800.xml
└── Tai-Action/
    └── TAE32G5800/
        ├── TAE32G58xx_128kB.FLM
        └── TAE32G58xx_256kB.FLM
```

**Required directory structure (macOS):**
```
$HOME/Library/Application Support/SEGGER/JLinkDevices/
└── Tai-Action/
    └── TAE32G58xx/
        ├── Devices.xml
        ├── TAE32G58xx_256kB.FLM
        └── TAE32G5800.JLinkScript
```

**Commands (Linux):**
```bash
mkdir -p "$HOME/.config/SEGGER/JLinkDevices/Tai-Action/TAE32G5800"
# Copy FLM files from SDK or project
cp TAE32G58xx_128kB.FLM "$HOME/.config/SEGGER/JLinkDevices/Tai-Action/TAE32G5800/"
cp TAE32G58xx_256kB.FLM "$HOME/.config/SEGGER/JLinkDevices/Tai-Action/TAE32G5800/"
chmod 644 "$HOME/.config/SEGGER/JLinkDevices/Tai-Action/TAE32G5800/"*.FLM
```

**Important:** The `Loader` path in Device.xml is relative to the JLinkDevices directory. The path `Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM` means the FLM file must be at `<JLinkDevices>/Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM`.

#### Step 4: Verify Configuration

1. **Run JLinkExe** (command line) or **J-Link Commander**
2. Type `ShowEmuList` to verify JLink hardware is detected
3. Type `connect`
4. When prompted for device, enter `TAE32G5800` — it should appear in the device list
5. Select SWD or JTAG interface
6. If connection succeeds, the device configuration is correct

**Verification command sequence:**
```
$ JLinkExe
J-Link> connect
Device> TAE32G5800
TIF> S     (for SWD)
Speed> 4000
```

Expected output should show:
- `Found SW-DP with ID 0x...`
- `Cortex-M4 identified`
- `Flash: 256 KB` or `Flash: 128 KB`

#### Automated Setup Script (macOS/Linux)

One-click deployment script for convenience:

```bash
#!/bin/bash
# setup_tai-action_jlink_config.sh

# Detect platform
if [[ "$OSTYPE" == "darwin"* ]]; then
    JLINK_DEVICES_DIR="$HOME/Library/Application Support/SEGGER/JLinkDevices"
    TAE_DIR="$JLINK_DEVICES_DIR/Tai-Action/TAE32G58xx"
else
    JLINK_DEVICES_DIR="$HOME/.config/SEGGER/JLinkDevices"
    TAE_DIR="$JLINK_DEVICES_DIR/Tai-Action/TAE32G5800"
fi

# Create directory
mkdir -p "$TAE_DIR"

# Copy configuration files (adjust source paths as needed)
cp device/TAE32G58xx.xml "$TAE_DIR/Devices.xml" 2>/dev/null || cp TAE32G5800.xml "$JLINK_DEVICES_DIR/"
cp device/TAE32G58xx_256kB.FLM "$TAE_DIR/" 2>/dev/null || cp TAE32G58xx_256kB.FLM "$TAE_DIR/"
cp device/TAE32G58xx_128kB.FLM "$TAE_DIR/" 2>/dev/null || cp TAE32G58xx_128kB.FLM "$TAE_DIR/"
cp device/TAE32G5800.JLinkScript "$TAE_DIR/" 2>/dev/null || true

# Set permissions
chmod 644 "$TAE_DIR"/*

echo "J-Link device configuration deployed to: $TAE_DIR"
ls -la "$TAE_DIR"
```

---

## 2. JLink Connection Troubleshooting Flow

**Impact: HIGH** — Connection failures are the most common blocker in embedded development. A systematic troubleshooting flow quickly pinpoints the root cause.

### JLink Connection Troubleshooting Flow

Systematic diagnosis for common JLink + TAE32G58XX connection and programming issues.

#### Decision Tree

```
Problem reported
├── Device not found in JLink?
│   └── → Symptom 1: Device Not Found
├── Connection OK but flash fails?
│   └── → Symptom 2: Flash Programming Failed
├── Connection drops or unstable?
│   └── → Symptom 3: Unstable Connection
└── Specific error message?
    └── → Common Error Messages table
```

#### Symptom 1: Device Not Found

JLink cannot recognize TAE32G5800 when connecting.

**Check 1: Device.xml existence and path**
- Verify the XML file exists at the correct platform-specific path
- Linux: `ls $HOME/.config/SEGGER/JLinkDevices/TAE32G5800.xml`
- macOS: `ls "$HOME/Library/Application Support/SEGGER/JLinkDevices/Tai-Action/TAE32G58xx/Devices.xml"`
- Windows: Check `%APPDATA%\SEGGER\JLinkDevices\TAE32G5800.xml`

**Check 2: XML syntax validation**
- Verify `Vendor="Tai-Action"` (exact case matters)
- Verify `Name="TAE32G5800"` (must match what you type in JLink)
- Verify `Core="JLINK_CORE_CORTEX_M4"` (exact string required)
- Common mistake: typo in Vendor or Name field

**Check 3: JLink software version**
- Run `JLinkExe --version` to check version
- Minimum recommended: V7.80+
- Older versions may not support custom device XML loading
- Update from https://www.segger.com/downloads/jlink/

**Check 4: File permissions (Linux/macOS)**
- XML and FLM files must be readable: `chmod 644 <file>`
- Directory must be accessible: `chmod 755 <directory>`

#### Symptom 2: Flash Programming Failed

JLink connects to the device but flash operations fail.

**Check 1: FLM file path consistency**
- The `Loader` attribute in Device.xml must match the actual FLM file location
- Path is relative to JLinkDevices directory
- Example: `Loader="Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM"` means file at `<JLinkDevices>/Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM`
- Verify: `ls <JLinkDevices>/Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM`

**Check 2: Flash address and size**
- `BaseAddr` must be `0x08000000` (internal flash base)
- `MaxSize` must match chip variant:
  - 256KB variant: `0x40000`
  - 128KB variant: `0x20000`
- Programming address must be within `[BaseAddr, BaseAddr+MaxSize)`

**Check 3: FLM file integrity**
- Re-copy the FLM file from the SDK package
- Verify file is not zero-length: `ls -la <path>/*.FLM`
- FLM files are ARM binary, typical size is a few KB

**Check 4: WorkRAM availability**
- `WorkRAMAddr=0x20000000` and `WorkRAMSize=0x10000` must be accessible
- JLink uses this RAM area to execute the flash algorithm
- If your application pre-initializes RAM before flashing, this can conflict

#### Symptom 3: Unstable Connection

JLink connects but connection drops or operations intermittently fail.

**Check 1: JTAG/SWD wiring**
- Verify all required signals are connected:
  - SWD mode: SWDIO, SWCLK, GND (minimum 3 wires)
  - JTAG mode: TDI, TDO, TMS, TCK, GND (minimum 5 wires)
- Check for loose connections or damaged cables
- Keep debug cable short (< 20cm recommended)

**Check 2: Clock speed**
- Lower the SWD/JTAG clock speed: start with 1000 kHz
- In JLinkExe: `Speed 1000`
- Increase gradually to find the stable maximum
- Long cables or noisy environments require slower clocks

**Check 3: Power supply**
- Verify target board is powered before connecting JLink
- Check VTref pin — JLink uses this to detect target voltage
- Unstable power causes intermittent connection failures

**Check 4: Reset configuration**
- Try different reset strategies in JLink:
  - `r` (normal reset)
  - `RSetType 0` (hardware reset via nRESET pin)
  - `RSetType 2` (core reset via AIRCR register)

#### Common Error Messages

| Error Message | Likely Cause | Solution |
|--------------|-------------|----------|
| `Could not find core in Coresight setup` | Wrong Core in Device.xml | Verify `Core="JLINK_CORE_CORTEX_M4"` |
| `No device found on target` | Wiring or power issue | Check SWD/JTAG connections and target power |
| `Failed to download RAMCode` | WorkRAM config wrong | Verify WorkRAMAddr and WorkRAMSize |
| `Flash download failed` | FLM file missing or wrong | Check Loader path in Device.xml |
| `Cannot connect to target` | SWD/JTAG interface mismatch | Try switching between SWD and JTAG |
| `Unknown device "TAE32G5800"` | Device.xml not found | Re-check XML file location and name |
| `Error while programming flash` | Flash size mismatch | Verify MaxSize matches chip variant |
