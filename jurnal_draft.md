# [JUDUL ARTIKEL]

## Comparative Evaluation of Nearest Neighbor and Held–Karp Algorithms for Courier Route Optimization Using Dijkstra-Based Distance Matrices: A Tangerang Selatan Graph Model

**[Nama Penulis 1]¹, [Nama Penulis 2]²**
¹[Program Studi, Universitas, Negara]
²[Program Studi, Universitas, Negara]
Email: [email penulis korespondensi]
Received: [tanggal]; Revised: [tanggal]; Accepted: [tanggal]; Published: [tanggal]

### ABSTRACT

Courier route planning can be formulated as a Traveling Salesman Problem (TSP) in which one courier starts from a depot, visits every delivery point exactly once, and returns to the depot. This study evaluates a graph-based route-planning model for Tangerang Selatan. Dijkstra’s algorithm first constructs shortest-path distances between important vertices; Nearest Neighbor (NN) and Held–Karp then construct tours from the resulting distance matrix. A fixed input-order tour is used as the baseline. The dataset contains 23 vertices and 29 undirected edges, and nine scenarios with 0, 1, 2, 5, 6, 8, 10, 12, and 15 destinations are evaluated. Seven depot-to-destination distances are taken from the course-provided Project DAA document; inter-destination edges are estimated, while eight additional destinations are synthetic. Therefore, findings describe the constructed graph model, not actual road routes. On eight scenarios with at least one destination, NN reduces baseline distance by an average of 26.3%, while its average gap from Held–Karp is 5.1%. In 990 additional random instances, the overall mean NN gap is 9.45% (95% CI 8.89–10.00%) and mean saving over baseline is 34.30% (95% CI 33.36–35.24%). For the Tangsel S15 case, Held–Karp’s 30-run mean is 416.17 ms (SD 116.23 ms); the measured Dijkstra matrix computation mean is 0.361 ms. Held–Karp is checked against brute force on 200 small symmetric/asymmetric matrices; all comparisons agree. The estimated and synthetic edge data limit real-world interpretation.

**Keywords** – Dijkstra; Nearest Neighbor; Held–Karp; Traveling Salesman Problem; Courier Routing.

## 1. INTRODUCTION

Pengantaran beberapa paket dari satu gudang menghadirkan persoalan penentuan urutan kunjungan. Mengikuti urutan pesanan masuk dapat menghasilkan perjalanan yang lebih panjang daripada urutan yang disusun berdasarkan jarak. Permasalahan tersebut dapat dimodelkan sebagai Traveling Salesman Problem (TSP): kurir berangkat dari gudang, mengunjungi setiap tujuan tepat satu kali, kemudian kembali ke gudang.

Pada jaringan jalan, jarak antara dua tujuan tidak selalu berupa satu ruas langsung. Karena itu, jarak perjalanan antar titik penting terlebih dahulu dihitung sebagai jarak terpendek pada graf. Algoritma Dijkstra digunakan untuk menghitung jarak tersebut dari bobot sisi nonnegatif [1]. Matriks jarak terpendek kemudian menjadi masukan untuk perbandingan strategi tur.

Penelitian terdahulu membahas shortest path dan TSP secara terpisah; kebutuhan eksperimen di sini adalah mengukur bagaimana dua strategi penyusun tur berperilaku pada matriks jarak yang dibentuk dari graf model Tangsel, disertai pengujian pada instance acak dan verifikasi eksak. Dijkstra bukan pesaing NN/Held–Karp: Dijkstra membentuk matriks jarak terpendek, lalu baseline, NN, dan Held–Karp menyusun urutan kunjungan. Kontribusi penelitian ini adalah evaluasi komparatif yang dapat direproduksi, pemeriksaan brute force pada 200 matriks kecil, dan pelaporan batas penggunaan data estimasi/sintetis. Pertanyaan penelitian adalah: (1) seberapa besar penghematan NN dibanding baseline; (2) seberapa jauh hasil NN dari optimum Held–Karp; dan (3) bagaimana waktu Held–Karp berkembang sampai 17 tujuan pada eksperimen pertumbuhan.

