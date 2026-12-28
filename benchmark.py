#!/usr/bin/env python3
"""
benchmark.py - eksperimen tambahan D01 (pengujian berulang, variasi ukuran data,
verifikasi brute force, skala Dijkstra).  Semua data mentah disimpan ke benchmark/.

    python3 benchmark.py env      catat lingkungan eksperimen
    python3 benchmark.py e1       pengukuran berulang pada 9 skenario dataset Tangsel
    python3 benchmark.py e2       NN vs Held-Karp pada instance acak (n = 4..15)
    python3 benchmark.py e3       pertumbuhan waktu Held-Karp (n = 4..17)
    python3 benchmark.py e4       skala Dijkstra pada graf acak (V = 100..5000)
    python3 benchmark.py e5       verifikasi Held-Karp vs brute force (200 matriks)
    python3 benchmark.py all      jalankan semuanya (butuh beberapa menit)

Seed acak tetap sehingga hasil jarak/gap dapat direproduksi persis; waktu
eksekusi bergantung pada mesin.
"""

import csv
import gc
import heapq
import json
import math
import os
import platform
import random
import statistics
import sys
import time

import bruteforce
import tsp
from dijkstra import Graph
from main import baca_skenario

AKAR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AKAR, "benchmark")
os.makedirs(OUT, exist_ok=True)

SEED = 20261221
REPEAT_E1 = 30       # pengulangan per skenario / algoritma
REPEAT_E3 = 10
REPEAT_E4 = 10


