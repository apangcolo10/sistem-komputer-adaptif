"""
Melatih Decision Tree untuk prediksi tingkat penguasaan siswa.
Dataset dan hasil ekspor berada di folder model/.

Jalankan dari root repository:
    pip install -r requirements-train.txt
    python model/train_decision_tree.py

Catatan: dataset bawaan adalah dataset sintetis dari proyek sumber.
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

FOLDER = Path(__file__).resolve().parent
DATASET = FOLDER / "dataset_latihan.csv"
OUTPUT = FOLDER / "decision_tree.json"
FITUR = ["benar_hardware", "benar_software", "benar_brainware", "skor_total"]

def buat_dataset(path=DATASET):
    rows = []
    for hw in range(0, 5):
        for sw in range(0, 4):
            for bw in range(0, 4):
                total = (hw + sw + bw) * 10
                if total >= 80:
                    label = "Tinggi"
                elif total >= 60:
                    label = "Sedang"
                else:
                    label = "Rendah"
                rows.append([hw, sw, bw, total, label])
    pd.DataFrame(rows, columns=FITUR + ["label"]).to_csv(path, index=False)

def ekspor_pohon(clf):
    tree = clf.tree_

    def node(i):
        if tree.children_left[i] == -1:
            kelas = clf.classes_[tree.value[i][0].argmax()]
            return {"class": str(kelas)}
        return {
            "feature": int(tree.feature[i]),
            "threshold": round(float(tree.threshold[i]), 4),
            "left": node(tree.children_left[i]),
            "right": node(tree.children_right[i]),
        }

    return node(0)

if __name__ == "__main__":
    if not DATASET.exists():
        buat_dataset()

    df = pd.read_csv(DATASET)
    X, y = df[FITUR], df["label"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    clf = DecisionTreeClassifier(criterion="gini", max_depth=4, random_state=42)
    clf.fit(X_train, y_train)

    predictions = clf.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print("Akurasi:", round(accuracy, 4))
    print(classification_report(y_test, predictions))
    print("Confusion matrix:\n", confusion_matrix(
        y_test, predictions, labels=["Rendah", "Sedang", "Tinggi"]
    ))
    print(export_text(clf, feature_names=FITUR))

    model = {
        "algoritma": "Decision Tree (CART, gini, max_depth=4)",
        "fitur": FITUR,
        "kelas": [str(c) for c in clf.classes_],
        "akurasi_uji": round(float(accuracy), 4),
        "jumlah_data": int(len(df)),
        "tree": ekspor_pohon(clf),
    }

    with OUTPUT.open("w", encoding="utf-8") as f:
        json.dump(model, f, indent=2, ensure_ascii=False)

    print(f"Model diekspor ke {OUTPUT}")