Kontribusi penelitian ini adalah implementasi eksperimen yang dapat direproduksi untuk sembilan ukuran skenario, pengujian terhadap kasus kecil dan input tidak valid, serta pelaporan eksplisit tentang keterbatasan sumber data. Hasil tidak dimaksudkan sebagai rekomendasi rute jalan aktual karena sebagian jaringan dibuat dari estimasi dan data sintetis.

## 2. LITERATURE REVIEW

### 2.1 Shortest path pada graf

Graf berbobot dapat merepresentasikan simpul lokasi dan ruas penghubung, dengan bobot nonnegatif sebagai jarak. Dijkstra menghitung jarak terpendek dari satu simpul sumber ke simpul lain melalui pemilihan simpul dengan jarak sementara terkecil secara berulang [1]. Implementasi pada penelitian ini menggunakan priority queue, dengan kompleksitas O((V + E) log V) untuk graf dengan V simpul dan E sisi ketika memakai heap.

### 2.2 Traveling Salesman Problem

TSP mencari siklus dengan biaya minimum yang berawal dan berakhir di simpul asal serta mengunjungi setiap simpul tujuan satu kali. Pencarian seluruh permutasi membutuhkan pertumbuhan faktorial, sehingga tidak sesuai untuk ukuran yang membesar. Held dan Karp mengembangkan pendekatan dynamic programming untuk persoalan sequencing [2]. Dalam implementasi ini, state menyimpan biaya minimum untuk subset tujuan yang telah dikunjungi dan simpul akhir tertentu. Kompleksitas Held–Karp adalah O(n²2ⁿ) waktu dan O(n2ⁿ) ruang, dengan n jumlah tujuan.

### 2.3 Nearest Neighbor

Nearest Neighbor merupakan heuristik greedy: pada setiap langkah, algoritma memilih tujuan belum dikunjungi yang memiliki jarak terkecil dari posisi saat ini. Prosedur ini berbiaya O(n²) untuk matriks lengkap, mudah dijalankan, tetapi tidak menjamin solusi optimal. Oleh sebab itu, hasilnya dibandingkan dengan Held–Karp sebagai solusi eksak untuk matriks yang sama.

## 3. RESEARCH METHODS

### 3.1 Desain eksperimen dan data

Penelitian menggunakan eksperimen komputasional pada graf tak berarah berbobot. Dataset terdiri dari 23 simpul: satu gudang, tujuh persimpangan, dan 15 tujuan; serta 29 ruas. Skenario memiliki jumlah tujuan n = 0, 1, 2, 5, 6, 8, 10, 12, dan 15. Urutan baseline mengikuti `data/deliveries.csv`.

Tujuh jarak gudang-ke-tujuan—Ciputat 3.5 km, Ciputat Timur 3.1 km, Pamulang 5.1 km, Pondok Aren 9.6 km, Setu 11.1 km, Serpong Utara 13.9 km, dan Serpong 14.7 km—diambil dari dokumen tugas Project DAA. Setiap jarak dimodelkan sebagai dua sisi melalui satu persimpangan, dengan jumlah bobot sama dengan jarak yang tercantum. Jarak koridor antar tujuan merupakan estimasi berbasis faktor k × haversine (k = 1.0394), disertai batas konsistensi segitiga untuk menjaga tujuh jarak sumber tersebut. N08–N15 adalah titik tambahan sintetis dengan spur yang panjangnya ditentukan manual. Karena dokumen sumber tidak menyediakan jaringan jalan lengkap maupun matriks pasangan tujuan, seluruh hasil tur harus dibaca sebagai hasil pada graf model. Dataset tidak berisi alamat pribadi.

### 3.2 Prosedur algoritma

1. Membaca simpul dan sisi dari CSV serta memvalidasi tipe, bobot nonnegatif, referensi simpul, dan keterhubungan graf.
2. Menjalankan Dijkstra dari setiap titik penting untuk membangun matriks jarak terpendek antargudang dan tujuan.
3. Menghitung tur baseline sesuai urutan input, tur NN, dan tur Held–Karp. Semua tur berangkat dan kembali ke gudang.
4. Mengukur total jarak dan waktu eksekusi algoritma tur pada setiap skenario.
5. Membandingkan Held–Karp dengan brute force pada dataset kecil dan memeriksa Dijkstra menggunakan graf kecil dengan jawaban manual.

