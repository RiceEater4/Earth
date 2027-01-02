# "What if Earth was shaped like a diamond (gem cut)" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())


def gem_facets(cx, cy, w, k=1.0, wob=0.0):
    """Side view of a brilliant cut. Returns list of (polygon, light) and the outline points. cy = girdle line."""
    tw = w * 0.55; ch = w * 0.35; ph = w * 1.0
    top = cy - ch; cul = cy + ph
    sh = wob
    P_ = dict(tl=(cx - tw + sh, top), tr=(cx + tw + sh, top), gl=(cx - w, cy), gr=(cx + w, cy), c=(cx + sh * 0.5, cul),
              tm=(cx + sh, top), gm1=(cx - w * 0.45, cy), gm2=(cx + w * 0.45, cy))
    f = [([P_["tl"], P_["gl"], P_["gm1"]], 0.9), ([P_["tl"], P_["gm1"], P_["tm"]], 0.7), ([P_["tm"], P_["gm1"], P_["gm2"]], 0.5),
         ([P_["tm"], P_["gm2"], P_["tr"]], 0.2), ([P_["tr"], P_["gm2"], P_["gr"]], -0.2),
         ([P_["gl"], P_["c"], P_["gm1"]], 0.4), ([P_["gm1"], P_["c"], (cx, cy)], 0.1), ([(cx, cy), P_["c"], P_["gm2"]], -0.2), ([P_["gm2"], P_["c"], P_["gr"]], -0.6)]
    return f, P_


def diamond(img, cx, cy, w, t, k=1.0, seas_k=0.0, gem=False, spin=None):
    if k < 1:
        if k < 0.5: simple_earth(img, cx, cy + w * 0.2, w * 0.7, rot=t * 0.05); return None
    f, P_ = gem_facets(cx, cy, w, wob=3 * math.sin(t * 0.8))
    full = np.zeros((H, W), bool)
    for pts, lam in f:
        m = poly_mask(pts); full |= m
        if gem:
            put(img, m, "gem" if lam > 0.4 else ("gem2" if lam > -0.1 else "gem3"))
        else:
            u = ((XX - cx) / w * 0.3 + 0.5 + (t * 0.02 if spin is None else spin)) % 1.0; v = np.clip(0.45 + (YY - cy) / w * 0.3, 0, 1)
            simple_surface(img, m, u, v, np.full((H, W), lam))
    if seas_k > 0 and not gem:
        band = full & (np.abs(YY - cy) < w * 0.22 * seas_k) & (np.abs(XX - cx) < w * 0.9)
        sea0 = full & ~band & seas_of(cx, cy, w / 0.3 * 0.3, t * 0.02 if spin is None else spin, du=0.3, dv=0.3)
        put(img, sea0 & ((XX - cx) < w * 0.3), "s_land"); put(img, sea0 & ((XX - cx) >= w * 0.3), "s_land2")
        put(img, band, "s_ocean")
    for pts, _ in f:
        for i in range(3):
            p0, p1 = pts[i], pts[(i + 1) % 3]
            line(img, p0[0], p0[1], p1[0], p1[1], "white" if gem else "rock")
    if not gem:
        put(img, poly_mask([P_["tl"], P_["tr"], (P_["tr"][0] - 3, P_["tr"][1] + 3), (P_["tl"][0] + 3, P_["tl"][1] + 3)]), "s_ice")
    return P_


def shape_hook(img, t, k): diamond(img, 90, 110, 64, t, k=k)


def dm_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Cut", 0)) / 0.8)
    diamond(img, 90, 100, 72, t, k=k)
    def ov(pil):
        chip(pil, "GEM PLANET")
        if t > L("shape", "flat", -0.2): ptext(pil, "FLAT TOP", 90, 60, "white", 8)
        if t > L("shape", "point", -0.2): ptext(pil, "POINT", 124, 168, "white", 8)
        if k > 0.6: counter(pil, "SHAPE", "DIAMOND", col="gem")
    return img, ov, 0


def dm_table(t, d):
    img = canvas(); stars(img, t, 0.9)
    put(img, YY > 160, "s_ice"); dither(img, YY > 166, 0.3, "s_ice2"); put(img, YY > 176, "rock2")
    dither(img, (YY > 146) & (YY < 160), 0.25, "haze")
    dude(img, 90, 160, t)
    k = ease((t - L("table", "cold", -0.2)) / 0.5)
    if k > 0:
        for i in range(6):
            x = (i * 37 + t * 20) % 180; y = 80 + (i * 29 + t * 30) % 80
            dot(img, x, y, "white")
    def ov(pil):
        chip(pil, "THE FLAT TOP")
        if t > L("table", "wider", -0.2): counter(pil, "WIDER THAN", "THE U.S.", y=226, col="yellow")
        if k > 0: ptext(pil, "COLD + THIN AIR", W / 2, 262, "s_ice", 8)
    return img, ov, 0


