# Benchmark & Diagnostik Pemodelan Prediktif — Heart Disease (UCI Cleveland)

Tugas individu mata kuliah Data Mining (supervised learning). Membandingkan **Regresi Logistik, Naïve Bayes,
Decision Tree, SVM, dan Random Forest** pada dataset Heart Disease (303 pasien, 13 atribut, target biner).

Penyusun: Muhammad Rizky (NIM 231250000522), S1 Sistem Informasi, UNISNU Jepara.

## Prosedur yang diimplementasikan
| Tahap | Implementasi |
|---|---|
| Pembagian data | Nested **Stratified K-Fold** (luar 5 lipatan = estimasi kinerja; dalam 5 lipatan = tuning) |
| Model baseline | 5 model dengan hyperparameter bawaan, praproses di dalam `Pipeline` (tanpa kebocoran data) |
| Hyperparameter tuning | `GridSearchCV` (LR, NB, DT, SVM) dan `RandomizedSearchCV` (Random Forest), skor ROC-AUC |
| Evaluasi | Confusion matrix, precision, recall, F1, ROC-AUC (prediksi out-of-fold gabungan + AUC per lipatan) |
| Diagnostik | Learning curve (Repeated Stratified 5-Fold ×3) + aturan diagnosis overfitting/underfitting |
| Verifikasi | Orange Data Mining 3.41 (workflow `.ows`, Test and Score, ROC Analysis) |

## Struktur
```
data/heart_cleveland.csv     data UCI (processed.cleveland.data + header + target biner)
src/common.py                praproses, model, ruang pencarian
src/01_eda.py ... 06_*.py    skrip bernomor (urutan eksekusi)
results/                     metrics.csv, diagnosis.csv, best_params_*.json, oof_scores.csv, orange_crosscheck.csv
figures/                     gambar untuk laporan
workflow/                    benchmark_heart_disease.ows (buka dengan Orange)
report/                      build_report.py, topdf.ps1, laporan PDF
```

## Menjalankan
```bash
pip install -r requirements.txt
bash run_all.sh
```
Seed acak tetap 42. Tuning Random Forest memakan waktu terlama (±3 menit).

## Ringkasan hasil (ROC-AUC out-of-fold, setelah tuning)
Lihat `results/metrics.csv` dan laporan di `report/`.
Selisih antara regresi logistik, Naïve Bayes, SVM, dan Random Forest lebih kecil daripada simpangan baku antarlipatan,
sehingga keempatnya tidak dapat dibedakan secara meyakinkan; Decision Tree jelas paling lemah.

## Catatan
- Dataset: Janosi, Steinbrunn, Pfisterer, Detrano (1988), UCI Machine Learning Repository, https://doi.org/10.24432/C52P4X.
- Orange tidak punya Grid Search atau learning curve bawaan untuk semua model; bagian itu dikerjakan dengan scikit-learn.