Dijkstra menyediakan jarak antar titik; NN dan Held–Karp kemudian menyusun urutan kunjungan. E1 mencatat 30 pengukuran per skenario dan algoritma. E2 membangkitkan 990 matriks jarak Euclid acak secara deterministik dengan seed 20261221 (100 instance untuk n=4..12 dan 30 instance untuk n=13..15). E3 memakai 10 pengukuran untuk setiap n=4..17 pada matriks tetap per ukuran. E4 memakai graf terhubung acak yang dibangun dari pohon pembangun dan sisi tambahan, dengan seed 20261225; kebenaran Dijkstra diperiksa terhadap implementasi referensi heapq untuk satu sumber pada setiap graf, kemudian runtime direkam 10 kali untuk satu sumber dan 16 sumber. E5 membandingkan Held–Karp dengan brute force pada 100 matriks metrik dan 100 matriks asimetris, n=2..8. Rata-rata, median dan simpangan baku E2 dihitung atas instance; CI 95% untuk mean menggunakan pendekatan normal mean ± 1.96 SD/√N, tidak dikoreksi untuk pengujian multipel. Waktu bersifat spesifik perangkat dan beban sistem.

### 3.3 Metrik evaluasi

Penghematan NN terhadap baseline dihitung sebagai:

**Saving (%) = (D_baseline − D_NN) / D_baseline × 100**

Gap NN terhadap optimum dihitung sebagai:

**Gap (%) = (D_NN − D_HK) / D_HK × 100**

Rata-rata kedua metrik dihitung pada delapan skenario dengan n ≥ 1, tidak termasuk S00. D adalah total jarak tur dalam meter; waktu Held–Karp dilaporkan dalam milidetik.

## 4. RESULTS AND DISCUSSION

### 4.1 Hasil perbandingan jarak dan waktu

**Table 1. Perbandingan jarak tur dan mean waktu eksekusi per skenario**

