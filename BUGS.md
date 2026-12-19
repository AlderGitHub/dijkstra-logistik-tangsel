# Catatan bug, koreksi, dan batasan yang diketahui

## Diperbaiki

1. **Graf cincin memendekkan sebagian jarak hub PDF.** Beberapa rute alternatif pada cincin sebelumnya membuat Dijkstra menemukan hub→Pondok Aren/Serpong lebih pendek daripada nilai yang tercantum pada sumber PDF. Generator kini menerapkan batas bawah ketaksamaan segitiga pada bobot sisi tujuan-ke-tujuan. Regression test memastikan ketujuh jarak Dijkstra hub-ke-tujuan sama persis dengan jarak PDF.
2. **Dataset awal tidak dapat menjalankan skenario n=15.** Delapan tujuan tambahan berlabel sintetis kini ditambahkan sebagai spur. Dataset memiliki 23 simpul, 29 ruas, dan skenario S00 sampai S15 (ukuran yang diuji: 0, 1, 2, 5, 6, 8, 10, 12, 15).
3. **Dokumentasi tidak sesuai data terkini.** README dan laporan menjelaskan ukuran graf, sumber data, pembatasan estimasi, metode, dan angka eksperimen baru.

## Batasan yang disengaja

- PDF hanya menyediakan tujuh jarak hub-ke-tujuan; ia tidak menyediakan ruas jalan atau jarak antartujuan. Bobot pasangan tujuan hasil `k × haversine` dengan batas konsistensi adalah estimasi, bukan pengukuran Google Maps.
- N08–N15 adalah data sintetis untuk eksperimen algoritma. Nama titik tidak menyiratkan bahwa koordinat atau panjang spur telah diverifikasi.
- S05 dan S06 memberikan total NN yang sama (42,369 m). Pada model graf, lintasan NN S05 dari N05 ke N04 melewati N07 dan N06; di S06 NN mengunjungi N06 sebagai tujuan dengan jarak tour total yang sama. Ini bukan bug algoritma.
- Held–Karp eksak hanya terhadap matriks jarak yang dibangun dari graf model. Ia tidak membuat estimasi data masukan menjadi data jalan aktual.
- Waktu benchmark bersifat lingkungan-spesifik dan sangat kecil untuk skenario di bawah n=10; gunakan pengukuran ulang pada mesin yang menjadi target.

## Status validasi

Unit test di `test_d01.py` mencakup algoritma, input tidak valid, keterhubungan, ukuran graf, dan pemeriksaan tujuh jarak PDF. Jalankan `python3 test_d01.py` dan `python3 main.py --tanpa-grafik` untuk mengulang validasi.
