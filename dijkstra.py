"""
dijkstra.py - algoritma Dijkstra untuk jarak terpendek.

Kompleksitas: O((V + E) log V) memakai priority queue (heapq).

Fungsi utama:
    dijkstra(graf, asal)              -> dict {simpul: jarak}
    dijkstra_lintasan(graf, a, b)     -> (jarak, [lintasan])
"""

import heapq


def dijkstra(graf, asal):
    """Jarak terpendek dari `asal` ke semua simpul lain.

    Return dict {simpul: jarak_meter}. Simpul yang tidak terjangkau
    tidak dimasukkan ke hasil.
    """
    if asal not in graf:
        raise ValueError(f"Simpul asal tidak ada di graf: {asal}")

    jarak = {asal: 0}
    antrean = [(0, asal)]

    while antrean:
        sekarang, simpul = heapq.heappop(antrean)

        # lewati entri basi (sudah pernah diproses dengan jarak lebih kecil)
        if sekarang > jarak.get(simpul, float("inf")):
            continue

        for tetangga, bobot in graf[simpul].items():
            baru = sekarang + bobot
            if baru < jarak.get(tetangga, float("inf")):
                jarak[tetangga] = baru
                heapq.heappush(antrean, (baru, tetangga))

    return jarak


def dijkstra_penuh(graf, asal):
    """Sekali jalan Dijkstra, kembalikan (jarak, asal_mula) untuk lintasan.

    asal_mula[simpul] = simpul sebelumnya pada rute terpendek.
    """
    if asal not in graf:
        raise ValueError(f"Simpul asal tidak ada di graf: {asal}")

    jarak = {asal: 0}
    asal_mula = {}
    antrean = [(0, asal)]

    while antrean:
        sekarang, simpul = heapq.heappop(antrean)
        if sekarang > jarak.get(simpul, float("inf")):
            continue

        for tetangga, bobot in graf[simpul].items():
            baru = sekarang + bobot
            if baru < jarak.get(tetangga, float("inf")):
                jarak[tetangga] = baru
                asal_mula[tetangga] = simpul
                heapq.heappush(antrean, (baru, tetangga))

    return jarak, asal_mula


def dijkstra_lintasan(graf, asal, tujuan):
    """Jarak terpendek asal -> tujuan beserta daftar simpul yang dilalui.

    Return (jarak, [simpul...]). Kalau tujuan tidak terjangkau,
    kembalikan (inf, []).
    """
    if tujuan not in graf:
        raise ValueError(f"Simpul tujuan tidak ada di graf: {tujuan}")

    jarak, asal_mula = dijkstra_penuh(graf, asal)
    if tujuan not in jarak:
        return float("inf"), []

    lintasan = []
    sekarang = tujuan
    while sekarang != asal:
        lintasan.append(sekarang)
        sekarang = asal_mula[sekarang]
    lintasan.append(asal)
    lintasan.reverse()

    return jarak[tujuan], lintasan


def matriks_jarak(graf, titik):
    """Matriks jarak terpendek antar `titik` (pakai Dijkstra).

    Cukup n kali Dijkstra (bukan n^2), karena sekali jalan sudah
    memberi jarak ke semua simpul.

    Return matriks n x n, matriks[i][j] = jarak dari titik[i] ke titik[j].
    """
    n = len(titik)
    matriks = [[0] * n for _ in range(n)]
    for i, asal in enumerate(titik):
        jarak = dijkstra(graf, asal)
        for j, tujuan in enumerate(titik):
            if i != j:
                matriks[i][j] = jarak.get(tujuan, float("inf"))
    return matriks

