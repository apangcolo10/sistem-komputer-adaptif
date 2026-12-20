"""
MODEL DECISION TREE

Pohon keputusan dilatih lewat model/train_decision_tree.py (scikit-learn) dan diekspor ke
model/decision_tree.json. Modul ini memuat JSON tersebut lalu menelusuri pohonnya untuk
memprediksi tingkat penguasaan siswa (Rendah / Sedang / Tinggi). Aplikasi tidak memerlukan
scikit-learn saat berjalan, cukup berkas JSON hasil pelatihan.
"""
import json
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parent / "model" / "decision_tree.json"
_model = None


def muat_model() -> dict:
    """Muat decision_tree.json satu kali, lalu simpan di memori."""
    global _model
    if _model is None:
        with MODEL_PATH.open("r", encoding="utf-8") as f:
            m = json.load(f)
        if not {"fitur", "tree", "algoritma"}.issubset(m):
            raise RuntimeError("Struktur decision_tree.json tidak lengkap.")
        _model = m
    return _model


def prediksi(fitur: dict) -> dict:
    """
    Prediksi tingkat penguasaan siswa.

    fitur: {'benar_keras': int, 'benar_lunak': int, 'benar_kerja': int, 'skor_total': int}
    return: {'kelas': str, 'jalur': [langkah keputusan yang dilalui pohon]}
    """
    m = muat_model()
    node = m["tree"]
    jalur = []
    while "class" not in node:
        nama = m["fitur"][node["feature"]]
        nilai = float(fitur[nama])
        batas = node["threshold"]
        if nilai <= batas:
            jalur.append(f"{nama} = {nilai:g} ≤ {batas:g}")
            node = node["left"]
        else:
            jalur.append(f"{nama} = {nilai:g} > {batas:g}")
            node = node["right"]
    return {"kelas": node["class"], "jalur": jalur}


INFO_KELAS = {
    "Tinggi": ("Penguasaan tinggi", "Kamu sudah menguasai materi dengan baik. Siap untuk tantangan lanjutan."),
    "Sedang": ("Penguasaan sedang", "Kamu sudah paham sebagian besar. Perkuat dengan latihan tambahan."),
    "Rendah": ("Penguasaan rendah", "Kamu perlu mengulang penjelasan dasar sebelum kuis berikutnya."),
}


def info_kelas(kelas: str) -> tuple:
    """Label dan pesan singkat untuk tiap kelas prediksi."""
    return INFO_KELAS.get(kelas, (kelas, ""))
