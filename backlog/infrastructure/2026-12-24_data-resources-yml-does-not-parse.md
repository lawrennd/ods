---
id: "2026-12-24_data-resources-yml-does-not-parse"
title: "pods/data_resources.yml does not parse as YAML"
status: "Proposed"
priority: "Low"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "infrastructure"
related_cips: []
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- datasets
---

# Task: pods/data_resources.yml does not parse as YAML

## Description

`yaml.safe_load` fails on `pods/data_resources.yml` on `main`: from the
`hospitalized_covid` entry (line 359) onwards the `- name:` lines are indented
by two spaces, which breaks the top-level sequence. Nothing in pods loads the
file; `access.py` reads `data_resources.json`. The YAML therefore drifts
unnoticed, and the datasets_mirror README points readers at it for original
sources.

Found while adding the `mirrors` field for CIP-000A, whose test compares only
the `cmu_mocap_full` block for that reason.

## Acceptance Criteria

- [ ] `yaml.safe_load` parses the whole file
- [ ] A test loads the whole file and checks that its names match the JSON
- [ ] Decide whether the YAML stays as a second source of truth, or is generated from the JSON, or is dropped

## Related

- CIP: 000A (where it was found)

## Progress Updates

### 2026-12-24

Task created as Proposed.
