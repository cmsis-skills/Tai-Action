---
title: Rule Sections Index
impact: HIGH
impactDescription: Defines the organization and loading order of all rule files
tags: index, sections, organization
---

## Rule Sections Index

All rules are organized into the following sections. Load rules progressively based on the current task context.

### Section Overview

| Order | Section ID | File | Impact | Description |
|-------|-----------|------|--------|-------------|
| 1 | flow-setup | flow-setup.md | HIGH | JLink software installation, Device.xml creation, Flash algorithm deployment, verification steps |
| 2 | flow-troubleshoot | flow-troubleshoot.md | HIGH | Device not found diagnosis, flash programming failure, unstable connection, common error messages |

### Loading Strategy

- **Always load**: Section 1 (flow-setup) — required for initial device configuration
- **Load on demand**: Section 2 (flow-troubleshoot) — load when user reports connection or programming issues
