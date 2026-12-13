"""Membangun laporan DOCX (artikel) dari hasil di results/ dan figures/. PDF dibuat oleh topdf.ps1 (Word COM)."""
import json
import os

import pandas as pd
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, FIG = os.path.join(ROOT, "results"), os.path.join(ROOT, "figures")
OUT = os.path.join(ROOT, "report", "Benchmark_Diagnostik_Model_Prediktif_Muhammad_Rizky_231250000522.docx")
FONT = "Times New Roman"

M = pd.read_csv(os.path.join(RES, "metrics.csv"))
DG = pd.read_csv(os.path.join(RES, "diagnosis.csv"))
OC = pd.read_csv(os.path.join(RES, "orange_crosscheck.csv")).set_index("model")
BP = json.load(open(os.path.join(RES, "best_params_final.json")))
EDA = json.load(open(os.path.join(RES, "eda.json"), encoding="utf-8"))
MODELS = ["Logistic Regression", "Naive Bayes", "Decision Tree", "SVM", "Random Forest"]
NAMA = {"Logistic Regression": "Regresi Logistik", "Naive Bayes": "Naïve Bayes", "Decision Tree": "Decision Tree",
        "SVM": "SVM", "Random Forest": "Random Forest"}


def m(n, v, c):
    return float(M[(M.model == n) & (M.variant == v)][c].iloc[0])


def d(n, v, c):
    return DG[(DG.model == n) & (DG.variant == v)][c].iloc[0]


def num(x, k=2):
    return f"{x:,.{k}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------- dokumen ----------------
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(2.5), Cm(2.5), Cm(2.5)
st = doc.styles["Normal"]
st.font.name = FONT; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.line_spacing = 1.3; st.paragraph_format.space_after = Pt(6); st.paragraph_format.widow_control = True
for name, size in (("Heading 1", 13), ("Heading 2", 12), ("Heading 3", 12)):
    h = doc.styles[name]
    h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.italic = (name == "Heading 3")
    h.font.color.rgb = RGBColor(0, 0, 0)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        h.element.rPr.rFonts.set(qn(a), FONT)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if h.element.rPr.rFonts.get(qn(a)) is not None:
            del h.element.rPr.rFonts.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10); h.paragraph_format.space_after = Pt(5)
    h.paragraph_format.keep_with_next = True; h.paragraph_format.line_spacing = 1.15
cap = doc.styles["Caption"]
cap.font.name = FONT; cap.font.size = Pt(11); cap.font.bold = False; cap.font.italic = False; cap.font.color.rgb = RGBColor(0, 0, 0)
cap.paragraph_format.space_before = Pt(8); cap.paragraph_format.space_after = Pt(4); cap.paragraph_format.line_spacing = 1.0


def fld(run, instr, cached):
    for t, txt in (("begin", None), ("instr", instr), ("separate", None), ("text", cached), ("end", None)):
        if t == "instr":
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        elif t == "text":
            e = OxmlElement("w:t"); e.text = txt
        else:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        run._r.append(e)


def P(parts, align="j", indent=1.0, after=None, keep=False, size=None, style=None):
    if isinstance(parts, str):
        parts = [(parts, "")]
    p = doc.add_paragraph(style=style)
    for t, f in parts:
        r = p.add_run(t); r.bold = "b" in f; r.italic = "i" in f
        if size: r.font.size = Pt(size)
    p.alignment = {"j": WD_ALIGN_PARAGRAPH.JUSTIFY, "c": WD_ALIGN_PARAGRAPH.CENTER, "l": WD_ALIGN_PARAGRAPH.LEFT}[align]
    if indent and align == "j": p.paragraph_format.first_line_indent = Cm(indent)
    if after is not None: p.paragraph_format.space_after = Pt(after)
    if keep: p.paragraph_format.keep_with_next = True
    return p


def EQ(text, n):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_together = True; p.paragraph_format.space_after = Pt(4)
    p.add_run(f"[[EQ]]{text}#({n})")


def caption_tab(n, text):
    p = doc.add_paragraph(style="Caption"); p.paragraph_format.keep_with_next = True
    r = p.add_run("Tabel "); r.bold = True
    r2 = p.add_run(); r2.bold = True; fld(r2, " SEQ Tabel \\* ARABIC ", str(n))
    p.add_run(". ").bold = True; p.add_run(text).italic = True


def FIG_(path, n, text, width, crop=None):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True; p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(os.path.join(FIG, path), width=Cm(width))
    c = doc.add_paragraph(style="Caption"); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run("Gambar "); r.bold = True
    r2 = c.add_run(); r2.bold = True; fld(r2, " SEQ Gambar \\* ARABIC ", str(n))
    c.add_run(". ").bold = True; c.add_run(text).italic = True


def border(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders"); tcPr.append(b)
    for edge, val in kw.items():
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(val)); e.set(qn("w:color"), "000000"); b.append(e)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexcolor); tcPr.append(s)


def TAB(n, title, header, rows, widths, size=10, center=(), left=(), note=None, shade_fn=None, bold_rows=()):
    caption_tab(n, title)
    t = doc.add_table(rows=1, cols=len(header)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    hdr = t.rows[0]
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); hdr._tr.get_or_add_trPr().append(e)
    for i, h in enumerate(header):
        c = hdr.cells[i]; c.text = ""; p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i in left else WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(h); r.bold = True; r.font.size = Pt(size)
        border(c, top=12, bottom=6); c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        rr = t.add_row()
        e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); rr._tr.get_or_add_trPr().append(e)
        for i, v in enumerate(row):
            c = rr.cells[i]; c.text = ""; p = c.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
            if len(rows) <= 18 and ri < len(rows) - 1: p.paragraph_format.keep_with_next = True
            if i in center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif i not in left: p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = p.add_run(str(v)); r.font.size = Pt(size); r.bold = ri in bold_rows
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if shade_fn:
                col = shade_fn(ri, i)
                if col: shade(c, col)
            if ri == len(rows) - 1: border(c, bottom=12)
    for row in t.rows:
        for i, w in enumerate(widths): row.cells[i].width = Cm(w)
    if note:
        p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(2); p.paragraph_format.line_spacing = 1.0
        r = p.add_run("Catatan. "); r.italic = True; r.font.size = Pt(9)
        r2 = p.add_run(note); r2.font.size = Pt(9)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)


fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fr = fp.add_run(); fr.font.size = Pt(10); fld(fr, " PAGE ", "1")

# ---------------- nilai ringkas ----------------
LR_t, NB_t, DT_t, SV_t, RF_t = (m(n, "tuned", "roc_auc") for n in MODELS)
LR_b, NB_b, DT_b, SV_b, RF_b = (m(n, "baseline", "roc_auc") for n in MODELS)
best_auc = max(MODELS, key=lambda n: m(n, "tuned", "roc_auc"))
best_rec = max(MODELS, key=lambda n: m(n, "tuned", "recall"))
best_prec = max(MODELS, key=lambda n: m(n, "tuned", "precision"))
best_acc = max(MODELS, key=lambda n: m(n, "tuned", "accuracy"))
assert (best_auc, best_rec, best_prec, best_acc) == ("Logistic Regression", "Naive Bayes", "SVM", "SVM")
top4 = [m(n, "tuned", "roc_auc") for n in ("Logistic Regression", "Naive Bayes", "SVM", "Random Forest")]
sd_mean = float(M[M.variant == "tuned"][M.model != "Decision Tree"].auc_fold_sd.mean())
_o = pd.read_csv(os.path.join(RES, "oof_scores.csv"))
ext_b = float(((_o["Naive Bayes|baseline"] < .02) | (_o["Naive Bayes|baseline"] > .98)).mean())
ext_t = float(((_o["Naive Bayes|tuned"] < .02) | (_o["Naive Bayes|tuned"] > .98)).mean())
N = int(EDA["n"]); NPOS = EDA["kelas"]["1 (penyakit jantung)"]; NNEG = EDA["kelas"]["0 (tanpa penyakit)"]

# ---------------- judul ----------------
P([("BENCHMARK DAN DIAGNOSTIK MODEL PREDIKTIF PENYAKIT JANTUNG: PERBANDINGAN REGRESI LOGISTIK, NAÏVE BAYES, DECISION TREE, SVM, DAN RANDOM FOREST DENGAN TUNING HYPERPARAMETER", "b")],
  align="c", after=6, size=14)
P([("Muhammad Rizky (NIM 231250000522)", "b")], align="c", after=0, size=12)
P("Program Studi S1 Sistem Informasi, Fakultas Sains dan Teknologi, Universitas Islam Nahdlatul Ulama (UNISNU) Jepara", align="c", after=0, size=11)
P("Mata kuliah Data Mining. Dosen pengampu: Dr. Agus Subhan Akbar, S.Kom., M.Kom.", align="c", after=10, size=11)

doc.add_heading("Abstrak", level=1)
P([(f"Penelitian ini membandingkan lima algoritma klasifikasi terawasi, yaitu regresi logistik, Naïve Bayes, Decision Tree, Support Vector Machine (SVM), dan Random Forest, "
    f"untuk memprediksi keberadaan penyakit jantung pada {N} pasien (data Heart Disease Cleveland, UCI Machine Learning Repository). Setiap model dievaluasi dalam dua kondisi, "
    "yaitu baseline (parameter bawaan) dan setelah tuning hyperparameter dengan Grid Search atau Random Search, memakai nested ", ""), ("stratified", "i"),
   (" 5-fold cross-validation agar estimasi kinerja tidak bias. Kinerja diukur dengan confusion matrix, precision, recall, F1-score, dan ROC-AUC, dan diagnosis overfitting atau underfitting dilakukan dengan learning curve. "
    f"Hasil menunjukkan model terbaik berdasarkan ROC-AUC adalah {NAMA[best_auc].lower()} setelah tuning (AUC {num(m(best_auc, 'tuned', 'roc_auc'), 3)}), tetapi selisih dengan Naïve Bayes, SVM, dan Random Forest hanya "
    f"{num(max(top4) - min(top4), 3)} dan lebih kecil daripada simpangan baku antarlipatan (±{num(sd_mean, 3)}). Tuning paling bermanfaat pada Decision Tree "
    f"(AUC {num(DT_b, 3)} menjadi {num(DT_t, 3)}; selisih latih–validasi turun dari {num(d('Decision Tree', 'baseline', 'gap'), 3)} menjadi {num(d('Decision Tree', 'tuned', 'gap'), 3)}) dan Naïve Bayes "
    f"(AUC {num(NB_b, 3)} menjadi {num(NB_t, 3)}), sedangkan pada model lain perubahannya dapat diabaikan. Naïve Bayes setelah tuning memiliki recall tertinggi ({num(m('Naive Bayes', 'tuned', 'recall'), 3)}), "
    f"sedangkan SVM memiliki precision dan akurasi tertinggi.", "")], indent=0, after=4)
P([("Kata kunci: ", "b"), ("supervised learning; cross-validation; hyperparameter tuning; learning curve; overfitting; ROC-AUC; penyakit jantung", "i")], align="j", indent=0, after=4, size=11)

# ---------------- 1. Pendahuluan ----------------
doc.add_heading("1. Pendahuluan", level=1)
P("Pemilihan algoritma pembelajaran mesin untuk kasus tertentu tidak cukup berdasarkan satu angka akurasi. Model yang tampak baik pada data latih dapat gagal pada data baru (overfitting), sedangkan model yang terlalu sederhana "
  "tidak menangkap pola data (underfitting). Karena itu, perbandingan model yang adil memerlukan skema validasi yang tidak bocor, penyetelan hyperparameter yang dipisahkan dari data penilaian, serta beberapa metrik yang "
  "menggambarkan jenis kesalahan yang berbeda (Hastie et al., 2009; Cawley & Talbot, 2010).")
