# Shared helpers for the "What if Earth was shaped like ___" videos. exec'd by each scenes.py inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), metal=(170, 175, 185), metal2=(120, 125, 140),
                 trunk=(110, 70, 45), glass=(20, 22, 30), lava=(255, 120, 30), lava2=(200, 50, 20),
                 moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240),
                 sglow=(255, 240, 150), heart=(230, 40, 80), heart2=(170, 20, 60), banana=(250, 220, 60),
                 banana2=(200, 160, 30), chipc=(240, 190, 90), chip2=(200, 140, 60), gem=(170, 230, 255),
                 gem2=(90, 170, 230), gem3=(230, 250, 255), virus=(120, 220, 140), virus2=(60, 150, 90),
                 bh=(8, 8, 12), disk=(255, 170, 60), can=(200, 40, 50), can2=(140, 25, 35)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM
LIGHTC = ["red", "green", "yellow", "blue", "pink"]


def chip(pil, txt, y=34, col="white", bg="black"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 6; x1 = (W + w) / 2 + 6; y0 = y - 5; y1 = y + 12
    d.rectangle([x0, y0, x1, y1], fill=C[bg]); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["white"])
    d.text((W / 2, y), txt, font=f, fill=C[col], anchor="mt")


def counter(pil, label, value, y=242, col="yellow", size=None):
    if size is None: size = 16 if len(value) <= 9 else 12
    ptext(pil, label, W / 2, y, "lgray", 8)
    ptext(pil, value, W / 2, y + 12, col, size)


def title(pil, word, col="yellow"):
    ptext(pil, "WHAT IF EARTH WAS A", W / 2, 14, "white", 8)
    words = word.split("|")
    for i, wd in enumerate(words):
        ptext(pil, wd, W / 2, 28 + 20 * i, col if i == len(words) - 1 else "white", 16 if len(wd) <= 9 else 12)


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


def moon_ball(img, cx, cy, r):
    put(img, disc_mask(cx, cy, r), "moonc")
    for ox, oy, cr in ((-0.3, -0.2, 0.25), (0.3, 0.3, 0.2)): put(img, disc_mask(cx + ox * r, cy + oy * r, cr * r), "moond")


def glitch(img, t, t0=0.68):
    if int(t * 30) % 11 == 0 and t > t0:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)


def shade_earth(img, m, cx, cy, s, spin=0.0, seas=None, ice=None, light=0.6, night=False, du=0.3, dv=0.45):
    """Paint Earth's surface inside any mask: continents mapped flat from screen position, lit from upper left."""
    if not m.any(): return m
    u = ((XX - cx) / s * du + 0.5 + spin) % 1.0; v = np.clip(0.5 + (YY - cy) / s * dv, 0, 1)
    lam = np.full((H, W), -1.0) if night else light - ((XX - cx) * 0.55 + (YY - cy) * 0.45) / s
    simple_surface(img, m, u, v, lam, seas=seas, ice=ice)
    return m


def seas_of(cx, cy, s, spin=0.0, du=0.3, dv=0.45):
    u = ((XX - cx) / s * du + 0.5 + spin) % 1.0; v = np.clip(0.5 + (YY - cy) / s * dv, 0, 1)
    iu = (u * LMW).astype(int) % LMW; iv = np.clip((v * LMH).astype(int), 0, LMH - 1)
    return ~LANDMAP[iv, iu]


def morph_hook(draw_shape, word, col="yellow", key="", stars_a=0.8):
    """Round Earth that pops into the shape on the key word."""
    def fn(t, d):
        img = canvas(); stars(img, t, stars_a)
        tt = L("hook", key, -0.1); k = ease((t - tt) / 0.35)
        if t < tt: simple_earth(img, 90, 140, 32, rot=t * 0.08)
        else: draw_shape(img, t, k)
        if 0 < t - tt < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
        def ov(pil): title(pil, word, col)
        return img, ov, (2 if 0 < t - tt < 0.3 else 0)
    return fn


def climb_scene(sid, start_word, air_word, chipt, label, value, high_col="rock"):
    """Side view: the tiny dude walks up a slope that rises out of the air into space."""
    def fn(t, d):
        img = canvas(); stars(img, t, 1.0)
        t0 = L(sid, start_word, -0.2); k = ease((t - t0) / max(1, d - t0 - 0.3))
        gy = 196 - np.maximum(0, XX - 20) ** 2 * 0.0078
        air = YY > gy - 26
        dither(img, air & (YY < gy), 0.5, "haze"); dither(img, air & (YY < gy - 16), 0.4, "navy")
        grd = YY > gy
        put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2")
        put(img, grd & (YY < 140), high_col); dither(img, grd & (YY < 140) & (YY > gy + 3), 0.3, "rock2"); put(img, grd & (YY < 80), "s_ice")
        dx = 14 + 100 * k; dy = 196 - max(0, dx - 20) ** 2 * 0.0078
        dude(img, dx, dy, t, walk=True, lean=1)
        def ov(pil):
            chip(pil, chipt)
            if t > L(sid, air_word, -0.4): ptext(pil, "AIR ENDS", 40, 150, "haze", 8); ptext(pil, "SPACE!", 60, 70, "white", 8)
            counter(pil, label, value, col="orange")
        return img, ov, 0
    return fn


def collapse_scene(sid, word, draw_shape, chipt, name):
    """Shape squashes back into a ball."""
    def fn(t, d):
        img = canvas(); stars(img, t, 0.8)
        t0 = L(sid, word, -0.25); k = ease((t - t0) / 1.2)
        if k < 0.85: draw_shape(img, t, k)
        else: simple_earth(img, 90, 128, 36, rot=t * 0.08)
        def ov(pil):
            chip(pil, chipt, bg="red")
            counter(pil, "SHAPE", name if k < 0.85 else "BALL", col="red" if k < 0.85 else "green")
        return img, ov, (2 if 0.05 < k < 0.85 else 0)
    return fn


def outro_scene(draw_shape, prompt=("WHAT SHAPE", "SHOULD EARTH BE?")):
    def fn(t, d):
        img = canvas(); stars(img, t * 2, 1.0)
        draw_shape(img, t)
        def ov(pil):
            ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
            ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
            if int(t * 3) % 2: ptext(pil, prompt[0], W / 2, 260, "pink", 8); ptext(pil, prompt[1], W / 2, 272, "pink", 8)
        return img, ov, 0
    return fn


def twist_ov(pil, t, tr, chipt):
    if t < tr: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24); return False
    chip(pil, chipt, bg="purple"); return True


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


def std_events(ev, hook_key):
    """Hook riser+hit, swishes on every cut, outro blips."""
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", L("hook", hook_key, -0.9)), "riser", 0)); ev.append((g("hook", L("hook", hook_key, -0.1)), "hit", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
