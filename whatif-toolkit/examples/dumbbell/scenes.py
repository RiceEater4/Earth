# "What if Earth was shaped like a dumbbell" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())
for k, v in dict(arro=(200, 120, 90), arro2=(150, 80, 60), kleo=(160, 155, 150), kleo2=(110, 105, 100)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)


def dumbbell(img, cx, cy, L_, r, t, ang=0.0, bar_w=4, snap=0.0):
    ax, ay = cx - L_ * math.cos(ang), cy - L_ * math.sin(ang)
    bx, by = cx + L_ * math.cos(ang), cy + L_ * math.sin(ang)
    if snap <= 0:
        for i in range(61):
            q = i / 60; put(img, disc_mask(ax + (bx - ax) * q, ay + (by - ay) * q, bar_w), "rock")
            put(img, disc_mask(ax + (bx - ax) * q, ay + (by - ay) * q - 1, bar_w * 0.5), "s_land")
    simple_earth(img, ax, ay, r, rot=t * 0.06)
    simple_earth(img, bx, by, r, rot=t * 0.06 + 0.5)
    return (ax, ay), (bx, by)


def shape_hook(img, t, k): dumbbell(img, 90, 140, 10 + 44 * k, 30 - 8 * k, t)


def db_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Split", 0)) / 1.0); kb = ease((t - L("shape", "bar.", -0.5)) / 0.5)
    if kb <= 0:
        simple_earth(img, 90 - 56 * k, 130, 36 - 12 * k, rot=t * 0.06); simple_earth(img, 90 + 56 * k, 130, 36 - 12 * k, rot=t * 0.06 + 0.5)
    else:
        dumbbell(img, 90, 130, 56, 24, t, ang=0.15 * math.sin(t))
    def ov(pil):
        chip(pil, "DUMBBELL PLANET")
        if kb > 0.5: ptext(pil, "BAR", 90, 112, "yellow", 8)
    return img, ov, 0


def db_bar(t, d):
    img = canvas(); stars(img, t, 0.9)
    put(img, disc_mask(-40, 150, 70), "s_land"); put(img, disc_mask(220, 150, 70), "s_land")
    rect(img, 20, 150, 160, 162, "rock"); rect(img, 20, 148, 160, 151, "s_land")
    ts = L("bar", "step,", -0.3)
    if t < ts: x = 90; dude(img, x, 148, t)
    else:
        q = (t - ts); x = 90 + min(60, 6 * q + 18 * q * q); dude(img, x, 148, t, lean=1)
    k = ease((t - L("bar", "pull", -0.2)) / 0.5)
    if k > 0:
        line(img, x - 6, 140, x - 20 * k - 6, 140, "yellow"); line(img, x + 6, 140, x + 20 * k + 6, 140, "yellow")
        dot(img, x - 20 * k - 5, 139, "yellow"); dot(img, x - 20 * k - 5, 141, "yellow"); dot(img, x + 20 * k + 5, 139, "yellow"); dot(img, x + 20 * k + 5, 141, "yellow")
    def ov(pil):
        chip(pil, "THE BAR")
        if t < ts and k > 0: counter(pil, "MIDDLE", "BALANCED", col="yellow")
        if t >= ts + 0.5: counter(pil, "ONE STEP", "SLIDE!", col="orange")
    return img, ov, 0


def db_weight(t, d):
    img = canvas(); stars(img, t, 0.8)
    dumbbell(img, 90, 150, 56, 26, t)
    k = ease((t - L("weight", "80%", -0.3)) / 0.5)
    scale(img, 34, 150 - 26 - 5, 0.5 - 0.15 * k, "green"); dude(img, 34, 150 - 26 - 8, t)
    def ov(pil):
        chip(pil, "SMALLER BALLS")
        if k > 0.3: counter(pil, "YOUR WEIGHT", "80%", col="green")
    return img, ov, 0


def db_sky(t, d):
    img = canvas("dsky"); dither(img, YY > 120, 0.5, "dsky2")
    k = ease((t - L("sky", "hang", -0.3)) / 0.8)
    simple_earth(img, 90, 96 - 40 * (1 - k), 38, rot=0.3)
    rect(img, 86, 132 - 40 * (1 - k), 95, 185, "rock"); rect(img, 86, 132 - 40 * (1 - k), 88, 185, "s_land")
    put(img, YY > 184, "s_land"); dither(img, YY > 190, 0.4, "s_land2")
    dude(img, 60, 184, t)
    def ov(pil):
        chip(pil, "ALWAYS THERE")
        if t > L("sky", "never", -0.2): counter(pil, "THE OTHER BALL", "NEVER MOVES", col="yellow")
    return img, ov, 0


def db_spin(t, d):
    img = canvas(); stars(img, t, 0.9)
    dumbbell(img, 90, 132, 52, 22, t, ang=t * 1.8)
    for i in range(8):
        a = t * 1.8 - 0.15 * i
        for s in (-1, 1): dot(img, 90 + s * 52 * math.cos(a), 132 + s * 52 * math.sin(a), "lgray")
    def ov(pil):
        chip(pil, "BATON SPIN")
        if t > L("spin", "end", -0.2): counter(pil, "SPINS", "END OVER END", col="yellow")
    return img, ov, 0


