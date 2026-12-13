"""Pembanding: 5-fold stratified CV model baseline memakai pustaka Orange (dijalankan dengan Python bawaan Orange).

Dataset memakai heart_disease bawaan Orange (Cleveland, 303 pasien) dengan target biner 'diameter narrowing'.
Praproses Orange (impute rata-rata, normalisasi, one-hot) berbeda dari pipeline scikit-learn pada src/common.py,
sehingga angka tidak identik tetapi harus sebanding.
"""
import warnings
from pathlib import Path

import pandas as pd
from Orange.classification import (LogisticRegressionLearner, NaiveBayesLearner, RandomForestLearner, SVMLearner,
                                   TreeLearner)
from Orange.data import Table
from Orange.evaluation import AUC, CA, F1, CrossValidation, Precision, Recall

warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[1] / "results" / "orange_crosscheck.csv"
data = Table("heart_disease")
print(data.domain.class_var, data.domain.class_var.values, len(data))

learners = {"Logistic Regression": LogisticRegressionLearner(), "Naive Bayes": NaiveBayesLearner(),
            "Decision Tree": TreeLearner(), "SVM": SVMLearner(probability=True), "Random Forest": RandomForestLearner(random_state=42)}
res = CrossValidation(k=5, stratified=True, random_state=42)(data, list(learners.values()))
df = pd.DataFrame({"model": list(learners), "AUC": AUC(res), "CA": CA(res), "F1": F1(res),
                   "Precision": Precision(res), "Recall": Recall(res)})
df.to_csv(OUT, index=False)
print(df.round(3).to_string(index=False))
