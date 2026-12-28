#!/usr/bin/env python3
"""
main.py - eksperimen D01: perbandingan Dijkstra + Greedy vs Dynamic Programming.

    python3 main.py              jalankan semua skenario (tabel + grafik)
    python3 main.py uji          jalankan unit test
    python3 main.py rute S15     tampilkan rute detail satu skenario
    python3 main.py --tanpa-grafik   lewati pembuatan PNG

Hasil:
    bukti/hasil.csv     tabel perbandingan semua skenario
    bukti/grafik.png    grafik jarak & waktu (kalau matplotlib tersedia)
"""

import csv
import os
import subprocess
import sys

import bruteforce
import tsp
from dijkstra import Graph, InputError

AKAR = os.path.dirname(os.path.abspath(__file__))
FOLDER_DATA = os.path.join(AKAR, "data")
FOLDER_BUKTI = os.path.join(AKAR, "bukti")
FILE_DELIVERIES = os.path.join(FOLDER_DATA, "deliveries.csv")


# ---------------------------------------------------------------------------
# membaca skenario
# ---------------------------------------------------------------------------
def baca_skenario():
    """Baca data/deliveries.csv -> daftar {scenario, gudang, tujuan}."""
    if not os.path.exists(FILE_DELIVERIES):
        raise InputError(f"File tidak ditemukan: {FILE_DELIVERIES}")

    hasil = []
    with open(FILE_DELIVERIES, newline="", encoding="utf-8") as f:
        pembaca = csv.DictReader(f)
        for kolom in ("scenario", "gudang", "tujuan"):
            if kolom not in (pembaca.fieldnames or []):
                raise InputError(f"Kolom '{kolom}' tidak ada di deliveries.csv")
        for baris in pembaca:
            kode = (baris["scenario"] or "").strip()
            gudang = (baris["gudang"] or "").strip()
            mentah = (baris["tujuan"] or "").strip()
            tujuan = [t.strip() for t in mentah.split(";") if t.strip()]
            if not kode or not gudang:
                raise InputError("Baris deliveries.csv tanpa scenario/gudang")
            hasil.append({"scenario": kode, "gudang": gudang, "tujuan": tujuan})

    if not hasil:
        raise InputError("deliveries.csv kosong")
    return hasil


# ---------------------------------------------------------------------------
# menjalankan satu skenario
# ---------------------------------------------------------------------------
def jalankan_skenario(g, skenario):
    """Hitung baseline, Nearest Neighbor, dan Held-Karp untuk satu skenario."""
    titik = [skenario["gudang"]] + skenario["tujuan"]
    n = len(skenario["tujuan"])

    if g.tipe[titik[0]] != "gudang":
        raise InputError(f"Titik awal harus gudang: {titik[0]}")
    for tujuan in titik[1:]:
        if g.tipe[tujuan] != "tujuan":
            raise InputError(f"Titik layanan harus bertipe tujuan: {tujuan}")

    matriks, _ = g.matriks_jarak(titik)

    _, total_baseline, waktu_baseline = tsp.ukur(tsp.baseline, matriks)
    _, total_nn, waktu_nn = tsp.ukur(tsp.nearest_neighbor, matriks)
    _, total_hk, waktu_hk = tsp.ukur(tsp.held_karp, matriks)

    return {
        "scenario": skenario["scenario"],
        "n": n,
        "baseline_m": total_baseline,
        "nn_m": total_nn,
        "hk_m": total_hk,
        "t_baseline_s": waktu_baseline,
        "t_nn_s": waktu_nn,
        "t_hk_s": waktu_hk,
        "gap_nn_persen": tsp.gap_persen(total_nn, total_hk),
        "hemat_nn_persen": tsp.penghematan_persen(total_baseline, total_nn),
        "hemat_hk_persen": tsp.penghematan_persen(total_baseline, total_hk),
    }


KOLOM_HASIL = [
    "scenario", "n", "baseline_m", "nn_m", "hk_m",
    "t_baseline_s", "t_nn_s", "t_hk_s",
    "gap_nn_persen", "hemat_nn_persen", "hemat_hk_persen",
]


