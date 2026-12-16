"""Pixel-art TikTok renderer: 180x320 pixel canvas upscaled 6x to 1080x1920, word captions on top."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S, FPS = 180, 320, 6, 30
_FONTS = os.environ.get("FONT_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts"))
FONT_PX = os.path.join(_FONTS, "PressStart2P-Regular.ttf")
FONT_CAP = os.path.join(_FONTS, "Silkscreen-Bold.ttf")
meta = json.load(open("vo_meta.json"))
rng = np.random.default_rng(7)

# ---------- palette ----------
C = dict(void=(7, 7, 18), black=(0, 0, 0), navy=(29, 43, 83), purple=(126, 37, 83), dgreen=(0, 135, 81),
         brown=(171, 82, 54), dgray=(95, 87, 79), lgray=(194, 195, 199), white=(255, 241, 232), red=(255, 0, 77),
         orange=(255, 163, 0), yellow=(255, 236, 39), green=(0, 228, 54), blue=(41, 173, 255),
         lav=(131, 118, 156), pink=(255, 119, 168), peach=(255, 204, 170), dblue=(17, 29, 53), sky=(98, 190, 255),
         ice=(200, 235, 255), magma=(255, 80, 20), dbrown=(90, 50, 35), olive=(120, 110, 40))
P = {k: np.array(v, dtype=np.float32) for k, v in C.items()}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
BAY = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

# ---------- helpers ----------
def canvas(col="void"):
    return np.tile(P[col], (H, W, 1)).copy()

STARS = [(rng.integers(0, W), rng.integers(0, H), rng.random(), rng.random() * 6.28) for _ in range(140)]

def stars(img, t, bright=1.0, ymax=H):
    for x, y, b, ph in STARS:
        if y >= ymax: continue
        tw = 0.6 + 0.4 * math.sin(t * 3 + ph)
        v = b * tw * bright
        if v > 0.75: img[y, x] = P["white"]
        elif v > 0.45: img[y, x] = P["lgray"]
        elif v > 0.25: img[y, x] = P["lav"]

def disc_mask(cx, cy, r):
    return ((XX - cx) ** 2 + (YY - cy) ** 2) <= r * r

def put(img, mask, col):
    img[mask] = P[col] if isinstance(col, str) else col

def dither(img, mask, amount, col):
    """Ordered-dither blend toward col by amount (0..1)."""
    m = mask & (BAY < amount)
    img[m] = P[col]

def rect(img, x0, y0, x1, y1, col):
    x0, x1 = int(max(0, x0)), int(min(W, x1)); y0, y1 = int(max(0, y0)), int(min(H, y1))
    if x1 > x0 and y1 > y0: img[y0:y1, x0:x1] = P[col] if isinstance(col, str) else col

# value-noise earth map
def noise2(w, h, scale, seed):
    r = np.random.default_rng(seed); g = r.random((h // scale + 2, w // scale + 2))
    ys, xs = np.mgrid[0:h, 0:w] / scale
    y0, x0 = ys.astype(int), xs.astype(int); fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx; b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy
EMAP = 0.65 * noise2(128, 64, 12, 3) + 0.35 * noise2(128, 64, 5, 4)

def sphere(img, cx, cy, r, kind, rot=0.0, light=(-1, -0.3), lit=1.0, freeze=0.0):
    m = disc_mask(cx, cy, r)
    nx = (XX - cx) / r; ny = (YY - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lx, ly = light; ln = math.hypot(lx, ly, 0.6)
    shade = (nx * lx + ny * ly + nz * 0.6) / ln * lit
    if kind == "earth":
        lon = (np.arctan2(nx, nz) / math.pi * 0.5 + 0.5 + rot) % 1.0
        lat = np.arcsin(np.clip(ny, -1, 1)) / math.pi + 0.5
        land = EMAP[(lat * 63).astype(int).clip(0, 63), (lon * 127).astype(int) % 128] > 0.52
        polar = np.abs(lat - 0.5) > 0.42 - freeze * 0.4
        day = np.where(land, 1, 0)
        put(img, m & ~land, "blue"); put(img, m & land, "green")
        put(img, m & land & (BAY > 0.7), "dgreen")
        put(img, m & polar, "white")
        if freeze > 0: dither(img, m & ~polar, freeze, "ice")
        dark = m & (shade < 0.15)
        put(img, dark & ~land & ~polar, "navy"); put(img, dark & (land | polar), "dblue")
        dither(img, m & (shade >= 0.15) & (shade < 0.35), 0.5, "navy")
        if lit < 0.05:  # no sun at all: whole planet in shadow, faint ice glints
            put(img, m, "dblue"); dither(img, m & (land | polar), 0.25, "navy")
            if freeze > 0: dither(img, m, freeze * 0.3, "lav")
    elif kind == "moon":
        put(img, m, "lgray")
        for ox, oy, rr in [(-0.3, -0.2, 0.22), (0.25, 0.3, 0.18), (0.35, -0.35, 0.12), (-0.1, 0.45, 0.1)]:
            put(img, m & disc_mask(cx + ox * r, cy + oy * r, rr * r), "dgray")
        dither(img, m & (shade < 0.4), 0.5, "dgray")
        put(img, m & (shade < 0.1), "navy")
    return m

def sun(img, cx, cy, r, t, glitch=0.0):
    for i, (col, k) in enumerate([("red", 1.55), ("orange", 1.3)]):
        ang = np.arctan2(YY - cy, XX - cx); d = np.hypot(XX - cx, YY - cy)
        rr = r * k * (1 + 0.06 * np.sin(ang * 9 + t * 4 + i) + 0.04 * np.sin(ang * 5 - t * 3))
        mm = d <= rr
        dither(img, mm, 0.35 if i == 0 else 0.6, col)
    put(img, disc_mask(cx, cy, r), "yellow")
    put(img, disc_mask(cx + r * 0.25, cy + r * 0.25, r * 0.55) & (BAY > 0.5), "orange")
    put(img, disc_mask(cx - r * 0.35, cy - r * 0.35, r * 0.3), "white")
    if glitch > 0:
        for _ in range(int(glitch * 18)):
            y = rng.integers(int(cy - r * 1.6), int(cy + r * 1.6)); y = int(np.clip(y, 0, H - 3))
            sh = rng.integers(-14, 15); h = rng.integers(1, 4)
            img[y:y + h] = np.roll(img[y:y + h], sh, axis=1)
            if rng.random() < 0.4: img[y:y + h, :, rng.integers(0, 3)] = 255

_fcache = {}
def font(path, size):
    k = (path, size)
    if k not in _fcache: _fcache[k] = ImageFont.truetype(path, size)
    return _fcache[k]

def ptext(pil, txt, cx, y, col="white", size=8, outline="black", anchor="mt"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, size)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1), (0, 2), (1, 2), (-1, 2)]:
        d.text((cx + dx, y + dy), txt, font=f, fill=C[outline], anchor=anchor)
    d.text((cx, y), txt, font=f, fill=C[col], anchor=anchor)

def chip(pil, txt, y=34, col="black", bg="yellow"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f)
    x0 = (W - w) / 2 - 5
    d.rectangle([x0 - 1, y - 5, x0 + w + 11, y + 12], fill=C["black"])
    d.rectangle([x0, y - 4, x0 + w + 10, y + 11], fill=C[bg])
    d.text((W / 2, y), txt, font=f, fill=C[col], anchor="mt")

def word_time(sid, needle):
    m = next(x for x in meta if x["id"] == sid)
    for w, s, e in m["words"]:
        if needle.lower() in w.lower(): return s
    return m["dur"] / 2

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---------- scenes: f(t, dur) -> (np image, overlay callback, shake) ----------
def sc_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tv = word_time("hook", "vanished") + 0.15
    sphere(img, 132, 205, 16, "earth", rot=t * 0.05, light=(-1, -0.6))
    shake = 0
    if t < tv:
        sun(img, 58, 150, 30 + 1.5 * math.sin(t * 2), t, glitch=max(0, (t - (tv - 0.6)) / 0.6))
    elif t < tv + 0.12:
        img[:] = P["white"]; shake = 4
    else:
        k = ease((t - tv) / 0.5)
        sun(img, 58, 150, 30 * (1 - k), t, glitch=1 - k) if k < 1 else None
        shake = 3 * (1 - k)
    def ov(pil):
        ptext(pil, "WHAT IF THE", W / 2, 34, "white", 12)
        ptext(pil, "SUN", W / 2, 52, "yellow", 20)
        ptext(pil, "DISAPPEARED?", W / 2, 78, "white", 12)
    return img, ov, shake

def sc_delay(t, d):
    img = canvas(); stars(img, t, 0.8)
    for a in range(0, 360, 20):  # ghost ring where the sun was
        x = int(40 + 26 * math.cos(math.radians(a + t * 20))); y = int(150 + 26 * math.sin(math.radians(a + t * 20)))
        img[y, x] = P["dgray"]
    ex, ey = 140, 150
    tail = 40 + (ex - 40 + 20) * ease(t / d)  # trailing edge of the last sunlight
    for i in range(0, 5):
        band = (XX > tail) & (XX < ex) & (np.abs(YY - ey) < 6 + i * 3) & (BAY < 0.5 - i * 0.1)
        put(img, band, "yellow" if i < 2 else "orange")
    # photon pixels streaming
    for k in range(14):
        px = (tail + ((t * 70 + k * 23) % max(1, ex - tail))) if ex > tail else -10
        py = ey + ((k * 37) % 21) - 10
        if 0 <= px < W: img[int(py), int(px)] = P["white"]
    lit = 1.0 if tail < ex - 14 else max(0.0, 1 - (tail - (ex - 14)) / 14)
    sphere(img, ex, ey, 14, "earth", rot=t * 0.05, light=(-1, -0.2), lit=lit)
    secs = int(round(500 * (1 - ease(t / d))))
    def ov(pil):
        ptext(pil, "LIGHT STILL", W / 2, 30, "white", 8)
        ptext(pil, "ON ITS WAY", W / 2, 42, "white", 8)
        ptext(pil, f"{secs // 60}:{secs % 60:02d}", W / 2, 66, "red" if secs < 60 else "yellow", 24)
    return img, ov, 0

def sc_dark(t, d):
    td = word_time("dark", "darkness") - 0.05
    night = t >= td
    img = canvas("navy" if night else "sky")
    if night: stars(img, t, 1.0, ymax=200)
    else:
        put(img, YY > 120, "blue"); dither(img, (YY > 90) & (YY <= 120), 0.5, "blue")
        sun(img, 130, 70, 14, t)
    r = np.random.default_rng(11); x = 0
    while x < W:  # skyline
        bw = int(r.integers(14, 30)); bh = int(r.integers(60, 150))
        col = "dblue" if night else ["lav", "dgray", "lgray"][int(r.integers(0, 3))]
        rect(img, x, H - bh, x + bw, H, col)
        for wy in range(H - bh + 6, H - 6, 8):
            for wx in range(x + 3, x + bw - 3, 6):
                on = r.random()
                if night: c = "yellow" if (on < 0.55 + 0.1 * math.sin(t * 5 + wx)) and t > td + 0.25 + on * 0.6 else "black"
                else: c = "navy" if on < 0.5 else "sky"
                rect(img, wx, wy, wx + 3, wy + 4, c)
        x += bw + 1
    shake = 4 * max(0, 1 - (t - td) / 0.4) if night else 0
    if td <= t < td + 0.08: img[:] = P["black"]
    def ov(pil): chip(pil, "T+ 8 MIN 20 SEC")
    return img, ov, shake

def sc_moon(t, d):
    img = canvas("navy"); dither(img, YY > 150, 0.5, "void"); put(img, YY > 220, "void")
    tg = word_time("moon", "disappears")
    k = ease((t - tg) / 1.0)
    stars(img, t, 0.7 + 0.5 * k)
    if k < 1:
        m = sphere(img, 90, 120, 34, "moon", light=(-0.6, -0.4))
        gone = m & (BAY < k)
        img[gone] = P["navy"]
        for x, y, b, ph in STARS:
            if gone[y, x] and b > 0.4: img[y, x] = P["lgray"]
    # hills silhouette
    put(img, YY > 250 + 10 * np.sin(XX / 17) + 6 * np.sin(XX / 7), "black")
    def ov(pil): chip(pil, "THE MOON GOES DARK", bg="lgray")
    return img, ov, 0

def sc_orbit(t, d):
    img = canvas(); stars(img, t, 0.7)
    cx, cy, R = 90, 165, 62
    for a in range(0, 360, 6):
        x = int(cx + R * math.cos(math.radians(a))); y = int(cy + R * math.sin(math.radians(a)))
        img[y, x] = P["dgray"]
    for a in range(0, 360, 30):
        x = int(cx + 9 * math.cos(math.radians(a))); y = int(cy + 9 * math.sin(math.radians(a)))
        img[y, x] = P["dgray"]
    ts = word_time("orbit", "stops"); w = 1.1
    ang0 = -2.2
    trail = []
    for tt in np.linspace(max(0, t - 1.4), t, 40):
        if tt < ts: a = ang0 + w * tt; p = (cx + R * math.cos(a), cy + R * math.sin(a))
        else:
            a = ang0 + w * ts; v = (-math.sin(a) * R * w, math.cos(a) * R * w)
            p = (cx + R * math.cos(a) + v[0] * (tt - ts), cy + R * math.sin(a) + v[1] * (tt - ts))
        trail.append(p)
    for i, (x, y) in enumerate(trail[:-1]):
        if 0 <= x < W and 0 <= y < H and BAY[int(y), int(x)] < i / len(trail): img[int(y), int(x)] = P["blue"]
    ex, ey = trail[-1]
    if -10 < ex < W + 10 and -10 < ey < H + 10:
        sphere(img, ex, ey, 7, "earth", rot=t * 0.2, light=(0, 0), lit=0.0)
    # dashed tangent arrow after release
    if t > ts:
        a = ang0 + w * ts; v = (-math.sin(a), math.cos(a))
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        for s in range(0, 260, 4):
            if (s // 4) % 2 == 0:
                x, y = int(px + v[0] * s), int(py + v[1] * s)
                if 0 <= x < W and 0 <= y < H and img[y, x].sum() < 120: img[y, x] = P["red"]
    def ov(pil): chip(pil, "NO MORE ORBIT", bg="red", col="white")
    return img, ov, 0

def tree(img, x, base, h, leaf, trunk="brown", sway=0):
    rect(img, x - 2, base - h, x + 2, base, trunk)
    m = disc_mask(x + sway, base - h - 6, h * 0.45) | disc_mask(x - h * 0.3 + sway, base - h + 2, h * 0.32) | disc_mask(x + h * 0.3 + sway, base - h + 2, h * 0.32)
    put(img, m, leaf); dither(img, m & (YY > base - h), 0.4, "black")

def sc_plants(t, d):
    k = ease(t / (d * 0.8))
    img = canvas("dblue"); stars(img, t, 0.8, ymax=200)
    put(img, YY > 240, "dbrown"); dither(img, YY > 236, 0.5, "dbrown")
    g = ["green", "olive", "brown"][min(2, int(k * 3))]
    for i, x in enumerate(range(6, W, 7)):
        hgt = 10 - int(k * 7 * ((i % 3) / 2 + 0.5))
        for j in range(max(1, hgt)):
            lean = int(j * k * 0.5) if i % 2 else -int(j * k * 0.5)
            rect(img, x + lean, 239 - j, x + lean + 1, 240 - j, g)
        if i % 4 == 1:  # flowers droop and fade
            fy = 239 - max(1, hgt) - 1; col = "pink" if k < 0.4 else ("lav" if k < 0.7 else "dgray")
            rect(img, x - 1 + (2 if k > 0.5 else 0), fy + int(k * 4), x + 2 + (2 if k > 0.5 else 0), fy + 2 + int(k * 4), col)
    tree(img, 40, 240, 30, ["green", "dgreen", "olive"][min(2, int(k * 3))], sway=math.sin(t) * 1)
    tree(img, 135, 240, 46, "dgreen", sway=math.sin(t * 0.8) * 1)  # the big survivor
    for lx in range(6):  # falling leaves from small tree
        p = (t * 0.6 + lx * 0.17) % 1
        rect(img, 30 + lx * 4 + 6 * math.sin(p * 9), 205 + p * 34, 32 + lx * 4 + 6 * math.sin(p * 9), 206 + p * 34, "olive" if k > 0.3 else "green")
    def ov(pil): chip(pil, "NO PHOTOSYNTHESIS", bg="green")
    return img, ov, 0

def thermo(img, pil_ops, x, y0, y1, frac):
    rect(img, x - 4, y0 - 2, x + 5, y1 + 2, "black"); rect(img, x - 3, y0 - 1, x + 4, y1 + 1, "white")
    rect(img, x - 1, y0 + 1, x + 2, y1, "lgray")
    fy = y1 - (y1 - y0) * frac
    rect(img, x - 1, fy, x + 2, y1, "blue" if frac < 0.45 else "red")
    put(img, disc_mask(x + 0.5, y1 + 6, 8), "black"); put(img, disc_mask(x + 0.5, y1 + 6, 7), "white")
    put(img, disc_mask(x + 0.5, y1 + 6, 5), "blue" if frac < 0.45 else "red")

def snow(img, t, n=70, speed=40):
    for i in range(n):
        x = (i * 53 + math.sin(t * 1.3 + i) * 6) % W; y = (i * 97 + t * speed * (0.6 + (i % 5) / 6)) % H
        img[int(y), int(x)] = P["white"] if i % 3 else P["lgray"]

def sc_week(t, d):
    img = canvas("navy"); stars(img, t, 0.6, ymax=200)
    k = ease(t / (d * 0.85))
    put(img, YY > 230 + 8 * np.sin(XX / 23), "dgray"); dither(img, YY > 228 + 8 * np.sin(XX / 23), k, "white")
    put(img, (YY > 228 + 8 * np.sin(XX / 23)) & (YY < 236 + 8 * np.sin(XX / 23)), "white" if k > 0.5 else "lgray")
    temp = 15 + (-18 - 15) * k
    thermo(img, None, 140, 100, 200, (temp + 80) / 110)
    snow(img, t, int(20 + 60 * k))
    def ov(pil):
        chip(pil, "WEEK 1", bg="blue", col="white")
        ptext(pil, f"{temp:+.0f}°C" if abs(temp) >= 1 else "0°C", 70, 120, "ice" if temp < 0 else "orange", 16)
    return img, ov, 0

def sc_year(t, d):
    img = canvas("void"); stars(img, t, 1.0, ymax=190)
    k = ease(t / (d * 0.7))
    put(img, YY > 190, "navy")
    for y in range(190, H, 1):  # ice sheet spreading from horizon to front
        if (y - 190) / (H - 190) < k: rect(img, 0, y, W, y + 1, "ice" if (y // 4) % 2 else "white")
    # cracks
    r = np.random.default_rng(5)
    if k > 0.6:
        for c in range(6):
            x, y = r.integers(10, W - 10), r.integers(200, H - 10)
            for s in range(int(30 * (k - 0.6) / 0.4)):
                x += r.integers(-1, 2); y += r.integers(-1, 2)
                if 0 <= x < W and 190 < y < H: img[y, x] = P["lav"]
    temp = -18 + (-73 + 18) * k
    thermo(img, None, 150, 70, 160, (temp + 80) / 110)
    shake = 2 if 0.6 < k < 0.7 else 0
    def ov(pil):
        chip(pil, "YEAR 1", bg="ice")
        ptext(pil, f"{temp:.0f}°C", 74, 100, "ice", 16)
    return img, ov, shake

def sc_twist(t, d):
    img = canvas("void"); stars(img, t, 0.7, ymax=60)
    top = 60
    rect(img, 0, top, W, top + 26, "white"); dither(img, (YY >= top + 18) & (YY < top + 26), 0.5, "ice")
    wave = top + 26 + 2 * np.sin(XX / 9 + t * 2)
    put(img, (YY > wave) & (YY < 220), "navy"); dither(img, (YY > wave) & (YY < 220), 0.25 + 0.1 * math.sin(t * 2), "blue")
    put(img, YY >= 220, "dbrown"); dither(img, (YY >= 220) & (YY < 232), 0.5, "dgray")
    pulse = 0.5 + 0.5 * math.sin(t * 3)
    core = disc_mask(90, 330, 70 + 3 * pulse)
    put(img, core, "red"); put(img, disc_mask(90, 330, 50), "magma"); put(img, disc_mask(90, 330, 30), "orange")
    dither(img, disc_mask(90, 330, 82 + 4 * pulse) & ~core & (YY > 232), 0.4, "red")
    for i in range(10):  # heat rising
        x = 40 + i * 11; y = 218 - ((t * 25 + i * 17) % 120)
        if y > top + 30: img[int(y), int(x + 2 * math.sin(t * 4 + i))] = P["orange"]
    def ov(pil):
        chip(pil, "1,000,000+ YEARS", bg="orange")
        ptext(pil, "ICE", W / 2, top + 9, "navy", 8, outline="white")
        ptext(pil, "LIQUID OCEAN", W / 2, 140, "ice", 8, outline="navy")
        ptext(pil, "HOT CORE", W / 2, 290, "yellow", 8)
    return img, ov, 0

def sc_vents(t, d):
    img = canvas("void"); dither(img, YY > 0, 0.15, "navy")
    put(img, YY > 260 + 6 * np.sin(XX / 13), "dbrown"); dither(img, YY > 262 + 6 * np.sin(XX / 13), 0.4, "dgray")
    for cx, h in [(60, 90), (125, 60)]:  # chimneys
        rect(img, cx - 8, 265 - h, cx + 8, 268, "dgray"); dither(img, (XX > cx - 8) & (XX < cx + 8) & (YY > 265 - h) & (YY < 268), 0.3, "black")
        rect(img, cx - 4, 263 - h, cx + 4, 266 - h, "orange")
        put(img, disc_mask(cx, 265 - h, 14) & (BAY < 0.25 + 0.15 * math.sin(t * 5)), "magma")
        for i in range(26):  # smoke plume
            p = (t * 0.5 + i / 26) % 1
            x = cx + math.sin(p * 8 + i) * p * 14; y = 262 - h - p * 160
            if y > 0: put(img, disc_mask(x, y, 2 + p * 4) & (BAY < 0.4 * (1 - p)), "dgray")
        for wx in range(cx - 18, cx + 20, 5):  # tube worms
            if abs(wx - cx) < 10: continue
            hh = 10 + (wx * 7) % 8
            rect(img, wx, 262 - hh, wx + 2, 263, "white"); rect(img, wx - 1, 260 - hh, wx + 3, 264 - hh, "red")
    for i in range(5):  # shrimp / fish
        x = (i * 41 + t * (12 + i * 3)) % (W + 20) - 10; y = 150 + i * 18 + 4 * math.sin(t * 2 + i)
        rect(img, x, y, x + 6, y + 3, "peach" if i % 2 else "pink"); rect(img, x - 2, y + 1, x, y + 2, "pink")
        if 0 <= int(x) + 5 < W: img[int(y), int(x) + 5] = P["black"]
    for i in range(18):
        x = 60 + 30 * math.sin(i) + 4 * math.sin(t * 3 + i); y = 170 - ((t * 30 + i * 13) % 160)
        if 0 <= y < H and 0 <= x < W: img[int(y), int(x)] = P["ice"]
    def ov(pil): chip(pil, "LIFE GOES ON", bg="pink")
    return img, ov, 0

def person(img, x, y, col):
    rect(img, x, y, x + 3, y + 3, "peach"); rect(img, x - 1, y + 3, x + 4, y + 8, col); rect(img, x, y + 8, x + 1, y + 11, "navy"); rect(img, x + 2, y + 8, x + 3, y + 11, "navy")

def sc_humans(t, d):
    img = canvas("void"); stars(img, t, 0.9, ymax=110)
    put(img, YY > 110, "white"); put(img, YY > 116, "dbrown"); dither(img, YY > 116, 0.3, "black")
    # volcano on surface
    vol = (YY > 50 + np.abs(XX - 140) * 1.4) & (YY <= 116) & (np.abs(XX - 140) < 48)
    put(img, vol, "dgray"); put(img, vol & (BAY < 0.3), "black")
    put(img, (np.abs(XX - 140) < 5 + (YY - 50) * 0.15) & (YY > 50) & (YY < 116) & (BAY < 0.6), "magma")
    for i in range(10):
        p = (t * 0.7 + i / 10) % 1; put(img, disc_mask(140 + math.sin(i * 3) * p * 18, 50 - p * 40, 1 + p * 3) & (BAY < 0.6 * (1 - p)), "orange")
    # bunker rooms
    for rx, ry in [(14, 140), (70, 140), (14, 190), (70, 190)]:
        rect(img, rx, ry, rx + 50, ry + 36, "lgray"); rect(img, rx + 2, ry + 2, rx + 48, ry + 34, "navy")
        rect(img, rx + 22, ry + 3, rx + 28, ry + 5, "yellow")
        put(img, (XX > rx + 2) & (XX < rx + 48) & (YY > ry + 4) & (YY < ry + 34) & (BAY < 0.12), "yellow")
        for k in range(2):
            px = rx + 8 + ((t * 10 * (1 if k else -1) + k * 20 + rx) % 30)
            person(img, int(px), ry + 22, ["red", "blue", "green", "orange"][(rx + ry + k) % 4])
    rect(img, 36, 116, 42, 140, "lgray")  # shaft
    # geothermal pipe glowing from magma
    rect(img, 124, 116, 130, 300, "dgray")
    flow = int((t * 40) % 12)
    for y in range(120 + flow, 300, 12): rect(img, 125, y, 129, y + 4, "orange")
    rect(img, 64, 205, 125, 209, "dgray")
    put(img, disc_mask(127, 330, 40), "magma"); put(img, disc_mask(127, 330, 25), "orange")
    def ov(pil): chip(pil, "HUMANS GO UNDERGROUND", bg="lgray")
    return img, ov, 0

def sc_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    sx = int(t * 8) % W
    for x, y, b, ph in STARS:  # parallax streaks
        if b > 0.7: rect(img, (x - sx) % W, y, (x - sx) % W + 3, y + 1, "lav")
    sphere(img, 90, 150 + 3 * math.sin(t * 1.5), 30, "earth", rot=t * 0.03, lit=0.0, freeze=1.0)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 34, "yellow", 16)
        ptext(pil, "FOR MORE", W / 2, 56, "white", 8)
        ptext(pil, "WHAT IFS", W / 2, 68, "white", 8)
        if int(t * 3) % 2: ptext(pil, "COMMENT", W / 2, 205, "pink", 8); ptext(pil, "BELOW", W / 2, 216, "pink", 8)
    return img, ov, 0

SCENES = dict(hook=sc_hook, delay=sc_delay, dark=sc_dark, moon=sc_moon, orbit=sc_orbit, plants=sc_plants,
              week=sc_week, year=sc_year, twist=sc_twist, vents=sc_vents, humans=sc_humans, outro=sc_outro)

# A video folder supplies its own scenes: SCENES=scenes.py replaces the built-in demo scenes.
if os.environ.get("SCENES"): exec(open(os.environ["SCENES"]).read())

# ---------- timeline ----------
LEAD, GAP = 0.15, float(os.environ.get("GAP", "0.30"))
timeline, t0 = [], 0.0
for i, m in enumerate(meta):
    start_vo = t0 + (LEAD if i == 0 else 0.1)
    dur = (start_vo - t0) + m["dur"] + (GAP if i < len(meta) - 1 else float(os.environ.get("TAIL", "1.2")))
    timeline.append(dict(id=m["id"], start=t0, dur=dur, vo=start_vo, words=m["words"]))
    t0 += dur
TOTAL = t0
json.dump([{k: v for k, v in s.items() if k != "words"} for s in timeline], open("timeline.json", "w"), indent=1)

# caption pages: groups of up to 3 words, break at punctuation
pages = []
for s in timeline:
    cur = []
    for w, a, b in s["words"]:
        cur.append((w, s["vo"] + a, s["vo"] + b))
        if len(cur) == 3 or w[-1] in ",.?!" or w.endswith("..."):
            pages.append(cur); cur = []
    if cur: pages.append(cur)
for i, p in enumerate(pages):  # page shows from its first word until next page starts
    p_end = pages[i + 1][0][1] if i + 1 < len(pages) else p[-1][2] + 0.5
    pages[i] = (p, p[0][1], min(p_end, p[-1][2] + 0.6))

CAP_FONT = ImageFont.truetype(FONT_CAP, 84)
def captions(frame, t):
    for words, a, b in pages:
        if not (a <= t < b): continue
        d = ImageDraw.Draw(frame)
        clean = [w.upper() for w, _, _ in words]
        sizes = [d.textlength(w, font=CAP_FONT) for w in clean]; space = 26
        lines, cur, curw = [], [], 0
        for i, sw in enumerate(sizes):
            if cur and curw + space + sw > 900: lines.append(cur); cur, curw = [], 0
            cur.append(i); curw += (space if len(cur) > 1 else 0) + sw
        lines.append(cur)
        pop = 1.0 + 0.12 * max(0, 1 - (t - a) / 0.12)
        y = 1150 - (len(lines) - 1) * 50
        for ln in lines:
            lw = sum(sizes[i] for i in ln) + space * (len(ln) - 1); x = (1080 - lw) / 2
            for i in ln:
                w, ws, we = words[i]
                active = ws <= t < we + 0.05 or (i == len(words) - 1 and t >= ws)
                col = (255, 236, 39) if active else (255, 255, 255)
                if active and pop > 1.0:
                    f2 = ImageFont.truetype(FONT_CAP, int(84 * pop))
                    d.text((x + sizes[i] / 2, y + 42), clean[i], font=f2, fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
                else:
                    d.text((x + sizes[i] / 2, y + 42), clean[i], font=CAP_FONT, fill=col, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
                x += sizes[i] + space
            y += 104
        return

def render_frame(t):
    s = next((x for x in timeline if x["start"] <= t < x["start"] + x["dur"]), timeline[-1])
    lt = t - s["start"]
    img, ov, shake = SCENES[s["id"]](lt, s["dur"])
    if lt < 0.1 and s["id"] != "hook":  # glitch cut transition
        for _ in range(6):
            y = rng.integers(0, H - 8); img[y:y + 8] = np.roll(img[y:y + 8], rng.integers(-20, 21), axis=1)
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    ov(pil)
    big = pil.resize((W * S, H * S), Image.NEAREST)
    if shake:
        dx, dy = (rng.integers(-1, 2) * int(shake) * S, rng.integers(-1, 2) * int(shake) * S)
        big = Image.fromarray(np.roll(np.roll(np.asarray(big), dy, 0), dx, 1))
    # subtle scanlines for retro feel
    a = np.asarray(big).copy(); a[::S, :] = (a[::S, :] * 0.82).astype(np.uint8)
    big = Image.fromarray(a)
    captions(big, t)
    return big

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for s in timeline:
            render_frame(s["start"] + s["dur"] * 0.6).save(f"still_{s['id']}.png")
        print("TOTAL", round(TOTAL, 2)); sys.exit()
    n = int(TOTAL * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", "video_noaudio.mp4"], stdin=subprocess.PIPE)
    for f in range(n):
        ff.stdin.write(render_frame(f / FPS).tobytes())
        if f % 300 == 0: print(f, "/", n, flush=True)
    ff.stdin.close(); ff.wait(); print("done", TOTAL)
