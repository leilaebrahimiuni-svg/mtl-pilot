# Task-sharing pilot (H1) for the multi-task framework proposal

Code and selected outputs for the preliminary test of H1 (whether hard parameter sharing across three proxy datasets changes per-task error) in the manuscript *Toward Multi-Task Prediction of Nanoparticle Migration and Toxicity in Food-Contact Packaging: A Proxy-Task Framework Proposal and Preliminary Task-Sharing Test*.

## Repository layout and scripts

All Python scripts are stored in the repository root (the top-level directory), **not** in a `src/` directory.

- `parse_vaferi.py`, `parse_park.py`, `parse_dechakupt.py`: extract the three source tables into CSV files under `data/`.
- `mtl_manuscript_protocol.py`: original H1 protocol.
- `analyze_results.py`: statistical analysis of the original protocol output.
- `mtl_manuscript_protocol_revised.py`: separate revised H1 protocol; it does not overwrite the original script or its results.
- `analyze_results_revised.py`: statistical analysis for the revised protocol output.

## Source data and parser input locations

**Repository inventory finding:** the three publisher supplementary source files listed below are currently tracked at the repository root (alongside the article PDFs); they are not stored under `data/raw/`. The parser scripts expect them under `data/raw/`, so a local run requires copying each file to that directory using the exact filename below. No extracted CSV tables are committed. The MIT licence applies only to this repository's code and does not relicense publisher material.

**Publisher-material licensing audit (2 December 2026):** the article-level notices have now been checked against the accessible publication records. Vaferi et al. (2025) states CC BY-NC-ND 4.0; Park et al. (2025) states CC BY-NC-ND 4.0 on the ACS article page; and Dechakupt et al. (2026) states CC BY-NC-ND on the article PDF. These licences generally permit unchanged sharing for non-commercial purposes with appropriate attribution and a link to the licence; they do not permit distributing adapted material. The publisher records identify the listed supplementary files as supporting information for those articles, but a separate licence notice embedded in each individual supplementary file has not yet been independently inspected. Third-party material may also be excluded where a credit line says so. Therefore, retain the source files only as unmodified, attributed copies for non-commercial research access while treating the exact SI-level coverage and any third-party exclusions as a remaining verification item; do not edit, repackage, or include these publisher files in a DOI archive until that check is complete. The MIT licence applies only to this repository's code and does not relicense publisher material. This audit does not provide legal advice or certify every downstream use. Deleting a file in a new commit would not erase it from Git history.

| Task | Source | Required file |
|---|---|---|
| Migration proxy | Vaferi et al. (2025), *Scientific Reports* 15, 7806, https://doi.org/10.1038/s41598-025-92459-x | `41598_2025_92459_MOESM1_ESM.pdf` |
| Antimicrobial proxy | Dechakupt et al. (2026), *Biomaterials and Biosystems* 21, 100132, https://doi.org/10.1016/j.bbiosy.2026.100132 | `1-s2.0-S2666534426000061-mmc1.docx` |
| Cytotoxicity proxy | Park et al. (2025), *ACS Nanoscience Au* 5, 344–352, https://doi.org/10.1021/acsnanoscienceau.5c00035 | `ng5c00035_si_002.xlsx` |

## Reproducibility and licensing records

- `REPRODUCIBILITY.md`: commands, observed CI environment, source checksums, result verification and release gates.
- `SOURCE_DATA_LICENSES.md`: publisher-by-publisher licence evidence and redistribution restrictions.
- `requirements-ci-lock.txt`: exact package versions observed in the successful primary H1 CI run.

## Requirements

Use Python 3.12 (the original run log reports Python 3.12.3). Install the packages with:

```bash
python -m pip install -r requirements.txt
```

The Vaferi and Dechakupt parsers also require `pdftotext` (Poppler) and `pandoc` on the system PATH, respectively.

## Extract the source tables

Run these commands from the repository root:

```bash
python parse_vaferi.py
python parse_dechakupt.py
python parse_park.py
```

The parsers expect the source files in `data/raw/` and write:

- `data/vaferi_migration_data.csv` (1,847 rows)
- `data/dechakupt_antimicrobial_data.csv` (199 rows)
- `data/park_cytotoxicity_data.csv` (637 rows)

Each parser checks expected row counts (and, where coded, additional structure checks) and stops if its extraction checks fail.

## Run the original H1 protocol

From the repository root:

```bash
python mtl_manuscript_protocol.py 20
python analyze_results.py
```

