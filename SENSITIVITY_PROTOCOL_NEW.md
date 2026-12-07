# New, explicitly specified one-factor sensitivity protocol

Status updated 7 December 2026: all five configurations were executed successfully in GitHub Actions workflow run 46935155607 (commit 857fb7f7c49a82946e59801eb86434b7f6514093), and the pooled 15-test analysis completed. The aggregate outputs are committed in results/verified_aggregate_summaries.json. The run artifacts contain split-level JSON, runtime freezes and source-input hashes. This protocol is a prospective, reproducible re-analysis. It is **not** a reconstruction of the undocumented original runs behind the earlier manuscript Table 3.

## Shared evaluation design

- Use the revised H1 source extraction, preprocessing, task definitions, group assignments, and 20 fixed split seeds (1000–1019).
- Preserve the same train/validation/test group assignments across all five configurations and their matched single-task / multi-task comparisons.
- Fit feature transformations on training rows only. Select checkpoints using validation data only. Evaluate test data once after checkpoint selection.
- Report per-split predictions and RMSE, selected epochs, split manifests, configuration parameters, software versions, and hashes of input CSVs.
- Define ΔRMSE as multi-task minus single-task. Apply the Nadeau–Bengio correction using the observed test/train group ratio for each split. Apply Holm correction across all 15 task-by-configuration tests (one family, not five separate families).
- The repeated splits are dependent and are not independent replications.

## Configuration definitions

Each item changes one factor relative to the revised H1 baseline (trunk width 24, 1,000-epoch cap, equal task-loss weights, no task adapter).

1. **Longer training**: increase the epoch cap to 2,000; retain width 24 and equal task weights. Both single-task and multi-task models receive the same cap and validation checkpoint-selection rule. Record the selected epoch in every split.
2. **Wider trunk**: increase both shared-trunk hidden layers from width 24 to 48; retain the 1,000-epoch cap and equal task weights. Apply the same width to the private trunk in the matched single-task comparator.
3. **Sample-size weighting**: for the multi-task model, set each task's loss weight proportional to its number of training rows in that split, then normalize the three weights to sum to 3. Thus w_i = 3*n_i/sum(n_j). The single-task comparator has weight 1. This is an explicit row-count weighting definition; it may differ from any undocumented original implementation.
4. **GradNorm weighting**: initialize all task weights to 1 and normalize them to sum to 3 after each update. Use the standard GradNorm objective with alpha=0.5, initial task losses measured at the first optimization step, and gradient norms measured on the shared trunk parameters. Update task weights with a separate Adam optimizer (learning rate 0.025), then renormalize to sum to 3. Model parameters continue to use the baseline Adam settings. The single-task comparator has weight 1. Log task weights and gradient norms per epoch. This is a fully specified implementation choice, not evidence of the settings used in the undocumented original runs.
5. **Task-adapter bias**: add a trainable task-specific bias vector of length 24 to the final shared-trunk representation immediately before the task-specific output head. Initialize the vectors to zero. For parameter-count matching, add an analogous length-24 bias vector to the final hidden representation of each private single-task trunk. Keep width 24, 1,000 epochs and equal task weights. This is a limited additive adapter, not a general adapter network.

## Executed results and interpretation

All five configurations completed 20 fixed splits. The pooled analysis applied one Holm correction family across all 15 task-by-configuration Nadeau–Bengio tests. All 15 Holm-adjusted p-values were 1.0 and all 15 reported 95% confidence intervals included zero. No configuration demonstrated a statistically detectable improvement over its matched single-task comparator. The numerical results are in results/verified_aggregate_summaries.json.

The earlier historical Table 3 values remain unaudited and must not be substituted with these new values. If the new results are included in the manuscript, label them as newly executed sensitivity analyses and report the operational definitions above.

## Reporting and interpretation safeguards

- Do not describe the new values as reproducing the old Table 3.
- A non-significant result does not establish equivalence or absence of negative transfer.
- The antimicrobial synthesis-profile grouping experiment is a separate exploratory analysis and is not part of these 15 comparisons.
- The complete split-level JSON, runtime and checksum files are available in the linked GitHub Actions artifacts for run 46935155607. These artifacts have finite retention; archive them before expiry for long-term preservation.