P("Pada diagnosis medis, jenis kesalahan tidak setara: pasien sakit yang diprediksi sehat (false negative) umumnya lebih merugikan daripada pasien sehat yang diprediksi sakit (false positive). "
  "Oleh sebab itu, selain ROC-AUC dan akurasi, penelitian ini membahas precision, recall, F1-score, dan confusion matrix. Tujuan penelitian adalah (1) membangun lima model baseline; "
  "(2) mengoptimasinya dengan Grid Search atau Random Search di dalam cross-validation; (3) mengevaluasi dan membandingkan kinerjanya; dan (4) mendiagnosis bias–varians tiap model dengan learning curve.")

# ---------------- 2. Metodologi ----------------
doc.add_heading("2. Metodologi Penelitian", level=1)
doc.add_heading("2.1 Data", level=2)
P([("Data yang digunakan adalah ", ""), ("Heart Disease", "i"),
   (f" dari UCI Machine Learning Repository (Janosi et al., 1988), subset Cleveland Clinic Foundation (Detrano et al., 1989), berisi {N} pasien dan 13 atribut klinis. "
    "Atribut asli ‘num’ bernilai 0 sampai 4 menyatakan derajat penyempitan pembuluh darah; sesuai praktik umum, atribut ini dibinerkan menjadi "
    f"0 (tanpa penyakit; {NNEG} pasien) dan 1 (ada penyakit jantung; {NPOS} pasien, {num(EDA['rasio_positif'] * 100, 1)}%). Distribusi kelas relatif seimbang sehingga metrik berbasis ambang seperti akurasi masih bermakna, "
    "namun stratifikasi tetap dipakai pada seluruh pembagian data. Daftar atribut disajikan pada Tabel 1.", "")], indent=1.0)
TAB(1, "Atribut dataset Heart Disease (Cleveland)", ["Atribut", "Keterangan", "Tipe"],
    [["age", "Usia (tahun)", "Numerik"], ["sex", "Jenis kelamin (1 = pria, 0 = wanita)", "Biner"],
     ["cp", "Tipe nyeri dada (1–4)", "Nominal"], ["trestbps", "Tekanan darah saat istirahat (mm Hg)", "Numerik"],
     ["chol", "Kolesterol serum (mg/dl)", "Numerik"], ["fbs", "Gula darah puasa > 120 mg/dl (1 = ya)", "Biner"],
     ["restecg", "Hasil EKG saat istirahat (0–2)", "Nominal"], ["thalach", "Detak jantung maksimum tercapai", "Numerik"],
     ["exang", "Angina akibat olahraga (1 = ya)", "Biner"], ["oldpeak", "Depresi segmen ST akibat olahraga", "Numerik"],
     ["slope", "Kemiringan segmen ST puncak olahraga (1–3)", "Nominal"], ["ca", "Jumlah pembuluh utama berwarna fluoroskopi (0–3)", "Ordinal (numerik)"],
     ["thal", "Thalassemia (3 = normal, 6 = cacat tetap, 7 = cacat reversibel)", "Nominal"],
     ["target", "Penyakit jantung (num > 0)", "Biner (kelas)"]],
    [2.4, 9.2, 3.4], size=9.5, left=(0, 1, 2))
P(f"Nilai hilang hanya ditemukan pada atribut ca ({EDA['hilang']['ca']} pasien) dan thal ({EDA['hilang']['thal']} pasien), atau {EDA['baris_hilang']} baris. Baris tersebut tidak dibuang, tetapi diimputasi di dalam pipeline "
  "(median untuk numerik, modus untuk kategorik) menggunakan statistik data latih saja. Atribut nominal (cp, restecg, slope, thal) dikodekan one-hot, atribut numerik kontinu (age, trestbps, chol, thalach, oldpeak) distandardisasi "
  "(rerata 0, simpangan baku 1), dan atribut biner serta ca dipakai apa adanya. Seluruh langkah praproses berada di dalam objek Pipeline scikit-learn sehingga dipelajari ulang pada tiap lipatan latih dan tidak membocorkan informasi data validasi.", indent=1.0)

doc.add_heading("2.2 Metode", level=2)
doc.add_heading("2.2.1 Model prediktif", level=3)
P("Lima algoritma dibandingkan. Regresi logistik memodelkan peluang kelas positif dengan fungsi sigmoid atas kombinasi linier fitur (Persamaan 1). "
  "Naïve Bayes menghitung peluang posterior dengan asumsi fitur saling bebas bersyarat kelas (Persamaan 2); varian Gaussian dipakai dengan parameter penghalusan var_smoothing. "
  "Decision Tree membelah data secara rekursif dengan kriteria ketidakmurnian, misalnya Gini (Persamaan 3). SVM mencari hyperplane dengan margin maksimum dan penalti galat ξ berbobot C (Persamaan 4), dengan kernel linier atau RBF. "
  "Random Forest merata-ratakan banyak pohon yang dilatih pada sampel bootstrap dengan subset fitur acak (Breiman, 2001).", indent=1.0, keep=True)
EQ("P(y=1|x)=1/(1+e^(-(β_0+β^T x)))", 1)
EQ("P(y|x)∝P(y)∏_(j=1)^p P(x_j |y)", 2)
EQ("G=1-∑_(k=1)^K p_k^2", 3)
EQ("min_(w,b,ξ) (1/2 ‖w‖^2+C∑_(i=1)^n ξ_i )", 4)

doc.add_heading("2.2.2 Validasi dan tuning hyperparameter", level=3)
P("Kinerja diestimasi dengan nested cross-validation (Cawley & Talbot, 2010). Lingkaran luar memakai Stratified K-Fold dengan K = 5 (acak, seed 42): pada tiap lipatan, 80% data menjadi data latih dan 20% menjadi data uji "
  "yang tidak pernah dilihat saat tuning. Lingkaran dalam adalah Stratified 5-Fold pada data latih lipatan tersebut untuk Grid Search CV (ruang parameter kecil) atau Random Search CV (Bergstra & Bengio, 2012; ruang parameter Random Forest, 40 kombinasi acak) "
  "dengan kriteria ROC-AUC. Parameter terbaik dipakai melatih ulang model pada seluruh data latih lipatan, lalu dinilai pada lipatan uji. Prediksi seluruh lipatan uji digabungkan menjadi satu prediksi out-of-fold untuk "
  f"seluruh {N} pasien sehingga confusion matrix dan kurva ROC dihitung dari prediksi yang tidak pernah dilihat model. Model baseline dievaluasi pada lipatan luar yang sama dengan hyperparameter bawaan, sehingga perbandingan baseline dan tuned berpasangan.", indent=1.0)
