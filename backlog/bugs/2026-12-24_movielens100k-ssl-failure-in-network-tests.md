---
id: "2026-12-24_movielens100k-ssl-failure-in-network-tests"
title: "movielens100k download fails certificate verification on GitHub runners"
status: "Proposed"
priority: "Low"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "bugs"
related_cips: []
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- datasets
- network-tests
- licence
---

# Task: movielens100k download fails certificate verification on GitHub runners

## Description

`pods/testing/datasets_tests.py::test_movielens100k_dimensions` fails in the
informational `test-network` job on every run checked since 2026-12-23,
including on `main`, with:

```
ValueError: Tried url http://files.grouplens.org/datasets/movielens/ml-100k.zip
and failed with error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify
failed: unable to get local issuer certificate
```

It is the only failure among 73 network tests. It is not an outage:
`files.grouplens.org` answers, redirects `http` to `https`, and serves the
file. On macOS the chain verifies (leaf, then InCommon Intermediate CA OVG2C,
then eMudhra's emSign Root TLS CA G1, cross-signed by emSign Root CA G1), so
the runner is probably missing a trust anchor for the emSign root. That is
unconfirmed: it has not been reproduced on a Linux machine.

**Users on a fresh cache may hit the same error** wherever their Python's trust
store lacks that root, so this is not only a CI problem.

## The local cache is not a way out by itself

`~/ods_data_cache/movielens100k/ml-100k.zip` exists on the maintainer's machine
(4,924,029 bytes) and is genuine: its MD5, `0e33842e24a9c977be4e0107933c0723`,
matches the checksum GroupLens publishes next to the file. But mirroring it
in datasets_mirror, as CIP-0005 to CIP-000A did for other datasets, is **not
permitted by the licence** pods already shows before download:

> The user may not redistribute the data without separate permission.

So a datasets_mirror copy needs permission from GroupLens
(grouplens-info@cs.umn.edu) first.

## Acceptance Criteria

- [ ] Reproduce on Linux (container or runner) and record which trust anchor is missing
- [ ] Decide between the options below and record why
- [ ] `test_movielens100k_dimensions` passes in `test-network`, or is deliberately excluded with a stated reason
- [ ] A user on a fresh cache either downloads the data or gets an error that says what to do

## Options

1. **Ask GroupLens for permission to mirror**, then add `movielens100k` to
   datasets_mirror with `original_urls`. Works for every user regardless of
   trust stores, but depends on a reply.
2. **Fix trust, not the data source**: in the workflow, install or refresh
   `ca-certificates` or point Python at an up-to-date bundle. Helps CI only;
   users with the same missing root still fail.
3. **Mark the test as an expected failure for certificate errors** with a
   reason, so the informational job stays meaningful. Cheapest, hides a real
   user-facing failure.

Do not disable certificate verification in `download_url`.

## Related

- Found while reviewing [ods#21](https://github.com/lawrennd/ods/pull/21), which does not touch this dataset.
- CIP-0005, CIP-0006, CIP-0007, CIP-000A: earlier mirrors, all of data whose terms allowed it.

## Progress Updates

### 2026-12-24

Task created as Proposed.
