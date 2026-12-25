---
id: "2026-12-25_cip0009-pilot-datasets"
title: "CIP-0009: port five pilot datasets to specifications"
status: "Completed"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "features"
related_cips: ["0009"]
owner: "Neil D. Lawrence"
dependencies:
- "2026-12-25_cip0009-spec-format-and-shim"
tags:
- backlog
- features
- cip0009
- pods
- pilots
---

# Task: CIP-0009 five pilot datasets

## Description

Port `bmi_steps`, `olympic_marathon_men`,
`della_gatta_TRP63_gene_expression`, `mcycle` and `football_data`.
These cover a headed CSV, a headerless CSV, a `.mat` file with a
parameter, a seeded shuffle, and a season-dependent multi-file loader.

## Acceptance Criteria

- [x] Each ported dataset matches pods 0.1.20 keys, shapes, dtypes, values and row order
- [x] Row counts are asserted so dropped duplicates fail the test
- [x] `della_gatta_TRP63_gene_expression(gene_number=...)` still selects one gene
- [x] `mcycle(seed=...)` still permutes rows with the given seed
- [x] `football_data` is either ported without dataset-specific Python, or the decision point is recorded

## Related

- CIP: 0009

## Progress Updates

### 2026-12-25

Task created on Accept of CIP-0009.

Four pilots match 0.1.20 in `pods/testing/test_cip0009_pilots.py`.
`football_data` is not ported; see the decision task.