The current original script writes `results/results_manuscript_protocol.json`; the analysis script reads that path and writes `results/summary_statistics.json`. However, the repository currently commits `results_manuscript_protocol.json` and `summary_statistics.json` at the repository root, not under `results/`. Those root-level JSON files are therefore not at the paths expected by the current scripts and should be treated as legacy/archived outputs until their generating code version is identified.

**Reproducibility status:** the root-level public summary statistics do not match the H1 values in the latest manuscript. The current code and committed result files are not a verified, version-matched reproduction package. Do not treat the root-level JSON files as outputs of the current scripts or replace manuscript values with them.

## Run the revised H1 protocol (reproduced in CI; manuscript-aligned H1 values)

The revised scripts use a separate preprocessing and checkpoint-selection procedure. They are kept separate so that the original protocol and its outputs are not overwritten. The 20-repeat exact-grouping run completed successfully in GitHub Actions workflow run `46933676083` on 2 December 2026. Its archived summary statistics match the primary H1 results reported in the revised manuscript. The revised protocol supports two antimicrobial grouping modes: `exact` (all 21 experimental inputs; 122 groups) and `synthesis` (x1-x16; 20 groups).

```bash
python mtl_manuscript_protocol_revised.py 20
python analyze_results_revised.py

# Optional sensitivity: hold out complete synthesis profiles
python mtl_manuscript_protocol_revised.py 20 --antimicrobial-grouping synthesis
python analyze_results_revised.py results/results_manuscript_protocol_revised_synthesis_grouped.json
```

The revised protocol creates `results/` if needed and writes `results/results_manuscript_protocol_revised.json`; the revised analysis script reads it and writes `results/summary_statistics_revised.json`. For synthesis grouping, the run and analyzer use the separate `*_synthesis_grouped.json` files.

**Dechakupt grouping definition checked against the source article:** Table 1 of Dechakupt et al. identifies `x1`–`x16` as AgNP synthesis features and `x17`–`x21` as ZOI-test features. Specifically, `x1`–`x6` are numerical synthesis settings (duration, capping-agent concentration, temperature, synthesis scale, precursor concentration, and reducing-agent quantity); `x7`–`x16` are categorical synthesis settings (synthesis steps, external energy, stirring, capping-agent class and identity, reagent order, treatment, reducing-agent source, reducing-agent class and identity). The five ZOI-test variables are exposure dose (`x17`), exposure duration (`x18`), microbial species (`x19`), culture medium (`x20`), and microorganism type (`x21`). The revised parser preserves the source's numeric-coded categorical columns as categorical inputs; the model's numeric/categorical feature lists match this published classification. The synthesis-profile sensitivity therefore groups by the 16 synthesis-setting variables and allows ZOI-test conditions to vary within a synthesis profile. This is a deliberately stricter held-out-profile test, but it leaves only 20 unique profiles (three test profiles per repeat on average), so its estimate is imprecise.

**Park preprocessing and split logic (revised on this audit branch):** the revised script maps a blank `Doping Ratio(%)` to 0 only when `Doping` is also blank; parses slash-separated ratios only when the component count matches the listed dopant-element count; and reserves all formulations associated with cell lines represented by at most two formulations for training. Inspection of the Park source spreadsheet confirmed 637 rows, 110 cell lines, 370 jointly blank `Doping`/`Doping Ratio(%)` entries, 49 slash-separated ratio rows, 387 raw formulation groups, 68 rare cell lines (89 rows), 58 formulations associated with those rare lines (132 rows total), and no mismatched slash-component counts. The revised code treats Dechakupt `x7`–`x16` and `x19`–`x21` as categorical features and the remaining specified inputs as numeric. Workflow run `46933676083` completed source extraction, structural checks, compilation and the primary 20-repeat exact-condition H1 analysis successfully. Its uploaded artifact contains the exact-condition JSON results, summary statistics, Python/package environment and SHA-256 hashes for the three supplementary inputs. The earlier workflow artifact does not contain synthesis-profile outputs. A separate synthesis-grouping workflow job is now defined in the updated audit-branch workflow; its new run and artifact must complete successfully before synthesis results are treated as reproduced. Values reported in earlier project notes remain provisional until their matching split-level JSON and summary are regenerated and independently checked.

### Results from the successful 20-repeat CI run (1 December 2026)

For the `exact` antimicrobial grouping (122 groups), the revised run returned the following single-task / multi-task mean RMSE values: migration proxy 0.6361 / 0.6952 (Δ +0.0591; 95% CI −0.0161 to +0.1343; Holm-adjusted Nadeau–Bengio p = 0.350); cytotoxicity 0.9056 / 0.8940 (Δ −0.0116; 95% CI −0.0717 to +0.0485; adjusted p = 0.858); and antimicrobial activity 2.3757 / 2.1192 (Δ −0.2565; 95% CI −0.9209 to +0.4079; adjusted p = 0.858). All three corrected confidence intervals include zero. These values reproduce the H1 means and dependence-corrected inferential conclusions reported in the revised manuscript; they do not establish equivalence or external validity.

