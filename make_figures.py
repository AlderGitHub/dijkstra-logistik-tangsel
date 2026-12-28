#!/usr/bin/env python3
"""
make_figures.py - membuat gambar artikel dari data mentah di benchmark/ dan bukti/.
    python3 benchmark.py all && python3 main.py --tanpa-grafik && python3 make_figures.py
Keluaran: benchmark/figures/fig*.png
"""
import csv
import math
import os
import statistics as st
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

AKAR = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(AKAR, "benchmark")
OUT = os.path.join(B, "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"],
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.grid": True, "grid.alpha": 0.3, "figure.dpi": 100,
})
C_BASE, C_NN, C_HK = "#9e9e9e", "#d9822b", "#2b6cb0"


def baca(nama):
    with open(os.path.join(B, nama), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- Fig 1
def fig1():
    fig, ax = plt.subplots(figsize=(6.6, 3.1))
    ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")

    def box(x, y, w, h, text, fc="#eef3fa", ec="#2b6cb0"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    fc=fc, ec=ec, lw=1.1))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.6)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", lw=1.1, color="#333"))

    box(1, 30, 17, 14, "Data masukan\nnodes.csv\nedges.csv\ndeliveries.csv")
    box(23, 30, 17, 14, "Pemuatan &\nvalidasi graf\n(Graph.dari_csv)")
    box(45, 30, 17, 14, "Dijkstra\n(heap)\nmatriks jarak\nterpendek")
    box(67, 36, 15, 8, "Baseline", fc="#f3f3f3", ec="#777")
    box(67, 26, 15, 8, "Nearest\nNeighbor", fc="#fdf0e3", ec=C_NN)
    box(67, 16, 15, 8, "Held–Karp\n(DP bitmask)", fc="#e4eefa", ec=C_HK)
    box(86, 26, 13, 14, "Evaluasi\njarak, saving,\ngap, waktu")
    box(23, 3, 17, 14, "Verifikasi\nbrute force,\n33 unit test", fc="#eaf5ea", ec="#3b7d3b")
    box(45, 3, 17, 14, "Benchmark\nE1–E5 (berulang,\nvariasi ukuran)", fc="#eaf5ea", ec="#3b7d3b")
    box(86, 3, 13, 14, "Keluaran\nCSV mentah,\ntabel, gambar", fc="#f6efe0", ec="#a07a1b")

    arrow(18.8, 37, 22.2, 37); arrow(40.8, 37, 44.2, 37)
    arrow(62.8, 37, 66.2, 40); arrow(62.8, 37, 66.2, 30); arrow(62.8, 35, 66.2, 21)
    arrow(82.8, 40, 85.4, 35); arrow(82.8, 30, 85.4, 33); arrow(82.8, 20, 85.4, 29)
    arrow(92.5, 25.4, 92.5, 17.6)
    arrow(40.8, 10, 44.2, 10); arrow(62.8, 10, 85.4, 10)
    arrow(31.5, 17.6, 31.5, 29.4); arrow(53.5, 17.6, 53.5, 29.4)
    fig.tight_layout(pad=0.2)
    fig.savefig(os.path.join(OUT, "fig1_workflow.png"), dpi=220)
    plt.close(fig)



