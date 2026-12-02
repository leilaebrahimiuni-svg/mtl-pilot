"""Dependence-corrected analysis of the five prospective H1 sensitivity runs.

Reads one JSON file per configuration, calculates paired multi-minus-single RMSE
differences with Nadeau-Bengio correction, and applies Holm across all 15 tests.
"""
import json, glob
from pathlib import Path
import numpy as np
from scipy import stats

TASKS = ["migration", "cytotoxicity", "antimicrobial"]
CONFIGS = ["long_training", "wide_trunk", "sample_size", "gradnorm", "task_adapter"]

def holm(pvalues):
    p=np.asarray(pvalues,float); order=np.argsort(p); out=np.empty_like(p)
    running=0.0
    for rank,idx in enumerate(order):
        running=max(running,min(1.0,(len(p)-rank)*p[idx]))
        out[idx]=running
    return out.tolist()

all_results={}
pvals=[]; keys=[]
reference_splits=None
expected_params={
    "long_training":{"epoch_cap":2000,"task_encoder_width":16,"shared_trunk_width":24,"shared_trunk_layers":[24,24]},
    "wide_trunk":{"epoch_cap":1000,"task_encoder_width":16,"shared_trunk_width":48,"shared_trunk_layers":[48,48]},
    "sample_size":{"epoch_cap":1000,"task_encoder_width":16,"shared_trunk_width":24,"shared_trunk_layers":[24,24]},
    "gradnorm":{"epoch_cap":1000,"task_encoder_width":16,"shared_trunk_width":24,"shared_trunk_layers":[24,24]},
    "task_adapter":{"epoch_cap":1000,"task_encoder_width":16,"shared_trunk_width":24,"shared_trunk_layers":[24,24]}
}
for config in CONFIGS:
    path=Path(f"results/sensitivity_{config}.json")
    if not path.exists():
        raise FileNotFoundError(f"Missing sensitivity result file: {path}")
    payload=json.loads(path.read_text())
    if payload.get("configuration") != config:
        raise ValueError(f"{path}: configuration metadata mismatch")
    rows=payload["results"]
    if len(rows)!=20:
        raise ValueError(f"{path}: expected 20 split results, found {len(rows)}")
    if payload.get("seeds") != list(range(1000,1020)):
        raise ValueError(f"{path}: seed manifest differs from protocol")
    manifests=[r["split_info"] for r in rows]
    if reference_splits is None:
        reference_splits=manifests
    elif manifests != reference_splits:
        raise ValueError(f"{path}: split group manifests differ from the other sensitivity configurations")
    for i,row in enumerate(rows):
        params=row["configuration_parameters"]
        for key,value in expected_params[config].items():
            if params.get(key)!=value:
                raise ValueError(f"{path} split {i}: unexpected {key}={params.get(key)!r}; expected {value!r}")
        adapter_expected=(config=="task_adapter")
        if params.get("task_adapter")!=adapter_expected or params.get("task_adapter_bias_dim")!=(24 if adapter_expected else 0):
            raise ValueError(f"{path} split {i}: task-adapter implementation metadata mismatch")
        if params.get("sample_size_weighting")!=(config=="sample_size"):
            raise ValueError(f"{path} split {i}: sample-size weighting metadata mismatch")
        if config=="gradnorm" and (params.get("gradnorm_alpha")!=0.5 or params.get("gradnorm_weight_optimizer_lr")!=0.025):
            raise ValueError(f"{path} split {i}: GradNorm hyperparameter metadata mismatch")
        for task in TASKS:
            ntest=row["split_info"][task]["n_test_rows"]
            if len(row["test_row_indices"][task])!=ntest:
                raise ValueError(f"{path} split {i} {task}: test row-index count mismatch")
            for model in ["single","multi","gbr"]:
                if len(row["test_predictions"][model][task])!=ntest:
                    raise ValueError(f"{path} split {i} {task} {model}: prediction length mismatch")
        if config=="sample_size":
            n=np.asarray([row["split_info"][t]["n_train_rows"] for t in TASKS],float)
            expected=3.0*n/n.sum()
            if not np.allclose(row["task_weights_at_best_epoch"],expected,rtol=1e-8,atol=1e-8):
                raise ValueError(f"{path} split {i}: selected-checkpoint sample-size weights do not match training-row counts")
        elif config=="gradnorm":
            if len(row.get("gradnorm_log",[]))!=1000:
                raise ValueError(f"{path} split {i}: GradNorm log must contain 1000 epochs")
            weights=np.asarray(row["task_weights_at_best_epoch"],float)
            final_weights=np.asarray(row["task_weights_final"],float)
            if (not np.isfinite(weights).all() or np.any(weights<=0) or not np.isclose(weights.sum(),3.0)
                    or not np.isfinite(final_weights).all() or np.any(final_weights<=0) or not np.isclose(final_weights.sum(),3.0)):
                raise ValueError(f"{path} split {i}: invalid GradNorm task weights")
        elif (not np.allclose(row["task_weights_final"],np.ones(3))
                or not np.allclose(row["task_weights_at_best_epoch"],np.ones(3))):
            raise ValueError(f"{path} split {i}: equal-weight configuration has non-unit task weights")
    all_results[config]={}
    for task in TASKS:
        single=np.asarray([r["single"][task] for r in rows],float)
        multi=np.asarray([r["multi"][task] for r in rows],float)
        delta=multi-single
        ratios=np.asarray([r["split_info"][task]["test_train_group_ratio"] for r in rows],float)
        correction=1.0/len(rows)+float(ratios.mean())
        se=float(np.sqrt(correction*np.var(delta,ddof=1)))
        half=float(stats.t.ppf(.975,df=len(rows)-1)*se)
        p=float(2*stats.t.sf(abs(delta.mean()/se),df=len(rows)-1)) if se>0 else (1.0 if delta.mean()==0 else 0.0)
        all_results[config][task]={
            "single_mean_rmse":float(single.mean()),"single_sd":float(single.std(ddof=1)),
            "multi_mean_rmse":float(multi.mean()),"multi_sd":float(multi.std(ddof=1)),
            "delta_multi_minus_single":float(delta.mean()),
            "ci95_low":float(delta.mean()-half),"ci95_high":float(delta.mean()+half),
            "p_nadeau_bengio":p,"multi_worse_splits":int((delta>0).sum()),
            "n_splits":len(rows),"mean_test_train_group_ratio":float(ratios.mean()),
            "single_selected_epoch_median":float(np.median([r["best_epoch"]["single"][task] for r in rows])),
            "multi_selected_epoch_median":float(np.median([r["best_epoch"]["multi"]["shared"] for r in rows]))
        }
        pvals.append(p); keys.append((config,task))

adjusted=holm(pvals)
for key,padj in zip(keys,adjusted):
    all_results[key[0]][key[1]]["p_holm_15_tests"]=float(padj)

output={"analysis":"five prospective sensitivity configurations; not a reconstruction of historical Table 3",
        "multiple_testing_family":"15 task-by-configuration Nadeau-Bengio tests; Holm",
        "results":all_results}
Path("results").mkdir(exist_ok=True)
Path("results/sensitivity_summary_all_15.json").write_text(json.dumps(output,indent=2))
print(json.dumps(output,indent=2))
