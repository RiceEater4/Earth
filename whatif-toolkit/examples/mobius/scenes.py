# "What if Earth was a Mobius strip" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())

_U = np.linspace(0, 2 * math.pi, 260, endpoint=False)
_V = np.linspace(-1, 1, 22)
_MU, _MV = np.meshgrid(_U, _V)


def mob_xyz(u, v, R=1.0, w=0.38, tw=1.0):
    a = u / 2 * tw
    x = (R + w * v * np.cos(a)) * np.cos(u); y = (R + w * v * np.cos(a)) * np.sin(u); z = w * v * np.sin(a)
    return x, y, z


def proj(x, y, z, cx, cy, s, rot, tilt):
    ca, sa = math.cos(rot), math.sin(rot)
    xr = x * ca - y * sa; yr = x * sa + y * ca
    ct, st_ = math.cos(tilt), math.sin(tilt)
    Y2 = yr * ct - z * st_; depth = yr * st_ + z * ct
    return cx + xr * s, cy + Y2 * s, depth


def mobius(img, cx, cy, s, t, rot=0.0, tilt=1.05, tw=1.0, spin=0.0, hl_edge=0.0, cpx=3):
    x, y, z = mob_xyz(_MU, _MV, tw=tw)
    X, Y, D = proj(x, y, z, cx, cy, s, rot, tilt)
    u = ((_MU / (2 * math.pi)) + spin) % 1; v = np.clip(0.5 + _MV * 0.3, 0, 1)
    land = LANDMAP[np.clip((v * LMH).astype(int), 0, LMH - 1), (u * LMW).astype(int) % LMW]
    # face shading from a normal estimate
    x2, y2, z2 = mob_xyz(_MU + 0.02, _MV, tw=tw); x3, y3, z3 = mob_xyz(_MU, _MV + 0.05, tw=tw)
    a = np.stack([x2 - x, y2 - y, z2 - z]); b = np.stack([x3 - x, y3 - y, z3 - z])
    n = np.cross(a, b, axis=0); n /= np.linalg.norm(n, axis=0) + 1e-9
    _, _, nd = proj(n[0], n[1], n[2], 0, 0, 1, rot, tilt)
    lit = np.abs(nd) > 0.25
    edge = np.abs(_MV) > 0.9
    order = np.argsort(D.ravel())
    Xf, Yf, Lf, Tf, Ef = X.ravel(), Y.ravel(), land.ravel(), lit.ravel(), edge.ravel()
    Uf = _MU.ravel()
    for i in order:
        xi, yi = int(Xf[i]), int(Yf[i])
        if xi < -3 or xi >= W or yi < -3 or yi >= H: continue
        if Ef[i]: col = P["rock"] if Tf[i] else P["rock2"]
        elif Lf[i]: col = P["s_land"] if Tf[i] else P["s_nland"]
        else: col = P["s_ocean"] if Tf[i] else P["s_night"]
        img[max(0, yi):max(0, yi + cpx), max(0, xi):max(0, xi + cpx)] = col
    if hl_edge > 0:
        uu = np.linspace(0, 4 * math.pi * hl_edge, int(400 * hl_edge) + 2)
        ex, ey, ez = mob_xyz(uu, np.ones_like(uu), tw=tw)
        EX, EY, _ = proj(ex, ey, ez, cx, cy, s, rot, tilt)
        for px, py in zip(EX, EY): dot(img, px, py, "yellow"); dot(img, px + 1, py, "yellow")


def trail(img, cx, cy, s, rot, tilt, frac, col="yellow", show_dude=True):
    uu = np.linspace(0, 4 * math.pi * frac, int(300 * frac) + 2)
    vv = np.full_like(uu, 0.45)
    ex, ey, ez = mob_xyz(uu, vv)
    EX, EY, _ = proj(ex, ey, ez, cx, cy, s, rot, tilt)
    for px, py in zip(EX, EY): dot(img, px, py, col)
    if show_dude:
        put(img, disc_mask(EX[-1], EY[-1], 2), "red"); dot(img, EX[-1], EY[-1] - 3, "s_skin")
    return EX[-1], EY[-1]


def shape_hook(img, t, k): mobius(img, 90, 140, 30 + 30 * k, t, rot=t * 0.4, tw=k)


def mb_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "half", -0.2)) / 1.0)
    mobius(img, 90, 130, 64, t, rot=t * 0.25, tw=k)
    def ov(pil):
        chip(pil, "TWISTED BAND")
        if k > 0.5: counter(pil, "TWIST", "HALF TURN", col="yellow")
    return img, ov, 0


