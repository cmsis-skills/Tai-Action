---
title: Pinmap Parser Troubleshooting
impact: HIGH
impactDescription: >
  Parsing failures from non-standard Excel formats are the most common issue.
  A systematic troubleshooting flow prevents users from getting stuck.
tags: flow, troubleshoot, parse, excel, errors
---

# Pinmap Parser Troubleshooting

## Decision Tree

```
Problem reported
├── Parser crashes on Excel file?
│   └── Symptom 1: File Read Error
├── Output JSON missing subsystem data?
│   └── Symptom 2: Missing Module Data
├── Field values incorrect or unexpected?
│   └── Symptom 3: Data Quality Issues
└── Images not extracted?
    └── Symptom 4: Image Extraction Failure
```

## Symptom 1: File Read Error

Parser throws an exception when reading the Excel file.

**Check 1: File format**
- Must be `.xlsx` (Office Open XML), not `.xls` or `.csv`
- openpyxl does not support legacy `.xls` format

**Check 2: File integrity**
- File is not corrupted, password-protected, or locked by another process
- Try opening in Excel/LibreOffice to verify

**Check 3: Dependencies installed**
```bash
pip install openpyxl>=3.1 pydantic>=2.0 Pillow>=10.0
```

**Check 4: Header row format**
- Row 1 must contain exact Chinese column names: `芯片型号`, `模块`, `引脚功能`, `IO索引`, `引脚编号`, `编号`, `DMA使用`, `波特率`, `功能备注`
- Extra columns are ignored but required columns must be present

## Symptom 2: Missing Module Data

Output JSON has empty arrays for some subsystem categories.

**Check 1: Module column values**
- The `模块` column must contain recognized module names
- Supported values: `ADC`, `HRPWM`, `COM_UART`, `COM_SPI0`, `CAN`, `NRST`, `BOOT`, `TIMER捕获`, `GPIO`, `EMU`, `OSC`

**Check 2: Forward fill behavior**
- The parser uses forward fill on the `模块` column
- The module name only needs to appear in the first row of each group
- Subsequent rows in the same group must be **empty** (not a different value)
- If a different value appears, it starts a new group

**Check 3: Module name normalization**
- Matching is case-insensitive for Latin characters
- `TIMER捕获` requires exact Chinese characters (not `TIMER_CAPTURE` in Excel)
- Unrecognized module names are used as-is (uppercased) but won't match any builder function

**Check 4: Chip model column**
- `芯片型号` must have a value in at least the first data row
- If all cells in this column are empty, `Chip_Model` will be `None`

## Symptom 3: Data Quality Issues

Field values in the output JSON are incorrect or unexpected.

**Check 1: Baud rate / frequency not parsed**
- Must match recognized patterns: `10Khz`, `100KHZ`, `250Kbps`, `115200`
- Unrecognized formats (e.g., `10 KHz` with space, `10k`) return `None`
- Check the raw Excel value for unexpected characters

**Check 2: DMA values**
- Only `1.0` or `1` are treated as `True`
- Any other value or empty cell becomes `False` / omitted
- Text values like "yes" or "Y" are NOT recognized

**Check 3: Pin numbers**
- Must be numeric in Excel; non-numeric values become `None`
- Floating point values (e.g., `71.0`) are automatically converted to integers

**Check 4: Communication pins not clustered**
- Pin function must match patterns: `UART2_TX`, `CAN1_TXD`
- SPI pins must be one of: `CS`, `CLK`, `MISO`, `MOSI` with module `COM_SPI0`
- Unrecognized pin function formats are silently skipped

**Check 5: Invisible characters**
- The parser removes `\n`, extra spaces, and invisible characters
- If the raw Excel value contains special Unicode characters, they may not be cleaned
- The `Role` field uses comma+space to replace newlines

## Symptom 4: Image Extraction Failure

No images extracted or images directory not created.

**Check 1: `--no-images` flag**
- Verify the flag is not set when images are expected

**Check 2: Pillow installed**
```bash
pip install Pillow>=10.0
```

**Check 3: Images must be embedded**
- Linked images (URLs) are not supported
- Images must be embedded directly in the Excel file (Insert > Picture)

**Check 4: Output directory writable**
- The `images/` directory is created next to the output JSON
- Verify write permissions on the parent directory

## Common Error Messages

| Error | Likely Cause | Solution |
|-------|-------------|----------|
| `KeyError: '芯片型号'` | Header row missing or wrong column names | Verify Excel has exact Chinese headers in row 1 |
| `ValidationError` from Pydantic | Data type mismatch after cleaning | Check raw Excel values for unexpected formats |
| `FileNotFoundError` | Input path incorrect | Verify Excel file path exists |
| `ModuleNotFoundError: openpyxl` | Dependencies not installed | `pip install -r tools/requirements.txt` |
| `PermissionError` on images dir | No write permission | Check output directory permissions |
| Empty JSON (all arrays `[]`) | No module values in Excel | Check `模块` column has values in first row of each group |
| `zipfile.BadZipFile` | Corrupted or non-xlsx file | Verify file is valid `.xlsx` format |
