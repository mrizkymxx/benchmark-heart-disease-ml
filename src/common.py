"""Konfigurasi bersama: data, praproses, model baseline, dan ruang pencarian hyperparameter."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import loguniform
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, RandomizedSearchCV, StratifiedKFold
from sklearn.naive_bayes import GaussianNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "heart_cleveland.csv"
RES = ROOT / "results"
FIG = ROOT / "figures"
SEED = 42
N_OUTER = 5
N_INNER = 5

NUM = ["age", "trestbps", "chol", "thalach", "oldpeak"]
NOM = ["cp", "restecg", "slope", "thal"]  # nominal -> one-hot
BIN = ["sex", "fbs", "exang", "ca"]  # biner / ordinal berhitung -> numerik apa adanya
FEATURES = NUM + NOM + BIN
MODELS = ["Logistic Regression", "Naive Bayes", "Decision Tree", "SVM", "Random Forest"]


def load():
    df = pd.read_csv(DATA)
    return df[FEATURES], df["target"].to_numpy(), df


def preprocessor():
    """Imputasi dan penskalaan dilakukan di dalam pipeline agar tidak bocor ke data validasi."""
    return ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), NUM),
        ("nom", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                          ("oh", OneHotEncoder(handle_unknown="ignore"))]), NOM),
        ("bin", Pipeline([("imp", SimpleImputer(strategy="most_frequent"))]), BIN),
    ])


def estimators():
    """Model baseline dengan hyperparameter bawaan scikit-learn (kecuali max_iter / random_state)."""
    return {
        "Logistic Regression": LogisticRegression(max_iter=2000),
        "Naive Bayes": GaussianNB(),
        "Decision Tree": DecisionTreeClassifier(random_state=SEED),
        "SVM": SVC(random_state=SEED),
        "Random Forest": RandomForestClassifier(random_state=SEED, n_jobs=-1),
    }


def pipe(name, est=None):
    return Pipeline([("prep", preprocessor()), ("clf", est if est is not None else estimators()[name])])


def search_space(name):
    """Mengembalikan (jenis pencarian, ruang parameter)."""
    if name == "Logistic Regression":
        return "grid", {"clf__C": [0.001, 0.01, 0.1, 1, 10, 100], "clf__penalty": ["l1", "l2"], "clf__solver": ["liblinear"]}
    if name == "Naive Bayes":
        return "grid", {"clf__var_smoothing": np.logspace(-9, 0, 10)}
    if name == "Decision Tree":
        return "grid", {"clf__max_depth": [2, 3, 4, 5, 7, 10, None], "clf__min_samples_leaf": [1, 2, 5, 10, 20],
                        "clf__criterion": ["gini", "entropy"]}
    if name == "SVM":
        return "grid", {"clf__kernel": ["rbf", "linear"], "clf__C": [0.01, 0.1, 1, 10, 100],
                        "clf__gamma": ["scale", 0.001, 0.01, 0.1]}
    if name == "Random Forest":
        return "random", {"clf__n_estimators": [100, 200, 300, 500], "clf__max_depth": [2, 3, 4, 5, 8, None],
                          "clf__min_samples_leaf": [1, 2, 4, 8, 16], "clf__max_features": ["sqrt", "log2", 0.5]}
    raise KeyError(name)


def make_search(name, scoring="roc_auc", n_iter=40):
    kind, space = search_space(name)
    inner = StratifiedKFold(N_INNER, shuffle=True, random_state=SEED)
    base = pipe(name)
    if kind == "grid":
        return GridSearchCV(base, space, scoring=scoring, cv=inner, n_jobs=-1, refit=True)
    return RandomizedSearchCV(base, space, n_iter=n_iter, scoring=scoring, cv=inner, n_jobs=-1,
                              random_state=SEED, refit=True)


def score_of(model, X):
    """Skor kontinu kelas positif: probabilitas bila ada, selain itu decision_function (SVM)."""
    clf = model.named_steps["clf"] if hasattr(model, "named_steps") else model
    if hasattr(clf, "predict_proba"):
        return model.predict_proba(X)[:, 1]
    return model.decision_function(X)
