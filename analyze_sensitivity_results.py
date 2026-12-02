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
