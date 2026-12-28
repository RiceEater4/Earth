# "What if Earth was a star" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), lace=(240, 240, 235), leather=(140, 80, 45), haum=(225, 225, 230), haum2=(170, 170, 185), sglow=(255, 240, 150), nova=(255, 140, 220), blood=(200, 30, 40), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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




def star_mask(cx, cy, R, rot=0.0, inner=0.45, k=1.0):
    dx = XX - cx; dy = YY - cy; th = np.arctan2(dy, dx) - rot + math.pi / 2
    f = np.abs(((th / (2 * math.pi / 5)) % 1.0) - 0.5) * 2        # 1 at a point, 0 between
    rin = R * (1 - k * (1 - inner)); rr = rin + (R - rin) * f ** 1.6
    d = np.hypot(dx, dy)
    return d <= rr, d / np.maximum(rr, 1), f, d


def star_earth(img, cx, cy, R, rot=0.0, spin=0.0, seas_k=0.0, k=1.0, light=(-0.5, -0.4, 0.75), night=False):
    m, q, f, d = star_mask(cx, cy, R, rot, k=k)
    if not m.any(): return m
    nx = (XX - cx) / R; ny = (YY - cy) / R
    nz = np.sqrt(np.clip(1 - q ** 2 * 0.85, 0, 1))
    lam = np.full((H, W), -1.0) if night else nx * light[0] + ny * light[1] + nz * light[2]
    u = (nx * 0.3 + 0.5 + spin) % 1.0; v = np.clip(0.5 + ny * 0.4, 0, 1)
    seas = None
    if seas_k > 0:
        iu = (u * LMW).astype(int) % LMW; iv = np.clip((v * LMH).astype(int), 0, LMH - 1)
        orig = ~LANDMAP[iv, iu]
        seas = (orig & (BAY > seas_k) & (d < R * 0.5)) | (d < R * (0.12 + 0.2 * seas_k))
    simple_surface(img, m, u, v, lam, seas=seas, ice=(d > R * 0.82) & (f > 0.6) & (k > 0.5))
    if seas_k > 0:
        arm = m & (d > R * 0.45) & (d <= R * 0.82) & (BAY < seas_k)
        lit = lam > 0.12; img[arm & lit] = P["rock"]; img[arm & ~lit] = P["rock2"]
    return m


def twinkle(img, x, y, s, col="white"):
    for i in range(-s, s + 1): dot(img, x + i, y, col); dot(img, x, y + i, col)


# ---------------- scenes ----------------
def str_t(): return L("hook", "star?", -0.1)


def st_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    ts = str_t(); k = ease((t - ts) / 0.35)
    if t < ts: simple_earth(img, 90, 140, 32, rot=t * 0.08)
    else: star_earth(img, 90, 140, 32 + 26 * k, rot=t * 0.1, spin=t * 0.05, k=k)
    if 0 < t - ts < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 18, "white", 8)
        ptext(pil, "STAR?", W / 2, 34, "yellow", 16)
    return img, ov, (2 if 0 < t - ts < 0.3 else 0)


def st_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "pull", -0.1)) / 1.0)
    star_earth(img, 90, 130, 40 + 22 * k, rot=t * 0.12, spin=t * 0.05, k=k)
    n = 0 if t < L("shape", "five", -0.1) else min(5, int((t - L("shape", "five", -0.1)) / 0.12) + 1)
    def ov(pil):
        chip(pil, "STAR PLANET")
        if n: counter(pil, "POINTS", str(n), y=242)
    return img, ov, 0


def st_points(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("points", "thousands", -0.2)) / 1.4)
    cx, cy = 90, 270
    haze = disc_mask(cx, cy, 100); dither(img, haze, 0.4, "haze")
    star_earth(img, cx, cy, 90 + 80 * k, rot=0.0, spin=0.1, k=1.0)
    ay = cy - 100
    if t > L("points", "air", -0.4): line(img, 0, ay, 180, ay, "haze", dash=3)
    def ov(pil):
        chip(pil, "SPIKY")
        if t > L("points", "air", -0.4): ptext(pil, "AIR ENDS", 138, ay - 10, "haze", 8)
        if t > L("points", "space.", -0.3): ptext(pil, "SPACE!", 140, 110, "white", 8)
        if k > 0: counter(pil, "EACH POINT", "1000S OF KM", y=58, col="orange", size=12)
    return img, ov, 0


