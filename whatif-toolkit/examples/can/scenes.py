# "What if Earth was shaped like a giant can (cylinder)" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())


def can_shape(img, cx, cy, r, h, t, k=1.0, spin=0.0, seas_k=0.0, lid_col=None, dark_bottom=False):
    """A cylinder seen from slightly above: side wall + top lid ellipse. k morphs from ball."""
    if k < 1:
        rr = r * (1 - k) + r * k; hh = h * k
    ey = r * 0.35
    top = cy - h / 2; bot = cy + h / 2
    # side wall
    side = (np.abs(XX - cx) <= r) & (YY >= top) & (YY <= bot + ey * np.sqrt(np.clip(1 - ((XX - cx) / r) ** 2, 0, 1)))
    u = ((XX - cx) / r * 0.25 + 0.5 + spin) % 1.0; v = np.clip(0.3 + (YY - top) / max(1, h) * 0.4, 0, 1)
    lam = 0.5 - (XX - cx) / r * 0.9
    simple_surface(img, side, u, v, lam)
    if seas_k > 0:
        band = side & (np.abs(YY - cy) < h * 0.12 * seas_k)
        put(img, band & (lam > 0), "s_ocean"); put(img, band & (lam <= 0), "s_night")
    rect(img, cx - r, top - 1, cx + r + 1, top + 1, "rock")
    lid = ((XX - cx) / r) ** 2 + ((YY - top) / ey) ** 2 <= 1
    if lid_col: put(img, lid, lid_col)
    else:
        lu = ((XX - cx) / r * 0.3 + 0.5 + spin + 0.3) % 1.0; lv = np.clip(0.5 + (YY - top) / ey * 0.15, 0, 1)
        simple_surface(img, lid, lu, lv, np.full((H, W), 0.8))
    ring = lid & ~(((XX - cx) / (r - 2)) ** 2 + ((YY - top) / (ey - 1.5)) ** 2 <= 1)
    put(img, ring, "rock")
    if seas_k > 0:
        sea = ((XX - cx) / (r * 0.6 * seas_k)) ** 2 + ((YY - top) / (ey * 0.6 * seas_k)) ** 2 <= 1
        put(img, sea, "s_ocean")
    return top, ey


def ball_to_can(img, cx, cy, s, t, k):
    if k < 0.5:
        simple_earth(img, cx, cy, s * 0.55 * (1 - k * 0.3), rot=t * 0.05)
    else:
        q = (k - 0.5) * 2
        can_shape(img, cx, cy, s * 0.5, s * (0.4 + 0.5 * q), t)


def shape_hook(img, t, k): ball_to_can(img, 90, 140, 80, t, k)


def cn_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Squash", 0)) / 1.2)
    ball_to_can(img, 90, 135, 100, t, k)
    def ov(pil):
        chip(pil, "CAN PLANET")
        if t > L("shape", "lids", -0.2): ptext(pil, "LID", 90, 58, "white", 8)
        if t > L("shape", "wall", -0.2): ptext(pil, "WALL", 156, 140, "white", 8)
        if k > 0.6: counter(pil, "SHAPE", "CYLINDER", col="yellow")
    return img, ov, 0


def cn_lids(t, d):
    img = canvas(); stars(img, t, 0.9)
    # side cut: a shallow bowl (flat middle, rising edges)
    gy = 172 - 9e-7 * (XX - 90) ** 4
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2")
    k = ease((t - L("lids", "edges", -0.3)) / max(1, d - L("lids", "edges", -0.3) - 0.2))
    dx = 90 + 70 * k; dy = 172 - 9e-7 * (dx - 90) ** 4
    dude(img, dx, dy, t, walk=0 < k < 1, lean=1)
    line(img, 90, 120, 90, 150, "yellow"); dot(img, 89, 149, "yellow"); dot(img, 91, 149, "yellow")
    def ov(pil):
        chip(pil, "ON THE LID")
        ptext(pil, "GRAVITY", 90, 110, "yellow", 8)
        if k > 0.2: counter(pil, "EDGES", "ENDLESS HILL", col="orange")
    return img, ov, 0


def cn_rim(t, d):
    img = canvas(); stars(img, t, 1.0)
    rect(img, 0, 140, 120, H, "rock"); for_y = [rect(img, 0, y, 120, y + 2, "rock2") for y in range(146, H, 8)]
    rect(img, 0, 138, 120, 142, "s_land")
    ts = L("rim", "step,", -0.3)
    if t < ts: dude(img, 112, 138, t)
    else:
        q = ease((t - ts) / 0.6)
        dude(img, 112 + 14 * q, 138 + 30 * q * q, t, lean=1)
    def ov(pil):
        chip(pil, "THE RIM")
        if t > L("rim", "90°.", -0.2): counter(pil, "THE GROUND BENDS", "90°", col="orange")
        if t > L("rim", "cliff.", -0.2): ptext(pil, "CLIFF!", 150, 160, "red", 8)
    return img, ov, 0


def cn_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "pool", -0.2)) / 1.6)
    can_shape(img, 90, 140, 50, 80, t, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "CAN OCEANS", bg="navy")
        if t > L("oceans", "seas,", -0.2): counter(pil, "2 LID SEAS", "+ 1 RING", col="blue")
    return img, ov, 0


