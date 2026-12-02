"""
Mawar titik-titik (gaya braille) yang bergerak dan lucu.

Jalankan:  python mawar_titik.py      (berhenti: Ctrl+C)
Tips: perbesar panel terminal supaya mawarnya besar dan detail.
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

# ---------------------------------------------------------------
# PENGATURAN (silakan diubah)
# ---------------------------------------------------------------
WAJAH = True                       # mawar punya mata & senyum? (False = polos)
C_DARK, C_PINK, C_LIGHT = 161, 211, 218     # warna kelopak
C_STEM, C_LEAF, C_VEIN = 71, 78, 65         # batang, daun, tulang daun
C_PETAL = 217                               # kelopak yang jatuh
C_HEART = (204, 211, 218)                   # hati yang melayang
KILAU = "·✦+✧"                              # bentuk kilau

# braille: tiap sel = 2 kolom x 4 baris titik
BIT = {(0, 0): 0x01, (0, 1): 0x02, (0, 2): 0x04, (1, 0): 0x08,
       (1, 1): 0x10, (1, 2): 0x20, (0, 3): 0x40, (1, 3): 0x80}


def ukuran():
    kol, bar = shutil.get_terminal_size((60, 30))
    return max(24, min(64, kol - 1)), max(14, min(34, bar - 1))


# ---------------------------------------------------------------
# KEADAAN ANIMASI (kelopak jatuh, hati, kilau)
# ---------------------------------------------------------------
state = {"size": None, "petals": [], "hearts": [], "sparks": [],
         "next_petal": 0.0, "next_heart": 0.0}


def reset_state(C, R):
    state["size"] = (C, R)
    state["petals"], state["hearts"] = [], []
    state["next_petal"] = state["next_heart"] = 0.0
    random.seed(11)
    state["sparks"] = [(random.randrange(C), random.randrange(R),
                        random.uniform(0, 6.28), random.uniform(0.8, 2.0))
                       for _ in range(max(6, C * R // 90))]


# ---------------------------------------------------------------
# GAMBAR SATU FRAME -> daftar baris berisi (karakter, warna)
# ---------------------------------------------------------------
def build(t, C, R):
    if state["size"] != (C, R):
        reset_state(C, R)

    Wd, Hd = C * 2, R * 4
    dots = [[0] * Wd for _ in range(Hd)]

    def dot(x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < Wd and 0 <= y < Hd:
            dots[y][x] = c

    cx = Wd / 2
    top = Hd * 0.38                  # awal batang (di bawah kepala)
    length = Hd - 1 - top

    def stem_x(u):
        """Posisi x batang di ketinggian u (0 = atas, 1 = bawah)."""
        goyang = 0.05 * Hd * math.sin(t * 1.3 + u * 1.6) * (1 - u) ** 1.2
        lekuk = 0.02 * Hd * math.sin(u * 5)
        return cx + goyang + lekuk

    # --- batang ---
    for y in range(int(top), Hd):
        u = (y - top) / length
        x = stem_x(u)
        dot(x, y, C_STEM)
        dot(x + 1, y, C_STEM)
    for u in (0.42, 0.7):            # duri kecil
        y, x = top + u * length, stem_x(u)
        dot(x + 2, y, C_STEM)
        dot(x + 3, y - 1, C_STEM)

    # --- daun ---
    def leaf(u, ang_deg, L, Wl, col):
        y, x = top + u * length, stem_x(u)
        a = math.radians(ang_deg)
        dx, dy = math.cos(a), math.sin(a)
        mx, my = x + dx * L / 2, y + dy * L / 2
        nx, ny = -dy, dx
        rad = int(L / 2 + Wl + 2)
        for yy in range(int(my) - rad, int(my) + rad + 1):
            for xx in range(int(mx) - rad, int(mx) + rad + 1):
                px_, py_ = xx - mx, yy - my
                al = px_ * dx + py_ * dy
                ac = px_ * nx + py_ * ny
                q = (al / (L / 2)) ** 2 + (ac / Wl) ** 2
                if q <= 1:
                    if abs(ac) < 0.7:
                        dot(xx, yy, C_VEIN)
                    elif (xx + yy) % 2 == 0 or q > 0.7:
                        dot(xx, yy, col)

    leaf(0.30, 200 + 10 * math.sin(t * 1.9), 0.24 * Hd, 0.068 * Hd, C_LEAF)
    leaf(0.58, -25 + 8 * math.sin(t * 1.6 + 1), 0.17 * Hd, 0.05 * Hd, C_LEAF)

    # --- kepala mawar ---
    hx = stem_x(0)
    hy = Hd * 0.26
    Rh = 0.19 * Hd * (1 + 0.03 * math.sin(t * 2.2))     # berdenyut pelan
    rx, ry = Rh, Rh * 0.85
    for yy in range(int(hy - ry) - 2, int(hy + ry) + 3):
        for xx in range(int(hx - rx) - 2, int(hx + rx) + 3):
            nx, ny = (xx - hx) / rx, (yy - hy) / ry
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            edge = 1 + 0.07 * math.cos(5 * ang + 0.4) - 0.28 * max(0, ny) ** 2
            if r <= edge:
                sp = (r * 3.0 - ang / (2 * math.pi) * 1.3 - t * 0.15) % 1
                if r > edge - 0.12 or sp < 0.3 or r < 0.15:
                    c = C_DARK
                elif (xx + yy) % 2 == 0:
                    c = C_LIGHT if ny < -0.2 else C_PINK
                else:
                    continue
                dot(xx, yy, c)

    # --- kelopak jatuh ---
    if t >= state["next_petal"]:
        state["next_petal"] = t + random.uniform(0.9, 1.6)
        state["petals"].append({"x": hx + random.uniform(-rx, rx) * 0.7,
                                "y": hy + ry * 0.6,
                                "v": random.uniform(0.35, 0.7),
                                "ph": random.uniform(0, 6.28)})
    for p in state["petals"]:
        p["y"] += p["v"]
        px_ = p["x"] + math.sin(t * 2 + p["ph"]) * 0.05 * Hd
        flip = int(t * 3 + p["ph"]) % 2
        for dx in (-1, 0, 1):
            for dy in (0, 1):
                dot(px_ + dx, p["y"] + (dy if flip else -dy), C_PETAL)
    state["petals"] = [p for p in state["petals"] if p["y"] < Hd]

    # --- sel braille ---
    over = {}   # (baris, kolom) -> (karakter, warna, paksa)

    # hati melayang naik
    if t >= state["next_heart"]:
        state["next_heart"] = t + random.uniform(1.3, 2.2)
        state["hearts"].append({"c": hx / 2 + random.uniform(-3, 3),
                                "r": hy / 4 - 2,
                                "v": random.uniform(0.12, 0.22),
                                "col": random.choice(C_HEART),
                                "ph": random.uniform(0, 6.28)})
    for h in state["hearts"]:
        h["r"] -= h["v"]
        cc = int(h["c"] + math.sin(t * 2.5 + h["ph"]) * 1.5)
        over[(int(h["r"]), cc)] = ("♥", h["col"], True)
    state["hearts"] = [h for h in state["hearts"] if h["r"] > 0]

    # kilau berkelap-kelip
    for (c, r, ph, sp) in state["sparks"]:
        k = int((math.sin(t * sp + ph) + 1) * 0.5 * (len(KILAU) - 0.01))
        if math.sin(t * sp + ph) > 0.1:
            over.setdefault((r, c), (KILAU[k], 229, False))

    # wajah lucu
    if WAJAH:
        r0, c0 = int(hy / 4), int(hx / 2)
        kedip = (t % 3.6) > 3.45
        over[(r0, c0 - 2)] = ("-" if kedip else "•", 255, True)
        over[(r0, c0 + 2)] = ("-" if kedip else "•", 255, True)
        over[(r0 + 1, c0)] = ("‿", 255, True)

    rows = []
    for r in range(R):
        row = []
        for c in range(C):
            bits, cols = 0, {}
            for (dx, dy), b in BIT.items():
                col = dots[r * 4 + dy][c * 2 + dx]
                if col:
                    bits |= b
                    cols[col] = cols.get(col, 0) + 1
            ch, color = " ", None
            if bits:
                ch, color = chr(0x2800 + bits), max(cols, key=cols.get)
            ov = over.get((r, c))
            if ov and (ov[2] or not bits):
                ch, color = ov[0], ov[1]
            row.append((ch, color))
        rows.append(row)
    return rows


def to_text(rows):
    lines = []
    for row in rows:
        out, now = [], None
        for ch, col in row:
            if col != now:
                out.append("\033[0m" if col is None else f"\033[38;5;{col}m")
                now = col
            out.append(ch)
        lines.append("".join(out) + "\033[0m")
    return "\033[H" + "\n".join(lines)


def main():
    sys.stdout.write("\033[?1049h\033[2J\033[?25l")   # layar alternatif, kursor hilang
    t0 = time.time()
    lama = ukuran()
    try:
        while True:
            C, R = ukuran()
            if (C, R) != lama:
                sys.stdout.write("\033[2J")
                lama = (C, R)
            sys.stdout.write(to_text(build(time.time() - t0, C, R)))
            sys.stdout.flush()
            time.sleep(0.05)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")


if __name__ == "__main__":
    main()