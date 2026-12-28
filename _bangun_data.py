"""Bangun data/nodes.csv, edges.csv, deliveries.csv.

Sumber jarak:
  * hub -> 7 tujuan  : PERSIS angka Google Maps dari graph Project DAA.pdf
                       (kotak "Hub utama ke <tujuan> = X km"), dipecah 2 segmen
                       lewat satu simpul persimpangan; total tidak berubah.
  * tujuan <-> tujuan: k x haversine (k di-fit ke 7 angka PDF, RMSE dilaporkan).
  * 8 titik sintetis : jalan buntu (spur) dari simpul persimpangan, jaraknya
                       k x haversine. Spesifikasi D01 mengizinkan titik tujuan
                       sintetis, dan spur sengaja dipakai supaya graf TIDAK
                       simetris sempurna (kalau semua tujuan ada di satu cincin,
                       menambah tujuan tidak menambah jarak sehingga NN
                       menghasilkan total identik untuk n berbeda).

Setiap baris edges.csv punya kolom `sumber` agar asal angkanya jelas.
"""
import csv
import math
import os

AKAR = os.path.dirname(os.path.abspath(__file__))

# --- 7 jarak hub->tujuan, hasil ekstraksi teks PDF (km -> meter) ---
PDF = [
    ("N01", "Ciputat",       "tujuan", -6.311, 106.748, 3500),
    ("N02", "Ciputat Timur", "tujuan", -6.302, 106.760, 3100),
    ("N03", "Pamulang",      "tujuan", -6.348, 106.738, 5100),
    ("N04", "Pondok Aren",   "tujuan", -6.276, 106.712, 9600),
    ("N05", "Setu",          "tujuan", -6.340, 106.680, 11100),
    ("N06", "Serpong Utara", "tujuan", -6.260, 106.660, 13900),
    ("N07", "Serpong",       "tujuan", -6.320, 106.660, 14700),
]

# --- cincin: tujuan yang bertetangga (membentuk lingkar selatan-timur Tangsel) ---
CINCIN = [
    ("N01", "N02"),  # Ciputat - Ciputat Timur
    ("N01", "N03"),  # Ciputat - Pamulang
    ("N03", "N05"),  # Pamulang - Setu
    ("N05", "N07"),  # Setu - Serpong
    ("N07", "N06"),  # Serpong - Serpong Utara
    ("N06", "N04"),  # Serpong Utara - Pondok Aren
    ("N04", "N02"),  # Pondok Aren - Ciputat Timur
]

# --- 8 titik tujuan SINTETIS: jalan buntu dari simpul persimpangan koridor ---
# dipasang di ujung spur agar tidak menciptakan jalan pintas baru, sehingga
# jarak hub->7 tujuan asli tidak berubah, tetapi setiap tujuan tambahan
# menambah jarak asli ke total rute (graf tidak lagi simetris sempurna).
SINTETIS = [
    ("N08", "Blok M Ciputat",     "P01",  900),
    ("N09", "Villa Dago",         "P02",  800),
    ("N10", "Perum Pamulang Permai", "P03", 1100),
    ("N11", "Bintaro Sektor 9",   "P04",  950),
    ("N12", "Bukit Setu Indah",   "P05",  850),
    ("N13", "Gading Serpong Barat", "P06", 1050),
    ("N14", "BSD Sektor 7",       "P07",  800),
    ("N15", "Cilenggang",         "P07",  1200),
]


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(a))


def fit_hub():
    """Cari (lat, lon, k) agar k x haversine(hub, tujuan) paling cocok dgn PDF."""
    def galat(lat, lon, k):
        return sum(((k * haversine(lat, lon, t[3], t[4]) - t[5]) / t[5]) ** 2
                   for t in PDF) * 1e4

    lat, lon, k = -6.312, 106.753, 1.35
    langkah = (0.01, 0.01, 0.2)
    for _ in range(80):
        terbaik = (galat(lat, lon, k), lat, lon, k)
        for dlat in (-langkah[0], 0, langkah[0]):
            for dlon in (-langkah[1], 0, langkah[1]):
                for dk in (-langkah[2], 0, langkah[2]):
                    uji = galat(lat + dlat, lon + dlon, k + dk)
                    if uji < terbaik[0]:
                        terbaik = (uji, lat + dlat, lon + dlon, k + dk)
        if terbaik[1:] == (lat, lon, k):
            langkah = (langkah[0] / 2, langkah[1] / 2, langkah[2] / 2)
            if langkah[0] < 1e-8:
                break
        else:
            _, lat, lon, k = terbaik
    return lat, lon, k, math.sqrt(galat(lat, lon, k) / len(PDF))


HUB_LAT, HUB_LON, K, RMSE = fit_hub()
KOORD = {t[0]: (t[3], t[4]) for t in PDF}
JARAK_PDF = {t[0]: t[5] for t in PDF}


# ---------------------------------------------------------------------------
# simpul persimpangan: titik tengah koridor hub->tujuan (diberi nama sesuai arah)
# ---------------------------------------------------------------------------
NAMA_PERSIMPANGAN = {
    "N01": "Ciputat Raya",
    "N02": "Cireundeu",
    "N03": "Pamulang Raya",
    "N04": "Pondok Betung",
    "N05": "Setu Raya",
    "N06": "Curug",
    "N07": "Serpong Raya",
}


