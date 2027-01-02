# "What if Earth was shaped like a teardrop" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())


def drop_mask(cx, cy, r, k=1.0, rot=0.0, tip=2.2):
    """Teardrop: ball of radius r at (cx, cy) with a cone to a tip tip*r above; rot turns it."""
    ca, sa = math.cos(rot), math.sin(rot)
    dx, dy = XX - cx, YY - cy
    xr = dx * ca + dy * sa; yr = -dx * sa + dy * ca
    ball = xr ** 2 + yr ** 2 <= r ** 2
    th = tip * k * r + r
    # tangent cone: half-width shrinks linearly from r at yr=-0.3r to 0 at yr=-th, with curved sides
    q = np.clip((-yr - 0.0) / th, 0, 1)
    wdt = r * (1 - q) ** 1.6
    cone = (yr < 0) & (yr > -th) & (np.abs(xr) <= wdt)
    return ball | cone


def drop_tip(cx, cy, r, k=1.0, rot=0.0, tip=2.2):
    th = tip * k * r + r
    return cx + th * math.sin(rot), cy - th * math.cos(rot)


def teardrop(img, cx, cy, r, t, k=1.0, rot=0.0, seas_k=0.0, tip=2.2):
    m = drop_mask(cx, cy, r, k, rot, tip)
    shade_earth(img, m, cx, cy - r * 0.6, r * 1.6, spin=t * 0.02)
    tx, ty = drop_tip(cx, cy, r, k, rot, tip)
    put(img, m & (np.hypot(XX - tx, YY - ty) < r * 1.0 * k), "rock")
    put(img, m & (np.hypot(XX - tx, YY - ty) < r * 0.45 * k), "s_ice")
    if seas_k > 0:
        ca, sa = math.cos(rot), math.sin(rot)
        yr = -(XX - cx) * sa + (YY - cy) * ca
        put(img, m & (yr > r * (1 - 1.2 * seas_k)), "s_ocean")
    return m


def shape_hook(img, t, k): teardrop(img, 90, 160, 34, t, k=k)


def td_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Stretch", 0)) / 1.4)
    teardrop(img, 90, 150, 36, t, k=k, rot=0.08 * math.sin(t))
    def ov(pil):
        chip(pil, "TEARDROP PLANET")
        if t > L("shape", "heavy", -0.2): ptext(pil, "HEAVY", 150, 160, "white", 8)
        if t > L("shape", "tip", -0.2): ptext(pil, "TIP", 122, 70, "white", 8)
        if k > 0.6: counter(pil, "SHAPE", "TEARDROP", col="s_ocean")
    return img, ov, 0


def td_weight(t, d):
    img = canvas(); stars(img, t, 0.8)
    teardrop(img, 80, 150, 36, t)
    k = ease((t - L("weight", "tip", -0.3)) / 1.8)
    # dude walks up the right side of the cone
    tx, ty = drop_tip(80, 150, 36)
    sx, sy = 80 + 36, 150
    x, y = sx + (tx - sx) * k * 0.8, sy + (ty - sy) * k * 0.8
    dude(img, x + 3, y, t, walk=0 < k < 1)
    frac = 1.0 - 0.5 * k
    scale(img, 150, 120, frac, "green" if k > 0.3 else "yellow")
    def ov(pil):
        chip(pil, "WEIRD GRAVITY")
        if t > L("weight", "heavy,", -0.2) and k <= 0: counter(pil, "ROUND END", "HEAVY", col="yellow")
        if k > 0: counter(pil, "NEAR THE TIP", "LIGHTER", col="green")
    return img, ov, 0


def td_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "run", -0.2)) / 1.4)
    m = teardrop(img, 90, 150, 36, t)
    if k > 0.05:
        put(img, m & seas_of(90, 150 - 36 * 0.6, 36 * 1.6, t * 0.02) & (YY < 150 + 36 * (1 - 1.2 * k)), "s_land")
        put(img, m & (YY > 150 + 36 * (1 - 1.2 * k)), "s_ocean")
    def ov(pil):
        chip(pil, "BOTTOM SEA", bg="navy")
        if k > 0.6: counter(pil, "OCEANS", "ONE BIG SEA", col="blue")
    return img, ov, 0


def td_collapse_shape(img, t, k):
    teardrop(img, 90, 150 - 20 * k, 36, t, k=1 - k)


