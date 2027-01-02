# "What if Earth was shaped like a banana" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())


SPAN, THICK, RK = 2.9, 0.19, 0.8


def banana_geom(cx, cy, s, rot=0.0, k=1.0):
    R = s * (RK + 2.0 * (1 - k)); span = SPAN * k + 0.05
    ca, sa = math.cos(rot), math.sin(rot)
    dx, dy = XX - cx, YY - cy
    xr = dx * ca + dy * sa; yr = -dx * sa + dy * ca + R
    rr = np.hypot(xr, yr); ang = np.arctan2(xr, yr)
    q = np.clip((ang + span / 2) / span, 0, 1)
    w = s * THICK * (1.0 + 1.6 * (1 - k)) * np.clip(np.sin(np.pi * q), 0, 1) ** 0.6
    return (np.abs(ang) <= span / 2) & (np.abs(rr - R) <= w), rr, R, w


def banana_mask(cx, cy, s, rot=0.0, k=1.0):
    if k <= 0.02: return disc_mask(cx, cy, s * 0.55)
    return banana_geom(cx, cy, s, rot, k)[0]


def banana_tip(cx, cy, s, rot, side, k=1.0):
    R = s * (RK + 2.0 * (1 - k)); span = SPAN * k + 0.05
    a = side * span / 2
    x, y = R * math.sin(a), R * math.cos(a) - R
    ca, sa = math.cos(rot), math.sin(rot)
    return cx + x * ca - y * sa, cy + x * sa + y * ca


def centroid_y(cy, s):
    R = s * RK; h = SPAN / 2
    return cy - R + R * math.sin(h) / h


def banana(img, cx, cy, s, t, rot=0.0, k=1.0, seas_k=0.0, peel=False, spin=None):
    m = banana_mask(cx, cy, s, rot, k)
    if peel:
        put(img, m, "banana"); put(img, m & ((XX - cx) * 0.5 + (YY - cy) * 0.8 > s * 0.05), "banana2")
    else:
        shade_earth(img, m, cx, cy, s, spin=t * 0.02 if spin is None else spin)
    for side in (-1, 1):
        tx, ty = banana_tip(cx, cy, s, rot, side, k)
        put(img, disc_mask(tx, ty, 2.5) & m | disc_mask(tx, ty, 2.0), "trunk")
    return m


def shape_hook(img, t, k): banana(img, 90, 150, 30 + 50 * k, t, k=k)


def bn_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Bend", 0)) / 1.4)
    banana(img, 90, 150, 80, t, rot=0.15 * math.sin(t * 0.8), k=k)
    def ov(pil):
        chip(pil, "BANANA PLANET", bg="yellow" if False else "navy")
        if t > L("shape", "fat", -0.2): ptext(pil, "FAT", 90, 162, "white", 8)
        if t > L("shape", "skinny", -0.2): ptext(pil, "SKINNY", 26, 90, "white", 8); ptext(pil, "SKINNY", 154, 90, "white", 8)
        if k > 0.5: counter(pil, "SHAPE", "BANANA", col="banana")
    return img, ov, 0


def bn_tips(t, d):
    img = canvas(); stars(img, t, 0.9)
    # a tip seen from the side: huge spike poking out of the thin air layer
    k = ease((t - L("tips", "tips", -0.3)) / 1.0)
    top = 190 - 150 * k
    spike = (YY > top + np.abs(XX - 90) * (1.9 - 0.9 * (1 - k))) & (YY < 190)
    put(img, spike, "rock"); dither(img, spike & (XX > 90), 0.5, "rock2")
    put(img, spike & (YY < top + 10), "white")
    put(img, YY >= 190, "s_land"); dither(img, YY > 196, 0.4, "s_land2")
    air = (YY > 160) & (YY < 190) & ~spike
    dither(img, air, 0.35, "dsky")
    dude(img, 30, 190, t)
    def ov(pil):
        chip(pil, "THE TIPS")
        if t > L("tips", "air.", -0.3): ptext(pil, "AIR ENDS", 150, 154, "s_ocean", 8)
        if k > 0.6: counter(pil, "TIP HEIGHT", "1000S OF KM", y=252, col="orange")
    return img, ov, 0


def bn_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "slide", -0.2)) / 1.4)
    m = banana(img, 90, 150, 80, t, spin=0.1)
    _, rr, R, w = banana_geom(90, 150, 80)
    if k > 0.05:
        seas = seas_of(90, 150, 80, 0.1) & m
        put(img, seas & ((XX - 90) * 0.55 + (YY - 150) * 0.45 < 0), "s_land"); put(img, seas & ((XX - 90) * 0.55 + (YY - 150) * 0.45 >= 0), "s_nland")
        put(img, m & (rr < R - w + 1.0 * w * k), "s_ocean")
    def ov(pil):
        chip(pil, "BANANA SEA", bg="navy")
        if k > 0.7: counter(pil, "OCEANS", "INSIDE CURVE", col="blue")
    return img, ov, 0


