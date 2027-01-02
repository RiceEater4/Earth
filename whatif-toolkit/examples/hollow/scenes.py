# "What if Earth was hollow" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())


def hollow(img, cx, cy, r, t, th=0.12, core=0.0, cut=1.0, a0=-0.35, a1=1.25):
    """Earth with a wedge cut out, showing a thin shell and (optionally) a shrinking core."""
    simple_earth(img, cx, cy, r, rot=t * 0.06)
    if cut <= 0: return
    ang = np.arctan2(YY - cy, XX - cx); d = np.hypot(XX - cx, YY - cy)
    wedge = (ang > a0) & (ang < a0 + (a1 - a0) * cut) & (d <= r)
    put(img, wedge, "bh"); dither(img, wedge & (d < r * (1 - th)), 0.15, "navy")
    put(img, wedge & (d > r * (1 - th)), "rock"); put(img, wedge & (d > r * (1 - th * 0.3)), "s_land")
    dither(img, wedge & (d > r * (1 - th)) & (d < r * (1 - th * 0.6)), 0.5, "rock2")
    if core > 0:
        put(img, wedge & (d < r * 0.85 * core), "lava2"); put(img, wedge & (d < r * 0.5 * core), "lava"); put(img, wedge & (d < r * 0.25 * core), "yellow")


def shape_hook(img, t, k): hollow(img, 90, 140, 32 + 10 * k, t, cut=k)


def hl_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Scoop", 0)) / 1.2)
    hollow(img, 90, 132, 56, t, core=1 - k, cut=1.0)
    def ov(pil):
        chip(pil, "SCOOPED OUT")
        if t > L("shape", "shell", -0.2): ptext(pil, "THIN SHELL", 136, 178, "yellow", 8)
        if k > 0.9: ptext(pil, "EMPTY!", 112, 118, "white", 8)
    return img, ov, 0


def hl_outside(t, d):
    img = canvas(); stars(img, t, 0.8)
    hollow(img, 90, 150, 56, t)
    k = ease((t - L("outside", "lighter,", -0.2)) / 0.6)
    scale(img, 90, 150 - 56 - 5, 0.5 - 0.35 * k, "green"); dude(img, 90, 150 - 56 - 8, t)
    def ov(pil):
        chip(pil, "OUTSIDE")
        if k > 0.3: counter(pil, "YOUR WEIGHT", "WAY LESS", col="green")
    return img, ov, 0


