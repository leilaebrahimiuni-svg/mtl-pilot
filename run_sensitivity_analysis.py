"""Revised pilot protocol.

This is a side-by-side revision; it does not overwrite the original script.
Key changes:
- categorical vocabularies are fitted on each training split only;
- one shared MTL checkpoint is selected by mean standardized validation RMSE;
- test sets are evaluated only once, after checkpoint selection;
- Park Doping Ratio values follow the documented conditional-zero and
  element-count-matched component-sum rules;
- rare-cell-associated Park formulations are forced into training;
- Dechakupt numeric and categorical predictors are encoded separately;
- migration grouping uses compound_id when present, otherwise explicitly falls
  back to logKow and records that limitation;
- split group counts and test/train group ratios are saved for corrected tests.

Run from repository root:
    python mtl_manuscript_protocol_revised.py [number_of_splits]
"""
import argparse, json, re, sys, warnings, hashlib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor

H, D, EPOCHS, LR, WD = 16, 24, 1000, 1e-3, 1e-4
def parse_args():
    parser = argparse.ArgumentParser(description="Run the revised H1 proxy-task protocol.")
    parser.add_argument("n_splits", nargs="?", type=int, default=20)
    parser.add_argument("--antimicrobial-grouping", choices=["exact", "synthesis"], default="exact",
                        help="Group by identical 21-feature conditions (exact) or x1-x16 synthesis profile.")
    parser.add_argument("--sensitivity-config", choices=["long_training","wide_trunk","sample_size","gradnorm","task_adapter"], required=True)
    parser.add_argument("--output-prefix", default="results/sensitivity")
    return parser.parse_args()

ARGS = parse_args()
SENSITIVITY_CONFIG = ARGS.sensitivity_config
if SENSITIVITY_CONFIG == "long_training": EPOCHS = 2000
if SENSITIVITY_CONFIG == "wide_trunk": D = 48
USE_ADAPTER = SENSITIVITY_CONFIG == "task_adapter"
NSPLIT = ARGS.n_splits
if NSPLIT < 2:
    raise ValueError("At least two repeated splits are required for inferential analysis.")
SEEDS_OFFSET = 1000

v = pd.read_csv("data/vaferi_migration_data.csv")
d = pd.read_csv("data/dechakupt_antimicrobial_data.csv")
c = pd.read_csv("data/park_cytotoxicity_data.csv")

def parse_ratio_scalar(value, doping):
    """Parse Park's reported dopant ratios using the manuscript's explicit rule.

    Blank ratio is mapped to 0 only when the Doping field is also blank.
    Slash-separated components are summed only when their count matches
    the listed dopant-element count. All other ambiguous values fail closed.
    """
    ratio_blank = pd.isna(value) or str(value).strip() == ""
    doping_blank = pd.isna(doping) or str(doping).strip() == ""
    if ratio_blank:
        if doping_blank:
            return 0.0
        raise ValueError("Blank Doping Ratio with nonblank Doping; source review required.")

    s = str(value).strip().replace(",", ".")
    scalar = re.fullmatch(r"([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*%?", s)
    if scalar:
        return float(scalar.group(1))

    if "/" in s:
        components = [part.strip() for part in s.split("/")]
        if not all(re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)\s*%?", x)
                   for x in components):
            raise ValueError(f"Unparseable Doping Ratio components: {value!r}")
        dopant_text = str(doping).strip()
        # Park uses concatenated element symbols (e.g., AgAuPtPd) and,
        # in some rows, slash-separated symbols (e.g., Ag/Cu/Co).
        elements = (dopant_text.split("/") if "/" in dopant_text
                    else re.findall(r"[A-Z][a-z]?", dopant_text))
        if len(components) != len(elements):
            raise ValueError(
                f"Ratio component count ({len(components)}) does not match "
                f"dopant element count ({len(elements)}): {doping!r}, {value!r}"
            )
        return float(sum(float(re.sub(r"%$", "", x).strip()) for x in components))

    raise ValueError(f"Ambiguous Doping Ratio value {value!r}; source review required.")

