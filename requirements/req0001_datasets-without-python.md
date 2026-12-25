---
id: "0001"
title: "A dataset can be added to pods without writing Python"
status: "In Progress"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
related_tenets: []
stakeholders:
- Teachers and notebook authors who call pods.datasets
- Maintainers who add or repair datasets
tags:
- requirement
- pods
- datasets
- lynguine
---

# REQ-0001: A dataset can be added to pods without writing Python

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

A maintainer can add a tabular dataset to pods by describing where the files
are, how to read them, and which columns are inputs and responses. Callers
still use `pods.datasets.<name>()` and still receive the `X` / `Y` dictionary
used by teaching material, GPy and mlai.

Download, cache and file reading are shared infrastructure. Adding a dataset
does not require a new hand-written loader for the common case.

**Why this matters**: Most of `pods/datasets.py` repeats the same steps.
Treating a dataset as description keeps additions small and the returned
arrays stable.

**Who benefits**: Maintainers adding datasets; users whose notebooks depend
on the current call signature and dictionary keys.

## Acceptance Criteria

- [ ] A tabular dataset can be added with a specification file and catalogue metadata, without a new per-dataset Python loader
- [x] `pods.datasets.<name>()` keeps its name, arguments and returned keys for every ported dataset
- [x] Ported loaders return the same keys, shapes, dtypes, values and row order as pods 0.1.20
- [x] Datasets that cannot be described this way stay available until a later decision

## Notes

Accepted with [CIP-0009](../cip/cip0009.md). Download and cache through
lynguine are the HOW in that CIP and in CIP-0003.

## Progress Updates

### 2026-12-25

Created on Accept of CIP-0009.