"""Mengambil tangkapan layar widget Orange (Test & Score, Confusion Matrix, ROC Analysis) secara offscreen.

Gambar dirender tanpa menampilkan jendela. Jalankan dengan Python bawaan Orange:  "C:/Program Files/Orange/python.exe" src/06_orange_screenshots.py
Data: heart_disease (Cleveland) bawaan Orange; stratified 5-fold CV; lima model dengan pengaturan bawaan widget.
"""
import os
import warnings
from pathlib import Path

# platform "windows" (bukan offscreen) agar font tersedia; widget tidak ditampilkan, hanya di-grab
warnings.filterwarnings("ignore")

from AnyQt.QtWidgets import QApplication
from Orange.classification import (LogisticRegressionLearner, NaiveBayesLearner, RandomForestLearner, SVMLearner,
                                   TreeLearner)
from Orange.data import Table
from Orange.widgets.evaluate.owconfusionmatrix import OWConfusionMatrix
from Orange.widgets.evaluate.owrocanalysis import OWROCAnalysis
from Orange.widgets.evaluate.owtestandscore import OWTestAndScore
from Orange.widgets.tests.base import WidgetTest

FIG = Path(__file__).resolve().parents[1] / "figures"


class Shot(WidgetTest):
    def runTest(self):
        pass

    def go(self):
        data = Table("heart_disease")
        ts = self.create_widget(OWTestAndScore)
        ts.resampling = OWTestAndScore.KFold
        ts.n_folds = 2           # indeks 2 -> 5 lipatan (NFolds = [2, 3, 5, 10, 20])
        ts.cv_stratified = True
        self.send_signal(ts.Inputs.train_data, data, widget=ts)
        learners = [(LogisticRegressionLearner(), "Logistic Regression"), (NaiveBayesLearner(), "Naive Bayes"),
                    (TreeLearner(), "Decision Tree"), (SVMLearner(probability=True), "SVM"),
                    (RandomForestLearner(random_state=42), "Random Forest")]
        for i, (lrn, nm) in enumerate(learners):
            lrn.name = nm
            self.send_signal(ts.Inputs.learner, lrn, i, widget=ts)
        self.wait_until_finished(ts, timeout=120000)
        res = self.get_output(ts.Outputs.evaluations_results, widget=ts)
        for w, name, size in ((ts, "orange_test_and_score.png", (820, 700)),):
            w.resize(*size); QApplication.processEvents(); w.grab().save(str(FIG / name))
        cm = self.create_widget(OWConfusionMatrix)
        self.send_signal(cm.Inputs.evaluation_results, res, widget=cm)
        cm.selected_learner[:] = [4]  # Random Forest
        cm.resize(760, 520); QApplication.processEvents(); cm.grab().save(str(FIG / "orange_confusion_matrix.png"))
        roc = self.create_widget(OWROCAnalysis)
        self.send_signal(roc.Inputs.evaluation_results, res, widget=roc)
        roc.resize(900, 560); QApplication.processEvents(); roc.grab().save(str(FIG / "orange_roc.png"))
        print("ok")


if __name__ == "__main__":
    Shot.setUpClass()
    s = Shot(); s.setUp(); s.go()
