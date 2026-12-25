---
id: "2026-12-25_cip0009-spec-format-and-shim"
title: "CIP-0009: settle specification format and write the generic shim"
status: "Completed"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "features"
related_cips: ["0009"]
owner: "Neil D. Lawrence"
dependencies: []
tags:
- backlog
- features
- cip0009
- pods
- lynguine
---

# Task: CIP-0009 specification format and shim

## Description

Settle the YAML specification format and write one generic loader.
`pods.datasets` looks up a specification by name, loads it through
lynguine, and builds the `X` / `Y` dictionary from `roles`. Specifications
live in the pods wheel.

## Acceptance Criteria

- [x] One YAML file per ported dataset under `pods/specs/`
- [x] The shim has no per-dataset branches
- [x] Specifications ship in the wheel
- [x] Existing `pods.datasets.<name>()` signatures still work
- [x] When lynguine with `data_resources` is missing, the 0.1.20 loaders still run

## Implementation Notes

Use the packaged `data_resources.json` as the local catalogue. Cache files
under `DATAPATH/<catalogue name>/` so existing pods caches still count.
Until lynguine with the hook is on PyPI, keep the previous loaders as a
fallback.

## Related

- CIP: 0009
- REQ: 0001

## Progress Updates

### 2026-12-25

Task created on Accept of CIP-0009. Format settled: wheel-packaged YAML,
`input` as a lynguine item, `roles` for `X`/`Y`, optional `parameters`,
`shuffle` and plugin `type:`.

Implemented `pods/spec.py` and four pilot specifications. Fallback keeps
the 0.1.20 loaders when lynguine lacks `data_resources`.
