# "What if 100 asteroids hit Earth" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), rock=(130, 110, 95), rock2=(92, 78, 70), rock3=(170, 150, 130),
                 dsky=(74, 143, 216), dsky2=(126, 196, 240), ash=(70, 64, 62), ash2=(110, 100, 95),
                 city=(60, 70, 100), city2=(250, 220, 120), dino=(80, 170, 70), dino2=(50, 120, 50),
                 sea=(58, 159, 240), sea2=(30, 110, 200), foam=(235, 245, 255), trunk=(110, 70, 45),
                 leaf=(40, 150, 60), nsky=(16, 22, 50), nsky2=(30, 40, 80), crater=(70, 50, 40)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 120; BEAT = 60 / BPM
FULL = (0.0, 0.0, 1.0)


def chip(pil, txt, y=34, col="white", bg="black"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 6; x1 = (W + w) / 2 + 6; y0 = y - 5; y1 = y + 12
    d.rectangle([x0, y0, x1, y1], fill=C[bg]); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["white"])
    d.text((W / 2, y), txt, font=f, fill=C[col], anchor="mt")


def counter(pil, label, value, y=226, col="yellow"):
    ptext(pil, label, W / 2, y, "lgray", 8)
    ptext(pil, value, W / 2, y + 12, col, 16)


def dot(img, x, y, col, r=0):
    if r <= 0:
        if 0 <= x < W and 0 <= y < H: img[int(y), int(x)] = P[col]
    else: put(img, disc_mask(x, y, r), col)


def L(sid, w, off=0.0): return word_time(sid, w) + off
def scene(sid): return next(x for x in timeline if x["id"] == sid)


