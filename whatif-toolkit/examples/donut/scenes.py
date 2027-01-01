# "What if Earth was a donut" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), lace=(240, 240, 235), leather=(140, 80, 45), haum=(225, 225, 230), haum2=(170, 170, 185), sglow=(255, 240, 150), nova=(255, 140, 220), blood=(200, 30, 40), metal=(170, 175, 185), metal2=(120, 125, 140), bed=(90, 110, 200), bed2=(230, 230, 240), phone=(40, 40, 50), trunk=(110, 70, 45), glass=(20, 22, 30), lens=(60, 70, 110), lava=(255, 120, 30), lava2=(200, 50, 20), dough=(225, 170, 100), sprk=(255, 110, 180), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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






def scale(img, x, y, frac, col="yellow"):
    rect(img, x - 7, y - 3, x + 8, y, "lgray"); rect(img, x - 6, y, x + 7, y + 6, "dgray")
    a = -math.pi * 0.8 + frac * math.pi * 0.6
    line(img, x, y + 3, x + 4 * math.cos(a), y + 3 + 4 * math.sin(a), col)




def torus(img, cx, cy, R, r, sy=0.55, spin=0.0, light=(-0.6, -0.5, 0.6), sun_dir=None, molten=0.0, sprinkles=False):
    # side (thickness) first
    X = XX - cx
    for j in range(int(r * (1 - sy)), 0, -1):
        Y = (YY - cy - j) / sy; d = np.hypot(X, Y)
        put(img, (np.abs(d - R) < r) & (Y > 0), "s_night" if not molten else "lava2")
    Y = (YY - cy) / sy; d = np.hypot(X, Y)
    m = np.abs(d - R) < r
    if not m.any(): return m
    nr = np.clip((d - R) / r, -1, 1); ux = X / np.maximum(d, 1); uy = Y / np.maximum(d, 1)
    nz = np.sqrt(1 - nr ** 2)
    lam = nr * (ux * light[0] + uy * light[1]) + nz * light[2]
    if sun_dir is not None:
        sx_, sy_ = sun_dir
        facing = ux * sx_ + uy * sy_
        lam = np.where((nr < 0) & (facing > 0.2), -1.0, lam) if True else lam
    u = (np.arctan2(Y, X) / (2 * math.pi) + spin) % 1.0; v = np.clip(0.5 + nr * 0.42, 0, 1)
    if molten > 0:
        put(img, m, "lava"); dither(img, m & (lam < 0.3), 0.6, "lava2"); dither(img, m & (BAY < 0.08), 0.6, "yellow")
    else:
        simple_surface(img, m, u, v, lam)
    if sprinkles:
        r2 = np.random.default_rng(2)
        for i in range(40):
            a = r2.random() * 6.283; rr = R + (r2.random() * 1.6 - 0.8) * r
            x = cx + rr * math.cos(a); y = cy + rr * math.sin(a) * sy
            dot(img, x, y, ["sprk", "yellow", "white", "s_ocean"][i % 4]); dot(img, x + 1, y, ["sprk", "yellow", "white", "s_ocean"][i % 4])
    return m


def clock(img, cx, cy, r, t, speed=6.0):
    put(img, disc_mask(cx, cy, r + 1), "white"); put(img, disc_mask(cx, cy, r), "navy")
    a = t * speed; line(img, cx, cy, cx + r * 0.8 * math.sin(a), cy - r * 0.8 * math.cos(a), "yellow")
    a2 = t * speed / 12; line(img, cx, cy, cx + r * 0.5 * math.sin(a2), cy - r * 0.5 * math.cos(a2), "white")


# ---------------- scenes ----------------
def dn_t(): return L("hook", "donut?", -0.1)


def dn_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tt = dn_t(); k = ease((t - tt) / 0.35)
    if t < tt: simple_earth(img, 90, 135, 34, rot=t * 0.08)
    else: torus(img, 90, 135, 20 + 32 * k, 18 + 4 * k, sy=0.6, spin=t * 0.05, sprinkles=0.2 < t - tt < 1.2)
    if 0 < t - tt < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 18, "white", 8)
        ptext(pil, "DONUT?", W / 2, 34, "sprk", 16)
    return img, ov, (2 if 0 < t - tt < 0.3 else 0)


def dn_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    sy = 0.5 + 0.2 * math.sin(t * 0.6)
    tp = L("shape", "drop", -0.2)
    if t > tp:
        q = ease((t - tp) / 1.2); simple_earth(img, 90, int(40 + 140 * q), 11, rot=t * 0.1)
    torus(img, 90, 132, 52, 20, sy=sy, spin=t * 0.05)
    if t > tp:
        q = ease((t - tp) / 1.2); y = 40 + 140 * q
        if y < 132 - 10: simple_earth(img, 90, int(y), 11, rot=t * 0.1)
    def ov(pil):
        chip(pil, "RING PLANET")
        if t > L("shape", "hole", -0.2): ptext(pil, "THE HOLE", 90, 60, "yellow", 8)
    return img, ov, 0