# ---------------------------------------------------------------- Fig 2
def fig2():
    """Struktur graf model: simpul (gudang, persimpangan, tujuan PDF, tujuan sintetis) dan ruas."""
    with open(os.path.join(AKAR, "data", "nodes.csv"), newline="", encoding="utf-8") as f:
        nodes = {x["id"]: x for x in csv.DictReader(f)}
    with open(os.path.join(AKAR, "data", "edges.csv"), newline="", encoding="utf-8") as f:
        edges = list(csv.DictReader(f))
    lat0 = -6.30
    X0 = min(float(n["lon"]) for n in nodes.values()) * 111.32 * math.cos(math.radians(lat0))
    Y0 = min(float(n["lat"]) for n in nodes.values()) * 110.57
    def xy(i):
        n = nodes[i]
        return (float(n["lon"]) * 111.32 * math.cos(math.radians(lat0)) - X0,
                float(n["lat"]) * 110.57 - Y0)
    fig, ax = plt.subplots(figsize=(6.6, 4.1))
    for e in edges:
        a, b = xy(e["asal"]), xy(e["tujuan"])
        s_ = e["sumber"].lower()
        if s_.startswith("google"):
            col, lw, ls = C_HK, 1.8, "-"
        elif s_.startswith("estimasi"):
            col, lw, ls = "#8c8c8c", 1.2, "-"
        else:
            col, lw, ls = C_NN, 1.2, "--"
        ax.plot([a[0], b[0]], [a[1], b[1]], color=col, lw=lw, ls=ls, zorder=1)
    for i, n in nodes.items():
        x, y = xy(i)
        if n["tipe"] == "gudang":
            ax.scatter(x, y, marker="*", s=170, c="#c0392b", zorder=3)
        elif n["tipe"] == "persimpangan":
            ax.scatter(x, y, marker="s", s=22, c="#5b6b7b", zorder=3)
        else:
            sint = int(i[1:]) >= 8
            ax.scatter(x, y, marker="o", s=34, c=(C_NN if sint else C_HK), zorder=3)
        if n["tipe"] != "persimpangan":
            ax.annotate(i, (x, y), textcoords="offset points", xytext=(4, 4), fontsize=7)
    from matplotlib.lines import Line2D
    ax.legend(handles=[
        Line2D([], [], color=C_HK, lw=1.8, label="Jarak gudang-tujuan (dokumen tugas)"),
        Line2D([], [], color="#8c8c8c", lw=1.2, label="Ruas antar tujuan (estimasi)"),
        Line2D([], [], color=C_NN, lw=1.2, ls="--", label="Spur tujuan sintetis"),
        Line2D([], [], marker="*", color="w", mfc="#c0392b", ms=11, label="Gudang N00"),
        Line2D([], [], marker="s", color="w", mfc="#5b6b7b", ms=5, label="Persimpangan P01–P07"),
        Line2D([], [], marker="o", color="w", mfc=C_HK, ms=6, label="Tujuan N01–N07"),
        Line2D([], [], marker="o", color="w", mfc=C_NN, ms=6, label="Tujuan sintetis N08–N15"),
    ], loc="upper right", fontsize=6.5, framealpha=0.92, ncol=1)
    ax.set_xlabel("Posisi timur–barat (km, proyeksi lokal)")
    ax.set_ylabel("Posisi utara–selatan (km)")
    ax.set_aspect("equal", adjustable="datalim")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig2_graph.png"), dpi=220); plt.close(fig)

# ---------------------------------------------------------------- Fig 3
def fig3():
    r = [x for x in baca("../bukti/hasil.csv")] if False else None
    with open(os.path.join(AKAR, "bukti", "hasil.csv"), newline="") as f:
        r = [x for x in csv.DictReader(f) if int(x["n"]) >= 1]
    sk = [x["scenario"] for x in r]
    base = [float(x["baseline_m"]) / 1000 for x in r]
    nn = [float(x["nn_m"]) / 1000 for x in r]
    hk = [float(x["hk_m"]) / 1000 for x in r]
    xs = range(len(sk)); w = 0.27
    fig, ax = plt.subplots(figsize=(6.6, 2.9))
    ax.bar([i - w for i in xs], base, w, label="Baseline", color=C_BASE)
    ax.bar(list(xs), nn, w, label="Nearest Neighbor", color=C_NN)
    ax.bar([i + w for i in xs], hk, w, label="Held–Karp (optimal)", color=C_HK)
    ax.set_xticks(list(xs)); ax.set_xticklabels([f"{s}\n(n={x['n']})" for s, x in zip(sk, r)])
    ax.set_ylabel("Total jarak tur (km)")
    ax.legend(loc="upper left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig3_distance.png"), dpi=220); plt.close(fig)


