---
id: "2026-12-24_cip000A-pods-mirror-fallback"
title: "CIP-000A: Download timeout and mirror fallback in pods"
status: "Ready"
priority: "High"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "infrastructure"
related_cips: ["000A"]
owner: "Neil D. Lawrence"
dependencies: ["2026-12-24_cip000A-datasets-mirror-cmu-mocap"]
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

- [ ] `download_url` takes `timeout` (default 60 s); socket timeouts raise `ValueError`
- [ ] `download_data` retries `mirrors` in all three branches, removes partial files, and re-raises the primary error if every mirror fails
- [ ] `cmu_mocap_full` has `mirrors` in both `data_resources.json` and `data_resources.yml`
- [ ] Network-free unit tests from the CIP-000A testing strategy pass
- [ ] CHANGELOG entry under Unreleased
- [ ] Manual check with an empty cache: `cmu_mocap_high_five()` and `cmu_mocap('35', ['01'])` load from the mirror
- [ ] mlatcl/gpss smoke notebooks 08 and 12 pass

## Related

- CIP: 000A

## Progress Updates

### 2026-12-24

Task created with Ready status when CIP-000A was accepted. Waits on the
datasets_mirror PR so the mirror URLs resolve.
