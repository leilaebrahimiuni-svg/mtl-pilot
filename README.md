# H1 task-sharing pilot and reproducibility record

This repository contains project-authored code and audit documentation for the preliminary hard-parameter-sharing experiment (H1) in the manuscript:

*Toward Multi-Task Prediction of Nanoparticle Migration and Toxicity in Food-Contact Packaging: A Proxy-Task Framework Proposal and Preliminary Task-Sharing Test.*

**Scope warning:** the three H1 tasks are proxies: conventional small-molecule food-contact partitioning, nanoparticle cytotoxicity and AgNP antimicrobial activity. None is a direct nanoparticle-migration endpoint. The repository does not validate a nanoparticle-migration predictor, H2 transport penalty, H3 migration-specific uncertainty calibration, H4 active learning or external validity.

## Current verified run status (7 December 2026)

The current audit branch contains the revised scripts and the following successful GitHub Actions runs:

| Analysis | Workflow run | Result |
|---|---:|---|
| Primary H1, 20 exact-condition grouped splits | [46933676083](https://github.com/leilaebrahimiuni-svg/mtl-pilot/actions/runs/46933676083) | Successful; aggregate values match the revised manuscript's primary H1 results |
| Antimicrobial synthesis-profile grouping | [46935155607](https://github.com/leilaebrahimiuni-svg/mtl-pilot/actions/runs/46935155607) | Successful; separate exploratory analysis |
| Five newly specified one-factor sensitivities and pooled 15-test Holm analysis | [46935155607](https://github.com/leilaebrahimiuni-svg/mtl-pilot/actions/runs/46935155607) | All five configurations and pooled analysis successful |

The persistent aggregate record is [results/verified_aggregate_summaries.json](results/verified_aggregate_summaries.json). It contains the primary H1 estimates, the separate synthesis-profile sensitivity, and the 15 newly executed task-by-configuration sensitivity comparisons.

**Important distinction:** the five new sensitivity configurations are explicitly specified prospective reruns. They are not claimed to reproduce the undocumented historical implementations behind the earlier manuscript Table 3. Their protocol is in SENSITIVITY_PROTOCOL_NEW.md. All 15 Holm-adjusted p-values are 1.0 and all reported 95% confidence intervals include zero; none establishes a statistically detectable improvement.

## Repository layout

All project Python scripts are in the repository root, not in src/:

- parse_vaferi.py, parse_park.py, parse_dechakupt.py: source-table extraction;
- mtl_manuscript_protocol_revised.py, analyze_results_revised.py: revised H1 protocol and analysis;
- run_sensitivity_analysis.py, analyze_sensitivity_results.py: five prospective sensitivity configurations and pooled analysis;
- REPRODUCIBILITY.md: exact run provenance, inputs, environment and reproduction steps;
- SOURCE_DATA_LICENSES.md: third-party data provenance and licence boundaries;
- MANUSCRIPT_CORRECTIONS_AUDIT.md: manuscript correction history and interpretation safeguards.

## Reproducing the analyses

Use Python 3.12 and install the locked environment:

    python -m pip install -r requirements-ci-lock.txt

The parsers also require Poppler (pdftotext) and Pandoc. Obtain the original supplementary files from the publisher records listed in SOURCE_DATA_LICENSES.md, place unchanged copies under data/raw/ using the exact filenames in REPRODUCIBILITY.md, and run:

    python parse_vaferi.py
    python parse_park.py
    python parse_dechakupt.py

Then run the revised primary H1 analysis:

    python mtl_manuscript_protocol_revised.py 20
    python analyze_results_revised.py

Run the synthesis-profile sensitivity separately:

    python mtl_manuscript_protocol_revised.py 20 --antimicrobial-grouping synthesis
    python analyze_results_revised.py results/results_manuscript_protocol_revised_synthesis_grouped.json

Run all five newly specified sensitivity configurations and pool the 15 comparisons:

    for config in long_training wide_trunk sample_size gradnorm task_adapter; do
      python run_sensitivity_analysis.py 20 --sensitivity-config "$config" --output-prefix results/sensitivity
    done
    python analyze_sensitivity_results.py

The fixed split seeds are 1000–1019. The pooled analysis applies one Holm correction family across the 15 task-by-configuration Nadeau–Bengio tests. See the protocol file for the exact operational definition of each configuration.

## Data and licensing

The publisher supplementary files are third-party materials, not MIT-licensed project code. The parser-generated CSVs are not committed as extracted datasets. The MIT licence in this repository applies only to project-authored code. The individual source-file conditions and remaining file-specific checks are recorded in SOURCE_DATA_LICENSES.md. Do not place publisher PDFs, spreadsheets, DOCX files or extracted CSVs into a DOI archive without a separate file-specific licence review.

The old root-level summary_statistics.json and results_manuscript_protocol.json are legacy outputs and do not represent the revised H1 results. Do not cite them. Use only results/verified_aggregate_summaries.json for the aggregate results reported in the revised manuscript.

## Release status

The audit branch and its aggregate result record are public. The full split-level run files, environment freezes and input checksums are preserved in the GitHub Actions artifacts linked above; Actions artifacts are retention-limited and should be downloaded and archived before expiry. No DOI or permanent repository archive has yet been created. The PR targeting main remains separate from the default branch; this audit work does not change main.