def cn_days(t, d):
    img = canvas(); stars(img, t, 0.9)
    tsun = L("days", "Sun,", -0.3)
    put(img, disc_mask(90, 64, 12), "yellow"); put(img, disc_mask(90, 64, 16) & ~disc_mask(90, 64, 12) & _CHK, "sglow")
    top, ey = can_shape(img, 90, 145, 40, 56, t)
    if t > L("days", "other", -0.2):
        bl = ((XX - 90) / 40) ** 2 + ((YY - 173) / ey) ** 2 <= 1
        put(img, bl & (YY > 173), "s_night"); dither(img, bl & (YY > 173), 0.4, "s_ice")
    def ov(pil):
        chip(pil, "ONE SUNNY LID")
        if t > tsun: ptext(pil, "ENDLESS DAY", 90, 94, "yellow", 8)
        if t > L("days", "dark", -0.2): counter(pil, "BOTTOM LID", "FROZEN DARK", y=252, col="s_ice")
    return img, ov, 0


def cn_collapse_shape(img, t, k):
    if k < 0.6: can_shape(img, 90, 128, 50 * (1 - 0.2 * k), 80 * (1 - k), t)
    else: simple_earth(img, 90, 128, 30, rot=t * 0.05)


def oneill(img, cx, cy, t, inside=False):
    if not inside:
        L_, r = 66, 20
        rect(img, cx - L_, cy - r, cx + L_, cy + r, "metal"); rect(img, cx - L_, cy + r - 6, cx + L_, cy + r, "metal2")
        for i in range(-3, 4):
            x = cx + i * 18 + (t * 8) % 18 - 9
            rect(img, x, cy - r, x + 5, cy + r, "glass")
        put(img, ((XX - cx + L_) / 5) ** 2 + ((YY - cy) / r) ** 2 <= 1, "metal2")
        put(img, ((XX - cx - L_) / 5) ** 2 + ((YY - cy) / r) ** 2 <= 1, "lgray")


def cn_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Scientists", -0.2)
    if t < tr:
        can_shape(img, 90, 135, 50, 80, t); img[:] = img[..., [2, 0, 1]]
    else: oneill(img, 90, 125, t)
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "SPACE COLONY"):
            if t > L("twist", "O'NEILL", -0.3): counter(pil, "1970s DESIGN BY", "O'NEILL", col="s_ocean")
            if t > L("twist", "miles", -0.2): ptext(pil, "MILES LONG", W / 2, 272, "lgray", 8)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def cn_kicker(t, d):
    img = canvas("dsky")
    cx, cy, R = 90, 125, 80
    a0 = t * 0.35
    ang = np.arctan2(YY - cy, XX - cx); rr = np.hypot(XX - cx, YY - cy)
    ring = (rr > R - 14) & (rr < R)
    put(img, ring, "s_land")
    farm = ring & (np.sin((ang - a0) * 6) > 0.4); put(img, farm, "s_land2")
    sea = ring & (np.sin((ang - a0) * 3 + 1) > 0.85); put(img, sea, "s_ocean")
    put(img, (rr >= R) & (rr < R + 4), "metal")
    for i in range(10):
        a = a0 + i * 0.63; bx, by = cx + (R - 14) * math.cos(a), cy + (R - 14) * math.sin(a)
        if i % 3 == 0: put(img, disc_mask(bx, by, 4), "lgray")
    put(img, disc_mask(cx, cy, 6), "sglow")
    dude(img, cx, cy + R - 14, t)
    def ov(pil):
        chip(pil, "INSIDE THE CAN")
        if t > L("kicker", "fake", -0.2): counter(pil, "SPIN MAKES", "FAKE GRAVITY", y=250, col="yellow")
        if t > L("kicker", "farms", -0.2): ptext(pil, "FARMS OVERHEAD", 90, 100, "white", 8)
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "GIANT|CAN?", "yellow", "can?"), shape=cn_shape, lids=cn_lids, rim=cn_rim,
    oceans=cn_oceans, days=cn_days,
    collapse=collapse_scene("collapse", "crush", cn_collapse_shape, "TOO BOXY", "CAN"),
    twist=cn_twist, kicker=cn_kicker,
    outro=outro_scene(lambda img, t: can_shape(img, 90, 150, 46, 70, t, spin=t * 0.05))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", L("hook", "can?", 0.1)), "thunk", 0))
    ev.append((g("shape", L("shape", "Squash", 0)), "crunch", 0)); ev.append((g("shape", L("shape", "lids", -0.2)), "ding", 0))
    for i in range(8): ev.append((g("lids", L("lids", "edges", -0.3) + i * BEAT / 2), "step", i))
    ev.append((g("rim", L("rim", "90°.", -0.2)), "thunk", 1)); ev.append((g("rim", L("rim", "step,", -0.3)), "down", 0))
    ev.append((g("oceans", L("oceans", "pool", -0.2)), "slosh", 0))
    ev.append((g("days", L("days", "Sun,", -0.3)), "shimmer", 0)); ev.append((g("days", L("days", "frozen", -0.2)), "freeze", 0))
    ev.append((g("collapse", L("collapse", "crush", -0.25)), "crunch", 0)); ev.append((g("collapse", L("collapse", "crush", -0.25)), "rumble", 0))
    ev.append((g("twist", L("twist", "Scientists", -0.2)), "whoosh", 0)); ev.append((g("twist", L("twist", "O'NEILL", -0.3)), "ding", 1))
    ev.append((g("kicker", L("kicker", "fake", -0.2)), "wobble", 0)); ev.append((g("kicker", L("kicker", "head.", -0.2)), "chime", 1))
    return std_events(ev, "can?")
