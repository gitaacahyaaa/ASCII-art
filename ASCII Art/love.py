"""
Hati ASCII animasi ala "This heart is computer enhanced".

Jalankan:
    python hati_ascii.py            -> hati dari rumus (tanpa library)
    python hati_ascii.py foto.png   -> ubah gambarmu jadi ASCII yang berdenyut
                                       (butuh: pip install pillow)
Berhenti: Ctrl+C
"""
import math
import os
import random
import shutil
import sys
import time

os.system("")  # aktifkan warna ANSI di Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

def ukuran():
    """Sesuaikan ukuran gambar dengan terminal supaya tidak scroll (penyebab hati dobel)."""
    kol, bar = shutil.get_terminal_size((72, 34))
    return max(30, min(72, kol - 1)), max(14, min(34, bar - 1))


W, H = ukuran()                    # ukuran layar (kolom x baris)
RAMP = " .:-=+*#%@R"               # dari tipis ke padat
MERAH = [52, 88, 124, 160, 196, 202, 203, 210, 217, 224, 231]  # gelap -> terang
PESAN = "This heart is for you."

# ---------------------------------------------------------------
# GAMBAR OPSIONAL
# ---------------------------------------------------------------
IMG = None
if len(sys.argv) > 1:
    from PIL import Image
    IMG = Image.open(sys.argv[1]).convert("L")


def sample_image(u, v):
    """u,v dalam -1..1 -> kecerahan 0..1 (None kalau di luar gambar)."""
    if abs(u) > 1 or abs(v) > 1:
        return None
    x = int((u + 1) / 2 * (IMG.width - 1))
    y = int((1 - (v + 1) / 2) * (IMG.height - 1))
    return IMG.getpixel((x, y)) / 255


# ---------------------------------------------------------------
# BENTUK HATI (rumus implisit): (x^2 + y^2 - 1)^3 - x^2 y^3 <= 0
# ---------------------------------------------------------------
def heart_value(x, y):
    f = (x * x + y * y - 1) ** 3 - x * x * y ** 3
    if f > 0:
        return None
    return min(1.0, (-f) ** 0.45)          # makin ke tengah makin padat


def detak(t):
    """Denyut 'lub-dub'."""
    a = max(0.0, math.sin(t * 5.5)) ** 6
    b = max(0.0, math.sin(t * 5.5 - 1.1)) ** 6
    return 1 + 0.09 * a + 0.05 * b


# ---------------------------------------------------------------
# PARTIKEL: hati kecil melayang naik
# ---------------------------------------------------------------
def partikel_baru(acak=True):
    return {
        "x": random.uniform(0, W - 1),
        "y": random.uniform(0, H) if acak else H - 1,
        "v": random.uniform(0.15, 0.45),
        "g": random.choice("♥♥*+·"),
        "w": random.uniform(0, 6.28),
    }


PART = [partikel_baru() for _ in range(18)]


# ---------------------------------------------------------------
# RENDER SATU FRAME
# ---------------------------------------------------------------
def frame(t):
    s = detak(t)
    baris = []
    for r in range(H):
        out, now = [], None
        for c in range(W):
            # koordinat layar -> koordinat dunia (kolom 2x lebih sempit dari baris)
            y = (H / 2 - r) / (H / 2) * 1.45 / s
            x = (c - W / 2) / H * 1.45 / s

            if IMG is None:
                v = heart_value(x, y)
            else:
                b = sample_image(x / 1.2, y / 1.2)
                v = None if b is None else 0.1 + 0.9 * b

            ch, col = " ", None
            if v is not None:
                # gelombang cahaya yang bergerak diagonal
                v = v + 0.22 * math.sin(x * 4 - y * 3 - t * 3.5)
                v = max(0.05, min(1.0, v))
                ch = RAMP[int(v * (len(RAMP) - 1))]
                col = MERAH[int(v * (len(MERAH) - 1))]
            out_ch = (ch, col)

            # partikel di atas bagian kosong
            if ch == " ":
                for p in PART:
                    if int(p["x"] + math.sin(t * 2 + p["w"]) * 1.5) == c and int(p["y"]) == r:
                        out_ch = (p["g"], 211)
                        break

            ch, col = out_ch
            if col != now:
                out.append("\033[0m" if col is None else f"\033[38;5;{col}m")
                now = col
            out.append(ch)
        baris.append("".join(out) + "\033[0m")

    # teks kecil di pojok kiri bawah
    teks = PESAN[:W]
    r0 = H - 3
    baris[r0] = "\033[38;5;250m" + teks + "\033[0m"
    baris[r0 + 1] = "\033[38;5;245m" + "r.".rjust(W) + "\033[0m"
    return "\033[H" + "\n".join(baris)


def main():
    global W, H
    # layar alternatif: tidak ada scroll, hasil bersih & satu hati saja
    sys.stdout.write("\033[?1049h\033[2J\033[?25l")
    t0 = time.time()
    ukuran_lama = (W, H)
    try:
        while True:
            W, H = ukuran()
            if (W, H) != ukuran_lama:          # terminal diubah ukurannya
                sys.stdout.write("\033[2J")
                ukuran_lama = (W, H)
            t = time.time() - t0
            for i, p in enumerate(PART):
                p["y"] -= p["v"]
                if p["y"] < 0 or p["x"] >= W:
                    PART[i] = partikel_baru(acak=False)
                    PART[i]["y"] = H - 1
            sys.stdout.write(frame(t))
            sys.stdout.flush()
            time.sleep(0.04)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")  # balik ke layar normal


if __name__ == "__main__":
    main()