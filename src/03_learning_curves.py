"""Learning curve (ROC-AUC) baseline vs tuned + diagnosis bias-variance (overfitting / underfitting)."""
import json
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import RepeatedStratifiedKFold, learning_curve

from common import FIG, MODELS, RES, SEED, load, pipe

warnings.filterwarnings("ignore")
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
X, y, _ = load()
final = json.load(open(RES / "best_params_final.json"))
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
sizes = np.linspace(0.1, 1.0, 8)

curves, rows = {}, []
for variant in ("baseline", "tuned"):
    for name in MODELS:
        est = pipe(name)
        if variant == "tuned":
            est.set_params(**{k: v for k, v in final[name]["params"].items()})
        n, tr, va = learning_curve(est, X, y, cv=cv, train_sizes=sizes, scoring="roc_auc", n_jobs=-1, shuffle=True,
                                   random_state=SEED)
        curves[(name, variant)] = (n, tr.mean(1), tr.std(1), va.mean(1), va.std(1))
        gap = tr.mean(1)[-1] - va.mean(1)[-1]
        slope = va.mean(1)[-1] - va.mean(1)[4]      # perubahan AUC validasi dari ~60% ke 100% data latih
        if gap >= 0.10:
            diag = "Overfitting (varians tinggi)"
        elif va.mean(1)[-1] < 0.80:
            diag = "Underfitting (bias tinggi)"
        elif gap >= 0.05:
            diag = "Fit baik, varians sedang"
        else:
            diag = "Fit baik"
        rows.append(dict(model=name, variant=variant, n_latih=int(n[-1]), auc_latih=tr.mean(1)[-1], auc_valid=va.mean(1)[-1],
                         sd_valid=va.std(1)[-1], gap=gap, kenaikan_valid_60_100=slope, diagnosis=diag))
        print(f"{name:20s} {variant:9s} train={tr.mean(1)[-1]:.3f} val={va.mean(1)[-1]:.3f} gap={gap:.3f} -> {diag}", flush=True)

D = pd.DataFrame(rows); D.to_csv(RES / "diagnosis.csv", index=False)
pd.to_pickle(curves, RES / "learning_curves.pkl")

for variant, ttl, fn in (("baseline", "Baseline", "fig4_lc_baseline.png"), ("tuned", "Setelah tuning", "fig5_lc_tuned.png")):
    fig, axs = plt.subplots(2, 3, figsize=(11, 6.2), sharey=True)
    for a, name in zip(axs.ravel(), MODELS):
        n, trm, trs, vam, vas = curves[(name, variant)]
        a.plot(n, trm, "o-", color="#E45756", ms=4, label="Latih")
        a.fill_between(n, trm - trs, trm + trs, color="#E45756", alpha=0.15)
        a.plot(n, vam, "o-", color="#4C78A8", ms=4, label="Validasi (CV)")
        a.fill_between(n, vam - vas, vam + vas, color="#4C78A8", alpha=0.15)
        d = D[(D.model == name) & (D.variant == variant)].iloc[0]
        a.set_title(f"{name}\n{d.diagnosis}", fontsize=10)
        a.set_ylim(0.6, 1.02); a.grid(alpha=0.3); a.spines[["top", "right"]].set_visible(False)
    for a in axs[1]: a.set_xlabel("Ukuran data latih")
    for a in axs[:, 0]: a.set_ylabel("ROC-AUC")
    h, l = axs[0, 0].get_legend_handles_labels()
    axs[1, 2].axis("off"); axs[1, 2].legend(h, l, loc="center", fontsize=11, frameon=False, title=f"{ttl}\n(rerata ± simpangan baku)")
    plt.tight_layout(); plt.savefig(FIG / fn, dpi=200); plt.close()
print(D.round(3).to_string())
