"""Cari posisi hub + faktor skala agar cocok dengan 7 jarak Google Maps di PDF."""
import math

# (nama, lat, lon, jarak_meter_dari_PDF)
TUJUAN = [
    ("Ciputat",       -6.311, 106.748, 3500),
    ("Ciputat Timur", -6.302, 106.760, 3100),
    ("Pamulang",      -6.348, 106.738, 5100),
    ("Pondok Aren",   -6.276, 106.712, 9600),
    ("Setu",          -6.340, 106.680, 11100),
    ("Serpong Utara", -6.260, 106.660, 13900),
    ("Serpong",       -6.320, 106.660, 14700),
]


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def galat(lat, lon, k):
    """Jumlah kuadrat selisih relatif (dalam persen) — lebih adil antar skala."""
    total = 0.0
    for _, tlat, tlon, acuan in TUJUAN:
        tebak = k * haversine(lat, lon, tlat, tlon)
        total += ((tebak - acuan) / acuan) ** 2
    return total * 10000  # dalam satuan persen^2


# --- pencarian kasa lalu penghalusan ---
lat, lon, k = -6.312, 106.753, 1.35
langkah = (0.02, 0.02, 0.3)

for putaran in range(60):
    terbaik = (galat(lat, lon, k), lat, lon, k)
    for dlat in (-langkah[0], 0, langkah[0]):
        for dlon in (-langkah[1], 0, langkah[1]):
            for dk in (-langkah[2], 0, langkah[2]):
                uji = galat(lat + dlat, lon + dlon, k + dk)
                if uji < terbaik[0]:
                    terbaik = (uji, lat + dlat, lon + dlon, k + dk)
    if terbaik[1:] == (lat, lon, k):
        langkah = (langkah[0] / 2, langkah[1] / 2, langkah[2] / 2)
        if langkah[0] < 1e-7:
            break
        continue
    _, lat, lon, k = terbaik

print(f"Hub hasil fit : lat={lat:.5f}  lon={lon:.5f}")
print(f"Faktor skala k: {k:.4f}  (jarak Maps = k x haversine)")
print(f"RMSE galat    : {math.sqrt(galat(lat, lon, k) / len(TUJUAN)):.2f}%")
print()
print(f"{'tujuan':16s}{'PDF':>8s}{'model':>9s}{'galat':>8s}")
for nama, tlat, tlon, acuan in TUJUAN:
    tebak = k * haversine(lat, lon, tlat, tlon)
    print(f"{nama:16s}{acuan:8d}{tebak:9.0f}{(tebak - acuan) / acuan * 100:7.1f}%")
