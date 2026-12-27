# "What if Earth was a football" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), lace=(240, 240, 235), leather=(140, 80, 45), haum=(225, 225, 230), haum2=(170, 170, 185), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM


def chip(pil, txt, y=34, col="white", bg="black"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 6; x1 = (W + w) / 2 + 6; y0 = y - 5; y1 = y + 12
    d.rectangle([x0, y0, x1, y1], fill=C[bg]); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["white"])
    d.text((W / 2, y), txt, font=f, fill=C[col], anchor="mt")


def counter(pil, label, value, y=226, col="yellow", size=16):
    ptext(pil, label, W / 2, y, "lgray", 8)
    ptext(pil, value, W / 2, y + 12, col, size)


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


def poly_mask(pts):
    m = np.ones((H, W), bool); n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        m &= s * ((x1 - x0) * (YY - y0) - (y1 - y0) * (XX - x0)) >= 0
    return m



def fb_mask(cx, cy, rx, ry, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    xr = (XX - cx) * ca + (YY - cy) * sa; yr = -(XX - cx) * sa + (YY - cy) * ca
    q = np.clip(1 - (xr / rx) ** 2, 0, 1); hw = ry * q ** 0.75
    return (np.abs(yr) <= hw) & (np.abs(xr) < rx), xr, yr, np.maximum(hw, 0.5)


def fb_earth(img, cx, cy, rx, ry, ang=0.0, spin=0.0, light=(-0.5, -0.4, 0.75), seas_k=0.0, dry=0.0, laces=False, night=False):
    m, xr, yr, hw = fb_mask(cx, cy, rx, ry, ang)
    if not m.any(): return m
    nx = xr / rx; ny = yr / hw; nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2 * 0.8, 0, 1))
    ca, sa = math.cos(ang), math.sin(ang)
    lx, ly, lz = light
    lxr, lyr = lx * ca + ly * sa, -lx * sa + ly * ca   # light into the ball's frame
    lam = np.full((H, W), -1.0) if night else nx * lxr * 0.8 + ny * lyr + nz * lz
    u = (ny * 0.22 + 0.5 + spin) % 1.0          # long axis = "pole to pole" so continents stretch along it
    v = np.clip(0.5 + nx * 0.48, 0, 1)
    v2 = np.clip(0.5 + nx * 0.36, 0, 1)
    iu = (u * LMW).astype(int) % LMW; iv = np.clip((v2 * LMH).astype(int), 0, LMH - 1)
    orig = ~LANDMAP[iv, iu]
    seas = orig
    if seas_k > 0:
        band = np.abs(nx) < 0.2 + 0.18 * seas_k
        seas = (orig & (BAY > seas_k) & (np.abs(nx) < 0.6)) | band
    simple_surface(img, m, u, v2, lam, seas=seas, ice=np.abs(nx) > 0.88)
    if dry > 0:
        tip = m & (np.abs(nx) > 0.62) & (np.abs(nx) <= 0.88) & (BAY < dry)
        lit = lam > 0.12
        img[tip & lit] = P["rock"]; img[tip & ~lit] = P["rock2"]
    if laces:
        put(img, m & (np.abs(ny) < 0.06) & (np.abs(nx) < 0.4), "lace")
        for k in range(-3, 4): put(img, m & (np.abs(nx - k * 0.1) < 0.025) & (np.abs(ny) < 0.22), "lace")
    return m


def scale(img, x, y, frac, col="yellow"):
    rect(img, x - 7, y - 3, x + 8, y, "lgray"); rect(img, x - 6, y, x + 7, y + 6, "dgray")
    a = -math.pi * 0.8 + frac * math.pi * 0.6
    line(img, x, y + 3, x + 4 * math.cos(a), y + 3 + 4 * math.sin(a), col)


# ---------------- scenes ----------------
def str_t(): return L("hook", "football?", -0.1)


