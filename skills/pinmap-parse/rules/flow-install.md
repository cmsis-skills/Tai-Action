---
title: Pinmap Parser Installation and Setup
impact: HIGH
impactDescription: >
  Without correct Python environment and dependencies, the parser cannot execute.
  openpyxl, Pydantic v2, and Pillow are all required.
tags: flow, install, setup, python, dependencies
---

# Pinmap Parser Installation and Setup

## Prerequisites

- Python 3.10+
- pip package manager

## Step 1: Install Dependencies

```bash
pip install -r tools/requirements.txt
```

Required packages:

| Package | Version | Purpose |
|---------|---------|---------|
| openpyxl | >= 3.1 | Excel (.xlsx) file reading |
| pydantic | >= 2.0 | Data validation and JSON serialization |
| Pillow | >= 10.0 | Embedded image extraction |

## Step 2: Verify Installation

```bash
python -c "import openpyxl; import pydantic; import PIL; print('OK')"
```

## Step 3: Basic Usage Test

```bash
python tools/tae_pinmap_parser.py <input.xlsx>
```

Expected output: chip model, pin counts per subsystem, image count.

## Global Tool Registration (Optional)

Create a symlink for CLI access:

```bash
chmod +x tools/tae_pinmap_parser.py
ln -s $(realpath tools/tae_pinmap_parser.py) ~/.local/bin/tae-pinmap-parser
```

After registration:

```bash
tae-pinmap-parser input.xlsx                  # Output to ./input.json
tae-pinmap-parser input.xlsx /tmp             # Output to /tmp/input.json
tae-pinmap-parser input.xlsx /tmp -o out.json # Output to /tmp/out.json
```

## Virtual Environment (Recommended)

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
pip install -r tools/requirements.txt
```

## Running Tests

```bash
# Set test Excel file path (if not using default)
export TAE_TEST_EXCEL=/path/to/需求1.xlsx

pytest tools/tests/test_acceptance.py -v
```

> **Note:** Tests require the sample Excel file (`需求1.xlsx`). Default path: `/home/leo/work/workspaces/TAE-CoCreate-Cases/case1/prd/需求1.xlsx`. Override via `TAE_TEST_EXCEL` environment variable.
