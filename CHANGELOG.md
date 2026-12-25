# Changelog

Each PR that changes behaviour adds a line under **Unreleased**, with its PR
number. At release time the section is renamed to the version and used as the
GitHub release notes (CIP-0008).

- **New datasets**: new loaders.
- **Changes**: anything that can change what an existing call returns, such as
  a new data source, a new default or a dropped Python version.
- **Fixes**: bugs fixed without an intended change in results.

## Unreleased

### New datasets

### Changes

- When a lynguine with `remote.type: data_resources` is installed,
  `bmi_steps`, `olympic_marathon_men`, `mcycle` and
  `della_gatta_TRP63_gene_expression` load through CIP-0009 specifications.
  The 0.1.20 loaders remain as a fallback until lynguine with that hook is
  released.
- `download_url` gives up after 60 seconds without a response instead of
  waiting for the operating system (new `timeout` argument), and a data
  resource can list `mirrors` that `download_data` falls back to when the
  primary URL fails. `cmu_mocap_full` falls back to datasets_mirror for
  subjects 20, 21, 35 and 49 while `mocap.cs.cmu.edu` is unreachable (CIP-000A, #21).

### Fixes

## 0.1.20 (2026-12-23)

### New datasets

- `barenco_p53`: Barenco et al. (2006) p53 five-gene time course from
  datasets_mirror, with `pool_replicates` to average the three replicates (#14).
- `kalinka09_mel`: Kalinka et al. (2010) D. melanogaster hourglass expression
  from datasets_mirror, with optional `normalize` (#11).
- `f1_2011_practice_qualifying`: 2011 Formula 1 practice and qualifying lap
  tables from datasets_mirror (#10).
- `uk_apartments`: monthly UK Land Registry Price Paid data for apartments (#6).
- `sod1_mouse_tflink`: SOD1 mouse transcription-factor connectivity from
  TFLink (#13).

### Changes

- `swiss_roll`, the Kepler light curves and the default `google_trends` query
  are now served from datasets_mirror. Other `google_trends` queries still use
  the live Google Trends API (#11).
- `lee_yeast_ChIP` is now served from datasets_mirror (#12).
- Every datasets_mirror resource records its original download URLs in
  `original_urls` (#5).
- Dataset download and caching go through the lynguine catalogue (#7).
- Packaging moved from Poetry to uv. `pip install pods` is unchanged (#9).

### Fixes

- A leftover test function no longer re-runs the last dataset in the dimension
  sweep (#7).

### Release process

- Tests that download from remote hosts are marked `network`. PR CI blocks only
  on the offline tests, and the publish workflow does not run the network tests,
  so an outage at a data host cannot block a release (#17).
- `publish.yml` has separate test, build and publish jobs, and publishes only
  from the `release` environment for `v*` tags (#17).