def st_gravity(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("gravity", "walking", -0.2)) / max(1, d - L("gravity", "walking", -0.2) - 0.3))
    gy = 196 - np.maximum(0, XX - 20) ** 2 * 0.0078
    air = YY > gy - 26 - 0 * XX
    dither(img, air & (YY < gy), 0.5, "haze"); dither(img, air & (YY < gy - 16), 0.4, "navy")
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2")
    put(img, grd & (YY < 140), "rock"); dither(img, grd & (YY < 140) & (YY > gy + 3), 0.3, "rock2"); put(img, grd & (YY < 80), "s_ice")
    dx = 14 + 100 * k; dy = 196 - max(0, dx - 20) ** 2 * 0.0078
    dude(img, dx, dy, t, walk=True, lean=1)
    def ov(pil):
        chip(pil, "UPHILL ALL THE WAY")
        if t > L("gravity", "steepest", -0.3): ptext(pil, "AIR ENDS", 40, 150, "haze", 8); ptext(pil, "SPACE!", 60, 70, "white", 8)
        counter(pil, "SLOPE", "STEEPEST EVER", y=242, col="orange", size=12)
    return img, ov, 0




def st_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "rush", -0.2)) / 1.6)
    star_earth(img, 90, 130, 64, rot=t * 0.05, spin=0.05, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "ONE BIG SEA", bg="navy")
        if t > L("oceans", "dry", -0.2): counter(pil, "ARMS", "5 DRY ARMS", y=242, col="sand2" if "sand2" in C else "orange", size=12)
    return img, ov, 0


def st_valleys(t, d):
    img = canvas("void"); stars(img, t, 1.0)
    vx, vy = 90, 175
    wall = (YY > vy - (np.abs(XX - vx) - 20) * 1.5) & (np.abs(XX - vx) > 20)
    put(img, wall, "rock"); dither(img, wall & (BAY < 0.25), 0.3, "rock2")
    edge = wall & ~np.roll(wall, 2, axis=0); put(img, edge, "s_land")
    put(img, (YY >= vy) & (np.abs(XX - vx) <= 21), "s_land"); put(img, (YY > vy + 3) & (np.abs(XX - vx) <= 21), "rock2")
    k = ease((t - L("valleys", "walls", -0.2)) / 0.8)
    dude(img, vx - 6, vy, t)
    if k > 0:
        ex = vx + 10; hh = int(8 * k)
        for i in range(hh): rect(img, ex - (hh - i) // 2, vy - i - 1, ex + (hh - i) // 2 + 1, vy - i, "lgray" if i < hh - 2 else "white")
    def ov(pil):
        chip(pil, "MEGA VALLEYS")
        if k > 0.5: ptext(pil, "EVEREST", vx + 10, vy - 22, "lgray", 8); counter(pil, "WALLS", "WAY TALLER", y=242, col="orange")
    return img, ov, 0


def st_glow(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("glow", "shine,", -0.3)) / 0.8)
    s = 1 - 0.7 * ease((t - L("glow", "away,", -0.2)) / 1.0)
    R = 60 * s
    star_earth(img, 90, 125, R, rot=t * 0.05, spin=0.05)
    if k > 0:
        m, q, f, dd = star_mask(90, 125, R, t * 0.05)
        dither(img, m, 0.5 * k, "sglow")
        for i in range(5):
            a = t * 0.05 + i * 2 * math.pi / 5 - math.pi / 2
            if (int(t * 6) + i) % 2: twinkle(img, 90 + (R + 4) * math.cos(a), 125 + (R + 4) * math.sin(a), 2 + int(2 * k))
    sun(img, 18, 60, 7, t)
    def ov(pil):
        chip(pil, "TWINKLE TWINKLE")
    return img, ov, 0


def st_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("collapse", "pull", -0.25); k = ease((t - t0) / 1.2)
    if k < 0.9: star_earth(img, 90, 128, 62 - 26 * k, rot=t * 0.05, spin=t * 0.05, k=1 - k)
    else: simple_earth(img, 90, 128, 36, rot=t * 0.08)
    def ov(pil):
        chip(pil, "TOO SPIKY", bg="red")
        counter(pil, "SHAPE", "STAR" if k < 0.9 else "BALL", col="red" if k < 0.9 else "green")
    return img, ov, (2 if 0.05 < k < 0.9 else 0)


