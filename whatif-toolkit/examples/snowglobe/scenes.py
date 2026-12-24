# "What if Earth was a snow globe" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), glass=(200, 235, 255), glass2=(150, 200, 235), wood=(120, 72, 40),
                 wood2=(84, 50, 30), gold=(240, 190, 60), dsky=(74, 143, 216), dsky2=(126, 196, 240),
                 sand=(232, 196, 120), sand2=(205, 165, 95), snowc=(250, 252, 255), cloud=(235, 238, 245),
                 cloud2=(170, 176, 196), cact=(60, 150, 70), heatc=(255, 80, 60), dome=(230, 240, 250),
                 o2=(120, 220, 255), mnt=(110, 105, 120), mnt2=(80, 76, 92)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 104; BEAT = 60 / BPM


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


def glass_ball(img, cx, cy, r):
    """Clear glass sphere: faint tint, thin rim, highlight arcs."""
    m = disc_mask(cx, cy, r); dither(img, m, 0.08, "glass")
    d = np.hypot(XX - cx, YY - cy); a = np.arctan2(YY - cy, XX - cx)
    put(img, (np.abs(d - r) < 0.8), "glass2")
    put(img, (np.abs(d - r * 0.86) < 1.0) & (a > -2.6) & (a < -1.9), "white")
    put(img, (np.abs(d - r * 0.86) < 0.7) & (a > -1.75) & (a < -1.55), "white")


def globe_base(img, cx, top, w=40):
    for i in range(14):
        hw = w * 0.5 + i * 0.6
        rect(img, cx - hw, top + i, cx + hw + 1, top + i + 1, "wood" if i % 6 else "wood2")
    rect(img, cx - w * 0.5 - 2, top + 3, cx + w * 0.5 + 3, top + 5, "gold")
    rect(img, cx - w * 0.5 - 8, top + 14, cx + w * 0.5 + 9, top + 16, "wood2")


FL = [(np.random.default_rng(i).random(), np.random.default_rng(i + 99).random(), 0.5 + (i % 5) * 0.2) for i in range(160)]


def globe_snow(img, cx, cy, r, t, swirl=0.0, n=90):
    for i, (u, v, sp) in enumerate(FL[:n]):
        if swirl > 0:
            a = u * 6.283 + t * (1.5 + sp) * swirl; rr = r * (0.2 + 0.75 * v)
            x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.9
        else:
            x = cx + (u - 0.5) * 1.7 * r + math.sin(t * 2 + i) * 2
            y = cy - r + ((v * 2 * r + t * 10 * sp) % (2 * r))
        if (x - cx) ** 2 + (y - cy) ** 2 < (r - 2) ** 2: dot(img, x, y, "snowc" if i % 3 else "lgray")


def snow_earth(img, cx, cy, r, t, white=0.0):
    simple_earth(img, cx, cy, r, rot=t * 0.08)
    if white > 0:
        m = disc_mask(cx, cy, r)
        land = m & np.all(np.abs(img - P["s_land"]) < 1, axis=-1)
        dither(img, land, white, "s_ice"); dither(img, m & _CHK, white * 0.3, "snowc")


def snowfall(img, t, n=80, speed=30, ymax=H):
    for i in range(n):
        x = (i * 53 + math.sin(t * 1.3 + i) * 6) % W; y = (i * 97 + t * speed * (0.6 + (i % 5) / 6)) % ymax
        img[int(y), int(x)] = P["snowc"] if i % 3 else P["lgray"]


# ---------------- scenes ----------------
def sg_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, r = 90, 128, 44
    snow_earth(img, cx, cy, 30, t, 0.3)
    glass_ball(img, cx, cy, r)
    globe_snow(img, cx, cy, r, t)
    globe_base(img, cx, cy + r - 6, 52)
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS", W / 2, 20, "white", 8)
        ptext(pil, "A SNOW GLOBE?", W / 2, 36, "glass", 12)
    return img, ov, 0


