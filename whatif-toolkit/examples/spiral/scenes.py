# "What if Earth was a spiral" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), side=(30, 120, 40), side2=(20, 80, 30), sdirt=(94, 70, 54),
                 sun2=(255, 220, 120)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM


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


# ---------------- the spiral planet ----------------
def spiral_mask(cx, cy, s, rot=0.0, turns=3.2, a=0.18, w=0.20, tilt=0.62, grow=1.0):
    """Archimedean coil seen from above at a slant. Returns (mask, along 0..1, across -1..1)."""
    b = (1.0 - a) / (2 * math.pi * turns)
    X = (XX - cx) / s; Y = (YY - cy) / (s * tilt)
    r = np.hypot(X, Y); phi = (np.arctan2(Y, X) - rot) % (2 * math.pi)
    n = np.round((r - a - b * phi) / (2 * math.pi * b))
    th = phi + 2 * math.pi * n
    dist = r - (a + b * th)
    thmax = 2 * math.pi * turns * grow
    wid = w * (0.55 + 0.45 * np.clip(1 - th / (2 * math.pi * turns), 0, 1))     # thicker in the middle
    m = (np.abs(dist) < wid / 2) & (th >= 0) & (th <= thmax)
    m |= (r < a + wid.max() * 0.2) & (grow > 0)                                    # hub
    along = np.clip(th / (2 * math.pi * turns), 0, 1); across = np.clip(dist / (wid / 2), -1, 1)
    return m, along, across


def spiral(img, cx, cy, s, rot=0.0, turns=3.2, tilt=0.62, grow=1.0, thick=4, light=1.0, sea_center=0.0):
    """Spiral Earth in the snowflake style: flat blue/green top, green side wall, polar-ice edges."""
    top, al, ac = spiral_mask(cx, cy, s, rot, turns, tilt=tilt, grow=grow)
    side = np.zeros_like(top)
    for k in range(1, thick + 1): side |= np.roll(top, k, 0)
    side &= ~top
    put(img, side, "side"); put(img, side & (np.roll(top, thick, 0) & ~np.roll(top, thick - 1, 0)), "side2")
    put(img, side & _CHK & ~np.roll(top, 2, 0), "sdirt")
    u = (al * 3.0) % 1.0; v = 0.5 + ac * 0.28
    ice = np.abs(ac) > 0.82
    sea = None
    if sea_center > 0:
        rr = np.hypot((XX - cx) / s, (YY - cy) / (s * tilt))
        sea = (rr < 0.45 * sea_center) | (~ice & (al < 0.25 * sea_center))
    lam = np.full((H, W), light)
    simple_surface(img, top, u, v, lam, ice=ice, seas=None)
    if sea is not None: put(img, top & sea & ~ice, "s_ocean")
    edge_light(img, top | side, 0.35)
    return top


def burst(img, cx, cy, k, n=50, seed=3):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.random() * 6.283; sp = 30 + r.random() * 90
        dot(img, cx + math.cos(a) * sp * k, cy + math.sin(a) * sp * k + 25 * k * k,
            ["s_land", "s_ocean", "white"][i % 3])


# ---------------- scenes ----------------
def hook_t(): return L("hook", "spiral?", -0.05)


def sp_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    if t < th:
        simple_earth(img, cx, cy, 30, rot=t * 0.08)
    else:
        k = t - th; sc = 62 * (1 + 0.22 * math.exp(-k * 7) * math.cos(k * 25))
        g = min(1.0, 0.25 + k * 2.5)
        spiral(img, cx, cy, sc, rot=-t * 1.2, grow=g)
        if k < 0.9: burst(img, cx, cy, k)
        if k < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "WAS A", W / 2, 36, "white", 12)
        ptext(pil, "SPIRAL?", W / 2, 54, "yellow", 20)
    return img, ov, (4 if 0 < t - th < 0.5 else 0)



