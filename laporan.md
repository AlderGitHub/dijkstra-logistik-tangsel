# Laporan D01 — Optimasi Rute Pengiriman

## Ringkasan

Proyek ini menerapkan Dijkstra untuk menghitung jarak terpendek pada graf dan membandingkan baseline urutan input, Nearest Neighbor (greedy), serta Held–Karp (dynamic programming eksak untuk TSP) pada sembilan skenario hingga 15 tujuan. Dataset memiliki 23 simpul dan 29 ruas tak berarah. Pada hasil run terakhir, rata-rata penghematan NN terhadap baseline adalah 26.3%, rata-rata gap NN terhadap Held–Karp 5.1%, dan Held–Karp pada S15 memerlukan sekitar 0.4 detik.

## Data dan metodologi

### Pengukuran dari PDF

Dokumen Project DAA.pdf menyediakan tujuh angka jarak hub-ke-tujuan, bukan graf jalan lengkap atau matriks jarak antartujuan:

| Tujuan | Jarak PDF |
|---|---:|
| Ciputat (N01) | 3.5 km |
| Ciputat Timur (N02) | 3.1 km |
| Pamulang (N03) | 5.1 km |
| Pondok Aren (N04) | 9.6 km |
| Setu (N05) | 11.1 km |
| Serpong Utara (N06) | 13.9 km |
| Serpong (N07) | 14.7 km |

Setiap angka hub-ke-tujuan direpresentasikan sebagai dua sisi melalui satu persimpangan, dengan jumlah sisi tetap persis sama dengan angka PDF. Bobot estimasi pada koridor tujuan-ke-tujuan dimulai dari faktor `k × haversine` (k = 1.0394, RMSE relatif 5.34%). Bobot tersebut dibatasi agar tidak melanggar ketaksamaan segitiga relatif terhadap jarak hub PDF, sehingga Dijkstra tetap menghasilkan ketujuh jarak hub yang terverifikasi secara persis.

N08–N15 adalah delapan titik **sintetis** yang ditambahkan sebagai spur untuk memungkinkan eksperimen sampai n=15. Panjang spur ditentukan manual. Walaupun nama/koordinat dimaksudkan untuk memberi konteks Tangsel, titik dan jaraknya bukan hasil ekstraksi PDF maupun pengukuran Google Maps.

Dengan demikian, hasil tur multi-tujuan adalah hasil model graf yang sebagian diestimasi dan disintesis. Ia tidak boleh ditafsirkan sebagai rute jalan aktual. Data sumber dan estimasi dibedakan pada kolom `sumber` di `data/edges.csv`.

### Algoritma

- **Dijkstra**: menghitung jarak terpendek antarsimpul graf berbobot tak negatif.
- **Baseline**: mengunjungi tujuan menurut urutan di `deliveries.csv`, lalu kembali ke gudang.
- **Nearest Neighbor**: dari posisi saat ini memilih tujuan yang belum dikunjungi dengan jarak matriks terpendek terkecil, lalu kembali ke gudang.
- **Held–Karp**: pemrograman dinamis bitmask, memberi optimum untuk matriks jarak skenario; kompleksitas waktu O(n² 2ⁿ).

Jarak antar titik TSP merupakan jarak Dijkstra pada graf, bukan jarak garis lurus. Algoritma TSP menghitung tour lengkap yang kembali ke gudang.

## Hasil eksperimen

| Skenario | n | Baseline (m) | NN (m) | Held–Karp (m) | Gap NN | Hemat NN | Waktu HK |
| S00 | 0 | 0 | 0 | 0 | 0.0% | 0.0% | <0.01 ms |
| S01 | 1 | 7,000 | 7,000 | 7,000 | 0.0% | 0.0% | <0.1 ms |
| S02 | 2 | 8,327 | 8,327 | 8,327 | 0.0% | 0.0% | <0.1 ms |
| S05 | 5 | 51,925 | 42,369 | 40,081 | 5.7% | 18.4% | <0.1 ms |
| S06 | 6 | 65,259 | 42,369 | 40,341 | 5.0% | 35.1% | <0.2 ms |
| S08 | 8 | 78,293 | 46,296 | 42,141 | 9.9% | 40.9% | <1 ms |
| S10 | 10 | 90,293 | 52,141 | 49,041 | 6.3% | 42.3% | 4.86 ms |
| S12 | 12 | 114,593 | 66,841 | 64,543 | 3.6% | 41.7% | 27.86 ms |
| S15 | 15 | 149,293 | 101,541 | 92,309 | 10.0% | 32.0% | ~400 ms |

Waktu adalah satu run lokal dan berubah sesuai mesin/beban. Rata-rata gap NN dan penghematan NN pada skenario n ≥ 1 masing-masing 5.1% dan 26.3%. Dengan ambang eksperimen yang digunakan program, penghematan rata-rata ≥15%, gap ≤20%, dan waktu Held–Karp n=15 ≤10 detik semuanya tercapai pada run ini.

### Interpretasi

Pada S05 dan S06, NN menghasilkan 42,369 m pada keduanya. Pada S05, lintasan terpendek N05→N04 melalui N07 dan N06 berjarak 16,788 m. Pada S06, NN mengunjungi N06 secara eksplisit: N05→N06 (10,534 m) lalu N06→N04 (6,254 m), total yang sama 16,788 m. Karena N06 berada pada lintasan yang sudah dipakai S05, memasukkannya sebagai tujuan tidak menambah panjang tour NN pada skenario ini. Kesamaan total adalah sifat graf dan heuristik, bukan bukti bahwa titik tidak diproses.

## Validasi dan reproduksi

```bash
python3 _bangun_data.py
python3 test_d01.py
python3 main.py --tanpa-grafik
```

Tes memeriksa algoritma TSP terhadap brute force pada contoh kecil, kasus batas, validasi input, keterhubungan graf, dan kesamaan persis tujuh jarak Dijkstra hub-ke-tujuan dengan angka PDF. Hasil eksperimen terkini dicatat pada `bukti/hasil.csv`, sedangkan matriks jarak titik utama dicatat pada `bukti/matriks_jarak.csv`.

## Batasan

Model ini tidak menyertakan ruas jalan riil, arah jalan, kemacetan, waktu tempuh, atau jarak antar-tujuan Google Maps. Tujuan sintetis dan estimator koridor dipakai hanya untuk menguji algoritma dalam skala yang lebih besar. Klaim performa algoritma berlaku pada dataset/model ini, bukan pada jaringan jalan Tangsel sesungguhnya.