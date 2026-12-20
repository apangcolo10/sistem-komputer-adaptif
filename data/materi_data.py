"""Domain Model: materi tiga topik, mengikuti cakupan kuesioner penelitian
"Kuis Dasar Komputer: Perangkat Keras, Perangkat Lunak, dan Sistem Bilangan" (10 soal).

keras = soal 1-3, lunak = soal 4-6, kerja = soal 7-10.
"""

TOPIK = {
    'keras': {
        'nama': 'Perangkat Keras',
        'sub': 'Hardware: input, output, CPU, penyimpanan',
        'ikon': '🖥️',
        'warna': 'hw',
        'intro': 'Perangkat keras (hardware) adalah semua bagian komputer yang bisa kamu lihat dan pegang. '
                 'Ada perangkat input, output, CPU, dan penyimpanan.',
        'poin': [
            {'judul': 'Perangkat input (masukan)',
             'isi': 'Memasukkan data ke komputer. Contoh: keyboard, mouse, scanner, mikrofon, web camera (webcam).'},
            {'judul': 'Perangkat output (keluaran)',
             'isi': 'Menampilkan hasil kerja komputer. Contoh: monitor, printer, speaker, proyektor. '
                    'Layar sentuh (touch screen) bisa menjadi input dan output sekaligus.'},
            {'judul': 'CPU (Central Processing Unit)',
             'isi': 'CPU adalah "otak" komputer. ALU (Arithmetic Logic Unit) melakukan penjumlahan, pengurangan, '
                    'perkalian, pembagian, dan perbandingan data logika. CU (Control Unit) mengatur jalannya '
                    'instruksi. Register adalah memori sangat kecil dan sangat cepat di dalam CPU.'},
            {'judul': 'Penyimpanan primer',
             'isi': 'RAM dan register bekerja cepat, tetapi isinya hilang saat listrik mati.'},
            {'judul': 'Penyimpanan sekunder (secondary storage)',
             'isi': 'Menyimpan data secara permanen dengan kapasitas besar. Contoh: SSD, hard disk (HDD), flashdisk.'},
        ],
        'fakta': 'Proyektor adalah perangkat output. ALU ada di dalam CPU. SSD adalah penyimpanan sekunder yang permanen.',
        'lanjutan': 'Materi lanjutan: komputer modern memakai cache, yaitu memori super cepat di dalam CPU, supaya '
                    'CPU tidak menunggu RAM. Makin banyak core pada CPU, makin banyak tugas yang bisa dikerjakan bersamaan.',
    },
    'lunak': {
        'nama': 'Perangkat Lunak dan Pengguna',
        'sub': 'Software dan brainware',
        'ikon': '💿',
        'warna': 'sw',
        'intro': 'Perangkat lunak (software) adalah program yang memberi tahu hardware apa yang harus dikerjakan. '
                 'Program itu dibuat dan dipakai oleh manusia (brainware).',
        'poin': [
            {'judul': 'Sistem operasi',
             'isi': 'Mengelola hardware dan menjalankan aplikasi. Contoh: Windows, Linux, macOS, Android, iOS.'},
            {'judul': 'Perangkat lunak aplikasi',
             'isi': 'Dipakai untuk tugas tertentu. Microsoft Word, Excel, dan PowerPoint termasuk aplikasi. '
                    'Microsoft PowerPoint bukan sistem operasi.'},
            {'judul': 'Jenis software lain',
             'isi': 'Pengembangan (development tools) membantu membuat program, misalnya compiler. Software '
                    'jaringan (networking software) mengatur komunikasi antarkomputer.'},
            {'judul': 'Programmer',
             'isi': 'Orang yang menguasai bahasa pemrograman dan bertugas membuat serta mengembangkan program.'},
            {'judul': 'Peran lain (brainware)',
             'isi': 'System analyst menganalisis kebutuhan dan merancang sistem. Administrator mengelola jaringan atau '
                    'basis data. Operator menjalankan komputer sesuai prosedur. Teknisi memperbaiki kerusakan. '
                    'User memakai komputer.'},
        ],
        'fakta': 'Word, Excel, dan PowerPoint adalah aplikasi. Windows, Linux, dan Android adalah sistem operasi. '
                 'Programmer membuat program.',
        'lanjutan': 'Materi lanjutan: sistem operasi memakai kernel sebagai inti yang mengatur CPU, memori, dan '
                    'perangkat. Ahli keamanan siber (cyber security) melindungi sistem dari serangan.',
    },
    'kerja': {
        'nama': 'Cara Kerja, Bilangan, dan Logika',
        'sub': 'Alur kerja komputer, heksadesimal, gerbang logika',
        'ikon': '🔢',
        'warna': 'bw',
        'intro': 'Komputer bekerja dengan alur tertentu dan mengolah data dalam bentuk angka 0 dan 1. '
                 'Di sini kamu belajar alur kerjanya, bilangan heksadesimal, dan gerbang logika.',
        'poin': [
            {'judul': 'Cara kerja komputer',
             'isi': 'Urutan umum: input (data dimasukkan), processing (diproses CPU), output (hasil ditampilkan), '
                    'lalu storage (hasil disimpan).'},
            {'judul': 'Bilangan heksadesimal',
             'isi': 'Memakai 16 simbol: angka 0 sampai 9 dan huruf A sampai F. A = 10, B = 11, C = 12, D = 13, '
                    'E = 14, F = 15.'},
            {'judul': 'Mengubah heksadesimal ke desimal',
             'isi': 'Kalikan tiap digit dengan 16 pangkat posisinya. Contoh: 1F = (1 × 16) + 15 = 31.'},
            {'judul': 'Gerbang AND dan NOT',
             'isi': 'AND: keluaran 1 hanya jika A dan B sama-sama 1. NOT: membalik nilai (0 jadi 1, 1 jadi 0).'},
            {'judul': 'Gerbang OR',
             'isi': 'Keluaran 1 jika salah satu atau kedua masukan bernilai 1. Keluaran 0 hanya jika A dan B '
                    'keduanya bernilai 0.'},
        ],
        'fakta': 'Urutan kerja: input → processing → output → storage. Heksadesimal 1F = desimal 31. 1 Byte = 8 bit.',
        'lanjutan': 'Materi lanjutan: heksadesimal sering dipakai sebagai penulisan singkat bilangan biner, '
                    '1 digit heksadesimal sama dengan 4 bit. Gerbang logika adalah dasar rangkaian di dalam CPU.',
    },
}
