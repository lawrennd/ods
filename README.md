pods
===

<p align="left">
  <a href="https://github.com/lawrennd/ods"><img alt="GitHub Actions status" src="https://github.com/lawrennd/ods/workflows/Tests/badge.svg"></a>
  <a href="https://codecov.io/gh/lawrennd/ods"><img alt="Codecov" src="https://codecov.io/gh/lawrennd/ods/branch/main/graph/badge.svg"></a>
  <a href="https://codecov.io/gh/lawrennd/ods"><img alt="Codecov" src="https://img.shields.io/codecov/c/github/lawrennd/ods"></a>
</p>

# Python open data science software. 

This repository contains utilities and tools for open data science including tools for accessing data sets in python. 




# Installation

```
pip install pods
```


## Optional dataset extras

Some loaders need extra packages. Install only what you need, for example:

```
pip install 'pods[all-datasets]'
```

Historical Formula 1 practice→qualifying tables (CIP-0005; 2011 season,
all-lap CSVs on datasets_mirror) are available as
`pods.datasets.f1_2011_practice_qualifying` (default: GreatBritain FP3).

## Release Notes

Changes from 0.1.20 onwards are in [CHANGELOG.md](CHANGELOG.md). A PR that
changes behaviour adds a line under **Unreleased** with its PR number.

Note that from version 0.0.32-alpha non-data set loading functionality has been moved to other packages. Check [`goggles`](https://github.com/lawrennd/goggles), [`assessor`](https://github.com/lawrennd/assessor) and [`notutils`](https://github.com/lawrennd/notutils).