def tulis_csv(baris):
    os.makedirs(FOLDER_BUKTI, exist_ok=True)
    path = os.path.join(FOLDER_BUKTI, "hasil.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=KOLOM_HASIL, lineterminator="\n")
        penulis.writeheader()
        for b in baris:
            penulis.writerow({k: (round(b[k], 6) if isinstance(b[k], float) else b[k])
                              for k in KOLOM_HASIL})
    return path


def tulis_matriks_jarak(g, titik):
    """Simpan matriks jarak terpendek antar gudang dan semua tujuan utama."""
    matriks, _ = g.matriks_jarak(titik)
    os.makedirs(FOLDER_BUKTI, exist_ok=True)
    path = os.path.join(FOLDER_BUKTI, "matriks_jarak.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.writer(f, lineterminator="\n")
        penulis.writerow(["titik"] + titik)
        for i, nama_titik in enumerate(titik):
            penulis.writerow([nama_titik] + [round(nilai, 6)
                                             for nilai in matriks[i]])
    return path



# ---------------------------------------------------------------------------
# tampilan tabel
# ---------------------------------------------------------------------------
def cetak_tabel(baris):
    print(f"{'Skenario':<9}{'n':>3}{'Baseline':>11}{'NN (Greedy)':>14}"
          f"{'Held-Karp':>12}{'Gap NN':>9}{'Hemat NN':>10}{'Wkt HK':>10}")
    print("-" * 78)
    for b in baris:
        print(f"{b['scenario']:<9}{b['n']:>3}{b['baseline_m']:>11,.0f}"
              f"{b['nn_m']:>14,.0f}{b['hk_m']:>12,.0f}"
              f"{b['gap_nn_persen']:>8.1f}%{b['hemat_nn_persen']:>9.1f}%"
              f"{b['t_hk_s'] * 1000:>9.2f}ms")


def ringkasan(baris):
    """Rata-rata gap & penghematan (hanya skenario n >= 1)."""
    dipakai = [b for b in baris if b["n"] >= 1]
    if not dipakai:
        return None, None
    gap = sum(b["gap_nn_persen"] for b in dipakai) / len(dipakai)
    hemat = sum(b["hemat_nn_persen"] for b in dipakai) / len(dipakai)
    return gap, hemat


def cek_anomali(baris):
    """Kriteria #1 & #4: HK tidak boleh kalah dari baseline, NN tidak boleh
    lebih baik dari optimal."""
    masalah = []
    for b in baris:
        if b["hk_m"] > b["baseline_m"] + 1e-6:
            masalah.append(f"{b['scenario']}: Held-Karp ({b['hk_m']:.0f}) "
                           f"lebih buruk dari baseline ({b['baseline_m']:.0f})")
        if b["nn_m"] < b["hk_m"] - 1e-6:
            masalah.append(f"{b['scenario']}: NN ({b['nn_m']:.0f}) lebih baik "
                           f"dari optimal ({b['hk_m']:.0f}) - tidak mungkin")
        if b["gap_nn_persen"] < -1e-6:
            masalah.append(f"{b['scenario']}: gap NN negatif")
    return masalah


# ---------------------------------------------------------------------------
# grafik (opsional)
# ---------------------------------------------------------------------------
def buat_grafik(baris):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib tidak terpasang, grafik dilewati)")
        return None

    dipakai = [b for b in baris if b["n"] >= 1]
    if not dipakai:
        return None

    n = [b["n"] for b in dipakai]
    label = [b["scenario"] for b in dipakai]

    gambar, (kiri, kanan) = plt.subplots(1, 2, figsize=(13, 5))

    lebar = 0.26
    posisi = list(range(len(n)))
    kiri.bar([p - lebar for p in posisi],
             [b["baseline_m"] / 1000 for b in dipakai],
             lebar, label="Baseline (urutan input)")
    kiri.bar(posisi, [b["nn_m"] / 1000 for b in dipakai],
             lebar, label="Nearest Neighbor (Greedy)")
    kiri.bar([p + lebar for p in posisi],
             [b["hk_m"] / 1000 for b in dipakai],
             lebar, label="Held-Karp (optimal)")
    kiri.set_xlabel("Skenario")
    kiri.set_ylabel("Total jarak (km)")
    kiri.set_title("Total jarak tempuh per skenario")
    kiri.set_xticks(posisi)
    kiri.set_xticklabels(label)
    kiri.legend(fontsize=8)
    kiri.grid(axis="y", alpha=0.3)

    kanan.plot(n, [max(b["t_nn_s"], 1e-7) * 1000 for b in dipakai],
               "o-", label="Nearest Neighbor")
    kanan.plot(n, [max(b["t_hk_s"], 1e-7) * 1000 for b in dipakai],
               "s-", label="Held-Karp")
    kanan.set_xlabel("Jumlah titik tujuan (n)")
    kanan.set_ylabel("Waktu eksekusi (ms, skala log)")
    kanan.set_yscale("log")
    kanan.set_title("Pertumbuhan waktu: Greedy vs DP")
    kanan.legend(fontsize=8)
    kanan.grid(alpha=0.3)

    gambar.tight_layout()
    os.makedirs(FOLDER_BUKTI, exist_ok=True)
    path = os.path.join(FOLDER_BUKTI, "grafik.png")
    gambar.savefig(path, dpi=130)
    plt.close(gambar)
    return path



# ---------------------------------------------------------------------------
# rute detail satu skenario
# ---------------------------------------------------------------------------
def tampil_rute(g, skenario):
    """Tampilkan urutan NN & Held-Karp beserta jalan yang dilalui."""
    titik = [skenario["gudang"]] + skenario["tujuan"]
    matriks, jalur = g.matriks_jarak(titik)

    urutan_nn, total_nn = tsp.nearest_neighbor(matriks)
    urutan_hk, total_hk = tsp.held_karp(matriks)

    print(f"\nSkenario {skenario['scenario']} (n={len(skenario['tujuan'])})")
    print(f"Gudang: {skenario['gudang']} - {g.nama[skenario['gudang']]}\n")

    for judul, urutan, total in (("Nearest Neighbor", urutan_nn, total_nn),
                                 ("Held-Karp (optimal)", urutan_hk, total_hk)):
        print(f"{judul}: {total / 1000:.2f} km")
        for i in range(len(urutan) - 1):
            a, b = urutan[i], urutan[i + 1]
            lewat = " -> ".join(g.nama[s] for s in jalur[(a, b)])
            print(f"   {i + 1}. {lewat}  ({matriks[a][b] / 1000:.2f} km)")
        print()


# ---------------------------------------------------------------------------
# kriteria #1: Held-Karp vs brute force pada dataset kecil
# ---------------------------------------------------------------------------
def uji_held_karp_vs_bruteforce():
    """Held-Karp harus sama dengan brute force pada minimal 5 dataset kecil."""
    import random

    print("\n" + "=" * 70)
    print(" KRITERIA #1: Held-Karp vs Brute Force (n <= 8)")
    print("=" * 70)

    def matriks_acak(n, seed):
        rnd = random.Random(seed)
        m = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    m[i][j] = rnd.randint(1, 100)
        return m

    jumlah = 0
    for n in range(2, 9):
        for seed in range(5):
            m = matriks_acak(n, seed)
            _, total_bf = bruteforce.brute_force(m)
            _, total_hk = tsp.held_karp(m)
            if abs(total_bf - total_hk) > 1e-9:
                print(f"  GAGAL n={n} seed={seed}: {total_bf} vs {total_hk}")
                return False
            jumlah += 1

    m = [[0, 1, 3], [1, 0, 2], [3, 2, 0]]
    _, total_hk = tsp.held_karp(m)
    if abs(total_hk - 6) > 1e-9:
        print(f"  GAGAL hitungan manual: 6 vs {total_hk}")
        return False

    print(f"  {jumlah} dataset acak + 1 hitungan manual: SEMUA SAMA")
    return True


# ---------------------------------------------------------------------------
# kriteria #2: Dijkstra vs hitungan manual
# ---------------------------------------------------------------------------
def uji_dijkstra_manual():
    """Dijkstra harus sama dengan hitungan manual pada graf kecil."""
    import tempfile

    print("\n" + "=" * 70)
    print(" KRITERIA #2: Dijkstra vs Hitungan Manual")
    print("=" * 70)

    nodes = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                       newline="", encoding="utf-8")
    nodes.write("id,nama,tipe\nA,Gudang,gudang\nB,Pos1,tujuan\nC,Pos2,tujuan\n")
    nodes.close()

    edges = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False,
                                        newline="", encoding="utf-8")
    edges.write("asal,tujuan,jarak_meter\nA,B,100\nB,C,50\nA,C,1000\n")
    edges.close()

    try:
        g = Graph.dari_csv(nodes.name, edges.name)
        uji = [
            ("A->B langsung", g.dijkstra("A")["B"], 100),
            ("A->C lewat B (bukan langsung)", g.dijkstra("A")["C"], 150),
            ("B->C", g.dijkstra("B")["C"], 50),
        ]
        semua_benar = True
        for nama_uji, hasil, harapan in uji:
            benar = abs(hasil - harapan) < 1e-9
            semua_benar = semua_benar and benar
            print(f"  {nama_uji:<32} hasil={hasil:>6.0f}  harapan={harapan:>5.0f}  "
                  f"{'OK' if benar else 'SALAH'}")

        _, lintasan = g.lintasan("A", "C")
        benar = lintasan == ["A", "B", "C"]
        semua_benar = semua_benar and benar
        print(f"  {'lintasan A->C':<32} {lintasan}  {'OK' if benar else 'SALAH'}")
        return semua_benar
    finally:
        os.unlink(nodes.name)


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def jalankan_eksperimen(tanpa_grafik=False):
    print("=" * 78)
    print(" EKSPERIMEN D01 - Greedy vs Dynamic Programming + Dijkstra")
    print(" Graf jalan Tangerang Selatan")
    print("=" * 78)

    g = Graph.dari_csv()
    print(f"\nGraf: {len(g.adj)} simpul, {g.jumlah_ruas} sisi")
    print(f"Gudang: {', '.join(g.simpul_tipe('gudang'))}")

    skenario = baca_skenario()
    print(f"Skenario: {len(skenario)} (n = "
          f"{', '.join(str(len(s['tujuan'])) for s in skenario)})\n")

    baris = []
    for s in skenario:
        print(f"  menjalankan {s['scenario']} (n={len(s['tujuan'])}) ...", flush=True)
        baris.append(jalankan_skenario(g, s))

    print()
    cetak_tabel(baris)

    gap, hemat = ringkasan(baris)
    print("-" * 78)
    print(f"Rata-rata gap NN terhadap optimal : {gap:.1f}%  (target <= 20%)")
    print(f"Rata-rata penghematan NN          : {hemat:.1f}%  (target >= 15%)")

    # kriteria #5
    waktu_maks = max(b["t_hk_s"] for b in baris if b["n"] == 15) if any(
        b["n"] == 15 for b in baris) else 0
    print(f"Waktu Held-Karp pada n=15         : {waktu_maks * 1000:.1f} ms "
          f"(target <= 10 detik)")

    # kriteria #3 & #4
    print(f"Kriteria #3 (hemat >= 15%)        : "
          f"{'LULUS' if hemat >= 15 else 'BELUM'}")
    print(f"Kriteria #4 (gap <= 20%)          : "
          f"{'LULUS' if gap <= 20 else 'BELUM'}")
    print(f"Kriteria #5 (waktu <= 10 s)       : "
          f"{'LULUS' if waktu_maks <= 10 else 'BELUM'}")

    masalah = cek_anomali(baris)
    if masalah:
        print("\nANOMALI:")
        for m in masalah:
            print(f"  - {m}")
    else:
        print("\nTidak ada anomali (optimal <= baseline, NN >= optimal).")

    path_csv = tulis_csv(baris)
    print(f"\nTabel disimpan : {path_csv}")

    tujuan_utama = skenario[-1]["tujuan"]
    titik_utama = [skenario[-1]["gudang"]] + tujuan_utama
    path_matriks = tulis_matriks_jarak(g, titik_utama)
    print(f"Matriks jarak  : {path_matriks}")

    if not tanpa_grafik:
        path_png = buat_grafik(baris)
        if path_png:
            print(f"Grafik disimpan: {path_png}")

    # kriteria #1 & #2
    lulus_hk = uji_held_karp_vs_bruteforce()
    lulus_dij = uji_dijkstra_manual()
    print("\n" + "=" * 70)
    print(f"Kriteria #1 (Held-Karp = bruteforce) : {'LULUS' if lulus_hk else 'GAGAL'}")
    print(f"Kriteria #2 (Dijkstra = manual)      : {'LULUS' if lulus_dij else 'GAGAL'}")
    print("=" * 70)

    if any(b["n"] == 15 for b in baris):
        terbesar = [b for b in baris if b["n"] == 15][0]
        s = [x for x in skenario if len(x["tujuan"]) == 15][0]
        print("\n" + "=" * 78)
        print(" RUTE SKENARIO TERBESAR (S15)")
        print("=" * 78)
        tampil_rute(g, s)
        print(f"NN       : {terbesar['nn_m'] / 1000:.2f} km")
        print(f"Held-Karp: {terbesar['hk_m'] / 1000:.2f} km")

    return not masalah and lulus_hk and lulus_dij


def main():
    arg = sys.argv[1:]

    if arg and arg[0] == "uji":
        hasil = subprocess.run([sys.executable, "test_d01.py"], cwd=AKAR)
        sys.exit(hasil.returncode)

    if arg and arg[0] == "rute":
        if len(arg) < 2:
            print("Contoh: python3 main.py rute S15")
            sys.exit(1)
        g = Graph.dari_csv()
        skenario = baca_skenario()
        pilih = [s for s in skenario if s["scenario"] == arg[1].upper()]
        if not pilih:
            print(f"Skenario '{arg[1]}' tidak ada. Pilihan: "
                  f"{', '.join(s['scenario'] for s in skenario)}")
            sys.exit(1)
        tampil_rute(g, pilih[0])
        return

    if arg and arg[0] in ("-h", "--help", "help"):
        print(__doc__)
        return

    sukses = jalankan_eksperimen(tanpa_grafik="--tanpa-grafik" in arg)
    sys.exit(0 if sukses else 1)


if __name__ == "__main__":
    try:
        main()
    except InputError as e:
        print(f"Input tidak valid: {e}")
        sys.exit(1)
