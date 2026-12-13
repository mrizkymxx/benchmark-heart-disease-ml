"""Benchmark: baseline vs tuned (nested Stratified K-Fold CV).

Luar : StratifiedKFold(5)  -> estimasi kinerja tidak bias (prediksi out-of-fold dikumpulkan)
Dalam: StratifiedKFold(5)  -> Grid Search / Random Search memilih hyperparameter hanya dari data latih luar
"""
import json
import time
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score, recall_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import StratifiedKFold

from common import FIG, MODELS, N_OUTER, RES, SEED, load, make_search, pipe, score_of

warnings.filterwarnings("ignore")
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
X, y, _ = load()
outer = StratifiedKFold(N_OUTER, shuffle=True, random_state=SEED)
folds = list(outer.split(X, y))
THR = lambda name: 0.0 if name == "SVM" else 0.5

oof = {}      # (model, variant) -> skor out-of-fold
rows = []
best_params_fold = {}
for name in MODELS:
    for variant in ("baseline", "tuned"):
        t0 = time.time()
        score = np.zeros(len(y)); fold_auc = []; train_auc = []
        for k, (tr, te) in enumerate(folds):
            if variant == "baseline":
                m = pipe(name).fit(X.iloc[tr], y[tr])
            else:
                m = make_search(name).fit(X.iloc[tr], y[tr])
                best_params_fold.setdefault(name, []).append({p: (v if not isinstance(v, np.generic) else v.item())
                                                                for p, v in m.best_params_.items()})
            score[te] = score_of(m, X.iloc[te])
            fold_auc.append(roc_auc_score(y[te], score[te]))
            train_auc.append(roc_auc_score(y[tr], score_of(m, X.iloc[tr])))
        pred = (score > THR(name)).astype(int)
        tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
        rows.append(dict(model=name, variant=variant, accuracy=accuracy_score(y, pred),
                         precision=precision_score(y, pred), recall=recall_score(y, pred), f1=f1_score(y, pred),
                         roc_auc=roc_auc_score(y, score), auc_fold_mean=np.mean(fold_auc), auc_fold_sd=np.std(fold_auc, ddof=1),
                         train_auc_mean=np.mean(train_auc), tn=tn, fp=fp, fn=fn, tp=tp, detik=round(time.time() - t0, 1)))
        oof[(name, variant)] = score
        print(f"{name:20s} {variant:9s} AUC={rows[-1]['roc_auc']:.3f} F1={rows[-1]['f1']:.3f} ({rows[-1]['detik']}s)", flush=True)

M = pd.DataFrame(rows)
M.to_csv(RES / "metrics.csv", index=False)
pd.DataFrame({f"{n}|{v}": s for (n, v), s in oof.items()}).assign(y=y).to_csv(RES / "oof_scores.csv", index=False)
json.dump(best_params_fold, open(RES / "best_params_per_outer_fold.json", "w"), indent=1, default=str)

# hyperparameter final: pencarian pada seluruh data (untuk learning curve dan model akhir)
final = {}
for name in MODELS:
    s = make_search(name).fit(X, y)
    final[name] = {"params": {p: (v if not isinstance(v, np.generic) else v.item()) for p, v in s.best_params_.items()},
                   "cv_auc_inner": float(s.best_score_)}
json.dump(final, open(RES / "best_params_final.json", "w"), indent=1, default=str)

# ---- gambar: ROC
cols = dict(zip(MODELS, ["#4C78A8", "#F58518", "#54A24B", "#E45756", "#72B7B2"]))
fig, ax = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
for a, variant, ttl in zip(ax, ("baseline", "tuned"), ("Baseline", "Setelah tuning")):
    for name in MODELS:
        fpr, tpr, _ = roc_curve(y, oof[(name, variant)])
        auc = M[(M.model == name) & (M.variant == variant)].roc_auc.iloc[0]
        a.plot(fpr, tpr, color=cols[name], lw=1.8, label=f"{name} (AUC = {auc:.3f})".replace(".", ","))
    a.plot([0, 1], [0, 1], "k--", lw=0.8)
    a.set_title(ttl); a.set_xlabel("False positive rate"); a.legend(loc="lower right", fontsize=8.5)
    a.spines[["top", "right"]].set_visible(False); a.set_aspect("equal")
ax[0].set_ylabel("True positive rate")
plt.tight_layout(); plt.savefig(FIG / "fig2_roc.png", dpi=200); plt.close()

# ---- gambar: confusion matrix (tuned)
fig, ax = plt.subplots(1, 5, figsize=(13, 2.9))
for a, name in zip(ax, MODELS):
    r = M[(M.model == name) & (M.variant == "tuned")].iloc[0]
    cm = np.array([[r.tn, r.fp], [r.fn, r.tp]])
    a.imshow(cm, cmap="Blues", vmin=0, vmax=cm.max() * 1.15)
    for i in range(2):
        for j in range(2):
            a.text(j, i, int(cm[i, j]), ha="center", va="center", fontsize=14,
                   color="white" if cm[i, j] > cm.max() * 0.55 else "black")
    a.set_xticks([0, 1], ["Prediksi 0", "Prediksi 1"], fontsize=8.5); a.set_yticks([0, 1], ["Aktual 0", "Aktual 1"], fontsize=8.5)
    a.set_title(name, fontsize=10)
plt.tight_layout(); plt.savefig(FIG / "fig3_confusion.png", dpi=200); plt.close()
print(M[["model", "variant", "accuracy", "precision", "recall", "f1", "roc_auc", "auc_fold_mean", "auc_fold_sd", "train_auc_mean"]].round(3).to_string())
