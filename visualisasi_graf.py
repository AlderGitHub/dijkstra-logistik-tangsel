"""Gambar struktur graf D01 dari data/nodes.csv dan data/edges.csv.

Jalankan: python3 visualisasi_graf.py
Keluaran: bukti/graf_struktur.png

Posisi digambar dari koordinat simpul. Graf adalah model estimasi/sintetis,
bukan peta ruas jalan aktual.
"""

import csv
import math
import os


AKAR = os.path.dirname(os.path.abspath(__file__))
FOLDER_DATA = os.path.join(AKAR, "data")
FOLDER_BUKTI = os.path.join(AKAR, "bukti")


def baca_csv(nama_file):
    path = os.path.join(FOLDER_DATA, nama_file)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def buat_visualisasi():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.lines import Line2D
    except ImportError as exc:
        raise SystemExit("Visualisasi perlu matplotlib. Pasang dengan: pip install matplotlib") from exc

    simpul = {baris["id"]: baris for baris in baca_csv("nodes.csv")}
    ruas = baca_csv("edges.csv")
    if not simpul or not ruas:
        raise SystemExit("Data graf kosong; jalankan python3 _bangun_data.py terlebih dahulu.")

    # Proyeksi lokal sederhana supaya skala bujur sebanding dengan lintang.
    lat_tengah = sum(float(n["lat"]) for n in simpul.values()) / len(simpul)
    faktor_bujur = math.cos(math.radians(lat_tengah))
    posisi = {
        nid: (float(n["lon"]) * faktor_bujur, float(n["lat"]))
        for nid, n in simpul.items()
    }

    warna_ruas = {
        "pdf": "#3977b8",
        "estimasi": "#8c8c8c",
        "sintetis": "#e28b26",
    }

    fig, ax = plt.subplots(figsize=(16, 11))
    for edge in ruas:
        a, b = edge["asal"], edge["tujuan"]
        if a not in posisi or b not in posisi:
            continue
        sumber = edge.get("sumber", "")
        if sumber.startswith("Google Maps"):
            jenis = "pdf"
        elif sumber.startswith("sintetis"):
            jenis = "sintetis"
        else:
            jenis = "estimasi"
        x1, y1 = posisi[a]
        x2, y2 = posisi[b]
        ax.plot([x1, x2], [y1, y2], color=warna_ruas[jenis],
                linewidth=2.0 if jenis == "pdf" else 1.6,
                linestyle="--" if jenis == "sintetis" else "-",
                alpha=0.9, zorder=1)

        # Bobot tiap ruas ditampilkan di tengah ruas; kotak putih menjaga label terbaca.
        xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(xm, ym, f"{float(edge['jarak_meter']) / 1000:.2f}",
                fontsize=7, color="#222222", ha="center", va="center",
                bbox={"boxstyle": "round,pad=0.12", "facecolor": "white",
                      "edgecolor": "none", "alpha": 0.82}, zorder=2)

    # Titik dikelompokkan berdasar jenis; N08-N15 ditandai sebagai sintetis.
    for nid, node in simpul.items():
        x, y = posisi[nid]
        tipe = node["tipe"]
        if tipe == "gudang":
            style = {"marker": "*", "s": 310, "color": "#c43b3b", "edgecolors": "white", "linewidths": 0.8}
            teks = f"{nid}  {node['nama']}"
        elif tipe == "persimpangan":
            style = {"marker": "s", "s": 82, "color": "#697586", "edgecolors": "white", "linewidths": 0.6}
            teks = f"{nid}  {node['nama']}"
        elif nid in {f"N{i:02d}" for i in range(8, 16)}:
            style = {"marker": "o", "s": 112, "color": "#e28b26", "edgecolors": "white", "linewidths": 0.7}
            teks = f"{nid}*  {node['nama']}"
        else:
            style = {"marker": "o", "s": 104, "color": "#3977b8", "edgecolors": "white", "linewidths": 0.7}
            teks = f"{nid}  {node['nama']}"
        ax.scatter([x], [y], zorder=3, **style)
        ax.annotate(teks, (x, y), xytext=(5, 5), textcoords="offset points",
                    fontsize=8, ha="left", va="bottom",
                    bbox={"boxstyle": "round,pad=0.16", "facecolor": "white",
                          "edgecolor": "#d7dce2", "alpha": 0.88}, zorder=4)

    legend = [
        Line2D([0], [0], color=warna_ruas["pdf"], lw=2.4,
               label="Jarak hub dari PDF (total per tujuan dipertahankan)"),
        Line2D([0], [0], color=warna_ruas["estimasi"], lw=1.8,
               label="Ruas antartujuan: estimasi"),
        Line2D([0], [0], color=warna_ruas["sintetis"], lw=1.8, ls="--",
               label="Spur tujuan sintetis"),
        Line2D([0], [0], marker="*", color="w", markerfacecolor="#c43b3b",
               markersize=14, label="Gudang", markeredgecolor="white"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor="#697586",
               markersize=8, label="Persimpangan", markeredgecolor="white"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#3977b8",
               markersize=8, label="Tujuan PDF", markeredgecolor="white"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#e28b26",
               markersize=8, label="Tujuan sintetis (*)", markeredgecolor="white"),
    ]
    ax.legend(handles=legend, loc="upper left", fontsize=8, framealpha=0.95)
    ax.set_title("Struktur Graf Optimasi Rute D01", fontsize=16, pad=16)
    ax.text(0.5, 1.01,
            "Label ruas = bobot dalam km | Koordinat sintetis/model; bukan peta jalan aktual",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=10, color="#4b5563")
    ax.set_xlabel("Bujur (proyeksi lokal)")
    ax.set_ylabel("Lintang")
    ax.grid(True, color="#d9dee5", linewidth=0.7, alpha=0.7)
    ax.set_aspect("equal", adjustable="datalim")
    fig.tight_layout()

    os.makedirs(FOLDER_BUKTI, exist_ok=True)
    path = os.path.join(FOLDER_BUKTI, "graf_struktur.png")
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return path


if __name__ == "__main__":
    print(f"Visualisasi disimpan: {buat_visualisasi()}")