def tengah(a, b, geser=0.0):
    """Titik tengah dua koordinat, digeser sedikit agar tidak bertumpuk."""
    lat = (a[0] + b[0]) / 2 + geser
    lon = (a[1] + b[1]) / 2 - geser
    return round(lat, 5), round(lon, 5)


simpul = [("N00", "Gudang Hub Ciputat", "gudang", round(HUB_LAT, 5), round(HUB_LON, 5))]
sisi = []   # (asal, tujuan, meter, sumber)

for kode, nama, tipe, lat, lon, meter in PDF:
    pid = "P" + kode[1:]
    plat, plon = tengah((HUB_LAT, HUB_LON), (lat, lon), 0.0004)
    simpul.append((pid, NAMA_PERSIMPANGAN[kode], "persimpangan", plat, plon))
    simpul.append((kode, nama, tipe, lat, lon))

    # koridor hub -> persimpangan -> tujuan; total PERSIS angka Google Maps
    d1 = round(meter / 2)
    d2 = meter - d1
    sisi.append(("N00", pid, d1, "Google Maps (dibagi 2 segmen)"))
    sisi.append((pid, kode, d2, "Google Maps (dibagi 2 segmen)"))

for a, b in CINCIN:
    # Jaga agar sisi tujuan-tujuan tidak membuat jarak dari hub ke tujuan PDF
    # lebih pendek daripada angka Google Maps. Batas bawah ini diperlukan
    # untuk setiap sisi karena |d(hub,a)-d(hub,b)| adalah batas segitiga.
    perkiraan = round(K * haversine(*KOORD[a], *KOORD[b]))
    batas_segitiga = abs(JARAK_PDF[a] - JARAK_PDF[b])
    meter = max(perkiraan, batas_segitiga)
    sisi.append((a, b, meter, f"estimasi {K:.3f} x haversine"))

# --- titik sintetis: jalan buntu dari simpul persimpangan ---
for kode, nama, induk, meter_bulat in SINTETIS:
    lat0, lon0 = [s for s in simpul if s[0] == induk][0][3:5]
    # arah spur dibedakan per titik agar tidak bertumpuk
    sudut = math.radians(int(kode[1:]) * 41.0)
    dlat = (meter_bulat / 2 / 111320) * math.cos(sudut)
    dlon = (meter_bulat / 2 / 111320) * math.sin(sudut)
    simpul.append((kode, nama, "tujuan", round(lat0 + dlat, 5), round(lon0 + dlon, 5)))
    sisi.append((induk, kode, meter_bulat, "sintetis (spur, jarak manual)"))

folder_data = os.path.join(AKAR, "data")
os.makedirs(folder_data, exist_ok=True)

with open(os.path.join(folder_data, "nodes.csv"), "w", encoding="utf-8", newline="") as f:
    penulis = csv.writer(f, lineterminator="\n")
    penulis.writerow(["id", "nama", "tipe", "lat", "lon"])
    penulis.writerows(simpul)

with open(os.path.join(folder_data, "edges.csv"), "w", encoding="utf-8", newline="") as f:
    penulis = csv.writer(f, lineterminator="\n")
    penulis.writerow(["asal", "tujuan", "jarak_meter", "sumber"])
    penulis.writerows(sisi)

# --- skenario: uji batas n=0,1,2 lalu eksperimen utama sampai n=15 ---
# URUT = urutan pesanan masuk apa adanya: 7 tujuan diambil berurutan sesuai
# urutan pencarian di Google Maps (Ciputat, Ciputat Timur, Pamulang, ...),
# lalu 8 titik sintetis ditambahkan di belakang. Urutan ini TIDAK dioptimalkan
# -- itulah gunanya baseline: menggambarkan kurir yang mengantar mengikuti
# urutan pesanan masuk / manual.
URUT = ["N01", "N02", "N03", "N04", "N05", "N06", "N07",
        "N08", "N09", "N10", "N11", "N12", "N13", "N14", "N15"]
skenario = [
    ("S00", URUT[:0]),
    ("S01", URUT[:1]),
    ("S02", URUT[:2]),
    ("S05", URUT[:5]),
    ("S06", URUT[:6]),
    ("S08", URUT[:8]),
    ("S10", URUT[:10]),
    ("S12", URUT[:12]),
    ("S15", URUT[:15]),
]
with open(os.path.join(folder_data, "deliveries.csv"), "w", encoding="utf-8", newline="") as f:
    penulis = csv.writer(f, lineterminator="\n")
    penulis.writerow(["scenario", "gudang", "tujuan"])
    for kode, tujuan in skenario:
        penulis.writerow([kode, "N00", ";".join(tujuan)])

print(f"nodes.csv      : {len(simpul)} simpul")
print(f"edges.csv      : {len(sisi)} sisi (dibaca dua arah -> {len(sisi) * 2} berarah)")
print(f"deliveries.csv : {len(skenario)} skenario (n = "
      f"{', '.join(str(len(t)) for _, t in skenario)})")
print(f"faktor k       : {K:.4f}, RMSE terhadap Google Maps: {RMSE:.2f}%")

NAMA = {t[0]: t[1] for t in PDF}
