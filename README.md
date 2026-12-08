# Dijkstra Logistik Tangerang Selatan

Pencarian rute terpendek dan optimasi urutan kunjungan kurir pada graf
jalan Tangerang Selatan. Graf berisi **24 simpul** dan **44 ruas**
(88 arah), jarak dalam meter hasil estimasi koordinat landmark.

## Cara menjalankan

```bash
python3 main.py                      # mode interaktif
python3 main.py rute Ciputat BSD     # rute terpendek antar dua lokasi
python3 main.py urutan N01 N05 N12   # optimasi urutan kunjungan
python3 main.py banding              # ringkasan beberapa jalur
python3 main.py daftar               # daftar semua lokasi
python3 test_algoritma.py            # 16 unit test
```

Nama lokasi tidak harus persis: `bsd`, `BSD`, dan `N18` sama-sama diterima.
Huruf besar/kecil tidak berpengaruh.

## Struktur berkas

| Berkas | Isi |
|---|---|
| `graf.py` | Data 24 simpul + 44 ruas, pembuat graf, pencarian simpul |
| `dijkstra.py` | Algoritma Dijkstra + rekonstruksi lintasan + matriks jarak |
| `bruteforce.py` | TSP coba semua permutasi (acuan optimal, n ≤ 9) |
| `main.py` | Program utama (rute, urutan, banding, daftar, interaktif) |
| `test_algoritma.py` | 16 unit test |
| `bukti/` | Keluaran program (test, rute, urutan) |

## Algoritma

**Dijkstra** mencari jarak terpendek dari satu titik ke semua titik lain
memakai priority queue.

    Kompleksitas waktu : O((V + E) log V)
    Kompleksitas ruang : O(V)

Untuk 24 simpul dan 44 ruas, hasilnya praktis seketika.

**Bruteforce** mencoba semua kemungkinan urutan kunjungan untuk mencari
yang terpendek. Dipakai sebagai pembanding: kalau hasilnya sama dengan
perhitungan lain, berarti implementasinya benar.

    Kompleksitas waktu : O(n!)

Karena itu bruteforce hanya dipakai sampai 9 titik tujuan.

## Contoh keluaran

```
$ python3 main.py rute Ciputat BSD
================================================================
  Ciputat  ->  BSD City
================================================================
  Total jarak : 24.01 km
  Jumlah ruas : 4

  Rute:
    1. Ciputat  [N01]
         |  5.75 km
    2. Pamulang  [N05]
         |  6.71 km
    3. Kademangan  [N19]
         |  5.40 km
    4. Rawa Buntu  [N13]
         |  6.15 km
    5. BSD City  [N18]
```

```
$ python3 test_algoritma.py
Ran 16 tests in 0.001s

OK
```

## Catatan data

Jarak dihitung dari koordinat landmark publik memakai rumus haversine,
lalu dikalikan **1,35** untuk mendekati panjang jalan sebenarnya (jalan
raya tidak lurus seperti garis udara). Jadi angkanya **estimasi**, bukan
hasil GPS. Untuk memakai data asli, cukup ganti isi `SIMPUL` dan `RUAS`
di `graf.py`; sisa program tidak perlu diubah.

## Pengembangan lanjutan

- Heuristik Nearest Neighbor untuk TSP di atas 9 titik (ganti bruteforce).
- Dynamic Programming bitmask (Held-Karp), O(n²·2ⁿ), optimal sampai n ≈ 20.
- Bobot ganda (jarak + waktu tempuh) untuk menghindari jam macet.
- Visualisasi graf dengan `matplotlib` atau `networkx`.