TAB(2, "Ruang pencarian hyperparameter dan parameter terbaik (pencarian pada seluruh data)", ["Model", "Metode", "Ruang pencarian", "Parameter terbaik"],
    [["Regresi Logistik", "Grid (12)", "C ∈ {0,001; 0,01; 0,1; 1; 10; 100}; penalti ∈ {L1, L2}", f"C = {BP['Logistic Regression']['params']['clf__C']}, L2"],
     ["Naïve Bayes", "Grid (10)", "var_smoothing ∈ 10⁻⁹ … 10⁰ (10 nilai logaritmik)", f"var_smoothing = {BP['Naive Bayes']['params']['clf__var_smoothing']}"],
     ["Decision Tree", "Grid (70)", "max_depth ∈ {2, 3, 4, 5, 7, 10, tanpa batas}; min_samples_leaf ∈ {1, 2, 5, 10, 20}; kriteria ∈ {gini, entropy}",
      f"max_depth = {BP['Decision Tree']['params']['clf__max_depth']}; min_samples_leaf = {BP['Decision Tree']['params']['clf__min_samples_leaf']}; gini"],
     ["SVM", "Grid (40)", "kernel ∈ {RBF, linier}; C ∈ {0,01; 0,1; 1; 10; 100}; gamma ∈ {scale; 0,001; 0,01; 0,1}",
      f"RBF; C = {BP['SVM']['params']['clf__C']}; gamma = {BP['SVM']['params']['clf__gamma']}"],
     ["Random Forest", "Random (40 dari 360)", "n_estimators ∈ {100, 200, 300, 500}; max_depth ∈ {2, 3, 4, 5, 8, tanpa batas}; min_samples_leaf ∈ {1, 2, 4, 8, 16}; max_features ∈ {sqrt, log2, 0,5}",
      f"n_estimators = {BP['Random Forest']['params']['clf__n_estimators']}; max_depth = {BP['Random Forest']['params']['clf__max_depth']}; min_samples_leaf = {BP['Random Forest']['params']['clf__min_samples_leaf']}; max_features = {BP['Random Forest']['params']['clf__max_features']}"]],
    [2.8, 2.2, 6.0, 4.4], size=9, left=(0, 1, 2, 3),
    note="Angka dalam kurung adalah jumlah kombinasi. Kolom terakhir berasal dari pencarian pada seluruh data (untuk model akhir dan learning curve); tiap lipatan luar melakukan pencarian sendiri.")

doc.add_heading("2.2.3 Metrik evaluasi", level=3)
P("Metrik dihitung dari confusion matrix dengan kelas 1 (penyakit jantung) sebagai kelas positif dan ambang keputusan baku (peluang 0,5; skor decision function 0 untuk SVM):", indent=1.0, keep=True)
EQ("Accuracy=(TP+TN)/(TP+TN+FP+FN)", 5)
EQ("Precision=TP/(TP+FP)", 6)
EQ("Recall=TP/(TP+FN)", 7)
EQ("F_1=(2∙Precision∙Recall)/(Precision+Recall)", 8)
P("Precision menjawab ‘dari semua yang diprediksi sakit, berapa yang benar sakit’, sedangkan recall menjawab ‘dari semua yang benar sakit, berapa yang terdeteksi’. "
  "ROC-AUC mengukur kemampuan memisahkan kedua kelas tanpa bergantung pada ambang, yaitu luas di bawah kurva true positive rate terhadap false positive rate (Fawcett, 2006):", indent=0, keep=True)
EQ("AUC=∫_0^1 TPR d(FPR)", 9)
P(f"ROC-AUC dilaporkan dari prediksi out-of-fold gabungan, bersama rerata dan simpangan baku AUC per lipatan luar (n = 5) sebagai gambaran kestabilan.", indent=0)

doc.add_heading("2.2.4 Diagnostik bias–varians dengan learning curve", level=3)
P("Learning curve menggambarkan ROC-AUC data latih dan data validasi terhadap ukuran data latih. Kurva dihitung dengan Repeated Stratified 5-Fold (3 pengulangan) pada delapan ukuran data latih "
  "(10% hingga 100% dari lipatan latih). Diagnosis memakai aturan berikut (heuristik, bukan uji statistik): selisih latih–validasi pada ukuran terbesar (Persamaan 10) ≥ 0,10 menandakan overfitting (varians tinggi); "
  "bila selisih kecil tetapi AUC validasi < 0,80 menandakan underfitting (bias tinggi); selisih 0,05–0,10 disebut fit baik dengan varians sedang; selainnya fit baik.", indent=1.0, keep=True)
EQ("Selisih=AUC_latih-AUC_validasi", 10)
P("Tuning dan learning curve memakai hyperparameter dari pencarian pada seluruh data, sehingga curve model tuned sedikit optimistis untuk data validasinya; hal ini dibahas pada Subbab 3.7.", indent=0)

doc.add_heading("2.2.5 Perangkat lunak", level=3)
P("Analisis utama ditulis dalam Python 3.11 dengan scikit-learn (Pedregosa et al., 2011), pandas, dan matplotlib, seluruhnya dengan seed acak tetap (42) agar dapat direproduksi. "
  "Sebagai verifikasi independen dan dokumentasi alur visual, model baseline juga dijalankan pada Orange Data Mining (Demšar et al., 2013) versi 3.41, dengan workflow File → Test and Score → Confusion Matrix dan ROC Analysis. Seluruh kode, data, hasil, dan workflow tersedia di repositori https://github.com/mrizkymxx/benchmark-heart-disease-ml.", indent=1.0)

