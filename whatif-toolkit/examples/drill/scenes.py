# "What if Earth was a drill" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), groove=(28, 120, 40), groove2=(30, 100, 180), sdirt=(94, 70, 54),
                 rock1=(122, 90, 64), rock2=(100, 74, 56), rock3=(84, 62, 50), rock4=(70, 52, 44),
                 snowg=(225, 235, 250), steel=(150, 160, 175), steel2=(95, 105, 125), hot=(255, 120, 30),
                 hot2=(255, 200, 60)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 112; BEAT = 60 / BPM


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


# ---------------- the drill planet ----------------
TURNS = 2.6


def drill(img, cx, by, R, Hh, spin=0.0, tilt=0.22, base_face=0.0, sea=0.0, dark=1.0):
    """Drill-bit Earth, base at (cx, by), tip at by - Hh. Spiral grooves twist up the cone.
    base_face 0..1 shows the flat base (camera below). Returns mask."""
    h = (by - YY) / Hh
    hc = np.clip(h, 0, 1)
    thread = 1 + 0.09 * np.sign(np.sin(2 * math.pi * (hc * TURNS * 2 - spin * 2 + np.sign(XX - cx) * 0.25)))
    Rh = R * (1 - h) * np.where(hc < 0.85, thread, 1.0)
    inside = (h >= 0) & (h <= 1) & (np.abs(XX - cx) <= Rh)
    # rounded base edge: ellipse at the bottom
    ell = (((XX - cx) / R) ** 2 + ((YY - by) / max(0.5, R * tilt)) ** 2) <= 1
    m = inside | (ell & (YY >= by))
    nx = np.clip((XX - cx) / np.maximum(Rh, 0.5), -1, 1)
    nx = np.where(YY >= by, np.clip((XX - cx) / R, -1, 1), nx)
    hh = np.clip(h, 0, 1)
    phi = np.arcsin(nx)
    phase = phi / (2 * math.pi) + hh * TURNS - spin
    gro = ((phase % 1.0) < 0.2)
    u = phase % 1.0; v = 0.25 + 0.6 * (1 - hh)
    lam = (-nx * 0.9 + 0.25) * dark
    ice = hh > 0.82
    simple_surface(img, m, u * 0.999, v, lam, ice=ice)
    lit = (lam > 0.12) | ((lam > -0.06) & _CHK)
    put(img, m & gro & lit & ~ice, "groove"); put(img, m & gro & ~lit, "s_night")
    put(img, m & gro & ice & lit, "snowg")
    if base_face > 0:
        bf = (((XX - cx) / R) ** 2 + ((YY - by) / max(0.5, R * tilt * (1 + 1.1 * base_face))) ** 2) <= 1
        put(img, bf, "s_land"); dither(img, bf & ((XX - cx) > R * 0.3), 0.5, "s_nland")
        if sea > 0:
            sm = (((XX - cx) / (R * 0.8 * sea)) ** 2 + ((YY - by) / max(0.5, R * 0.8 * sea * tilt * (1 + 2.5 * base_face))) ** 2) <= 1
            put(img, sm, "s_ocean"); dither(img, sm & ((XX - cx) > R * 0.3), 0.5, "s_night")
        m |= bf
    edge_light(img, m, 0.35)
    return m


def sparks(img, cx, cy, t, n=24, spread=40):
    r = np.random.default_rng(int(t * 30))
    for i in range(n):
        a = r.random() * 6.28; d = r.random() * spread
        dot(img, cx + d * math.cos(a), cy + d * math.sin(a) * 0.6, "yellow" if i % 2 else "orange")


# ---------------- scenes ----------------
def hook_t(): return L("hook", "drill?", -0.05)


def dr_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    if t < th: simple_earth(img, cx, cy, 30, rot=t * 0.08)
    else:
        k = t - th; sc = 1 + 0.2 * math.exp(-k * 7) * math.cos(k * 25)
        drill(img, cx, 168, 30 * sc, 96 * sc, spin=t * 2.0)
        if k < 1.2: sparks(img, cx, 72, t, 18, 14)
        if k < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "WAS A", W / 2, 36, "white", 12)
        ptext(pil, "DRILL?", W / 2, 54, "yellow", 20)
    return img, ov, (4 if 0 < t - th < 0.5 else 0)


def meas_t(): return L("shape", "tip", -0.2)


