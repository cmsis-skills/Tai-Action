---
name: jlink-setup
description: >
  TAE32G58XX JLink debugger configuration guide. Covers Device Support Kit
  installation, Device.xml authoring, Flash algorithm deployment, and common
  connection issue diagnosis for Tai-Action Cortex-M4 MCUs.
license: MIT
metadata:
  author: Tai-Action
  version: '1.0.0'
---

# TAE32G58XX JLink Setup

Configuration and troubleshooting guide for JLink debugger with Tai-Action TAE32G58XX series Cortex-M4 MCUs.

## When to Apply

Activate this Skill when ANY of the following conditions are detected:

**1. Explicit — User mentions TAE32G58XX + JLink**
- Device setup: "configure JLink for TAE32G5800", "set up J-Link for TAE32G58XX"
- Flash programming: "flash TAE32G5800 with JLink", "burn firmware to TAE32G58XX"
- General: "TAE32G5800 JLink", "Tai-Action debugger"

**2. Code Context — JLink device files detected**
- Files named `TAE32G5800.xml` or `TAE32G58xx*.FLM` in project
- JLink configuration files (`.jlink`) referencing TAE32G5800
- Build scripts with JLink commands targeting TAE32G58XX

**3. Problem Context — Connection or flash issues**
- "JLink can't find TAE32G5800", "device not recognized"
- "Flash programming failed on TAE32G58XX"
- "JLink connection unstable", "debug session keeps dropping"

## Key Device Parameters

| Parameter | Value |
|-----------|-------|
| Vendor | Tai-Action |
| Device Name | TAE32G5800 |
| Core | Cortex-M4 (`JLINK_CORE_CORTEX_M4`) |
| WorkRAM | `0x20000000`, 64KB (`0x10000`) |
| Flash Base | `0x08000000` |
| Flash Size | 256KB (`0x40000`) / 128KB (`0x20000`) |

## Cross-Platform Path Reference

JLink Device Support Kit user directory:

| Platform | JLinkDevices Path |
|----------|-------------------|
| Windows | `C:\Users\<USER>\AppData\Roaming\SEGGER\JLinkDevices` |
| Linux | `$HOME/.config/SEGGER/JLinkDevices` |
| macOS | `$HOME/Library/Application Support/SEGGER/JLinkDevices` |

## Device.xml Quick Reference

Minimal device definition for TAE32G5800:

```xml
<DataBase>
  <Device>
    <ChipInfo Vendor="Tai-Action" Name="TAE32G5800"
              Core="JLINK_CORE_CORTEX_M4"
              WorkRAMAddr="0x20000000" WorkRAMSize="0x10000"/>
    <FlashBankInfo Name="Internal Flash"
                   BaseAddr="0x08000000" MaxSize="0x40000"
                   Loader="Tai-Action/TAE32G5800/TAE32G58xx_256kB.FLM"
                   LoaderType="FLASH_ALGO_TYPE_OPEN" AlwaysPresent="1"/>
  </Device>
</DataBase>
```

## Required File Structure

```
<JLinkDevices>/
├── TAE32G5800.xml                        # Device definition
└── Tai-Action/
    └── TAE32G5800/
        ├── TAE32G58xx_128kB.FLM          # Flash algo (128KB variant)
        └── TAE32G58xx_256kB.FLM          # Flash algo (256KB variant)
```

## Intent Routing

| User Intent | Rule to Load | Description |
|-------------|-------------|-------------|
| Initial setup, install, configure | `rules/flow-setup.md` | Full step-by-step configuration flow |
| Connection failure, flash error, debug | `rules/flow-troubleshoot.md` | Systematic troubleshooting decision tree |

## Rule Categories

Detailed rules are organized in `rules/` for progressive loading:

| File | Impact | Description |
|------|--------|-------------|
| `rules/flow-setup.md` | HIGH | JLink software prerequisites, Device.xml creation, FLM deployment, verification, automated script |
| `rules/flow-troubleshoot.md` | HIGH | Device not found, flash failure, unstable connection, error message reference |

**Section index:** See `rules/_sections.md` for loading order and strategy.

## Full Compiled Document

For platforms that prefer a single file with all rules, see `AGENTS.md`.