# ---------------- 3. Hasil ----------------
doc.add_heading("3. Hasil dan Pembahasan", level=1)
doc.add_heading("3.1 Karakteristik data", level=2)
P(f"Dataset berisi {N} pasien dengan {NPOS} kasus positif ({num(EDA['rasio_positif'] * 100, 1)}%) dan {NNEG} negatif (Gambar 1). Kelas hampir seimbang sehingga tidak diperlukan resampling atau pembobotan kelas. "
  "Atribut dengan korelasi terkuat terhadap target menjadi indikasi awal fitur yang paling informatif bagi model, yang pada Gambar 1 terlihat terutama pada thal (r = 0,53), ca (0,46), exang (0,43), oldpeak (0,43), cp (0,41), dan thalach (−0,42; detak jantung maksimum lebih rendah pada pasien sakit). Korelasi atribut nominal seperti thal dan cp hanya indikatif karena kodenya tidak berskala interval.", indent=1.0)
FIG_("fig1_eda.png", 1, "Distribusi kelas (kiri) dan korelasi Pearson fitur terhadap target (kanan)", 14.0)

doc.add_heading("3.2 Perbandingan baseline dan model setelah tuning", level=2)
rows = []
for n in MODELS:
    for v, lab in (("baseline", "Baseline"), ("tuned", "Tuned")):
        rows.append([NAMA[n] if v == "baseline" else "", lab, num(m(n, v, "accuracy"), 3), num(m(n, v, "precision"), 3), num(m(n, v, "recall"), 3), num(m(n, v, "f1"), 3),
                     num(m(n, v, "roc_auc"), 3), f"{num(m(n, v, 'auc_fold_mean'), 3)} ± {num(m(n, v, 'auc_fold_sd'), 3)}"])