def dr_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    by, Hh = 170, 108
    drill(img, 90, by, 34, Hh, spin=t * 0.5)
    k = ease((t - meas_t()) / 1.6)
    cmy = by - Hh * 0.25
    if t > L("shape", "base,", -0.2): put(img, disc_mask(90, cmy, 2), "yellow")
    if k > 0:
        line(img, 98, cmy, 98, cmy - (Hh * 0.75) * k, "yellow")
        line(img, 95, cmy, 101, cmy, "yellow")
    def ov(pil):
        chip(pil, "DRILL PLANET")
        if t > L("shape", "base,", -0.2): ptext(pil, "CENTER", 132, cmy - 4, "yellow", 8)
        counter(pil, "TIP DISTANCE", f"{int(14000 * k):,} KM")
    return img, ov, 0


def bounce_times():
    t0 = L("tip", "tip,", 0.1); return [t0 + i * 1.15 for i in range(4)]


def dr_tip(t, d):
    img = canvas(); stars(img, t, 0.8)
    drill(img, 90, 360, 120, 260, spin=t * 0.15)
    tipy = 100
    h = 0
    for b in bounce_times():
        if b <= t < b + 1.1:
            q = (t - b) / 1.1; h = 60 * 4 * q * (1 - q)
    dude(img, 90, tipy - h, t, walk=h > 2)
    if h > 5: dot(img, 87, tipy - h - 8, "s_skin"); dot(img, 93, tipy - h - 8, "s_skin")
    k = ease((t - L("tip", "weigh", -0.3)) / 1.0)
    def ov(pil):
        chip(pil, "FEATHERWEIGHT")
        counter(pil, "YOUR WEIGHT", f"{int(round(70 - 55 * k))} KG")
    return img, ov, 0