def line(img, x0, y0, x1, y1, col, dash=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        if dash and (i // dash) % 2: continue
        q = i / max(1, n); dot(img, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, col)


def rockm(img, cx, cy, r, seed=1, t=0.0):
    """Lumpy grey-brown asteroid with craters and a shaded side."""
    if r < 1.3:
        dot(img, cx, cy, "rock3"); return
    x0, x1 = int(max(0, cx - r * 1.4 - 1)), int(min(W, cx + r * 1.4 + 2)); y0, y1 = int(max(0, cy - r * 1.4 - 1)), int(min(H, cy + r * 1.4 + 2))
    if x1 <= x0 or y1 <= y0: return
    xx = XX[y0:y1, x0:x1]; yy = YY[y0:y1, x0:x1]; sub = img[y0:y1, x0:x1]
    a = np.arctan2(yy - cy, xx - cx) + t; d = np.hypot(xx - cx, yy - cy)
    m = d <= r * (1 + 0.2 * np.sin(a * 3 + seed) + 0.1 * np.sin(a * 5 + seed * 2))
    sub[m] = P["rock"]
    sh = m & ((xx - cx) * 0.7 + (yy - cy) * 0.7 > r * 0.25)
    sub[sh & _CHK[y0:y1, x0:x1]] = P["rock2"]
    sub[m & ((xx - cx) * 0.7 + (yy - cy) * 0.7 < -r * 0.5)] = P["rock3"]
    if r >= 4:
        for ox, oy, cr in ((-0.3, -0.1, 0.22), (0.3, 0.3, 0.16), (0.1, -0.45, 0.12)):
            sub[m & (((xx - cx - ox * r) ** 2 + (yy - cy - oy * r) ** 2) <= (cr * r) ** 2)] = P["rock2"]


def fireball(img, x, y, r, dx, dy):
    """Asteroid entering with a flaming tail pointing back along (-dx,-dy)."""
    n = math.hypot(dx, dy) + 1e-9; ux, uy = dx / n, dy / n
    for j in range(int(r * 6)):
        q = j / (r * 6); w = r * (1 - q) * 0.9
        col = "white" if q < 0.15 else ("yellow" if q < 0.4 else ("orange" if q < 0.7 else "red"))
        cxx, cyy = x - ux * j * 1.2, y - uy * j * 1.2
        if w > 1: dither(img, disc_mask(cxx, cyy, w), 0.8 - q * 0.5, col)
        else: dot(img, cxx, cyy, col)
    rockm(img, x, y, r)


def flash(img, k, col="white"):
    if k > 0: img[:] = img * (1 - k) + P[col] * k


_r = np.random.default_rng(31)
ROCKS = [dict(a=_r.random() * 6.283, d0=0.6 + _r.random() * 0.5, sp=0.7 + _r.random() * 0.6, s=1.2 + _r.random() * 2.2,
              seed=_r.random() * 10, lat=_r.random() - 0.5) for _ in range(100)]


def lawn(img, top):
    simple_ground(img, 0, W, top, H - top)


def tree(img, x, base, h, burning=0.0, t=0.0):
    rect(img, x, base - h, x + 2, base, "trunk")
    leaf = disc_mask(x + 1, base - h - 3, 5) | disc_mask(x - 2, base - h + 1, 4) | disc_mask(x + 4, base - h + 1, 4)
    put(img, leaf, "leaf"); put(img, leaf & _CHK & (YY > base - h), "dgreen")
    if burning > 0:
        dither(img, leaf, burning, "ash")
        for j in range(5):
            fy = base - h - 4 - ((t * 30 + j * 7 + x) % 14); fxx = x + 1 + math.sin(t * 9 + j + x) * 3
            put(img, disc_mask(fxx, fy, 2.5 - j * 0.3), "orange" if j % 2 else "yellow")
        put(img, disc_mask(x + 1, base - h - 2, 3) & (BAY < burning), "red")


# ---------------- scenes ----------------
def hook_t(): return L("hook", "100", -0.05)


def as_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    simple_earth(img, cx, cy, 28, rot=t * 0.08)
    n = 1 if t < th else min(100, 1 + int((t - th) * 150))
    for i, ro in enumerate(ROCKS[:n]):
        dist = 120 * ro["d0"] - (t - (th if i else 0)) * 8 * ro["sp"]
        dist = max(36, dist)
        x = cx + dist * math.cos(ro["a"]); y = cy + dist * math.sin(ro["a"]) * 0.9
        fireball(img, x, y, ro["s"] * 0.8, -math.cos(ro["a"]), -math.sin(ro["a"]))
    if t >= th and t - th < 0.12: flash(img, 0.6, "orange")
    def ov(pil):
        ptext(pil, "WHAT IF", W / 2, 18, "white", 8)
        ptext(pil, "100 ASTEROIDS" if t >= th else "AN ASTEROID", W / 2, 34, "orange", 12)
        ptext(pil, "HIT EARTH?", W / 2, 54, "yellow", 12)
    return img, ov, (3 if 0 < t - th < 0.5 else 0)


def as_warn(t, d):
    img = canvas(); stars(img, t, 0.9)
    simple_earth(img, 90, 330, 120, rot=t * 0.02)
    n = 1 if t < L("warn", "100", -0.1) else min(100, 1 + int((t - L("warn", "100", -0.1)) * 120))
    for i, ro in enumerate(ROCKS[:n]):
        x = 10 + (ro["a"] / 6.283) * 160 + math.sin(t + i) * 2
        y = 30 + ro["d0"] * 90 + t * 9 * ro["sp"]
        rockm(img, x, y, ro["s"] * 0.9, ro["seed"], t * ro["sp"])
    def ov(pil):
        chip(pil, "INCOMING", bg="red")
        counter(pil, "ASTEROIDS INCOMING", str(n), col="red" if n > 1 else "yellow")
    return img, ov, 0


SKYLINE = [(i * 9, 8 + int(abs(math.sin(i * 1.7)) * 26)) for i in range(21)]


def dino(img, x, y, s=1):
    """Tiny pixel dino (facing right), feet at y."""
    rows = ["......####", ".....##.##", ".....#####", "#...####..", "##.######.", ".#######..", "..#####...", "..#...#...", "..##..##.."]
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == "#": rect(img, x + i * s, y - (len(rows) - j) * s, x + (i + 1) * s, y - (len(rows) - j - 1) * s, "dino")


def as_size(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    base = 170
    for x, h in SKYLINE:
        rect(img, x, base - h, x + 8, base, "city")
        for wy in range(base - h + 3, base - 3, 5):
            for wx in (x + 2, x + 5):
                if (wx * 7 + wy * 3) % 5: dot(img, wx, wy, "city2")
    simple_ground(img, 0, W, base, H - base)
    k = ease((t - 0.2) / 1.0)
    ry = -40 + 120 * k
    rockm(img, 90, ry, 42, 3, 0)
    ds = L("size", "dinosaurs.", -0.4)
    if t > ds: dino(img, 140, base, 2)
    def ov(pil):
        chip(pil, "EACH ONE")
        if t > L("size", "10", -0.1):
            ptext(pil, "<-- 10 KM -->", 90, max(60, ry + 46), "white", 8)
        counter(pil, "SAME AS", "DINO KILLER" if t > ds else "10 KM WIDE", col="orange")
    return img, ov, 0


def hit1_t(): return L("first", "hits,", -0.05)


def as_first(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    base = 170; th = hit1_t()
    k = min(1, t / th)
    if t < th:
        x = 20 + 70 * k; y = -10 + (base - 2 + 10) * k
        fireball(img, x, y, 5, 70, base + 8)
    simple_ground(img, 0, W, base, H - base)
    if t >= th:
        q = t - th; cw = min(60, 20 + q * 60)
        cr = ((XX - 90) / cw) ** 2 + ((YY - base) / (cw * 0.35)) ** 2 <= 1
        put(img, cr & (YY >= base), "crater"); dither(img, cr & (YY >= base) & (YY > base + 4), 0.4, "dbrown")
        fr = min(1, q / 0.6) * 70
        dome = (((XX - 90) / (fr + 1)) ** 2 + ((YY - base) / (fr * 0.9 + 1)) ** 2 <= 1) & (YY < base)
        fade = max(0, 1 - (q - 0.8) / 2.0) if q > 0.8 else 1
        put(img, dome & (BAY < 0.9 * fade), "orange"); put(img, dome & (BAY < 0.5 * fade) & disc_mask(90, base, fr * 0.6), "yellow")
        if q > 0.6:
            for j in range(26):
                a = math.pi * (0.1 + 0.8 * j / 26); rr = fr * 1.1 + (q - 0.6) * 60
                dot(img, 90 + rr * math.cos(a) * 1.4, base - rr * math.sin(a), "rock2" if j % 2 else "orange")
        if q < 0.15: flash(img, 0.8)
    km = int(180 * ease((t - L("first", "crater", -0.1)) / 1.0))
    def ov(pil):
        chip(pil, "IMPACT #1", bg="red")
        if t > L("first", "crater", -0.1): counter(pil, "CRATER", f"{km} KM", col="orange")
    return img, ov, (3 if 0 < t - th < 0.6 else 0)


HITS = [(_r.random() * 6.283, (_r.random() - 0.5) * 2.0, 0.2 + i * 0.03) for i in range(100)]


def as_rain(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, er = 90, 125, 34
    simple_earth(img, cx, cy, er, rot=t * 0.15)
    t0 = L("rain", "Hit", -0.6); n = 0
    for i, (lon, lat, e) in enumerate(HITS):
        te = t0 + e
        lon2 = lon + t * 0.15 * 6.283 * 0.15
        nx = math.sin(lon2) * math.cos(lat * 0.7); ny = math.sin(lat * 0.7); nz = math.cos(lon2) * math.cos(lat * 0.7)
        if nz < 0: continue
        x, y = cx + nx * er, cy - ny * er
        if t < te and t > te - 0.6:
            q = (te - t) / 0.6; fireball(img, x + q * 50 * nx + q * 20, y - q * 50 * ny - q * 30, 1.5, -nx - 0.4, ny + 0.6)
        elif t >= te:
            n += 1; q = t - te
            if q < 0.4: put(img, disc_mask(x, y, 2 + q * 10), "yellow" if q < 0.15 else "orange")
            else: put(img, disc_mask(x, y, 1.6), "crater")
    n = min(100, int(1 + max(0, t - t0) / 0.03)) if t > t0 else 1
    def ov(pil):
        chip(pil, "HIT AFTER HIT", bg="red")
        counter(pil, "IMPACTS", str(n), col="red")
    return img, ov, (1 if t > t0 and int(t * 10) % 3 == 0 else 0)


def as_tsunami(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    base = 172; k = ease((t - L("tsunami", "tsunamis", -0.6)) / 1.6)
    simple_ground(img, 110, W, base, H - base)
    # house + dude on the shore
    rect(img, 140, base - 8, 152, base, "white");
    for i in range(7): rect(img, 139 + i, base - 8 - i, 153 - i, base - 7 - i, "red")
    dude(img, 125, base, t, walk=False)
    sea = (YY > base + 2) & (XX < 112)
    put(img, sea, "sea"); dither(img, sea & (YY > base + 10), 0.4, "sea2")
    hh = 8 + 150 * k; wx = 10 + 60 * k
    wave = (YY > base + 2 - hh * np.exp(-((XX - wx) / (30 + 30 * k)) ** 2) * np.where(XX > wx, np.exp(-((XX - wx) / 14) ** 2), 1)) & (YY <= base + 2) & (XX < wx + 40)
    put(img, wave, "sea"); dither(img, wave & (BAY < 0.4), 0.4, "sea2")
    crest = wave & ~np.roll(wave, 2, axis=0)
    put(img, crest, "foam")
    def ov(pil):
        chip(pil, "MEGA TSUNAMI", bg="navy")
        counter(pil, "WAVE HEIGHT", f"{1.5 * k:.1f} KM", col="blue")
    return img, ov, (1 if k > 0.6 and int(t * 10) % 3 == 0 else 0)


EMB = [(_r.random() * 180, _r.random() * 200, 40 + _r.random() * 60) for _ in range(40)]


def as_fire(t, d):
    k = ease((t - L("fire", "forests", -0.3)) / 1.2)
    img = canvas("dsky"); dither(img, np.ones((H, W), bool), 0.3 + 0.5 * k, "orange"); dither(img, YY < 100, 0.4 * k, "magma")
    base = 172
    simple_ground(img, 0, W, base, H - base)
    for i, x in enumerate(range(8, 176, 16)):
        tree(img, x, base, 14 + (i * 5) % 9, burning=min(1, k * 1.5 - (i % 3) * 0.2), t=t)
    for x, y0, sp in EMB:
        y = (y0 + t * sp) % 172; xx_ = x + t * 15
        dot(img, xx_ % 180, y, "yellow"); dot(img, (xx_ - 1) % 180, y - 1, "orange"); dot(img, (xx_ - 2) % 180, y - 2, "red")
    def ov(pil):
        chip(pil, "WORLD ON FIRE", bg="red")
        counter(pil, "FORESTS BURNING", f"{int(100 * k)}%", col="orange")
    return img, ov, 0


def dark_k(t): return ease((t - L("dark", "dust", -0.2)) / max(1, L("dark", "dark", 0) - L("dark", "dust", -0.2)))


def as_dark(t, d):
    k = dark_k(t)
    img = canvas(); stars(img, t, 0.8 * (1 - k))
    sun(img, 22, 60, 12, t)
    cx, cy, er = 100, 135, 34
    simple_earth(img, cx, cy, er, rot=t * 0.08)
    halo = disc_mask(cx, cy, er + 2 + 8 * k)
    dither(img, halo, 0.1 + 0.6 * k, "ash2"); dither(img, halo & _CHK, k * 0.5, "ash")
    flash(img, 0.55 * k, "black")
    def ov(pil):
        chip(pil, "DARK SKY", bg="black")
        counter(pil, "SUNLIGHT", f"{int(round(100 - 90 * k))}%", col="lgray")
    return img, ov, 0


def as_cold(t, d):
    k = ease((t - L("cold", "plants", -0.2)) / max(1, L("cold", "freezing.", 0.2) - L("cold", "plants", -0.2)))
    img = canvas("nsky"); dither(img, YY > 90, 0.5, "nsky2")
    base = 172
    simple_ground(img, 0, W, base, H - base, ice_from=int(W - W * k))
    for i, x in enumerate(range(12, 176, 22)):
        rect(img, x, base - 10, x + 2, base, "trunk")
        put(img, disc_mask(x + 1, base - 13, 4), "ash" if k > 0.3 else "dgreen")
        if k > 0.5: put(img, disc_mask(x + 1, base - 15, 3) & _CHK, "white")
    snow(img, t, int(30 + 60 * k), 30)
    dude(img, 96, base, t, walk=False, shirt="blue")
    tc = int(round(15 - 26 * k))
    thermo(img, None, 160, 60, 140, (tc + 30) / 60)
    def ov(pil):
        chip(pil, "IMPACT WINTER", bg="navy")
        counter(pil, "AVERAGE TEMPERATURE", f"{tc}°C", col="ice" if tc < 0 else "yellow")
    return img, ov, 0


CR = [(_r.random() * 6.283, (_r.random() - 0.5) * 2.4, 1 + _r.random() * 1.8) for _ in range(28)]


def as_survive(t, d):
    img = canvas(); stars(img, t, 0.9)
    cx, cy, er = 90, 128, 36
    simple_earth(img, cx, cy, er, rot=t * 0.1)
    for lon, lat, r in CR:
        lon2 = lon + t * 0.1 * 6.283
        nx = math.sin(lon2) * math.cos(lat * 0.6); ny = math.sin(lat * 0.6); nz = math.cos(lon2) * math.cos(lat * 0.6)
        if nz > 0.15: put(img, disc_mask(cx + nx * er, cy - ny * er, r * nz), "crater")
    def ov(pil):
        chip(pil, "STILL HERE", bg="dgreen")
        counter(pil, "EARTH", "SURVIVES", col="green")
    return img, ov, 0


def as_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tw = L("twist", "Earth", -0.1)
    cx, cy, er = 90, 128, 32
    if t < tw:
        simple_earth(img, cx, cy, er, rot=t * 0.1); img[:] = img[..., [2, 0, 1]]
    else:
        simple_earth(img, cx, cy, er, rot=t * 0.1)
        for i in range(70):
            a = i * 2.39996; ph = (t * (0.6 + (i % 5) * 0.15) + i * 0.137) % 1
            rr = er + 70 * (1 - ph)
            x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.95
            if ph > 0.9: put(img, disc_mask(cx + er * math.cos(a), cy + er * math.sin(a) * 0.95, 1.2), "orange")
            else: dot(img, x, y, "white" if i % 3 else "orange"); dot(img, x + math.cos(a), y + math.sin(a), "lav")
    tons = int(100 * ease((t - L("twist", "100", -0.2)) / 1.0))
    if int(t * 30) % 11 == 0 and t >= tw:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < tw: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "EVERY DAY", bg="purple")
            counter(pil, "SPACE ROCK PER DAY", f"{tons} TONS", col="orange")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


METEORS = [(_r.random() * 0.9 + 0.1, 20 + _r.random() * 140, 10 + _r.random() * 90, 0.35 + _r.random() * 0.3) for _ in range(30)]


def as_kicker(t, d):
    img = canvas("nsky"); dither(img, YY > 110, 0.5, "nsky2"); stars(img, t, 1.0, ymax=170)
    base = 172
    n = 0
    for i, (e0, x0, y0, ln) in enumerate(METEORS):
        e = e0 + i * 0.2
        q = (t - e) / ln
        if q > 0: n += 1
        if 0 < q < 1:
            hx, hy = x0 + q * 40, y0 + q * 22
            for j in range(18):
                c = "white" if j < 4 else ("yellow" if j < 9 else "lav")
                dot(img, hx - j * 1.8, hy - j * 1.0, c)
                if j < 6: dot(img, hx - j * 1.8, hy - j * 1.0 + 1, c)
    simple_ground(img, 0, W, base, H - base)
    dude(img, 80, base, t, walk=False)
    if t > L("kicker", "sand,", -0.3) and t < L("kicker", "burning", 0):
        put(img, disc_mask(130, 110, 16), "nsky2"); put(img, disc_mask(130, 110, 15), "nsky")
        for i in range(9): dot(img, 124 + (i * 5) % 13, 104 + (i * 7) % 13, "rock3")
    def ov(pil):
        chip(pil, "SHOOTING STARS")
        if t > L("kicker", "sand,", -0.3) and t < L("kicker", "burning", 0): ptext(pil, "DUST", 130, 130, "rock3", 8)
        counter(pil, "SHOOTING STARS SEEN", str(n))
    return img, ov, 0


def as_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    simple_earth(img, 90, 145 + 2 * math.sin(t * 1.3), 28, rot=t * 0.08)
    for i, ro in enumerate(ROCKS[:24]):
        a = ro["a"] + t * 0.5 * ro["sp"]; R = 40 + ro["d0"] * 30
        x, y = 90 + R * math.cos(a), 145 + R * 0.35 * math.sin(a)
        if math.sin(a) > -0.2 or abs(x - 90) > 28: rockm(img, x, y, ro["s"] * 0.8, ro["seed"], t)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHOULD", W / 2, 266, "pink", 8); ptext(pil, "HIT EARTH NEXT?", W / 2, 278, "pink", 8)
    return img, ov, 0


def _tagged(fn):
    def wrap(t, d):
        img, ov, sh = fn(t, d)
        def ov2(pil):
            ov(pil)
            dd = ImageDraw.Draw(pil); f = font(FONT_PX, 8); s = "@WHATIFDAILY000"
            w = dd.textlength(s, font=f)
            dd.rectangle([W - w - 8, H - 18, W - 3, H - 5], fill=C["tag"])
            dd.text((W - 5, H - 15), s, font=f, fill=C["white"], anchor="ra")
        return img, ov2, sh
    return wrap


SCENES = {k: _tagged(v) for k, v in dict(hook=as_hook, warn=as_warn, size=as_size, first=as_first, rain=as_rain,
          tsunami=as_tsunami, fire=as_fire, dark=as_dark, cold=as_cold, survive=as_survive, twist=as_twist,
          kicker=as_kicker, outro=as_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 0.9), "riser", 0)); ev.append((g("hook", hook_t()), "hit", 0))
    for i in range(6): ev.append((g("hook", hook_t() + 0.1 + i * 0.12), "whoosh", i))
    ev.append((g("warn", L("warn", "100", -0.1)), "alarm", 0))
    ev.append((g("size", 0.2), "whoosh", 1)); ev.append((g("size", 1.2), "thud", 0))
    ev.append((g("size", L("size", "dinosaurs.", -0.4)), "rawr", 0))
    ev.append((g("first", 0.0), "riser", 1)); ev.append((g("first", hit1_t()), "boom", 0))
    t0 = L("rain", "Hit", -0.6)
    for i in range(16): ev.append((g("rain", t0 + i * 0.18), "thoom", i))
    ev.append((g("tsunami", L("tsunami", "tsunamis", -0.6)), "wave", 0))
    ev.append((g("fire", L("fire", "forests", -0.3)), "fire", 0))
    for i in range(6): ev.append((g("fire", 0.2 + i * 0.3), "ember", i))
    ev.append((g("dark", L("dark", "dust", -0.2)), "rumble", 0))
    ev.append((g("cold", L("cold", "plants", -0.2)), "freeze", 0))
    ev.append((g("survive", L("survive", "survive.", -0.1)), "ding", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i in range(10): ev.append((g("twist", L("twist", "100", -0.2) + i * 0.1), "tick", i))
    for i, (e0, x0, y0, ln) in enumerate(METEORS):
        e = e0 + i * 0.2
        if e < scene("kicker")["dur"] - 0.2 and i % 2 == 0: ev.append((g("kicker", e), "zip", i))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
