---
author: "Neil D. Lawrence"
created: "2026-12-24"
id: "000A"
last_updated: "2026-12-24"
status: "Closed"
compressed: false
related_requirements: []
related_cips: ["0005", "0006", "0007"]
tags:
- cip
- datasets
- datasets-mirror
- motion-capture
- download
title: "CMU motion capture: fall back to datasets_mirror when mocap.cs.cmu.edu is unreachable"
---

# CIP-000A: CMU motion capture: fall back to datasets_mirror when mocap.cs.cmu.edu is unreachable

> **Note**: CIPs describe HOW to achieve requirements (WHAT).
> Use `related_requirements` to link to the requirements this CIP implements.

## Status

- [x] Proposed - Initial idea documented
- [x] Accepted - Approved, ready to start work (2026-12-24)
- [x] In Progress - Actively being implemented
- [x] Implemented - Work complete (2026-12-24, PR #21)
- [x] Closed - Verified 2026-12-24 ([mlatcl/gpss run 51629001699](https://github.com/mlatcl/gpss/actions/runs/51629001699))
- [ ] Rejected - Will not be implemented (add reason, use superseded_by if replaced)
- [ ] Deferred - Postponed (use blocked_by field to indicate blocker)

## Summary

`pods.datasets.cmu_mocap` and its wrappers download from
`http://mocap.cs.cmu.edu/subjects`, the only URL pods has for the CMU motion
capture database. Since about 20 December 2026 that host has not answered, so
every CMU loader fails on a fresh cache. We propose mirroring the subjects that
pods' own loaders and the teaching material use on
[datasets_mirror](https://github.com/lawrennd/datasets_mirror), and teaching
pods to fall back to a mirror when the primary host fails. CMU stays the
primary source; the mirror is only used when CMU cannot be reached.

## Motivation

**The host is down.** On 2026-12-24 `mocap.cs.cmu.edu` resolved
(`piike.graphics.cs.cmu.edu`, 128.2.220.56) but neither HTTP nor HTTPS
responded within 45 seconds. GitHub's runners saw the same thing: in one
smoke run on 2026-12-24, one notebook's download timed out and another's
failed DNS resolution.

**Teaching material is broken by it.** The
[mlatcl/gpss](https://github.com/mlatcl/gpss) weekly notebook smoke test has
two failures that are both this outage:

| Notebook | Call | Failed since |
|---|---|---|
| `08-unsupervised-learning-with-gps` | `pods.datasets.cmu_mocap('35', ['01'])` | 2026-12-20 (passed 2026-12-13) |
| `12-deep-gps-II` | `pods.datasets.cmu_mocap_high_five()` | Masked until 2026-12-24 by an unrelated PyDeepGP packaging bug; fails at this call now |

The same data underpins GPy and PyDeepGP motion-capture demos.

**Why not just switch the URL, as CIP-0005 to CIP-0007 did.** Those datasets
are small and the whole file set moved to the mirror, so `urls` points at
datasets_mirror and the original goes in `original_urls`. The CMU database
has about 2,600 motions, and pods lets callers request any subject and
motion. A mirror holding a subset cannot replace the primary without breaking
every other subject. The host may also come back. We therefore need a
fallback, not a replacement, and pods' downloader does not have one: when an
entry lists several `urls`, each is paired with its own file list, so they
are separate directories rather than alternatives.

**Downloads can hang for minutes.** `download_url` calls `urlopen` without a
timeout, so an unresponsive host blocks until the operating system gives up.
On GitHub's runners notebook 08 spent over two minutes on its first file
before failing. Any fallback is only useful if
the first attempt fails in a bounded time.

## Detailed Description

### Mirror contents

Mirror the subjects used by pods' built-in loaders and by the gpss lectures,
from a local pods cache that was populated from CMU in October 2021:

| Subject | Files | Used by |
|---|---|---|
| 20 | `20.asf`, `20_11.amc` | `cmu_mocap_high_five` (gpss 12) |
| 21 | `21.asf`, `21_11.amc` | `cmu_mocap_high_five` (gpss 12) |
| 35 | `35.asf`, `35_01.amc`–`35_34.amc` except `35_27.amc` | `cmu_mocap_35_walk_jog`; `cmu_mocap('35', ['01'])` (gpss 08) |
| 49 | `49.asf`, `49_18.amc`–`49_20.amc` | `cmu_mocap_49_balance` |

That is 42 files and about 23 MB, all plain text and small enough for normal
git (no LFS). The `.amc` files have CRLF line endings, so they are marked
`-text` in `.gitattributes` to keep the mirrored bytes identical to CMU's. They go under `cmu_mocap/subjects/<subject>/`, which mirrors
CMU's own layout, so a URL maps to the mirror by replacing one prefix:

```
http://mocap.cs.cmu.edu/subjects/35/35_01.amc
https://github.com/lawrennd/datasets_mirror/raw/main/cmu_mocap/subjects/35/35_01.amc
```

`35_27.amc` is not in the local cache and no pods loader requests it, so we do
not add it. Other subjects keep working only while CMU is up. Adding more
later is a datasets_mirror commit, with no pods change.

**Terms.** CMU's licence, which pods already shows before download, allows
free use including in products, forbids reselling the data directly, and asks
for an acknowledgement. A free public mirror is not resale. The mirror folder
will carry a `README.md` with the source, the acknowledgement text and the
licence, and datasets_mirror's existing removal process applies if CMU objects.

### Fallback in pods

Add an optional `mirrors` field to a data resource. It maps a primary URL
prefix to one or more mirror prefixes:

```json
"cmu_mocap_full": {
    "urls": ["http://mocap.cs.cmu.edu/subjects"],
    "mirrors": {
        "http://mocap.cs.cmu.edu/subjects": [
            "https://github.com/lawrennd/datasets_mirror/raw/main/cmu_mocap/subjects"
        ]
    },
    ...
}
```

The same entry goes in `data_resources.yml`.

`download_data` gains a small helper that, for each file, tries the primary
URL and, if `download_url` raises (a `ValueError` for HTTP errors, URL errors
and connection timeouts, or an `OSError` for a read that stalls part way),
retries each mirror URL formed by replacing the matching prefix. It deletes
any partial file left by a failed attempt, and re-raises the primary error if
every mirror fails as well. The helper serves all three branches of
`download_data` (`suffices`, `dirs` and plain), so any dataset can opt in by
adding `mirrors`.

**One timeout, not one per file.** Trying a dead primary first for every
file would cost a full timeout each time: subject 35 alone has 34 files, so
60 seconds each would take over half an hour. When a mirror serves a file
after the primary failed, the helper remembers that primary prefix for the
rest of the session, and later files try the mirror first, keeping the
primary as the last resort in case the mirror lacks a file. A dead host
therefore costs one timeout per session. The memory is a module-level set,
`_demoted_prefixes`; a host that recovers mid-session is simply not used
again until the next session, which is harmless because the mirror is a
faithful copy.

A prefix map is used rather than a parallel list because `cmu_mocap` copies
`cmu_mocap_full` and rewrites `urls` to per-subject directories
(`.../subjects/35/`). Prefix replacement still maps those to the mirror; a
list aligned with `urls` would not.

**Timeout.** `download_url` gains a `timeout` argument passed to `urlopen`,
defaulting to 60 seconds, and a socket timeout raises the same `ValueError`
as other URL failures. Sixty seconds leaves room for slow academic hosts
while keeping a dead primary from stalling the fallback for minutes. It can
be overridden per call.

### What does not change

- `cmu_mocap_full` keeps CMU as its `urls`, and gains no `original_urls`,
  because the primary has not moved. `test_original_urls` keys on
  `datasets_mirror` appearing in `urls`, so it is unaffected.
- The licence prompt, the cache layout under `~/ods_data_cache/cmu_mocap/`,
  and the loader signatures are unchanged.
- Datasets without `mirrors` behave as before, apart from the new timeout.

## Implementation Plan

1. **datasets_mirror** (separate PR):
   - Add `cmu_mocap/subjects/{20,21,35,49}/` with the 42 files.
   - Add `cmu_mocap/README.md` with source, licence and acknowledgement.
   - Check that every file is served by the raw GitHub URL.

2. **pods**:
   - Add the `timeout` argument to `download_url`, and map socket timeouts
     to `ValueError`.
   - Add the mirror-fallback helper and use it in all three `download_data`
     branches.
   - Add `mirrors` to `cmu_mocap_full` in `data_resources.json` and
     `data_resources.yml`.
   - Add a CHANGELOG entry under Unreleased.

3. **Downstream check**:
   - Re-run the mlatcl/gpss smoke workflow; notebooks 08 and 12 should pass
     with CMU still down.

## Backward Compatibility

No API changes. Users with the files already cached see no difference. Users
on a fresh cache get the mirror when CMU is unreachable, instead of an error.
The new 60-second timeout turns a hang of several minutes into a `ValueError`;
code that relied on very slow first bytes from a host can pass a longer
timeout.

## Testing Strategy

Network-free unit tests, using a fake `urlopen`:

- Primary fails with `URLError`, mirror succeeds: the file comes from the
  mirror URL and the contents are written.
- Primary fails with a timeout: same.
- Primary and mirrors all fail: the primary's `ValueError` is raised and no
  partial file is left behind.
- Primary succeeds: the mirror is never tried.
- After one primary failure, later files go to the mirror first, and the
  primary is still tried if the mirror lacks a file.
- `cmu_urls_files` output for subject 35 maps to the expected mirror URLs.
- `data_resources.json` and `data_resources.yml` agree on `mirrors`.

Plus one manual check, recorded in the PR: with an empty cache and CMU
down, `pods.datasets.cmu_mocap_high_five()` and
`pods.datasets.cmu_mocap('35', ['01'])` load from the mirror.

## Related Requirements

None recorded. Driven by keeping teaching material reproducible when
original hosts disappear, the purpose stated in datasets_mirror's README.

## Implementation Status

- [x] datasets_mirror: `cmu_mocap/subjects/{20,21,35,49}` and README
  ([datasets_mirror#5](https://github.com/lawrennd/datasets_mirror/pull/5), merged)
- [x] pods: `download_url` timeout
- [x] pods: mirror fallback in `download_data`
- [x] pods: `mirrors` on `cmu_mocap_full` (JSON and YAML)
- [x] Unit tests
- [x] CHANGELOG
- [x] mlatcl/gpss smoke notebooks 08 and 12 pass ([mlatcl/gpss run 51629001699](https://github.com/mlatcl/gpss/actions/runs/51629001699): 13/13 with CMU still down; 08 took 73 s, one timeout then the mirror)

## References

- [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu/)
- `pods/access.py`: `download_url`, `download_data`, `cmu_urls_files`
- `pods/datasets.py`: `cmu_mocap`, `cmu_mocap_35_walk_jog`,
  `cmu_mocap_49_balance`, `cmu_mocap_high_five`
- CIP-0005, CIP-0006, CIP-0007: earlier datasets moved to datasets_mirror
- mlatcl/gpss notebook smoke runs 50610054715 (2026-12-20) and
  51572037407 (2026-12-24, [mlatcl/gpss#17](https://github.com/mlatcl/gpss/pull/17))
