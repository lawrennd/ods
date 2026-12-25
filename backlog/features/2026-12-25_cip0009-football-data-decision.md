---
id: "2026-12-25_cip0009-football-data-decision"
title: "CIP-0009: decide whether football_data can be a specification"
status: "Completed"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "features"
related_cips: ["0009"]
owner: "Neil D. Lawrence"
dependencies:
- "2026-12-25_cip0009-pilot-datasets"
tags:
- backlog
- features
- cip0009
- pods
- football-data
---

# Task: CIP-0009 football_data decision point

## Description

CIP-0009 stops after the pilots if `football_data` needs dataset-specific
Python in pods. Record what the current loader does and whether a
specification can replace it.

## Acceptance Criteria

- [x] The season URL, file list, encoding, blank rows, date and team encodings are listed
- [x] The CIP records whether `football_data` can be a specification
- [x] Plain-dataset ports wait if the CIP must be revised

## Related

- CIP: 0009
- lynguine `features/2026-12-23_parameterised-catalogue-entries`

## Progress Updates

### 2026-12-25

Task created on Accept of CIP-0009.

`football_data` needs catalogue rewriting, season-dependent files, and
Python encodings for leagues, dates and teams. It stays a 0.1.20 loader.
CIP-0009 records that the 24 plain ports wait on this decision.

### 2026-12-25 (revision)

CIP-0009 revised: `football_data` and the other catalogue-rewriting
loaders stay Python. The 24 plain datasets may proceed.
