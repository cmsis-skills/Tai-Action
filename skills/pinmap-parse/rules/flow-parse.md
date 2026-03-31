---
title: Excel Pinmap Parsing Workflow
impact: HIGH
impactDescription: >
  The core parsing pipeline transforms non-standardized customer Excel documents
  into validated structured JSON. Incorrect usage leads to missing or malformed output.
tags: flow, parse, excel, json, pipeline
---

# Excel Pinmap Parsing Workflow

## Pipeline Overview

```
Read Excel → ffill merged cells → Clean data → Group by module → Pydantic validate → JSON output
```

## Input Requirements

Excel file (`.xlsx`) must contain a header row (row 1) with these exact Chinese column names:

| Column Name | Description |
|------------|-------------|
| `芯片型号` | Chip model (e.g., TAE32G5800) |
| `模块` | Module/subsystem name |
| `引脚功能` | Pin function name |
| `IO索引` | IO index (e.g., PA0, PB11) |
| `引脚编号` | Pin number (integer) |
| `编号` | Sequence ID |
| `DMA使用` | DMA enabled (1.0 = true) |
| `波特率` | Baud rate / frequency |
| `功能备注` | Role / function description |

The first worksheet is used. Data starts from row 2.

## Step 1: Basic Invocation

```bash
python tools/tae_pinmap_parser.py input.xlsx
# Output: ./input.json + ./images/ (if images present)
```

## Step 2: Command-Line Options

```
tae-pinmap-parser <input> [outdir] [-o output.json] [--no-images]
```

| Argument | Required | Description |
|----------|----------|-------------|
| `input` | Yes | Input Excel file path (.xlsx) |
| `outdir` | No | Output directory (default: current dir) |
| `-o, --output` | No | Custom output filename |
| `--no-images` | No | Skip embedded image extraction |

## Step 3: Understand the Output

Console output summary example:

```
Chip Model: TAE32G5800
ADC: 11 pins
HRPWM: 10 pins
Communication: 3 protocols
  - UART (UART2): 2 pins, rate=115200
  - SPI (SPI0): 4 pins, rate=None
  - CAN (CAN1): 2 pins, rate=250000
Timer Capture: 2 pins
GPIO Output: 5 pins
GPIO Input: 7 pins
System: 6 pins
Images: 2 extracted to images
```

## Step 4: Verify Output JSON

Check that the output JSON contains `Chip_Model` and `Subsystems` with all 7 subsystem categories.

## Data Processing Details

### Forward Fill (ffill)

`芯片型号` and `模块` columns use merged cells in Excel. The parser performs forward fill: when a cell is empty, it inherits the last non-empty value above it. `引脚功能` is NOT forward-filled.

### Module Normalization

Raw module names are mapped to normalized keys:

| Raw Value | Normalized Key |
|-----------|---------------|
| `ADC` | `ADC` |
| `HRPWM` | `HRPWM` |
| `COM_UART` | `COM_UART` |
| `COM_SPI0` | `COM_SPI0` |
| `CAN` | `CAN` |
| `NRST` | `NRST` |
| `BOOT` | `BOOT` |
| `TIMER捕获` | `TIMER_CAPTURE` |
| `GPIO` | `GPIO` |
| `EMU` | `EMU` |
| `OSC` | `OSC` |

Matching is case-insensitive. Chinese characters (`TIMER捕获`) require exact raw match.

### Baud Rate / Frequency Parsing

Supported formats:

| Input | Parsed Value |
|-------|-------------|
| `10Khz` | 10000 |
| `100KHZ` | 100000 |
| `250Kbps` | 250000 |
| `115200` | 115200 |
| Empty/NaN | None |

### Communication Protocol Aggregation

Communication rows (`COM_UART`, `COM_SPI0`, `CAN`) are clustered by `(Protocol, Instance)`:

- **UART**: `UART2_TX` → Protocol=`UART`, Instance=`UART2`
- **SPI**: Pin functions `CS/CLK/MISO/MOSI` with module `COM_SPI0` → Protocol=`SPI`, Instance=`SPI0`
- **CAN**: `CAN1_TXD` → Protocol=`CAN`, Instance=`CAN1`

Multiple pins with the same protocol+instance are grouped into a single `CommunicationConfig`.

### GPIO Direction Handling

The GPIO module uses sub-header rows to separate output and input:

- `IO_OUT` row: all following GPIO rows get `Direction="OUT"`
- `IO_IN` row: all following GPIO rows get `Direction="IN"`

> **Note:** The `IO_IN` sub-header row itself may carry pin data (e.g., PC1). It is treated as both a direction marker and a data row.

### Image Extraction

When images are embedded in the Excel file:

1. Images are saved to `images/` directory next to the output JSON
2. Each image gets metadata: `filename`, `cell`, `anchor_type`, `format`, `width`, `height`
3. Images are associated to data rows by their anchor row position
4. Use `--no-images` to skip extraction
