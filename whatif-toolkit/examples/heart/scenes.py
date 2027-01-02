# "What if Earth was shaped like a heart" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())
for k, v in dict(pluto=(210, 170, 130), pluto2=(150, 100, 70), plice=(245, 235, 225)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)


def heart_mask(cx, cy, s, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    X = ((XX - cx) * ca + (YY - cy) * sa) / s; Y = -(-(XX - cx) * sa + (YY - cy) * ca) / s + 0.15
    return (X ** 2 + Y ** 2 - 1) ** 3 - X ** 2 * Y ** 3 <= 0


def heart_earth(img, cx, cy, s, t, seas_k=0.0, night=False, ang=0.0):
    m = heart_mask(cx, cy, s, ang)
    seas = None
    if seas_k > 0:
        d = np.hypot(XX - cx, YY - cy - s * 0.1)
        seas = (seas_of(cx, cy, s, t * 0.04) & (BAY > seas_k) & (d < s * 0.7)) | (d < s * (0.12 + 0.25 * seas_k))
    shade_earth(img, m, cx, cy, s, spin=t * 0.04, seas=seas, night=night)
    return m


def shape_hook(img, t, k): heart_earth(img, 90, 140, 30 + 20 * k, t)


def beat(t): return 1 + 0.04 * max(0, math.sin(t * 2 * math.pi * 108 / 60)) ** 8


def ht_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Squish", 0)) / 1.0)
    heart_earth(img, 90, 132, (44 + 14 * k) * beat(t), t)
    def ov(pil):
        chip(pil, "HEART PLANET", bg="heart2")
        if t > L("shape", "bumps", -0.2): ptext(pil, "BUMP", 52, 64, "yellow", 8); ptext(pil, "BUMP", 128, 64, "yellow", 8)
        if t > L("shape", "point", -0.2): ptext(pil, "POINT", 90, 196, "yellow", 8) if False else ptext(pil, "POINT", 140, 176, "yellow", 8)
    return img, ov, 0


def ht_dip(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - L("dip", "valley", -0.3)) / 1.0)
    gy = 60 + (140 * k) * np.exp(-((XX - 90) / 26.0) ** 2) + 0.004 * (XX - 90) ** 2
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2"); put(img, grd & (YY > 200), "rock")
    vy = 60 + 140 * k
    dude(img, 90, vy, t)
    def ov(pil):
        chip(pil, "MEGA VALLEY")
        if k > 0.6: counter(pil, "VALLEY DEPTH", "1000S OF KM", col="orange")
    return img, ov, 0


def ht_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "slide", -0.2)) / 1.6)
    heart_earth(img, 90, 132, 58 * beat(t), t, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "HEART LAKE", bg="navy")
        if k > 0.7: counter(pil, "OCEANS", "ONE BIG LAKE", col="blue")
    return img, ov, 0


def ht_bumps(t, d):
    img = canvas(); stars(img, t, 0.8)
    heart_earth(img, 90, 140, 60, t)
    k = ease((t - L("bumps", "Moon.", -0.6)) / 0.6)
    if k > 0:
        moon_ball(img, 160, 70, 14 * k)
        for bx in (56, 124):
            put(img, disc_mask(bx, 110, 24) & ~disc_mask(bx, 110, 22), "yellow")
    def ov(pil):
        chip(pil, "HUGE BUMPS")
        if k > 0.5: ptext(pil, "MOON", 160, 90, "lgray", 8); counter(pil, "EACH BUMP IS WIDER THAN", "THE MOON", col="yellow")
    return img, ov, 0


def ht_sunset(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("sunset", "dark.", -1.2)) / 1.2)
    sun(img, 20, 150 + 100 * k, 9, t)
    m = heart_earth(img, 90, 120, 56, t, night=k > 0.5)
    if k > 0.5:
        put(img, m & (YY > 120 + 56 * 0.95), "sglow"); dither(img, m & (YY > 120 + 56 * 0.8) & (YY <= 120 + 56 * 0.95), 0.5, "yellow")
    def ov(pil):
        chip(pil, "LAST LIGHT", bg="navy")
        if k > 0.5: ptext(pil, "STILL SUNNY!", 140, 160, "yellow", 8)
    return img, ov, 0


