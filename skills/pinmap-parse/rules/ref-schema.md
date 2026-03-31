---
title: Output JSON Schema Reference
impact: MEDIUM
impactDescription: >
  Understanding the output schema is essential for downstream consumers that
  process the parsed pin configuration JSON.
tags: reference, schema, json, pydantic, models
---

# Output JSON Schema Reference

## Top-Level Structure

```json
{
  "Chip_Model": "TAE32G5800",
  "Subsystems": { ... }
}
```

| Field | Type | Description |
|-------|------|-------------|
| `Chip_Model` | `str` | Chip model identifier from Excel |
| `Subsystems` | `Subsystems` | Container for all subsystem pin configurations |

## Subsystems Object

| Field | Type | Description |
|-------|------|-------------|
| `Actuation_HRPWM` | `list[HRPWMConfig]` | HRPWM output pins with frequency |
| `Sensing_ADC` | `list[ADCConfig]` | ADC input pins |
| `Communication_and_Storage` | `list[CommunicationConfig]` | UART/SPI/CAN protocol clusters |
| `Sensing_Timer` | `list[TimerCaptureConfig]` | Timer capture pins |
| `GPIO_Output` | `list[GPIOConfig]` | Digital output pins |
| `GPIO_Input` | `list[GPIOConfig]` | Digital input pins |
| `System` | `list[SystemConfig]` | System pins (NRST, BOOT, EMU, OSC) |

## Data Models

### PinConfig (Base)

Base model inherited by ADC, HRPWM, Timer, GPIO, System configs.

| Field | Type | Optional | Description |
|-------|------|----------|-------------|
| `ID` | `int` | Yes | Sequence number from Excel |
| `Pin_Function` | `str` | No | Pin function name (e.g., `ADC0_IN1`) |
| `IO_Index` | `str` | Yes | IO port index (e.g., `PA0`) |
| `Pin_Number` | `int` | Yes | Physical pin number |
| `DMA_Enabled` | `bool` | Yes | DMA support (only present when true) |
| `Role` | `str` | Yes | Function description / customer requirement |
| `images` | `list[ImageInfo]` | Yes | Associated embedded images |

### HRPWMConfig (extends PinConfig)

| Additional Field | Type | Optional | Description |
|-----------------|------|----------|-------------|
| `Frequency_Hz` | `int` | Yes | PWM frequency in Hz (parsed from mixed units) |

### ADCConfig (extends PinConfig)

No additional fields.

### CommunicationConfig

| Field | Type | Optional | Description |
|-------|------|----------|-------------|
| `Protocol` | `str` | No | Protocol type: `UART`, `SPI`, `CAN` |
| `Instance` | `str` | Yes | Protocol instance: `UART2`, `SPI0`, `CAN1` |
| `Pins` | `list[CommPin]` | No | Pins belonging to this protocol instance |
| `Baud_Rate` | `int` | Yes | Baud rate in bps (e.g., 115200, 250000) |
| `Role` | `str` | Yes | Aggregated role descriptions |

### CommPin

| Field | Type | Optional | Description |
|-------|------|----------|-------------|
| `Pin_Function` | `str` | No | Pin function (e.g., `UART2_TX`, `CS`, `CLK`) |
| `IO_Index` | `str` | Yes | IO port index |
| `Pin_Number` | `int` | Yes | Physical pin number |

### TimerCaptureConfig (extends PinConfig)

No additional fields.

### GPIOConfig (extends PinConfig)

| Additional Field | Type | Optional | Description |
|-----------------|------|----------|-------------|
| `Direction` | `str` | Yes | `"OUT"` or `"IN"` |

### SystemConfig (extends PinConfig)

| Additional Field | Type | Optional | Description |
|-----------------|------|----------|-------------|
| `Category` | `str` | No | One of: `NRST`, `BOOT`, `EMU`, `OSC` |

### ImageInfo

| Field | Type | Optional | Description |
|-------|------|----------|-------------|
| `filename` | `str` | No | Extracted image filename (e.g., `img_0.png`) |
| `cell` | `str` | Yes | Excel cell reference (e.g., `J9`) |
| `anchor_type` | `str` | Yes | `one_cell`, `two_cell`, `absolute`, `string` |
| `format` | `str` | Yes | Image format (e.g., `png`) |
| `width` | `int` | Yes | Image width in pixels |
| `height` | `int` | Yes | Image height in pixels |

## Serialization Notes

- **`exclude_none=True`**: Optional fields with `None` value are omitted from JSON output
- **`indent=2`**: JSON is formatted with 2-space indentation
- **Encoding**: UTF-8, Chinese characters preserved (no ASCII escaping)
