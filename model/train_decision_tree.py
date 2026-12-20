"""
Melatih model Decision Tree untuk memprediksi tingkat penguasaan siswa
(Rendah / Sedang / Tinggi) lalu mengekspor pohonnya ke decision_tree.json.
File JSON inilah yang dibaca dan dijalankan oleh aplikasi Flask (model_prediksi.py).

Cara pakai:
    pip install scikit-learn pandas
    python train_decision_tree.py

Ganti dataset_latihan.csv dengan data Tugas 4 kelompok Anda bila ada,
asalkan kolom fiturnya sama (benar_keras, benar_lunak, benar_kerja, skor_total, label).
"""
import json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

FITUR = ["benar_keras", "benar_lunak", "benar_kerja", "skor_total"]

def buat_dataset(path="dataset_latihan.csv"):
    """Dataset sintetis: semua kombinasi jawaban benar kuis 10 soal (3 perangkat keras, 3 perangkat lunak, 4 cara kerja/bilangan/logika)."""
    rows = []
    for hw in range(0, 4):
        for sw in range(0, 4):
            for bw in range(0, 5):
                total = (hw + sw + bw) * 10
                if total >= 80:
                    label = "Tinggi"
                elif total >= 60:
                    label = "Sedang"
                else:
                    label = "Rendah"
                rows.append([hw, sw, bw, total, label])
    pd.DataFrame(rows, columns=FITUR + ["label"]).to_csv(path, index=False)

def ekspor_pohon(clf, fitur):
    t = clf.tree_
    def node(i):
        if t.children_left[i] == -1:
            kelas = clf.classes_[t.value[i][0].argmax()]
            return {"class": str(kelas)}
        return {
            "feature": int(t.feature[i]),
            "threshold": round(float(t.threshold[i]), 4),
            "left": node(t.children_left[i]),
            "right": node(t.children_right[i]),
        }
    return node(0)

if __name__ == "__main__":
    try:
        df = pd.read_csv("dataset_latihan.csv")
    except FileNotFoundError:
        buat_dataset()
        df = pd.read_csv("dataset_latihan.csv")

    X, y = df[FITUR], df["label"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    clf = DecisionTreeClassifier(criterion="gini", max_depth=4, random_state=42)
    clf.fit(X_tr, y_tr)

    pred = clf.predict(X_te)
    print("Akurasi:", round(accuracy_score(y_te, pred), 4))
    print(classification_report(y_te, pred))
    print("Confusion matrix:\n", confusion_matrix(y_te, pred, labels=["Rendah", "Sedang", "Tinggi"]))
    print(export_text(clf, feature_names=FITUR))

    model = {
        "algoritma": "Decision Tree (CART, gini, max_depth=4)",
        "fitur": FITUR,
        "kelas": [str(c) for c in clf.classes_],
        "akurasi_uji": round(float(accuracy_score(y_te, pred)), 4),
        "jumlah_data": int(len(df)),
        "tree": ekspor_pohon(clf, FITUR),
    }
    with open("decision_tree.json", "w", encoding="utf-8") as f:
        json.dump(model, f, indent=2, ensure_ascii=False)
    print("Model diekspor ke decision_tree.json")