def fb_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    ts = str_t(); k = ease((t - ts) / 0.35)
    bounce = math.sin(max(0, t - ts) * 18) * math.exp(-max(0, t - ts) * 5) * 0.12 if t > ts else 0
    rx = 32 + 30 * k + 6 * bounce * 10; ry = 32 - 8 * k
    if t < ts: simple_earth(img, 90, 140, 32, rot=t * 0.08)
    else: fb_earth(img, 90, 140, rx, ry, ang=-0.35, spin=t * 0.05, laces=(0.2 < t - ts < 1.0))
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 18, "white", 8)
        ptext(pil, "FOOTBALL?", W / 2, 34, "orange", 16)
    return img, ov, (2 if 0 < t - ts < 0.3 else 0)


def fb_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "stretch", -0.1)) / 0.8)
    fb_earth(img, 90, 132, 40 + 30 * k, 40 - 12 * k + 0 * k, ang=-0.3, spin=t * 0.06)
    def ov(pil):
        chip(pil, "STRETCHED EARTH")
        if t > L("shape", "pointy", -0.1): ptext(pil, "POINTY!", 32, 166, "yellow", 8); ptext(pil, "POINTY!", 148, 94, "yellow", 8)
    return img, ov, 0


def fb_size(t, d):
    img = canvas(); stars(img, t, 0.9)
    cx, cy, rx, ry = 90, 128, 72, 44
    fb_earth(img, cx, cy, rx, ry, spin=t * 0.04)
    k1 = ease((t - L("size", "tips", -0.1)) / 0.8); k2 = ease((t - L("size", "middle", -0.2)) / 0.6)
    if k1 > 0: line(img, cx, cy, cx + (rx - 1) * k1, cy, "yellow")
    if k2 > 0: line(img, cx, cy, cx, cy - (ry - 1) * k2, "pink")
    dot(img, cx, cy, "white")
    def ov(pil):
        chip(pil, "LONG VS WIDE")
        if k1 > 0.5: ptext(pil, "TIP 8,900 KM", 128, cy - 14, "yellow", 8)
        if k2 > 0.5: ptext(pil, "MIDDLE 5,400 KM", 64, cy - 62, "pink", 8)
        counter(pil, "REAL EARTH", "6,371 KM", y=242, col="s_ocean", size=12)
    return img, ov, 0


def fb_tips(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("tips", "tips", -0.2)) / max(1, d - L("tips", "tips", -0.2) - 0.3))
    gy = 196 - np.maximum(0, XX - 20) ** 2 * 0.0078
    air = YY > gy - 26 - 0 * XX
    dither(img, air & (YY < gy), 0.5, "haze"); dither(img, air & (YY < gy - 16), 0.4, "navy")
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2")
    put(img, grd & (YY < 140), "rock"); dither(img, grd & (YY < 140) & (YY > gy + 3), 0.3, "rock2"); put(img, grd & (YY < 80), "s_ice")
    dx = 14 + 100 * k; dy = 196 - max(0, dx - 20) ** 2 * 0.0078
    dude(img, dx, dy, t, walk=True, lean=1)
    def ov(pil):
        chip(pil, "MEGA MOUNTAINS")
        if t > L("tips", "air.", -0.6): ptext(pil, "AIR ENDS", 40, 150, "haze", 8); ptext(pil, "SPACE!", 60, 70, "white", 8)
        counter(pil, "MOUNTAIN", "1000S OF KM", y=242, col="orange", size=12)
    return img, ov, 0


def fb_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "slide", -0.2)) / 1.8)
    fb_earth(img, 90, 128, 74, 44, spin=t * 0.04, seas_k=max(0.01, k), dry=k)
    if 0.05 < k < 0.95:
        for i in range(16):
            q = (t * 1.4 + i / 16) % 1; side = 1 if i % 2 else -1
            x = 90 + side * 60 * (1 - q); y = 128 + ((i * 7) % 30 - 15) * (1 - q * 0.5)
            dot(img, x, y, "dsky2")
    def ov(pil):
        chip(pil, "OCEAN BELT", bg="navy")
        counter(pil, "OCEANS", "BELT!" if k > 0.9 else "SLIDING...", col="blue")
    return img, ov, 0