def hl_inside(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, r = 90, 132, 64
    hollow(img, cx, cy, r, t, a0=-3.3, a1=3.3)
    tf = L("inside", "float.", -0.3)
    y = cy + (0 if t > tf else 30 * (1 - ease(t / max(0.1, tf))))
    dude(img, cx + 4 * math.sin(t * 1.5), y + 3 * math.sin(t * 2), t)
    if t > L("inside", "pull", -0.2):
        for i in range(8):
            a = i * math.pi / 4 + t * 0.3; L1 = 20 + 4 * math.sin(t * 4)
            x0, y0 = cx + 48 * math.cos(a), cy + 48 * math.sin(a)
            line(img, x0, y0, x0 - (L1) * math.cos(a) * 0.5, y0 - L1 * math.sin(a) * 0.5, "yellow")
    def ov(pil):
        chip(pil, "WEIGHTLESS!" if t > tf else "INSIDE")
        if t > L("inside", "cancels", -0.2): counter(pil, "TOTAL PULL", "0", col="yellow")
    return img, ov, 0


def hl_newton(t, d):
    img = canvas(); stars(img, t, 0.8)
    # open book + falling apple
    rect(img, 40, 120, 90, 160, "white"); rect(img, 90, 120, 140, 160, "lgray"); rect(img, 89, 118, 91, 162, "trunk")
    for i in range(5): line(img, 46, 128 + i * 6, 84, 128 + i * 6, "dgray"); line(img, 96, 128 + i * 6, 134, 128 + i * 6, "dgray")
    q = (t * 0.8) % 1; ay = 60 + 50 * q * q
    put(img, disc_mask(150, ay, 5), "red"); dot(img, 150, ay - 6, "green"); dot(img, 151, ay - 7, "green")
    put(img, disc_mask(115, 140, 12) & ~disc_mask(115, 140, 9), "heart2")
    def ov(pil):
        chip(pil, "ISAAC NEWTON")
        ptext(pil, "1687", 65, 106, "yellow", 8)
        if t > L("newton", "shell", -0.3): counter(pil, "IT'S CALLED THE", "SHELL THEOREM", col="yellow")
    return img, ov, 0


def hl_float(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, r = 90, 132, 64
    hollow(img, cx, cy, r, t, a0=-3.3, a1=3.3)
    k = ease((t - L("float", "drift", -0.2)) / max(1, d - 1.5))
    x = cx - 50 + 100 * k
    line(img, cx - 50, cy, x, cy, "lgray", dash=2)
    dude(img, x, cy + 3 * math.sin(t * 2), t)
    def ov(pil):
        chip(pil, "DRIFT ACROSS")
        if t > L("float", "thousands", -0.2): counter(pil, "DISTANCE", "1000S OF KM", col="yellow")
    return img, ov, 0


def hl_sky(t, d):
    img = canvas("bh")
    cx, cy = 90, 140
    dd = np.hypot(XX - cx, YY - cy); ang = np.arctan2(YY - cy, XX - cx)
    k = ease((t - L("sky", "sky", -0.3)) / 1.0)
    ring = dd > 120 - 40 * k
    u = (ang / (2 * math.pi) + t * 0.02) % 1; v = np.clip(0.3 + (dd - 80) / 200, 0, 1)
    simple_surface(img, ring, u, v, np.full((H, W), 1.0))
    dither(img, ~ring & (dd > 70), 0.25, "haze")
    dude(img, cx + 3 * math.sin(t), cy + 3 * math.cos(t * 1.3), t)
    def ov(pil):
        chip(pil, "GROUND SKY")
        if k > 0.5: ptext(pil, "GROUND", 90, 60, "white", 8); ptext(pil, "GROUND", 30, 140, "white", 8); ptext(pil, "GROUND", 150, 140, "white", 8)
    return img, ov, 0


def hl_collapse_shape(img, t, k):
    r = 56 - 18 * k
    hollow(img, 90, 128, r, t, th=0.12 + 0.88 * k)
    if k > 0.05:
        for i in range(6):
            a = i * 1.05 + 0.3; line(img, 90 + r * math.cos(a), 128 + r * math.sin(a), 90 + r * 0.6 * math.cos(a + 0.2), 128 + r * 0.6 * math.sin(a + 0.2), "rock2")


def hl_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "1692,", -0.3)
    if t < tr:
        hollow(img, 90, 132, 50, t); img[:] = img[..., [2, 0, 1]]
    else:
        cx, cy = 90, 140
        for i, (r, c) in enumerate(((60, "s_land"), (44, "rock"), (30, "sand"), (16, "lava"))):
            put(img, disc_mask(cx, cy, r) & ~disc_mask(cx, cy, r - 4), c)
        k = ease((t - tr) / 2)
        hx = 170 - 160 * ((t - tr) * 0.25 % 1)
        put(img, disc_mask(hx, 66, 3), "white")
        for j in range(1, 18): dot(img, hx + j * 1.5, 66 - j * 0.3, "gem" if j % 2 else "white")
        if t > L("twist", "life.", -0.3):
            for i in range(3): dude(img, cx - 20 + i * 20, cy + 30 - 4, t)
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "1692"):
            if t > L("twist", "Edmond", -0.2): counter(pil, "HOLLOW EARTH BY", "EDMOND HALLEY", col="yellow")
            if t > L("twist", "comet", -0.2): ptext(pil, "HALLEY'S COMET", 100, 76, "gem", 8)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def hl_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    cx, cy, r = 90, 140, 44
    simple_earth(img, cx, cy, r, rot=t * 0.05, light=(0, 0, -1))
    k = ease((t - L("kicker", "glowing", -0.2)) / 1.0)
    for pole in (-1, 1):
        for i in range(14):
            x = cx - 26 + i * 4; amp = 10 + 6 * math.sin(t * 3 + i)
            y0 = cy + pole * (r - 4)
            for j in range(int(amp * k)):
                dot(img, x + 2 * math.sin(t * 2 + i + j * 0.3), y0 - pole * 0 + pole * (-j), "green" if j < amp * 0.6 else "pink")
    def ov(pil):
        chip(pil, "NORTHERN LIGHTS?")
        if t > L("kicker", "northern", -0.3): counter(pil, "HALLEY'S GUESS", "GAS FROM INSIDE", col="green")
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "HOLLOW?", "yellow", "hollow?"), shape=hl_shape, outside=hl_outside, inside=hl_inside,
    newton=hl_newton, float=hl_float, sky=hl_sky,
    collapse=collapse_scene("collapse", "crush", hl_collapse_shape, "CAN'T HOLD UP", "SHELL"),
    twist=hl_twist, kicker=hl_kicker,
    outro=outro_scene(lambda img, t: hollow(img, 90, 150, 54, t))).items()}
SCENES_TITLE = None


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("shape", L("shape", "Scoop", 0)), "slosh", 0)); ev.append((g("shape", L("shape", "shell", -0.2)), "ding", 0))
    ev.append((g("outside", L("outside", "lighter,", -0.2)), "blip", 4))
    ev.append((g("inside", L("inside", "float.", -0.3)), "shimmer", 0)); ev.append((g("inside", L("inside", "cancels", -0.2)), "chime", 1))
    ev.append((g("newton", 0.3), "pop", 0)); ev.append((g("newton", L("newton", "shell", -0.3)), "ding", 1))
    ev.append((g("float", L("float", "drift", -0.2)), "whoosh", 0))
    ev.append((g("sky", L("sky", "sky", -0.3)), "riser", 1))
    ev.append((g("collapse", L("collapse", "crush", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "crush", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "1692,", -0.3)), "ding", 0)); ev.append((g("twist", L("twist", "comet", -0.2)), "sparkle", 0))
    ev.append((g("kicker", L("kicker", "glowing", -0.2)), "shimmer", 0)); ev.append((g("kicker", L("kicker", "northern", -0.3)), "chime", 1))
    return std_events(ev, "hollow?")