def make_split(groups, seed, forced_train_groups=None):
    rng = np.random.RandomState(seed)
    forced_train_groups = set(map(str, forced_train_groups or []))
    all_groups = set(map(str, groups))
    unknown_forced = forced_train_groups - all_groups
    if unknown_forced:
        raise ValueError(f"Forced-training groups absent from data: {sorted(unknown_forced)[:5]}")
    eligible = np.asarray(sorted(all_groups - forced_train_groups))
    eligible = eligible[rng.permutation(len(eligible))]
    n_test = max(1, int(round(.15 * len(eligible))))
    n_val = max(1, int(round(.15 * len(eligible))))
    if n_test + n_val >= len(eligible):
        raise ValueError("Too few eligible groups after forced-training reservation.")
    test_groups = set(eligible[:n_test])
    val_groups = set(eligible[n_test:n_test+n_val])
    train_groups = forced_train_groups | (set(eligible) - test_groups - val_groups)
    train_mask = np.array([str(x) in train_groups for x in groups])
    val_mask = np.array([str(x) in val_groups for x in groups])
    test_mask = np.array([str(x) in test_groups for x in groups])
    return train_mask, val_mask, test_mask, {
        "n_groups_total": len(all_groups), "n_groups_forced_train": len(forced_train_groups),
        "n_groups_train": len(train_groups), "n_groups_validation": len(val_groups),
        "n_groups_test": len(test_groups),
        "train_group_hashes": sorted(hashlib.sha256(x.encode()).hexdigest() for x in train_groups),
        "validation_group_hashes": sorted(hashlib.sha256(x.encode()).hexdigest() for x in val_groups),
        "test_group_hashes": sorted(hashlib.sha256(x.encode()).hexdigest() for x in test_groups),
        "test_train_group_ratio": len(test_groups) / max(1, len(train_groups))
    }

def fit_transform_features(frame, numeric_cols, categorical_cols, train_mask):
    """Fit numeric scaling and categorical vocabularies on training rows only."""
    blocks_train, blocks_all = [], []
    if numeric_cols:
        raw = frame[numeric_cols].apply(pd.to_numeric, errors="coerce").to_numpy(float)
        if not np.isfinite(raw[train_mask]).all():
            raise ValueError("Non-finite numeric feature in training partition.")
        # Impute non-finite validation/test values with training medians.
        med = np.nanmedian(np.where(np.isfinite(raw[train_mask]), raw[train_mask], np.nan), axis=0)
        med = np.where(np.isfinite(med), med, 0.0)
        raw = np.where(np.isfinite(raw), raw, med)
        mu = raw[train_mask].mean(axis=0)
        sd = raw[train_mask].std(axis=0)
        sd[sd == 0] = 1.0
        blocks_all.append((raw-mu)/sd)
    for col in categorical_cols:
        s = frame[col].fillna("NA").astype(str)
        vocab = sorted(s[train_mask].unique())
        # Unknown categories are represented by an all-zero block.
        mat = np.column_stack([(s == cat).to_numpy(float) for cat in vocab]) if vocab else np.zeros((len(frame), 0))
        blocks_all.append(mat)
    return np.hstack(blocks_all).astype(float)