# ---------------------------------------------------------------- Fig 4
def fig4():
    e3 = baca("e3_heldkarp_growth.csv")
    k = [int(x["n_destinations"]) for x in e3]
    m = [float(x["mean_s"]) * 1000 for x in e3]
    sd = [float(x["sd_s"]) * 1000 for x in e3]
    # konstanta c dari n = 8..13 untuk kurva teoretis c * (n+1)^2 * 2^(n+1)
    cs = [mi / ((ki + 1) ** 2 * 2 ** (ki + 1)) for ki, mi in zip(k, m) if 8 <= ki <= 13]
    c = st.median(cs)
    kk = list(range(4, 18))
    teori = [c * (x + 1) ** 2 * 2 ** (x + 1) for x in kk]
    e1 = [x for x in baca("e1_timing_summary.csv") if x["algorithm"] == "hk" and int(x["n"]) >= 5]
    fig, ax = plt.subplots(figsize=(6.2, 3.1))
    ax.errorbar(k, m, yerr=sd, fmt="o-", color=C_HK, ms=3.5, lw=1.2, capsize=2,
                label="E3: instance acak (10 ulangan, mean ± SD)")
    ax.plot([int(x["n"]) for x in e1], [float(x["mean_s"]) * 1000 for x in e1], "s",
            mfc="none", color=C_NN, ms=6, label="E1: dataset Tangsel (30 ulangan, mean)")
    ax.plot(kk, teori, "--", color="#444", lw=1, label=r"Kurva teoretis $c\,n^{2}2^{n}$ (c dari n = 8–13)")
    ax.set_yscale("log")
    ax.set_xlabel("Jumlah tujuan n"); ax.set_ylabel("Waktu Held–Karp (ms, skala log)")
    ax.legend(loc="upper left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig4_hk_time.png"), dpi=220); plt.close(fig)


# ---------------------------------------------------------------- Fig 5
def fig5():
    r = baca("e2_random_instances.csv")
    g = defaultdict(list)
    for x in r:
        g[int(x["n_destinations"])].append(float(x["nn_gap_pct"]))
    ks = sorted(g)
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    ax.boxplot([g[k] for k in ks], positions=ks, widths=0.6, showfliers=True,
               flierprops=dict(marker=".", ms=3, alpha=0.5),
               medianprops=dict(color=C_NN), boxprops=dict(color="#555"))
    ax.plot(ks, [st.mean(g[k]) for k in ks], "o-", color=C_HK, ms=3.5, lw=1,
            label="Rata-rata instance acak")
    with open(os.path.join(AKAR, "bukti", "hasil.csv"), newline="") as f:
        t = [x for x in csv.DictReader(f) if int(x["n"]) >= 4]
    ax.plot([int(x["n"]) for x in t], [float(x["gap_nn_persen"]) for x in t], "D",
            color="#b00020", ms=5, label="Dataset Tangsel (S05–S15)")
    ax.set_xlabel("Jumlah tujuan n"); ax.set_ylabel("Gap NN terhadap Held–Karp (%)")
    ax.set_xticks(ks); ax.legend(loc="upper left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig5_nn_gap.png"), dpi=220); plt.close(fig)


# ---------------------------------------------------------------- Fig 6
def fig6():
    r = baca("e4_dijkstra_scaling.csv")
    x = [float(a["(V+E)log2V"]) for a in r]
    y1 = [float(a["single_mean_s"]) * 1000 for a in r]
    y16 = [float(a["matrix16_mean_s"]) * 1000 for a in r]
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    ax.loglog(x, y1, "o-", color=C_HK, ms=4, label="1 sumber")
    ax.loglog(x, y16, "s-", color=C_NN, ms=4, label="16 sumber (matriks TSP)")
    for a, xi, yi in zip(r, x, y16):
        ax.annotate(f"V={a['V']}", (xi, yi), textcoords="offset points", xytext=(-4, 6), fontsize=7)
    ax.set_xlabel(r"$(V+E)\,\log_2 V$"); ax.set_ylabel("Waktu (ms)"); ax.set_ylim(top=max(y16)*3)
    ax.legend(loc="upper left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig6_dijkstra_scaling.png"), dpi=220); plt.close(fig)


if __name__ == "__main__":
    fig1(); fig2(); fig3(); fig4(); fig5(); fig6()
    print("gambar tersimpan di", OUT)
