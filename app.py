from flask import Flask, request, jsonify
from pathlib import Path
import json
import os
import hmac

app = Flask(__name__)

MODEL_PATH = Path(__file__).parent / "model" / "decision_tree.json"

def load_model():
    try:
        with MODEL_PATH.open("r", encoding="utf-8") as f:
            model = json.load(f)
    except FileNotFoundError:
        raise RuntimeError("File model/decision_tree.json tidak ditemukan.")
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Format decision_tree.json tidak valid: {exc}")
    required = {"fitur", "tree", "algoritma"}
    if not required.issubset(model):
        raise RuntimeError("Struktur model tidak lengkap.")
    return model

MODEL = load_model()

def check_api_key():
    """Jika API_SECRET diatur pada Render, endpoint prediksi wajib memakai X-API-Key."""
    expected = os.environ.get("API_SECRET", "")
    if not expected:
        # Fail closed: jangan membuka endpoint prediksi jika secret belum disetel.
        return False
    supplied = request.headers.get("X-API-Key", "")
    return bool(supplied) and hmac.compare_digest(supplied, expected)

def predict(features):
    node = MODEL["tree"]
    path = []

    while "class" not in node:
        feature_index = node.get("feature")
        if not isinstance(feature_index, int) or feature_index < 0 or feature_index >= len(MODEL["fitur"]):
            raise ValueError("Indeks fitur pada model tidak valid.")

        feature_name = MODEL["fitur"][feature_index]
        value = features[feature_name]
        threshold = node["threshold"]

        if value <= threshold:
            path.append(f"{feature_name} = {value} <= {threshold}")
            node = node["left"]
        else:
            path.append(f"{feature_name} = {value} > {threshold}")
            node = node["right"]

    return {"kelas": node["class"], "jalur": path}

@app.get("/")
@app.get("/health")
def health():
    return jsonify({
        "status": "API aktif",
        "nama": "Sistem Komputer Decision Tree API",
        "algoritma": MODEL["algoritma"]
    }), 200

@app.post("/prediksi")
def prediksi():
    if not check_api_key():
        return jsonify({
            "status": "error",
            "pesan": "API key tidak valid atau API_SECRET belum dikonfigurasi di Render."
        }), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"status": "error", "pesan": "Body harus berupa JSON object."}), 400

    feature_names = MODEL["fitur"]
    features = {}

    for name in feature_names:
        value = data.get(name)
        # bool adalah turunan int di Python, tetapi tidak diterima sebagai nilai fitur.
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return jsonify({
                "status": "error",
                "pesan": f"Fitur '{name}' wajib berupa angka."
            }), 422
        features[name] = float(value)

    limits = {
        "benar_hardware": (0, 4),
        "benar_software": (0, 3),
        "benar_brainware": (0, 3),
        "skor_total": (0, 100),
    }
    for name, (minimum, maximum) in limits.items():
        if name in features and not minimum <= features[name] <= maximum:
            return jsonify({
                "status": "error",
                "pesan": f"Fitur '{name}' harus berada pada rentang {minimum} sampai {maximum}."
            }), 422

    try:
        result = predict(features)
    except (KeyError, ValueError, TypeError) as exc:
        return jsonify({"status": "error", "pesan": str(exc)}), 500

    return jsonify({
        "status": "berhasil",
        "prediksi": result["kelas"],
        "kelas": result["kelas"],
        "jalur": result["jalur"],
        "fitur": features,
        "algoritma": MODEL["algoritma"]
    }), 200

if __name__ == "__main__":
    # Untuk pengujian lokal saja. Di Render gunakan Gunicorn.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