def audit_park_inputs(frame):
    """Fail closed if the Park source extraction or documented preprocessing drifts."""
    required = [
        "Core", "Doping", "Doping Ratio(%)", "Shell",
        "Coating and Modification(Ligand and Surface modification chemical)",
        "Diameter(nm)", "Cell-identification", "pIC50"
    ]
    missing = [col for col in required if col not in frame.columns]
    if missing:
        raise ValueError(f"Park input is missing required columns: {missing}")
    if len(frame) != 637:
        raise ValueError(f"Park extraction has {len(frame)} rows; expected 637.")
    n_cells = frame["Cell-identification"].nunique(dropna=True)
    if n_cells != 110:
        raise ValueError(f"Park extraction has {n_cells} cell lines; expected 110.")
    ratio_blank = frame["Doping Ratio(%)"].isna() | frame["Doping Ratio(%)"].astype(str).str.strip().eq("")
    doping_blank = frame["Doping"].isna() | frame["Doping"].astype(str).str.strip().eq("")
    if int((ratio_blank & doping_blank).sum()) != 370 or int((ratio_blank & ~doping_blank).sum()) != 0:
        raise ValueError("Park missing Doping/Doping Ratio pattern differs from the audited source (370 paired blanks).")
    slash_rows = frame["Doping Ratio(%)"].astype(str).str.contains("/", regex=False).sum()
    if int(slash_rows) != 49:
        raise ValueError(f"Park has {slash_rows} slash-separated ratios; expected 49.")
    parsed = [
        parse_ratio_scalar(ratio, doping)
        for ratio, doping in zip(frame["Doping Ratio(%)"], frame["Doping"])
    ]
    formulation_cols = [
        "Core", "Doping", "Shell",
        "Coating and Modification(Ligand and Surface modification chemical)",
        "Diameter(nm)"
    ]
    raw_group = frame[formulation_cols].fillna("NA").astype(str).agg("|".join, axis=1)
    raw_group = raw_group + "|" + frame["Doping Ratio(%)"].fillna("NA").astype(str)
    canonical_group = frame[formulation_cols].fillna("NA").astype(str).agg("|".join, axis=1)
    canonical_group = canonical_group + "|" + pd.Series(parsed, index=frame.index).map(lambda x: f"{x:.12g}")
    return {"rows": len(frame), "cell_lines": int(n_cells),
            "paired_blank_doping_ratio": 370, "slash_ratio_rows": int(slash_rows),
            "parsed_ratio_min": float(np.min(parsed)),
            "parsed_ratio_max": float(np.max(parsed)),
            "raw_formulation_groups": int(raw_group.nunique()),
            "canonical_ratio_formulation_groups": int(canonical_group.nunique())}


