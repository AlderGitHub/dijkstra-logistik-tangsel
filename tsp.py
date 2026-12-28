"""
tsp.py - tiga cara menyelesaikan urutan kunjungan kurir (TSP).

    baseline(matriks)          urutan apa adanya sesuai file input (pembanding)
    nearest_neighbor(matriks)  heuristik Greedy, O(n^2), tidak dijamin optimal
    held_karp(matriks)         Dynamic Programming bitmask, O(n^2 * 2^n), optimal

Konvensi matriks: simpul 0 = GUDANG, 1..n-1 = titik tujuan.
Semua fungsi mengembalikan (urutan, total) dengan
    urutan = [0, ..., 0]  (berangkat dari gudang & kembali ke gudang)
    total  = total jarak meter
"""

import itertools


def panjang_tour(matriks, urutan):
    """Total jarak sebuah urutan (urutan sudah termasuk kembali ke gudang)."""
    total = 0.0
    for i in range(len(urutan) - 1):
        total += matriks[urutan[i]][urutan[i + 1]]
    return total


# ---------------------------------------------------------------------------
# 1. BASELINE - urutan sesuai file input (0, 1, 2, ..., n-1, 0)
# ---------------------------------------------------------------------------
def baseline(matriks):
    """Urutan apa adanya, sebagai pembanding 'tanpa optimasi'."""
    n = len(matriks)
    if n <= 1:
        return [0], 0.0
    urutan = list(range(n)) + [0]
    return urutan, panjang_tour(matriks, urutan)


# ---------------------------------------------------------------------------
# 2. NEAREST NEIGHBOR - Greedy
# ---------------------------------------------------------------------------
def nearest_neighbor(matriks):
    """Pilih tetangga terdekat; seri jarak dipecahkan dengan indeks terkecil.

    Tie-breaking deterministik mengikuti urutan kolom matriks. Kompleksitas O(n^2).
    """
    n = len(matriks)
    if n <= 1:
        return [0], 0.0

    belum = set(range(1, n))
    urutan = [0]
    sekarang = 0

    while belum:
        berikut = min(belum, key=lambda j: (matriks[sekarang][j], j))
        urutan.append(berikut)
        belum.remove(berikut)
        sekarang = berikut

    urutan.append(0)
    return urutan, panjang_tour(matriks, urutan)


# ---------------------------------------------------------------------------
# 3. HELD-KARP - Dynamic Programming bitmask (optimal)
# ---------------------------------------------------------------------------
def held_karp(matriks):
    """TSP eksak via DP bitmask.

    dp[mask][j] = total jarak minimum dari gudang (0), mengunjungi
    semua simpul di `mask`, dan berakhir di simpul j.

    Langkah:
      1. isi tabel dp untuk semua subset
      2. cari simpul akhir terbaik setelah semua titik dikunjungi
      3. telusuri balik untuk membentuk urutan

    Return (urutan, total) - urutan selalu diawali & diakhiri 0.
    """
    n = len(matriks)
    if n <= 1:
        return [0], 0.0

    penuh = (1 << n) - 1
    tak_hingga = float("inf")

    # dp[mask][j], sebelum[mask][j] = simpul asal menuju j
    dp = [[tak_hingga] * n for _ in range(1 << n)]
    sebelum = [[None] * n for _ in range(1 << n)]
    dp[1][0] = 0.0  # berangkat dari gudang

    for mask in range(1 << n):
        if not (mask & 1):      # subset harus memuat gudang
            continue
        for j in range(n):
            if dp[mask][j] == tak_hingga:
                continue
            for k in range(1, n):
                if mask & (1 << k):     # sudah dikunjungi
                    continue
                topeng_baru = mask | (1 << k)
                baru = dp[mask][j] + matriks[j][k]
                if baru < dp[topeng_baru][k]:
                    dp[topeng_baru][k] = baru
                    sebelum[topeng_baru][k] = j

    # pilih simpul akhir terbaik, lalu tutup kembali ke gudang
    akhir = None
    terbaik = tak_hingga
    for j in range(1, n):
        kandidat = dp[penuh][j] + matriks[j][0]
        if kandidat < terbaik:
            terbaik = kandidat
            akhir = j

    if akhir is None:           # hanya ada gudang
        return [0], 0.0

    # telusuri balik
    urutan = []
    mask = penuh
    sekarang = akhir
    while sekarang is not None:
        urutan.append(sekarang)
        asal = sebelum[mask][sekarang]
        mask &= ~(1 << sekarang)
        sekarang = asal
    urutan.reverse()
    urutan.append(0)

    return urutan, terbaik


# ---------------------------------------------------------------------------
# pembantu untuk laporan
# ---------------------------------------------------------------------------
def ukur(func, matriks):
    """Jalankan func, kembalikan (urutan, total, waktu_detik)."""
    import time
    mulai = time.perf_counter()
    urutan, total = func(matriks)
    selesai = time.perf_counter()
    return urutan, total, selesai - mulai


def gap_persen(total, acuan):
    """Selisih relatif terhadap acuan dalam persen."""
    if acuan == 0:
        return 0.0
    return (total - acuan) / acuan * 100.0


def penghematan_persen(total_baseline, total_baru):
    """Penghematan relatif terhadap baseline dalam persen."""
    if total_baseline == 0:
        return 0.0
    return (total_baseline - total_baru) / total_baseline * 100.0