def sg_dome(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, er = 90, 128, 40
    k = ease((t - L("dome", "glass", -0.2)) / 1.0)
    simple_earth(img, cx, cy, er, rot=t * 0.08)
    if k > 0:
        rr = er + 6
        d_ = np.hypot(XX - cx, YY - cy); a = np.arctan2(YY - cy, XX - cx)
        shown = ((a + math.pi) / 6.283) < k
        put(img, (np.abs(d_ - rr) < 0.8) & shown, "glass")
        dither(img, (d_ < rr) & (d_ > er) & shown, 0.25, "glass2")
        put(img, (np.abs(d_ - rr * 0.95) < 0.7) & (a > -2.5) & (a < -1.9) & shown, "white")
    tp = L("dome", "planes", -0.2)
    if t > tp:
        a = -math.pi / 2 + (t - tp) * 0.6; px, py = cx + (er + 3) * math.cos(a), cy + (er + 3) * math.sin(a)
        rect(img, px - 3, py, px + 4, py + 1, "white"); dot(img, px, py - 1, "white"); dot(img, px - 3, py - 1, "red")
    km = int(10 * ease((t - L("dome", "10", -0.1)) / 0.6))
    def ov(pil):
        chip(pil, "GLASS DOME")
        if t > L("dome", "10", -0.1): counter(pil, "GLASS HEIGHT", f"{km} KM", col="glass")
    return img, ov, 0


def shake_t(): return L("shake", "shake...", -0.1)


def sg_shake(t, d):
    img = canvas(); stars(img, t, 0.8)
    ts = shake_t(); sw = 1.0 if ts < t < ts + 1.0 else 0.0
    off = 5 * math.sin(t * 40) if sw else 0
    cx, cy, r = 90 + off, 126, 46
    w = ease((t - L("shake", "snow", -0.2)) / 1.6)
    snow_earth(img, cx, cy, 24, t, w)
    glass_ball(img, cx, cy, r)
    globe_snow(img, cx, cy, r, t, swirl=1.0 if t < ts + 1.4 and t > ts else 0.0, n=160)
    globe_base(img, cx, cy + r - 6, 54)
    def ov(pil):
        chip(pil, "SHAKE IT!", bg="navy")
        counter(pil, "SNOWING ON", f"{int(100 * w)}% OF EARTH", col="glass", size=12)
    return img, ov, (2 if sw else 0)


def cactus(img, x, base, h):
    rect(img, x, base - h, x + 3, base, "cact"); rect(img, x - 3, base - h + 4, x, base - h + 6, "cact")
    rect(img, x - 3, base - h + 1, x - 2, base - h + 6, "cact"); rect(img, x + 3, base - h + 6, x + 6, base - h + 8, "cact")
    rect(img, x + 5, base - h + 3, x + 6, base - h + 8, "cact")


def sg_desert(t, d):
    k = ease((t - L("desert", "Sahara", -0.3)) / max(1, L("desert", "white.", 0.3) - L("desert", "Sahara", -0.3)))
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2"); dither(img, np.ones((H, W), bool), 0.35 * k, "cloud2")
    base = 172
    # dunes
    dune = YY > base - 6 * np.sin(XX * 0.05) - 4 * np.sin(XX * 0.11 + 1)
    put(img, dune, "sand"); dither(img, dune & (YY > base + 6), 0.4, "sand2")
    # pyramids
    for px, s in ((40, 22), (75, 14)):
        for i in range(s):
            rect(img, px - i, base - 6 - s + i, px + i + 1, base - 5 - s + i, "sand2" if i % 4 == 0 else "sand")
            rect(img, px, base - 6 - s + i, px + i + 1, base - 5 - s + i, "sand2")
    for x, h in ((120, 16), (150, 12)): cactus(img, x, base - 2, h)
    # snow piles up
    put(img, dune & (YY < base - 6 * np.sin(XX * 0.05) - 4 * np.sin(XX * 0.11 + 1) + 1 + 4 * k) & (BAY < k * 1.2), "snowc")
    dither(img, (YY < base + 40) & ~dune, k * 0.0, "snowc")
    if k > 0:
        top = np.all(np.abs(img - P["sand"]) < 1, axis=-1) & (YY < base)
        dither(img, top, k, "snowc")
        top2 = np.all(np.abs(img - P["sand2"]) < 1, axis=-1) & (YY < base)
        dither(img, top2, k * 0.8, "s_ice")
    snowfall(img, t, 40 + int(80 * k), 30, ymax=base + 10)
    dude(img, 100, base, t, walk=False, shirt="blue")
    def ov(pil):
        chip(pil, "SNOW IN THE SAHARA")
        counter(pil, "SAHARA SNOW", f"{int(100 * k)}%", col="glass")
    return img, ov, 0


def sg_clouds(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    ceil = 62
    put(img, YY < ceil, "navy"); stars(img, t, 0.7, ymax=ceil)
    rect(img, 0, ceil, W, ceil + 2, "glass"); rect(img, 0, ceil + 2, W, ceil + 3, "glass2")
    for x in range(int(t * 30) % 40 - 40, W, 40): line(img, x, ceil + 1, x + 8, ceil + 1, "white")
    base = 172
    simple_ground(img, 0, W, base, H - base)
    k = ease((t - L("clouds", "Storm", -0.3)) / 1.6); f = ease((t - L("clouds", "spread", -0.3)) / 1.0)
    top = base - 30 - (base - 30 - ceil - 3) * k
    # tower
    for i in range(10):
        y = base - 25 - i * (base - 25 - top) / 9
        put(img, disc_mask(90 + 6 * math.sin(i * 1.7), y, 16 - i * 0.4), "cloud")
    put(img, disc_mask(90, base - 22, 22) & (YY > base - 30), "cloud2")
    # flattened anvil under the glass
    aw = 20 + 70 * f
    anvil = (np.abs(XX - 90) < aw) & (YY > ceil + 3) & (YY < ceil + 12 - 4 * (np.abs(XX - 90) / max(aw, 1)))
    if k > 0.85: put(img, anvil, "cloud"); put(img, anvil & (YY > ceil + 8) & _CHK, "cloud2")
    if 0.7 < k and f < 0.6 and int(t * 8) % 3 == 0: line(img, 60, 90, 70, 120, "yellow"); line(img, 70, 120, 64, 140, "yellow")
    dude(img, 150, base, t, walk=False)
    def ov(pil):
        chip(pil, "GLASS CEILING")
        ptext(pil, "10 KM", 150, ceil + 6, "glass", 8)
    return img, ov, (2 if 0.9 < k and f < 0.2 else 0)


def bonk_t(): return L("rocket", "space", -0.1)


def sg_rocket(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    ceil = 62
    put(img, YY < ceil, "navy"); stars(img, t, 0.7, ymax=ceil)
    rect(img, 0, ceil, W, ceil + 2, "glass"); rect(img, 0, ceil + 2, W, ceil + 3, "glass2")
    base = 172
    simple_ground(img, 0, W, base, H - base)
    # low plane
    px = (t * 40) % 220 - 20
    rect(img, px - 5, 140, px + 6, 142, "white"); rect(img, px - 2, 137, px + 1, 140, "white"); dot(img, px + 5, 139, "red"); rect(img, px - 5, 137, px - 4, 140, "white")
    # rocket
    tb = bonk_t(); tl = L("rocket", "rockets", -0.3)
    if t < tl: ry = base - 12
    elif t < tb: ry = base - 12 - (base - 12 - ceil - 14) * ease((t - tl) / (tb - tl))
    else: ry = ceil + 14 + min(30, (t - tb) * 50)
    rx = 130
    rect(img, rx - 2, ry - 10, rx + 3, ry + 4, "white"); dot(img, rx, ry - 11, "red"); dot(img, rx + 1, ry - 11, "red")
    rect(img, rx - 4, ry + 1, rx - 1, ry + 5, "red"); rect(img, rx + 2, ry + 1, rx + 5, ry + 5, "red")
    if tl < t < tb + 0.1:
        for j in range(8): dot(img, rx + math.sin(t * 40 + j), ry + 6 + j, "orange" if j < 4 else "yellow")
    if t > tb:
        for j in range(6):
            a = -math.pi + j * 0.6; line(img, rx, ceil + 1, rx + 10 * math.cos(a), ceil + 1 - 0 + 6 * abs(math.sin(a)), "white")
        if t - tb < 0.6: ptext_ = True
    def ov(pil):
        chip(pil, "NO WAY OUT", bg="red")
        if t > tb and t - tb < 1.0: ptext(pil, "BONK!", rx, ceil + 18, "yellow", 8)
        counter(pil, "ROCKETS TO SPACE", "0" if t > tb else "...", col="red")
    return img, ov, (2 if 0 < t - bonk_t() < 0.3 else 0)


def sg_heat(t, d):
    img = canvas(); stars(img, t, 0.7)
    cx, cy, er = 78, 128, 32
    sun(img, 20, 40, 10, t)
    k = ease((t - L("heat", "Earth", -0.3)) / max(1, d - L("heat", "Earth", -0.3) - 0.2))
    simple_earth(img, cx, cy, er, rot=t * 0.08)
    m = disc_mask(cx, cy, er); dither(img, m, 0.45 * k, "orange")
    rr = er + 6; d_ = np.hypot(XX - cx, YY - cy)
    put(img, np.abs(d_ - rr) < 0.8, "glass"); dither(img, (d_ < rr) & (d_ > er), 0.2 + 0.3 * k, "heatc")
    for i in range(5):
        q = (t * 0.8 + i * 0.2) % 1
        x0, y0 = 26 + q * 40, 46 + q * 55
        line(img, x0, y0, x0 + 4, y0 + 5, "yellow")
    for i in range(10):
        a = i * 0.63 + t * 0.7; r1 = er + 2 + 3 * abs(math.sin(t * 3 + i))
        x, y = cx + r1 * math.cos(a), cy + r1 * math.sin(a)
        dot(img, x, y, "heatc"); dot(img, x + 1, y + 1, "red")
    thermo(img, None, 156, 70, 160, 0.3 + 0.65 * k)
    def ov(pil):
        chip(pil, "GREENHOUSE EARTH", bg="red")
        counter(pil, "EARTH", "HOTTER..." if k < 0.6 else "HOTTER!!", col="red" if k > 0.5 else "orange")
    return img, ov, 0


def bio_t(): return L("twist", "BIOSPHERE", -0.3)


def biosphere(img, base, t):
    # glass pyramids + dome, white space-frame lines
    for cx, s in ((50, 26), (120, 18)):
        for i in range(s):
            rect(img, cx - i, base - s + i, cx + i + 1, base - s + i + 1, "glass2" if (i + int(cx)) % 4 else "white")
        for j in range(-s, s, 5): line(img, cx, base - s, cx + j, base, "white")
    rr = 14; dm = disc_mask(150, base, rr) & (YY < base)
    put(img, dm, "glass2"); put(img, dm & ((np.round(XX) % 4 == 0) | (np.round(YY) % 4 == 0)), "white")
    rect(img, 70, base - 10, 100, base, "glass2")
    for x in range(70, 100, 4): line(img, x, base - 10, x, base, "white")


def sg_twist(t, d):
    tb = L("twist", "People", -0.2)
    if t < tb:
        img = canvas(); stars(img, t, 0.8)
        simple_earth(img, 90, 128, 30, rot=t * 0.1); img[:] = img[..., [2, 0, 1]]
    else:
        img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
        base = 172
        put(img, YY > base - 4 * np.sin(XX * 0.04), "sand"); dither(img, YY > base + 5, 0.4, "sand2")
        for x, h in ((12, 14), (168, 10)): cactus(img, x, base - 1, h)
        biosphere(img, base, t)
        n = 0
        if t > L("twist", "8", -0.2):
            n = min(8, 1 + int((t - L("twist", "8", -0.2)) / 0.12))
            for i in range(n): dude(img, 62 + i * 7, base, t, walk=False, shirt=["s_shirt", "blue"][i % 2])
    if int(t * 30) % 11 == 0 and t >= tb:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < tb: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "BIOSPHERE 2, 1991", bg="purple")
            if t > L("twist", "8", -0.2): counter(pil, "PEOPLE SEALED INSIDE", str(n), y=244)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def sg_kicker(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    k = ease((t - L("kicker", "oxygen", -0.2)) / 1.4)
    tp = L("kicker", "pump", -0.2)
    if t > tp: k = k * (1 - ease((t - tp) / 1.0))
    km = ease((t - L("kicker", "mountain", -0.2)) / 1.0) * (1 - (ease((t - tp) / 1.0) if t > tp else 0))
    # mountain grows under the dome
    base = 172; peak = base - 10 - 90 * km
    mnt = (YY > peak + np.abs(XX - 90) * 1.1) & (YY < base)
    put(img, mnt, "mnt"); put(img, mnt & (XX > 90) & _CHK, "mnt2"); put(img, mnt & (YY < peak + 12), "snowc")
    simple_ground(img, 0, W, base, H - base)
    dude(img, 90, int(peak) + 1, t, walk=False, shirt="blue")
    # oxygen bar
    o2 = 20.9 - 6.4 * k
    rect(img, 12, 60, 22, 160, "black"); rect(img, 13, 61, 21, 159, "navy")
    hh = 98 * o2 / 21; rect(img, 13, 159 - hh, 21, 159, "o2" if o2 > 17 else "red")
    if t > tp:
        for i in range(6):
            q = (t * 2 + i / 6) % 1; dot(img, 30 + q * 40, 150 - q * 20, "o2"); dot(img, 31 + q * 40, 150 - q * 20, "white")
    def ov(pil):
        chip(pil, "RUNNING OUT OF AIR", bg="red")
        ptext(pil, "O2", 17, 50, "o2", 8)
        if km > 0.1: ptext(pil, f"{3 * km:.0f} KM HIGH" if km > 0.5 else "", 140, max(60, peak - 4), "white", 8)
        counter(pil, "OXYGEN", f"{o2:.1f}%", col="red" if o2 < 17 else "o2")
    return img, ov, 0


def sg_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    cx, cy, r = 90, 140 + 2 * math.sin(t * 1.3), 46
    snow_earth(img, cx, cy, 26, t, 0.6)
    glass_ball(img, cx, cy, r)
    globe_snow(img, cx, cy, r, t, n=120)
    globe_base(img, cx, cy + r - 6, 54)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if t > L("outro", "merry", -0.2):
            c1, c2 = ("red", "green") if int(t * 3) % 2 else ("green", "red")
            ptext(pil, "MERRY", W / 2, 256, c1, 12); ptext(pil, "CHRISTMAS!", W / 2, 272, c2, 12)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=sg_hook, dome=sg_dome, shake=sg_shake, desert=sg_desert, clouds=sg_clouds,
          rocket=sg_rocket, heat=sg_heat, twist=sg_twist, kicker=sg_kicker, outro=sg_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", 0.05), "chime", 0)); ev.append((g("hook", L("hook", "globe?", -0.1)), "sparkle", 0))
    ev.append((g("dome", L("dome", "glass", -0.2)), "glassup", 0)); ev.append((g("dome", L("dome", "planes", -0.2)), "plane", 0))
    ev.append((g("shake", shake_t()), "shake", 0)); ev.append((g("shake", L("shake", "snow", -0.2)), "sparkle", 1))
    for i in range(6): ev.append((g("desert", L("desert", "Sahara", -0.3) + i * BEAT / 2), "pop", i))
    ev.append((g("clouds", L("clouds", "Storm", -0.3)), "rumble", 0)); ev.append((g("clouds", L("clouds", "slam", -0.1)), "thunk", 0))
    ev.append((g("rocket", L("rocket", "rockets", -0.3)), "launch", 0)); ev.append((g("rocket", bonk_t()), "bonk", 0))
    ev.append((g("heat", L("heat", "heat,", -0.1)), "sizzle", 0))
    for i in range(6): ev.append((g("heat", L("heat", "Earth", -0.3) + i * 0.25), "tick", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i in range(8): ev.append((g("twist", L("twist", "8", -0.2) + i * 0.12), "blip", i))
    for i in range(6): ev.append((g("kicker", L("kicker", "oxygen", -0.2) + i * 0.25), "down", i))
    ev.append((g("kicker", L("kicker", "pump", -0.2)), "air", 0))
    ev.append((g("outro", L("outro", "merry", -0.2)), "chime", 1))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