def prepare_tasks(migration_group_col=None):
    # Migration: only use a true compound identifier if it is present and populated.
    if migration_group_col is None:
        if "compound_id" in v.columns and v["compound_id"].notna().all():
            migration_group_col = "compound_id"
        else:
            migration_group_col = "logKow"
            warnings.warn(
                "Migration grouping falls back to logKow, not compound identity. "
                "Interpret unseen-compound generalization cautiously.",
                RuntimeWarning
            )
    gm = v[migration_group_col].fillna("NA").astype(str).to_numpy()
    ym = pd.to_numeric(v["target_logK"], errors="raise").to_numpy(float)

    # Cytotoxicity: apply and audit the manuscript's documented ratio rule.
    park_audit = audit_park_inputs(c)
    c_numeric = c.copy()
    c_numeric["__doping_ratio_numeric"] = [
        parse_ratio_scalar(ratio, doping)
        for ratio, doping in zip(c["Doping Ratio(%)"], c["Doping"])
    ]
    yc = pd.to_numeric(c["pIC50"], errors="raise").to_numpy(float)
    gc_cols = ["Core", "Doping", "Doping Ratio(%)", "Shell",
               "Coating and Modification(Ligand and Surface modification chemical)",
               "Diameter(nm)"]
    # Keep a Series here: the audited group-count and membership checks below
    # use Series.nunique() and Series.isin().
    gc = c[gc_cols].fillna("NA").astype(str).agg("|".join, axis=1)

    # Park rare-cell-line handling: cell lines represented by <=2 distinct
    # nanoparticle formulations are retained in training. Every row sharing
    # any of those formulations is forced into training to prevent leakage.
    cell_form_counts = pd.DataFrame({
        "cell": c["Cell-identification"].fillna("NA").astype(str),
        "formulation": gc
    }).groupby("cell")["formulation"].nunique()
    rare_cells = set(cell_form_counts[cell_form_counts <= 2].index)
    rare_cell_mask = c["Cell-identification"].fillna("NA").astype(str).isin(rare_cells)
    # Use exactly the same formulation key as gc (including the raw Doping
    # Ratio string); otherwise the forced-training keys would never match.
    rare_formulations = set(gc[rare_cell_mask])
    forced_train = {"cytotoxicity": rare_formulations}
    if (len(gc) != 637 or gc.nunique() != 387 or len(rare_cells) != 68
            or int(c["Cell-identification"].fillna("NA").astype(str).isin(rare_cells).sum()) != 89
            or len(rare_formulations) != 58 or int(gc.isin(rare_formulations).sum()) != 132):
        raise ValueError("Park rare-cell/formulation grouping does not match the audited 637-row source.")
    park_audit.update({"formulation_groups": int(gc.nunique()),
                       "rare_cell_lines": int(len(rare_cells)),
                       "rare_cell_rows": 89, "forced_train_formulations": int(len(rare_formulations)),
                       "forced_train_rows": 132})

    xa_numeric = [f"x{i}" for i in list(range(1, 7)) + [17, 18]]
    xa_categorical = [f"x{i}" for i in list(range(7, 17)) + [19, 20, 21]]
    ya = pd.to_numeric(d["y"], errors="raise").to_numpy(float)
    antimicrobial_group_cols = ([f"x{i}" for i in range(1, 17)]
                                if ARGS.antimicrobial_grouping == "synthesis"
                                else [f"x{i}" for i in range(1, 22)])
    ga = d[antimicrobial_group_cols].astype(str).agg("|".join, axis=1).to_numpy()

    tasks = {
        "migration": (v, ["etoh_eq", "logKow", "temp"], ["material_code"], ym, gm),
        "cytotoxicity": (c_numeric, ["Diameter(nm)", "__doping_ratio_numeric"],
            ["Core", "Doping", "Shell", "Coating and Modification(Ligand and Surface modification chemical)",
             "Cell-identification", "Cell-anatomical-type", "Cell-source-species", "Cell-origin",
             "Cell-tissue-organ-origin"], yc, gc),
        "antimicrobial": (d, xa_numeric, xa_categorical, ya, ga)
    }
    return tasks, forced_train, park_audit

def lin_init(rng, i, o):
    b = 1 / np.sqrt(i)
    return rng.uniform(-b, b, (i,o)), rng.uniform(-b,b,o)
def init_task(rng, i, adapter=False):
    We,be=lin_init(rng,i,H); Wh,bh=lin_init(rng,D,1)
    params=dict(We=We,be=be,Wh=Wh,bh=bh)
    if adapter: params["adapter"]=np.zeros(D)
    return params
def init_trunk(rng):
    W1,b1=lin_init(rng,H,D); W2,b2=lin_init(rng,D,D)
    return dict(W1=W1,b1=b1,W2=W2,b2=b2)
def fwd(tp,tr,X):
    h=X@tp["We"]+tp["be"]; z1=h@tr["W1"]+tr["b1"]; a1=np.maximum(z1,0)
    z2=a1@tr["W2"]+tr["b2"]; a2=np.maximum(z2,0)
    representation = a2 + tp["adapter"] if "adapter" in tp else a2
    out=(representation@tp["Wh"]+tp["bh"])[:,0]
    return out,(X,h,z1,a1,z2,a2)
def bwd(tp,tr,cache,out,y):
    X,h,z1,a1,z2,a2=cache; n=len(y); go=(2/n)*(out-y)[:,None]
    representation = a2 + tp["adapter"] if "adapter" in tp else a2
    gt={"Wh":representation.T@go,"bh":go.sum(0)}
    if "adapter" in tp: gt["adapter"]=(go@tp["Wh"].T).sum(0)
    gz2=(go@tp["Wh"].T)*(z2>0)
    gtr={"W2":a1.T@gz2,"b2":gz2.sum(0)}
    gz1=(gz2@tr["W2"].T)*(z1>0)
    gtr.update({"W1":h.T@gz1,"b1":gz1.sum(0)})
    gh=gz1@tr["W1"].T
    gt.update({"We":X.T@gh,"be":gh.sum(0)})
    return gt,gtr
