---
id: "2026-12-23_cip0008-release-validation-workflow"
title: "CIP-0008: release-validation.yml for the network tests (rc tags, manual, weekly)"
status: "Ready"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "infrastructure"
related_cips: ["0008"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- ci
- release
- network
- pmlr
---

# Task: release-validation.yml for the network tests

## Description

ods#17 marked every test that downloads from a remote host with `network` and
made `tests.yml` run them as an informational job. Nothing yet runs them as a
blocking check before a release. Add `.github/workflows/release-validation.yml`
that does, and that also carries the full `pmlr(volumes="all")` sweep that is
too heavy for PR CI. This task replaces
`2026-11-08_weekly-pmlr-full-volume-sweep`.

## Acceptance Criteria

- [ ] `release-validation.yml` runs `pytest -m network` as a blocking job on
      tags matching `v*rc*`, on `workflow_dispatch`, and on a weekly schedule
- [ ] The scheduled and manual runs also run `pods.datasets.pmlr(volumes="all")`
      on one Python version
- [ ] Permissions are `contents: read` only
- [ ] A failing run is visible in Actions without blocking unrelated PRs
- [ ] A comment in the workflow states the release rule: before a final tag,
      validation on the release candidate is green, or each failure is recorded
      in the release notes as an outage at an external host
- [ ] The workflow is exercised by a manual run once it is on `main`

## Implementation Notes

- The `network` marker is already registered in `pyproject.toml`.
- Known failures to expect until fixed: the three CMU mocap tests (server down)
  and `test_movielens100k_dimensions` (runner does not trust the
  `files.grouplens.org` certificate chain). Decide whether to fix the second
  (trust store) or record it as a known external failure.
- Reuse the non-interactive prompt patterns from the dimension tests.

## Related

- CIP: 0008
- Replaces: `2026-11-08_weekly-pmlr-full-volume-sweep`
- PR: lawrennd/ods#17 (marker and `tests.yml` split)

## Progress Updates

### 2026-12-23

Task created (Ready).
