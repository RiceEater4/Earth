# "What if Earth was shaped like Earth" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), lace=(240, 240, 235), leather=(140, 80, 45), haum=(225, 225, 230), haum2=(170, 170, 185), sglow=(255, 240, 150), nova=(255, 140, 220), blood=(200, 30, 40), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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



def twinkle(img, x, y, s, col="white"):
    for i in range(-s, s + 1): dot(img, x + i, y, col); dot(img, x, y + i, col)


def oblate(img, cx, cy, r, flat=0.0, spin=0.0, light=(-0.5, -0.4, 0.75), bump=None):
    rx = r * (1 + flat); ry = r * (1 - flat)
    xs = (XX - cx) / rx; ys = (YY - cy) / ry
    if bump is not None:
        th = np.arctan2(ys, xs); b = bump(th); xs = xs / b; ys = ys / b
    m = xs ** 2 + ys ** 2 <= 1
    nz = np.sqrt(np.clip(1 - xs ** 2 - ys ** 2, 0, 1))
    lam = xs * light[0] + ys * light[1] + nz * light[2]
    u = (np.arcsin(np.clip(xs / np.maximum(np.sqrt(1 - np.clip(ys, -0.999, 0.999) ** 2), 1e-3), -1, 1)) / math.pi * 0.5 + 0.5 + spin) % 1
    v = np.clip(0.5 + np.arcsin(np.clip(ys, -1, 1)) / math.pi, 0, 1)
    simple_surface(img, m, u, v, lam)
    return m


def potato_bump(t, k):
    return lambda th: 1 + k * (0.09 * np.sin(3 * th + 0.5) + 0.07 * np.cos(5 * th + t * 0.3) + 0.05 * np.sin(2 * th - 1.0))


def shades(img, cx, cy, s):
    rect(img, cx - 9 * s, cy - 2 * s, cx - 1 * s, cy + 3 * s, "black"); rect(img, cx + 1 * s, cy - 2 * s, cx + 9 * s, cy + 3 * s, "black")
    rect(img, cx - 1 * s, cy - 2 * s, cx + 1 * s, cy - 1 * s, "black")
    dot(img, cx - 7 * s, cy - 1 * s, "white"); dot(img, cx + 3 * s, cy - 1 * s, "white")


# ---------------- scenes ----------------
def es_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    te = L("hook", "Earth?", -0.05)
    z = 1 + (0.25 * math.exp(-(t - te) * 6) if t > te else 0)
    simple_earth(img, 90, 140, int(34 * z), rot=t * 0.08)
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS", W / 2, 18, "white", 8)
        ptext(pil, "...EARTH?" if t > te else "...", W / 2, 34, "s_ocean" if t > te else "white", 16)
    return img, ov, (1 if 0 < t - te < 0.2 else 0)


def es_shock(t, d):
    img = canvas(); stars(img, t, 0.8)
    simple_earth(img, 90, 132, 40, rot=t * 0.08)
    if int(t * 4) % 2: rect(img, 0, 0, W, 3, "red"); rect(img, 0, H - 3, W, H, "red")
    tm = L("shock", "Mostly.", -0.1)
    def ov(pil):
        chip(pil, "BREAKING NEWS", bg="red")
        if t > L("shock", "round.", -0.2): counter(pil, "SHAPE", "ROUND-ISH" if t > tm else "ROUND", col="yellow")
        if t < L("shock", "round.", -0.2): ptext(pil, "SCIENTISTS ARE STUNNED", W / 2, 60, "lgray", 8)
    return img, ov, 0


def es_bulge(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("bulge", "bulges", -0.2)) / 0.8)
    oblate(img, 90, 130, 46, flat=0.12 * k, spin=t * 0.06)
    if k > 0.5:
        rx = 46 * (1 + 0.12 * k)
        for s in (-1, 1): line(img, 90 + s * (rx + 2), 130, 90 + s * (rx + 10), 130, "yellow")
        line(img, 90 - rx, 130, 90 + rx, 130, "yellow", dash=2)
    def ov(pil):
        chip(pil, "SPIN BULGE")
        if t > L("bulge", "43", -0.2): counter(pil, "EQUATOR", "+43 KM WIDER", y=242, col="yellow", size=12)
        if k > 0.5: ptext(pil, "(DRAWN WAY BIGGER)", W / 2, 60, "dgray", 8)
    return img, ov, 0