def bh(img, cx, cy, r, t):
    put(img, ((XX - cx) / (r * 2.4)) ** 2 + ((YY - cy) / (r * 0.5)) ** 2 <= 1, "disk")
    put(img, disc_mask(cx, cy, r), "void")
    put(img, disc_mask(cx, cy, r + 2) & ~disc_mask(cx, cy, r), "sglow")
    put(img, ((XX - cx) / (r * 2.4)) ** 2 + ((YY - cy) / (r * 0.5)) ** 2 <= 1 & (YY > cy), "disk") if False else None
    front = (((XX - cx) / (r * 2.4)) ** 2 + ((YY - cy) / (r * 0.5)) ** 2 <= 1) & (YY > cy + 1)
    put(img, front, "disk")


def td_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Space", -0.2)
    if t < tr:
        teardrop(img, 90, 150, 36, t); img[:] = img[..., [2, 0, 1]]
    else:
        bh(img, 90, 150, 18, t)
        k = ease((t - L("twist", "feet", -0.4)) / max(1, d - L("twist", "feet", -0.4) - 0.5))
        # astronaut stretching toward the hole (feet down)
        hx, hy = 90, 64 - 10 * k; fy = 84 + 46 * k
        w = max(1, 4 - 3 * k)
        rect(img, hx - w, hy, hx + w + 1, fy, "white")
        put(img, disc_mask(hx, hy - 3, 4 - 1.5 * k), "white"); put(img, disc_mask(hx, hy - 3, 2 - 0.8 * k), "glass")
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "BLACK HOLE"):
            if t > L("twist", "spaghetti.", -0.4): counter(pil, "SCIENTISTS CALL IT", "SPAGHETTIFICATION", y=252, col="yellow", size=8)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def td_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    cx, cy = 90, 140
    bh(img, cx, cy, 14, t)
    k = ease((t - L("kicker", "rip", -0.3)) / 2.0)
    # star at upper left, stretched into a spiral stream
    sx, sy = 40, 70
    if k <= 0: put(img, disc_mask(sx, sy, 10), "yellow"); put(img, disc_mask(sx, sy, 13) & ~disc_mask(sx, sy, 10) & _CHK, "sglow")
    else:
        n = 80
        for i in range(n):
            q = i / n
            a = math.atan2(sy - cy, sx - cx) + q * 3.5 * k
            rr = math.hypot(sx - cx, sy - cy) * (1 - 0.75 * q * k)
            x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.8
            put(img, disc_mask(x, y, max(1, 6 * (1 - q) * (1 - 0.6 * k) + 1)), "yellow" if i % 3 else "orange")
    def ov(pil):
        chip(pil, "STAR RIPPED APART")
        if k > 0.3: counter(pil, "STAR BECOMES", "A GAS STREAM", y=252, col="orange")
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(lambda img, t, k: teardrop(img, 90, 160, 34, t, k=k), "TEARDROP?", "s_ocean", "teardrop?"),
    shape=td_shape, tip=climb_scene("tip", "Climb", "air.", "THE TIP", "TIP HEIGHT", "1000S OF KM"),
    weight=td_weight, oceans=td_oceans,
    collapse=collapse_scene("collapse", "pull", td_collapse_shape, "TOO POINTY", "TEARDROP"),
    twist=td_twist, kicker=td_kicker,
    outro=outro_scene(lambda img, t: teardrop(img, 90, 180, 30, t, rot=0.1 * math.sin(t)))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", L("hook", "teardrop?", 0.1)), "slosh", 0))
    ev.append((g("shape", L("shape", "Stretch", 0)), "wobble", 0)); ev.append((g("shape", L("shape", "tip", -0.2)), "ding", 0))
    for i in range(8): ev.append((g("tip", L("tip", "Climb", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("tip", L("tip", "spacesuit", -0.2)), "air", 0))
    ev.append((g("weight", L("weight", "heavy,", -0.2)), "thud", 0)); ev.append((g("weight", L("weight", "lighter", -0.2)), "boing", 0))
    ev.append((g("oceans", L("oceans", "run", -0.2)), "slosh", 0))
    ev.append((g("collapse", L("collapse", "pull", -0.25)), "rumble", 0)); ev.append((g("collapse", L("collapse", "melt", -0.2)), "drain", 0))
    ev.append((g("twist", L("twist", "black", -0.3)), "thoom", 0)); ev.append((g("twist", L("twist", "stretching", -0.3)), "zip", 0))
    ev.append((g("kicker", L("kicker", "rip", -0.3)), "whoosh", 0)); ev.append((g("kicker", L("kicker", "gas.", -0.3)), "shimmer", 0))
    return std_events(ev, "teardrop?")
