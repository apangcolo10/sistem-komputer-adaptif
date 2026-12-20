/* Sistem Komputer — interaksi halaman (tanpa library tambahan) */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- Tampilkan / sembunyikan password ---------- */
  $$('[data-pw-toggle]').forEach(function (b) {
    b.addEventListener('click', function () {
      var input = b.parentNode.querySelector('input');
      var tampil = input.type === 'password';
      input.type = tampil ? 'text' : 'password';
      b.setAttribute('aria-label', tampil ? 'Sembunyikan password' : 'Tampilkan password');
    });
  });

  /* ---------- Panggilan ke api.php ---------- */
  function api(data) {
    return fetch(document.body.getAttribute('data-api'), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRF': document.body.getAttribute('data-csrf') || '' },
      body: JSON.stringify(data),
      credentials: 'same-origin'
    }).then(function (r) { return r.json(); });
  }

  /* =====================================================
     HALAMAN MATERI + LATIHAN
     ===================================================== */
  var tabs = $('[data-tabs]');
  if (tabs) {
    var panelMateri = $('#tab-materi'), panelLatihan = $('#tab-latihan');
    var tombolTab = $$('.tab', tabs);
    var latihanDimuat = false;

    function bukaTab(nama) {
      tombolTab.forEach(function (t) {
        var aktif = t.getAttribute('data-tab') === nama;
        t.classList.toggle('aktif', aktif);
        t.setAttribute('aria-selected', aktif ? 'true' : 'false');
      });
      panelMateri.hidden = nama !== 'materi';
      panelLatihan.hidden = nama !== 'latihan';
      if (nama === 'latihan' && !$('[data-latihan-isi]').hidden && !latihanDimuat) { latihanDimuat = true; muatSoal(); }
      window.scrollTo({ top: 0 });
    }
    tombolTab.forEach(function (t) { t.addEventListener('click', function () { bukaTab(t.getAttribute('data-tab')); }); });
    var kLat = $('[data-ke-latihan]'); if (kLat) kLat.addEventListener('click', function () { bukaTab('latihan'); });
    var kMat = $('[data-ke-materi]'); if (kMat) kMat.addEventListener('click', function () { bukaTab('materi'); });

    /* pilih topik materi */
    $$('[data-pilih-topik] .chip-topik').forEach(function (c) {
      c.addEventListener('click', function () {
        var k = c.getAttribute('data-topik');
        $$('[data-pilih-topik] .chip-topik').forEach(function (x) { x.classList.toggle('aktif', x === c); });
        $$('[data-materi]').forEach(function (m) { m.hidden = m.getAttribute('data-materi') !== k; });
      });
    });

    /* tandai sudah dibaca */
    $$('[data-tandai]').forEach(function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-tandai');
        b.disabled = true;
        api({ aksi: 'baca', topik: k }).then(function (r) {
          if (!r.ok) { b.disabled = false; alert(r.pesan || 'Gagal menyimpan.'); return; }
          b.hidden = true;
          $('[data-sudah="' + k + '"]').hidden = false;
          $('[data-centang="' + k + '"]').hidden = false;
          if (r.materi_selesai) {
            $('[data-kotak-lanjut]').hidden = false;
            $('[data-info-materi]').hidden = true;
            $('[data-latihan-kunci]').hidden = true;
            $('[data-latihan-isi]').hidden = false;
            tombolTab[1].textContent = '✏️ Latihan';
          }
        }).catch(function () { b.disabled = false; alert('Koneksi bermasalah. Coba lagi.'); });
      });
    });

    /* ---------- Latihan tanpa batas ---------- */
    var isi = $('[data-latihan-isi]');
    var kartu = $('[data-soal-kartu]');
    var btnBerikut = $('[data-berikut]');
    var linkKuis = $('[data-ke-kuis]');
    var st = { topik: (isi && isi.getAttribute('data-awal-topik')) || 'semua', soal: null, terjawab: false, benar: 0, total: 0 };
    var MIN = parseInt(document.body.getAttribute('data-min-latihan') || '5', 10);

    function elemen(tag, cls, teks) {
      var e = document.createElement(tag);
      if (cls) e.className = cls;
      if (teks !== undefined) e.textContent = teks;
      return e;
    }

    function tampilSoal(s) {
      st.soal = s; st.terjawab = false;
      btnBerikut.hidden = true;
      kartu.innerHTML = '';
      var p = elemen('p', 'soal-teks', s.q);
      var daftar = elemen('div', 'opsi-daftar');
      s.o.forEach(function (teks, i) {
        var lbl = elemen('button', 'opsi');
        lbl.type = 'button';
        lbl.setAttribute('data-i', i);
        lbl.style.textAlign = 'left'; lbl.style.font = 'inherit'; lbl.style.color = 'inherit'; lbl.style.width = '100%';
        lbl.appendChild(elemen('span', 'huruf', String.fromCharCode(65 + i)));
        lbl.appendChild(elemen('span', 'teks', teks));
        lbl.addEventListener('click', function () { jawab(i); });
        daftar.appendChild(lbl);
      });
      kartu.appendChild(p); kartu.appendChild(daftar);
      kartu.appendChild(elemen('div', '')).setAttribute('data-umpan', '');
    }

    function muatSoal() {
      kartu.innerHTML = '<p class="muat">Memuat soal…</p>';
      api({ aksi: 'soal', topik: st.topik, kecuali: st.soal ? st.soal.id : '' }).then(function (r) {
        if (!r.ok) { kartu.innerHTML = ''; kartu.appendChild(elemen('p', '', r.pesan || 'Soal tidak bisa dimuat.')); return; }
        tampilSoal(r.soal);
      }).catch(function () { kartu.innerHTML = '<p>Koneksi bermasalah. Coba muat ulang halaman.</p>'; });
    }

    function jawab(i) {
      if (st.terjawab) return;
      st.terjawab = true;
      var tombol = $$('.opsi', kartu);
      tombol.forEach(function (t) { t.classList.add('mati'); t.disabled = true; });
      tombol[i].classList.add('pilih');
      api({ aksi: 'jawab', id: st.soal.id, pilihan: i }).then(function (r) {
        if (!r.ok) { st.terjawab = false; tombol.forEach(function (t) { t.classList.remove('mati', 'pilih'); t.disabled = false; }); alert(r.pesan || 'Gagal.'); return; }
        tombol[r.kunci].classList.add('benar');
        if (!r.benar) tombol[i].classList.add('salah');
        var u = $('[data-umpan]', kartu);
        u.className = 'umpan ' + (r.benar ? 'benar' : 'salah');
        u.innerHTML = '';
        u.appendChild(elemen('strong', '', r.benar ? 'Benar! 🎉' : 'Belum tepat.'));
        u.appendChild(elemen('p', '', r.penjelasan));
        st.total++; if (r.benar) st.benar++;
        $('[data-sesi-benar]').textContent = st.benar;
        $('[data-sesi-total]').textContent = st.total;
        $('[data-total-latihan]').textContent = r.total_latihan;
        var persen = Math.min(100, Math.round(r.total_latihan / MIN * 100));
        $('[data-bar-latihan]').style.width = persen + '%';
        if (r.kuis_buka) {
          $('[data-teks-syarat]').textContent = 'Kuis sudah terbuka. Kamu boleh lanjut latihan sebanyak yang kamu mau.';
          linkKuis.hidden = false;
        } else {
          $('[data-teks-syarat]').textContent = 'Kerjakan ' + (MIN - r.total_latihan) + ' soal lagi untuk membuka kuis.';
        }
        btnBerikut.hidden = false;
        btnBerikut.focus();
      }).catch(function () { st.terjawab = false; tombol.forEach(function (t) { t.classList.remove('mati', 'pilih'); t.disabled = false; }); alert('Koneksi bermasalah. Coba lagi.'); });
    }

    if (btnBerikut) btnBerikut.addEventListener('click', muatSoal);

    $$('[data-filter] .chip').forEach(function (c) {
      c.addEventListener('click', function () {
        $$('[data-filter] .chip').forEach(function (x) { x.classList.toggle('aktif', x === c); });
        st.topik = c.getAttribute('data-f'); st.soal = null;
        muatSoal();
      });
    });
    // sinkronkan chip filter dengan topik awal
    $$('[data-filter] .chip').forEach(function (c) { c.classList.toggle('aktif', c.getAttribute('data-f') === st.topik); });

    if (!panelLatihan.hidden && isi && !isi.hidden) { latihanDimuat = true; muatSoal(); }
  }

  /* =====================================================
     HALAMAN KUIS (satu soal per layar)
     ===================================================== */
  var kuis = $('[data-kuis]');
  if (kuis) {
    kuis.classList.add('kuis-js');
    var soal = $$('.soal-kuis', kuis);
    var total = soal.length, idx = 0;
    var bSebelum = $('[data-sebelum]', kuis), bSesudah = $('[data-sesudah]', kuis), bKirim = $('[data-kirim]', kuis);
    var peringatan = $('[data-peringatan]', kuis);

    function terjawab(i) { return !!soal[i].querySelector('input:checked'); }
    function hitung() { var n = 0; for (var i = 0; i < total; i++) if (terjawab(i)) n++; return n; }

    function tampil() {
      soal.forEach(function (s, i) { s.classList.toggle('tampil', i === idx); });
      $('[data-no-teks]', kuis).textContent = 'Soal ' + (idx + 1) + ' dari ' + total;
      var n = hitung();
      $('[data-terjawab-teks]', kuis).textContent = n + ' terjawab';
      $('[data-bar-kuis]', kuis).style.width = Math.round(n / total * 100) + '%';
      bSebelum.style.visibility = idx === 0 ? 'hidden' : 'visible';
      bSesudah.hidden = idx === total - 1;
      bKirim.hidden = idx !== total - 1;
      peringatan.hidden = true;
    }

    bSebelum.addEventListener('click', function () { if (idx > 0) { idx--; tampil(); window.scrollTo({ top: 0 }); } });
    bSesudah.addEventListener('click', function () { if (idx < total - 1) { idx++; tampil(); window.scrollTo({ top: 0 }); } });
    kuis.addEventListener('change', tampil);

    kuis.addEventListener('submit', function (e) {
      var belum = [];
      for (var i = 0; i < total; i++) if (!terjawab(i)) belum.push(i + 1);
      if (belum.length) {
        e.preventDefault();
        peringatan.textContent = 'Masih ada soal yang belum dijawab: nomor ' + belum.join(', ') + '.';
        peringatan.hidden = false;
        idx = belum[0] - 1; 
        soal.forEach(function (s, i) { s.classList.toggle('tampil', i === idx); });
        $('[data-no-teks]', kuis).textContent = 'Soal ' + (idx + 1) + ' dari ' + total;
        bSebelum.style.visibility = idx === 0 ? 'hidden' : 'visible';
        bSesudah.hidden = idx === total - 1;
        bKirim.hidden = idx !== total - 1;
      }
    });
    tampil();
  }
})();
