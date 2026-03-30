---
title: JLink Device Configuration Setup Flow
impact: HIGH
impactDescription: >
  Incorrect device configuration will prevent JLink from recognizing TAE32G5800,
  making flash programming and debugging completely non-functional.
tags: flow, setup, jlink, device-xml, flash-algorithm
---

## JLink Device Configuration Setup Flow

Step-by-step guide for configuring JLink to work with TAE32G58XX series MCUs.

### Prerequisites

1. **Download and install JLink software** from https://www.segger.com/downloads/jlink/
2. Minimum recommended version: V7.80 or later
3. Reference: https://kb.segger.com/J-Link_Device_Support_Kit

### Step 1: Locate JLinkDevices Directory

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

### Step 2: Create Device XML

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

### Step 3: Deploy Flash Algorithm Files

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

### Step 4: Verify Configuration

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

### Automated Setup Script (macOS/Linux)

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
