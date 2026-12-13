"""Membuat workflow Orange (.ows): File -> Test and Score (5 model, stratified 5-fold CV) -> Confusion Matrix, ROC Analysis.
Jalankan dengan Python bawaan Orange:  "C:/Program Files/Orange/python.exe" src/05_build_workflow.py
"""
import base64
import os
import pickle
from pathlib import Path
from xml.sax.saxutils import escape

import Orange
from orangewidget.utils.filedialogs import RecentPath

OUT = Path(__file__).resolve().parents[1] / "workflow" / "benchmark_heart_disease.ows"
ds = os.path.join(os.path.dirname(Orange.__file__), "datasets", "heart_disease.tab")


def pk(d):
    return base64.b64encode(pickle.dumps(d, protocol=4)).decode()


W = "Orange.widgets."
nodes = [  # id, nama, kelas, judul, posisi
    (0, "File", W + "data.owfile.OWFile", "File (heart_disease)", (80, 220)),
    (1, "Logistic Regression", W + "model.owlogisticregression.OWLogisticRegression", "Logistic Regression", (80, 40)),
    (2, "Naive Bayes", W + "model.ownaivebayes.OWNaiveBayes", "Naive Bayes", (80, 110)),
    (3, "Tree", W + "model.owtree.OWTreeLearner", "Decision Tree", (80, 330)),
    (4, "SVM", W + "model.owsvm.OWSVM", "SVM", (80, 400)),
    (5, "Random Forest", W + "model.owrandomforest.OWRandomForest", "Random Forest", (80, 470)),
    (6, "Test and Score", W + "evaluate.owtestandscore.OWTestAndScore", "Test & Score (Stratified 5-fold CV)", (330, 260)),
    (7, "Confusion Matrix", W + "evaluate.owconfusionmatrix.OWConfusionMatrix", "Confusion Matrix", (580, 200)),
    (8, "ROC Analysis", W + "evaluate.owrocanalysis.OWROCAnalysis", "ROC Analysis", (580, 330)),
    (9, "Data Table", W + "data.owtable.OWTable", "Data Table", (330, 90)),
]
links = [(0, 6, "Data", "data", "train_data"), (0, 9, "Data", "data", "data")]
links += [(i, 6, "Learner", "learner", "learner") for i in (1, 2, 3, 4, 5)]
links += [(6, 7, "Evaluation Results", "evaluations_results", "evaluation_results"),
          (6, 8, "Evaluation Results", "evaluations_results", "evaluation_results")]

props = {
    0: {"controlAreaVisible": True, "recent_paths": [RecentPath(ds, "sample-datasets", "heart_disease.tab", "", "", None)],
        "recent_urls": [], "sheet_names": {}, "source": 0, "url": "", "domain_editor": {}, "__version__": 1, "context_settings": []},
    6: {"comparison_criterion": 0, "controlAreaVisible": True, "cv_stratified": True, "n_folds": 2, "n_repeats": 3, "resampling": 0,
        "rope": 0.1, "sample_size": 9, "shuffle_stratified": True, "use_rope": False, "__version__": 4, "context_settings": [],
        "score_table": {"show_score_hints": {"Model_": True, "Train_": False, "Test_": False, "CA": True, "PrecisionRecallFSupport": True,
                                             "TargetScore": True, "Precision": True, "Recall": True, "F1": True, "AUC": True, "LogLoss": False,
                                             "Specificity": False, "MatthewsCorrCoefficient": False, "MSE": False, "RMSE": False,
                                             "MAE": False, "R2": False, "CVRMSE": False, "ClusteringScore": False, "Silhouette": False,
                                             "AdjustedMutualInfoScore": False}}},
}
x = ["<?xml version='1.0' encoding='utf-8'?>",
     '<scheme version="2.0" title="Benchmark Heart Disease" description="Perbandingan Logistic Regression, Naive Bayes, Decision Tree, SVM, dan Random Forest dengan Stratified 5-fold Cross Validation.">',
     "\t<nodes>"]
for i, n, q, t, (px, py) in nodes:
    x.append(f'\t\t<node id="{i}" name="{escape(n)}" qualified_name="{q}" project_name="Orange3" version="" title="{escape(t)}" position="({px}.0, {py}.0)" />')
x += ["\t</nodes>", "\t<links>"]
for k, (a, b, sc, sid, kid) in enumerate(links):
    x.append(f'\t\t<link id="{k}" source_node_id="{a}" sink_node_id="{b}" source_channel="{sc}" sink_channel="{"Data" if kid in ("train_data", "data") else ("Learner" if kid == "learner" else "Evaluation Results")}" enabled="true" source_channel_id="{sid}" sink_channel_id="{kid}" />')
x += ["\t</links>", "\t<annotations />", "\t<thumbnail />", "\t<node_properties>"]
for i, p in props.items():
    x.append(f'\t\t<properties node_id="{i}" format="pickle">{pk(p)}</properties>')
x += ["\t</node_properties>", "\t<session_state>", '\t\t<window_groups />', "\t</session_state>", "</scheme>"]
OUT.write_text("\n".join(x), encoding="utf-8")
print("saved", OUT)