def es_peak(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, r, fl = 90, 128, 52, 0.12
    oblate(img, cx, cy, r, flat=fl, spin=0.1)
    rx = r * (1 + fl); ry = r * (1 - fl)
    a = math.radians(-62); ex, ey = cx + rx * 0.98 * math.cos(a) * 0.62, cy + ry * math.sin(a) * 1.02
    ex, ey = cx + (rx * math.cos(a)), cy + (ry * math.sin(a))
    for i in range(4): rect(img, ex - (4 - i) // 1, ey - i - 1, ex + (4 - i) + 1, ey - i, "s_ice" if i > 2 else "rock")
    chx, chy = cx + rx, cy
    for i in range(4): rect(img, chx + i, chy - (4 - i), chx + i + 1, chy + (4 - i), "s_ice" if i > 2 else "rock")
    k1 = ease((t - L("peak", "farthest", -0.3)) / 0.8); k2 = ease((t - L("peak", "Chimborazo,", -0.2)) / 0.8)
    dot(img, cx, cy, "white", 1)
    if k1 > 0: line(img, cx, cy, cx + (ex - cx) * k1, cy + (ey - 4 - cy) * k1, "pink")
    if k2 > 0: line(img, cx, cy, cx + (chx + 4 - cx) * k2, cy, "yellow")
    def ov(pil):
        chip(pil, "CHIMBORAZO WINS" if k2 > 0.5 else "FARTHEST POINT?")
        if k1 > 0.5: ptext(pil, "EVEREST", ex, ey - 14, "pink", 8); ptext(pil, "6,382 KM", 46, 230, "pink", 8)
        if k2 > 0.5: ptext(pil, "CHIMBORAZO", 140, cy + 12, "yellow", 8); ptext(pil, "6,384 KM", 134, 230, "yellow", 8)
    return img, ov, 0


def es_weight(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, r = 90, 140, 48
    simple_earth(img, cx, cy, r, rot=t * 0.06)
    k = ease((t - L("weight", "less", -0.2)) / 0.5)
    scale(img, cx, cy - r - 6, 0.5, "white"); dude(img, cx, cy - r - 9, t)
    scale(img, cx + r + 8, cy - 4, 0.5 - 0.15 * k, "green"); dude(img, cx + r + 8, cy - 7, t)
    def ov(pil):
        chip(pil, "WEIGH-IN")
        ptext(pil, "POLE", cx, cy - r - 30, "white", 8)
        if k > 0.3: ptext(pil, "EQUATOR", 150, cy + 10, "green", 8)
        if k > 0.3: counter(pil, "WEIGHT AT EQUATOR", "-0.5%", y=242, col="green")
    return img, ov, 0


def es_speed(t, d):
    img = canvas(); stars(img, t * 4, 0.9)
    simple_earth(img, 90, 330, 170, rot=t * 0.2)
    gy = 160
    for i in range(10):
        q = (t * 2.5 + i / 10) % 1; y = 60 + (i * 37) % 90
        line(img, 180 - q * 220, y, 200 - q * 220, y, "lgray")
    dude(img, 90, gy, t)
    rect(img, 93, gy - 4, 95, gy - 1, "s_ocean"); dot(img, 94, gy - 5, "white")
    kv = ease((t - L("speed", "1,600", -0.2)) / 1.0)
    def ov(pil):
        chip(pil, "SUPER CHILL")
        if kv > 0: counter(pil, "SPEED AT EQUATOR", f"{int(1670 * kv):,} KM/H", y=48, col="orange", size=12)
        if t > L("speed", "without", -0.2): ptext(pil, "FEELS: 0 KM/H", 90, 140, "white", 8)
    return img, ov, 0


def es_smooth(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("smooth", "Shrink", 0)) / 1.0)
    r = 44 - 30 * k
    simple_earth(img, 60 if k > 0.5 else 90 - 30 * k, 128, int(r), rot=t * 0.06)
    kb = ease((t - L("smooth", "Everest", -0.2)) / 0.5)
    if kb > 0:
        mx, my = 128, 120; mr = 30
        put(img, disc_mask(mx, my, mr + 2), "lgray"); put(img, disc_mask(mx, my, mr), "void")
        put(img, disc_mask(mx, my, mr) & (YY > my + 8), "s_land")
        dot(img, mx - 10, my + 7, "s_ice")
        if t > L("smooth", "sand.", -0.6):
            put(img, disc_mask(mx + 10, my + 3, 5 * kb), "sand"); put(img, disc_mask(mx + 9, my + 1, 2), "sand2")
        line(img, 60 + 14 * 0.7, 118, mx - mr, my, "lgray", dash=2)
    def ov(pil):
        chip(pil, "POOL BALL EARTH")
        if kb > 0.5: ptext(pil, "EVEREST", 112, 84, "white", 8)
        if t > L("smooth", "sand.", -0.4): ptext(pil, "SAND", 146, 154, "sand", 8); counter(pil, "EVEREST ON A POOL BALL", "0.04 MM", y=242, col="sand")
    return img, ov, 0


def es_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tg = L("twist", "gravity", -0.2); tp = L("twist", "Blow", -0.2)
    k = ease((t - tp) / 1.5)
    if t < tg:
        simple_earth(img, 90, 128, 44, rot=t * 0.06); img[:] = img[..., [2, 0, 1]]
    else:
        m = oblate(img, 90, 128, 44, spin=t * 0.06, bump=potato_bump(t, k))
        if k > 0:
            th = np.arctan2(YY - 128, XX - 90)
            val = 0.09 * np.sin(3 * th + 0.5) + 0.07 * np.cos(5 * th + t * 0.3) + 0.05 * np.sin(2 * th - 1.0)
            val = val + 0.05 * np.sin((XX + YY) / 9.0)
            cols = [("blue", -1, -0.05), ("s_ocean", -0.05, 0.0), ("green", 0.0, 0.05), ("yellow", 0.05, 0.1), ("red", 0.1, 1)]
            for c, lo, hi in cols:
                mm = m & (val >= lo) & (val < hi); dither(img, mm, 0.75 * k, c)
    if int(t * 30) % 11 == 0 and t > 0.68:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < tg: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "GRAVITY POTATO", bg="purple")
            if k > 0.3: counter(pil, "BUMPS BLOWN UP", "1000S X", y=244, col="yellow")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def es_kicker(t, d):
    img = canvas(); stars(img, t, 0.8)
    simple_earth(img, 90, 132, 42, rot=t * 0.06)
    tw = L("kicker", "You're", -0.3)
    if t > tw:
        k = ease((t - tw) / 0.4); shades(img, 90, 60 + (120 - 60) * k, 2)
    def ov(pil):
        chip(pil, "FINAL RESULTS")
        if t > L("kicker", "nothing", -0.2): counter(pil, "CHANGES", "0", col="green")
        if t > tw + 0.3: ptext(pil, "YOU'RE WELCOME", W / 2, 60, "yellow", 12)
    return img, ov, 0


def es_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    simple_earth(img, 90, 145, 50, rot=t * 0.1)
    shades(img, 90, 128, 2)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "COMMENT A", W / 2, 260, "pink", 8); ptext(pil, "WEIRD SHAPE!", W / 2, 272, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=es_hook, shock=es_shock, bulge=es_bulge, peak=es_peak, weight=es_weight,
          speed=es_speed, smooth=es_smooth, twist=es_twist, kicker=es_kicker, outro=es_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    te = L("hook", "Earth?", -0.05)
    ev.append((g("hook", te - 1.0), "riser", 0)); ev.append((g("hook", te), "bonk", 0)); ev.append((g("hook", te + 0.3), "cricket", 0))
    ev.append((g("shock", 0.05), "alarm", 0)); ev.append((g("shock", L("shock", "round.", -0.2)), "ding", 0))
    ev.append((g("shock", L("shock", "Mostly.", -0.1)), "down", 0))
    ev.append((g("bulge", L("bulge", "bulges", -0.2)), "wobble", 0)); ev.append((g("bulge", L("bulge", "43", -0.2)), "ding", 1))
    ev.append((g("peak", L("peak", "farthest", -0.3)), "zip", 0)); ev.append((g("peak", L("peak", "Chimborazo,", -0.2)), "zip", 1))
    ev.append((g("peak", L("peak", "Chimborazo,", 0.6)), "chime", 1))
    ev.append((g("weight", L("weight", "less", -0.2)), "blip", 0))
    for i in range(6): ev.append((g("speed", 0.2 + i * 0.6), "whoosh", i))
    ev.append((g("smooth", L("smooth", "Shrink", 0)), "down", 1)); ev.append((g("smooth", L("smooth", "Everest", -0.2)), "pop", 0))
    ev.append((g("smooth", L("smooth", "sand.", -0.6)), "pop", 3))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "Blow", -0.2)), "wobble", 1))
    ev.append((g("kicker", L("kicker", "nothing", -0.2)), "ding", 0)); ev.append((g("kicker", L("kicker", "You're", -0.4)), "scratch", 0))
    ev.append((g("kicker", L("kicker", "You're", -0.1)), "sparkle", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