def dr_grooves(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, by, R, Hh = 90, 172, 42, 120; spin = t * 0.12
    drill(img, cx, by, R, Hh, spin=spin)
    k = ease((t - L("grooves", "Rivers", -0.3)) / 0.8)
    if k > 0:
        for j in range(2):
            for i in range(160):
                s_ = ((i / 160) + t * 0.12 + j * 0.5) % 1.0
                hh = 1 - s_
                if hh > 0.8: continue
                phase = j * 0.5 + 0.1
                phi = (phase - hh * TURNS + spin) * 2 * math.pi
                if math.cos(phi) <= 0.05: continue
                x = cx + R * (1 - hh) * math.sin(phi); y = by - Hh * hh
                if i % 2 == 0 or k > 0.6: dot(img, x, y, "sky" if (i + int(t * 10)) % 3 else "white")
    def ov(pil): chip(pil, "SPIRAL RIVERS")
    return img, ov, 0


def sea_k(t): return ease((t - L("ocean", "pools", -0.3)) / 2.0)


def dr_ocean(t, d):
    img = canvas(); stars(img, t, 0.8)
    q = ease((t - 0.2) / 1.0); k = sea_k(t)
    cy, R, Hh = 125, 40, 100
    by = cy + Hh * 0.35
    tmp = canvas(); m = drill(tmp, 90, by, R, Hh, spin=t * 0.2)
    sy = math.cos(math.pi * q)
    if abs(sy) < 0.05: sy = 0.05 if sy >= 0 else -0.05
    src = np.clip(np.round(cy + (np.arange(H) - cy) / sy).astype(int), 0, H - 1)
    ok = (np.abs((np.arange(H) - cy) / sy) < H)
    mm = m[src] & ok[:, None]
    img[mm] = tmp[src][mm]
    if q > 0.5:
        ty = cy + (by - cy) * sy
        ry = R * 0.32 * (2 * q - 1)
        top = (((XX - 90) / R) ** 2 + ((YY - ty) / max(0.5, ry)) ** 2) <= 1
        put(img, top, "s_land"); dither(img, top & ((XX - 90) > R * 0.45), 0.5, "s_nland")
        if k > 0:
            sm = (((XX - 90) / (R * 0.85 * k)) ** 2 + ((YY - ty) / max(0.5, ry * 0.85 * k)) ** 2) <= 1
            put(img, sm, "s_ocean"); put(img, sm & (((XX - 90 + 8) / (R * 0.3)) ** 2 + ((YY - ty + 2) / max(0.5, ry * 0.25)) ** 2 <= 1), "sky")
        edge_light(img, top, 0.4)
    def ov(pil):
        chip(pil, "BASE OCEAN")
        counter(pil, "OCEAN ON BASE", f"{int(100 * k)}%")
    return img, ov, 0


def spin_k(t): return ease((t - L("spin", "rim", -0.3)) / 1.6)


def dr_spin(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, R = 90, 120, 56
    k = spin_k(t); ang = t * (0.4 + 6 * k)
    simple_earth(img, cx, cy, R, rot=ang * 0.16, light=(-0.4, 0.2, 0.9), tilt=1.4)
    for i in range(5 if k > 0.2 else 0):
        a0 = -ang * 1.0 + i * 1.25
        for j in range(18):
            a = a0 - j * 0.04; r = R + 4 + (i % 2) * 3
            dot(img, cx + r * math.cos(a), cy + r * math.sin(a), "white" if j < 8 else "lgray")
    a = -ang; x = cx + (R + 1) * math.cos(a); y = cy + (R + 1) * math.sin(a)
    put(img, disc_mask(x, y, 2), "s_shirt"); dot(img, x - 2 * math.cos(a + 0.3), y - 2 * math.sin(a + 0.3), "s_skin")
    for j in range(3): dot(img, x + (3 + j) * math.cos(a + 1.57 + 0.4 * math.sin(t * 20)), y + (3 + j) * math.sin(a + 1.57), "s_pants")
    def ov(pil):
        chip(pil, "RIM SPEED")
        counter(pil, "SPEED", f"{int(1950 * k):,} KM/H")
        if k > 0.8 and int(t * 4) % 2: ptext(pil, "WHEE!", W / 2, 50, "white", 8)
    return img, ov, (1 if k > 0.9 and int(t * 10) % 4 == 0 else 0)


def crush_k(t): return ease((t - L("collapse", "crush", -0.3)) / 1.5)


def dr_collapse(t, d):
    img = canvas(); stars(img, t, 0.7)
    k = crush_k(t); cx = 90
    if k < 0.75:
        q = k / 0.75
        drill(img, cx, 165 - 10 * q, 34 + 4 * q, 108 * (1 - 0.6 * q), spin=t * (0.5 + 3 * q))
        if q > 0.15: sparks(img, cx, 120, t, 10, 30)
    else:
        q = (k - 0.75) / 0.25
        simple_earth(img, cx, 128, 30 + 3 * q, rot=t * 0.08)
        if q < 0.3: img[:] = img * 0.6 + P["white"] * 0.4
    def ov(pil): chip(pil, "TOO HEAVY")
    return img, ov, (2 if 0.1 < k < 0.8 else (3 if 0.75 < k < 0.85 else 0))


def kola_t(): return L("twist", "Kola", -0.4)
def real_t(): return L("twist", "Humans", -0.2)


def ground_layers(img, top, t=0.0, wob=0.0):
    cols = ["rock1", "rock2", "rock3", "rock4"]
    for y in range(top, H):
        band = min(3, (y - top) // 45)
        off = int(round(wob * math.sin(y * 0.3 + t * 8))) if y > 200 else 0
        img[y, :] = P[cols[band]]
        if (y - top) % 45 == 0 and y > top: img[y, :] = P["rock4"]
        if off: img[y] = np.roll(img[y], off, 0)
    put(img, (YY >= top) & (YY < top + 3), "s_ice")
    dither(img, (YY > top + 3) & (BAY > 0.85), 1, "rock4")


def derrick(img, x, top):
    for i in range(30):
        w = 2 + i * 0.25
        dot(img, x - w, top - 30 + i, "steel"); dot(img, x + w, top - 30 + i, "steel")
        if i % 6 == 0: line(img, x - w, top - 30 + i, x + w, top - 30 + i, "steel2")
    rect(img, x - 1, top - 34, x + 2, top - 29, "red")


def dr_twist(t, d):
    t1 = real_t()
    img = canvas(); stars(img, t, 0.9)
    if t < t1:
        drill(img, 90, 168, 32, 100, spin=t * 0.6); img[:] = img[..., [2, 0, 1]]
    else:
        top = 100
        ground_layers(img, top)
        derrick(img, 90, top)
        k = ease((t - kola_t()) / max(1.0, d - kola_t() - 0.4))
        bot = top + 3 + int((H - top - 3) * k)
        rect(img, 89, top, 91, bot, "void"); put(img, disc_mask(90, bot, 2), "steel")
        if k > 0 and k < 1: sparks(img, 90, bot, t, 6, 4)
    if int(t * 30) % 11 == 0 and t >= t1:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < t1: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "KOLA BOREHOLE", bg="purple")
            k = ease((t - kola_t()) / max(1.0, d - kola_t() - 0.4))
            counter(pil, "DEPTH", f"{int(12262 * k):,} M", col="orange")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def zoom_k(t): return ease((t - 0.1) / 1.6)


def dr_depth(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = zoom_k(t)
    r = 60 / max(0.05, k) if k < 1 else 60
    r = min(r, 900)
    cx, cy = 90, 92 + r
    simple_earth(img, cx, cy, r, rot=0.1)
    hx, hy = cx, cy - r
    line(img, hx, hy, hx, hy + max(1, r * 12.262 / 6371), "red")
    if k > 0.8:
        line(img, hx + 18, hy - 16, hx + 4, hy - 4, "yellow")
        line(img, hx + 4, hy - 4, hx + 9, hy - 4, "yellow"); line(img, hx + 4, hy - 4, hx + 4, hy - 9, "yellow")
    pk = ease((t - L("depth", "0.2%", -0.3)) / 0.6)
    def ov(pil):
        chip(pil, "BARELY A SCRATCH")
        if k > 0.8: ptext(pil, "THE HOLE", hx + 34, hy - 26, "yellow", 8)
        counter(pil, "OF THE WAY DOWN", f"{0.2 * pk:.1f}%")
    return img, ov, 0


def hot_k(t): return ease((t - 0.2) / 1.8)
def goo_t(): return L("kicker", "plastic.", -0.6)


def dr_kicker(t, d):
    img = canvas()
    k = hot_k(t); g = ease((t - goo_t()) / 0.8)
    ground_layers(img, 0, t, wob=2 * g)
    rect(img, 86, 0, 95, 180, "void")
    by = 180
    glow = disc_mask(90, by, 30 * k + 2)
    dither(img, glow, 0.5 * k, "hot"); dither(img, disc_mask(90, by, 18 * k + 1), 0.6 * k, "hot2")
    # drill rod + drooping bit
    for y in range(0, by - 10): rect(img, 89, y, 92, y + 1, "steel")
    for i in range(14):
        dx = int(round(g * (i * i) * 0.06)); y = by - 10 + i
        rect(img, 87 + dx + i // 3, y, 94 + dx - i // 3, y + 1, "steel2" if i % 3 == 0 else "steel")
    def ov(pil):
        chip(pil, "TOO HOT", bg="red")
        counter(pil, "TEMP", f"{int(180 * k)}°C", col="orange")
        if g > 0.3 and int(t * 4) % 2: ptext(pil, "BLOOP", 140, 150, "white", 8)
    return img, ov, 0


def dr_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    drill(img, 90, 186 + 2 * math.sin(t * 1.3), 34, 108, spin=t * 0.8)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHOULD", W / 2, 266, "pink", 8); ptext(pil, "EARTH BE NEXT?", W / 2, 278, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=dr_hook, shape=dr_shape, tip=dr_tip, grooves=dr_grooves, ocean=dr_ocean,
          spin=dr_spin, collapse=dr_collapse, twist=dr_twist, depth=dr_depth, kicker=dr_kicker, outro=dr_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 0.9), "riser", 0)); ev.append((g("hook", hook_t()), "hit", 0))
    ev.append((g("hook", hook_t() + 0.05), "drill", 0))
    ev.append((g("shape", 0.3), "whoosh", 0))
    for i in range(6): ev.append((g("shape", meas_t() + i * 0.25), "tick", i))
    ev.append((g("shape", meas_t() + 1.6), "ding", 0))
    for b in bounce_times(): ev.append((g("tip", b), "boing", 0))
    ev.append((g("grooves", L("grooves", "Rivers", -0.3)), "trickle", 0)); ev.append((g("grooves", L("grooves", "spiraling", -0.1)), "swirl", 0))
    ev.append((g("ocean", L("ocean", "pools", -0.3)), "slosh", 0)); ev.append((g("ocean", L("ocean", "sea.", -0.2)), "splash", 0))
    ev.append((g("spin", L("spin", "rim", -0.3)), "whoosh", 1)); ev.append((g("spin", L("spin", "rim", 1.0)), "whoosh", 2))
    ev.append((g("spin", L("spin", "2,000", 0)), "whee", 0))
    ev.append((g("collapse", L("collapse", "crush", -0.3)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "crush", -0.1) + i * 0.4), "crack", i))
    ev.append((g("collapse", L("collapse", "crush", 1.0)), "settle", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", kola_t()), "drone", 0))
    ev.append((g("depth", 0.1), "whoosh", 3)); ev.append((g("depth", L("depth", "0.2%", -0.1)), "womp", 0))
    ev.append((g("kicker", 0.2), "sizzle", 0)); ev.append((g("kicker", goo_t() + 0.3), "bloop", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    ev.append((g("outro", 1.2), "ding", 2))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
