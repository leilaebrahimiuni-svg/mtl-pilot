# Reproducibility and release record

Audit update: 7 December 2026. This document supersedes the earlier status text in this file.

## Scope and scientific boundary

The executed analyses are an H1 hard-parameter-sharing comparison on three proxy datasets: conventional small-molecule food-contact partitioning, nanoparticle cytotoxicity and AgNP antimicrobial activity. The partitioning task is not nanoparticle migration. No direct nanoparticle-migration predictor is trained or externally validated. H2 transport-informed migration modelling, H3 migration-specific uncertainty calibration and H4 active learning were not implemented or validated by these runs.

## Successful, version-traceable workflow runs

### Primary H1 exact-condition grouping

- Workflow run: 46933676083
- Workflow commit: ef3bf2eccb71a909c78a4c851fd853821d7bc8f7
- Branch: audit/readme-root-paths-2026-12-01
- Artifact: h1-revised-smoke-results
- Artifact ID: 15636921117
- Artifact SHA-256: 1673ab13c7e87d1e5a5454a854c6d468858b1c44059a4ea86a8ede0b1d033ac5
- Retention expiry reported by GitHub: 16 December 2026

The artifact contains the 20-repeat exact-grouping split-level JSON, aggregate summary, Python/package environment and source-input checksums. Independent recalculation of the split-level results matched the aggregate values below.

| Task | Single-task RMSE mean ± SD | Multi-task RMSE mean ± SD | Δ (MTL − STL) | 95% CI for Δ | Holm-adjusted Nadeau–Bengio p |
|---|---:|---:|---:|---:|---:|
| Partition-coefficient proxy (log10 K) | 0.6361 ± 0.0907 | 0.6952 ± 0.1010 | +0.0591 | [−0.0161, +0.1343] | 0.3501 |
| Cytotoxicity (pIC50) | 0.9056 ± 0.1035 | 0.8940 ± 0.1125 | −0.0116 | [−0.0717, +0.0485] | 0.8581 |
| Antimicrobial exact condition (mm) | 2.3757 ± 0.5334 | 2.1192 ± 0.5340 | −0.2565 | [−0.9209, +0.4079] | 0.8581 |

The multi-task model had higher RMSE in 14/20 partition-proxy, 7/20 cytotoxicity and 6/20 antimicrobial splits. All corrected confidence intervals include zero. These findings do not establish equivalence or rule out negative transfer.

### Separate antimicrobial synthesis-profile grouping

- Workflow run: 46935155607
- Workflow commit: 857fb7f7c49a82946e59801eb86434b7f6514093
- Artifact: h1-synthesis-grouping-rerun
- Artifact ID: 15637236592
- Artifact SHA-256: 31b3eec7eeb2463fa985f1436d1cc0a9b13045c94ea2035911d8f5a8b18fc5c4
- Pooled summary artifact: h1-sensitivity-pooled-summary, ID 15637326887, SHA-256 caa4a4446ae22a44127257841803f59b30dd05d733438f654132d2076f336968
- GitHub retention expiry reported: 2 March 2027

This separate exploratory analysis groups the antimicrobial data into 20 synthesis profiles defined by x1–x16; the test-condition variables x17–x21 may vary within a profile. It is not part of the five sensitivity configurations and is not external validation.

| Task | Single-task RMSE mean ± SD | Multi-task RMSE mean ± SD | Δ (MTL − STL) | 95% CI for Δ | Holm-adjusted Nadeau–Bengio p |
|---|---:|---:|---:|---:|---:|
| Partition-coefficient proxy | 0.6361 ± 0.0907 | 0.7622 ± 0.2211 | +0.1261 | [−0.0946, +0.3467] | 0.7395 |
| Cytotoxicity | 0.9056 ± 0.1035 | 0.9612 ± 0.1413 | +0.0556 | [−0.0700, +0.1812] | 0.7395 |
| Antimicrobial synthesis-profile grouping | 6.0603 ± 2.9561 | 7.2071 ± 3.5057 | +1.1468 | [−1.6784, +3.9719] | 0.7395 |

The sparse 20-profile grouping produces imprecise estimates. The Holm-adjusted Nadeau–Bengio p-values are from the three-task family for this separate analysis. Do not conflate this exploratory sensitivity with the primary exact-condition H1 test.

### Five newly specified sensitivity configurations

The same workflow run 46935155607 successfully executed all five configurations and the pooled 15-test analysis:

- long_training — artifact ID 15634878572; SHA-256 e343d3239c3f0127610df08c45a77a6be6c2ee00e03259c9ef24b9cf5ebb52b9
- sample_size — artifact ID 15635229292; SHA-256 8b71499e53df8aa346f240fdc6dbe0736429a2f67eba248eb73c3b2c3b88c6e5
- gradnorm — artifact ID 15635253382; SHA-256 4a26f53bd8e7cd2ad2418d43dabb38ea98cbaf1ff1edd9dee6fb1209e82ac93c
- wide_trunk — artifact ID 15635588916; SHA-256 e9cdf1d1c0c7afbf13ef59975bb19abbe716ac192d0ab7941a29159af7d492c1
- task_adapter — artifact ID 15636083951; SHA-256 0bbc19a7ef9332190c3dbbe83438a7d969e006207ffd24cf92b350c606756720
- pooled 15-test summary — artifact ID 15637326887; SHA-256 caa4a4446ae22a44127257841803f59b30dd05d733438f654132d2076f336968

Each configuration used the fixed seeds 1000–1019. The pooled analysis used one Holm family across the 15 task-by-configuration Nadeau–Bengio tests. All 15 Holm-adjusted p-values equal 1.0 and all 15 reported 95% confidence intervals include zero. No configuration demonstrates a statistically detectable improvement.

**Historical distinction:** these are newly specified operational analyses defined in SENSITIVITY_PROTOCOL_NEW.md. They do not reproduce the undocumented historical implementations behind the earlier manuscript Table 3. The earlier values and selected-epoch claims must not be presented as reproduced. If the new sensitivity results are included in the manuscript, the table and text must explicitly identify them as newly executed analyses and use the committed aggregate JSON values.

## Persistent aggregate results

The verified aggregate values from all three analyses are committed in results/verified_aggregate_summaries.json. That file is the stable aggregate reference for the manuscript. The complete split-level JSON files, runtime freezes and input checksums are currently available as GitHub Actions artifacts linked above. Actions artifacts are retention-limited; download and archive them before their expiry if long-term preservation of split-level traces is required.

The original exact-grouping artifact is from commit ef3bf2e. A comparison of that commit with the later workflow commit 857fb7f shows 23 later commits, but the revised H1 protocol and analysis scripts were unchanged in that comparison; the later changes added the sensitivity runner/workflow and documentation. The separate synthesis and sensitivity runs use commit 857fb7f.

## Source inputs and environment

The primary run recorded these SHA-256 hashes:

    d505a61dfc7014f76040d022d1aac3c95c3a233e3790dccf86120f3304aeca7f  41598_2025_92459_MOESM1_ESM.pdf
    e9129a419f68043f31337f046decb431371d550dee8cd9982ccb51772b42da43  ng5c00035_si_002.xlsx
    037bf5cbf58efab8a3e033162e5a349c796fd6f0be577fbb5c596af8e4171be3  1-s2.0-S2666534426000061-mmc1.docx

Observed primary-run environment: Python 3.12.16; package versions are pinned in requirements-ci-lock.txt. The parsers additionally require Poppler (pdftotext) and Pandoc.

Obtain unchanged publisher supplementary files from their publisher records in SOURCE_DATA_LICENSES.md and place them under data/raw/ with the exact filenames above. Run all commands from the repository root:

    python -m pip install -r requirements-ci-lock.txt
    python parse_vaferi.py
    python parse_park.py
    python parse_dechakupt.py
    python mtl_manuscript_protocol_revised.py 20
    python analyze_results_revised.py

For synthesis-profile grouping:

    python mtl_manuscript_protocol_revised.py 20 --antimicrobial-grouping synthesis
    python analyze_results_revised.py results/results_manuscript_protocol_revised_synthesis_grouped.json

For the five prospective sensitivity configurations:

    for config in long_training wide_trunk sample_size gradnorm task_adapter; do
      python run_sensitivity_analysis.py 20 --sensitivity-config "$config" --output-prefix results/sensitivity
    done
    python analyze_sensitivity_results.py

## Licensing and publication boundary

The MIT licence applies only to project-authored code. Publisher supplementary materials are third-party content and are governed by their own licence notices. The source-file audit and remaining SI-level verification items are recorded in SOURCE_DATA_LICENSES.md. The extracted CSVs are not committed as public datasets. Do not include publisher PDFs, spreadsheets, DOCX files or extracted CSVs in a DOI archive without a file-specific licence review. Review model outputs for source-data disclosure before any archival deposit.

The repository currently contains unmodified publisher source files at its root; their licence is not changed by the repository MIT licence. Deleting them in a later commit would not erase them from Git history. A history rewrite/purge is a separate action and has not been performed.

## Release status

The audit branch contains versioned code, documentation and aggregate results. It is materially more reproducible than the previous repository snapshot, but no DOI or permanent archive has yet been created. The GitHub Actions artifacts containing split-level traces have finite retention. Before journal submission, archive those artifacts, rerun the workflows from the final manuscript-linked commit if the branch changes, and deposit the permitted code, protocol, environment manifest, checksums and aggregate outputs in a persistent repository. Update the manuscript Data Availability statement with the final DOI only after that deposit exists.