def dm_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "collect", -0.2)) / 1.4)
    diamond(img, 90, 100, 72, t, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "OCEAN BELT", bg="navy")
        if k > 0.5: counter(pil, "OCEANS", "A RING", col="blue")
    return img, ov, 0


def dm_collapse_shape(img, t, k):
    if k < 0.6: diamond(img, 90, 110, 60 * (1 - 0.3 * k), t)
    else: simple_earth(img, 90, 128, 32, rot=t * 0.05)


def planet_ball(img, cx, cy, r, c1, c2):
    put(img, disc_mask(cx, cy, r), c1)
    for i in range(-2, 3):
        put(img, disc_mask(cx, cy, r) & (np.abs(YY - cy - i * r * 0.35) < 1.2), c2)
    put(img, disc_mask(cx, cy, r) & ((XX - cx) * 0.6 + (YY - cy) * 0.5 > r * 0.4), c2)


def dm_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Diamonds", -0.2)
    if t < tr:
        diamond(img, 90, 110, 60, t); img[:] = img[..., [2, 0, 1]]
    else:
        planet_ball(img, 90, 125, 56, "s_ocean", "navy")
        tu = L("twist", "Uranus", -0.3)
        if t > tu:
            for i in range(14):
                x = 50 + (i * 23) % 80; y = 80 + ((t - tu) * 40 + i * 17) % 80
                put(img, poly_mask([(x, y - 3), (x + 2, y), (x, y + 3), (x - 2, y)]), "gem" if i % 2 else "white")
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "DIAMOND RAIN"):
            if t > L("twist", "Uranus", -0.3): counter(pil, "INSIDE", "URANUS+NEPTUNE", col="gem", size=12)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def dm_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    tc = L("kicker", "crystallized", -0.3)
    r = 44
    put(img, disc_mask(90, 125, r + 6) & _CHK, "lgray")
    put(img, disc_mask(90, 125, r), "white")
    if t > tc:
        k = ease((t - tc) / 0.8)
        cm = disc_mask(90, 125, r * 0.7 * k)
        put(img, cm, "gem")
        for a in range(6):
            aa = a * math.pi / 3 + t * 0.3
            line(img, 90, 125, 90 + r * 0.7 * k * math.cos(aa), 125 + r * 0.7 * k * math.sin(aa), "gem3")
        twinkle(img, 76, 110, int(t * 4) % 2, "white")
    def ov(pil):
        chip(pil, "WHITE DWARF LUCY")
        if t > tc: counter(pil, "DIAMOND CORE", "4,000 KM", col="gem")
        if t > L("kicker", "Lucy", -0.2): ptext(pil, "BPM 37093", W / 2, 272, "lgray", 8)
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "DIAMOND?", "gem", "diamond?"), shape=dm_shape, table=dm_table,
    point=climb_scene("point", "point", "air", "THE POINT", "POINT", "IN SPACE"),
    oceans=dm_oceans, collapse=collapse_scene("collapse", "smooth", dm_collapse_shape, "TOO SHARP", "DIAMOND"),
    twist=dm_twist, kicker=dm_kicker,
    outro=outro_scene(lambda img, t: diamond(img, 90, 110, 68, t))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", L("hook", "diamond?", 0.1)), "sparkle", 0))
    ev.append((g("shape", L("shape", "Cut", 0)), "crunch", 0)); ev.append((g("shape", L("shape", "point", -0.2)), "ding", 0))
    ev.append((g("table", L("table", "wider", -0.2)), "shimmer", 0)); ev.append((g("table", L("table", "cold", -0.2)), "wind", 0))
    for i in range(8): ev.append((g("point", L("point", "point", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("oceans", L("oceans", "collect", -0.2)), "slosh", 0))
    ev.append((g("collapse", L("collapse", "smooth", -0.25)), "rumble", 0))
    ev.append((g("twist", L("twist", "Diamonds", -0.2)), "sparkle", 0))
    for i in range(6): ev.append((g("twist", L("twist", "rain", -0.2) + i * 0.2), "tick", i))
    ev.append((g("kicker", L("kicker", "crystallized", -0.3)), "glassup", 0)); ev.append((g("kicker", L("kicker", "diamond", -0.2)), "chime", 1))
    return std_events(ev, "diamond?")
