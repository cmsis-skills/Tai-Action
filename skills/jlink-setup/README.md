# TAE32G58XX JLink Setup

JLink debugger configuration and troubleshooting guide for Tai-Action TAE32G58XX series Cortex-M4 MCUs.

## Features

- **Device Configuration** — Device.xml creation with correct chip parameters
- **Flash Algorithm Deployment** — FLM file placement for 128KB/256KB variants
- **Cross-Platform Support** — Windows, Linux, macOS path guidance
- **Troubleshooting** — Systematic diagnosis for connection and programming issues

## Supported Devices

| Vendor | Series | Core |
|--------|--------|------|
| Tai-Action | TAE32G58XX | Cortex-M4 |

## File Structure

```
jlink-setup/
├── SKILL.md              # Core Skill definition (AI Agent entry point)
├── metadata.json         # Version and metadata
├── rules/                # Detailed rules (progressive loading)
│   ├── _sections.md          # Section index and loading strategy
│   ├── flow-setup.md         # Device configuration setup flow
│   └── flow-troubleshoot.md  # Connection troubleshooting flow
├── AGENTS.md             # All rules compiled into single file
└── README.md             # This file
```

## Quick Start

### 1. JLink Software

Download and install from https://www.segger.com/downloads/jlink/

### 2. Device Configuration

Place the device XML and flash algorithm files in the JLink Devices directory:

| Platform | Path |
|----------|------|
| Windows | `%APPDATA%\SEGGER\JLinkDevices` |
| Linux | `~/.config/SEGGER/JLinkDevices` |
| macOS | `~/Library/Application Support/SEGGER/JLinkDevices` |

See `rules/flow-setup.md` for the complete step-by-step guide.

### 3. Verify

Connect JLink to your TAE32G58XX board and run:

```
JLinkExe -device TAE32G5800 -if SWD -speed 4000
```

## References

- [J-Link Software Download](https://www.segger.com/downloads/jlink/)
- [J-Link Device Support Kit](https://kb.segger.com/J-Link_Device_Support_Kit)
