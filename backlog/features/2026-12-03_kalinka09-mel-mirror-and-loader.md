---
id: "2026-12-03_kalinka09-mel-mirror-and-loader"
title: "Publish Kalinka Melanogaster pack and pods.datasets.kalinka09_mel"
status: "Completed"
priority: "High"
created: "2026-12-03"
last_updated: "2026-12-03"
category: "features"
related_cips: ["0006"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- datasets
- pods
- datasets-mirror
- gene-expression
---

# Task: Publish Kalinka Melanogaster pack and pods.datasets.kalinka09_mel

> **Note**: Backlog tasks are DOING the work defined in CIPs (HOW).
> Use `related_cips` to link to CIPs.

## Description

Publish the Hensman Melanogaster extract of Kalinka et al. (2010) on
`datasets_mirror` and add `pods.datasets.kalinka09_mel` so notebooks can stop
using the dead staffwww URL.

## Acceptance Criteria

- [x] `kalinka09_mel.csv` and `kalinka09_mel_pdata.csv` on
      `lawrennd/datasets_mirror/kalinka09_mel/`
- [x] `pods/data_resources.yml` and `.json` catalogue entries
- [x] `pods.datasets.kalinka09_mel` returns `Y`, `X`, `gene_names`, `times`,
      `replicates` (optional `normalize=True`)
- [x] Offline unit tests in `pods/testing/test_kalinka09_mel.py`
- [x] Network download from GitHub raw URL succeeds

## Implementation Notes

- Shapes: `Y` `(3590, 56)`, `X` `(56, 2)` as `[times, replicates]`
- Keep out of auto dimension sweep; covered by dedicated fixture tests
- Root-level CSV drops in other worktrees are disposable once mirror is source of truth

## Related

- CIP: 0006
- https://github.com/SheffieldML/notebook/issues/8

## Progress Updates

### 2026-12-03

CIP-0006 accepted. Mirror pack already on `datasets_mirror` main
(`883cef4`). Loader, catalogue, and tests completed on
`cip0006-kalinka09-mel`; download verified against GitHub raw.