def dn_spin(t, d):
    img = canvas(); stars(img, t, 0.9)
    fast = t > L("spin", "fast,", -0.3)
    torus(img, 90, 128, 52, 20, sy=0.55, spin=t * (0.9 if fast else 0.05))
    if fast:
        for i in range(6):
            a = t * 6 + i * 1.05; x = 90 + 80 * math.cos(a); y = 128 + 44 * math.sin(a) * 0.55
            line(img, x, y, x - 6 * math.sin(a), y + 3 * math.cos(a), "lgray")
    if t > L("spin", "day", -0.2): clock(img, 150, 70, 10, t, 14)
    def ov(pil):
        chip(pil, "SUPER SPIN")
        if t > L("spin", "day", -0.2): counter(pil, "ONE DAY", "A FEW HOURS", y=242, col="yellow", size=12)
    return img, ov, 0


def dn_gravity(t, d):
    img = canvas(); stars(img, t, 0.9)
    # cross-section of the ring: two circles
    for cx in (40, 140):
        put(img, disc_mask(cx, 128, 26), "rock"); put(img, disc_mask(cx, 128, 20), "lava2"); put(img, disc_mask(cx, 128, 12), "lava")
        put(img, disc_mask(cx, 128, 26) & ~disc_mask(cx, 128, 24), "s_land")
    dot(img, 90, 128, "white")
    k1 = ease((t - L("gravity", "outer", -0.2)) / 0.5); k2 = ease((t - L("gravity", "inner", -0.2)) / 0.5)
    scale(img, 8, 96, 0.5 + 0.4 * k1, "red"); dude(img, 8, 93, t)
    scale(img, 72, 116, 0.5 - 0.4 * k2, "green"); dude(img, 72, 113, t)
    def ov(pil):
        chip(pil, "WEIGH-IN")
        ptext(pil, "HOLE", 90, 140, "lgray", 8)
        if k1 > 0.3: ptext(pil, "OUTER: HEAVY", 50, 74, "red", 8)
        if k2 > 0.3: ptext(pil, "INNER: LIGHT", 120, 96, "green", 8)
    return img, ov, 0


def dn_arch(t, d):
    img = canvas("dsky"); dither(img, YY > 120, 0.5, "dsky2")
    k = ease((t - L("arch", "look", -0.2)) / 1.0)
    # giant arch = far side of the ring overhead
    ax, ay, ar = 90, 330, 250
    dd = np.hypot(XX - ax, YY - ay)
    band = (np.abs(dd - ar) < 12) & (YY < 180)
    band &= (np.abs(XX - ax) < 20 + 200 * k)
    th = np.arctan2(YY - ay, XX - ax)
    iu = ((th * 3) % 1 * LMW).astype(int) % LMW; iv = np.clip(((dd - ar + 12) / 24 * LMH * 0.3 + LMH * 0.35).astype(int), 0, LMH - 1)
    put(img, band, "s_ocean"); put(img, band & LANDMAP[iv, iu], "s_land")
    put(img, band & (np.abs(dd - ar) > 10), "s_night")
    put(img, YY > 180, "s_land"); dither(img, YY > 186, 0.4, "s_land2")
    dude(img, 90, 180, t)
    line(img, 92, 176, 96, 170, "white") if t > L("arch", "up,", -0.2) else None
    def ov(pil):
        chip(pil, "SKY ARCH")
        if k > 0.6: ptext(pil, "OTHER SIDE", 90, 104, "white", 8); ptext(pil, "OF THE PLANET", 90, 114, "white", 8)
    return img, ov, 0


def dn_shadow(t, d):
    img = canvas(); stars(img, t, 0.9)
    sun(img, 18, 60, 9, t)
    k = ease((t - L("shadow", "block", -0.3)) / 0.6)
    torus(img, 100, 140, 52, 20, sy=0.6, spin=t * 0.05, sun_dir=(-0.8, -0.6) if k > 0.5 else None)
    def ov(pil):
        chip(pil, "SELF SHADOW", bg="navy")
        if t > L("shadow", "extra", -0.2): counter(pil, "INNER RIM", "EXTRA NIGHTS", y=242, col="blue", size=12)
    return img, ov, 0


def dn_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    tw = L("collapse", "wobble,", -0.3); t0 = L("collapse", "fall", -0.3); k = ease((t - t0) / 1.0)
    wob = 0.15 * math.sin((t - tw) * 14) if t > tw else 0
    if k < 0.85:
        torus(img, 90 + 6 * wob * 10, 128, 52 * (1 - 0.8 * k), 20 + 10 * k, sy=0.55 + wob, spin=t * 0.05)
    else: simple_earth(img, 90, 128, 36, rot=t * 0.08)
    def ov(pil):
        chip(pil, "WOBBLE!" if t > tw and k < 0.85 else "NOT STABLE", bg="red")
        counter(pil, "SHAPE", "DONUT" if k < 0.85 else "BALL", col="red" if k < 0.85 else "green")
    return img, ov, (2 if t > tw and k < 0.85 else 0)


