# TAE Pinmap Parser

Parse non-standardized hardware pin requirement Excel files into strongly-typed validated JSON for Tai-Action MCU series.

## Features

- **Forward Fill**: Handles merged cells in chip model and module columns
- **Module Grouping**: Automatically groups pins by subsystem (ADC, HRPWM, Communication, Timer, GPIO, System)
- **Pydantic v2 Validation**: Strongly-typed output with automatic data cleaning and type coercion
- **Image Extraction**: Extracts embedded images from Excel and associates them with pin rows
- **Communication Aggregation**: Clusters UART/SPI/CAN pins by protocol and instance
- **Mixed-Unit Parsing**: Handles baud rates and frequencies in various formats (KHz, Kbps, bare integers)

## Supported Chips

All Tai-Action MCU series (TAE32G58XX, etc.) when customer requirements are provided as structured Excel documents.

## File Structure

```
pinmap-parse/
├── metadata.json              # Version metadata
├── README.md                  # This file
├── SKILL.md                   # AI Agent entry point
├── AGENTS.md                  # Compiled complete rule reference
├── rules/
│   ├── _sections.md           # Rule index and loading strategy
│   ├── flow-install.md        # Installation and setup
│   ├── flow-parse.md          # Parsing workflow
│   ├── ref-schema.md          # Output JSON schema reference
│   └── flow-troubleshoot.md   # Troubleshooting guide
└── tools/
    ├── tae_pinmap_parser.py   # Parser tool
    ├── requirements.txt       # Python dependencies
    └── tests/
        └── test_acceptance.py # Acceptance test suite (60+ tests)
```

## Quick Start

**1. Install dependencies:**

```bash
pip install -r tools/requirements.txt
```

**2. Run the parser:**

```bash
python tools/tae_pinmap_parser.py input.xlsx
```

**3. Check output:**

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

## Usage Examples

```bash
# Basic usage - output to current directory
tae-pinmap-parser input.xlsx

# Specify output directory
tae-pinmap-parser input.xlsx /tmp

# Custom output filename
tae-pinmap-parser input.xlsx /tmp -o result.json

# Skip image extraction
tae-pinmap-parser input.xlsx --no-images
```

## Output Format

```json
{
  "Chip_Model": "TAE32G5800",
  "Subsystems": {
    "Actuation_HRPWM": [...],
    "Sensing_ADC": [...],
    "Communication_and_Storage": [...],
    "Sensing_Timer": [...],
    "GPIO_Output": [...],
    "GPIO_Input": [...],
    "System": [...]
  }
}
```

See `rules/ref-schema.md` for complete schema documentation.

## Running Tests

```bash
# Set test Excel path if needed
export TAE_TEST_EXCEL=/path/to/需求1.xlsx

# Run acceptance tests
pytest tools/tests/test_acceptance.py -v
```

## References

- Source: Extracted from [TAE-CoCreate-Cases](../../../TAE-CoCreate-Cases/skill/)
- Task spec: [docs/prompts/pinmap-parser.md](../../docs/prompts/pinmap-parser.md)
