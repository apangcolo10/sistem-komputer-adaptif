"""BANK SOAL sistem komputer.

Format: id, topik, q = pertanyaan, o = pilihan, a = indeks jawaban benar (mulai 0), e = penjelasan,
inti = True untuk 10 butir soal kuesioner penelitian.

- Kuis pertama setiap siswa berisi tepat 10 soal inti (3 keras, 3 lunak, 4 kerja).
- Kuis ulang diambil acak dari seluruh bank dengan komposisi yang sama (3/3/4).
- Latihan hanya memakai soal non-inti agar soal kuis pertama tidak bocor.
Tambah soal baru cukup dengan menambah dict di BANK.
"""


def _s(id, topik, q, o, a, e, inti=False):
    return {"id": id, "topik": topik, "q": q, "o": o, "a": a, "e": e, "inti": inti}


BANK = [
    # ===================== 10 SOAL INTI (kuesioner penelitian) =====================
    _s("k01", "keras", "Berikut ini yang termasuk perangkat keluaran (output device) adalah...",
       ["mouse", "touch screen", "proyektor", "web camera"], 2,
       "Proyektor menampilkan hasil kerja komputer ke layar besar, jadi ia perangkat output. "
       "Mouse dan web camera adalah input. Touch screen bisa input sekaligus output.", True),
    _s("k02", "keras",
       "Bagian CPU yang melakukan penjumlahan, pengurangan, perkalian, pembagian, dan perbandingan data logika adalah...",
       ["Arithmetic Logic Unit", "Control Unit", "Register", "Motherboard"], 0,
       "ALU (Arithmetic Logic Unit) melakukan operasi aritmetika dan logika di dalam CPU.", True),
    _s("k03", "keras",
       "Perangkat penyimpanan sekunder (secondary storage) yang menyimpan data secara permanen dengan kapasitas besar adalah...",
       ["RAM", "register", "cache", "SSD"], 3,
       "SSD adalah penyimpanan sekunder yang menyimpan data permanen. RAM dan register adalah penyimpanan primer "
       "yang isinya hilang saat listrik mati.", True),
    _s("k04", "lunak", "Microsoft Word, Excel, dan PowerPoint termasuk perangkat lunak...",
       ["sistem operasi", "aplikasi", "pengembangan (development tools)", "jaringan (networking software)"], 1,
       "Word, Excel, dan PowerPoint dipakai untuk tugas tertentu, jadi termasuk perangkat lunak aplikasi.", True),
    _s("k05", "lunak", "Berikut ini yang bukan sistem operasi adalah...",
       ["Windows", "Linux", "Microsoft PowerPoint", "Android"], 2,
       "Microsoft PowerPoint adalah aplikasi presentasi. Windows, Linux, dan Android adalah sistem operasi.", True),
    _s("k06", "lunak",
       "Orang yang menguasai bahasa pemrograman dan bertugas membuat serta mengembangkan program disebut...",
       ["programmer", "operator", "administrator", "system analyst"], 0,
       "Programmer menulis kode untuk membuat dan mengembangkan program.", True),
    _s("k07", "kerja", "Tahapan cara kerja komputer secara umum yang benar adalah...",
       ["processing, input, output, storage", "output, input, processing, storage",
        "storage, input, processing, output", "input, processing, output, storage"], 3,
       "Urutannya: input (data masuk), processing (diproses CPU), output (hasil ditampilkan), storage (disimpan).", True),
    _s("k08", "kerja", "Bilangan heksadesimal menggunakan simbol...",
       ["angka 0 dan 1", "angka 0 sampai 9 dan huruf A sampai F", "angka 0 sampai 7", "angka 0 sampai 9 saja"], 1,
       "Heksadesimal berbasis 16 dengan simbol 0 sampai 9 dan A sampai F.", True),
    _s("k09", "kerja", "Bilangan heksadesimal 1F sama dengan bilangan desimal...",
       ["31", "115", "16", "15"], 0,
       "1F = (1 × 16) + 15 = 31.", True),
    _s("k10", "kerja", "Pada gerbang logika OR, keluaran bernilai 0 hanya jika...",
       ["A dan B keduanya bernilai 1", "A bernilai 0 dan B bernilai 1",
        "A bernilai 1 dan B bernilai 0", "A dan B keduanya bernilai 0"], 3,
       "Gerbang OR menghasilkan 1 jika salah satu masukan 1. Keluaran 0 hanya jika A dan B sama-sama 0.", True),

    # ===================== PERANGKAT KERAS dan KERJA/BILANGAN (soal tambahan) =====================
    _s("hw01", "keras", "Bagian komputer yang disebut \"otak\" komputer adalah...",
       ["RAM", "CPU", "Hard disk", "Monitor"], 1, "CPU memproses semua instruksi, jadi disebut otak komputer."),
    _s("hw02", "keras", "Manakah yang termasuk perangkat input?",
       ["Printer", "Monitor", "Keyboard", "Speaker"], 2, "Keyboard memasukkan data ke komputer, jadi ia perangkat input."),
    _s("hw03", "keras", "Manakah yang termasuk perangkat output?",
       ["Mouse", "Scanner", "Printer", "Mikrofon"], 2, "Printer mengeluarkan hasil kerja komputer berupa cetakan, jadi ia perangkat output."),
    _s("hw04", "keras", "Fungsi utama RAM adalah...",
       ["Menyimpan data sementara saat komputer bekerja", "Menyimpan file selamanya", "Mencetak dokumen", "Menampilkan gambar"], 0,
       "RAM menyimpan data sementara. Saat listrik mati, isinya hilang."),
    _s("hw05", "keras", "Perangkat yang berfungsi sebagai input sekaligus output adalah...",
       ["Printer", "Layar sentuh (touch screen)", "Speaker", "Keyboard"], 1,
       "Layar sentuh menampilkan gambar (output) dan menerima sentuhan (input)."),
    _s("hw06", "kerja", "1 Byte sama dengan berapa bit?",
       ["8 bit", "4 bit", "16 bit", "10 bit"], 0, "1 Byte = 8 bit."),
    _s("hw07", "kerja", "Bilangan heksadesimal 2A sama dengan bilangan desimal...",
       ["32", "42", "26", "52"], 1, "2A = (2 × 16) + 10 = 42."),
    _s("hw08", "kerja", "Pada gerbang logika AND, keluaran bernilai 1 hanya jika...",
       ["A dan B keduanya bernilai 1", "salah satu masukan bernilai 1", "A dan B keduanya bernilai 0", "A bernilai 0"], 0,
       "Gerbang AND menghasilkan 1 hanya jika semua masukan bernilai 1."),
    _s("hw09", "kerja", "Pada gerbang logika NOT, jika masukan bernilai 1 maka keluarannya...",
       ["1", "0", "2", "tidak ada keluaran"], 1, "Gerbang NOT membalik nilai: 1 menjadi 0 dan 0 menjadi 1."),
    _s("hw10", "keras", "Memori sangat kecil dan sangat cepat yang berada di dalam CPU disebut...",
       ["Flashdisk", "Register", "Hard disk", "Monitor"], 1, "Register ada di dalam CPU dan menyimpan data yang sedang diproses."),

    _s("x01", "kerja", "Heksadesimal F sama dengan desimal...", ["10", "14", "15", "16"], 2, "A = 10, B = 11, C = 12, D = 13, E = 14, F = 15."),
    _s("x02", "kerja", "Pada gerbang logika OR, jika A = 1 dan B = 0 maka keluarannya...", ["0", "1", "2", "tidak ada"], 1, "OR menghasilkan 1 jika salah satu masukan bernilai 1."),

    # ===================== PERANGKAT LUNAK (soal tambahan) =====================
    _s("sw01", "lunak", "Software adalah...",
       ["Program atau instruksi yang dijalankan komputer", "Bagian komputer yang bisa dipegang",
        "Orang yang memakai komputer", "Kabel penghubung"], 0, "Software adalah program atau kumpulan instruksi untuk komputer."),
    _s("sw02", "lunak", "Contoh sistem operasi adalah...",
       ["Microsoft Excel", "Google Chrome", "Linux", "Zoom"], 2,
       "Linux adalah sistem operasi. Excel, Chrome, dan Zoom adalah aplikasi."),
    _s("sw03", "lunak", "Fungsi sistem operasi adalah...",
       ["Mencetak dokumen", "Mengelola hardware dan menjalankan aplikasi", "Mendinginkan CPU", "Menyimpan foto"], 1,
       "Sistem operasi menjadi pengatur antara hardware dan aplikasi."),
    _s("sw04", "lunak", "Aplikasi yang dipakai untuk mengetik dokumen adalah...",
       ["Microsoft Excel", "Google Chrome", "Windows Media Player", "Microsoft Word"], 3,
       "Microsoft Word adalah aplikasi pengolah kata."),
    _s("sw05", "lunak", "Aplikasi pengolah angka dan tabel hitungan adalah...",
       ["Microsoft Excel", "Microsoft Word", "Paint", "Notepad"], 0, "Excel mengolah angka, rumus, dan tabel."),
    _s("sw06", "lunak", "Software yang menerjemahkan kode program menjadi bahasa mesin disebut...",
       ["Compiler", "Browser", "Antivirus", "Spreadsheet"], 0, "Compiler menerjemahkan kode program ke bahasa mesin."),

    # ===================== PENGGUNA/BRAINWARE (soal tambahan, topik lunak) =====================
    _s("bw01", "lunak", "Brainware adalah...",
       ["Program komputer", "Manusia yang mengoperasikan dan mengelola sistem komputer", "Kabel dan konektor", "Memori komputer"], 1,
       "Brainware adalah manusia yang terlibat dalam sistem komputer."),
    _s("bw02", "lunak", "Tugas system analyst adalah...",
       ["Mencetak dokumen", "Memperbaiki keyboard", "Mengetik laporan", "Menganalisis kebutuhan dan merancang sistem"], 3,
       "System analyst menganalisis kebutuhan lalu merancang sistemnya."),
    _s("bw03", "lunak", "Administrator jaringan bertugas...",
       ["Membuat game", "Mengelola dan menjaga jaringan komputer", "Mendesain kaos", "Menjual laptop"], 1,
       "Administrator jaringan memastikan jaringan komputer berjalan lancar."),
    _s("bw04", "lunak", "Operator komputer bertugas...",
       ["Merakit motherboard", "Menulis sistem operasi", "Mengoperasikan komputer sesuai prosedur", "Membuat chip"], 2,
       "Operator menjalankan komputer sesuai prosedur kerja."),
    _s("bw05", "lunak", "Tiga komponen sistem komputer adalah...",
       ["Hardware, software, brainware", "Mouse, keyboard, monitor", "CPU, RAM, SSD", "Windows, Linux, Android"], 0,
       "Sistem komputer terdiri dari hardware, software, dan brainware."),
    _s("bw06", "lunak", "Teknisi komputer bertugas...",
       ["Membuat soal ujian", "Memperbaiki kerusakan komputer", "Menjual pulsa", "Mengetik dokumen"], 1,
       "Teknisi memperbaiki dan merawat komputer."),
]