def dn_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tc = L("twist", "crash,", -0.5); ts = L("twist", "spinning,", -0.2)
    if t < tc:
        simple_earth(img, 90, 128, 36, rot=t * 0.06); img[:] = img[..., [2, 0, 1]]
    elif t < tc + 0.9:
        q = (t - tc) / 0.9
        simple_earth(img, 90, 128, 30, rot=t * 0.06)
        put(img, disc_mask(170 - 70 * q, 60 + 55 * q, 12), "rock"); put(img, disc_mask(170 - 70 * q, 60 + 55 * q, 12) & _CHK, "rock2")
    elif t < ts:
        q = (t - tc - 0.9); put(img, disc_mask(90, 128, min(70, 30 + 40 * q)), "lava"); dither(img, disc_mask(90, 128, min(70, 30 + 40 * q)), 0.3, "lava2")
    else:
        k = ease((t - ts) / 1.5)
        torus(img, 90, 128, 20 + 36 * k, 26 - 6 * k, sy=0.45, spin=t * 0.4, molten=1.0)
        dither(img, disc_mask(90, 128, 90) & ~disc_mask(90, 128, 70), 0.15, "lava")
    if tc < t < tc + 1.2 and 0.9 < t - tc: img[:] = img * 0.5 + P["white"] * 0.5
    if int(t * 30) % 11 == 0 and t > 0.68:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < L("twist", "Earth", 0): chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "4.5 BILLION YEARS AGO", bg="purple")
            if t > L("twist", "synestia.", -0.3): counter(pil, "IT'S CALLED A", "SYNESTIA", y=244, col="lava")
    return img, ov, (3 if (0 < t - L("twist", "twist.") < 0.3) or (0.9 < t - tc < 1.3) else 0)


def dn_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    torus(img, 90, 128, 56, 20, sy=0.45, spin=t * 0.4, molten=1.0)
    k = ease((t - L("kicker", "Moon", -0.2)) / 1.4)
    r2 = np.random.default_rng(7)
    mx, my = 130, 122
    for i in range(50):
        a = r2.random() * 6.283; rr = 6 + r2.random() * 30
        x = mx + rr * math.cos(a + t) * (1 - k); y = my + rr * math.sin(a + t) * 0.5 * (1 - k)
        dot(img, x, y, "lgray" if i % 2 else "white")
    if k > 0.5: put(img, disc_mask(mx, my, 8 * (k - 0.5) * 2), "lgray"); put(img, disc_mask(mx - 2, my - 2, 2 * k), "white")
    def ov(pil):
        chip(pil, "BABY MOON")
        if k > 0.6: ptext(pil, "MOON", mx, my + 14, "white", 8)
    return img, ov, 0


def dn_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    torus(img, 90, 150, 56, 20, sy=0.55 + 0.1 * math.sin(t), spin=t * 0.08, sprinkles=int(t * 2) % 2 == 0)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=dn_hook, shape=dn_shape, spin=dn_spin, gravity=dn_gravity, arch=dn_arch,
          shadow=dn_shadow, collapse=dn_collapse, twist=dn_twist, kicker=dn_kicker, outro=dn_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", dn_t() - 0.8), "riser", 0)); ev.append((g("hook", dn_t()), "hit", 0)); ev.append((g("hook", dn_t() + 0.25), "sparkle", 0))
    ev.append((g("shape", L("shape", "ring,", -0.2)), "ding", 0)); ev.append((g("shape", L("shape", "drop", -0.2)), "whoosh", 0))
    ev.append((g("spin", L("spin", "fast,", -0.3)), "riser", 1))
    for i in range(6): ev.append((g("spin", L("spin", "day", -0.2) + i * 0.15), "tick", i))
    ev.append((g("gravity", L("gravity", "outer", -0.2)), "blip", 0)); ev.append((g("gravity", L("gravity", "inner", -0.2)), "blip", 4))
    ev.append((g("arch", L("arch", "look", -0.2)), "shimmer", 0)); ev.append((g("arch", L("arch", "arch.", -0.2)), "chime", 1))
    ev.append((g("shadow", L("shadow", "block", -0.3)), "down", 0))
    ev.append((g("collapse", L("collapse", "wobble,", -0.3)), "wobble", 0)); ev.append((g("collapse", L("collapse", "fall", -0.3)), "rumble", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "crash,", 0.4)), "boom", 0))
    ev.append((g("twist", L("twist", "spinning,", -0.2)), "fire", 0)); ev.append((g("twist", L("twist", "synestia.", -0.3)), "ding", 1))
    ev.append((g("kicker", L("kicker", "Moon", -0.2)), "sparkle", 1)); ev.append((g("kicker", L("kicker", "inside", -0.1)), "chime", 1))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
