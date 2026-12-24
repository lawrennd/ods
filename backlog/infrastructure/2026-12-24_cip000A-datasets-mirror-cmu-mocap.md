---
id: "2026-12-24_cip000A-datasets-mirror-cmu-mocap"
title: "CIP-000A: Mirror CMU motion capture subjects 20, 21, 35 and 49 in datasets_mirror"
status: "Completed"
priority: "High"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "infrastructure"
related_cips: ["000A"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- datasets-mirror
- motion-capture
---

# Task: Mirror CMU motion capture subjects 20, 21, 35 and 49 in datasets_mirror

## Description

`mocap.cs.cmu.edu` has not accepted connections since about 20 December 2026,
so every CMU loader in pods fails on a fresh cache. Copy the 42 files used by
pods' built-in loaders and the gpss lectures into lawrennd/datasets_mirror
under `cmu_mocap/subjects/<subject>/`, matching CMU's own layout. The source
is a local pods cache populated from CMU in October 2021.

## Acceptance Criteria

- [x] `cmu_mocap/subjects/{20,21,35,49}/` holds the 42 files listed in CIP-000A
- [x] Files are byte-identical to the cache (CRLF kept via `.gitattributes`)
- [x] `cmu_mocap/README.md` gives the source, licence and acknowledgement
- [x] PR merged into datasets_mirror `main`
- [x] Every file is served by `https://github.com/lawrennd/datasets_mirror/raw/main/cmu_mocap/subjects/...`

## Implementation Notes

Normal git, no LFS: about 23 MB in total, largest file well under GitHub's
50 MB warning. `35_27.amc` is not in the cache and no loader requests it.

## Related

- CIP: 000A

## Progress Updates

### 2026-12-24

Task created with In Progress status when CIP-000A was accepted.
Opened [datasets_mirror#5](https://github.com/lawrennd/datasets_mirror/pull/5).
Every blob matches the cache by `shasum`, and the branch raw URL for
`35_01.amc` returns identical bytes.

### 2026-12-24 (later)

Merged. `raw/main` URLs return 200 for spot-checked files, and the pods fallback loads from them.