def line(img, x0, y0, x1, y1, col, dash=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        if dash and (i // dash) % 2: continue
        q = i / max(1, n); dot(img, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, col)


def moon_s(img, cx, cy, r):
    m = disc_mask(cx, cy, r); put(img, m, "lgray"); put(img, m & disc_mask(cx + r * 0.3, cy - r * 0.2, r * 0.35), "dgray")
    put(img, m & ((XX - cx) > r * 0.3) & _CHK, "lav")


def unroll_k(t): return ease((t - L("shape", "unrolled", -0.1)) / 1.8)


def sp_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = unroll_k(t); cy = 118
    hub = 90 - 66 * k
    if k < 1: spiral(img, hub, cy, 60 * (1 - k) + 10 * k, rot=-t * 1.0, grow=max(0.05, 1 - k))
    end = hub + 150 * k
    if k > 0:
        x = np.arange(int(hub), int(min(W, end)))
        for xx in x:
            yy = cy + 2 * math.sin(xx * 0.15 + t * 2)
            col = "s_land" if (int(xx * 0.7) % 9) < 5 else "s_ocean"
            rect(img, xx, int(yy) - 3, xx + 1, int(yy) + 2, col); dot(img, xx, int(yy) - 3, "white"); rect(img, xx, int(yy) + 2, xx + 1, int(yy) + 5, "side")
    mt = L("shape", "Moon.", -0.6)
    if t > mt:
        q = ease((t - mt) / 0.5); mx = hub + 150 / 2.8
        moon_s(img, mx, cy - 22, 5)
        line(img, hub, cy - 12, hub + (mx - hub) * q, cy - 12, "yellow")
        line(img, hub, cy + 12, hub + 150 * q, cy + 12, "yellow", dash=2)
    def ov(pil):
        chip(pil, "COIL PLANET")
        if t > mt: ptext(pil, "MOON", hub + 150 / 2.8, cy - 40, "lgray", 8); ptext(pil, "2.8X", min(150, hub + 120), cy + 18, "yellow", 8)
        mk = ease((t - L('shape', 'million', -0.4)) / 1.0) if t > L('shape', 'million', -0.4) else 0.3 * k
        counter(pil, "LENGTH", f"{1.08 * mk:.2f}M KM" if mk > 0.09 else f"{int(1080000 * mk):,} KM")
    return img, ov, 0


def tilt_k(t): return ease((t - L("down", "tilt", -0.4)) / 1.4)


def sp_down(t, d):
    img = canvas(); stars(img, t, 0.6)
    cy = 150; k = tilt_k(t)
    # cut through the coil: bars side by side, thickest in the middle
    for i, x in enumerate(range(-4, 5)):
        bx = 90 + x * 19; hgt = 22 - abs(x) * 3
        rect(img, bx - 7, cy - hgt // 2, bx + 8, cy + hgt // 2, "sdirt"); dither(img, (XX >= bx - 7) & (XX < bx + 8) & (YY > cy - hgt // 2 + 2) & (YY < cy + hgt // 2), 0.3, "s_dirt")
        rect(img, bx - 7, cy - hgt // 2, bx + 8, cy - hgt // 2 + 2, "s_land" if x % 2 else "s_ocean")
        rect(img, bx - 7, cy - hgt // 2, bx + 8, cy - hgt // 2 + 1, "white")
    put(img, disc_mask(90, cy, 3), "yellow")
    dx = 90 + 3 * 19; top = cy - (22 - 9) // 2
    dude(img, dx, top, t, walk=False, lean=round(-3 * k))
    ang = math.pi / 2 + k * 0.75
    ax, ay = dx, top - 20; Lr = 14
    ex, ey = ax + Lr * math.cos(ang), ay + Lr * math.sin(ang)
    line(img, ax, ay, ex, ey, "yellow")
    for s_ in (-0.5, 0.5): line(img, ex, ey, ex - 5 * math.cos(ang + s_), ey - 5 * math.sin(ang + s_), "yellow")
    def ov(pil):
        chip(pil, "SIDEWAYS GRAVITY")
        ptext(pil, "G", ax + 6, ay - 12, "yellow", 8); ptext(pil, "CENTER", 90, cy + 16, "lgray", 8)
        counter(pil, "DOWN POINTS", "TO CENTER" if k > 0.6 else "STRAIGHT")
    return img, ov, 0


def sp_sky(t, d):
    img = canvas("sky"); dither(img, YY > 90, 0.5, "dsky2" if "dsky2" in C else "white")
    k = ease((t - 0.2) / 1.6)
    cx, cy = 90, 470
    dd = np.hypot(XX - cx, YY - cy)
    r0 = 330 + (1 - k) * 60
    band = (dd > r0) & (dd < r0 + 18)
    ang = np.arctan2(YY - cy, XX - cx)
    land = (np.sin(ang * 60) + np.sin(ang * 23 + 1) > 0.3)
    put(img, band, "s_ocean"); put(img, band & land, "s_land"); put(img, band & (dd > r0 + 16), "white")
    under = (dd > r0 - 8) & (dd <= r0); put(img, under, "sdirt"); put(img, under & _CHK & (dd > r0 - 3), "side2")
    dither(img, band | under, 0.15, "sky")
    simple_ground(img, 0, W, 172, H - 172)
    dude(img, 90, 172, t, walk=False); dot(img, 90, 162, "s_skin")
    def ov(pil): chip(pil, "EARTH IN THE SKY")
    return img, ov, 0


def shadow_k(t): return ease((t - L("sun", "block", -0.3)) / 1.6)


def sp_sun(t, d):
    img = canvas(); stars(img, t, 0.7)
    cx, cy = 96, 122
    sun(img, 14, 60, 8, t)
    top = spiral(img, cx, cy, 62, rot=-t * 0.3)
    k = shadow_k(t)
    rr = np.hypot((XX - cx) / 62, (YY - cy) / (62 * 0.62))
    sh = top & (rr < 0.85 * k)
    dither(img, sh, 0.85, "s_night")
    yx, yy = cx + 8, cy - 4
    if t > L("sun", "Live", -0.2):
        dude(img, yx, yy, t, walk=False)
    def ov(pil):
        chip(pil, "INNER = DARK")
        if t > L("sun", "Live", -0.2) and int(t * 3) % 2: ptext(pil, "YOU", yx, yy - 22, "white", 8)
        counter(pil, "DAYLIGHT", f"{int(100 - 90 * k)}%")
    return img, ov, 0


def sea_k(t): return ease((t - L("ocean", "Water", -0.1)) / max(1.0, L("ocean", "whirlpool", 0) - L("ocean", "Water", -0.1)))


def sp_ocean(t, d):
    img = canvas(); stars(img, t, 0.7)
    cx, cy = 90, 122; k = sea_k(t)
    top = spiral(img, cx, cy, 64, rot=-t * 0.3, sea_center=max(0.01, k))
    rng_ = np.random.default_rng(4)
    for i in range(40):
        a0 = rng_.random() * 6.28; ph = (rng_.random() + t * 0.4) % 1
        r = 60 * (1 - ph); a = a0 + ph * 5
        x, y = cx + r * math.cos(a), cy + r * 0.62 * math.sin(a)
        if 0 <= int(y) < H and 0 <= int(x) < W and top[int(y), int(x)]: dot(img, x, y, "sky")
    if k > 0.5:
        for j in range(3):
            for i in range(30):
                a = i * 0.35 + t * 4 + j * 2.1; r = 1 + i * 0.6 * k
                dot(img, cx + r * math.cos(a), cy + r * 0.62 * math.sin(a), "white" if j == 0 else "sky")
    def ov(pil):
        chip(pil, "CENTER OCEAN")
        counter(pil, "WATER IN CENTER", f"{int(100 * k)}%")
    return img, ov, 0


def walk_k(t): return ease((t - L("walk", "Nonstop", -0.2)) / 1.6)


def sp_walk(t, d):
    img = canvas("sky"); dither(img, YY > 90, 0.5, "white")
    k = walk_k(t); off = int(t * 30)
    put(img, YY >= 172, "sdirt"); put(img, (YY >= 172) & (YY < 175), "s_land")
    for x in range(0, W, 12):
        xx = (x - off) % W; rect(img, xx, 175, xx + 3, 177, "s_dirt")
    for x in range(0, W + 40, 50):
        xx = (x - off // 3) % (W + 40) - 20; put(img, disc_mask(xx, 168, 6) & (YY < 172), "leaf" if "leaf" in C else "s_land")
    dude(img, 80, 172, t * 2, walk=True)
    if k > 0.4: rect(img, 79, 162, 82, 163 + int(3 * k), "lgray")
    rect(img, 140, 60, 165, 82, "white"); rect(img, 140, 60, 165, 65, "red")
    def ov(pil):
        chip(pil, "LONG WALK")
        yrs = int(25 * k); ptext(pil, str(yrs), 153, 69, "black", 8, outline="white")
        counter(pil, "YEARS WALKING", str(yrs))
    return img, ov, 0


def crush_k(t): return ease((t - L("collapse", "crush", -0.3)) / 1.6)


def sp_collapse(t, d):
    img = canvas(); stars(img, t, 0.7)
    k = crush_k(t); cx, cy = 90, 125
    if k < 0.75:
        q = k / 0.75
        spiral(img, cx, cy, 62 - 28 * q, rot=-t * (0.6 + 4 * q), turns=3.2 + 2 * q)
        if q > 0.2:
            for i in range(20):
                a = i * 0.9 + t * 3; r = (62 - 28 * q) * (0.2 + (i % 5) * 0.15)
                if int(t * 12 + i) % 3 == 0: dot(img, cx + r * math.cos(a), cy + r * 0.62 * math.sin(a), "magma" if i % 2 else "yellow")
    else:
        q = (k - 0.75) / 0.25
        simple_earth(img, cx, cy, 32 * (0.8 + 0.2 * q), rot=t * 0.08)
        if q < 0.3: img[:] = img * 0.6 + P["white"] * 0.4
    def ov(pil): chip(pil, "TOO HEAVY")
    shake = 2 if 0.1 < k < 0.8 else (3 if 0.75 < k < 0.85 else 0)
    return img, ov, shake


_gr = np.random.default_rng(9)
GAL = []
for arm in range(2):
    for i in range(380):
        th = _gr.random() * 4.2 * math.pi; r = 3 * math.exp(0.2 * th)
        j = _gr.normal(0, 0.9 + r * 0.06)
        GAL.append((th + arm * math.pi, r, j, _gr.random()))
for i in range(160):
    GAL.append((_gr.random() * 6.28, abs(_gr.normal(0, 6)), 0, _gr.random()))


def galaxy(img, cx, cy, sc, rot, tilt=0.55):
    for th, r, j, b in GAL:
        a = th + rot; x = cx + (r * math.cos(a) - j * math.sin(a)) * sc; y = cy + (r * math.sin(a) + j * math.cos(a)) * sc * tilt
        col = "yellow" if r < 6 else ("white" if b > 0.7 else ("lav" if b > 0.35 else "pink"))
        dot(img, x, y, col)
    dither(img, (((XX - cx) / (8 * sc)) ** 2 + ((YY - cy) / (8 * sc * tilt)) ** 2) < 1, 0.6, "peach")
    put(img, (((XX - cx) / (4 * sc)) ** 2 + ((YY - cy) / (4 * sc * tilt)) ** 2) < 1, "white")


def you_pos(cx, cy, sc, rot, tilt=0.55):
    th = 3.4 * math.pi; r = 3 * math.exp(0.2 * th); a = th + rot
    return cx + r * math.cos(a) * sc, cy + r * math.sin(a) * sc * tilt


def gal_t(): return L("twist", "already", -0.3)


def sp_twist(t, d):
    t1 = gal_t()
    img = canvas(); stars(img, t, 0.9)
    if t < t1:
        spiral(img, 90, 125, 60, rot=-t * 0.6); img[:] = img[..., [2, 0, 1]]
    else:
        z = 0.4 + 1.0 * ease((t - t1) / 1.4); rot = -t * 0.15
        galaxy(img, 90, 122, z, rot)
        yx, yy = you_pos(90, 122, z, rot)
        if int(t * 4) % 2: put(img, disc_mask(yx, yy, 2), "red")
    if int(t * 30) % 11 == 0 and t >= t1:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < t1: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "MILKY WAY", bg="purple")
            if t > L("twist", "arms", -0.4):
                ptext(pil, "YOU ARE HERE", min(130, max(50, yx)), yy - 16, "white", 8)
                counter(pil, "TO THE CENTER", "26,000 LY", col="pink")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


DINO = ["..GGG.", ".GGWGG", ".GGGGG", "GGGG..", "GGGGGG", ".GGGG.", ".G..G."]


def dino_t(): return L("kicker", "dinosaurs", -0.3)


def sp_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    rot = -0.4; cx, cy = 90, 104
    galaxy(img, cx, cy, 1.0, rot)
    a = t * 1.1
    for i in range(60):
        b = a - i * 0.04
        if b < 0: break
        r = 26; dot(img, cx + r * math.cos(b) * 1.0, cy + r * math.sin(b) * 0.55, "yellow" if i < 30 else "orange")
    put(img, disc_mask(cx + 26 * math.cos(a), cy + 26 * 0.55 * math.sin(a), 1.6), "yellow")
    dt = dino_t()
    if t > dt - 0.6:
        ex, ey = 90, 168
        q = t - dt
        if q < 0:
            put(img, (((XX - ex) / 6) ** 2 + ((YY - ey) / 8) ** 2) < 1, "white")
            if int(t * 10) % 2: img[:] = np.roll(img, 0, 1)
        else:
            for x_ in (-7, 6):
                put(img, (((XX - ex - x_) / 4) ** 2 + ((YY - ey - 3) / 5) ** 2) < 1, "white")
            hop = int(3 * abs(math.sin(q * 6))) if q < 1.2 else 0
            for j, row in enumerate(DINO):
                for i, c_ in enumerate(row):
                    if c_ == "G": rect(img, ex - 6 + i * 2, ey - 14 + j * 2 - hop, ex - 4 + i * 2, ey - 12 + j * 2 - hop, "green")
                    if c_ == "W": rect(img, ex - 6 + i * 2, ey - 14 + j * 2 - hop, ex - 4 + i * 2, ey - 12 + j * 2 - hop, "black")
    def ov(pil):
        chip(pil, "GALACTIC YEAR")
        if t > dt + 0.3 and int(t * 3) % 2: ptext(pil, "RAWR!", 120, 140, "white", 8)
        counter(pil, "ONE LAP", "230M YEARS")
    return img, ov, 0


def sp_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    spiral(img, 90, 145 + 2 * math.sin(t * 1.3), 62, rot=-t * 0.8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=sp_hook, shape=sp_shape, down=sp_down, sky=sp_sky, sun=sp_sun,
          ocean=sp_ocean, walk=sp_walk, collapse=sp_collapse, twist=sp_twist, kicker=sp_kicker, outro=sp_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 0.9), "riser", 0)); ev.append((g("hook", hook_t()), "hit", 0))
    ev.append((g("shape", L("shape", "unrolled", -0.1)), "whoosh", 0))
    for i in range(6): ev.append((g("shape", L("shape", "million", -0.4) + i * 0.16), "tick", i))
    ev.append((g("shape", L("shape", "million", 0.6)), "ding", 0)); ev.append((g("shape", L("shape", "Moon.", -0.6)), "sparkle", 0))
    for i in range(3): ev.append((g("down", 0.3 + i * 0.45), "step", i))
    ev.append((g("down", L("down", "tilt", -0.4)), "wobble", 0))
    ev.append((g("sky", 0.2), "ooh", 0)); ev.append((g("sky", L("sky", "wall", -0.1)), "shimmer", 0))
    ev.append((g("sun", L("sun", "block", -0.3)), "thoom", 0)); ev.append((g("sun", L("sun", "barely", -0.1)), "thoom", 1))
    ev.append((g("ocean", L("ocean", "Water", -0.1)), "slosh", 0)); ev.append((g("ocean", L("ocean", "whirlpool", -0.1)), "swirl", 0))
    for i in range(6): ev.append((g("walk", 0.2 + i * 0.5), "step", i))
    for i in range(8): ev.append((g("walk", L("walk", "Nonstop", -0.2) + i * 0.2), "flip", i))
    ev.append((g("walk", L("walk", "Nonstop", 1.5)), "ding", 1))
    ev.append((g("collapse", L("collapse", "crush", -0.3)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "crush", -0.1) + i * 0.4), "crack", i))
    ev.append((g("collapse", L("collapse", "crush", 1.0)), "settle", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", gal_t()), "whoosh", 1))
    ev.append((g("twist", L("twist", "arms", -0.4)), "sparkle", 1))
    ev.append((g("kicker", 0.2), "whoosh", 2)); ev.append((g("kicker", dino_t()), "crackegg", 0))
    ev.append((g("kicker", dino_t() + 0.3), "rawr", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    ev.append((g("outro", 1.2), "ding", 2))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
