"""
bruteforce.py - TSP dengan mencoba SEMUA kemungkinan urutan.

Dipakai sebagai pembanding: kalau Dijkstra/BFS heuristik menghasilkan
jarak yang sama dengan bruteforce pada n kecil, berarti implementasinya
benar. Kompleksitas O(n!) - hanya layak untuk n <= 9.

Fungsi utama:
    bruteforce(matriks)  -> (urutan_terbaik, total_jarak)
"""

import itertools


def total_jarak(matriks, urutan):
    """Total jarak sebuah urutan rute (sudah termasuk kembali ke awal)."""
    total = 0
    for i in range(len(urutan) - 1):
        total += matriks[urutan[i]][urutan[i + 1]]
    return total


def bruteforce(matriks):
    """Cari urutan kunjungan dengan total jarak terkecil.

    Simpul 0 adalah titik awal (gudang). Semua permutasi simpul
    1..n-1 dicoba, lalu ditutup kembali ke 0.

    Return (urutan, total) dengan urutan = [0, ..., 0].
    """
    n = len(matriks)
    if n <= 1:
        return [0, 0], 0

    asal = 0
    lainnya = list(range(1, n))

    terbaik = None
    terbaik_jarak = float("inf")

    for permutasi in itertools.permutations(lainnya):
        urutan = [asal] + list(permutasi) + [asal]
        jarak = total_jarak(matriks, urutan)
        if jarak < terbaik_jarak:
            terbaik_jarak = jarak
            terbaik = urutan

    return terbaik, terbaik_jarak

