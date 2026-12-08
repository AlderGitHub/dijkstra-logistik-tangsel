"""
graf.py - graf jalan Tangerang Selatan.

Isi:
    SIMPUL  : kamus id -> nama lokasi
    RUAS    : daftar (a, b, jarak_meter), ditulis satu arah saja
    buat_graf()  -> kamus {simpul: {tetangga: jarak}}

Jarak dalam meter, hasil estimasi dari koordinat landmark (haversine
dikali faktor jalan 1.35). Graf tidak berarah: ruas A-B otomatis
menjadi dua arah A->B dan B->A.
"""

# ---------------------------------------------------------------------------
# 24 simpul di Tangerang Selatan
# ---------------------------------------------------------------------------
SIMPUL = {
    "N00": "Gudang Hub Ciputat",
    "N01": "Ciputat",
    "N02": "Ciputat Timur",
    "N03": "Sawah Lama",
    "N04": "Rempoa",
    "N05": "Pamulang",
    "N06": "Pondok Cabe",
    "N07": "Pondok Aren",
    "N08": "Bintaro Jaya",
    "N09": "Jurangmangu",
    "N10": "Setu",
    "N11": "Muncul",
    "N12": "Serpong",
    "N13": "Rawa Buntu",
    "N14": "Serpong Utara",
    "N15": "Alam Sutera",
    "N16": "Cisauk",
    "N17": "PUSPIPTEK",
    "N18": "BSD City",
    "N19": "Kademangan",
    "N20": "Parung",
    "N21": "Situ Gintung",
    "N22": "Cirendeu",
    "N23": "Kedaung",
}

# ---------------------------------------------------------------------------
# 44 ruas jalan (satu arah penulisan, nanti jadi 88 arah)
# ---------------------------------------------------------------------------
RUAS = [
    ("N00", "N01", 761),
    ("N00", "N02", 1829),
    ("N00", "N22", 2884),
    ("N01", "N02", 2243),
    ("N01", "N03", 959),
    ("N01", "N05", 5751),
    ("N01", "N22", 2139),
    ("N02", "N04", 2123),
    ("N02", "N21", 1522),
    ("N03", "N22", 1351),
    ("N04", "N09", 6283),
    ("N04", "N07", 7096),
    ("N04", "N21", 2161),
    ("N05", "N06", 1825),
    ("N05", "N10", 8736),
    ("N05", "N19", 6706),
    ("N05", "N22", 6470),
    ("N05", "N23", 4188),
    ("N06", "N20", 12103),
    ("N07", "N08", 1954),
    ("N07", "N09", 2860),
    ("N07", "N23", 11112),
    ("N07", "N14", 8122),
    ("N08", "N14", 6757),
    ("N08", "N15", 8153),
    ("N08", "N09", 3018),
    ("N10", "N11", 3340),
    ("N10", "N12", 4233),
    ("N10", "N17", 5865),
    ("N10", "N19", 2360),
    ("N11", "N12", 1501),
    ("N11", "N17", 2686),
    ("N12", "N13", 3175),
    ("N12", "N16", 3730),
    ("N12", "N17", 3077),
    ("N13", "N14", 7116),
    ("N13", "N18", 6154),
    ("N13", "N19", 5402),
    ("N14", "N15", 4861),
    ("N14", "N18", 6444),
    ("N16", "N17", 1829),
    ("N16", "N18", 3753),
    ("N17", "N18", 5357),
    ("N19", "N23", 3175),
]


def buat_graf():
    """Bangun kamus ketetanggaan dua arah dari SIMPUL dan RUAS."""
    graf = {nid: {} for nid in SIMPUL}
    for a, b, jarak in RUAS:
        graf[a][b] = jarak
        graf[b][a] = jarak
    return graf


def nama(simpul):
    """Nama lokasi dari id, atau id itu sendiri kalau tidak dikenal."""
    return SIMPUL.get(simpul, simpul)


def cari_simpul(kueri):
    """Cari id simpul dari id atau nama. None kalau tidak ketemu.

    Menerima: id persis (N07 / n07), nama persis (Ciputat),
    atau potongan nama yang hanya cocok ke satu simpul (ciput).
    """
    teks = kueri.strip()
    if not teks:
        return None

    # 1. coba sebagai id, abaikan besar/kecil huruf
    kandidat = teks.upper()
    if kandidat in SIMPUL:
        return kandidat

    # 2. coba sebagai nama, abaikan besar/kecil huruf
    kunci = " ".join(teks.lower().split())

    persis = [nid for nid, nm in SIMPUL.items() if nm.lower() == kunci]
    if len(persis) == 1:
        return persis[0]

    # 3. potongan nama, hanya diterima kalau hasilnya tunggal
    sebagian = [nid for nid, nm in SIMPUL.items() if kunci in nm.lower()]
    if len(sebagian) == 1:
        return sebagian[0]

    return None


def kandidat_simpul(kueri):
    """Semua simpul yang namanya mengandung kueri. Untuk pesan ambigu."""
    kunci = " ".join(kueri.strip().lower().split())
    if not kunci:
        return []
    return sorted(nid for nid, nm in SIMPUL.items() if kunci in nm.lower())


def daftar_simpul():
    """Cetak semua simpul beserta namanya."""
    for nid in sorted(SIMPUL):
        print(f"  {nid}  {SIMPUL[nid]}")

