# "What if Earth was shaped like a potato chip (saddle)" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())

_G = np.linspace(-1, 1, 64)
_GX, _GY = np.meshgrid(_G, _G)


def saddle(img, cx, cy, s, t, rot=0.0, bend=1.0, tilt=0.5, seas_k=0.0, spin=0.0, chipcol=False):
    """Rasterise a saddle (z = x^2 - y^2) painted with Earth, back to front."""
    x, y = _GX, _GY
    z = (x ** 2 - y ** 2) * 0.45 * bend
    ca, sa = math.cos(rot), math.sin(rot)
    xr = x * ca - y * sa; yr = x * sa + y * ca
    X = cx + xr * s; Y = cy + yr * s * tilt - z * s * (1 - tilt * 0.6)
    u = ((x + 1) * 0.25 + spin) % 1; v = np.clip((y + 1) * 0.4 + 0.1, 0, 1)
    land = LANDMAP[np.clip((v * LMH).astype(int), 0, LMH - 1), (u * LMW).astype(int) % LMW]
    r = np.hypot(x, y)
    if seas_k > 0:
        land = (land | (BAY[(Y.astype(int)) % H, (X.astype(int)) % W] < seas_k)) & (r > 0.15 + 0.3 * seas_k)
    nx, ny = -0.9 * bend * x, 0.9 * bend * y
    lit = (-nx * 0.5 - ny * 0.4 + 0.7) > 0.05
    order = np.argsort(yr.ravel())
    Xf, Yf, Lf, Lt, Rf = X.ravel(), Y.ravel(), land.ravel(), lit.ravel(), r.ravel()
    edge = (np.abs(x) > 0.96) | (np.abs(y) > 0.96)
    Ef = edge.ravel()
    for i in order:
        xi, yi = int(Xf[i]), int(Yf[i])
        if xi < -3 or xi >= W or yi < -3 or yi >= H: continue
        if chipcol: col = P["chipc"] if Lt[i] else P["chip2"]
        elif Ef[i]: col = P["rock"] if Lt[i] else P["rock2"]
        elif Lf[i]: col = P["s_land"] if Lt[i] else P["s_nland"]
        else: col = P["s_ocean"] if Lt[i] else P["s_night"]
        img[max(0, yi):max(0, yi + 3), max(0, xi):max(0, xi + 3)] = col


def shape_hook(img, t, k): saddle(img, 90, 140, 30 + 30 * k, t, rot=t * 0.3, bend=k)


def cp_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Bend", 0)) / 1.2)
    saddle(img, 90, 130, 60, t, rot=0.6 + t * 0.25, bend=0.2 + 0.8 * k)
    def ov(pil):
        chip(pil, "CHIP PLANET")
        if t > L("shape", "saddle.", -0.2): counter(pil, "SHAPE", "SADDLE", col="chipc")
    return img, ov, 0


def cp_size(t, d):
    img = canvas(); stars(img, t, 0.9)
    saddle(img, 80, 130, 60, t, rot=0.7, bend=1.0)
    simple_earth(img, 160, 70, 8, rot=t * 0.1)
    k1 = ease((t - L("size", "20,000", -0.2)) / 0.8)
    if k1 > 0: line(img, 20, 176, 20 + 120 * k1, 176, "yellow", dash=2)
    def ov(pil):
        chip(pil, "MEGA CHIP")
        ptext(pil, "REAL", 160, 84, "s_ocean", 8); ptext(pil, "EARTH", 160, 94, "s_ocean", 8)
        if k1 > 0.3: counter(pil, "ACROSS", "20,000+ KM", y=242, col="yellow")
        if t > L("size", "2,000", -0.2): ptext(pil, "THICK: 2,000 KM", W / 2, 272, "orange", 8)
    return img, ov, 0


def cp_center(t, d):
    img = canvas(); stars(img, t, 0.9)
    # side view of the saddle cross-section: a U curve
    k = ease((t - L("center", "curled-up", -0.3)) / max(1, d - 3.5))
    gy = 170 - 0.012 * (XX - 90) ** 2
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2"); put(img, grd & (gy < 100), "rock")
    dx = 90 + 75 * k; dy = 170 - 0.012 * (dx - 90) ** 2
    dude(img, dx, dy, t, walk=k > 0 and k < 1, lean=1)
    line(img, 90, 120, 90, 150, "yellow"); dot(img, 89, 149, "yellow"); dot(img, 91, 149, "yellow")
    def ov(pil):
        chip(pil, "UPHILL EDGES")
        ptext(pil, "GRAVITY", 90, 110, "yellow", 8)
        if k > 0.2: counter(pil, "EDGES", "ENDLESS HILLS", col="orange")
    return img, ov, 0


def cp_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "drain", -0.2)) / 1.6)
    saddle(img, 90, 130, 64, t, rot=0.7 + t * 0.1, bend=1.0, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "CENTER SEA", bg="navy")
        if k > 0.7: counter(pil, "OCEANS", "ONE ROUND SEA", col="blue")
    return img, ov, 0