def st_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tm = L("twist", "made", -0.2); ta = L("twist", "atoms", -0.3)
    if t < tm:
        star_earth(img, 90, 128, 56, rot=t * 0.1); img[:] = img[..., [2, 0, 1]]
    else:
        nk = ease((t - tm) / 0.6)
        r = 10 + 26 * nk
        put(img, disc_mask(46, 96, r), "nova"); put(img, disc_mask(46, 96, r * 0.6), "sglow"); put(img, disc_mask(46, 96, r * 0.3), "white")
        dither(img, disc_mask(46, 96, r * 1.4), 0.25, "nova")
        simple_earth(img, 120, 160, 26, rot=t * 0.06)
        if t > ta:
            r2 = np.random.default_rng(4)
            for i in range(40):
                q = ((t - ta) * 0.7 + i / 40) % 1
                x = 46 + (120 - 46) * q + r2.integers(-12, 13) * (1 - q); y = 96 + (160 - 96) * q + r2.integers(-12, 13) * (1 - q)
                dot(img, x, y, ["sglow", "orange", "pink", "white"][i % 4])
    if int(t * 30) % 11 == 0 and t > 0.68:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < tm: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "MADE IN STARS", bg="purple")
            if t > ta: counter(pil, "EARTH'S ATOMS", "FROM STARS", y=244, col="sglow")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def st_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - L("kicker", "iron", -0.2)) / 0.6)
    cx, cy = 90, 118
    # big blood drop
    m = disc_mask(cx, cy + 8, 22 * k + 0.1) | (poly_mask([(cx, cy - 28 * k), (cx - 19 * k, cy + 4), (cx + 19 * k, cy + 4)]) if k > 0.05 else np.zeros((H, W), bool))
    put(img, m, "blood"); put(img, m & disc_mask(cx - 8, cy + 2, 5), "pink")
    ty = L("kicker", "you're", -0.2)
    if t > ty:
        dude(img, 150, 170, t)
        for i in range(4):
            a = t * 2 + i * 1.57
            if (int(t * 6) + i) % 2: twinkle(img, 150 + 10 * math.cos(a), 160 + 8 * math.sin(a), 1, "sglow")
    def ov(pil):
        chip(pil, "STAR STUFF")
        if k > 0.5: ptext(pil, "FE", cx, cy - 2, "white", 16)
        if t > L("kicker", "exploding", -0.2): counter(pil, "THE IRON IN YOU", "FROM STARS", y=242, col="sglow")
    return img, ov, 0


def st_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    star_earth(img, 90, 145, 58, rot=t * 0.2, spin=t * 0.05)
    for i in range(5):
        a = t * 0.2 + i * 2 * math.pi / 5 - math.pi / 2
        if (int(t * 5) + i) % 2: twinkle(img, 90 + 62 * math.cos(a), 145 + 62 * math.sin(a), 2)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=st_hook, shape=st_shape, points=st_points, gravity=st_gravity, oceans=st_oceans,
          valleys=st_valleys, glow=st_glow, collapse=st_collapse, twist=st_twist, kicker=st_kicker, outro=st_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", str_t() - 0.8), "riser", 0)); ev.append((g("hook", str_t()), "hit", 0)); ev.append((g("hook", str_t() + 0.2), "sparkle", 0))
    for i in range(5): ev.append((g("shape", L("shape", "five", -0.1) + i * 0.12), "pop", i))
    ev.append((g("points", L("points", "thousands", -0.2)), "riser", 1)); ev.append((g("points", L("points", "space.", -0.3)), "whoosh", 0))
    for i in range(9): ev.append((g("gravity", L("gravity", "walking", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("gravity", L("gravity", "steepest", -0.3)), "wind", 0))
    ev.append((g("oceans", L("oceans", "rush", -0.2)), "drain", 0))
    ev.append((g("valleys", L("valleys", "deep", -0.2)), "thoom", 0)); ev.append((g("valleys", L("valleys", "walls", -0.2)), "ding", 0))
    ev.append((g("glow", L("glow", "shine,", -0.3)), "shimmer", 0)); ev.append((g("glow", L("glow", "star.", -0.1)), "sparkle", 1))
    ev.append((g("collapse", L("collapse", "pull", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "pull", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "made", -0.2)), "boom", 0))
    for i in range(6): ev.append((g("twist", L("twist", "atoms", -0.3) + i * 0.2), "sparkle", i))
    ev.append((g("kicker", L("kicker", "iron", -0.2)), "pop", 3)); ev.append((g("kicker", L("kicker", "you're", -0.2)), "chime", 1))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
