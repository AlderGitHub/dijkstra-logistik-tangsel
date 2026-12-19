"""Ekstrak teks PDF yang memakai font subset Identity-H (ArialMT)."""
import re
import sys
import zlib

path = sys.argv[1]
data = open(path, "rb").read()

# --- 1. kumpulkan semua objek ---
objek = {}
for m in re.finditer(rb'(\d+) 0 obj(.*?)endobj', data, re.S):
    objek[int(m.group(1))] = m.group(2)


def stream_dari(isi):
    m = re.search(rb'stream\r?\n(.*?)endstream', isi, re.S)
    if not m:
        return None
    raw = m.group(1)
    if b'FlateDecode' in isi:
        try:
            return zlib.decompress(raw)
        except Exception:
            return None
    return raw


# --- 2. baca semua cmap ToUnicode -> {font_obj: {kode: char}} ---
cmap_per_obj = {}
for nomor, isi in objek.items():
    if b'/ToUnicode' not in isi:
        continue
    m = re.search(rb'/ToUnicode\s+(\d+) 0 R', isi)
    if not m:
        continue
    isi_cmap = stream_dari(objek.get(int(m.group(1)), b''))
    if not isi_cmap:
        continue
    peta = {}
    for blok in re.findall(rb'beginbfchar(.*?)endbfchar', isi_cmap, re.S):
        for kode, huruf in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blok):
            peta[int(kode, 16)] = bytes.fromhex(huruf.decode()).decode('utf-16-be', 'ignore')
    for blok in re.findall(rb'beginbfrange(.*?)endbfrange', isi_cmap, re.S):
        baris = re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blok)
        for awal, akhir, huruf in baris:
            a, b = int(awal, 16), int(akhir, 16)
            dasar = int(huruf, 16)
            for i in range(b - a + 1):
                try:
                    peta[a + i] = chr(dasar + i)
                except ValueError:
                    pass
    cmap_per_obj[nomor] = peta

# --- 3. petakan nama font (/F4) -> objek font, per halaman ---
nama_ke_objek = {}
for m in re.finditer(rb'/Font\s*<<(.*?)>>', data, re.S):
    for nama, nomor in re.findall(rb'/(F\d+)\s+(\d+) 0 R', m.group(1)):
        nama_ke_objek[nama.decode()] = int(nomor)

# --- 4. ekstrak teks dari content stream ---
kunci_font = None
hasil = []
for m in re.finditer(rb'stream\r?\n(.*?)endstream', data, re.S):
    try:
        isi = zlib.decompress(m.group(1))
    except Exception:
        continue
    if b'Tj' not in isi and b'TJ' not in isi:
        continue

    baris = []
    for potong in re.split(rb'\n(?=[^<]*?(?:BT|ET)\b)', isi):
        fm = re.search(rb'/(F\d+)\s+[\d.]+\s+Tf', potong)
        if fm:
            kunci_font = nama_ke_objek.get(fm.group(1).decode())
        peta = cmap_per_obj.get(kunci_font, {})
        teks = ''
        for hexa in re.findall(rb'<([0-9A-Fa-f]+)>\s*Tj', potong):
            h = hexa.decode()
            for i in range(0, len(h), 4):
                kode = int(h[i:i + 4], 16)
                teks += peta.get(kode, '?')
        for blok in re.findall(rb'\[(.*?)\]\s*TJ', potong, re.S):
            for hexa in re.findall(rb'<([0-9A-Fa-f]+)>', blok):
                h = hexa.decode()
                for i in range(0, len(h), 4):
                    kode = int(h[i:i + 4], 16)
                    teks += peta.get(kode, '?')
            for spasi in re.findall(rb'(-\d+)\s*\]', blok):
                if int(spasi) < -100:
                    teks += ' '
        if teks.strip():
            baris.append(teks)
    if baris:
        hasil.append('\n'.join(baris))

print('\n\n=== HALAMAN BARU ===\n\n'.join(hasil))
