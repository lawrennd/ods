---
id: "2026-12-23_cip0008-testpypi-publisher-and-dry-run"
title: "CIP-0008: TestPyPI Trusted Publisher and publish.yml dry runs"
status: "Ready"
priority: "Medium"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "infrastructure"
related_cips: ["0008"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- release
- pypi
- trusted-publishing
---

# Task: TestPyPI Trusted Publisher and publish.yml dry runs

## Description

`publish.yml` has a `workflow_dispatch` input `target` (`none` or `testpypi`).
The `none` target can be run now. The `testpypi` target needs a Trusted
Publisher registered on TestPyPI, which does not exist yet. Neither target has
been run on GitHub: ods#17 was checked locally and by `actionlint`.

## Acceptance Criteria

- [ ] `gh workflow run publish.yml --repo lawrennd/ods -f target=none` passes
      (test and build jobs only)
- [ ] A Trusted Publisher for `pods` is registered on TestPyPI: owner
      `lawrennd`, repository `ods`, workflow `publish.yml`, no environment
      (the `publish-testpypi` job does not use one)
- [ ] `... -f target=testpypi` uploads to TestPyPI
- [ ] The TestPyPI build installs into a clean virtual environment and imports
      `pods` (use `--extra-index-url https://pypi.org/simple/` for the
      dependencies)

## Implementation Notes

- A version can only be uploaded to TestPyPI once. If the dry run uses the
  version on `main`, bump to a `.devN` or `rcN` version for the test, or run it
  from a branch that does.
- The TestPyPI registration is a maintainer step, not code.

## Related

- CIP: 0008
- PR: lawrennd/ods#17

## Progress Updates

### 2026-12-23

Task created (Ready).
