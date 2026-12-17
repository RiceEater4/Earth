# "What if Earth had two moons" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), m_lit=(194, 195, 199), m_mar=(131, 131, 150), m_hi=(226, 226, 232),
                 m_night=(42, 41, 70), nsky=(22, 30, 70), nsky2=(44, 62, 120), dsky=(74, 143, 216),
                 dsky2=(126, 196, 240), house=(220, 120, 80), roof=(150, 50, 60), wood=(110, 70, 45),
                 warm=(110, 40, 30), deep=(28, 86, 186), foam=(170, 225, 255), sand=(230, 200, 120), dust=(170, 160, 150)).items():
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


def line(img, x0, y0, x1, y1, col, dash=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        if dash and (i // dash) % 2: continue
        q = i / max(1, n); dot(img, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, col)


def ellipse_dots(img, cx, cy, rx, ry, col, n=90, t=0.0):
    for i in range(n):
        if i % 2: continue
        a = i / n * 6.283 + t; dot(img, cx + rx * math.cos(a), cy + ry * math.sin(a), col)


# ---------------- the moon, snowflake-video style ----------------
_r = np.random.default_rng(5)
MH, MW = 64, 128
_my, _mx = np.mgrid[0:MH, 0:MW]
MARIA = np.zeros((MH, MW), bool)
for _ in range(16):    # dark seas, mostly on the near side (lon around 0.5)
    cx_ = (0.5 + (_r.random() - 0.5) * 0.45) * MW; cy_ = (0.3 + _r.random() * 0.4) * MH; rr = 3 + _r.random() * 6
    MARIA |= ((_mx - cx_) ** 2 + ((_my - cy_) * 1.6) ** 2) < rr * rr
CRAT = np.zeros((MH, MW), bool)
for _ in range(40):
    cx_ = _r.random() * MW; cy_ = (0.15 + _r.random() * 0.7) * MH; rr = 1 + _r.random() * 1.6
    CRAT |= ((_mx - cx_) ** 2 + ((_my - cy_) * 1.6) ** 2) < rr * rr
HIGHL = np.zeros((MH, MW), bool)
for _ in range(30):    # far-side highlands (lon around 0 / 1)
    cx_ = ((_r.random() - 0.5) * 0.4 % 1.0) * MW; cy_ = (0.2 + _r.random() * 0.6) * MH; rr = 2 + _r.random() * 4
    for sx_ in (0, MW, -MW):
        HIGHL |= ((_mx - cx_ - sx_) ** 2 + ((_my - cy_) * 1.6) ** 2) < rr * rr


def moon(img, cx, cy, r, rot=0.0, light=(-0.95, 0.05, 0.3), high=0.0, sx=1.0, sy=1.0, near=True, col=None):
    """Grey moon: flat light grey, darker seas + craters, checker terminator, dark night side.
    rot turns it (0 = near side facing us). high: 0..1 far-side highlands. sx/sy squash."""
    if r < 0.6: dot(img, cx, cy, "m_lit"); return np.zeros((H, W), bool)
    nx = (XX - cx) / (r * sx); ny = -(YY - cy) / (r * sy); d2 = nx * nx + ny * ny
    m = d2 <= 1
    if not m.any(): return m
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lat = np.arcsin(np.clip(ny, -1, 1)); lon = (np.arctan2(nx, nz) / (2 * math.pi) + 0.5 + rot) % 1.0
    iu = (lon * MW).astype(int) % MW; iv = np.clip(((0.5 - lat / math.pi) * MH).astype(int), 0, MH - 1)
    Lv = np.array(light, float); Lv /= np.linalg.norm(Lv)
    lam = nx * Lv[0] + ny * Lv[1] + nz * Lv[2]
    day = np.tile(P["m_lit"], (H, W, 1))
    if near: day[MARIA[iv, iu]] = P["m_mar"]
    day[CRAT[iv, iu]] = P["m_mar"]
    if high > 0:
        hm = HIGHL[iv, iu] & (BAY < high + 0.01)
        day[hm] = P["m_hi"]; day[hm & (np.roll(HIGHL, -1, 0)[iv, iu] == 0)] = P["m_mar"]
    lit = (lam > 0.12) | ((lam > -0.06) & _CHK)
    col_ = np.where(lit[..., None], day, P["m_night"])
    img[m] = col_[m]
    return m


def earth(img, cx, cy, r, t, rot_speed=0.08):
    return simple_earth(img, cx, cy, r, rot=t * rot_speed)


def orbit_pos(cx, cy, R, a, tilt=0.28):
    return cx + R * math.cos(a), cy + R * tilt * math.sin(a), math.sin(a) >= 0   # True = in front


def earth_with_moons(img, cx, cy, er, t, moons_):
    """moons_: list of (R, angle, radius). Draws back moons, Earth, front moons."""
    pos = [(orbit_pos(cx, cy, R, a) + (mr,)) for R, a, mr in moons_]
    for x, y, front, mr in pos:
        if not front: moon(img, x, y, mr)
    earth(img, cx, cy, er, t)
    for x, y, front, mr in pos:
        if front: moon(img, x, y, mr)


def debris(img, cx, cy, k, n=40, seed=3, cols=("m_lit", "white", "m_mar")):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.random() * 6.283; sp = 20 + r.random() * 70
        dot(img, cx + math.cos(a) * sp * k, cy + math.sin(a) * sp * k + 20 * k * k, cols[i % len(cols)])


def night_bg(img, glow=0.0):
    put(img, np.ones((H, W), bool), "nsky")
    dither(img, YY > 40 + (1 - glow) * 140, 0.35 + 0.4 * glow, "nsky2")
    if glow > 0: dither(img, np.ones((H, W), bool), glow * 0.45, "nsky2")


def ground(img, top=172):
    simple_ground(img, 0, W, top, H - top)


# ---------------- scenes ----------------
def hook_t(): return L("hook", "2", -0.05)


def mo_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    ms = [(64, t * 0.9 + 1.0, 7)]
    if t >= th:
        k = t - th; s = 6 * (1 + 0.5 * math.exp(-k * 7) * math.cos(k * 25)) * min(1, k * 8 + 0.2)
        ms.append((52, t * 1.2 + 4.0, s))
    earth_with_moons(img, cx, cy, 30, t, ms)
    if t >= th:
        k = t - th
        if k < 0.9:
            x, y, _ = orbit_pos(cx, cy, 52, t * 1.2 + 4.0); debris(img, x, y, k)
        if k < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "HAD", W / 2, 36, "white", 12)
        ptext(pil, "2 MOONS?" if t >= th else "1 MOON?", W / 2, 54, "yellow", 20)
    return img, ov, (4 if 0 < t - th < 0.5 else 0)


def sky_moons(img, t, la, lb, ya=74, yb=60):
    moon(img, 52, ya + math.sin(t * 0.8), 13, light=la)
    moon(img, 128, yb + math.sin(t * 0.7 + 1), 9, light=lb)


def _phase(a): return (math.sin(a), 0.1, math.cos(a))


def two_t(): return L("sky", "2", -0.05)


def mo_sky(t, d):
    img = canvas(); night_bg(img); stars(img, t, 0.9, ymax=170)
    a1 = 2.2 - t * 0.12; a2 = -1.6 + t * 0.1
    if t < two_t():
        moon(img, 52, 74 + math.sin(t * 0.8), 13, light=_phase(a1))
    else:
        k = ease((t - two_t()) / 0.5)
        moon(img, 52, 74 + math.sin(t * 0.8), 13, light=_phase(a1))
        moon(img, 128, 60 + 40 * (1 - k) + math.sin(t * 0.7 + 1), 9, light=_phase(a2))
    ground(img)
    dude(img, 84, 172, t, walk=False)
    dot(img, 84, 162, "s_skin")   # looking up
    def ov(pil):
        chip(pil, "TWO MOONS")
        counter(pil, "MOONS IN SKY", "2" if t >= two_t() else "1")
    return img, ov, 0


def full_k(t): return ease((t - 0.2) / max(0.5, L("bright", "full", 0.2) - 0.2))


def mo_bright(t, d):
    k = full_k(t); g = ease((t - L("bright", "midnight", -0.2)) / 1.2)
    img = canvas(); night_bg(img, g); stars(img, t, 0.9 * (1 - g * 0.6), ymax=170)
    a1 = 2.2 * (1 - k); a2 = -1.6 * (1 - k)
    moon(img, 52, 74 + math.sin(t * 0.8), 13, light=_phase(a1))
    moon(img, 128, 60 + math.sin(t * 0.7 + 1), 9, light=_phase(a2))
    ground(img)
    if g > 0.05:     # two shadows on the grass
        for x0, dx in ((85, 1), (83, -1)):
            for i in range(int(10 * g)):
                dot(img, x0 + dx * i, 172, "s_nland"); dot(img, x0 + dx * i, 173, "s_nland")
    # owl on a post
    rect(img, 140, 150, 142, 172, "wood"); rect(img, 137, 141, 145, 150, "wood")
    if int(t * 2.5) % 5: dot(img, 139, 144, "yellow"); dot(img, 143, 144, "yellow")
    dude(img, 84, 172, t, walk=False); dot(img, 84, 162, "s_skin")
    def ov(pil):
        chip(pil, "DOUBLE MOONLIGHT")
        counter(pil, "MOONLIGHT", f"{1 + max(k, g) :.1f}X")
    return img, ov, 0


def mo_tides(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, er = 90, 120, 30
    k2 = ease((t - L("tides", "2", -0.2)) / 1.0)
    a1 = math.pi; a2 = -0.6 + t * 0.35
    wob = 1 + 0.15 * math.sin(t * 5) * k2
    for a, amp in ((a1, 12 * wob), (a2, 12 * k2 * wob)):
        if amp < 0.5: continue
        ca, sa = math.cos(a), math.sin(a)
        u = (XX - cx) * ca + (YY - cy) * sa; v = -(XX - cx) * sa + (YY - cy) * ca
        m = (u / (er + amp)) ** 2 + (v / (er + 1)) ** 2 <= 1
        put(img, m, "s_ocean"); put(img, m & _CHK, "sky")
    earth(img, cx, cy, er, t, 0.03)
    moon(img, cx + 64 * math.cos(a1), cy + 64 * math.sin(a1), 9)
    if k2 > 0: moon(img, cx + 64 * math.cos(a2), cy + 64 * math.sin(a2), 9 * k2)
    def ov(pil):
        chip(pil, "WILD TIDES")
        counter(pil, "TIDE PULL", f"{1 + k2:.1f}X")
    return img, ov, 0


def align_t(): return L("super", "line", -0.2)
def flood_t(): return L("super", "Super", -0.1)


def house(img, x, base):
    rect(img, x, base - 16, x + 22, base, "house")
    for i in range(9): rect(img, x - 2 + i, base - 16 - i, x + 24 - i, base - 15 - i, "roof")
    rect(img, x + 8, base - 9, x + 13, base, "wood"); rect(img, x + 15, base - 12, x + 19, base - 8, "sky")


def mo_super(t, d):
    ft = flood_t()
    if t < ft:
        img = canvas(); stars(img, t, 0.8)
        k = ease((t - 0.1) / max(0.4, align_t() + 0.4 - 0.1))
        cx, cy = 118, 120
        a1 = math.pi + (1 - k) * 0.9; a2 = math.pi - (1 - k) * 1.1
        earth(img, cx, cy, 24, t, 0.03)
        p1 = (cx + 50 * math.cos(a1), cy + 50 * math.sin(a1)); p2 = (cx + 84 * math.cos(a2), cy + 84 * math.sin(a2))
        if k > 0.97 and int(t * 6) % 2: line(img, 2, cy, cx - 24, cy, "yellow", dash=3)
        moon(img, *p1, 8); moon(img, *p2, 8)
        def ov(pil):
            chip(pil, "LINE UP")
    else:
        q = t - ft; img = canvas("dsky"); dither(img, YY > 90, 0.5, "dsky2")
        sea = 176 - 26 * ease(q / 2.2)
        rect(img, 96, 160, W, H, "s_dirt"); rect(img, 96, 160, W, 163, "s_land")
        for x in range(0, 96): rect(img, x, int(184 - x * 0.25), x + 1, H, "sand")
        house(img, 140, 160)
        wave = (YY > sea + np.sin(XX * 0.3 + t * 6) * 1.5)
        put(img, wave, "deep"); put(img, wave & (YY < sea + 2), "foam")
        # dude runs to the roof
        jx = 150; run = min(1, q / 1.2)
        x = 60 + (jx - 60) * run
        y = 160 if run < 1 else 160 - 17 * ease(min(1, (q - 1.2) / 0.3))
        if run < 1 and x < 96: y = min(sea, 172)
        dude(img, x, y, t * 2, walk=run < 1)
        def ov(pil):
            chip(pil, "SUPER TIDE", bg="red")
            counter(pil, "SEA LEVEL", "RISING" if int(t * 3) % 2 else "", col="sky")
    return img, ov, (2 if 0 < t - ft < 1.5 else 0)


def ecl_times(): return L("eclipse", "One", -0.3), L("eclipse", "then", -0.2)


def mo_eclipse(t, d):
    e1, e2 = ecl_times()
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    sx, sy = 90, 92
    sun(img, sx, sy, 13, t)
    cover = 0.0
    for i, e in enumerate((e1, e2)):
        q = (t - e) / 1.6
        if -0.1 < q < 1.1:
            x = -20 + 220 * q; moon(img, x, sy + (i * 2 - 1), 13, light=(0, 0, -1))
            cover = max(cover, max(0, 1 - abs(x - sx) / 26))
    ground(img)
    dude(img, 70, 172, t, walk=False); dot(img, 70, 162, "s_skin")
    if cover > 0:
        img[:] = img * (1 - 0.65 * cover)
        dither(img, np.ones((H, W), bool), cover * 0.5, "nsky")
    n = (t > e1 + 0.8) + (t > e2 + 0.8)
    def ov(pil):
        chip(pil, "DOUBLE ECLIPSE")
        counter(pil, "ECLIPSES TODAY", str(int(n)))
    return img, ov, 0


def mo_danger(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy = 90, 118
    k = ease((t - L("danger", "pull", -0.2)) / max(1, d - 1.6))
    r1 = 34 + 10 * k * math.sin(t * 4); r2 = 62 - 14 * k * (1 + math.sin(t * 3.3))
    ellipse_dots(img, cx, cy, r1, r1, "lav", 70, t * 0.3); ellipse_dots(img, cx, cy, r2, r2, "lav", 110, -t * 0.2)
    earth(img, cx, cy, 15, t)
    a1 = t * 1.6; a2 = t * 0.9 + 2
    moon(img, cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), 6)
    moon(img, cx + r2 * math.cos(a2), cy + r2 * math.sin(a2), 6)
    gap = max(0, abs(r2 - r1) / 28)
    def ov(pil):
        chip(pil, "WARNING!" if int(t * 3) % 2 and k > 0.3 else "UNSTABLE", bg="red")
        counter(pil, "ORBIT GAP", f"{int(100000 * min(1, gap)):,} KM", col="red" if gap < 0.4 else "yellow")
    return img, ov, (1 if k > 0.7 and int(t * 10) % 3 == 0 else 0)


def hit_t(): return L("crash", "collide", 0.1)


def mo_crash(t, d):
    img = canvas(); stars(img, t, 0.8)
    ht = hit_t(); cx, cy = 80, 122
    q = (t - ht)
    if q < 0:
        x2 = 150 - 30 * ease(t / ht); moon(img, cx, cy, 34); moon(img, x2, cy - 6, 12)
    else:
        k = ease(q / 2.0)
        moon(img, cx, cy, 34, high=k * 0.0)
        # small moon flattens and smears onto the right side
        sxq = max(0.15, 1 - k * 0.85); syq = 1 + k * 1.2
        moon(img, cx + 34 + 12 * sxq - 6 * k, cy - 6, 12, sx=sxq, sy=syq)
        if q < 1.6: debris(img, cx + 40, cy - 6, q * 0.7, 50, 9, ("dust", "m_lit", "white"))
    def ov(pil):
        chip(pil, "MOON CRASH")
        counter(pil, "IMPACT SPEED", "2.4 KM/S")
    return img, ov, (3 if 0 < q < 0.6 else 0)


def tw_t(): return L("twist", "Scientists", -0.2)


def mo_twist(t, d):
    t1 = tw_t()
    img = canvas("warm" if t >= t1 else "void"); stars(img, t, 0.9)
    if t < t1:
        moon(img, 90, 125, 34, high=0)
        img[:] = img[..., [2, 0, 1]]
    else:
        cx, cy = 90, 122; a = (t - t1) * 0.5
        ellipse_dots(img, cx, cy, 66, 18, "orange", 120, 0)
        ms = [(66, a, 9), (66, a - 1.05, 4)]     # small moon trails 60 degrees behind on the same orbit
        earth_with_moons(img, cx, cy, 26, t, ms)
        img[:] = img * 0.85 + P["orange"] * 0.15
    if int(t * 30) % 11 == 0 and t >= t1:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < t1: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "4.4 BILLION YEARS AGO", bg="purple")
            k = ease((t - L("twist", "third", -0.3)) / 1.2)
            if k > 0: counter(pil, "2ND MOON SIZE", f"{int(1200 * k):,} KM", col="orange")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def far_t(): return L("farside", "far", -0.2)
def split_t(): return L("farside", "covered", -0.3)


def mo_farside(t, d):
    img = canvas(); stars(img, t, 0.8)
    st = split_t()
    if t < st:
        k = ease(t / max(0.5, far_t() + 0.6)); hk = ease((t - far_t()) / 1.2)
        moon(img, 90, 120, 46, rot=0.5 * k, light=(-0.6, 0.2, 0.75), high=hk, near=True)
        lab = "THE FAR SIDE"
    else:
        moon(img, 46, 122, 34, rot=0.0, light=(-0.5, 0.2, 0.8), high=0)
        moon(img, 134, 122, 34, rot=0.5, light=(-0.5, 0.2, 0.8), high=1)
        lab = "NEAR VS FAR"
    def ov(pil):
        chip(pil, lab)
        if t >= st: ptext(pil, "NEAR", 46, 164, "white", 8); ptext(pil, "FAR", 134, 164, "white", 8)
    return img, ov, (2 if 0 < t - far_t() < 0.3 else 0)


def bye_t(): return L("kicker", "go.", -0.2)


def mini_pos(tt, cx, cy):
    a = tt * 2.2; r = 46 + 8 * math.sin(tt * 3.1)
    return cx + r * math.cos(a), cy + r * 0.55 * math.sin(a)


def mo_kicker(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy = 90, 124
    moon(img, 20, 70, 6)
    earth(img, cx, cy, 24, t)
    t0 = L("kicker", "caught", -0.2); bt = bye_t()
    if t > t0:
        te = min(t, bt) - t0
        for i in range(36):
            tt = te - i * 0.05
            if tt < 0: break
            if i % 2 == 0: dot(img, *mini_pos(tt, cx, cy), "yellow" if i < 14 else "orange")
        x, y = mini_pos(te, cx, cy)
        if t > bt: q = t - bt; x += 60 * q * q + 30 * q; y -= 40 * q * q
        moon(img, x, y, 3.2)
        days = int(57 * min(1, (min(t, bt) - t0) / max(0.5, bt - t0)))
    else: days = 0; x = y = 0
    def ov(pil):
        chip(pil, "MINI MOON")
        ptext(pil, "2024 PT5", W / 2, 50, "lgray", 8)
        if t > bt and int(t * 4) % 2: ptext(pil, "BYE!", min(150, x), max(40, y - 14), "white", 8)
        counter(pil, "DAYS", str(days))
    return img, ov, 0


def mo_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    earth_with_moons(img, 90, 140 + 2 * math.sin(t * 1.3), 30, t, [(64, t * 0.9 + 1, 7), (52, t * 1.2 + 4, 6)])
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


SCENES = {k: _tagged(v) for k, v in dict(hook=mo_hook, sky=mo_sky, bright=mo_bright, tides=mo_tides, super=mo_super,
          eclipse=mo_eclipse, danger=mo_danger, crash=mo_crash, twist=mo_twist, farside=mo_farside,
          kicker=mo_kicker, outro=mo_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 1.2), "riser", 0)); ev.append((g("hook", hook_t()), "pop", 0))
    ev.append((g("hook", hook_t() + 0.05), "sparkle", 0))
    ev.append((g("sky", 0.2), "crickets", 0)); ev.append((g("sky", two_t()), "pop", 1))
    ev.append((g("bright", L("bright", "full", 0.1)), "ding", 0)); ev.append((g("bright", L("bright", "midnight", -0.2)), "shimmer", 0))
    ev.append((g("tides", 0.2), "whoosh", 0)); ev.append((g("tides", L("tides", "2", -0.2)), "slosh", 0))
    ev.append((g("tides", L("tides", "bigger", -0.1)), "slosh", 1))
    ev.append((g("super", align_t() + 0.4), "beep", 0)); ev.append((g("super", flood_t()), "splash", 0))
    ev.append((g("super", flood_t() + 0.1), "rumble", 0)); ev.append((g("super", flood_t() + 1.5), "boing", 0))
    e1, e2 = ecl_times()
    ev.append((g("eclipse", e1 + 0.7), "thoom", 0)); ev.append((g("eclipse", e2 + 0.7), "thoom", 1))
    for i in range(4): ev.append((g("danger", L("danger", "pull", -0.2) + 0.6 + i * 0.9), "alarm", i))
    ev.append((g("danger", L("danger", "cross", -0.8)), "riserlow", 0))
    ev.append((g("crash", hit_t()), "crunch", 0)); ev.append((g("crash", hit_t() + 0.05), "rumble", 1))
    ev.append((g("crash", L("crash", "splat", -0.05)), "splat", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", tw_t()), "rewind", 0))
    ev.append((g("farside", far_t()), "crunch", 1)); ev.append((g("farside", split_t()), "settle", 0))
    ev.append((g("kicker", L("kicker", "caught", -0.2)), "boing", 1))
    for i in range(3): ev.append((g("kicker", L("kicker", "mini", 0) + i * 0.35), "blip", i))
    ev.append((g("kicker", bye_t()), "swishaway", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    ev.append((g("outro", 1.2), "ding", 1))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
