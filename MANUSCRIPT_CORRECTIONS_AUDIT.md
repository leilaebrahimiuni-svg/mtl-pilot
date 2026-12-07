# Manuscript correction record — sensitivity-analysis audit

Status: editorial correction specification; this file does not claim that the Word manuscript has been edited or that new sensitivity runs have been executed.

## Decision on the former Table 3

Remove the numerical five-configuration sensitivity table and its associated selected-epoch claims from the manuscript version prepared for submission. The current repository snapshot and CI artifacts do not contain version-matched code, configuration files, split-level predictions, or analysis outputs for the five reported configurations. The available H1 script sets a 1,000-epoch cap, whereas the manuscript describes 2,000 epochs for the longer-training configuration. The historical implementations of sample-size weighting, GradNorm, and task-adapter bias are not recoverable from the available code.

This is an auditability conclusion, not proof that the analyses were never run. Do not replace the old values with estimates or fabricate rerun results.

## Replacement text for the Abstract

We tested hard parameter sharing on three proxy datasets. Across 20 repeated internal group-aware hold-out splits, dependence-corrected, Holm-adjusted mean paired changes in test RMSE (multi-task minus single-task) were +0.059 log10 K (95% CI −0.016 to +0.134; p = 0.350), −0.012 pIC50 (−0.072 to +0.049; p = 0.858) and −0.256 mm (−0.921 to +0.408; p = 0.858), respectively. The five one-factor sensitivity configurations previously reported in an earlier manuscript version could not be independently reproduced from the currently available repository and run artifacts, and their numerical results are therefore not presented as verified findings. These primary results do not establish equivalence or absence of harm.

## Replacement text for Section 4.6

### 4.6 Sensitivity analyses

Five one-factor sensitivity configurations were described in an earlier manuscript version: a 2,000-epoch training cap, a wider shared trunk, sample-size weighting, GradNorm weighting, and a task-specific adapter bias. However, the currently available repository snapshot does not contain a version-matched implementation, configuration records, or split-level outputs for these analyses. In addition, the available H1 script specifies a 1,000-epoch cap, which conflicts with the 2,000-epoch description of the longer-training configuration. The operational definitions of the weighting methods and adapter implementation could not be recovered from the available code. Accordingly, the earlier numerical sensitivity table and selected-epoch summaries are not treated as independently verified results and are omitted from the quantitative findings in this version. This does not establish that the analyses were never run; it indicates that the evidence required to audit and reproduce them was unavailable. A prospective protocol has been documented separately for a new rerun. Its definitions are new operational choices and must not be represented as the undocumented historical implementation.

## Replacement text for the relevant Discussion paragraph

The primary dependence-corrected comparisons did not detect a difference between hard parameter sharing and the matched single-task models, but the confidence intervals are too wide to establish equivalence. For the migration proxy, multi-task RMSE was higher in 14 of 20 primary splits; the exploratory Wilcoxon result is not confirmatory because repeated splits are dependent. The five numerical one-factor sensitivity results reported in an earlier version are not retained as verified evidence because their implementation and split-level outputs could not be independently audited. The newly documented sensitivity protocol is prospective and does not reproduce the undocumented historical runs. The antimicrobial synthesis-profile grouping analysis is a separate exploratory analysis with only 20 groups and correspondingly imprecise estimates. These results do not support a general claim that multi-task learning improves prediction across the three proxy tasks.

## Replacement text for Limitations

The study uses proxy tasks rather than direct nanoparticle-migration outcomes. The available repository does not contain a reproducible implementation and split-level outputs for the five one-factor sensitivity analyses previously reported; those numerical results are therefore not treated as verified evidence. A prospective protocol has been documented, but its implementation and execution remain pending. The proposed direct-migration physics penalty was not implemented. Conformal calibration and active learning were not part of the H1 experiment; no corresponding H3/H4 result files or verified execution record are available in the audited materials. There is no external validation of a nanoparticle-migration predictor.

## Replacement text for the Conclusion

