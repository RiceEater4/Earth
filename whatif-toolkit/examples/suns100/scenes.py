# "What if Earth had 100 suns" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), dsky=(74, 143, 216), dsky2=(126, 196, 240), hsky=(255, 214, 140),
                 hsky2=(255, 240, 190), shade=(22, 96, 34), steam=(235, 240, 245), burnt=(150, 92, 60),
                 sunburn=(240, 90, 70), gas1=(214, 170, 110), gas2=(170, 120, 70), nep=(90, 140, 230),
                 nep2=(60, 100, 190), rsun=(255, 110, 60)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM
FULL = (0.0, 0.0, 1.0)            # lit from every side: no night half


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


def mini_sun(img, x, y, r, col="yellow", halo="orange"):
    """Small pixel sun: dithered halo, flat disc, one highlight."""
    if r < 1.3:
        dot(img, x, y, col); return
    x0, x1 = int(max(0, x - r * 1.8 - 1)), int(min(W, x + r * 1.8 + 2)); y0, y1 = int(max(0, y - r * 1.8 - 1)), int(min(H, y + r * 1.8 + 2))
    if x1 <= x0 or y1 <= y0: return
    sub = img[y0:y1, x0:x1]; xx = XX[y0:y1, x0:x1]; yy = YY[y0:y1, x0:x1]; d2 = (xx - x) ** 2 + (yy - y) ** 2
    sub[(d2 <= (r * 1.7) ** 2) & (BAY[y0:y1, x0:x1] < 0.4)] = P[halo]
    sub[d2 <= r * r] = P[col]
    if r >= 3: sub[((xx - (x - r * 0.35)) ** 2 + (yy - (y - r * 0.35)) ** 2) <= (r * 0.3) ** 2] = P["white"]


_r = np.random.default_rng(21)
SUNS = [dict(R=40 + _r.random() * 50, w=(0.2 + _r.random() * 0.7) * (1 if _r.random() < 0.7 else -1),
             a0=_r.random() * 6.28, tilt=0.2 + _r.random() * 0.5, rot=(_r.random() - 0.5) * 1.2,
             s=1.2 + _r.random() * 2.6) for _ in range(100)]


def sun_xy(s, t, cx, cy, spread=1.0):
    a = s["a0"] + t * s["w"]
    x = s["R"] * spread * math.cos(a); y = s["R"] * spread * s["tilt"] * math.sin(a)
    cr, sr = math.cos(s["rot"]), math.sin(s["rot"])
    return cx + x * cr - y * sr, cy + x * sr + y * cr, math.sin(a) >= 0


def earth_suns(img, cx, cy, er, t, n=100, scale=1.0, light=FULL):
    pos = [(sun_xy(s, t, cx, cy), s["s"] * scale) for s in SUNS[:n]]
    for (x, y, front), r in pos:
        if not front: mini_sun(img, x, y, r)
    simple_earth(img, cx, cy, er, rot=t * 0.08, light=light)
    for (x, y, front), r in pos:
        if front: mini_sun(img, x, y, r)


SKY = [(5 + _r.random() * 170, 8 + _r.random() * 140, 1.5 + _r.random() * 4.5, 2 + _r.random() * 5) for _ in range(100)]


def hot_sky(img, heat=0.0):
    put(img, np.ones((H, W), bool), "dsky"); dither(img, YY > 90, 0.5, "dsky2")
    if heat > 0:
        dither(img, np.ones((H, W), bool), min(1, heat) * 0.7, "hsky")
        dither(img, YY > 120, min(1, heat) * 0.5, "hsky2")


def sky_suns(img, t, n=100, drift=1.0):
    for i, (x, y, r, sp) in enumerate(SKY[:n]):
        mini_sun(img, (x + t * sp * drift) % 190 - 5, y, r * 0.55)


def lawn(img, top=140):
    rect(img, 0, top, W, H, "s_land"); dither(img, YY > top + 3, 0.25, "s_land2")
    rect(img, 0, top, W, top + 2, "s_land3")


# ---------------- scenes ----------------
def hook_t(): return L("hook", "100", -0.05)


