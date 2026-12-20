"""
Sistem Komputer: prototipe pembelajaran adaptif (Flask + SQLite).

Alur: akun -> materi -> latihan -> kuis 10 soal -> prediksi model Decision Tree -> rekomendasi.
Prediksi dijalankan langsung di Python (model_prediksi.prediksi) saat kuis dikirim.
"""
import json
import os
import random
import re
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import (Flask, flash, g, jsonify, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from data.bank_soal import BANK
from data.materi_data import TOPIK
from model_prediksi import info_kelas, muat_model, prediksi

# ---------------------------------------------------------------- konfigurasi
APP_NAME = "Sistem Komputer"
NILAI_LULUS = 80        # di bawah nilai ini -> disarankan belajar ulang
MIN_LATIHAN = 5         # jumlah soal latihan minimal sebelum kuis dibuka
KOMPOSISI_KUIS = {"keras": 3, "lunak": 3, "kerja": 4}  # total 10 soal (sama dengan kuesioner penelitian)

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = Path(os.environ.get("INSTANCE_DIR", BASE_DIR / "instance"))
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path(os.environ.get("DB_PATH", INSTANCE_DIR / "adaptif.db"))


def _kunci_rahasia() -> str:
    """SECRET_KEY dari environment, atau dibuat sekali lalu disimpan di instance/secret_key."""
    dari_env = os.environ.get("SECRET_KEY")
    if dari_env:
        return dari_env
    berkas = INSTANCE_DIR / "secret_key"
    if not berkas.exists():
        berkas.write_text(secrets.token_hex(32))
        try:
            berkas.chmod(0o600)
        except OSError:
            pass
    return berkas.read_text().strip()


app = Flask(__name__)
app.config.update(
    SECRET_KEY=_kunci_rahasia(),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=64 * 1024,
)
MODEL = muat_model()  # gagal lebih awal jika decision_tree.json rusak

SOAL = {s["id"]: s for s in BANK}

# ------------------------------------------------------------------- database
SKEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS materi_dibaca (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    topik TEXT NOT NULL,
    dibaca_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, topik)
);
CREATE TABLE IF NOT EXISTS latihan_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    soal_id TEXT NOT NULL,
    topik TEXT NOT NULL,
    benar INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS kuis_attempt (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    soal_ids TEXT NOT NULL,
    jawaban TEXT,
    skor INTEGER,
    benar_keras INTEGER,
    benar_lunak INTEGER,
    benar_kerja INTEGER,
    prediksi TEXT,
    selesai INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    finished_at TEXT
);
"""


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SKEMA)
    conn.commit()
    conn.close()


def db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def tutup_db(_exc):
    koneksi = g.pop("db", None)
    if koneksi is not None:
        koneksi.close()


init_db()

# --------------------------------------------------------------- CSRF dan sesi


def csrf_token() -> str:
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def csrf_ok(token) -> bool:
    return bool(token) and "csrf" in session and secrets.compare_digest(str(token), session["csrf"])


app.jinja_env.globals.update(
    csrf_token=csrf_token,
    huruf=lambda i: chr(65 + i),
    app_name=APP_NAME,
    min_latihan=MIN_LATIHAN,
    nilai_lulus=NILAI_LULUS,
    TOPIK=TOPIK,
)


def user_sekarang():
    if "user" in g:
        return g.user
    g.user = None
    uid = session.get("uid")
    if uid:
        g.user = db().execute("SELECT id, nama, username FROM users WHERE id = ?", (uid,)).fetchone()
        if g.user is None:
            session.pop("uid", None)
    return g.user


def wajib_login(f):
    @wraps(f)
    def pembungkus(*a, **kw):
        if not user_sekarang():
            return redirect(url_for("masuk"))
        return f(*a, **kw)
    return pembungkus


@app.after_request
def header_aman(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    if request.endpoint != "static":
        resp.headers["Cache-Control"] = "no-store"
    return resp


# ------------------------------------------------------------ logika belajar
def progres(uid: int) -> dict:
    d = db()
    dibaca = [r["topik"] for r in d.execute("SELECT topik FROM materi_dibaca WHERE user_id = ?", (uid,))]
    lat = d.execute("SELECT COUNT(*) AS c, COALESCE(SUM(benar), 0) AS b FROM latihan_log WHERE user_id = ?",
                    (uid,)).fetchone()
    terakhir = d.execute("SELECT * FROM kuis_attempt WHERE user_id = ? AND selesai = 1 ORDER BY id DESC LIMIT 1",
                         (uid,)).fetchone()
    materi_selesai = all(k in dibaca for k in TOPIK)
    return {
        "dibaca": dibaca,
        "materi_selesai": materi_selesai,
        "latihan": lat["c"],
        "latihan_benar": lat["b"],
        "latihan_siap": lat["c"] >= MIN_LATIHAN,
        "kuis_buka": materi_selesai and lat["c"] >= MIN_LATIHAN,
        "terakhir": terakhir,
        "ada_hasil": terakhir is not None,
    }


def soal_publik(s: dict) -> dict:
    """Soal tanpa kunci jawaban (aman dikirim ke browser)."""
    return {"id": s["id"], "topik": s["topik"], "q": s["q"], "o": s["o"]}


def pilih_soal_kuis(hindari=(), pertama=False) -> list:
    """Kuis pertama: tepat 10 soal inti kuesioner penelitian (urutan diacak).
    Kuis ulang: 10 soal acak (3 perangkat keras + 3 perangkat lunak dan pengguna + 4 cara kerja, bilangan, logika) dari seluruh bank;
    soal kuis sebelumnya diprioritaskan tidak muncul."""
    if pertama:
        inti = [s["id"] for s in BANK if s.get("inti")]
        random.shuffle(inti)
        return inti
    hasil = []
    for topik, n in KOMPOSISI_KUIS.items():
        kandidat = [s for s in BANK if s["topik"] == topik]
        random.shuffle(kandidat)
        kandidat.sort(key=lambda s: s["id"] in hindari)  # sort stabil: yang belum pernah muncul lebih dulu
        hasil += [s["id"] for s in kandidat[:n]]
    random.shuffle(hasil)
    return hasil


def analisis_attempt(at) -> dict:
    """Uraikan hasil kuis: jumlah benar per topik, soal yang salah, dan rincian tiap soal."""
    ids = json.loads(at["soal_ids"]) or []
    jw = json.loads(at["jawaban"] or "{}")
    per = {k: {"benar": 0, "total": 0, "salah": []} for k in TOPIK}
    detail = []
    for sid in ids:
        s = SOAL.get(sid)
        if not s:
            continue
        p = jw.get(sid)
        ok = p == s["a"]
        per[s["topik"]]["total"] += 1
        if ok:
            per[s["topik"]]["benar"] += 1
        else:
            per[s["topik"]]["salah"].append(s)
        detail.append({"soal": s, "pilihan": p, "benar": ok})
    return {"per": per, "detail": detail}


def fitur_dari(at) -> dict:
    return {
        "benar_keras": at["benar_keras"],
        "benar_lunak": at["benar_lunak"],
        "benar_kerja": at["benar_kerja"],
        "skor_total": at["skor"],
    }


def tampil(template: str, aktif: str, **ctx):
    """Render halaman setelah login (menu atas untuk desktop, menu bawah untuk HP)."""
    user = user_sekarang()
    pg = progres(user["id"])
    menu = [
        dict(kode="beranda", nama="Beranda", ikon="🏠", url=url_for("beranda"), buka=True),
        dict(kode="materi", nama="Materi", ikon="📖", url=url_for("materi"), buka=True),
        dict(kode="kuis", nama="Kuis", ikon="🎯", url=url_for("kuis"), buka=pg["kuis_buka"]),
        dict(kode="hasil", nama="Hasil", ikon="🏆", url=url_for("hasil"), buka=pg["ada_hasil"]),
        dict(kode="rekomendasi", nama="Rekomendasi", ikon="💡", url=url_for("rekomendasi"), buka=pg["ada_hasil"]),
    ]
    return render_template(template, user=user, pg=pg, menu=menu, aktif=aktif, **ctx)


# ------------------------------------------------------------------- halaman
@app.route("/", methods=["GET", "POST"])
def masuk():
    if user_sekarang():
        return redirect(url_for("beranda"))
    error = ""
    mode = "daftar" if (request.form.get("aksi") or request.args.get("mode")) == "daftar" else "login"
    val = {"nama": "", "username": ""}

    if request.method == "POST":
        if not csrf_ok(request.form.get("csrf")):
            error = "Sesi kedaluwarsa. Muat ulang halaman lalu coba lagi."
        else:
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            val["username"] = username
            d = db()
            if mode == "daftar":
                nama = re.sub(r"\s+", " ", request.form.get("nama", "")).strip()
                val["nama"] = nama
                if not 2 <= len(nama) <= 60:
                    error = "Nama harus 2 sampai 60 huruf."
                elif not re.fullmatch(r"[a-z0-9_]{3,30}", username):
                    error = "Username 3–30 karakter: huruf kecil, angka, atau garis bawah (_)."
                elif len(password) < 6:
                    error = "Password minimal 6 karakter."
                elif password != request.form.get("password2", ""):
                    error = "Ulangi password belum sama."
                elif d.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
                    error = "Username sudah dipakai. Coba username lain."
                else:
                    cur = d.execute("INSERT INTO users (nama, username, password_hash) VALUES (?, ?, ?)",
                                    (nama, username, generate_password_hash(password)))
                    d.commit()
                    session.clear()
                    session["uid"] = cur.lastrowid
                    flash("Akun berhasil dibuat. Selamat datang!", "sukses")
                    return redirect(url_for("beranda"))
            else:
                row = d.execute("SELECT id, password_hash FROM users WHERE username = ?", (username,)).fetchone()
                if row and check_password_hash(row["password_hash"], password):
                    session.clear()
                    session["uid"] = row["id"]
                    return redirect(url_for("beranda"))
                error = "Username atau password salah."
    return render_template("masuk.html", error=error, mode=mode, val=val)


@app.route("/keluar")
def keluar():
    session.clear()
    return redirect(url_for("masuk"))


@app.route("/beranda")
@wajib_login
def beranda():
    pg = progres(user_sekarang()["id"])
    t = pg["terakhir"]
    langkah = [
        dict(judul="Baca materi", ket="Perangkat keras, perangkat lunak, dan peran manusia", url=url_for("materi"),
             selesai=pg["materi_selesai"], buka=True, status=f"{len(pg['dibaca'])}/{len(TOPIK)} materi dibaca"),
        dict(judul="Latihan soal", ket="Soal acak tanpa batas", url=url_for("materi", tab="latihan"),
             selesai=pg["latihan_siap"], buka=pg["materi_selesai"],
             status=f"{pg['latihan']} soal dikerjakan (minimal {MIN_LATIHAN})"),
        dict(judul="Kerjakan kuis", ket="10 soal campuran", url=url_for("kuis"),
             selesai=pg["ada_hasil"], buka=pg["kuis_buka"],
             status="Kuis sudah selesai" if pg["ada_hasil"] else "Belum dikerjakan"),
        dict(judul="Lihat hasil", ket="Nilai dan prediksi model", url=url_for("hasil"),
             selesai=pg["ada_hasil"], buka=pg["ada_hasil"],
             status=f"Nilai terakhir {t['skor']}" if t else "Terbuka setelah kuis"),
        dict(judul="Ikuti saran", ket="Materi yang perlu diulang", url=url_for("rekomendasi"),
             selesai=False, buka=pg["ada_hasil"], status="Saran sudah siap" if t else "Terbuka setelah kuis"),
    ]
    if not pg["materi_selesai"]:
        lanjut = ("Mulai baca materi", url_for("materi"))
    elif not pg["latihan_siap"]:
        lanjut = ("Lanjut latihan soal", url_for("materi", tab="latihan"))
    elif not pg["ada_hasil"]:
        lanjut = ("Kerjakan kuis sekarang", url_for("kuis"))
    else:
        lanjut = ("Lihat saran belajar", url_for("rekomendasi"))
    return tampil("beranda.html", "beranda", langkah=langkah, lanjut=lanjut)


@app.route("/materi")
@wajib_login
def materi():
    pg = progres(user_sekarang()["id"])
    tab = "latihan" if request.args.get("tab") == "latihan" else "materi"
    topik_aktif = request.args.get("topik", "")
    if topik_aktif not in TOPIK:  # buka materi pertama yang belum dibaca
        topik_aktif = next((k for k in TOPIK if k not in pg["dibaca"]), "keras")
    awal_topik = request.args.get("topik") if request.args.get("topik") in TOPIK else "semua"
    return tampil("materi.html", "materi", tab=tab, topik_aktif=topik_aktif, awal_topik=awal_topik,
                  latihan_terkunci=not pg["materi_selesai"])


def attempt_aktif(uid: int):
    return db().execute("SELECT * FROM kuis_attempt WHERE user_id = ? AND selesai = 0 ORDER BY id DESC LIMIT 1",
                        (uid,)).fetchone()


@app.route("/kuis", methods=["GET", "POST"])
@wajib_login
def kuis():
    user = user_sekarang()
    pg = progres(user["id"])
    d = db()
    if not pg["kuis_buka"]:
        flash(f"Kuis terbuka setelah kamu membaca ketiga materi dan mengerjakan minimal {MIN_LATIHAN} soal latihan.", "info")
        return redirect(url_for("materi"))

    if request.method == "POST":
        if not csrf_ok(request.form.get("csrf")):
            flash("Sesi kedaluwarsa. Coba lagi.", "error")
            return redirect(url_for("kuis"))
        aksi = request.form.get("aksi", "")

        if aksi == "mulai":
            d.execute("DELETE FROM kuis_attempt WHERE user_id = ? AND selesai = 0", (user["id"],))
            hindari = json.loads(pg["terakhir"]["soal_ids"]) if pg["terakhir"] else []
            d.execute("INSERT INTO kuis_attempt (user_id, soal_ids) VALUES (?, ?)",
                      (user["id"], json.dumps(pilih_soal_kuis(hindari, pertama=not pg["terakhir"]))))
            d.commit()
            return redirect(url_for("kuis"))

        if aksi == "kirim":
            at = attempt_aktif(user["id"])
            if not at or str(at["id"]) != request.form.get("attempt", ""):
                flash("Kuis tidak ditemukan. Mulai kuis baru.", "error")
                return redirect(url_for("kuis"))
            ids = json.loads(at["soal_ids"])
            jawaban, benar = {}, {k: 0 for k in TOPIK}
            for sid in ids:
                s = SOAL.get(sid)
                mentah = request.form.get(f"j[{sid}]", "")
                p = int(mentah) if mentah.isdigit() else None
                jawaban[sid] = p
                if s and p == s["a"]:
                    benar[s["topik"]] += 1
            skor = int(sum(benar.values()) / len(ids) * 100 + 0.5)

            # === Model Decision Tree dipanggil di sini ===
            pred = prediksi({
                "benar_keras": benar["keras"],
                "benar_lunak": benar["lunak"],
                "benar_kerja": benar["kerja"],
                "skor_total": skor,
            })
            d.execute(
                "UPDATE kuis_attempt SET jawaban = ?, skor = ?, benar_keras = ?, benar_lunak = ?, "
                "benar_kerja = ?, prediksi = ?, selesai = 1, finished_at = CURRENT_TIMESTAMP WHERE id = ?",
                (json.dumps(jawaban), skor, benar["keras"], benar["lunak"], benar["kerja"],
                 pred["kelas"], at["id"]))
            d.commit()
            return redirect(url_for("hasil"))
        return redirect(url_for("kuis"))

    at = attempt_aktif(user["id"])
    soal_kuis = [SOAL[i] for i in json.loads(at["soal_ids"]) if i in SOAL] if at else []
    return tampil("kuis.html", "kuis", at=at, soal_kuis=soal_kuis)


@app.route("/hasil")
@wajib_login
def hasil():
    pg = progres(user_sekarang()["id"])
    if not pg["ada_hasil"]:
        flash("Hasil muncul setelah kamu menyelesaikan kuis.", "info")
        return redirect(url_for("kuis" if pg["kuis_buka"] else "materi"))
    at = pg["terakhir"]
    an = analisis_attempt(at)
    skor = at["skor"]
    pred = prediksi(fitur_dari(at))
    label, pesan = info_kelas(pred["kelas"])
    total_benar = at["benar_keras"] + at["benar_lunak"] + at["benar_kerja"]
    return tampil("hasil.html", "hasil", an=an, skor=skor, lulus=skor >= NILAI_LULUS, pred=pred,
                  label_kelas=label, pesan_kelas=pesan, model=MODEL, total_benar=total_benar)


@app.route("/rekomendasi")
@wajib_login
def rekomendasi():
    pg = progres(user_sekarang()["id"])
    if not pg["ada_hasil"]:
        flash("Saran belajar muncul setelah kamu menyelesaikan kuis.", "info")
        return redirect(url_for("kuis" if pg["kuis_buka"] else "materi"))
    at = pg["terakhir"]
    an = analisis_attempt(at)
    skor = at["skor"]
    kelas = at["prediksi"]
    lemah = {k: p for k, p in an["per"].items() if p["salah"]}
    lemah = dict(sorted(lemah.items(), key=lambda kv: len(kv[1]["salah"]), reverse=True))
    return tampil("rekomendasi.html", "rekomendasi", skor=skor, lulus=skor >= NILAI_LULUS, kelas=kelas,
                  label_kelas=info_kelas(kelas)[0], lemah=lemah)


# ------------------------------------------------- endpoint AJAX (materi, latihan)
def json_keluar(data: dict, kode: int = 200):
    return jsonify(data), kode


@app.post("/api")
def api():
    """Tandai materi dibaca, ambil soal latihan, periksa jawaban latihan."""
    user = user_sekarang()
    if not user:
        return json_keluar({"ok": False, "pesan": "Silakan masuk dulu."}, 401)
    if not csrf_ok(request.headers.get("X-CSRF")):
        return json_keluar({"ok": False, "pesan": "Sesi kedaluwarsa. Muat ulang halaman."}, 403)
    data = request.get_json(silent=True)
    data = data if isinstance(data, dict) else {}
    aksi = data.get("aksi", "")
    d = db()

    if aksi == "baca":
        topik = data.get("topik", "")
        if topik not in TOPIK:
            return json_keluar({"ok": False, "pesan": "Topik tidak dikenal."}, 422)
        d.execute("INSERT OR IGNORE INTO materi_dibaca (user_id, topik) VALUES (?, ?)", (user["id"], topik))
        d.commit()
        pg = progres(user["id"])
        return json_keluar({"ok": True, "dibaca": pg["dibaca"], "materi_selesai": pg["materi_selesai"]})

    pg = progres(user["id"])
    if not pg["materi_selesai"]:  # latihan hanya dibuka setelah semua materi dibaca
        return json_keluar({"ok": False, "pesan": "Baca ketiga materi dulu ya."}, 403)

    if aksi == "soal":
        topik = data.get("topik", "semua")
        kecuali = str(data.get("kecuali", ""))
        daftar = [s for s in BANK if not s.get("inti") and (topik == "semua" or s["topik"] == topik) and s["id"] != kecuali]
        if not daftar:
            return json_keluar({"ok": False, "pesan": "Soal tidak ditemukan."}, 404)
        return json_keluar({"ok": True, "soal": soal_publik(random.choice(daftar))})

    if aksi == "jawab":
        s = SOAL.get(str(data.get("id", "")))
        pilihan = data.get("pilihan")
        if not s or isinstance(pilihan, bool) or not isinstance(pilihan, int) or not 0 <= pilihan <= 3:
            return json_keluar({"ok": False, "pesan": "Jawaban tidak valid."}, 422)
        benar = pilihan == s["a"]
        d.execute("INSERT INTO latihan_log (user_id, soal_id, topik, benar) VALUES (?, ?, ?, ?)",
                  (user["id"], s["id"], s["topik"], 1 if benar else 0))
        d.commit()
        pg = progres(user["id"])
        return json_keluar({"ok": True, "benar": benar, "kunci": s["a"], "penjelasan": s["e"],
                            "total_latihan": pg["latihan"], "kuis_buka": pg["kuis_buka"]})

    return json_keluar({"ok": False, "pesan": "Aksi tidak dikenal."}, 400)


@app.route("/health")
def health():
    return jsonify(status="API aktif", nama="Sistem Komputer Decision Tree", algoritma=MODEL["algoritma"])


@app.errorhandler(404)
def tidak_ada(_e):
    return render_template("galat.html", kode=404, pesan="Halaman tidak ditemukan."), 404


@app.errorhandler(500)
def galat_server(_e):
    return render_template("galat.html", kode=500, pesan="Terjadi kesalahan di server. Coba lagi sebentar."), 500


if __name__ == "__main__":
    # Untuk pengembangan lokal. Di PythonAnywhere dipakai WSGI (lihat README).
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
