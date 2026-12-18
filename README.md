# Sistem Komputer API — Decision Tree

Python Flask API untuk melayani prediksi tingkat penguasaan siswa pada website Sistem Komputer (PHP + MySQL).

## Kesesuaian dengan website PHP

API ini menggunakan model yang sama dengan proyek PHP, yaitu `model/decision_tree.json`.

Empat fitur yang diterima:
- `benar_hardware` (0–4)
- `benar_software` (0–3)
- `benar_brainware` (0–3)
- `skor_total` (0–100)

Kelas hasil: `Rendah`, `Sedang`, atau `Tinggi`.

Format respons menyediakan `kelas` dan `jalur`, sesuai struktur hasil yang saat ini dipakai fungsi PHP `prediksi_penguasaan()`.

## Struktur repository

```text
sistem-komputer-api/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── model/
    ├── decision_tree.json
    ├── dataset_latihan.csv
    └── train_decision_tree.py
```

## Deploy ke Render

Buat **Web Service** dari repository GitHub ini dengan pengaturan:

- Runtime/Language: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `gunicorn app:app`

Tambahkan Environment Variable di Render:

- Key: `API_SECRET`
- Value: buat token acak yang panjang dan rahasia. Simpan nilai yang sama di konfigurasi PHP pada hosting; jangan masukkan token ke GitHub.

Setelah deploy, tes endpoint `https://NAMA-SERVICE.onrender.com/health`. Endpoint ini tidak memerlukan API key.

## Menguji prediksi

Endpoint `POST /prediksi` memerlukan header `X-API-Key` yang nilainya sama dengan `API_SECRET` di Render.

Contoh body JSON:

```json
{
  "benar_hardware": 3,
  "benar_software": 2,
  "benar_brainware": 2,
  "skor_total": 70
}
```

Contoh menggunakan cURL:

```bash
curl -X POST "https://NAMA-SERVICE.onrender.com/prediksi"   -H "Content-Type: application/json"   -H "X-API-Key: TOKEN_RAHASIA_KAMU"   -d '{"benar_hardware":3,"benar_software":2,"benar_brainware":2,"skor_total":70}'
```

Respons berisi `status`, `prediksi`, `kelas`, `jalur`, `fitur`, dan `algoritma`.

## Catatan model dan dataset

File model JSON disalin dari proyek PHP yang dilampirkan. Dataset dan script pelatihan juga disertakan untuk dokumentasi dan pelatihan ulang.

Dataset bawaan pada proyek sumber merupakan dataset sintetis. Nilai akurasi pada evaluasi dataset sintetis tidak boleh dianggap sebagai bukti akurasi pada data siswa nyata. Jika menggunakan dataset penelitian/kelompok, ganti dataset dengan data yang sah dan latih ulang model; pastikan format ekspor JSON tetap sama.

## Hubungan dengan PHP

Versi PHP yang dilampirkan saat ini menjalankan `decision_tree.json` secara lokal melalui `includes/model.php`; belum memanggil Render. Setelah API berhasil di-deploy, fungsi `prediksi_penguasaan()` pada PHP perlu diubah agar mengirim empat fitur ke endpoint `/prediksi` melalui HTTPS cURL dan membaca respons `kelas` serta `jalur`.

Database MySQL tetap berada di hosting PHP. API Python ini tidak menyimpan data pengguna dan tidak membutuhkan akses langsung ke database.