class Adam:
    def __init__(self):
        self.m={}; self.v={}; self.t=0
    def step(self,params,grads):
        self.t+=1
        for k,p in params.items():
            g=grads[k]+WD*p
            m=self.m.get(k,0)*.9+.1*g
            vv=self.v.get(k,0)*.999+.001*g*g
            self.m[k],self.v[k]=m,vv
            p-=LR*(m/(1-.9**self.t))/(np.sqrt(vv/(1-.999**self.t))+1e-8)

def clone_params(obj):
    return {k:x.copy() for k,x in obj.items()}

def gradcheck_all():
    rng=np.random.RandomState(0); tp=init_task(rng,5,adapter=True); tr=init_trunk(rng)
    X=rng.randn(7,5); y=rng.randn(7)
    def loss():
        o,_=fwd(tp,tr,X); return np.mean((o-y)**2)
    o,cache=fwd(tp,tr,X); gt,gtr=bwd(tp,tr,cache,o,y); worst=0.0
    for grads,params in ((gt,tp),(gtr,tr)):
        for name,g in grads.items():
            for ix in np.ndindex(params[name].shape):
                old=params[name][ix]
                params[name][ix]=old+1e-6; plus=loss()
                params[name][ix]=old-1e-6; minus=loss()
                params[name][ix]=old
                worst=max(worst,abs((plus-minus)/2e-6-g[ix]))
    return worst