def su_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    if t < th:
        mini_sun(img, 30, 70, 6)
        simple_earth(img, cx, cy, 28, rot=t * 0.08)
    else:
        n = min(100, 1 + int((t - th) * 160))
        earth_suns(img, cx, cy, 28, t, n=n)
    if t >= th and t - th < 0.12: img[:] = img * 0.35 + P["yellow"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "HAD", W / 2, 36, "white", 12)
        ptext(pil, "100 SUNS?" if t >= th else "1 SUN?", W / 2, 54, "yellow", 16)
    return img, ov, (3 if 0 < t - th < 0.5 else 0)


def su_sky(t, d):
    k = ease((t - L("sky", "fire.", -0.3)) / 1.5)
    img = canvas(); hot_sky(img, 0.5 * k)
    n = 1 if t < L("sky", "whole", -0.2) else min(100, 1 + int((t - L("sky", "whole", -0.2)) * 30))
    sky_suns(img, t, n)
    simple_ground(img, 0, W, 172, H - 172)
    dude(img, 84, 172, t, walk=False)
    def ov(pil):
        chip(pil, "SKY ON FIRE", bg="red")
        counter(pil, "SUNS IN THE SKY", str(n))
    return img, ov, 0


HOURS = ["6 PM", "7 PM", "8 PM", "9 PM", "10 PM", "11 PM", "12 AM", "1 AM", "2 AM", "3 AM", "4 AM", "5 AM"]


def su_night(t, d):
    img = canvas(); hot_sky(img, 0.5)
    sky_suns(img, t * 3, 100)
    # the moon tries to rise but gets washed out by sunlight
    my = 172 - 30 * math.sin(min(1, t / d) * math.pi)
    put(img, disc_mask(150, my, 9), "lgray"); dither(img, disc_mask(150, my, 9), 0.3, "hsky")
    simple_ground(img, 0, W, 172, H - 172)
    dude(img, 70, 172, t, walk=False)
    h = HOURS[min(len(HOURS) - 1, int(t / d * len(HOURS)))]
    def ov(pil):
        chip(pil, "NO MORE NIGHT", bg="purple")
        counter(pil, "TIME: " + h, "STILL DAY")
    return img, ov, 0


SH = [(_r.random() * 6.283, 22 + _r.random() * 40) for _ in range(100)]


def su_shadows(t, d):
    img = canvas(); hot_sky(img, 0.5)
    sky_suns(img, t, 100)
    lawn(img, 140)
    n = 1 if t < L("shadows", "100", -0.1) else min(100, 1 + int((t - L("shadows", "100", -0.1)) * 90))
    fx, fy = 90, 160
    for a, ln in SH[:n]:
        line(img, fx, fy, fx + ln * math.cos(a), fy + ln * 0.32 * math.sin(a), "shade")
    dude(img, fx, fy + 1, t, walk=False)
    def ov(pil):
        chip(pil, "100 SHADOWS")
        counter(pil, "SHADOWS", str(n))
    return img, ov, 0


def heat_k(t): return ease((t - L("heat", "heat", -0.1)) / max(0.8, L("heat", "Celsius.", 0.3) - L("heat", "heat", -0.1)))
def temp_c(k): return int(15 + 515 * k)


def scorch(img, cx, cy, r, k):
    m = disc_mask(cx, cy, r)
    oc = m & np.all(np.abs(img - P["s_ocean"]) < 1, axis=-1)
    ld = m & np.all(np.abs(img - P["s_land"]) < 1, axis=-1)
    ic = m & np.all(np.abs(img - P["s_ice"]) < 1, axis=-1)
    dither(img, oc, k * 1.1, "burnt"); dither(img, ld, k * 1.2, "brown"); dither(img, ic, k * 1.5, "burnt")
    if k > 0.55: dither(img, m, (k - 0.55) * 1.4, "red")
    if k > 0.8: dither(img, m & _CHK, (k - 0.8) * 2.5, "orange")


def su_heat(t, d):
    img = canvas(); stars(img, t, 0.6)
    k = heat_k(t); cx, cy, er = 74, 122, 30
    earth_suns(img, cx, cy, er, t, n=100, scale=0.7)
    scorch(img, cx, cy, er, k)
    tc = temp_c(k)
    y0, y1 = 64, 160
    thermo(img, None, 156, y0, y1, tc / 600)
    vy = y1 - (y1 - y0) * 465 / 600
    rect(img, 148, vy, 165, vy + 1, "yellow")
    def ov(pil):
        chip(pil, "100X SUNLIGHT", bg="red")
        ptext(pil, "VENUS", 130, vy - 4, "yellow", 8)
        counter(pil, "EARTH'S TEMPERATURE", f"{tc}°C", col="red" if tc > 465 else "yellow")
    return img, ov, (1 if tc > 465 and int(t * 10) % 4 == 0 else 0)


