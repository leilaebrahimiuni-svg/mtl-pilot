# Reproducibility and release protocol

Audit date: 2 December 2026

## Scope

This repository supports the preliminary H1 task-sharing experiment on three proxy
datasets. It does not train or validate a nanoparticle-migration predictor. Direct
nanoparticle-migration targets, a migration-specific physics penalty, H3 calibration,
active learning and external validation are outside the executed H1 experiment.

## Data acquisition and extraction

Obtain the three supplementary files from their publisher records (see
`SOURCE_DATA_LICENSES.md`) and place exact, unchanged copies under `data/raw/`:

- `41598_2025_92459_MOESM1_ESM.pdf`
- `ng5c00035_si_002.xlsx`
- `1-s2.0-S2666534426000061-mmc1.docx`

Then run from the repository root:

```bash
python parse_vaferi.py
python parse_park.py
python parse_dechakupt.py
```

Expected extracted row counts are 1,847, 637 and 199, respectively. The generated CSV
files are ignored by Git and must not be added to a public release without a separate
licence review. The parser scripts fail if the expected structural checks do not pass.

## Environment

The primary H1 GitHub Actions run captured Python 3.12.16 and exact package versions
in `requirements-ci-lock.txt`. The ordinary `requirements.txt` remains a minimum-
version installation manifest; the CI lock is the version-matched environment from
the successful primary run.

For a local locked environment:

```bash
python -m pip install -r requirements-ci-lock.txt
```

The parser tools also require Poppler (`pdftotext`) and Pandoc.

## Primary H1 reproduction already completed

GitHub Actions run: `46933676083`  
Artifact: `h1-revised-smoke-results`  
Artifact SHA-256: `1673ab13c7e87d1e5a5454a854c6d468858b1c44059a4ea86a8ede0b1d033ac5`

The artifact includes the 20-repeat exact-grouping split-level JSON, summary statistics,
runtime package freeze and source-input checksums. Independent recalculation from the
raw split JSON reproduced the reported means, SDs and paired differences:

| Task | Single RMSE mean ± SD | Multi RMSE mean ± SD | Δ (multi − single) | Holm-adjusted NB p |
|---|---:|---:|---:|---:|
| Migration proxy | 0.6361 ± 0.0907 | 0.6952 ± 0.1010 | +0.0591 | 0.3501 |
| Cytotoxicity | 0.9056 ± 0.1035 | 0.8940 ± 0.1125 | −0.0116 | 0.8581 |
| Antimicrobial | 2.3757 ± 0.5334 | 2.1192 ± 0.5340 | −0.2565 | 0.8581 |

The multi-task model had higher RMSE in 14/20 migration, 7/20 cytotoxicity and 6/20
antimicrobial splits. All dependence-corrected 95% confidence intervals include zero.
This is not evidence of equivalence and does not establish absence of negative transfer.

Source input hashes recorded in that run:

```text
d505a61dfc7014f76040d022d1aac3c95c3a233e3790dccf86120f3304aeca7f  41598_2025_92459_MOESM1_ESM.pdf
e9129a419f68043f31337f046decb431371d550dee8cd9982ccb51772b42da43  ng5c00035_si_002.xlsx
037bf5cbf58efab8a3e033162e5a349c796fd6f0be577fbb5c596af8e4171be3  1-s2.0-S2666534426000061-mmc1.docx
```

## Separate antimicrobial synthesis-profile grouping

This is an exploratory analysis, not one of the five one-factor configurations. The
prior exact-grouping artifact does not contain its synthesis-grouped outputs. The
current workflow has a separate synthesis job and uploads a separate artifact; do not
cite its results until that job completes and its JSON is independently recomputed
against the raw extracted tables and split settings.

## Five prospective sensitivity configurations

The prospective definitions are in `SENSITIVITY_PROTOCOL_NEW.md`. They are new
operational definitions, not a reconstruction of the earlier undocumented Table 3
runs. The runner and analysis scripts are:

- `run_sensitivity_analysis.py`
- `analyze_sensitivity_results.py`

The workflow runs 20 fixed seeds (1000–1019) for each configuration, with up to two
configurations running concurrently. Each configuration should create a JSON file
with configuration metadata, per-task split group counts and hashed group memberships,
test row indices, test predictions, selected epochs and (for GradNorm) per-epoch task
weights and shared-trunk gradient norms. It does not write the source target values
or raw group labels into the artifact. The pooled analysis applies Nadeau–Bengio
correction and one Holm family across all 15 task-by-configuration comparisons.

Local commands (repeat for each configuration):

```bash
python run_sensitivity_analysis.py 20 --sensitivity-config long_training --output-prefix results/sensitivity
python run_sensitivity_analysis.py 20 --sensitivity-config wide_trunk --output-prefix results/sensitivity
python run_sensitivity_analysis.py 20 --sensitivity-config sample_size --output-prefix results/sensitivity
python run_sensitivity_analysis.py 20 --sensitivity-config gradnorm --output-prefix results/sensitivity
python run_sensitivity_analysis.py 20 --sensitivity-config task_adapter --output-prefix results/sensitivity
python analyze_sensitivity_results.py
```

Do not report results until all five run artifacts and the pooled 15-test summary exist,
all jobs are successful, and the split manifests, predictions, selected epochs, input
hashes and package environments have been checked. A failed configuration must remain
reported as failed; do not substitute a different algorithm.

## Public DOI archive contents

Subject to final artifact review, a DOI archive may contain:

- project-authored scripts and documentation;
- the protocol and configuration definitions;
- the exact dependency lock and observed environment files;
- source-file checksums and publisher download citations;
- aggregate H1 and sensitivity summaries;
- project-generated prediction outputs only after reviewing them for source-data
  disclosure and licensing implications.

Do not include publisher PDFs, XLSX, DOCX or parser-generated source CSVs in the DOI
archive unless a separate file-specific legal review confirms the intended reuse.
Do not apply the MIT licence to publisher materials. See `SOURCE_DATA_LICENSES.md`.

## Release gate

A complete public reproducibility release is **not yet ready**. The following must
pass first:

1. the synthesis-profile workflow completes and its output is checked;
2. all five prospective sensitivity configurations complete;
3. the pooled 15-test analysis is checked against the individual raw JSON files;
4. the runner receives syntax/unit/smoke validation and any discovered issues are fixed;
5. every output is reviewed for source-data disclosure;
6. publisher SI licence coverage and third-party exclusions are confirmed for the
   proposed distribution route;
7. the manuscript tables and text are reconciled to the final verified artifacts.

No DOI has been created by this audit.