def tulis_csv(nama, header, baris):
    with open(os.path.join(OUT, nama), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(baris)


def waktu(fn, *args):
    gc.collect()
    t0 = time.perf_counter()
    hasil = fn(*args)
    return hasil, time.perf_counter() - t0


def ringkas(xs):
    return {
        "mean": statistics.mean(xs),
        "sd": statistics.stdev(xs) if len(xs) > 1 else 0.0,
        "median": statistics.median(xs),
        "min": min(xs),
        "max": max(xs),
    }


# ---------------------------------------------------------------- lingkungan
def env():
    cpu = ""
    try:
        with open("/proc/cpuinfo") as f:
            for baris in f:
                if baris.startswith("model name"):
                    cpu = baris.split(":", 1)[1].strip()
                    break
    except OSError:
        cpu = platform.processor()
    info = {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "os": f"{platform.system()} {platform.release()}",
        "cpu": cpu,
        "logical_cpus": os.cpu_count(),
        "seed": SEED,
        "repeat_e1": REPEAT_E1,
        "repeat_e3": REPEAT_E3,
        "repeat_e4": REPEAT_E4,
        "timer": "time.perf_counter",
    }
    with open(os.path.join(OUT, "environment.json"), "w") as f:
        json.dump(info, f, indent=2)
    print(info)


# ------------------------------------------------- E1: dataset Tangsel, ulang
def e1():
    g = Graph.dari_csv()
    baris = []
    raw = []
    for sk in baca_skenario():
        titik = [sk["gudang"]] + sk["tujuan"]
        n = len(sk["tujuan"])
        # pemanasan satu kali
        m, _ = g.matriks_jarak(titik)
        tsp.nearest_neighbor(m)
        tsp.held_karp(m)
        t = {"dijkstra": [], "baseline": [], "nn": [], "hk": []}
        tot = {}
        for repeat in range(1, REPEAT_E1 + 1):
            (m, _), dt = waktu(g.matriks_jarak, titik)
            t["dijkstra"].append(dt)
            raw.append([sk["scenario"], n, "dijkstra", repeat, dt])
            (_, tot["baseline"]), dt = waktu(tsp.baseline, m)
            t["baseline"].append(dt)
            raw.append([sk["scenario"], n, "baseline", repeat, dt])
            (_, tot["nn"]), dt = waktu(tsp.nearest_neighbor, m)
            t["nn"].append(dt)
            raw.append([sk["scenario"], n, "nn", repeat, dt])
            (_, tot["hk"]), dt = waktu(tsp.held_karp, m)
            t["hk"].append(dt)
            raw.append([sk["scenario"], n, "hk", repeat, dt])
        for alg in t:
            r = ringkas(t[alg])
            baris.append([sk["scenario"], n, alg, REPEAT_E1,
                          tot.get(alg, ""), r["mean"], r["sd"], r["median"],
                          r["min"], r["max"]])
    tulis_csv("e1_timing_summary.csv",
              ["scenario", "n", "algorithm", "repeats", "total_m",
               "mean_s", "sd_s", "median_s", "min_s", "max_s"], baris)
    tulis_csv("e1_timing_raw.csv",
              ["scenario", "n", "algorithm", "repeat", "elapsed_s"], raw)
    print("e1 selesai:", len(baris), "baris")


# -------------------------------------------- E2: instance acak, variasi ukuran
def instance_acak(rnd, k):
    """Gudang + k tujuan di bujur sangkar 20 km x 20 km, jarak Euclid (m, bulat)."""
    pts = [(rnd.uniform(0, 20000), rnd.uniform(0, 20000)) for _ in range(k + 1)]
    return [[0 if i == j else round(math.dist(pts[i], pts[j]))
             for j in range(k + 1)] for i in range(k + 1)]


def e2():
    rnd = random.Random(SEED)
    baris = []
    for k in range(4, 16):
        jumlah = 100 if k <= 12 else 30
        for idx in range(jumlah):
            m = instance_acak(rnd, k)
            _, b = tsp.baseline(m)
            _, nn = tsp.nearest_neighbor(m)
            (_, hk), dt = waktu(tsp.held_karp, m)
            baris.append([k, idx, b, nn, hk,
                          tsp.gap_persen(nn, hk),
                          tsp.penghematan_persen(b, nn), dt])
    tulis_csv("e2_random_instances.csv",
              ["n_destinations", "instance", "baseline_m", "nn_m", "hk_m",
               "nn_gap_pct", "nn_saving_pct", "hk_time_s"], baris)
    print("e2 selesai:", len(baris), "instance")


# ---------------------------------------------- E3: pertumbuhan waktu Held-Karp
def e3():
    rnd = random.Random(SEED + 3)
    baris = []
    raw = []
    for k in range(4, 18):
        m = instance_acak(rnd, k)
        waktu(tsp.held_karp, m)  # pemanasan
        xs = []
        for repeat in range(1, REPEAT_E3 + 1):
            dt = waktu(tsp.held_karp, m)[1]
            xs.append(dt)
            raw.append([k, repeat, dt])
        r = ringkas(xs)
        baris.append([k, REPEAT_E3, r["mean"], r["sd"], r["median"], r["min"], r["max"]])
        print("  e3 k =", k, "mean", round(r["mean"], 4), "s", flush=True)
    tulis_csv("e3_heldkarp_growth.csv",
              ["n_destinations", "repeats", "mean_s", "sd_s", "median_s", "min_s", "max_s"],
              baris)
    tulis_csv("e3_heldkarp_raw.csv",
              ["n_destinations", "repeat", "elapsed_s"], raw)


# ------------------------------------------------------ E4: skala Dijkstra
def graf_acak(rnd, V, kelipatan=3):
    """Graf terhubung acak: pohon pembangun + tambahan sisi hingga E ~ kelipatan*V."""
    adj = {i: {} for i in range(V)}
    for v in range(1, V):
        u = rnd.randrange(v)
        w = rnd.randint(100, 5000)
        adj[u][v] = w
        adj[v][u] = w
    tambahan = (kelipatan - 1) * V
    while tambahan > 0:
        u, v = rnd.randrange(V), rnd.randrange(V)
        if u != v and v not in adj[u]:
            w = rnd.randint(100, 5000)
            adj[u][v] = w
            adj[v][u] = w
            tambahan -= 1
    E = sum(len(a) for a in adj.values()) // 2
    return adj, E


def dijkstra_sumber(adj, s):
    jarak = {s: 0}
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > jarak.get(u, float("inf")):
            continue
        for v, w in adj[u].items():
            nd = d + w
            if nd < jarak.get(v, float("inf")):
                jarak[v] = nd
                heapq.heappush(pq, (nd, v))
    return jarak


def e4():
    """Dijkstra milik repo (Graph.dijkstra) pada graf acak; hasil dicek terhadap
    implementasi heapq mandiri sebagai pembanding kebenaran."""
    rnd = random.Random(SEED + 4)
    baris = []
    for V in (100, 200, 500, 1000, 2000, 5000):
        adj, E = graf_acak(rnd, V)
        g = Graph()
        g.adj = {str(u): {str(v): float(w) for v, w in nb.items()} for u, nb in adj.items()}
        sumber = [str(rnd.randrange(V)) for _ in range(16)]   # 1 gudang + 15 tujuan
        # pemeriksaan kebenaran: hasil Graph.dijkstra == implementasi mandiri
        ref = dijkstra_sumber(adj, int(sumber[0]))
        got = g.dijkstra(sumber[0])
        assert all(abs(got[str(k)] - v) < 1e-9 for k, v in ref.items()), "Dijkstra berbeda!"
        xs1, xs16 = [], []
        raw = []
        for repeat in range(1, REPEAT_E4 + 1):
            xs1.append(waktu(g.dijkstra, sumber[0])[1])
            raw.append([V, E, "single_source", repeat, sumber[0], xs1[-1]])
            gc.collect()
            t0 = time.perf_counter()
            for s_ in sumber:
                g.dijkstra(s_)
            xs16.append(time.perf_counter() - t0)
            raw.append([V, E, "16_sources", repeat, ";".join(sumber), xs16[-1]])
        if V == 100:
            raw_all = []
        raw_all.extend(raw)
        r1, r16 = ringkas(xs1), ringkas(xs16)
        baris.append([V, E, (V + E) * math.log2(V), REPEAT_E4,
                      r1["mean"], r1["sd"], r16["mean"], r16["sd"]])
    tulis_csv("e4_dijkstra_scaling.csv",
              ["V", "E", "(V+E)log2V", "repeats", "single_mean_s", "single_sd_s",
               "matrix16_mean_s", "matrix16_sd_s"], baris)
    tulis_csv("e4_dijkstra_raw.csv",
              ["V", "E", "measurement", "repeat", "sources", "elapsed_s"], raw_all)
    print("e4 selesai")


# ----------------------------------------------- E5: Held-Karp vs brute force
def e5():
    rnd = random.Random(SEED + 5)
    baris = []
    cocok = 0
    for idx in range(200):
        k = 2 + idx % 7                 # 2..8 tujuan
        jenis = "metrik" if idx < 100 else "asimetris"
        if jenis == "metrik":
            m = instance_acak(rnd, k)
        else:
            m = [[0 if i == j else rnd.randint(1, 100) for j in range(k + 1)]
                 for i in range(k + 1)]
        _, hk = tsp.held_karp(m)
        _, bf = bruteforce.brute_force(m)
        sama = abs(hk - bf) < 1e-9
        cocok += sama
        baris.append([idx, jenis, k, hk, bf, int(sama)])
    tulis_csv("e5_bruteforce_check.csv",
              ["case", "matrix_type", "n_destinations", "heldkarp_m", "bruteforce_m", "equal"],
              baris)
    print(f"e5 selesai: {cocok}/200 sama")


PERINTAH = {"env": env, "e1": e1, "e2": e2, "e3": e3, "e4": e4, "e5": e5}

if __name__ == "__main__":
    pilih = sys.argv[1] if len(sys.argv) > 1 else "all"
    if pilih == "all":
        for nama in ("env", "e1", "e2", "e3", "e4", "e5"):
            print("==", nama)
            PERINTAH[nama]()
    elif pilih in PERINTAH:
        PERINTAH[pilih]()
    else:
        print(__doc__)
