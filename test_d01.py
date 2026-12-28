"""
test_d01.py - unit test untuk kriteria keberhasilan D01 #6.

Mencakup:
  1. kasus normal       : Dijkstra, matriks jarak, TSP pada data asli
  2. kasus batas        : n = 0, n = 1, n = 2, semua simpul sama
  3. input tidak valid  : kolom kurang, bobot negatif, simpul tak dikenal,
                          graf terputus, id ganda, jarak bukan angka

Jalankan: python3 test_d01.py
          python3 -m unittest test_d01 -v
"""

import os
import tempfile
import unittest

import bruteforce
import tsp
from dijkstra import Graph, InputError


def buat_graf(nodes, edges):
    """Bantu: tulis CSV sementara lalu muat jadi Graph."""
    fn = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                     newline="", encoding="utf-8")
    fn.write("id,nama,tipe\n" + nodes)
    fn.close()
    fe = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                     newline="", encoding="utf-8")
    fe.write("asal,tujuan,jarak_meter\n" + edges)
    fe.close()
    try:
        return Graph.dari_csv(fn.name, fe.name)
    finally:
        os.unlink(fn.name)
        os.unlink(fe.name)


class TestDijkstra(unittest.TestCase):
    """Kriteria #2: Dijkstra benar terhadap hitungan manual."""

    def test_jarak_langsung_dan_lewat_perantara(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\nC,Pos2,tujuan\n",
                      "A,B,100\nB,C,50\nA,C,1000\n")
        self.assertAlmostEqual(g.dijkstra("A")["B"], 100)
        # Dijkstra harus memilih A->B->C (150), bukan sisi langsung 1000
        self.assertAlmostEqual(g.dijkstra("A")["C"], 150)

    def test_lintasan_memuat_simpul_perantara(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\nC,Pos2,tujuan\n",
                      "A,B,100\nB,C,50\nA,C,1000\n")
        jarak, jalur = g.lintasan("A", "C")
        self.assertAlmostEqual(jarak, 150)
        self.assertEqual(jalur, ["A", "B", "C"])

    def test_jarak_ke_diri_sendiri_nol(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,100\n")
        self.assertEqual(g.dijkstra("A")["A"], 0.0)

    def test_sisi_dibaca_dua_arah(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,100\n")
        self.assertAlmostEqual(g.dijkstra("B")["A"], 100)

    def test_matriks_jarak_simetris_dan_diagonal_nol(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\nC,Pos2,tujuan\n",
                      "A,B,100\nB,C,50\n")
        m, _ = g.matriks_jarak(["A", "B", "C"])
        for i in range(3):
            self.assertEqual(m[i][i], 0.0)
            for j in range(3):
                self.assertAlmostEqual(m[i][j], m[j][i])

    def test_graf_asli_jumlah_simpul_sesuai_spesifikasi(self):
        g = Graph.dari_csv()
        self.assertGreaterEqual(len(g.adj), 20)   # spesifikasi: 20-30 simpul
        self.assertLessEqual(len(g.adj), 30)

    def test_graf_asli_terhubung_penuh(self):
        g = Graph.dari_csv()
        m, _ = g.matriks_jarak(list(g.adj)[:5])
        for baris in m:
            for nilai in baris:
                self.assertNotEqual(nilai, float("inf"))

    def test_jarak_hub_ke_tujuh_tujuan_pdf_tetap_persis(self):
        """Jalan pintas estimasi tidak boleh mengubah angka sumber PDF."""
        g = Graph.dari_csv()
        sumber_pdf = {
            "N01": 3500, "N02": 3100, "N03": 5100, "N04": 9600,
            "N05": 11100, "N06": 13900, "N07": 14700,
        }
        for tujuan, harapan in sumber_pdf.items():
            with self.subTest(tujuan=tujuan):
                jarak, _ = g.lintasan("N00", tujuan)
                self.assertEqual(jarak, harapan)

    def test_delapan_tujuan_sintetis_berlabel(self):
        g = Graph.dari_csv()
        sintetis = [f"N{i:02}" for i in range(8, 16)]
        self.assertEqual(len(g.simpul_tipe("tujuan")), 15)
        for tujuan in sintetis:
            with self.subTest(tujuan=tujuan):
                self.assertIn(tujuan, g.nama)
                self.assertNotEqual(g.nama[tujuan], "")



class TestTSP(unittest.TestCase):
    """Kriteria #1: Held-Karp = brute force; NN tidak lebih baik dari optimal."""

    def matriks(self, nilai):
        return [list(r) for r in nilai]

    def test_held_karp_sama_bruteforce_kecil(self):
        kumpulan = [
            self.matriks([[0, 1, 3], [1, 0, 2], [3, 2, 0]]),
            self.matriks([[0, 4, 9, 5], [4, 0, 7, 3],
                          [9, 7, 0, 6], [5, 3, 6, 0]]),
            self.matriks([[0, 2, 9, 10], [1, 0, 6, 4],
                          [15, 7, 0, 8], [6, 3, 12, 0]]),
            self.matriks([[0, 5, 8, 2, 9], [5, 0, 3, 7, 1],
                          [8, 3, 0, 4, 6], [2, 7, 4, 0, 5],
                          [9, 1, 6, 5, 0]]),
            self.matriks([[0, 3, 1, 7, 4, 2], [3, 0, 6, 2, 8, 5],
                          [1, 6, 0, 9, 3, 7], [7, 2, 9, 0, 1, 4],
                          [4, 8, 3, 1, 0, 6], [2, 5, 7, 4, 6, 0]]),
        ]
        for m in kumpulan:
            _, total_bf = bruteforce.brute_force(m)
            _, total_hk = tsp.held_karp(m)
            self.assertAlmostEqual(total_bf, total_hk, places=9)

    def test_held_karp_hitungan_manual_3_titik(self):
        # 0->1->2->0 = 1+2+3 = 6 ; 0->2->1->0 = 3+2+1 = 6 ; keduanya 6
        m = self.matriks([[0, 1, 3], [1, 0, 2], [3, 2, 0]])
        _, total = tsp.held_karp(m)
        self.assertAlmostEqual(total, 6)

    def test_urutan_selalu_mulai_dan_berakhir_di_gudang(self):
        m = self.matriks([[0, 2, 9, 10], [1, 0, 6, 4],
                          [15, 7, 0, 8], [6, 3, 12, 0]])
        for fungsi in (tsp.nearest_neighbor, tsp.held_karp, tsp.baseline):
            urutan, _ = fungsi(m)
            self.assertEqual(urutan[0], 0, fungsi.__name__)
            self.assertEqual(urutan[-1], 0, fungsi.__name__)
            self.assertEqual(sorted(urutan[:-1]), [0, 1, 2, 3], fungsi.__name__)

    def test_nn_tidak_pernah_lebih_baik_dari_optimal(self):
        m = self.matriks([[0, 5, 8, 2, 9], [5, 0, 3, 7, 1],
                          [8, 3, 0, 4, 6], [2, 7, 4, 0, 5],
                          [9, 1, 6, 5, 0]])
        _, total_nn = tsp.nearest_neighbor(m)
        _, total_hk = tsp.held_karp(m)
        self.assertGreaterEqual(total_nn, total_hk - 1e-9)

    def test_total_sesuai_perhitungan_ulang(self):
        m = self.matriks([[0, 5, 8, 2], [5, 0, 3, 7],
                          [8, 3, 0, 4], [2, 7, 4, 0]])
        for fungsi in (tsp.nearest_neighbor, tsp.held_karp, tsp.baseline):
            urutan, total = fungsi(m)
            hitung_ulang = sum(m[urutan[i]][urutan[i + 1]]
                               for i in range(len(urutan) - 1))
            self.assertAlmostEqual(total, hitung_ulang, places=9,
                                   msg=fungsi.__name__)


class TestKasusBatas(unittest.TestCase):
    """Kasus batas: n = 0, 1, 2 dan kondisi ekstrem."""

    def test_n_nol_hanya_gudang(self):
        m = [[0]]
        for fungsi in (tsp.baseline, tsp.nearest_neighbor, tsp.held_karp):
            urutan, total = fungsi(m)
            self.assertEqual(urutan, [0], fungsi.__name__)
            self.assertEqual(total, 0.0, fungsi.__name__)

    def test_n_satu_satu_tujuan(self):
        m = [[0, 700], [700, 0]]
        for fungsi in (tsp.baseline, tsp.nearest_neighbor, tsp.held_karp):
            urutan, total = fungsi(m)
            self.assertEqual(urutan, [0, 1, 0], fungsi.__name__)
            self.assertAlmostEqual(total, 1400, msg=fungsi.__name__)

    def test_n_dua_dua_tujuan(self):
        m = [[0, 1, 2], [1, 0, 3], [2, 3, 0]]
        _, total_hk = tsp.held_karp(m)
        _, total_bf = bruteforce.brute_force(m)
        self.assertAlmostEqual(total_hk, total_bf)
        self.assertAlmostEqual(total_hk, 6)  # 0->1->2->0 atau 0->2->1->0

    def test_semua_jarak_sama(self):
        m = [[0 if i == j else 10 for j in range(4)] for i in range(4)]
        _, total = tsp.held_karp(m)
        self.assertAlmostEqual(total, 40)

    def test_bruteforce_dan_held_karp_sama_untuk_n_8(self):
        import random
        rnd = random.Random(42)
        m = [[0 if i == j else rnd.randint(1, 100) for j in range(9)]
             for i in range(9)]
        _, total_bf = bruteforce.brute_force(m)
        _, total_hk = tsp.held_karp(m)
        self.assertAlmostEqual(total_bf, total_hk, places=9)


class TestInputTidakValid(unittest.TestCase):
    """Masukan tidak valid harus ditolak dengan pesan yang jelas."""

    def test_kolom_kurang(self):
        fn = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                         newline="", encoding="utf-8")
        fn.write("id,nama\nA,Gudang\n")   # kolom 'tipe' hilang
        fn.close()
        try:
            with self.assertRaises(InputError) as ctx:
                Graph.dari_csv(fn.name)
            self.assertIn("tipe", str(ctx.exception))
        finally:
            os.unlink(fn.name)

    def test_file_tidak_ada(self):
        with self.assertRaises(InputError) as ctx:
            Graph.dari_csv("/tmp/tidak_ada_9999.csv")
        self.assertIn("tidak ditemukan", str(ctx.exception).lower())

    def test_bobot_negatif_ditolak(self):
        with self.assertRaises(InputError) as ctx:
            buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,-50\n")
        self.assertIn("negatif", str(ctx.exception).lower())

    def test_bobot_nan_dan_infinity_ditolak(self):
        for nilai in ("NaN", "inf", "-inf"):
            with self.subTest(nilai=nilai):
                with self.assertRaises(InputError):
                    buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", f"A,B,{nilai}\n")

    def test_simpul_tidak_dikenal(self):
        with self.assertRaises(InputError) as ctx:
            buat_graf("A,Gudang,gudang\n", "A,Z,100\n")
        self.assertIn("tidak dikenal", str(ctx.exception).lower())

    def test_id_ganda(self):
        with self.assertRaises(InputError) as ctx:
            buat_graf("A,Gudang,gudang\nA,Pos1,tujuan\n", "A,A,10\n")
        self.assertIn("ganda", str(ctx.exception).lower())

    def test_tipe_tidak_dikenal(self):
        with self.assertRaises(InputError) as ctx:
            buat_graf("A,Gudang,gudang\nB,Pos1,rumah\n", "A,B,100\n")
        self.assertIn("tipe", str(ctx.exception).lower())

    def test_jarak_bukan_angka(self):
        with self.assertRaises(InputError) as ctx:
            buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,jauh\n")
        self.assertIn("angka", str(ctx.exception).lower())

    def test_graf_terputus(self):
        with self.assertRaises(InputError) as ctx:
            buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,A,0\n")
        self.assertIn("terhubung", str(ctx.exception).lower())

    def test_simpul_asal_tidak_ada(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,100\n")
        with self.assertRaises(InputError):
            g.dijkstra("Z")

    def test_matriks_dengan_titik_tidak_ada(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,100\n")
        with self.assertRaises(InputError):
            g.matriks_jarak(["A", "Z"])

    def test_matriks_menolak_tujuan_duplikat(self):
        g = buat_graf("A,Gudang,gudang\nB,Pos1,tujuan\n", "A,B,100\n")
        with self.assertRaisesRegex(InputError, "duplikat"):
            g.matriks_jarak(["A", "B", "B"])

    def test_matriks_menolak_simpul_persimpangan(self):
        g = buat_graf(
            "A,Gudang,gudang\nB,Pos1,tujuan\nC,Simpang,persimpangan\n",
            "A,C,50\nC,B,50\n",
        )
        from main import jalankan_skenario
        with self.assertRaisesRegex(InputError, "tujuan"):
            jalankan_skenario(g, {"gudang": "A", "tujuan": ["C"]})

    def test_nearest_neighbor_tie_break_dengan_indeks_terkecil(self):
        m = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
        urutan, _ = tsp.nearest_neighbor(m)
        self.assertEqual(urutan, [0, 1, 2, 0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