def ht_collapse_shape(img, t, k):
    s = 58 * (1 - 0.35 * k)
    heart_earth(img, 90, 128, s, t, ang=0.3 * math.sin(k * 10) * k)
    put(img, disc_mask(90, 128, 36 * k) & ~heart_mask(90, 128, s), "s_ocean") if k > 0.6 else None


def pluto(img, cx, cy, r, t, tilt=0.0):
    m = disc_mask(cx, cy, r); put(img, m, "pluto")
    dither(img, m & (BAY < 0.3), 0.6, "pluto2")
    ca, sa = math.cos(tilt), math.sin(tilt)
    X = ((XX - cx) * ca + (YY - cy) * sa) / (r * 0.38); Y = -(-(XX - cx) * sa + (YY - cy) * ca - r * 0.15) / (r * 0.38) + 0.15
    hm = m & ((X ** 2 + Y ** 2 - 1) ** 3 - X ** 2 * Y ** 3 <= 0)
    put(img, hm, "plice")
    put(img, m & ((XX - cx) * 0.7 + (YY - cy) * 0.5 > r * 0.45) & _CHK, "pluto2")
    return m


def ht_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tp = L("twist", "2015,", -0.3)
    if t < tp:
        heart_earth(img, 90, 132, 56 * beat(t), t); img[:] = img[..., [2, 0, 1]]
    else:
        pluto(img, 90, 132, 48, t)
        q = ((t - tp) * 0.3) % 1; px, py = -20 + 220 * q, 60 + 20 * q
        rect(img, px - 2, py - 2, px + 3, py + 3, "metal"); put(img, disc_mask(px + 4, py - 3, 3), "white"); line(img, px - 6, py, px + 6, py, "lgray")
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tp, "PLUTO, 2015"):
            if t < tp + 3.5: ptext(pil, "NEW HORIZONS", int(-20 + 220 * (((t - tp) * 0.3) % 1)), 74, "white", 8)
            if t > L("twist", "heart-shaped", -0.3): counter(pil, "PLUTO'S", "ICE HEART", col="plice")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def ht_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - L("kicker", "tipped", -0.3)) / 1.2)
    pluto(img, 90, 132, 48, t, tilt=1.2 * k)
    if k > 0:
        for i in range(10):
            a = -1.2 + 1.3 * k * i / 9; dot(img, 90 + 60 * math.cos(a - 1.5), 132 + 60 * math.sin(a - 1.5), "yellow")
    def ov(pil):
        chip(pil, "HEAVY HEART")
        if k > 0.4: counter(pil, "PLUTO", "TIPPED OVER", col="yellow")
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "HEART?", "heart", "heart?"), shape=ht_shape, dip=ht_dip,
    point=climb_scene("point", "tallest", "air", "THE POINT", "TALLEST", "MOUNTAIN EVER"),
    oceans=ht_oceans, bumps=ht_bumps, sunset=ht_sunset,
    collapse=collapse_scene("collapse", "squeeze", ht_collapse_shape, "TOO FANCY", "HEART"),
    twist=ht_twist, kicker=ht_kicker,
    outro=outro_scene(lambda img, t: heart_earth(img, 90, 150, 54 * beat(t), t))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", L("hook", "heart?", 0.2)), "sparkle", 0))
    for w in ("bumps", "point"): ev.append((g("shape", L("shape", w, -0.2)), "pop", 0))
    ev.append((g("dip", L("dip", "valley", -0.3)), "down", 0)); ev.append((g("dip", L("dip", "deep.", -0.2)), "thoom", 0))
    for i in range(8): ev.append((g("point", L("point", "tallest", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("point", L("point", "air", -0.4)), "wind", 0))
    ev.append((g("oceans", L("oceans", "slide", -0.2)), "drain", 0))
    ev.append((g("bumps", L("bumps", "Moon.", -0.6)), "ding", 0))
    ev.append((g("sunset", L("sunset", "dark.", -1.2)), "down", 1)); ev.append((g("sunset", L("sunset", "dark.", -0.3)), "shimmer", 0))
    ev.append((g("collapse", L("collapse", "squeeze", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "squeeze", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "2015,", -0.3)), "beep", 0)); ev.append((g("twist", L("twist", "heart-shaped", -0.3)), "chime", 1))
    ev.append((g("kicker", L("kicker", "tipped", -0.3)), "wobble", 0)); ev.append((g("kicker", L("kicker", "over.", -0.2)), "thunk", 0))
    return std_events(ev, "heart?")
