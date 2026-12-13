#!/usr/bin/env bash
# Menjalankan seluruh analisis berurutan. Jalankan dari folder repositori:  bash run_all.sh
# Langkah 04-06 memerlukan Orange Data Mining; ubah ORANGE_PY bila lokasinya berbeda.
set -e
PY=${PY:-python}
ORANGE_PY=${ORANGE_PY:-"C:/Program Files/Orange/python.exe"}
cd "$(dirname "$0")/src"
$PY 01_eda.py                 # ringkasan data + figures/fig1_eda.png
$PY 02_benchmark.py           # nested CV baseline vs tuned -> results/metrics.csv, fig2, fig3
$PY 03_learning_curves.py     # learning curve + diagnosis -> results/diagnosis.csv, fig4, fig5
"$ORANGE_PY" 04_orange_crosscheck.py   # pembanding memakai pustaka Orange
"$ORANGE_PY" 05_build_workflow.py      # membuat workflow/benchmark_heart_disease.ows
"$ORANGE_PY" 06_orange_screenshots.py  # tangkapan layar widget Orange