bold = [i for i, n in enumerate(MODELS * 2) if False]
TAB(3, f"Kinerja model pada prediksi out-of-fold nested Stratified 5-Fold CV (n = {N})",
    ["Model", "Varian", "Akurasi", "Precision", "Recall", "F1", "ROC-AUC", "AUC per lipatan"], rows,
    [3.0, 1.7, 1.5, 1.7, 1.5, 1.3, 1.6, 2.8], size=9, left=(0, 1),
    note="Kelas positif = penyakit jantung. Metrik dihitung dari prediksi gabungan seluruh lipatan uji. ‘AUC per lipatan’ = rerata ± simpangan baku (n = 5).",
    shade_fn=lambda ri, ci: "F2F2F2" if (ri // 2) % 2 == 1 else None)
P([(f"Pada Tabel 3, ROC-AUC tertinggi dicapai {NAMA[best_auc].lower()} setelah tuning ({num(LR_t, 3)}), disusul Naïve Bayes ({num(NB_t, 3)}), Random Forest ({num(RF_t, 3)}), dan SVM ({num(SV_t, 3)}), sedangkan Decision Tree tertinggal jauh ({num(DT_t, 3)}). ", ""),
   (f"Selisih antara keempat model teratas hanya {num(max(top4) - min(top4), 3)}, lebih kecil daripada simpangan baku AUC antarlipatan (rerata ±{num(sd_mean, 3)}), sehingga dengan {N} pasien keempatnya tidak dapat dibedakan secara meyakinkan; "
    "urutan di antara mereka sebaiknya tidak dianggap pasti. Satu-satunya perbedaan yang jelas adalah Decision Tree yang lebih lemah.", "")], indent=1.0)
P(f"Manfaat tuning sangat tidak merata. Pada Decision Tree, AUC naik dari {num(DT_b, 3)} menjadi {num(DT_t, 3)} (+{num(DT_t - DT_b, 3)}) karena pohon bawaan tumbuh tanpa batas dan menghafal data latih; pembatasan max_depth = 4 dan min_samples_leaf = 10 menghasilkan pohon yang lebih umum. "
  f"Pada Naïve Bayes AUC naik dari {num(NB_b, 3)} menjadi {num(NB_t, 3)} (+{num(NB_t - NB_b, 3)}): penghalusan var_smoothing = 0,1 melunakkan estimasi varians Gaussian pada fitur hasil one-hot yang hampir konstan dalam tiap kelas. "
  f"Pada pengaturan bawaan, {num(ext_b * 100, 1)}% skor out-of-fold berada di bawah 0,02 atau di atas 0,98; setelah tuning turun menjadi {num(ext_t * 100, 1)}%, sehingga skor lebih berjenjang dan peringkat pasien lebih informatif. Sebaliknya, pada regresi logistik (selisih AUC {num(LR_t - LR_b, 3)}), SVM ({num(SV_t - SV_b, 3)}), dan Random Forest ({num(RF_t - RF_b, 3)}) perubahan AUC berada jauh di dalam kisaran derau sehingga tuning tidak memberi peningkatan yang terbukti, "
  "karena nilai bawaan model-model ini sudah wajar untuk data yang telah distandardisasi. Pada Random Forest tuning bahkan sedikit menurunkan AUC dengan waktu komputasi paling besar (Tabel 6), sehingga untuk dataset sekecil ini hasilnya tidak sebanding dengan biayanya.", indent=1.0)

doc.add_heading("3.3 Kurva ROC", level=2)
P(f"Gambar 2 menampilkan kurva ROC dari prediksi out-of-fold. Sebelum tuning, kurva Decision Tree berbentuk hampir dua segmen lurus (AUC {num(DT_b, 3)}) karena daun pohon penuh hanya menghasilkan skor 0 atau 1, sehingga hanya ada sedikit ambang yang berbeda. "
  "Setelah pembatasan kedalaman, skor menjadi lebih bertahap dan kurva naik secara halus, tetapi tetap di bawah model lain. Kurva Naïve Bayes meningkat jelas setelah tuning, "
  "dan keempat model lainnya hampir berhimpit, yang konsisten dengan selisih AUC yang kecil pada Tabel 3.", indent=1.0)
FIG_("fig2_roc.png", 2, "Kurva ROC dari prediksi out-of-fold: model baseline (kiri) dan setelah tuning (kanan)", 15.0)

doc.add_heading("3.4 Confusion matrix, precision, dan recall", level=2)
rows = []
for n in MODELS:
    for v, lab in (("baseline", "Baseline"), ("tuned", "Tuned")):
        rows.append([NAMA[n] if v == "baseline" else "", lab] + [int(m(n, v, c)) for c in ("tn", "fp", "fn", "tp")] +
                    [num(m(n, v, "tn") / (m(n, v, "tn") + m(n, v, "fp")), 3)])
TAB(4, "Confusion matrix out-of-fold (kelas positif = penyakit jantung)", ["Model", "Varian", "TN", "FP", "FN", "TP", "Spesifisitas"], rows,
    [3.4, 2.0, 1.4, 1.4, 1.4, 1.4, 2.4], size=9.5, left=(0, 1), center=(2, 3, 4, 5, 6),
    note="TN = benar-benar sehat diprediksi sehat; FP = sehat diprediksi sakit; FN = sakit diprediksi sehat; TP = sakit diprediksi sakit. Spesifisitas = TN/(TN+FP).",
    shade_fn=lambda ri, ci: "F2F2F2" if (ri // 2) % 2 == 1 else None)
fn_nb, fn_sv, fn_dt = int(m("Naive Bayes", "tuned", "fn")), int(m("SVM", "tuned", "fn")), int(m("Decision Tree", "tuned", "fn"))
fp_nb, fp_sv = int(m("Naive Bayes", "tuned", "fp")), int(m("SVM", "tuned", "fp"))
P(f"Trade-off precision–recall terlihat jelas pada Tabel 4 dan Gambar 3. SVM setelah tuning paling konservatif: precision {num(m('SVM', 'tuned', 'precision'), 3)} dan false positive terendah ({fp_sv}), tetapi {fn_sv} pasien sakit terlewat "
  f"(recall {num(m('SVM', 'tuned', 'recall'), 3)}). Naïve Bayes setelah tuning lebih agresif: recall tertinggi ({num(m('Naive Bayes', 'tuned', 'recall'), 3)}; hanya {fn_nb} false negative), dengan harga {fp_nb} false positive "
  f"(precision {num(m('Naive Bayes', 'tuned', 'precision'), 3)}). Bila prioritas klinis adalah tidak melewatkan pasien, Naïve Bayes tuned lebih sesuai walaupun AUC-nya sedikit di bawah regresi logistik; "
  f"bila ingin meminimalkan rujukan yang tidak perlu, SVM tuned lebih sesuai. Decision Tree tuned paling banyak melewatkan pasien ({fn_dt} false negative). "
  "Karena seluruh angka memakai ambang baku, preferensi ini dapat digeser dengan mengubah ambang keputusan (threshold tuning), yang tidak dilakukan pada penelitian ini.", indent=1.0)
FIG_("fig3_confusion.png", 3, "Confusion matrix out-of-fold model setelah tuning (baris = aktual, kolom = prediksi)", 15.5)

doc.add_heading("3.5 Learning curve dan diagnosis overfitting/underfitting", level=2)
P("Gambar 4 dan 5 menyajikan learning curve sebelum dan sesudah tuning, dan Tabel 5 merangkum diagnosisnya pada ukuran data latih terbesar (242 pasien per lipatan).", indent=1.0)
FIG_("fig4_lc_baseline.png", 4, "Learning curve ROC-AUC model baseline (area berwarna = ± satu simpangan baku)", 14.5)
FIG_("fig5_lc_tuned.png", 5, "Learning curve ROC-AUC model setelah tuning", 14.5)
rows = []
for n in MODELS:
    for v, lab in (("baseline", "Baseline"), ("tuned", "Tuned")):
        rows.append([NAMA[n] if v == "baseline" else "", lab, num(d(n, v, "auc_latih"), 3), num(d(n, v, "auc_valid"), 3), num(d(n, v, "gap"), 3), d(n, v, "diagnosis")])
TAB(5, "Diagnosis bias–varians berdasarkan learning curve (n latih = 242)", ["Model", "Varian", "AUC latih", "AUC validasi", "Selisih", "Diagnosis"], rows,
    [3.0, 1.7, 1.7, 2.0, 1.5, 5.1], size=9, left=(0, 1, 5), shade_fn=lambda ri, ci: "F2F2F2" if (ri // 2) % 2 == 1 else None,
    note="Diagnosis menurut aturan pada Subbab 2.2.4; AUC validasi adalah rerata Repeated Stratified 5-Fold (3 pengulangan).")
P([("Decision Tree baseline adalah satu-satunya kasus overfitting yang jelas. ", "b"),
   (f"AUC latihnya {num(d('Decision Tree', 'baseline', 'auc_latih'), 3)} (sempurna), tetapi AUC validasinya hanya {num(d('Decision Tree', 'baseline', 'auc_valid'), 3)}, selisih {num(d('Decision Tree', 'baseline', 'gap'), 3)}, "
    "dan kurva latih serta validasi tidak menyatu pada ukuran data terbesar. Setelah tuning, selisih menyempit menjadi "
    f"{num(d('Decision Tree', 'tuned', 'gap'), 3)} dan AUC validasi naik ke {num(d('Decision Tree', 'tuned', 'auc_valid'), 3)}, meskipun kurva validasinya masih sedikit naik pada ujung kanan "
    f"(+{num(d('Decision Tree', 'tuned', 'kenaikan_valid_60_100'), 3)} dari 60% ke 100% data), yang menandakan tambahan data masih akan membantu pohon ini.", "")], indent=1.0)
P([("Regresi logistik, Naïve Bayes (tuned), dan SVM (tuned) fit baik dengan bias dan varians rendah. ", "b"),
   (f"Selisih latih–validasi hanya {num(d('Logistic Regression', 'tuned', 'gap'), 3)}, {num(d('Naive Bayes', 'tuned', 'gap'), 3)}, dan {num(d('SVM', 'tuned', 'gap'), 3)}, dan kurva validasi mendatar pada AUC sekitar 0,91 sejak ±150 pasien. "
    "Plateau dengan selisih kecil menunjukkan bahwa menambah data tidak akan banyak membantu; batas kinerjanya ditentukan oleh informasi pada 13 fitur dan kapasitas model, bukan oleh varians. "
    "Pada Naïve Bayes baseline, selisihnya juga kecil, tetapi AUC validasinya lebih rendah (" + num(d('Naive Bayes', 'baseline', 'auc_valid'), 3) + "), yaitu masalah kualitas skor (sebagian besar skor ekstrem, Subbab 3.2), bukan overfitting klasik.", "")], indent=1.0)
P([("Random Forest memperlihatkan varians sedang. ", "b"),
   (f"AUC latih mendekati 1 ({num(d('Random Forest', 'baseline', 'auc_latih'), 3)} pada baseline dan {num(d('Random Forest', 'tuned', 'auc_latih'), 3)} setelah tuning), tetapi AUC validasi stabil di {num(d('Random Forest', 'tuned', 'auc_valid'), 3)} "
    f"dan tidak menurun ketika data bertambah. Ini ciri khas ansambel pohon dalam: tiap sampel bootstrap dihafal sebagian oleh pohon, tetapi rata-rata banyak pohon menekan varians. Selisih {num(d('Random Forest', 'baseline', 'gap'), 3)} "
    f"(baseline) dan {num(d('Random Forest', 'tuned', 'gap'), 3)} (tuned) berada di kategori sedang dan tidak merugikan kinerja validasi. ", ""),
   ("Tidak ada model yang mengalami underfitting", "b"), (" menurut aturan di atas: seluruh AUC validasi di atas 0,80.", "")], indent=1.0)

doc.add_heading("3.6 Trade-off antarmodel", level=2)
interp = {"Logistic Regression": "Tinggi (koefisien)", "Naive Bayes": "Tinggi", "Decision Tree": "Tinggi (aturan)", "SVM": "Rendah", "Random Forest": "Sedang–rendah"}
rows = []
for n in MODELS:
    rows.append([NAMA[n], num(m(n, "tuned", "roc_auc"), 3), num(m(n, "tuned", "recall"), 3), num(m(n, "tuned", "precision"), 3),
                 num(d(n, "tuned", "gap"), 3), num(m(n, "tuned", "detik"), 1), interp[n]])
TAB(6, "Ringkasan trade-off model setelah tuning", ["Model", "ROC-AUC", "Recall", "Precision", "Selisih latih–valid.", "Waktu tuning (dtk)", "Interpretabilitas"], rows,
    [3.2, 1.7, 1.5, 1.8, 2.0, 2.0, 2.8], size=9, left=(0, 6),
    note="Waktu tuning = total lima lipatan luar pada satu komputer (n_jobs = semua inti); hanya sebagai perbandingan relatif. Interpretabilitas adalah penilaian kualitatif penulis.")
P(f"Dari sisi kinerja, regresi logistik dan Naïve Bayes setara dengan SVM dan Random Forest tetapi jauh lebih murah (tuning {num(m('Logistic Regression', 'tuned', 'detik'), 1)} dan {num(m('Naive Bayes', 'tuned', 'detik'), 1)} detik "
  f"dibanding {num(m('Random Forest', 'tuned', 'detik'), 1)} detik untuk Random Forest) dan lebih mudah dijelaskan, yang penting pada konteks klinis. Karena kinerjanya tidak dapat dibedakan secara meyakinkan, "
  "prinsip kesederhanaan menjadikan regresi logistik pilihan baku yang beralasan untuk dataset ini. Model nonlinier yang lebih fleksibel (SVM RBF dan Random Forest) tidak memberi keuntungan terukur, "
  "yang menunjukkan bahwa pada 13 fitur ini batas keputusan kelas sudah cukup didekati secara linier. Decision Tree tunggal murah dan mudah dibaca, tetapi memiliki bias dan varians tertinggi sehingga hanya layak dipakai bila "
  "keterbacaan aturan lebih penting daripada akurasi.", indent=1.0)

doc.add_heading("3.7 Verifikasi dengan Orange Data Mining dan keterbatasan", level=2)
P("Untuk memverifikasi hasil dan mendokumentasikan alur secara visual, workflow pada Gambar 6 dibuat di Orange: widget File memuat dataset Heart Disease, lima learner (Logistic Regression, Naive Bayes, Tree, SVM, Random Forest) "
  "dihubungkan ke Test and Score dengan Cross validation 5 lipatan terstratifikasi, dan hasilnya diteruskan ke Confusion Matrix dan ROC Analysis. Widget Test and Score (Gambar 7) dan ROC Analysis (Gambar 8) menampilkan "
  "model dengan pengaturan bawaan Orange.", indent=1.0)
FIG_("orange_workflow_raw.png", 6, "Workflow Orange Data Mining untuk benchmark lima model dengan Stratified 5-fold cross-validation", 13.0)
FIG_("orange_ts_crop.png", 7, "Hasil widget Test and Score (Stratified 5-fold CV): AUC, akurasi (CA), F1, precision, recall, dan MCC", 12.0)
FIG_("orange_roc_crop.png", 8, "Kurva ROC dari widget ROC Analysis untuk lima model (kelas target = 0 pada tampilan widget)", 12.5)
rows = []
for n in MODELS:
    rows.append([NAMA[n], num(OC.loc[n, "AUC"], 3), num(LR_b if n == "Logistic Regression" else m(n, "baseline", "roc_auc"), 3),
                 num(OC.loc[n, "F1"], 3), num(m(n, "baseline", "f1"), 3)])
TAB(7, "AUC dan F1 model baseline: Orange versus scikit-learn (Stratified 5-fold CV, seed 42)", ["Model", "AUC Orange", "AUC scikit-learn", "F1 Orange", "F1 scikit-learn"], rows,
    [3.8, 2.4, 3.0, 2.4, 3.0], size=9.5, left=(0,),
    note="F1 untuk kelas positif. Praproses Orange (impute rerata, one-hot, normalisasi) dan implementasi tiap learner berbeda dari pipeline scikit-learn, sehingga angka tidak identik. Angka pada Gambar 7 dihasilkan widget dalam proses terpisah dan dapat berbeda pada desimal ketiga untuk SVM (AUC 0,888 pada widget versus 0,890 di sini) karena kalibrasi probabilitas SVM bersifat acak.")
P(f"Urutan kinerja konsisten: regresi logistik dan Naïve Bayes teratas (AUC Orange {num(OC.loc['Logistic Regression', 'AUC'], 3)} dan {num(OC.loc['Naive Bayes', 'AUC'], 3)}), Decision Tree terendah ({num(OC.loc['Decision Tree', 'AUC'], 3)}). "
  f"Perbedaan terbesar terlihat pada Naïve Bayes (AUC Orange {num(OC.loc['Naive Bayes', 'AUC'], 3)} versus scikit-learn baseline {num(NB_b, 3)}): Orange mendiskretisasi fitur numerik, sedangkan Gaussian Naive Bayes pada scikit-learn bekerja pada fitur hasil one-hot, "
  f"dan perbedaan ini sejalan dengan temuan bahwa Naïve Bayes sangat sensitif terhadap penanganan fitur. Orange tidak menyediakan Grid Search atau learning curve bawaan untuk seluruh model, "
  "sehingga tahap tuning dan diagnostik dilakukan dengan scikit-learn.", indent=1.0)
P("Keterbatasan penelitian: (1) hanya 303 pasien dari satu pusat, sehingga selisih kecil antarmodel tidak dapat dibedakan dan generalisasi ke populasi lain tidak terjamin; (2) learning curve model tuned memakai hyperparameter dari pencarian pada seluruh data "
  "sehingga sedikit optimistis, dan tidak diulangi di dalam lipatan; (3) ambang keputusan tidak dioptimasi, padahal pada konteks medis ambang dapat dipilih berdasarkan biaya kesalahan; (4) atribut ‘ca’ diperlakukan sebagai numerik dan hanya satu skema praproses yang diuji; "
  "(5) tidak dilakukan uji signifikansi berpasangan karena jumlah lipatan kecil; (6) aturan diagnosis (ambang selisih 0,10 dan 0,05) adalah heuristik.", indent=1.0)

# ---------------- 4. Kesimpulan ----------------
doc.add_heading("4. Kesimpulan", level=1)
P(f"Lima model prediktif penyakit jantung dibandingkan dengan nested Stratified 5-fold cross-validation. Regresi logistik, Naïve Bayes, SVM, dan Random Forest mencapai ROC-AUC {num(min(top4), 3)}–{num(max(top4), 3)} setelah tuning "
  f"tanpa perbedaan yang dapat dipastikan, sedangkan Decision Tree jauh lebih lemah ({num(DT_t, 3)}). Tuning hyperparameter hanya bermanfaat pada model yang bermasalah pada pengaturan bawaannya: Decision Tree yang overfitting "
  f"(selisih {num(d('Decision Tree', 'baseline', 'gap'), 3)} menjadi {num(d('Decision Tree', 'tuned', 'gap'), 3)}) dan Naïve Bayes dengan skor yang terlalu ekstrem. Learning curve menunjukkan tidak ada model underfitting dan menunjukkan bahwa kinerja "
  f"model sederhana sudah mendatar pada AUC sekitar 0,91, sehingga peningkatan lebih lanjut lebih mungkin berasal dari fitur dan data tambahan daripada algoritma yang lebih kompleks. "
  f"Untuk dataset ini, regresi logistik adalah pilihan seimbang (AUC tertinggi, murah, dapat dijelaskan); bila meminimalkan false negative diutamakan, Naïve Bayes tuned (recall {num(m('Naive Bayes', 'tuned', 'recall'), 3)}) layak dipertimbangkan, "
  "dengan catatan ambang keputusan dapat dioptimasi lebih lanjut. Penelitian lanjutan disarankan menambah dataset (misalnya German Credit atau Telco Churn), memakai validasi silang berulang, dan menguji kalibrasi serta threshold tuning.", indent=1.0)

doc.add_heading("Daftar Pustaka", level=1)
for r in [
    "Bergstra, J., & Bengio, Y. (2012). Random search for hyper-parameter optimization. Journal of Machine Learning Research, 13, 281–305.",
    "Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32.",
    "Cawley, G. C., & Talbot, N. L. C. (2010). On over-fitting in model selection and subsequent selection bias in performance evaluation. Journal of Machine Learning Research, 11, 2079–2107.",
    "Demšar, J., Curk, T., Erjavec, A., Gorup, Č., Hočevar, T., Milutinovič, M., … Zupan, B. (2013). Orange: Data mining toolbox in Python. Journal of Machine Learning Research, 14, 2349–2353.",
    "Detrano, R., Janosi, A., Steinbrunn, W., Pfisterer, M., Schmid, J. J., Sandhu, S., … Froelicher, V. (1989). International application of a new probability algorithm for the diagnosis of coronary artery disease. The American Journal of Cardiology, 64(5), 304–310.",
    "Fawcett, T. (2006). An introduction to ROC analysis. Pattern Recognition Letters, 27(8), 861–874.",
    "Hastie, T., Tibshirani, R., & Friedman, J. (2009). The elements of statistical learning: Data mining, inference, and prediction (ed. ke-2). Springer.",
    "Janosi, A., Steinbrunn, W., Pfisterer, M., & Detrano, R. (1988). Heart disease [Data set]. UCI Machine Learning Repository. https://doi.org/10.24432/C52P4X",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
]:
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1.0); p.paragraph_format.first_line_indent = Cm(-1.0)
    p.paragraph_format.line_spacing = 1.15; p.paragraph_format.space_after = Pt(5); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run(r)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("saved", OUT)