def bn_center(t, d):
    img = canvas(); stars(img, t, 0.8)
    banana(img, 90, 150, 80, t, spin=0.1)
    k = ease((t - L("center", "float", -0.3)) / 0.6)
    gy = centroid_y(150, 80)
    if t > L("center", "center", -0.2):
        r = 3 + math.sin(t * 6)
        line(img, 90, 74, 90, gy - 6, "red", dash=2)
        put(img, disc_mask(90, gy, r + 1) & ~disc_mask(90, gy, r), "red"); put(img, disc_mask(90, gy, 1.5), "red")
        for a in range(8):
            aa = a * math.pi / 4; L1 = 8 + 3 * math.sin(t * 4 + a)
            line(img, 90 + 6 * math.cos(aa), gy + 6 * math.sin(aa), 90 + L1 * math.cos(aa) * 1.6, gy + L1 * math.sin(aa) * 1.6, "red") if k > 0 and False else None
    def ov(pil):
        chip(pil, "WEIRD PART")
        if t > L("center", "center", -0.2): ptext(pil, "CENTER OF MASS", 90, 66, "red", 8)
        if k > 0.3: counter(pil, "IT'S IN", "EMPTY SPACE", col="red")
    return img, ov, 0


def bn_collapse_shape(img, t, k):
    banana(img, 90, 150, 80 * (1 - 0.2 * k), t, rot=k * 2.5, k=1 - k)


def bn_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Real", -0.2)
    if t < tr:
        banana(img, 90, 150, 80, t); img[:] = img[..., [2, 0, 1]]
    else:
        banana(img, 90, 150, 70, t, rot=0.3, peel=True)
        tk = L("twist", "potassium", -0.3)
        if t > tk:
            for i in range(10):
                a = i * 0.63 + t * 0.5; rr = 20 + ((t - tk) * 30 + i * 13) % 60
                px, py = 90 + rr * math.cos(a), 130 + rr * math.sin(a)
                if (int(t * 8) + i) % 3: dot(img, px, py, "green"); dot(img, px + 1, py, "green")
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "RADIOACTIVE FRUIT"):
            if t > L("twist", "radioactive.", -0.3): counter(pil, "BANANAS ARE", "RADIOACTIVE", col="green")
            if t > L("twist", "potassium", -0.3): ptext(pil, "POTASSIUM-40", W / 2, 272, "lgray", 8)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def bn_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    tm = L("kicker", "tens", -0.2)
    n = 1 if t < tm else min(60, int(1 + (t - tm) * 40))
    rng = np.random.default_rng(3)
    pos = rng.uniform([12, 60], [168, 175], size=(60, 2))
    for i in range(n):
        x, y = (90, 120) if n == 1 else pos[i]
        sz = 40 if n == 1 else 10
        banana(img, x, y, sz, t, rot=(i * 0.7) % 6.28 if n > 1 else 0.2, peel=True)
    def ov(pil):
        chip(pil, "DON'T WORRY", bg="green")
        if t > tm + 0.3: counter(pil, "SAFE UNLESS YOU EAT", "10,000,000S", col="banana")
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "BANANA?", "banana", "banana?"), shape=bn_shape, tips=bn_tips, oceans=bn_oceans,
    center=bn_center, collapse=collapse_scene("collapse", "squash", bn_collapse_shape, "TOO BENDY", "BANANA"),
    twist=bn_twist, kicker=bn_kicker,
    outro=outro_scene(lambda img, t: banana(img, 90, 165, 76, t, rot=0.2 * math.sin(t)))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("shape", L("shape", "Bend", 0)), "creak", 0)); ev.append((g("shape", L("shape", "banana,", -0.2)), "boing", 0))
    ev.append((g("tips", L("tips", "tips", -0.3)), "riser", 1)); ev.append((g("tips", L("tips", "mountains", -0.1)), "thoom", 0))
    ev.append((g("oceans", L("oceans", "slide", -0.2)), "slosh", 0))
    ev.append((g("center", L("center", "weird", -0.1)), "wobble", 0)); ev.append((g("center", L("center", "float", -0.3)), "shimmer", 0))
    ev.append((g("collapse", L("collapse", "squash", -0.25)), "rumble", 0)); ev.append((g("collapse", L("collapse", "squash", 0)), "crunch", 0))
    ev.append((g("twist", L("twist", "radioactive.", -0.3)), "alarm", 0))
    for i in range(8): ev.append((g("twist", L("twist", "potassium", -0.3) + i * 0.17), "tick", i))
    ev.append((g("kicker", L("kicker", "worry.", -0.2)), "ding", 0))
    for i in range(8): ev.append((g("kicker", L("kicker", "tens", -0.2) + i * 0.15), "pop", i))
    return std_events(ev, "banana?")
