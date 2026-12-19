"""
bruteforce.py - TSP dengan mencoba SEMUA permutasi (acuan optimal).

Dipakai untuk kriteria keberhasilan #1: Held-Karp harus sama dengan
brute force pada dataset kecil (n <= 8). Kompleksitas O(n!), jadi
hanya untuk pengujian, bukan untuk eksperimen ukuran besar.

Fungsi utama:
    total_jarak(matriks, urutan)  -> total jarak satu urutan
    brute_force(matriks)          -> (urutan_terbaik, total)
"""

import itertools


def total_jarak(matriks, urutan):
    """Total jarak sebuah urutan rute (sudah termasuk kembali ke awal)."""
    total = 0.0
    for i in range(len(urutan) - 1):
        total += matriks[urutan[i]][urutan[i + 1]]
    return total


def brute_force(matriks):
    """Cari urutan kunjungan dengan total jarak terkecil.

    Simpul 0 adalah gudang. Semua permutasi simpul 1..n-1 dicoba,
    lalu ditutup kembali ke 0.

    Return (urutan, total) dengan urutan = [0, ..., 0].
    """
    n = len(matriks)
    if n == 0:
        return [], 0.0
    if n == 1:
        return [0], 0.0

    terbaik = [0, 0]
    terbaik_jarak = float("inf")

    for permutasi in itertools.permutations(range(1, n)):
        urutan = [0] + list(permutasi) + [0]
        jarak = total_jarak(matriks, urutan)
        if jarak < terbaik_jarak:
            terbaik_jarak = jarak
            terbaik = urutan

    return terbaik, terbaik_jarak