def mb_road(t, d):
    img = canvas(); stars(img, t, 0.9)
    rect(img, 0, 120, W, 160, "rock"); dither(img, (YY > 124) & (YY < 156), 0.3, "rock2")
    rect(img, 0, 118, W, 122, "s_land"); rect(img, 0, 158, W, 162, "s_land")
    dude(img, 60 + 10 * math.sin(t), 118, t, walk=True)
    k = ease((t - L("road", "bottom", -0.3)) / 0.5)
    if k > 0:
        tmp = img.copy(); dude(tmp, 115, 118, t, walk=True)
        diff = np.any(tmp != img, axis=-1)
        ys, xs = np.nonzero(diff)
        for y0, x0 in zip(ys, xs):
            ny = 162 + (118 - y0) - 1
            if 0 <= ny < H: img[ny, x0] = tmp[y0, x0]
    line(img, 30, 100, 30, 114, "yellow"); line(img, 150, 180, 150, 166, "yellow")
    def ov(pil):
        chip(pil, "THICK ROAD")
        ptext(pil, "TOP", 30, 90, "white", 8)
        if k > 0: ptext(pil, "BOTTOM", 150, 184, "white", 8) if False else ptext(pil, "BOTTOM", 150, 172, "white", 8)
        counter(pil, "GRAVITY", "BOTH FACES", col="yellow")
    return img, ov, 0


def mb_oneside(t, d):
    img = canvas(); stars(img, t, 0.9)
    rot = 0.4 + t * 0.15
    mobius(img, 90, 130, 64, t, rot=rot)
    k = ease((t - L("oneside", "Walk", -0.2)) / max(1, d - L("oneside", "Walk", -0.2) - 0.2))
    if k > 0: trail(img, 90, 130, 64, rot, 1.05, 0.5 * k)
    def ov(pil):
        chip(pil, "ONE SIDE ONLY")
        if t > L("oneside", "side.", -0.2): counter(pil, "SIDES", "1", col="yellow")
    return img, ov, 0


def mb_under(t, d):
    img = canvas(); stars(img, t, 0.9)
    rot = 0.4 + t * 0.15
    mobius(img, 90, 130, 64, t, rot=rot)
    trail(img, 90, 130, 64, rot, 1.05, 0.5)
    sx, sy, _ = proj(*mob_xyz(np.array([0.0]), np.array([0.45])), 90, 130, 64, rot, 1.05)
    put(img, disc_mask(sx[0], sy[0], 3) & ~disc_mask(sx[0], sy[0], 2), "white")
    def ov(pil):
        chip(pil, "LAP 1 DONE")
        if t > L("under", "underneath", -0.2): counter(pil, "YOU ARE", "UNDER START", col="pink")
    return img, ov, 0


def mb_home(t, d):
    img = canvas(); stars(img, t, 0.9)
    rot = 0.4 + t * 0.15
    mobius(img, 90, 130, 64, t, rot=rot)
    k = ease(t / max(1, d - 0.4))
    trail(img, 90, 130, 64, rot, 1.05, 0.5 + 0.5 * k, "green")
    def ov(pil):
        chip(pil, "WALK HOME")
        counter(pil, "LAPS", "2" if k > 0.95 else "1 + ...", col="green")
    return img, ov, 0


def mb_edge(t, d):
    img = canvas(); stars(img, t, 0.9)
    rot = 0.4 + t * 0.15
    k = ease((t - L("edge", "edge,", -0.3)) / max(1, d - 1.5))
    mobius(img, 90, 130, 64, t, rot=rot, hl_edge=max(0.01, k))
    def ov(pil):
        chip(pil, "ONE EDGE")
        if k > 0: counter(pil, "EDGES", "1", col="yellow")
        if k > 0.9: ptext(pil, "WRAPS AROUND TWICE", W / 2, 272, "lgray", 8)
    return img, ov, 0


def mb_collapse_shape(img, t, k):
    mobius(img, 90, 128, 64 * (1 - 0.5 * k), t, rot=t * 0.3 + k * 4, tw=1 + 2 * k)


