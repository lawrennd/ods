---
id: "2026-12-24_cip000A-pods-mirror-fallback"
title: "CIP-000A: Download timeout and mirror fallback in pods"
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
- datasets
- download
- motion-capture
---

# Task: Download timeout and mirror fallback in pods

## Description

Give `download_url` a timeout and let `download_data` fall back to mirror
URLs listed in a new optional `mirrors` field, then point `cmu_mocap_full`
at the datasets_mirror copy. CMU stays the primary URL.

## Acceptance Criteria

- [x] `download_url` takes `timeout` (default 60 s); socket timeouts raise `ValueError`
- [x] `download_data` retries `mirrors` in all three branches, removes partial files, and re-raises the primary error if every mirror fails
- [x] A primary that has failed is tried last for the rest of the session, so a dead host costs one timeout
- [x] `cmu_mocap_full` has `mirrors` in both `data_resources.json` and `data_resources.yml`
- [x] Network-free unit tests from the CIP-000A testing strategy pass
- [x] CHANGELOG entry under Unreleased
- [x] Manual check with an empty cache: `cmu_mocap_high_five()` and `cmu_mocap('35', ['01'])` load from the mirror
- [x] mlatcl/gpss smoke notebooks 08 and 12 pass

## Related

- CIP: 000A

## Progress Updates

### 2026-12-24

Task created with Ready status when CIP-000A was accepted. Waits on the
datasets_mirror PR so the mirror URLs resolve.

### 2026-12-24 (later)

datasets_mirror#5 merged; implementation done. Manual check with an empty
cache and CMU down: `cmu_mocap_high_five()` took 11 s and
`cmu_mocap_35_walk_jog()` (34 files) 26 s, with one attempt on CMU in total.
The first version retried CMU for every file, which would have cost 60 s each;
the session memory of failed primaries fixes that. Remaining: the gpss
smoke run.

### 2026-12-24 (later)

PR #21 merged. gpss smoke run 51629001699 passes 13/13 with CMU still down. Completed.
