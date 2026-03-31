---
title: Rule Sections Index
impact: HIGH
impactDescription: Defines the organization and loading order of all pinmap-parse rule files
tags: index, sections, organization
---

# Section Overview

| Order | Section ID | File | Impact | Description |
|-------|-----------|------|--------|-------------|
| 1 | flow-install | `flow-install.md` | HIGH | Python environment setup, pip install, global tool registration |
| 2 | flow-parse | `flow-parse.md` | HIGH | End-to-end parsing workflow from Excel to JSON |
| 3 | ref-schema | `ref-schema.md` | MEDIUM | Complete output JSON schema and Pydantic model reference |
| 4 | flow-troubleshoot | `flow-troubleshoot.md` | HIGH | Common parsing failures, module recognition, data quality issues |

# Loading Strategy

- **Always load:** Section 1 (flow-install) for first-time setup, Section 2 (flow-parse) as core workflow
- **Load on demand:** Section 3 (ref-schema) when user asks about output format or specific fields
- **Load on demand:** Section 4 (flow-troubleshoot) when user reports parsing errors or missing data
