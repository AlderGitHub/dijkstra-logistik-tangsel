#!/usr/bin/env python3
"""
main.py - program utama logistik Tangerang Selatan.

    python3 main.py rute Ciputat BSD       cari rute terpendek (Dijkstra)
    python3 main.py urutan N01 N05 N12     optimalkan urutan kunjungan (TSP)
    python3 main.py banding                bandingkan beberapa jalur
    python3 main.py daftar                 lihat semua lokasi
    python3 main.py                        mode interaktif

Semua jarak dalam kilometer pada tampilan, meter pada perhitungan.
"""

import sys

import bruteforce
import dijkstra
import graf


# ---------------------------------------------------------------------------
# tampilan
# ---------------------------------------------------------------------------
def garis(karakter="=", panjang=64):
    print(karakter * panjang)


def tampil_rute(asal, tujuan):
    """Cetak rute terpendek asal -> tujuan."""
    g = graf.buat_graf()
    jarak, lintasan = dijkstra.dijkstra_lintasan(g, asal, tujuan)

    garis()
    print(f"  {graf.nama(asal)}  ->  {graf.nama(tujuan)}")
    garis()

    if not lintasan:
        print("  Tidak ada rute.")
        return

    print(f"  Total jarak : {jarak / 1000:.2f} km")
    print(f"  Jumlah ruas : {len(lintasan) - 1}")
    print()
    print("  Rute:")
    for i, nid in enumerate(lintasan):
        print(f"    {i + 1}. {graf.nama(nid)}  [{nid}]")
        if i < len(lintasan) - 1:
            ruas = g[nid][lintasan[i + 1]]
            print(f"         |  {ruas / 1000:.2f} km")
    print()


def tampil_urutan(titik):
    """Optimalkan urutan kunjungan titik tujuan (simpul 0 = awal)."""
    g = graf.buat_graf()
    matriks = dijkstra.matriks_jarak(g, titik)

    hasil, total = bruteforce.bruteforce(matriks)
    asli = list(range(len(titik))) + [0]
    total_asli = bruteforce.total_jarak(matriks, asli)

    garis()
    print("  OPTIMASI URUTAN KUNJUNGAN")
    garis()
    print(f"  Titik awal : {graf.nama(titik[0])}")
    print(f"  Tujuan     : {len(titik) - 1} titik")
    print()

    print("  Urutan input (apa adanya):")
    print("    " + " -> ".join(graf.nama(titik[i]) for i in asli))
    print(f"    Total: {total_asli / 1000:.2f} km")
    print()

    print("  Urutan optimal:")
    print("    " + " -> ".join(graf.nama(titik[i]) for i in hasil))
    print(f"    Total: {total / 1000:.2f} km")

    if total_asli > 0:
        hemat = (total_asli - total) / total_asli * 100
        print(f"\n  Penghematan: {hemat:.1f}%")
    print()


def banding():
    """Tampilkan jarak terpendek beberapa pasang lokasi."""
    g = graf.buat_graf()
    pasangan = [
        ("N01", "N12"),
        ("N00", "N18"),
        ("N07", "N10"),
        ("N08", "N05"),
        ("N02", "N14"),
    ]

    garis()
    print("  PERBANDINGAN JALUR DIJKSTRA")
    garis()
    print(f"  {'Dari':<18} {'Ke':<18} {'Jarak':>10} {'Ruas':>6}")
    garis("-")

    for asal, tujuan in pasangan:
        jarak, lintasan = dijkstra.dijkstra_lintasan(g, asal, tujuan)
        print(f"  {graf.nama(asal):<18} {graf.nama(tujuan):<18} "
              f"{jarak / 1000:>8.2f} km {len(lintasan) - 1:>5}")
    print()


def pesan_tidak_ditemukan(teks):
    """Pesan error yang berguna: sebutkan kandidat kalau ambigu."""
    kandidat = graf.kandidat_simpul(teks)
    if len(kandidat) > 1:
        opsi = ", ".join(f"{nid} ({graf.nama(nid)})" for nid in kandidat)
        return f"'{teks}' cocok ke beberapa lokasi: {opsi}"
    return f"Lokasi '{teks}' tidak ditemukan. Coba: python3 main.py daftar"


def daftar():
    """Tampilkan semua simpul."""
    garis()
    print("  LOKASI DI TANGERANG SELATAN")
    garis()
    graf.daftar_simpul()
    print(f"\n  Total: {len(graf.SIMPUL)} simpul, {len(graf.RUAS)} ruas jalan\n")




# ---------------------------------------------------------------------------
# interaktif
# ---------------------------------------------------------------------------
def minta_simpul(prompt):
    """Minta id/nama simpul sampai valid atau pengguna keluar."""
    while True:
        try:
            teks = input(prompt)
        except (EOFError, KeyboardInterrupt):
            return None

        kunci = teks.strip().lower()
        if kunci in ("keluar", "exit", "quit", "q"):
            return None
        if kunci == "daftar":
            graf.daftar_simpul()
            print()
            continue

        nid = graf.cari_simpul(teks)
        if nid is None:
            print("  Tidak ditemukan. Ketik 'daftar' untuk melihat pilihan.")
            continue
        return nid


def interaktif():
    print("\n=== Logistik Tangerang Selatan ===")
    print("Cari rute terpendek antar lokasi. Ketik 'daftar' atau 'keluar'.")

    while True:
        asal = minta_simpul("\nDari : ")
        if asal is None:
            print("Selesai.")
            return

        tujuan = minta_simpul("Ke   : ")
        if tujuan is None:
            print("Selesai.")
            return

        if asal == tujuan:
            print("  Asal dan tujuan sama.")
            continue

        tampil_rute(asal, tujuan)


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------
def main():
    arg = sys.argv[1:]

    if not arg:
        interaktif()
        return

    perintah = arg[0].lower()

    if perintah in ("daftar", "list", "-d"):
        daftar()

    elif perintah in ("rute", "route"):
        if len(arg) < 3:
            print("Contoh: python3 main.py rute Ciputat BSD")
            sys.exit(1)
        asal = graf.cari_simpul(arg[1])
        tujuan = graf.cari_simpul(arg[2])
        if asal is None:
            print(pesan_tidak_ditemukan(arg[1]))
            sys.exit(1)
        if tujuan is None:
            print(pesan_tidak_ditemukan(arg[2]))
            sys.exit(1)
        tampil_rute(asal, tujuan)

    elif perintah in ("urutan", "tsp"):
        if len(arg) < 2:
            print("Contoh: python3 main.py urutan N01 N05 N12")
            sys.exit(1)
        titik = ["N00"]  # selalu mulai dari gudang
        for teks in arg[1:]:
            nid = graf.cari_simpul(teks)
            if nid is None:
                print(pesan_tidak_ditemukan(teks))
                sys.exit(1)
            if nid != "N00" and nid not in titik:
                titik.append(nid)
        if len(titik) < 3:
            print("Butuh minimal 2 titik tujuan. Contoh: python3 main.py urutan N01 N05")
            sys.exit(1)
        if len(titik) > 10:
            print(f"Terlalu banyak titik ({len(titik) - 1}). Bruteforce maksimal 9 tujuan.")
            sys.exit(1)
        tampil_urutan(titik)

    elif perintah in ("banding", "bandingkan", "compare"):
        banding()

    elif perintah in ("-h", "--help", "help"):
        print(__doc__)

    else:
        print(f"Perintah '{arg[0]}' tidak dikenal.\n")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