| Scenario | n | Baseline (m) | NN (m) | Held–Karp (m) | NN gap (%) | NN saving (%) | HK time (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| S00 | 0 | 0 | 0 | 0 | 0.0 | 0.0 | 0.000 |
| S01 | 1 | 7,000 | 7,000 | 7,000 | 0.0 | 0.0 | 0.004 |
| S02 | 2 | 8,327 | 8,327 | 8,327 | 0.0 | 0.0 | 0.006 |
| S05 | 5 | 51,925 | 42,369 | 40,081 | 5.7 | 18.4 | 0.052 |
| S06 | 6 | 65,259 | 42,369 | 40,341 | 5.0 | 35.1 | 0.128 |
| S08 | 8 | 78,293 | 46,296 | 42,141 | 9.9 | 40.9 | 0.819 |
| S10 | 10 | 90,293 | 52,141 | 49,041 | 6.3 | 42.3 | 4.791 |
| S12 | 12 | 114,593 | 66,841 | 64,543 | 3.6 | 41.7 | 27.553 |
| S15 | 15 | 149,293 | 101,541 | 92,309 | 10.0 | 32.0 | 416.169 |

Catatan: waktu pada tabel adalah mean 30 pengulangan lokal; nilai pada S00 sangat kecil dan sensitif terhadap overhead pemanggilan fungsi.

Pada delapan skenario n ≥ 1, rata-rata saving NN adalah 26.3%; rata-rata gap terhadap Held–Karp adalah 5.1%. Pada S15, Held–Karp memberi tur 92,309 m, sedangkan NN memberi 101,541 m; gap NN pada skenario tersebut 10.0%. Untuk S15, mean waktu Dijkstra membentuk matriks adalah 0.361 ms, NN 0.020 ms, dan Held–Karp 416.169 ms (masing-masing 30 pengulangan). Ini menunjukkan biaya Held–Karp lebih tinggi daripada NN pada kasus tersebut, bukan klaim bahwa biaya semua tahap tur lebih rendah daripada Dijkstra.
Pada E2, 990 instance acak menghasilkan mean gap NN 9.448% (median 7.338%; SD 8.931%; CI 95% 8.891–10.004%) dan mean saving NN terhadap baseline 34.298% (median 36.942%; SD 15.090%; CI 95% 33.358–35.239%). Nilai tersebut adalah agregat seluruh ukuran n=4..15; ukuran sampel per n tidak sama (100 untuk n=4..12 dan 30 untuk n=13..15), sehingga hasil agregat tidak ditafsirkan sebagai estimasi berbobot sama per ukuran.

**Table 2. E3 mean Held–Karp runtime (10 repetitions per n)**

| n destinations | Mean (s) | SD (s) |
|---:|---:|---:|
| 4 | 0.000022 | 0.000001 |
| 5 | 0.000062 | 0.000019 |
| 6 | 0.000142 | 0.000009 |
| 7 | 0.000363 | 0.000047 |
| 8 | 0.000903 | 0.000065 |
| 9 | 0.002172 | 0.000109 |
| 10 | 0.005262 | 0.000146 |
| 11 | 0.012418 | 0.000145 |
| 12 | 0.029428 | 0.000210 |
| 13 | 0.071586 | 0.002102 |
| 14 | 0.160003 | 0.000586 |
| 15 | 0.377593 | 0.001730 |
| 16 | 0.853823 | 0.002606 |
| 17 | 3.587289 | 0.344874 |

E3 uses one fixed random matrix for each n and repeats timing on that matrix; it measures timing variability, not variation across independently generated instances. The measured mean at n=17 is approximately 3.59 s, below the 10 s target on this machine, with higher variation (SD 0.345 s).

**Table 3. E4 Dijkstra scaling summary (10 repetitions)**

| V | E | One source mean (ms) | 16 sources mean (ms) |
|---:|---:|---:|---:|
| 100 | 299 | 0.430 | 6.364 |
| 200 | 599 | 0.857 | 13.791 |
| 500 | 1,499 | 2.080 | 34.717 |
| 1,000 | 2,999 | 5.878 | 96.788 |
| 2,000 | 5,999 | 12.141 | 199.472 |
| 5,000 | 14,999 | 24.532 | 398.276 |

The 16-source time represents repeated Dijkstra calls to build distances from 16 selected vertices, not a single-source Dijkstra run. These empirical timings do not alone establish asymptotic complexity.

Pada S05, lintasan N05→N04 yang dipilih NN melewati N07 dan N06 dengan jarak 16,788 m. Pada S06, N06 dikunjungi secara eksplisit melalui N05→N06 (10,534 m), lalu N06→N04 (6,254 m), yang juga berjumlah 16,788 m. Simpul perantara pada lintasan Dijkstra tidak otomatis dihitung sebagai layanan paket: algoritma tur menandai tujuan yang diwajibkan dikunjungi, sedangkan lintasan shortest path dapat melintasi simpul tujuan lain tanpa mengubahnya menjadi kunjungan layanan. Dengan demikian, memasukkan N06 sebagai tujuan tidak menambah panjang tur NN pada graf model ini; hasil tersebut bukan berarti titik tidak diproses.

### 4.2 Validasi algoritma

Pengujian otomatis mencakup operasi Dijkstra, matriks jarak, kasus batas TSP, kesalahan input, keterhubungan, bobot NaN/infinity, tujuan duplikat, tie-breaking NN, dan konsistensi jarak PDF. Held–Karp dibandingkan terhadap brute force pada 200 matriks kecil: 100 metrik dan 100 asimetris, n=2 sampai 8; seluruh 200 total optimum sama. Dijkstra juga menghasilkan 150 m pada graf manual A–B–C (100 m + 50 m), bukan sisi langsung A–C sepanjang 1,000 m.

### 4.3 Interpretasi dan batasan

Held–Karp memberikan optimum global terhadap matriks jarak yang diuji, bukan jaminan optimum untuk jaringan jalan nyata. Bobot antar tujuan sebagian merupakan estimasi, sedangkan delapan tujuan tambahan bersifat sintetis. Model juga menganggap jarak simetris dan tidak memasukkan kemacetan, waktu tempuh, arah jalan, pembatasan kendaraan, atau jendela waktu. Karena itu, angka penghematan mengukur perbedaan algoritma pada graf eksperimen, bukan proyeksi langsung penghematan operasional kurir di Tangerang Selatan.

## 5. CONCLUSION

Penelitian ini menggunakan Dijkstra untuk membentuk matriks jarak terpendek, lalu membandingkan baseline, NN, dan Held–Karp untuk menyusun tur kurir. Pada sembilan skenario graf model (23 simpul, 29 ruas), NN menghemat rata-rata 26.3% dibanding urutan input dan memiliki rata-rata gap 5.1% terhadap Held–Karp. E2 mencakup 990 instance acak; E3 mengukur Held–Karp 10 kali per ukuran hingga 17 tujuan; E4 mengukur skala Dijkstra hingga 5,000 simpul; dan 200 perbandingan E5 sesuai brute force. Waktu dan interpretasi tetap terbatas pada lingkungan dan graf estimasi/sintetis yang digunakan.

Dengan demikian, pada dataset ini NN menawarkan rute yang lebih pendek daripada baseline dengan biaya komputasi rendah, sedangkan Held–Karp memberikan solusi optimal pada waktu yang masih praktis untuk n = 15. Penelitian lanjutan perlu mengganti estimasi dan sisi sintetis dengan data ruas dan jarak aktual yang terdokumentasi, mengulang benchmark beberapa kali, serta menguji variasi data sebelum hasil digunakan sebagai rekomendasi rute lapangan.

## 6. BIBLIOGRAPHY

[1] E. W. Dijkstra, “A note on two problems in connexion with graphs,” *Numerische Mathematik*, vol. 1, pp. 269–271, 1959. doi: 10.1007/BF01386390.

[2] M. Held and R. M. Karp, “A dynamic programming approach to sequencing problems,” *Journal of the Society for Industrial and Applied Mathematics*, vol. 10, no. 1, pp. 196–210, 1962. doi: 10.1137/0110015.

[3] [Nama penulis/pengajar], “[Judul persis dokumen sumber],” [nama mata kuliah/institusi], [tahun], p. [halaman yang memuat tujuh jarak hub-ke-tujuan]. [Lengkapi seluruh metadata berdasarkan PDF asli; jangan mengatribusikan sumber angka kepada Google Maps tanpa bukti pada dokumen.]

[4] AlderGitHub, “dijkstra-logistik-tangsel: Optimasi rute pengiriman D01,” source code and experimental dataset, GitHub repository, 2026. [Lengkapi URL repository dan tanggal akses untuk versi final jurnal.]

---

## CHECKLIST BEFORE SUBMISSION

- Ganti seluruh teks dalam tanda kurung siku: judul Indonesia/Inggris final, nama/NIM penulis, afiliasi, email, dan tanggal editorial.
- Pastikan institusi mengizinkan penggunaan format jurnal ini dan sesuaikan font, kolom, margin, header, serta penomoran halaman dengan file template Word asli. PDF template hanya menampilkan contoh format tiga halaman dan tidak memberi seluruh aturan tipografi secara tekstual.
- Pastikan semua metadata [1] dan [2] sesuai halaman publikasi/penerbit sebelum submit. DOI Held–Karp [2] dan detail bibliografisnya perlu pemeriksaan final pada katalog SIAM; halaman metadata publisher terblokir saat pemeriksaan.
- Lengkapi sitasi sumber jarak asli (Project DAA.pdf: pembuat, halaman, serta jika ada tautan sumber Google Maps/tanggal akses). Jangan menyebut seluruh ruas sebagai pengukuran Google Maps karena hanya tujuh angka hub-ke-tujuan yang terverifikasi dalam proyek.
- Waktu Table 1 diperbarui dengan mean 30x; S15 Dijkstra 0.361 ms, NN 0.020 ms, Held–Karp 416.169 ms. Nilai jarak dan persentase tetap tidak berubah.
- Konfirmasi apakah template meminta abstrak bahasa Inggris saja atau juga abstrak bahasa Indonesia; contoh yang tersedia menampilkan ABSTRACT berbahasa Inggris.
