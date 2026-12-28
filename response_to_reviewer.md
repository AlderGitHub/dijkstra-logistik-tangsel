# Response to Reviewer (draft for author confirmation)

**Manuscript:** *Comparative Evaluation of Nearest Neighbor and Held–Karp Algorithms for Courier Route Optimization Using Dijkstra-Based Distance Matrices: A Tangerang Selatan Graph Model*

| ID | Tindakan dan tanggapan | Lokasi / bukti | Status |
|---|---|---|---|
| R01 | Menambahkan raw E1 dan ringkasan mean/SD/median dari 30 pengulangan per skenario dan algoritma. S15 mean: Dijkstra 0.361 ms, NN 0.020 ms, Held–Karp 416.169 ms. | `benchmark/e1_timing_raw.csv`, `benchmark/e1_timing_summary.csv`, `benchmark.py`; Table 1 | Selesai |
| R02 | Menyediakan 990 instance dan skrip statistik. Gap NN: mean 9.448%, median 7.338%, SD 8.931%, CI 95% aproksimasi 8.891–10.004%; saving: mean 34.298%, median 36.942%, SD 15.090%, CI 33.358–35.239%. | `benchmark/e2_random_instances.csv`, `benchmark/summarize_e2.py`, `benchmark/e2_statistics.csv`; Results | Selesai |
| R03 | E3 diperbarui menjadi 10 pengulangan untuk setiap n=4..17; ditambahkan waktu mentah. Mean n=17 3.587 s (SD 0.345 s). | `benchmark/e3_heldkarp_raw.csv`, `benchmark/e3_heldkarp_growth.csv`; Table 2 | Selesai |
| R04 | Menyediakan raw E4 (10 pengulangan per ukuran dan workload), generator deterministik, seed, dan pemeriksaan Dijkstra terhadap implementasi referensi. | `benchmark/e4_dijkstra_raw.csv`, `benchmark/e4_dijkstra_scaling.csv`, `benchmark/environment.json`; Table 3 | Selesai |
| R05 | Menambahkan 200 pembandingan Held–Karp vs brute force: 100 matriks metrik dan 100 asimetris, n=2..8. | `benchmark/e5_bruteforce_check.csv`; §4.2 | Selesai |
| R06 | Menyediakan skrip benchmark, data CSV, gambar, environment, dan instruksi reproduksi. ZIP berisi 21 file, termasuk semua raw evidence. | `benchmark/`, `benchmark/README.md`, `benchmark_hasil_revised.zip` | Selesai; ZIP diperiksa |
| R07 | Mengubah judul dan memperjelas Dijkstra membentuk matriks jarak, sedangkan NN dan Held–Karp membentuk tur. | Judul, Abstract, Introduction, Methods | Selesai |
| R08 | Memperjelas gap eksperimen dan kontribusi: pembandingan strategi tur pada graf model Tangsel, verifikasi brute force, serta batas data estimasi/sintetis. Tidak menambahkan rujukan baru tanpa verifikasi. | Introduction | Sebagian; penulis perlu memastikan kebutuhan literatur terbaru |
| R09 | Menghapus generalisasi bahwa Dijkstra lebih cepat dari tahap tur; hanya melaporkan pengukuran S15 dan membatasi interpretasinya. | Abstract dan §4.1 | Selesai |
| R10 | Menjelaskan beda kunjungan layanan dengan simpul perantara yang dilewati shortest path; mempertahankan batasan graf model. | §4.1 dan §4.3 | Selesai |
| R11 | Memperbarui satuan dan tabel waktu berulang E1/E3/E4, serta membedakan n tujuan dengan V simpul. | Tables 1–3 | Teknis selesai; tata letak template JITUS menunggu penulis |
| R12 | Generator memakai `csv.writer`; data telah dibangun ulang. Pembacaan CSV memverifikasi 23 simpul, 29 ruas, 9 skenario; kolom sumber terbaca utuh. | `_bangun_data.py`, `data/nodes.csv`, `data/edges.csv`, `data/deliveries.csv` | Selesai |
| R13 | Validasi menolak bobot NaN/infinity, duplikasi titik matriks, tipe depot/tujuan yang salah untuk tour, dan menetapkan tie-break NN berdasarkan indeks terkecil. | `dijkstra.py`, `main.py`, `tsp.py`, `test_d01.py` | Selesai; 33 tes lulus |
| R14 | Tidak menyimpulkan identitas author `Local`, pembagian kontribusi, atau susunan penulis tanpa keterangan dan persetujuan para pihak. | Konfirmasi Alder, Raihan, dan dosen diperlukan | Belum; author-dependent |
| R15 | Tanggapan ini memetakan setiap ID ke tindakan dan bukti yang tersedia. | Dokumen ini | Draft; perlu verifikasi penulis |

## Hal yang perlu dikonfirmasi penulis

1. Nama, afiliasi, email, urutan penulis, dan corresponding author.
2. Identitas Git author `Local`, pembagian kontribusi berbasis bukti hingga total 100%, dan persetujuan authorship seluruh pihak.
3. Sitasi lengkap `Project DAA.pdf` (pembuat, judul, institusi/mata kuliah, tahun, halaman) dan dasar atribusi/tanggal Google Maps jika hendak disebutkan.
4. URL repository/tanggal akses dan pemeriksaan akhir format template JITUS serta seluruh bukti response.

Dokumen ini bukan pernyataan authorship dan belum merupakan pengajuan final. Tidak ada commit atau push yang dilakukan.