def run_split(seed, task_specs, forced_train_by_task=None, config=None):
    split_info={}; prepared={}
    forced_train_by_task = forced_train_by_task or {}
    for name,(frame,num_cols,cat_cols,y,groups) in task_specs.items():
        tr,va,te,info=make_split(
            groups, SEEDS_OFFSET+seed,
            forced_train_groups=forced_train_by_task.get(name, set())
        )
        info["n_train_rows"]=int(tr.sum()); info["n_validation_rows"]=int(va.sum()); info["n_test_rows"]=int(te.sum())
        split_info[name]=info
        X=fit_transform_features(frame,num_cols,cat_cols,tr)
        ym=float(y[tr].mean()); ys=float(y[tr].std())
        if not np.isfinite(ys) or ys==0: raise ValueError(f"{name}: target SD is zero/non-finite")
        prepared[name]={"Xtr":X[tr],"Xva":X[va],"Xte":X[te],
            "ytr":(y[tr]-ym)/ys,"yva":(y[va]-ym)/ys,"yte":y[te],
            "ym":ym,"ys":ys,"groups":info,"test_row_indices":np.where(te)[0].tolist()}
    order=list(prepared)
    out={"single":{},"multi":{},"gbr":{},"best_epoch":{"single":{},"multi":{}},
         "split_info":split_info,"sensitivity_config":SENSITIVITY_CONFIG,
         "antimicrobial_grouping":ARGS.antimicrobial_grouping,
         "configuration_parameters":{"epoch_cap":EPOCHS,"task_encoder_width":H,"shared_trunk_width":D,"shared_trunk_layers":[D,D],
           "sample_size_weighting":SENSITIVITY_CONFIG=="sample_size",
           "gradnorm_alpha":0.5 if SENSITIVITY_CONFIG=="gradnorm" else None,
           "gradnorm_weight_optimizer_lr":0.025 if SENSITIVITY_CONFIG=="gradnorm" else None,
           "task_adapter":USE_ADAPTER,"task_adapter_bias_dim":D if USE_ADAPTER else 0}}

    def rmse_scaled(name,tp,trunk,part):
        dd=prepared[name]; pred,_=fwd(tp,trunk,dd["X"+part])
        target=dd["y"+part] if part!="te" else (dd["yte"]-dd["ym"])/dd["ys"]
        return float(np.sqrt(np.mean((pred-target)**2)))

    # Single-task models: validation checkpoint selection, one final test evaluation.
    for k,name in enumerate(order):
        dd=prepared[name]; rng=np.random.RandomState(seed*10+k)
        tp=init_task(rng,dd["Xtr"].shape[1],adapter=USE_ADAPTER); trunk=init_trunk(rng); opt=Adam()
        best=float("inf"); best_epoch=0; best_tp=None; best_trunk=None
        for epoch in range(EPOCHS):
            pred,cache=fwd(tp,trunk,dd["Xtr"])
            gt,gtr=bwd(tp,trunk,cache,pred,dd["ytr"])
            params={("task",key):val for key,val in tp.items()}
            params.update({("shared",key):val for key,val in trunk.items()})
            grads={("task",key):val for key,val in gt.items()}
            grads.update({("shared",key):val for key,val in gtr.items()})
            opt.step(params,grads)
            val=rmse_scaled(name,tp,trunk,"va")
            if val<best:
                best=val; best_epoch=epoch+1
                best_tp=clone_params(tp); best_trunk=clone_params(trunk)
        dd=prepared[name]
        test_pred,_=fwd(best_tp,best_trunk,dd["Xte"])
        test_rmse=float(np.sqrt(np.mean((test_pred*dd["ys"]+dd["ym"]-dd["yte"])**2)))
        out["single"][name]=test_rmse; out["best_epoch"]["single"][name]=best_epoch
        out.setdefault("test_predictions",{}).setdefault("single",{})[name]=(test_pred*dd["ys"]+dd["ym"]).tolist()
        out.setdefault("test_row_indices",{})[name]=dd["test_row_indices"]
        out.setdefault("test_group_hashes",{})[name]=[hashlib.sha256(str(g).encode()).hexdigest() for g in np.asarray(task_specs[name][4])[dd["test_row_indices"]]]

    # Multi-task model: one shared checkpoint selected by mean standardized val RMSE.
    rng=np.random.RandomState(seed*10+9)
    tps={name:init_task(rng,prepared[name]["Xtr"].shape[1],adapter=USE_ADAPTER) for name in order}
    trunk=init_trunk(rng); opt=Adam()
    best_aggregate=float("inf"); best_epoch=0; best_tps=None; best_trunk=None; best_task_weights=None
    task_weights=np.ones(len(order),dtype=float)
    initial_losses=None
    weight_m=np.zeros(len(order)); weight_v=np.zeros(len(order)); weight_t=0
    gradnorm_log=[]
    for epoch in range(EPOCHS):
        losses=[]; shared_norms=[]
        caches={}
        for name in order:
            dd=prepared[name]
            pred,cache=fwd(tps[name],trunk,dd["Xtr"])
            gt,gtr=bwd(tps[name],trunk,cache,pred,dd["ytr"])
            caches[name]=(gt,gtr)
            losses.append(float(np.mean((pred-dd["ytr"])**2)))
            shared_norms.append(float(np.sqrt(sum(np.sum(g*g) for g in gtr.values()))))
        losses=np.asarray(losses); shared_norms=np.asarray(shared_norms)
        if initial_losses is None: initial_losses=np.maximum(losses.copy(),1e-12)
        if SENSITIVITY_CONFIG=="sample_size":
            row_counts=np.asarray([len(prepared[name]["ytr"]) for name in order],dtype=float)
            task_weights=3.0*row_counts/row_counts.sum()
        elif SENSITIVITY_CONFIG=="gradnorm":
            relative=(losses/initial_losses)
            relative=relative/np.mean(relative)
            weighted_norms=task_weights*shared_norms
            target=np.mean(weighted_norms)*(relative**0.5)
            grad_w=np.sign(weighted_norms-target)*shared_norms
            weight_t+=1
            weight_m=.9*weight_m+.1*grad_w
            weight_v=.999*weight_v+.001*(grad_w**2)
            update=.025*(weight_m/(1-.9**weight_t))/(np.sqrt(weight_v/(1-.999**weight_t))+1e-8)
            task_weights=np.maximum(task_weights-update,1e-6)
            task_weights*=3.0/task_weights.sum()
        shared_grads={key:np.zeros_like(val) for key,val in trunk.items()}
        params={}; grads={}
        for i,name in enumerate(order):
            gt,gtr=caches[name]; weight=float(task_weights[i])
            for key,val in gt.items():
                params[(name,key)]=tps[name][key]; grads[(name,key)]=weight*val
            for key,val in gtr.items(): shared_grads[key]+=weight*val
        for key,val in trunk.items():
            params[("shared",key)]=val; grads[("shared",key)]=shared_grads[key]
        opt.step(params,grads)
        if SENSITIVITY_CONFIG=="gradnorm":
            gradnorm_log.append({"epoch":epoch+1,"weights":task_weights.tolist(),"shared_gradient_norms":shared_norms.tolist()})
        val_scores=[rmse_scaled(name,tps[name],trunk,"va") for name in order]
        aggregate=float(np.mean(val_scores))
        if aggregate<best_aggregate:
            best_aggregate=aggregate; best_epoch=epoch+1
            best_tps={name:clone_params(tp) for name,tp in tps.items()}
            best_trunk=clone_params(trunk)
            best_task_weights=task_weights.copy()
    out["best_epoch"]["multi"]["shared"]=best_epoch
    if SENSITIVITY_CONFIG=="gradnorm": out["gradnorm_log"]=gradnorm_log
    out["task_weights_final"]=task_weights.tolist()
    out["task_weights_at_best_epoch"]=best_task_weights.tolist()
    for name in order:
        dd=prepared[name]
        pred,_=fwd(best_tps[name],best_trunk,dd["Xte"])
        out["multi"][name]=float(np.sqrt(np.mean((pred*dd["ys"]+dd["ym"]-dd["yte"])**2)))
        out.setdefault("test_predictions",{}).setdefault("multi",{})[name]=(pred*dd["ys"]+dd["ym"]).tolist()
        model=GradientBoostingRegressor(random_state=seed).fit(
            dd["Xtr"],dd["ytr"]*dd["ys"]+dd["ym"])
        out["gbr"][name]=float(np.sqrt(np.mean((model.predict(dd["Xte"])-dd["yte"])**2)))
        out.setdefault("test_predictions",{}).setdefault("gbr",{})[name]=model.predict(dd["Xte"]).tolist()
    return out

