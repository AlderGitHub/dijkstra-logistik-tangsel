# Optimasi Rute Pengiriman — D01

Implementasi graf jalan berbobot untuk Tangerang Selatan, algoritma Dijkstra
untuk jarak terpendek, dan perbandingan tiga strategi tur kurir:

1. **Baseline**: urutan tujuan seperti pada `data/deliveries.csv`.
2. **Nearest Neighbor (NN)**: heuristik greedy, memilih tujuan terdekat berikutnya.
3. **Held–Karp**: dynamic programming bitmask yang memberi solusi TSP optimal
   untuk matriks jarak yang digunakan.

## Jalankan

```bash
python3 _bangun_data.py       # bangun ulang CSV data
python3 main.py --tanpa-grafik # eksperimen tanpa grafik
python3 main.py                # eksperimen dan grafik PNG
python3 visualisasi_graf.py    # gambar struktur graf ke bukti/graf_struktur.png
python3 test_d01.py           # unit test
python3 main.py rute S15      # rincian rute skenario terbesar
```

Grafik opsional memerlukan `matplotlib`. Hasil tabel disimpan pada
`bukti/hasil.csv`, matriks jarak titik utama pada `bukti/matriks_jarak.csv`,
grafik metrik pada `bukti/grafik.png`, dan visualisasi struktur simpul/ruas
pada `bukti/graf_struktur.png`.

## Data dan batasan sumber

`data/nodes.csv` memuat **23 simpul**: 1 gudang (`N00`), 7 simpul persimpangan
(`P01`–`P07`), dan 15 tujuan (`N01`–`N15`). Graf memiliki 29 ruas tak berarah
(dibaca dua arah oleh program).

- **PDF / Google Maps:** hanya menyediakan tujuh jarak hub-ke-tujuan:
  N01 Ciputat 3.5 km, N02 Ciputat Timur 3.1 km, N03 Pamulang 5.1 km,
  N04 Pondok Aren 9.6 km, N05 Setu 11.1 km, N06 Serpong Utara 13.9 km,
  N07 Serpong 14.7 km. Generator membagi tiap jarak menjadi dua sisi melalui
  persimpangan; total jalur terpendek hub-ke-tujuan tetap persis sama dengan
  angka PDF.
- **Estimasi:** jarak antartujujuan pada koridor dimodelkan dengan faktor
  `k × haversine` (`k = 1.0394`, RMSE relatif 5.34% terhadap tujuh jarak PDF).
  Bobot sisi dibatasi oleh ketaksamaan segitiga agar tidak memendekkan jarak
  terverifikasi hub-ke-tujuan. Ini bukan data jalan/pairwise Google Maps.
- **Sintetis:** N08–N15 adalah delapan titik uji tambahan berlabel, disambungkan
  sebagai spur (jalan buntu) dengan panjang manual. Nama dan koordinatnya
  digunakan untuk eksperimen skala lebih besar, bukan klaim pengukuran aktual.

Karena PDF tidak memuat graf jalan atau jarak antartujuan, rute multi-tujuan
merupakan hasil pada **model graf estimasi/sintetis**, bukan rute jalan nyata.

## Skenario dan hasil

Skenario berisi n = 0, 1, 2, 5, 6, 8, 10, 12, dan 15 tujuan. Urutan input
memakai tujuh tujuan PDF terlebih dahulu, kemudian delapan sintetis. Pada run
terakhir (lingkungan lokal; waktu dapat berubah):

| Skenario | n | Baseline (m) | NN (m) | Held–Karp (m) | Gap NN | Hemat NN |
| S00 | 0 | 0 | 0 | 0 | 0.0% | 0.0% |
| S01 | 1 | 7,000 | 7,000 | 7,000 | 0.0% | 0.0% |
| S02 | 2 | 8,327 | 8,327 | 8,327 | 0.0% | 0.0% |
| S05 | 5 | 51,925 | 42,369 | 40,081 | 5.7% | 18.4% |
| S06 | 6 | 65,259 | 42,369 | 40,341 | 5.0% | 35.1% |
| S08 | 8 | 78,293 | 46,296 | 42,141 | 9.9% | 40.9% |
| S10 | 10 | 90,293 | 52,141 | 49,041 | 6.3% | 42.3% |
| S12 | 12 | 114,593 | 66,841 | 64,543 | 3.6% | 41.7% |
| S15 | 15 | 149,293 | 101,541 | 92,309 | 10.0% | 32.0% |

Rata-rata atas skenario n ≥ 1: gap NN 5.1%, penghematan NN 26.3%.
Held–Karp S15 selesai sekitar 0.4 s pada run validasi terakhir (target ≤ 10 s).
Waktu benchmark bukan jaminan lintas mesin.

S05 dan S06 menghasilkan jarak NN yang sama pada model ini: lintasan S05 dari
N05 ke N04 melewati N07 dan N06, sehingga saat N06 menjadi tujuan wajib pada
S06, NN dapat mencatat kunjungan tersebut tanpa memperpanjang tour. Ini sifat
data dan heuristik, bukan kesalahan hitung.

## Struktur utama

- `dijkstra.py`: pemuatan CSV, validasi graf, Dijkstra, lintasan dan matriks jarak.
- `tsp.py`: baseline, Nearest Neighbor, Held–Karp.
- `bruteforce.py`: pembanding eksak untuk kasus kecil.
- `_bangun_data.py`: generator dataset dengan label sumber.
- `test_d01.py`: tes unit termasuk ketujuh jarak hub-ke-tujuan PDF.