def db_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    tsn = L("collapse", "snap", -0.2); tsm = L("collapse", "smash", -0.4)
    if t < tsn: dumbbell(img, 90, 128, 56, 24, t)
    elif t < tsm:
        dumbbell(img, 90, 128, 56, 24, t, snap=1)
        rect(img, 56, 124, 80, 132, "rock"); rect(img, 100, 124, 124, 132, "rock")
    else:
        q = ease((t - tsm) / 0.5)
        if q < 1: simple_earth(img, 90 - 56 * (1 - q), 128, 24, rot=t * 0.06); simple_earth(img, 90 + 56 * (1 - q), 128, 24, rot=t * 0.06)
        else: simple_earth(img, 90, 128, 30, rot=t * 0.06)
    flash = 0 < t - tsm - 0.5 < 0.15
    if flash: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        chip(pil, "SNAP!" if t > tsn else "TOO THIN", bg="red")
        counter(pil, "PLANETS", "1" if t > tsm + 0.5 else "2", col="red" if t < tsm + 0.5 else "green")
    return img, ov, (3 if tsm + 0.4 < t < tsm + 0.9 else (1 if tsn < t < tsn + 0.2 else 0))


def kleo(img, cx, cy, t):
    for s in (-1, 1):
        put(img, disc_mask(cx + s * 30, cy, 18), "kleo")
    rect(img, cx - 30, cy - 9, cx + 31, cy + 9, "kleo")
    dither(img, (np.abs(XX - cx) < 48) & (np.abs(YY - cy) < 18) & (BAY < 0.25), 0.6, "kleo2")
    for i, (rr, sp) in enumerate(((62, 1.3), (80, 0.8))):
        a = t * sp + i * 2
        put(img, disc_mask(cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.35, 3), "lgray")


def db_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Kleopatra", -0.4)
    if t < tr:
        dumbbell(img, 90, 132, 52, 22, t); img[:] = img[..., [2, 0, 1]]
    else: kleo(img, 90, 132, t)
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "ASTEROID KLEOPATRA"):
            if t > L("twist", "dog", -0.2): counter(pil, "SHAPE", "DOG BONE", col="kleo")
            if t > L("twist", "moons.", -0.4): ptext(pil, "+ 2 TINY MOONS", W / 2, 272, "lgray", 8)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def db_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    cx, cy = 90, 130
    rr = lambda x, y, a, b: ((XX - x) / a) ** 2 + ((YY - y) / b) ** 2 <= 1
    m = rr(cx, cy - 20, 24, 18) | rr(cx, cy + 18, 32, 22)
    put(img, m, "arro"); dither(img, m & (BAY < 0.3), 0.6, "arro2")
    put(img, m & ((XX - cx) * 0.6 + (YY - cy) * 0.3 > 14) & _CHK, "arro2")
    q = ((t - L("kicker", "spacecraft", -0.2)) * 0.35) % 1 if t > L("kicker", "spacecraft", -0.2) else -1
    if q >= 0:
        px, py = -10 + 200 * q, 60 + 10 * q
        rect(img, px - 2, py - 2, px + 3, py + 3, "metal"); put(img, disc_mask(px + 4, py - 3, 3), "white")
    def ov(pil):
        chip(pil, "ARROKOTH, 2019")
        if t > L("kicker", "snowman.", -0.4): counter(pil, "LOOKS LIKE A", "SNOWMAN", col="arro")
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "DUMBBELL?", "yellow", "dumbbell?"), shape=db_shape, bar=db_bar, weight=db_weight,
    sky=db_sky, spin=db_spin, collapse=db_collapse, twist=db_twist, kicker=db_kicker,
    outro=outro_scene(lambda img, t: dumbbell(img, 90, 150, 52, 22, t, ang=0.3 * math.sin(t)))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("shape", L("shape", "Split", 0)), "whoosh", 0)); ev.append((g("shape", L("shape", "bar.", -0.5)), "thunk", 0))
    ev.append((g("bar", L("bar", "pull", -0.2)), "ding", 0)); ev.append((g("bar", L("bar", "step,", -0.3)), "zip", 0))
    ev.append((g("weight", L("weight", "80%", -0.3)), "blip", 4))
    ev.append((g("sky", L("sky", "hang", -0.3)), "thoom", 0))
    for i in range(6): ev.append((g("spin", 0.2 + i * 0.55), "swish", i))
    ev.append((g("collapse", L("collapse", "snap", -0.2)), "crunch", 0)); ev.append((g("collapse", L("collapse", "smash", 0.1)), "boom", 0))
    ev.append((g("twist", L("twist", "Kleopatra", -0.4)), "whoosh", 0)); ev.append((g("twist", L("twist", "moons.", -0.4)), "chime", 1))
    ev.append((g("kicker", L("kicker", "spacecraft", -0.2)), "beep", 0)); ev.append((g("kicker", L("kicker", "snowman.", -0.4)), "ding", 1))
    return std_events(ev, "dumbbell?")