def mb_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Some", -0.3)
    if t < tr:
        mobius(img, 90, 130, 60, t, rot=t * 0.3); img[:] = img[..., [2, 0, 1]]
    else:
        for px in (40, 140):
            put(img, disc_mask(px, 130, 16), "metal"); put(img, disc_mask(px, 130, 5), "metal2")
        # belt: top goes across, bottom crosses over with a half twist
        for i in range(101):
            q = i / 100; x = 40 + 100 * q
            ytop = 113 + 4 * math.sin(q * math.pi) * 0; ybot = 147
            wtw = abs(math.cos(q * math.pi))
            c = "chipc" if q < 0.5 else "chip2"
            rect(img, x, ytop - 2, x + 1, ytop + 2, "dgray")
            rect(img, x, ybot - 2 * wtw - 1, x + 1, ybot + 2 * wtw + 1, c)
        for j in range(4):
            bx = 50 + ((t * 30 + j * 25) % 80); rect(img, bx, 104, bx + 8, 111, "sand")
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "MOBIUS BELTS"):
            if t > L("twist", "half", -0.2): ptext(pil, "HALF TWIST", 90, 160, "yellow", 8)
            if t > L("twist", "lasts", -0.3): counter(pil, "THE BELT", "LASTS LONGER", col="green")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def recycle(img, cx, cy, r, t):
    pul = 1 + 0.05 * math.sin(t * 4)
    vs = [(cx + r * pul * math.cos(-math.pi / 2 + k * 2 * math.pi / 3), cy + r * pul * math.sin(-math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
    for k in range(3):
        (x0, y0), (x1, y1) = vs[k], vs[(k + 1) % 3]
        xa, ya = x0 + (x1 - x0) * 0.18, y0 + (y1 - y0) * 0.18; xb, yb = x0 + (x1 - x0) * 0.72, y0 + (y1 - y0) * 0.72
        for j in range(41):
            q = j / 40; put(img, disc_mask(xa + (xb - xa) * q, ya + (yb - ya) * q, 3.2), "green")
        ang = math.atan2(y1 - y0, x1 - x0)
        tip = (xb + 9 * math.cos(ang), yb + 9 * math.sin(ang))
        put(img, poly_mask([tip, (xb + 7 * math.cos(ang + 1.8), yb + 7 * math.sin(ang + 1.8)), (xb + 7 * math.cos(ang - 1.8), yb + 7 * math.sin(ang - 1.8))]), "green")


def mb_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    recycle(img, 90, 128, 40, t)
    def ov(pil):
        chip(pil, "CHASING ARROWS")
        if t > L("kicker", "MOBIUS", -0.3): counter(pil, "SECRETLY A", "MOBIUS STRIP", col="green")
        if t < L("kicker", "MOBIUS", -0.3) and t > L("kicker", "designed", -0.3): ptext(pil, "1970", W / 2, 190, "lgray", 8) if False else None
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "MOBIUS|STRIP?", "yellow", "strip?"), shape=mb_shape, road=mb_road, oneside=mb_oneside,
    under=mb_under, home=mb_home, edge=mb_edge,
    collapse=collapse_scene("collapse", "crumple", mb_collapse_shape, "TOO TWISTED", "MOBIUS"),
    twist=mb_twist, kicker=mb_kicker,
    outro=outro_scene(lambda img, t: mobius(img, 90, 150, 62, t, rot=t * 0.4))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("shape", L("shape", "half", -0.2)), "wobble", 0)); ev.append((g("shape", L("shape", "loop.", -0.2)), "ding", 0))
    ev.append((g("road", L("road", "bottom", -0.3)), "bonk", 0))
    for i in range(8): ev.append((g("oneside", L("oneside", "Walk", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("under", L("under", "underneath", -0.2)), "down", 0)); ev.append((g("under", L("under", "upside", -0.2)), "bonk", 1))
    for i in range(6): ev.append((g("home", 0.1 + i * BEAT / 2), "step", i))
    ev.append((g("home", L("home", "twice.", -0.1)), "chime", 1))
    ev.append((g("edge", L("edge", "edge,", -0.3)), "zip", 0)); ev.append((g("edge", L("edge", "cliff", -0.2)), "wind", 0))
    ev.append((g("collapse", L("collapse", "crumple", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "crumple", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "Some", -0.3)), "whoosh", 0)); ev.append((g("twist", L("twist", "lasts", -0.3)), "ding", 1))
    ev.append((g("kicker", L("kicker", "recycling", -0.2)), "pop", 0)); ev.append((g("kicker", L("kicker", "MOBIUS", -0.3)), "chime", 1))
    return std_events(ev, "strip?")
