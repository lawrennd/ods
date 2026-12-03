---
id: "2026-12-03_kalinka09-mel-notebook-migration"
title: "Point SheffieldML notebooks at pods.datasets.kalinka09_mel"
status: "Proposed"
priority: "Medium"
created: "2026-12-03"
last_updated: "2026-12-03"
category: "documentation"
related_cips: ["0006"]
owner: "Neil D. Lawrence"
dependencies:
- "2026-12-03_kalinka09-mel-mirror-and-loader"
tags:
- backlog
- notebooks
- datasets
- pods
---

# Task: Point SheffieldML notebooks at pods.datasets.kalinka09_mel

## Description

Replace dead Hensman `urlretrieve` / local CSV loads in SheffieldML compbio
notebooks with `pods.datasets.kalinka09_mel()` once the pods release that
includes CIP-0006 is available.

## Acceptance Criteria

- [ ] Compbio / hierarchical notebooks load Kalinka via pods
- [ ] No remaining references to
      `staffwww.dcs.sheffield.ac.uk/people/J.Hensman/data/kalinka09_mel`
- [ ] Notebook issue SheffieldML/notebook#8 can be closed or updated

## Implementation Notes

Do this in the `SheffieldML/notebook` repo after pods with CIP-0006 is
released or installable from the branch.

## Related

- CIP: 0006
- https://github.com/SheffieldML/notebook/issues/8

## Progress Updates

### 2026-12-03

Task created; blocked on pods publish of CIP-0006.
