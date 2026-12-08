"""
test_algoritma.py - uji kebenaran Dijkstra & bruteforce.

Cara jalan:
    python3 test_algoritma.py
    python3 -m unittest test_algoritma -v
"""

import unittest

import bruteforce
import dijkstra
import graf


class TestDijkstra(unittest.TestCase):
    """Dijkstra harus memberi jarak terpendek, bukan sembarang jalur."""

    def test_graf_kecil_pilih_jalur_memutar(self):
        # A-B=100, B-C=50, A-C=1000. Rute benar A->B->C = 150, bukan 1000.
        g = {
            "A": {"B": 100, "C": 1000},
            "B": {"A": 100, "C": 50},
            "C": {"B": 50, "A": 1000},
        }
        hasil = dijkstra.dijkstra(g, "A")
        self.assertEqual(hasil["B"], 100)
        self.assertEqual(hasil["C"], 150)

    def test_lintasan_benar(self):
        g = {
            "A": {"B": 100, "C": 1000},
            "B": {"A": 100, "C": 50},
            "C": {"B": 50, "A": 1000},
        }
        jarak, lintasan = dijkstra.dijkstra_lintasan(g, "A", "C")
        self.assertEqual(jarak, 150)
        self.assertEqual(lintasan, ["A", "B", "C"])

    def test_asal_ke_dirinya_nol(self):
        g = graf.buat_graf()
        jarak, lintasan = dijkstra.dijkstra_lintasan(g, "N00", "N00")
        self.assertEqual(jarak, 0)
        self.assertEqual(lintasan, ["N00"])

    def test_simpul_tidak_ada_error(self):
        g = graf.buat_graf()
        with self.assertRaises(ValueError):
            dijkstra.dijkstra(g, "TIDAK_ADA")

    def test_jarak_simetris(self):
        # graf tidak berarah -> jarak A->B harus sama dengan B->A
        g = graf.buat_graf()
        maju = dijkstra.dijkstra(g, "N00")
        balik = dijkstra.dijkstra(g, "N18")
        self.assertEqual(maju["N18"], balik["N00"])

    def test_semua_simpul_terjangkau(self):
        g = graf.buat_graf()
        hasil = dijkstra.dijkstra(g, "N00")
        self.assertEqual(len(hasil), len(graf.SIMPUL))

    def test_jarak_tidak_negatif(self):
        g = graf.buat_graf()
        hasil = dijkstra.dijkstra(g, "N00")
        for nid, jarak in hasil.items():
            self.assertGreaterEqual(jarak, 0, f"jarak negatif di {nid}")

    def test_segitiga(self):
        # jarak langsung tidak boleh lebih besar dari jalur lewat perantara
        g = graf.buat_graf()
        semua = dijkstra.dijkstra(g, "N00")
        lewat = semua["N12"] + dijkstra.dijkstra(g, "N12")["N18"]
        self.assertLessEqual(semua["N18"], lewat)


class TestBruteforce(unittest.TestCase):
    """Bruteforce jadi acuan: hasilnya harus benar-benar minimum."""

    def test_tiga_titik(self):
        # urutan optimal dari A: A-B (1) + B-C (2) + C-A (3) = 6
        m = [
            [0, 1, 3],
            [1, 0, 2],
            [3, 2, 0],
        ]
        urutan, total = bruteforce.bruteforce(m)
        self.assertEqual(total, 6)
        self.assertEqual(urutan[0], 0)
        self.assertEqual(urutan[-1], 0)
        self.assertEqual(len(urutan), 4)

    def test_beda_urutan_berbeda_jarak(self):
        # matriks asimetris: urutan sangat menentukan
        m = [
            [0, 1, 10],
            [10, 0, 1],
            [1, 10, 0],
        ]
        urutan, total = bruteforce.bruteforce(m)
        self.assertEqual(total, 3)          # 0->1->2->0 = 1+1+1
        self.assertEqual(urutan, [0, 1, 2, 0])

    def test_total_jarak_benar(self):
        m = [
            [0, 5, 9],
            [5, 0, 3],
            [9, 3, 0],
        ]
        self.assertEqual(bruteforce.total_jarak(m, [0, 1, 2, 0]), 17)
        self.assertEqual(bruteforce.total_jarak(m, [0, 2, 1, 0]), 17)

    def test_matriks_nyata_dari_dijkstra(self):
        # pakai data asli: bruteforce harus sepakat dengan dirinya sendiri
        g = graf.buat_graf()
        titik = ["N00", "N01", "N02", "N05"]
        m = dijkstra.matriks_jarak(g, titik)
        urutan, total = bruteforce.bruteforce(m)
        self.assertEqual(urutan[0], 0)
        self.assertEqual(urutan[-1], 0)
        self.assertAlmostEqual(bruteforce.total_jarak(m, urutan), total)


class TestDataGraf(unittest.TestCase):
    """Data graf harus konsisten."""

    def test_graf_tidak_berarah(self):
        g = graf.buat_graf()
        for a, tetangga in g.items():
            for b, jarak in tetangga.items():
                self.assertIn(a, g[b], f"{a}-{b} hanya satu arah")
                self.assertEqual(g[b][a], jarak, f"bobot {a}-{b} tidak simetris")

    def test_semua_ruas_merujuk_simpul_valid(self):
        for a, b, _ in graf.RUAS:
            self.assertIn(a, graf.SIMPUL)
            self.assertIn(b, graf.SIMPUL)

    def test_tidak_ada_bobot_negatif(self):
        for a, b, jarak in graf.RUAS:
            self.assertGreater(jarak, 0, f"ruas {a}-{b} jarak tidak masuk akal")

    def test_tidak_ada_self_loop(self):
        for a, b, _ in graf.RUAS:
            self.assertNotEqual(a, b, f"self-loop di {a}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