def cp_wall(t, d):
    img = canvas("dsky"); dither(img, YY > 120, 0.5, "dsky2")
    k = ease((t - L("wall", "rise", -0.3)) / 1.0)
    top = 180 - 130 * k
    wall = (YY > top + 0.004 * (XX - 90) ** 2) & (YY < 180)
    shade_earth(img, wall, 90, 100, 90, spin=0.2, light=2.0); dither(img, wall & (YY < top + 14), 0.4, "haze")
    put(img, YY >= 180, "rock"); put(img, (YY >= 180) & (YY < 184), "s_land")
    dude(img, 90, 180, t)
    def ov(pil):
        chip(pil, "WALL IN THE SKY")
        if k > 0.5: ptext(pil, "FAR SIDE OF EARTH", 90, top + 30, "white", 8)
    return img, ov, 0


def cp_cliff(t, d):
    img = canvas(); stars(img, t, 1.0)
    top = 150; ex = 112
    rect(img, 0, top, ex, H, "rock")
    for y in range(top + 4, H, 7): rect(img, 0, y, ex, y + 2, "rock2")
    rect(img, 0, top, ex, top + 3, "s_land")
    k = ease((t - 0.2) / 1.4)
    dude(img, 30 + 76 * k, top, t, walk=k < 1)
    def ov(pil):
        chip(pil, "LOW EDGE")
        if t > L("cliff", "cliff,", -0.2): counter(pil, "DROP", "INTO SPACE", col="orange")
    return img, ov, 0


def cp_collapse_shape(img, t, k):
    saddle(img, 90, 128, 60 * (1 - 0.4 * k), t, rot=0.7 + k * 3, bend=1 - k)


def tube(img, x, y, w, h):
    rect(img, x, y, x + w, y + h, "can"); rect(img, x + w - 4, y, x + w, y + h, "can2")
    rect(img, x, y, x + w, y + 3, "metal"); rect(img, x + 3, y + 10, x + w - 3, y + 24, "white")


def cp_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "saddle", -0.2)
    if t < tr:
        saddle(img, 90, 130, 60, t, rot=t * 0.3); img[:] = img[..., [2, 0, 1]]
    else:
        ts = L("twist", "stack", -0.3)
        n = int(max(0, t - ts) * 8) if t > ts else 0
        for i in range(min(14, n)):
            saddle_chip(img, 90, 200 - i * 7, 26)
        if t < ts: saddle(img, 90, 130, 40, t, rot=t * 0.5, chipcol=True)
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "REAL ENGINEERING"):
            if t > L("twist", "stack", -0.3): counter(pil, "SADDLE CHIPS", "STACK PERFECTLY", y=252, col="chipc")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def saddle_chip(img, cx, cy, w):
    for dx in range(-w, w + 1):
        q = dx / w; y = cy + 4 * q * q
        rect(img, cx + dx, y - 2, cx + dx + 1, y + 2, "chipc" if dx < w * 0.5 else "chip2")


def cp_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    tube(img, 70, 90, 40, 110)
    if t > L("kicker", "ashes", -0.3):
        for i in range(5): twinkle(img, 60 + i * 15, 80 + 6 * math.sin(t * 3 + i), 1 if (int(t * 5) + i) % 2 else 0, "sglow")
    def ov(pil):
        chip(pil, "THE DESIGNER")
        if t > L("kicker", "Fredric", -0.2): counter(pil, "TUBE DESIGNER", "FREDRIC BAUR", col="yellow")
        if t > L("kicker", "buried", -0.3): ptext(pil, "BURIED IN ONE (2008)", W / 2, 272, "lgray", 8)
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "POTATO|CHIP?", "chipc", "chip?"), shape=cp_shape, size=cp_size, center=cp_center,
    oceans=cp_oceans, wall=cp_wall, cliff=cp_cliff,
    collapse=collapse_scene("collapse", "crunch", cp_collapse_shape, "TOO BENT", "CHIP"),
    twist=cp_twist, kicker=cp_kicker,
    outro=outro_scene(lambda img, t: saddle(img, 90, 150, 60, t, rot=t * 0.4))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", L("hook", "chip?", 0.15)), "crunch", 0))
    ev.append((g("shape", L("shape", "Bend", 0)), "creak", 0)); ev.append((g("shape", L("shape", "saddle.", -0.2)), "ding", 0))
    for i in range(6): ev.append((g("size", L("size", "20,000", -0.2) + i * 0.13), "tick", i))
    for i in range(8): ev.append((g("center", L("center", "curled-up", -0.3) + i * BEAT / 2), "step", i))
    ev.append((g("oceans", L("oceans", "drain", -0.2)), "drain", 0))
    ev.append((g("wall", L("wall", "rise", -0.3)), "riser", 1)); ev.append((g("wall", L("wall", "sky.", -0.2)), "thoom", 0))
    ev.append((g("cliff", L("cliff", "cliff,", -0.2)), "wind", 0))
    ev.append((g("collapse", L("collapse", "crunch", -0.25)), "rumble", 0))
    for i in range(4): ev.append((g("collapse", L("collapse", "crunch", -0.25) + i * 0.25), "crunch", i))
    for i in range(10): ev.append((g("twist", L("twist", "stack", -0.3) + i * 0.125), "tick", i))
    ev.append((g("kicker", L("kicker", "Fredric", -0.2)), "ding", 0)); ev.append((g("kicker", L("kicker", "buried", -0.3)), "chime", 1))
    return std_events(ev, "chip?")
