---
id: "2026-12-23_cip0008-dev-version-and-trusted-publishing-release"
title: "CIP-0008: main at 0.1.21.dev0, then a release through Trusted Publishing and remove the token"
status: "Proposed"
priority: "Medium"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "infrastructure"
related_cips: ["0008"]
owner: "Neil D. Lawrence"
dependencies:
- "2026-12-23_cip0008-changelog"
- "2026-12-23_cip0008-release-validation-workflow"
tags:
- backlog
- release
- pypi
- trusted-publishing
---

# Task: Dev version, first Trusted Publishing release, remove the token

## Description

0.1.20 went out through the new `publish.yml` but used the `PYPI_API_TOKEN`
fallback, so Trusted Publishing has not been exercised. This task finishes the
transition: put `main` on a development version, release the next version as a
release candidate through the new sequence, and remove the token once that
upload succeeds without it.

## Acceptance Criteria

- [ ] `pyproject.toml` and `uv.lock` on `main` carry `0.1.21.dev0`
- [ ] `0.1.21rc1` is published as a GitHub pre-release; the release
      validation run on the tag has finished and any failure is either fixed or
      recorded as an external outage
- [ ] The `publish` job uploads `0.1.21rc1` with the token unset (so
      `uv publish` falls back to Trusted Publishing)
- [ ] Downstream users (GPy tutorials, SheffieldML/notebook CI, GPc) have been
      asked to test with `pip install --pre pods`
- [ ] `PYPI_API_TOKEN` is deleted from the repository secrets and the
      `UV_PUBLISH_TOKEN` line is removed from `publish.yml`
- [ ] `0.1.21` is released from the same process

## Implementation Notes

- To prove Trusted Publishing before the token is deleted, run the first
  upload with the secret temporarily blanked. If the upload fails, the token is
  still there to fall back to.
- The `release` environment (tag rule `v*`) and the PyPI Trusted Publisher
  (workflow `publish.yml`, environment `release`) are already in place.
- The dev bump follows the pattern of ods#15: version in `pyproject.toml` and the
  `pods` entry in `uv.lock`.

## Related

- CIP: 0008
- Depends on: `2026-12-23_cip0008-changelog`,
  `2026-12-23_cip0008-release-validation-workflow`

## Progress Updates

### 2026-12-23

Task created (Proposed; unblocked once the changelog and release validation
exist).
