"""
dijkstra.py - algoritma Dijkstra + pemuatan graf jalan dari CSV.

Kompleksitas Dijkstra: O((V + E) log V) memakai priority queue (heapq).

Kelas Graph:
    Graph.dari_csv()              baca data/nodes.csv & data/edges.csv
    Graph.dijkstra(asal)          dict {simpul: jarak meter}
    Graph.lintasan(asal, tujuan)  (jarak, [simpul...])
    Graph.matriks_jarak(titik)    matriks n x n hasil Dijkstra
"""

import csv
import heapq
import math
import os

FOLDER_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

TIPE_VALID = {"gudang", "tujuan", "persimpangan"}
KOLOM_NODES = ["id", "nama", "tipe"]
KOLOM_EDGES = ["asal", "tujuan", "jarak_meter"]


class InputError(ValueError):
    """CSV tidak valid: kolom kurang, bobot negatif, graf terputus, dll."""


class Graph:
    def __init__(self):
        self.nama = {}    # id -> nama landmark
        self.tipe = {}    # id -> gudang / tujuan / persimpangan
        self.adj = {}     # id -> {tetangga: jarak_meter}

    # ------------------------------------------------------------------
    # pemuatan data
    # ------------------------------------------------------------------
    @staticmethod
    def _baca_csv(path, kolom_wajib):
        if not os.path.exists(path):
            raise InputError(f"File tidak ditemukan: {path}")
        with open(path, newline="", encoding="utf-8") as f:
            pembaca = csv.DictReader(f)
            if pembaca.fieldnames is None:
                raise InputError(f"File kosong: {path}")
            kurang = [k for k in kolom_wajib if k not in pembaca.fieldnames]
            if kurang:
                raise InputError(f"Kolom {kurang} tidak ada di {os.path.basename(path)}")
            return list(pembaca)

    @classmethod
    def dari_csv(cls, file_nodes=None, file_edges=None):
        file_nodes = file_nodes or os.path.join(FOLDER_DATA, "nodes.csv")
        file_edges = file_edges or os.path.join(FOLDER_DATA, "edges.csv")

        g = cls()

        for baris in cls._baca_csv(file_nodes, KOLOM_NODES):
            nid = (baris["id"] or "").strip()
            if not nid:
                raise InputError("Ada baris nodes tanpa id")
            if nid in g.nama:
                raise InputError(f"Id simpul ganda: {nid}")
            tipe = (baris["tipe"] or "").strip().lower()
            if tipe not in TIPE_VALID:
                raise InputError(f"Tipe tidak dikenal '{tipe}' pada {nid}")
            g.nama[nid] = (baris["nama"] or nid).strip()
            g.tipe[nid] = tipe
            g.adj.setdefault(nid, {})

        jumlah_ruas = 0
        for baris in cls._baca_csv(file_edges, KOLOM_EDGES):
            a = (baris["asal"] or "").strip()
            b = (baris["tujuan"] or "").strip()
            if a not in g.adj or b not in g.adj:
                raise InputError(f"Sisi menunjuk simpul tidak dikenal: {a}-{b}")
            if a == b:
                continue  # self-loop tidak berguna untuk TSP
            try:
                jarak = float(baris["jarak_meter"])
            except (TypeError, ValueError):
                raise InputError(f"jarak_meter bukan angka pada sisi {a}-{b}")
            if not math.isfinite(jarak):
                raise InputError(f"Bobot harus finite pada sisi {a}-{b}")
            if jarak < 0:
                raise InputError(f"Bobot negatif pada sisi {a}-{b} (Dijkstra butuh >= 0)")
            lama = g.adj[a].get(b)
            if lama is None or jarak < lama:
                g.adj[a][b] = jarak
            lama = g.adj[b].get(a)
            if lama is None or jarak < lama:
                g.adj[b][a] = jarak
            jumlah_ruas += 1

        if not g.adj:
            raise InputError("Graf kosong")

        g._validasi_terhubung()
        g.jumlah_ruas = jumlah_ruas
        return g

    def _validasi_terhubung(self):
        """Graf harus terhubung, kalau tidak TSP tidak punya solusi."""
        awal = next(iter(self.adj))
        terlihat = {awal}
        tumpukan = [awal]
        while tumpukan:
            n = tumpukan.pop()
            for t in self.adj[n]:
                if t not in terlihat:
                    terlihat.add(t)
                    tumpukan.append(t)
        if len(terlihat) != len(self.adj):
            hilang = sorted(set(self.adj) - terlihat)
            raise InputError(f"Graf tidak terhubung, simpul terpisah: {hilang}")


    # ------------------------------------------------------------------
    # Dijkstra
    # ------------------------------------------------------------------
    def dijkstra(self, asal):
        """Jarak terpendek dari `asal` ke semua simpul."""
        jarak, _ = self.dijkstra_penuh(asal)
        return jarak

    def dijkstra_penuh(self, asal):
        """Sekali jalan Dijkstra: (jarak, sebelum) untuk rekonstruksi lintasan."""
        if asal not in self.adj:
            raise InputError(f"Simpul asal tidak ada: {asal}")

        jarak = {n: float("inf") for n in self.adj}
        jarak[asal] = 0.0
        sebelum = {n: None for n in self.adj}
        antrean = [(0.0, asal)]
        selesai = set()

        while antrean:
            d, n = heapq.heappop(antrean)
            if n in selesai:
                continue
            selesai.add(n)
            for tetangga, bobot in self.adj[n].items():
                baru = d + bobot
                if baru < jarak[tetangga]:
                    jarak[tetangga] = baru
                    sebelum[tetangga] = n
                    heapq.heappush(antrean, (baru, tetangga))
        return jarak, sebelum

    @staticmethod
    def _rekonstruksi(sebelum, tujuan):
        """Telusuri balik dari tujuan ke asal, lalu balikkan urutannya."""
        lintasan = []
        n = tujuan
        while n is not None:
            lintasan.append(n)
            n = sebelum[n]
        lintasan.reverse()
        return lintasan

    def lintasan(self, asal, tujuan):
        """Jarak terpendek + daftar simpul yang dilalui."""
        if asal not in self.adj or tujuan not in self.adj:
            raise InputError("Simpul asal/tujuan tidak ada")
        jarak, sebelum = self.dijkstra_penuh(asal)
        if jarak[tujuan] == float("inf"):
            return float("inf"), []
        return jarak[tujuan], self._rekonstruksi(sebelum, tujuan)

    def matriks_jarak(self, titik):
        """Matriks jarak terpendek antar `titik` (n kali Dijkstra, bukan n^2).

        Return: (matriks, jalur)
            matriks[i][j] = jarak meter
            jalur[(i, j)] = daftar simpul lintasan
        """
        if len(set(titik)) != len(titik):
            raise InputError("Daftar titik mengandung simpul duplikat")
        for t in titik:
            if t not in self.adj:
                raise InputError(f"Titik tidak ada di graf: {t}")
        n = len(titik)
        matriks = [[0.0] * n for _ in range(n)]
        jalur = {}
        for i, a in enumerate(titik):
            sekaligus, sebelum = self.dijkstra_penuh(a)
            for j, b in enumerate(titik):
                if i == j:
                    continue
                matriks[i][j] = sekaligus[b]
                jalur[(i, j)] = self._rekonstruksi(sebelum, b)
        return matriks, jalur

    def simpul_tipe(self, tipe):
        """Daftar simpul dengan tipe tertentu (gudang/tujuan/persimpangan)."""
        return [n for n, t in self.tipe.items() if t == tipe]
