# Sistem Komputer: Prototipe Pembelajaran Adaptif (Flask)

Aplikasi web Python (Flask + SQLite) untuk siswa SMP/MTs di Provinsi Gorontalo. Topik: **Perangkat Keras; Perangkat Lunak dan Pengguna; Cara Kerja, Bilangan, dan Logika**.
Adaptasi pembelajaran memakai model **Decision Tree** yang dijalankan langsung di Python.

## Cara menjalankan di komputer sendiri
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000 lalu **Buat akun**. Database SQLite dibuat otomatis di `instance/adaptif.db`.
Kebutuhan: Python 3.9 atau lebih baru. Untuk melatih ulang model (opsional) tambahkan `pip install scikit-learn pandas`.

## Alur aplikasi
Login / buat akun, Beranda, Materi (wajib baca 3 topik), Latihan (soal acak tanpa batas, minimal 5 soal untuk membuka kuis),
Kuis 10 soal (3 perangkat keras, 3 perangkat lunak dan pengguna, 4 cara kerja/bilangan/logika). Kuis pertama memakai 10 soal inti kuesioner penelitian; kuis ulang diacak dari bank soal. Latihan hanya memakai 24 soal di luar soal inti agar soal kuis pertama tidak bocor. Lalu Hasil dan Rekomendasi.

## Integrasi model Decision Tree
- `model/train_decision_tree.py` melatih pohon (scikit-learn) dari `model/dataset_latihan.csv` dan mengekspor `model/decision_tree.json`.
- `model_prediksi.py` memuat JSON itu dan menelusuri pohonnya. Fungsi `prediksi()` dipanggil oleh `app.py` saat kuis dikirim.
- Fitur: `benar_keras`, `benar_lunak`, `benar_kerja`, `skor_total`. Kelas: Rendah, Sedang, Tinggi.
- Prediksi menentukan isi halaman Rekomendasi (penjelasan dasar / latihan tambahan / materi lanjutan).
- Dataset bawaan bersifat sintetis. Untuk memakai model Tugas 4 kelompok, latih ulang dengan data tersebut lalu ekspor ke format JSON yang sama.

## Struktur
```
app.py              aplikasi Flask (rute, database, logika belajar)
model_prediksi.py   memuat decision_tree.json dan memprediksi
data/               bank_soal.py (34 soal: 10 soal inti kuesioner + 24 soal tambahan), materi_data.py (3 topik)
model/              decision_tree.json, train_decision_tree.py, dataset_latihan.csv
templates/          halaman HTML (Jinja2)
static/             css/style.css, js/app.js
wsgi_pythonanywhere.py   contoh berkas WSGI
```
Menambah soal: tambahkan dict di `data/bank_soal.py`. Mengubah materi: `data/materi_data.py`.

## Deploy di PythonAnywhere (akun gratis)
1. Unggah isi folder ini ke `/home/USERNAME/sistem-komputer` (Files, atau `git clone`).
2. Tab **Web**, **Add a new web app**, **Manual configuration**, pilih Python 3.10 atau lebih baru.
3. Di bagian **Virtualenv**, buat dan isi path venv. Di Bash console: `mkvirtualenv sk --python=python3.10 && pip install -r ~/sistem-komputer/requirements.txt`.
4. Buka berkas WSGI (tautan di tab Web), ganti seluruh isinya dengan isi `wsgi_pythonanywhere.py` (ubah `USERNAME`).
5. (Disarankan) Di tab Web bagian **Environment variables**, atur `SECRET_KEY` ke teks acak panjang. Jika tidak diatur, kunci dibuat otomatis di `instance/secret_key`.
6. Klik **Reload**, lalu buka `https://USERNAME.pythonanywhere.com`. Cek juga `/health`.
7. Di tab Web, klik **Run until 1 month from today** sebelum kedaluwarsa.

Jangan unggah folder `instance/` ke repositori: isinya database siswa dan kunci rahasia.