This study presents a framework proposal and a bounded task-sharing test using three proxy datasets; it does not present a validated nanoparticle-migration predictor. The primary H1 analysis found no statistically detectable benefit of hard parameter sharing after dependence correction and multiplicity adjustment, while the confidence intervals do not establish equivalence or rule out negative transfer. The five one-factor sensitivity results previously reported could not be independently reproduced from the available repository and are not treated as verified findings. The proposed migration-specific physics, uncertainty-calibration, and active-learning components require implementation and prospective evaluation using harmonised direct nanoparticle-migration data.

## Data Availability correction

The available repository contains the revised H1 scripts and CI artifacts for the primary exact-condition analysis and the separate antimicrobial synthesis-profile grouping sensitivity. It does not contain a version-matched implementation or split-level outputs for the five one-factor sensitivity configurations previously tabulated in the manuscript; those numerical results are therefore not claimed as independently reproducible here. Historical H3 proxy outputs are present in the audit record, but the v3 results report infinite 90% and 95% interval widths and an infinite OOD threshold in every repeat; the nominal 100% coverage is therefore not evidence of useful or valid calibration. H4 active learning was not executed. Neither H3 nor H4 should be described as a successful, validated component of the H1 experiment. No complete public reproducibility package with a persistent identifier is currently available.

## Required structural edits in the Word manuscript

1. Delete the old numerical five-configuration Table 3, including its caption and footnotes.
2. Remove the selected-epoch summary associated with the 2,000-epoch run.
3. Renumber the following hypotheses/status table and all in-text references.
4. Remove claims that all 15 sensitivity comparisons had Holm-adjusted p = 1.000 and confidence intervals including zero.
5. Retain the primary H1 exact-grouping results and the separately labelled antimicrobial synthesis-profile sensitivity; do not conflate them.
6. Search the entire manuscript for “five one-factor”, “GradNorm”, “adapter”, “2,000-epoch”, “15 comparisons”, and “p = 1.000” to ensure no unsupported completed-analysis claims remain.
7. Before submission, reconcile every numerical statement in the Word file with the versioned H1 CI artifact and this audit record.

## Prospective rerun

The prospective definitions are recorded in `SENSITIVITY_PROTOCOL_NEW.md`. They are not historical settings. Do not populate a replacement sensitivity table until all five configurations have been implemented, all 20 paired splits have completed, the raw split-level outputs and manifests have been archived, and the 15-test Holm correction has been independently checked.


---

## Addendum — 7 December 2026: prospective sensitivity reruns completed

The earlier sections above document the audit status and editorial decisions at the time they were written. The prospective reruns have since been executed successfully and are no longer pending.

GitHub Actions workflow run 46935155607, commit 857fb7f7c49a82946e59801eb86434b7f6514093, completed:
- the antimicrobial synthesis-profile grouping sensitivity;
- all five newly specified one-factor sensitivity configurations (long_training, wide_trunk, sample_size, gradnorm and task_adapter);
- the pooled analysis of all 15 task-by-configuration comparisons using one Holm correction family.

The aggregate results are committed in results/verified_aggregate_summaries.json. All 15 Holm-adjusted p-values equal 1.0 and all 15 reported 95% confidence intervals include zero. No sensitivity configuration demonstrated a statistically detectable improvement.

These newly executed configurations remain distinct from the undocumented historical Table 3 implementations. Their results may be reported only as a newly specified sensitivity analysis, with the operational definitions in SENSITIVITY_PROTOCOL_NEW.md. They must not be described as reproducing the historical values or selected-epoch summaries.

The earlier Data Availability correction is superseded as to the availability of sensitivity outputs. The audit branch now contains the revised H1 scripts, the prospective sensitivity runner and pooled analyzer, and a persistent aggregate results file. Full split-level JSON outputs, runtime freezes and source-input hashes are retained in GitHub Actions artifacts for runs 46933676083 and 46935155607; these artifacts are retention-limited. No DOI or permanent archive has yet been created.

The primary H1 run 46933676083 and later synthesis/sensitivity run 46935155607 are both successful. The later branch commit did not modify the revised primary H1 protocol or analysis scripts; it added the prospective sensitivity implementation/workflow and documentation. The main branch has not been changed by this audit update.