def fb_weight(t, d):
    img = canvas(); stars(img, t, 0.8)
    fb_earth(img, 90, 120, 74, 40, spin=t * 0.04)
    k1 = ease((t - L("weight", "less", -0.2)) / 0.5); k2 = ease((t - L("weight", "more", -0.2)) / 0.5)
    scale(img, 150, 96, 0.5 - 0.35 * k1, "green"); dude(img, 150, 93, t)
    scale(img, 90, 74, 0.5 + 0.4 * k2, "red"); dude(img, 90, 71, t)
    def ov(pil):
        chip(pil, "WEIGH-IN")
        if k1 > 0.3: ptext(pil, "LIGHTER", 150, 106, "green", 8)
        if k2 > 0.3: ptext(pil, "HEAVIER", 90, 82, "red", 8)
    return img, ov, 0


def fb_spin(t, d):
    img = canvas(); stars(img, t, 0.9)
    tw = L("spin", "wobble,", -0.3); tt = L("spin", "tumbling", -0.2)
    wob = 0.0 if t < tw else min(1.0, (t - tw) / 1.0) * 0.5 * math.sin((t - tw) * 9)
    ang = -0.25 + wob if t < tt else -0.25 + (t - tt) * 5.0
    fb_earth(img, 90, 132, 70, 40, ang=ang, spin=t * 0.6)
    if t < tw:
        for i in range(3): a = t * 8 + i * 2.1; dot(img, 90 + 50 * math.cos(a), 132 + 46 * math.sin(a) * 0.3 + 0, "white")
    def ov(pil):
        chip(pil, "TUMBLING!" if t > tt else ("WOBBLE..." if t > tw else "SPIRAL"), bg="red" if t > tt else "black")
    return img, ov, (1 if t > tt else 0)


def fb_sunrise(t, d):
    img = canvas(); stars(img, t, 0.9)
    sun(img, 18, 128, 9, t)
    ang = t * 3.0
    fb_earth(img, 105, 128, 64, 36, ang=ang, spin=t * 0.4, light=(-1, 0, 0.2))
    def ov(pil):
        chip(pil, "WHICH WAY IS EAST?")
        dirs = ["LEFT", "UP", "RIGHT", "DOWN"]
        counter(pil, "SUNRISE FROM", dirs[int(t * 2.5) % 4] + "?", col="yellow")
    return img, ov, 0


def fb_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("collapse", "squish", -0.25); k = ease((t - t0) / 1.2)
    if k < 0.85: fb_earth(img, 90, 128, 70 - 32 * k, 40 - 4 * k, spin=t * 0.05)
    else: simple_earth(img, 90, 128, 36, rot=t * 0.08)
    if 0.05 < k < 0.9:
        for side in (-1, 1): line(img, 90 + side * (80 - 30 * k), 128, 90 + side * (66 - 30 * k), 128, "white")
    def ov(pil):
        chip(pil, "TOO POINTY", bg="red")
        counter(pil, "SHAPE", "FOOTBALL" if k < 0.85 else "BALL", col="red" if k < 0.85 else "green")
    return img, ov, (2 if 0.05 < k < 0.85 else 0)


def haumea(img, cx, cy, t):
    ang = t * 4.0
    rx = 34 * abs(math.cos(ang)) + 22 * abs(math.sin(ang))
    dx = (XX - cx); dy = (YY - cy) / 0.32; dd = np.hypot(dx, dy)
    band = (dd > 46) & (dd < 49)
    put(img, band & (YY <= cy), "haum2")
    m = ((XX - cx) / rx) ** 2 + ((YY - cy) / 17) ** 2 <= 1
    put(img, m, "haum"); put(img, m & ((XX - cx) / rx + (YY - cy) / 17 > 0.5) & _CHK, "haum2")
    put(img, m & (((XX - cx - 6 * math.cos(ang * 2)) / 5) ** 2 + ((YY - cy + 3) / 4) ** 2 < 1), "red")
    put(img, band & (YY > cy), "haum2")