if __name__=="__main__":
    specs, forced_train_by_task, park_audit = prepare_tasks()
    gradient_error=gradcheck_all()
    print("gradient check max absolute difference:",gradient_error)
    if not np.isfinite(gradient_error) or gradient_error > 1e-5:
        raise RuntimeError(f"Backpropagation gradient check failed: {gradient_error}")
    print("Park preprocessing audit:", park_audit)
    print("forced training groups:", {k: len(v) for k,v in forced_train_by_task.items()})
    results=[]
    for seed in range(NSPLIT):
        r=run_split(seed,specs,forced_train_by_task)
        r["park_preprocessing_audit"] = park_audit
        r["antimicrobial_grouping"] = ARGS.antimicrobial_grouping
        results.append(r)
        print(seed,{t:(round(r["single"][t],4),round(r["multi"][t],4)) for t in specs},flush=True)
    from pathlib import Path
    Path("results").mkdir(parents=True, exist_ok=True)
    output_path = ARGS.output_prefix + "_" + SENSITIVITY_CONFIG + ".json"
    with open(output_path,"w") as f:
        json.dump({"configuration":SENSITIVITY_CONFIG,"antimicrobial_grouping":ARGS.antimicrobial_grouping,"seeds":list(range(1000,1000+NSPLIT)),"results":results},f,indent=2)
    print("Saved:", output_path)