**Synthesis-profile grouping status:** the 2 December 2026 artifact for workflow run `46933676083` contains only the exact-condition H1 outputs; it does not contain the synthesis-profile JSON or summary. Therefore the synthesis-profile sensitivity is **not verified by this archived CI artifact**. Values reported in earlier project notes (migration Δ +0.1261; cytotoxicity Δ +0.0556; antimicrobial Δ +1.1468; Holm-adjusted Nadeau–Bengio p = 0.7395) remain provisional until the matching split-level JSON and summary are regenerated, archived and independently checked. Do not describe this sensitivity as CI-completed on the basis of run `46933676083`.

## Status of the 15 one-factor sensitivity comparisons in manuscript Table 3

**Not yet reproduced by the current repository workflow.** The archived 2 December 2026 CI artifact confirms the primary revised H1 protocol (20 repeats, exact antimicrobial conditions). Although the workflow definition includes a separate synthesis-profile grouping step, the archived artifact does not contain its output; that step is therefore not verified by this run. The workflow does not execute the five one-factor configurations (longer training, wider trunk, sample-size weighting, GradNorm weighting, and task-adapter bias) or generate the 15 task-by-configuration comparisons currently shown in manuscript Table 3. The repository currently contains no versioned script or result artifact that independently reproduces those 15 values. Accordingly, the Table 3 numbers and its Holm adjustment cannot be described as independently verified from this repository at present. They should be retained only if the original configuration-specific scripts, split-level predictions/results, and analysis code can be recovered and rerun; otherwise, remove the unsupported numerical table or replace it with a clearly labelled planned/untested sensitivity analysis. A further configuration mismatch requires resolution: the manuscript describes the first sensitivity as a 2,000-epoch cap and reports selected-epoch summaries under that cap, whereas the current revised H1 script defines `EPOCHS = 1000`. The current CI run therefore cannot reproduce the 2,000-epoch sensitivity row as described. The manuscript's 2,000-epoch wording must not be silently changed to 1,000, nor the code changed to 2,000, without recovering the exact original run configuration and split-level outputs.

## Newly specified sensitivity reruns (prospective; execution pending)

The protocol in `SENSITIVITY_PROTOCOL_NEW.md` defines five one-factor analyses using
20 fixed split seeds (1000–1019), matched single-task comparators, per-split test
predictions, selected epochs, and a single Holm family across all 15 task-by-configuration
tests. These are newly specified operational definitions, not a reconstruction of the
historical Table 3 implementation.

The new `run_sensitivity_analysis.py` runner implements the five configurations:
`long_training`, `wide_trunk`, `sample_size`, `gradnorm`, and `task_adapter`.
It records the configuration, group split memberships, test row indices, test group
identifiers, predictions, actual values, selected epochs, and (for GradNorm) epoch-level
task weights and shared-trunk gradient norms. `analyze_sensitivity_results.py` combines
the 15 dependence-corrected Nadeau–Bengio tests and applies one Holm correction family.
The GitHub Actions workflow now defines a five-configuration matrix and a pooled analysis
job. The code and workflow have been committed, but no successful run/artifacts have yet
been verified. Do not cite numerical sensitivity results until all five jobs and the
pooled analysis complete and their artifacts are checked. These prospective results
must not be described as reproducing the former Table 3.

## Scope and limitations

The pilot evaluates hard parameter sharing across three proxy tasks: conventional small-molecule food-contact partitioning, nanoparticle cytotoxicity and AgNP antimicrobial activity. None of the three datasets contains direct nanoparticle migration outcomes. The pilot therefore does not validate a nanoparticle-migration predictor.

The pilot does not implement the proposed direct-migration physics penalty. Conformal calibration and active learning are not part of the H1 experiment. The successful CI run verifies this revised implementation and its current extracted inputs; it does not independently validate the scientific appropriateness of every preprocessing decision or provide external validation. Park formulation grouping deliberately preserves the raw ratio strings used for the manuscript's 387 groups; numeric canonicalisation of the ratio values yields 383 groups, so the grouping convention must remain explicit. The analyses are internal repeated hold-out tests, not external validation.

## License

Code: MIT (see `LICENSE`). This license covers the code only, not the source datasets or publisher supplementary materials.