def fb_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    th = L("twist", "Haumea", -0.3)
    if t < th:
        fb_earth(img, 90, 128, 60, 36, spin=t * 0.05)
        if t < L("twist", "A", 0): img[:] = img[..., [2, 0, 1]]
    else: haumea(img, 90, 128, t)
    if int(t * 30) % 11 == 0 and t > 0.68:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < L("twist", "A", 0): chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        elif t < th: chip(pil, "IT'S REAL", bg="purple")
        else:
            chip(pil, "HAUMEA", bg="purple"); ptext(pil, "DWARF PLANET", W / 2, 52, "lgray", 8)
            if t > L("twist", "day", -0.2): counter(pil, "ONE DAY", "4 HOURS", y=244, col="haum")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def fb_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - L("kicker", "squished,", -0.2)) / 0.8)
    rx = 38 + 6 * k; ry = 38 - 5 * k
    m = ((XX - 90) / rx) ** 2 + ((YY - 128) / ry) ** 2 <= 1
    xs = (XX - 90) / rx; ys = (YY - 128) / ry
    lam = -xs * 0.5 - ys * 0.4 + np.sqrt(np.clip(1 - xs ** 2 - ys ** 2, 0, 1)) * 0.75
    simple_surface(img, m, (xs * 0.25 + 0.5 + t * 0.05) % 1, np.clip(0.5 + ys * 0.48, 0, 1), lam)
    if k > 0:
        for s in (-1, 1): line(img, 90 + s * (rx + 2), 128, 90 + s * (rx + 10), 128, "yellow")
    def ov(pil):
        chip(pil, "REAL EARTH")
        if k > 0.4: ptext(pil, "+43 KM", 152, 114, "yellow", 8); counter(pil, "EARTH IS", "SQUISHED", y=242, col="s_ocean")
    return img, ov, 0


def fb_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    fb_earth(img, 90, 145, 66, 38, ang=-0.4 + 0.15 * math.sin(t * 2), spin=t * 0.08)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHAPE", W / 2, 260, "pink", 8); ptext(pil, "SHOULD EARTH BE?", W / 2, 272, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=fb_hook, shape=fb_shape, size=fb_size, tips=fb_tips, oceans=fb_oceans,
          weight=fb_weight, spin=fb_spin, sunrise=fb_sunrise, collapse=fb_collapse, twist=fb_twist, kicker=fb_kicker,
          outro=fb_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", str_t() - 0.8), "riser", 0)); ev.append((g("hook", str_t()), "hit", 0)); ev.append((g("hook", str_t() + 0.1), "wobble", 0))
    ev.append((g("shape", L("shape", "stretch", -0.1)), "wobble", 1))
    for i in range(6): ev.append((g("size", L("size", "tips", -0.1) + i * 0.13), "tick", i))
    ev.append((g("size", L("size", "middle", -0.2)), "ding", 0))
    for i in range(9): ev.append((g("tips", L("tips", "tips", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("tips", L("tips", "air.", -0.6)), "wind", 0))
    ev.append((g("oceans", L("oceans", "slide", -0.2)), "drain", 0))
    ev.append((g("weight", L("weight", "less", -0.2)), "blip", 0)); ev.append((g("weight", L("weight", "more", -0.2)), "blip", 4))
    ev.append((g("spin", L("spin", "wobble,", -0.3)), "wobble", 0))
    for i in range(6): ev.append((g("spin", L("spin", "tumbling", -0.2) + i * 0.32), "whoosh", i))
    for i in range(6): ev.append((g("sunrise", 0.2 + i * 0.4), "swish", i))
    ev.append((g("collapse", L("collapse", "squish", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "squish", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "Haumea", -0.3)), "whoosh", 0))
    for i in range(8): ev.append((g("twist", L("twist", "spins", 0) + i * 0.18), "swish", i))
    ev.append((g("kicker", L("kicker", "squished,", -0.2)), "ding", 1))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