def boil_k(t): return ease((t - L("oceans", "boil", -0.2)) / max(0.8, d_of("oceans") - L("oceans", "boil", -0.2) - 0.3))
def d_of(sid): return scene(sid)["dur"]


def su_oceans(t, d):
    k = boil_k(t)
    img = canvas(); hot_sky(img, 0.6)
    sky_suns(img, t, 60)
    # basin: land on the sides, sea in the middle
    surf = np.where((XX < 28) | (XX > 152), 150, 150 + np.clip(np.minimum(XX - 28, 152 - XX) * 1.6, 0, 50))
    wl = 152 + 50 * k
    water = (YY >= wl) & (YY < surf)
    put(img, YY >= surf, "s_dirt"); dither(img, YY >= surf + 3, 0.4, "s_dirt2"); put(img, (YY >= surf) & (YY < surf + 2), "burnt")
    put(img, water, "s_ocean"); put(img, water & (YY < wl + 1), "white")
    for i in range(40):
        bx = 34 + (i * 37) % 112; by = surf.max() - ((t * (30 + i % 7 * 6) + i * 13) % 50)
        if water[int(min(H - 1, max(0, by))), int(bx)]: put(img, disc_mask(bx, by, 1 + (i % 3 == 0)), "dsky2")
    # steam rising and filling the sky
    for i in range(18):
        sx = 34 + (i * 29) % 112; sy = wl - ((t * 18 + i * 17) % 110)
        put(img, disc_mask(sx + 3 * math.sin(t * 2 + i), sy, 5 + (i % 3) * 2) & (BAY < 0.6 + 0.4 * k), "steam")
    dither(img, YY < 150, k * 0.75, "steam")
    def ov(pil):
        chip(pil, "OCEANS BOILING", bg="red")
        counter(pil, "OCEAN LEFT", f"{int(round(100 * (1 - k)))}%", col="red" if k > 0.6 else "yellow")
    return img, ov, 0


def su_burn(t, d):
    t0 = L("burn", "sunburn", -0.1); k = ease((t - t0) / max(0.8, d - t0 - 0.2))
    img = canvas(); hot_sky(img, 0.5)
    sky_suns(img, t, 100)
    simple_ground(img, 0, W, 172, H - 172)
    C["_skin"] = tuple(int(a + (b - a) * k) for a, b in zip(C["s_skin"], C["sunburn"])); P["_skin"] = np.array(C["_skin"], np.float32)
    dude(img, 60, 172, t, walk=False)
    img[(np.all(np.abs(img - P["s_skin"]) < 1, axis=-1))] = P["_skin"]
    # zoom bubble on the dude
    zx, zy, zr, s = 124, 120, 26, 5
    m = disc_mask(zx, zy, zr); put(img, disc_mask(zx, zy, zr + 2), "white")
    src = img.copy()
    sx = np.clip((60 + (XX - zx) / s).astype(int), 0, W - 1); sy = np.clip((167 + (YY - zy) / s).astype(int), 0, H - 1)
    img[m] = src[sy[m], sx[m]]
    line(img, 62, 162, zx - zr * 0.8, zy + zr * 0.6, "white")
    secs = max(0, 10 - int(10 * k))
    def ov(pil):
        chip(pil, "INSTANT SUNBURN", bg="red")
        counter(pil, "SUNBURN IN", f"0:{secs:02d}", col="red" if secs < 4 else "yellow")
    return img, ov, 0


def fling_t(): return L("chaos", "fling", -0.1)


