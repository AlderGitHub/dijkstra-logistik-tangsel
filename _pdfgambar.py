"""Ekstrak gambar JPEG dari PDF (XObject /Subtype /Image /DCTDecode)."""
import os
import re
import sys
import zlib

path = sys.argv[1]
keluar = sys.argv[2]
os.makedirs(keluar, exist_ok=True)
data = open(path, "rb").read()

nomor_ke_stream = {}
for m in re.finditer(rb'(\d+) 0 obj(.*?)endobj', data, re.S):
    nomor_ke_stream[int(m.group(1))] = m.group(2)

jumlah = 0
for nomor, isi in sorted(nomor_ke_stream.items()):
    if b'/Subtype' not in isi or b'/Image' not in isi:
        continue
    m = re.search(rb'stream\r?\n(.*?)\r?\nendstream', isi, re.S)
    if not m:
        continue
    mentah = m.group(1)

    if b'DCTDecode' in isi:
        ekstensi, isi_gambar = '.jpg', mentah
    elif b'FlateDecode' in isi:
        try:
            isi_gambar = zlib.decompress(mentah)
        except Exception:
            continue
        ekstensi = '.raw'
    else:
        continue

    lebar = re.search(rb'/Width\s+(\d+)', isi)
    tinggi = re.search(rb'/Height\s+(\d+)', isi)
    ukuran = f"{lebar.group(1).decode()}x{tinggi.group(1).decode()}" if lebar and tinggi else "?"

    nama = os.path.join(keluar, f"gambar_{nomor:03d}_{ukuran}{ekstensi}")
    with open(nama, 'wb') as f:
        f.write(isi_gambar)
    print(f"obj {nomor:3d}  {ukuran:>12s}  {len(isi_gambar):>9,d} byte  -> {nama}")
    jumlah += 1

print(f"\ntotal {jumlah} gambar")
