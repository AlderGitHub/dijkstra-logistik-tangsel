# Benchmark D01 – panduan menjalankan

Semua perintah dijalankan dari folder utama repositori (Python 3.10+; `matplotlib` hanya untuk gambar).

    python3 test_d01.py            # 33 unit test
    python3 main.py --tanpa-grafik # sembilan skenario Tangsel -> bukti/hasil.csv
    python3 benchmark.py all       # E1-E5 + environment.json (beberapa menit)
    python3 make_figures.py        # gambar -> benchmark/figures/

| Berkas | Isi |
|---|---|
| environment.json | versi Python, OS, CPU, seed, jumlah pengulangan |
| e1_timing_summary.csv | ringkasan waktu (mean, SD, median, min, max) pada 9 skenario Tangsel |
| e1_timing_raw.csv | waktu mentah setiap pengulangan (30x per skenario/algoritma) |
| e2_random_instances.csv | 990 instance acak: jarak baseline/NN/Held-Karp, gap, saving, waktu |
| e3_heldkarp_growth.csv | waktu Held-Karp n = 4..17 (10x per ukuran) |
| e3_heldkarp_raw.csv | waktu mentah setiap pengulangan E3 (10x per ukuran) |
| e4_dijkstra_scaling.csv | ringkasan waktu Dijkstra pada graf acak V = 100..5000 (10x) |
| e4_dijkstra_raw.csv | waktu mentah 10 pengulangan Dijkstra untuk satu sumber dan 16 sumber per ukuran |
| e5_bruteforce_check.csv | 200 matriks: Held-Karp vs brute force |
| e2_statistics.csv | mean, median, SD, dan CI 95% gap/saving E2 |

Seed acak tetap (20261221): jarak dan gap identik pada setiap run; waktu bergantung pada mesin.
Untuk mengulang E3 dengan persyaratan 10 pengulangan, gunakan `python3 benchmark.py e3`;
E1 dan E4 dapat dijalankan masing-masing dengan `python3 benchmark.py e1` dan
`python3 benchmark.py e4`. Perintah `all` menjalankan seluruh eksperimen.
Hitung ringkasan E2 dari CSV yang ada dengan `python3 benchmark/summarize_e2.py`.
Setelah menjalankan ulang di perangkat sendiri, perbarui bagian "Lingkungan eksperimen" dan semua tabel waktu pada artikel.