def su_chaos(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("chaos", "tug", -0.2); speed = 1 + 2.5 * ease((t - t0) / 2)
    cx, cy = 90, 125
    for i, s in enumerate(SUNS[:60]):
        a = s["a0"] + t * s["w"] * speed
        R = s["R"] * (0.9 + 0.25 * math.sin(t * speed * (0.7 + i % 5 * 0.3) + i))
        mini_sun(img, cx + R * math.cos(a), cy + R * 0.9 * math.sin(a), s["s"] * 0.7)
    tf = fling_t()
    if t < tf:
        ea = t * 1.6; ex, ey = cx + 30 * math.cos(ea), cy + 26 * math.sin(ea)
    else:
        q = t - tf; ea = tf * 1.6
        ex = cx + 30 * math.cos(ea) + 140 * q * 1.2; ey = cy + 26 * math.sin(ea) - 160 * q * 1.2
        for j in range(1, 12):
            qq = max(0, q - j * 0.03)
            dot(img, cx + 30 * math.cos(ea) + 140 * qq * 1.2, cy + 26 * math.sin(ea) - 160 * qq * 1.2, "white" if j % 2 else "lgray")
    simple_earth(img, ex, ey, 7, rot=t * 0.2, light=FULL)
    def ov(pil):
        chip(pil, "SUN CHAOS", bg="red")
        if t >= tf: counter(pil, "EARTH", "EJECTED!", col="red")
    return img, ov, (3 if 0 < t - tf < 0.4 else (1 if t > t0 and int(t * 10) % 4 == 0 else 0))


def su_frozen(t, d):
    img = canvas(); stars(img, t * 0.3, 1.0)
    k = ease((t - L("frozen", "Frozen", -0.3)) / 0.9)
    cx, cy = 80 + t * 3, 122
    simple_earth(img, cx, cy, 30, rot=t * 0.05, light=(0.0, 0.0, -1.0))
    m = disc_mask(cx, cy, 30)
    dither(img, m, 0.3 + 0.7 * k, "s_nice"); dither(img, m & _CHK, k * 0.8, "ice")
    for j in range(1, 30, 3): dot(img, cx - 34 - j * 1.5, cy + math.sin(j) * 2, "lgray")
    def ov(pil):
        chip(pil, "ROGUE PLANET", bg="navy")
        counter(pil, "SUNS NEARBY", "0", col="ice")
    return img, ov, 0


def planet(img, x, y, r, c1, c2):
    m = disc_mask(x, y, r); put(img, m, c1)
    for i in range(-2, 3): put(img, m & (np.abs(YY - (y + i * r / 2.5)) < 0.6), c2)
    put(img, m & ((XX - x) * 0.8 + (YY - y) * 0.4 > r * 0.4) & _CHK, c2)


def k16_t(): return L("twist", "KEPLER-16B", -0.1)
def ph1_t(): return L("twist", "PH1", -0.1)


def su_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    a, b = k16_t(), ph1_t()
    if t < a:
        earth_suns(img, 90, 128, 26, t, n=100, scale=0.9); img[:] = img[..., [2, 0, 1]]
    elif t < b:
        cx, cy = 90, 118; q = t * 1.6
        for s_, (col, halo, r) in enumerate((("yellow", "orange", 7), ("rsun", "red", 5))):
            ang = q + s_ * math.pi; rr = 9 if s_ == 0 else 13
            mini_sun(img, cx + rr * math.cos(ang), cy + rr * 0.8 * math.sin(ang), r, col, halo)
        pa = t * 0.6
        line_pts = [(cx + 60 * math.cos(u * 0.2), cy + 22 * math.sin(u * 0.2)) for u in range(32)]
        for x_, y_ in line_pts[::2]: dot(img, x_, y_, "lav")
        planet(img, cx + 60 * math.cos(pa), cy + 22 * math.sin(pa), 8, "gas1", "gas2")
    else:
        q = t * 1.8
        # pair A with the planet, pair B further out
        ax, ay = 74, 130
        for s_ in range(2):
            ang = q + s_ * math.pi; mini_sun(img, ax + 9 * math.cos(ang), ay + 7 * math.sin(ang), 7 - 2 * s_, "yellow" if s_ == 0 else "rsun", "orange")
        bx, by = 140 + 6 * math.cos(t * 0.3), 76
        for s_ in range(2):
            ang = -q * 1.3 + s_ * math.pi; mini_sun(img, bx + 7 * math.cos(ang), by + 5 * math.sin(ang), 4, "rsun", "red")
        for u in range(0, 32, 2): dot(img, ax + 40 * math.cos(u * 0.2), ay + 16 * math.sin(u * 0.2), "dgray")
        pa = t * 0.8; planet(img, ax + 40 * math.cos(pa), ay + 16 * math.sin(pa), 7, "nep", "nep2")
    if int(t * 30) % 11 == 0 and t >= a:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < a:
            chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        elif t < b:
            chip(pil, "REAL PLANET", bg="purple"); ptext(pil, "KEPLER-16B", W / 2, 54, "gas1", 12)
            counter(pil, "ITS SUNS", "2")
        else:
            chip(pil, "REAL PLANET", bg="purple"); ptext(pil, "PH1", W / 2, 54, "nep", 12)
            counter(pil, "ITS SUNS", "4")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


GRID = [(30 + (i % 6) * 24, 66 + (i // 6) * 24) for i in range(24)]
PAIRED = {i for i in range(24) if (i * 7 + 3) % 24 < 12}
OURS = next(i for i in (15, 14, 16, 13, 9, 8) if i not in PAIRED)


def su_kicker(t, d):
    img = canvas(); stars(img, t, 0.6)
    th = L("kicker", "half", -0.1); to = L("kicker", "Our", -0.1)
    for i, (x, y) in enumerate(GRID):
        if i in PAIRED and t > th + (i % 6) * 0.06:
            a = t * 2.5 + i
            mini_sun(img, x - 3 * math.cos(a), y - 3 * math.sin(a), 2.5)
            mini_sun(img, x + 4 * math.cos(a), y + 4 * math.sin(a), 1.8, "rsun", "red")
        else:
            mini_sun(img, x, y, 3)
    if t > to:
        x, y = GRID[OURS]
        if int(t * 4) % 2 == 0:
            for dx in range(-8, 9): dot(img, x + dx, y - 8, "white"); dot(img, x + dx, y + 8, "white")
            for dy in range(-8, 9): dot(img, x - 8, y + dy, "white"); dot(img, x + 8, y + dy, "white")
    def ov(pil):
        chip(pil, "STAR PARTNERS")
        if t > to:
            x, y = GRID[OURS]; ptext(pil, "OUR SUN", x, y + 11, "yellow", 8)
            counter(pil, "OUR SUN", "SOLO")
        elif t > th: counter(pil, "WITH A PARTNER STAR", "~HALF")
    return img, ov, 0


def su_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    earth_suns(img, 90, 145 + 2 * math.sin(t * 1.3), 28, t, n=100)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHOULD", W / 2, 266, "pink", 8); ptext(pil, "EARTH GET NEXT?", W / 2, 278, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=su_hook, sky=su_sky, night=su_night, shadows=su_shadows, heat=su_heat,
          oceans=su_oceans, burn=su_burn, chaos=su_chaos, frozen=su_frozen, twist=su_twist, kicker=su_kicker,
          outro=su_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 0.9), "riser", 0)); ev.append((g("hook", hook_t()), "hit", 0))
    for i in range(8): ev.append((g("hook", hook_t() + 0.05 + i * 0.07), "pop", i))
    for i in range(12): ev.append((g("sky", L("sky", "whole", -0.2) + i * 0.25), "pop", i))
    ev.append((g("sky", L("sky", "fire.", -0.2)), "sizzle", 0))
    ev.append((g("night", L("night", "gone.", -0.1)), "ding", 0))
    for i in range(6): ev.append((g("night", 0.3 + i * BEAT), "tick", i))
    for i in range(10): ev.append((g("shadows", L("shadows", "100", -0.1) + i * 0.11), "blip", i))
    for i in range(12): ev.append((g("heat", L("heat", "heat", -0.1) + i * 0.2), "tick", i))
    ev.append((g("heat", L("heat", "Hotter", -0.1)), "sizzle", 1))
    ev.append((g("oceans", L("oceans", "boil", -0.2)), "boil", 0)); ev.append((g("oceans", L("oceans", "steam.", -0.1)), "steam", 0))
    for i in range(10):
        e = L("burn", "sunburn", -0.1) + i * 0.15
        if e < scene("burn")["dur"] - 0.1: ev.append((g("burn", e), "tick", i))
    ev.append((g("burn", scene("burn")["dur"] - 0.15), "ding", 1))
    t0 = L("chaos", "tug", -0.2)
    for i in range(6): ev.append((g("chaos", t0 + i * 0.3), "thoom", i))
    ev.append((g("chaos", fling_t()), "whoosh", 0))
    ev.append((g("frozen", L("frozen", "Frozen", -0.3)), "freeze", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    ev.append((g("twist", k16_t()), "ding", 2)); ev.append((g("twist", ph1_t()), "ding", 3))
    for i in range(6): ev.append((g("kicker", L("kicker", "half", -0.1) + i * 0.06), "blip", i))
    ev.append((g("kicker", L("kicker", "Our", -0.1)), "ding", 4))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
