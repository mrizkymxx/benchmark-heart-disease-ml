"""Eksplorasi data: ukuran, nilai hilang, keseimbangan kelas, statistik deskriptif."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import FEATURES, FIG, NUM, RES, load

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 11})
X, y, df = load()
RES.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)

info = {
    "n": int(len(df)), "n_fitur": len(FEATURES),
    "kelas": {"0 (tanpa penyakit)": int((y == 0).sum()), "1 (penyakit jantung)": int((y == 1).sum())},
    "rasio_positif": float(y.mean()),
    "hilang": {k: int(v) for k, v in X.isna().sum().items() if v > 0},
    "baris_hilang": int(X.isna().any(axis=1).sum()),
    "num": {c: {"mean": float(X[c].mean()), "sd": float(X[c].std()), "min": float(X[c].min()),
                "median": float(X[c].median()), "max": float(X[c].max())} for c in NUM},
    "num_target": {c: {"tanpa": float(X.loc[y == 0, c].mean()), "penyakit": float(X.loc[y == 1, c].mean())} for c in NUM},
}
json.dump(info, open(RES / "eda.json", "w"), indent=1, ensure_ascii=False)

fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
ax[0].bar(["Tanpa penyakit (0)", "Penyakit jantung (1)"], [info["kelas"]["0 (tanpa penyakit)"], info["kelas"]["1 (penyakit jantung)"]],
          color=["#4C78A8", "#E45756"])
for i, v in enumerate([(y == 0).sum(), (y == 1).sum()]):
    ax[0].text(i, v + 2, str(v), ha="center")
ax[0].set_ylabel("Jumlah pasien"); ax[0].set_title("Distribusi kelas")
cc = X.assign(target=y).corr(numeric_only=True)["target"].drop("target").sort_values()
ax[1].barh(cc.index, cc.values, color=np.where(cc.values >= 0, "#E45756", "#4C78A8"))
ax[1].set_xlabel("Korelasi dengan target"); ax[1].set_title("Korelasi fitur dengan target")
for a in ax: a.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig(FIG / "fig1_eda.png", dpi=200); plt.close()
print(json.dumps({k: info[k] for k in ("n", "kelas", "rasio_positif", "hilang", "baris_hilang")}, ensure_ascii=False))
