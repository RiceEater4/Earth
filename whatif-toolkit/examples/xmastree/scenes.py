# "What if Earth was a Christmas tree" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), trunk=(110, 70, 45), trunk2=(80, 50, 32), star=(255, 220, 40), star2=(255, 160, 20),
                 haze=(98, 170, 255), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240),
                 rock=(140, 110, 90), tgreen=(30, 140, 60), tgreen2=(20, 100, 45), cal=(240, 240, 235), calr=(220, 40, 50),
                 nsky=(16, 22, 50), nsky2=(30, 40, 80)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM
LIGHTC = ["red", "green", "yellow", "blue", "pink"]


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


def star(img, cx, cy, r, t=0.0):
    a = np.arctan2(YY - cy, XX - cx) + math.pi / 2; d = np.hypot(XX - cx, YY - cy)
    rr = r * (0.55 + 0.45 * np.abs(np.cos(a * 2.5)) ** 3)
    m = d <= rr; put(img, m, "star"); put(img, m & (d < r * 0.35), "white")
    put(img, m & ((XX - cx) + (YY - cy) > r * 0.3) & _CHK, "star2")
    if int(t * 4) % 2: dot(img, cx - r - 2, cy, "white"); dot(img, cx + r + 2, cy, "white"); dot(img, cx, cy - r - 2, "white")


def tree_geom(cx, base, h, w, tiers=4):
    """Mask of a tiered tree plus per-pixel tier fraction. Returns (mask, edge, half-width at row, top)."""
    top = base - h
    m = np.zeros((H, W), bool); edge = np.zeros((H, W), bool)
    for i in range(tiers):
        t0 = top + h * (i / tiers) * 0.85; t1 = top + h * ((i + 1) / tiers) + 2
        hw_top = w * (0.08 + 0.22 * i / tiers); hw_bot = w * (0.35 + 0.65 * (i + 1) / tiers) * 0.5 * 2 * 0.5 + w * 0.12 * i
        hw_bot = w * (0.3 + 0.7 * (i + 1) / tiers) / 2 * 2 * 0.5 + 0.0
        hw_bot = 0.5 * w * (0.35 + 0.65 * (i + 1) / tiers)
        q = np.clip((YY - t0) / max(1, t1 - t0), 0, 1)
        hw = hw_top + (hw_bot - hw_top) * q
        jag = 2.5 * (np.abs(((XX - cx) / 6) % 2 - 1))       # scalloped bottom edge
        mi = (YY >= t0) & (YY <= t1 - jag) & (np.abs(XX - cx) <= hw)
        if i == 0: mi &= (np.abs(XX - cx) <= (YY - top) * (hw_bot / max(1, t1 - top)) + 0.5)
        m |= mi
        edge |= mi & (YY > t1 - jag - 3)
    return m, edge, top


def tree_earth(img, cx, base, h, w, t=0.0, rot=None, night=0.0, seas_k=0.0, tiers=4, trunk=True, snow=True):
    m, edge, top = tree_geom(cx, base, h, w, tiers)
    if trunk: rect(img, cx - w * 0.06, base - 2, cx + w * 0.06 + 1, base + h * 0.07, "trunk"); rect(img, cx + w * 0.02, base - 2, cx + w * 0.06 + 1, base + h * 0.07, "trunk2")
    rot = t * 0.06 if rot is None else rot
    hw = np.maximum(1.0, (YY - top) / max(1, h) * w * 0.5)
    u = ((XX - cx) / hw * 0.25 + rot) % 1.0
    v = np.clip((YY - top) / h * 0.9 + 0.05, 0, 1)
    lam = (-(XX - cx) / hw * 0.8 + 0.35) if night <= 0 else np.full((H, W), -1.0)
    iu = (u * LMW).astype(int) % LMW; iv = np.clip((v * LMH).astype(int), 0, LMH - 1)
    orig = LANDMAP[iv, iu]                       # continent shapes become lakes: the tree stays mostly green
    seas = orig
    if seas_k > 0:
        band = (YY > top + h * 0.6) & (YY < top + h * 0.86)
        seas = (orig & (BAY > seas_k)) | (band & (BAY < seas_k * 1.2)) | (orig & band)
    simple_surface(img, m, u, v, lam, seas=seas)
    if snow: put(img, edge & (BAY < 0.75), "s_ice" if night <= 0 else "s_nice")
    return m, top


def moon_ball(img, cx, cy, r):
    put(img, disc_mask(cx, cy, r), "moonc")
    for ox, oy, cr in ((-0.3, -0.2, 0.25), (0.3, 0.3, 0.2), (0.2, -0.4, 0.12)): put(img, disc_mask(cx + ox * r, cy + oy * r, cr * r), "moond")
    put(img, disc_mask(cx, cy, r) & ((XX - cx) + (YY - cy) > r * 0.5) & _CHK, "moond")
    put(img, disc_mask(cx - r * 0.45, cy - r * 0.45, r * 0.18), "white")


def lights(img, m, t, cx, top, h, w, n_g=5):
    """Garland strings with blinking bulbs across the tree."""
    for g in range(n_g):
        y0 = top + h * (0.2 + 0.16 * g)
        for j in range(26):
            q = j / 25; x = cx - w * 0.5 + w * q
            y = y0 + 8 * math.sin(q * math.pi) + q * 6
            if 0 <= int(y) < H and 0 <= int(x) < W and m[int(y), int(x)]:
                if (j + g + int(t * 4)) % 3: dot(img, x, y, LIGHTC[(j + g) % 5]); dot(img, x + 1, y, LIGHTC[(j + g) % 5]); dot(img, x, y + 1, LIGHTC[(j + g) % 5])
                if (j + g + int(t * 4)) % 3 == 0: dot(img, x, y, "white")


# ---------------- scenes ----------------
def tree_t(): return L("hook", "tree?", -0.1)


def xt_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tt = tree_t()
    if t < tt: simple_earth(img, 90, 140, 30, rot=t * 0.08)
    else:
        k = ease((t - tt) / 0.35)
        tree_earth(img, 90, 178, 40 + 66 * k, 70 + 26 * k, t)
        if t - tt > 0.3: star(img, 90, 178 - (40 + 66 * k) - 3, 7, t)
    if 0 < t - tt < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 14, "white", 8)
        ptext(pil, "CHRISTMAS", W / 2, 28, "green", 16); ptext(pil, "TREE?", W / 2, 48, "red", 16)
    return img, ov, (2 if 0 < t - tt < 0.3 else 0)


def xt_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    m, top = tree_earth(img, 90, 184, 130, 110, t)
    star(img, 90, top - 4, 7, t)
    def ov(pil):
        chip(pil, "TREE PLANET", bg="dgreen")
        if t > L("shape", "layers", -0.2): counter(pil, "LAYERS OF BRANCHES", "4")
    return img, ov, 0


def xt_tip(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - 0.2) / max(1, L("tip", "high,", 0) - 0.2))
    base = 300; h = 250; w = 220
    haze = disc_mask(90, base - h * 0.25, 150)
    dither(img, haze, 0.35, "haze"); dither(img, haze & (np.hypot(XX - 90, YY - (base - h * 0.25)) > 140), 0.3, "white")
    m, top = tree_earth(img, 90, base, h, w, t, trunk=False)
    star(img, 90, top - 4, 6, t)
    ay = base - h * 0.25 - 150
    line(img, 0, ay, 180, ay, "haze", dash=3)
    km = int(25000 * k)
    def ov(pil):
        chip(pil, "SKY-HIGH TIP")
        ptext(pil, "AIR ENDS", 140, ay - 10, "haze", 8)
        counter(pil, "HEIGHT", f"{km:,} KM", col="yellow")
    return img, ov, 0


def xt_slopes(t, d):
    k = ease((t - L("slopes", "higher", -0.2)) / max(1, L("slopes", "cliffs.", 0.2) - L("slopes", "higher", -0.2)))
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    ang = math.radians(8 + 70 * k)
    x0, y0 = 90, 172
    grd = (YY - y0) > -(XX - x0) * math.tan(ang)
    put(img, grd, "tgreen"); dither(img, grd & (BAY < 0.3), 0.3, "tgreen2")
    surf = grd & ~np.roll(grd, 3, axis=0)
    put(img, surf, "s_ice")
    for i in range(7):
        xx = 20 + i * 24; yy = y0 - (xx - x0) * math.tan(ang)
        dot(img, xx, yy + 2, LIGHTC[i % 5])
    lean = int(round(-2 * k))
    dude(img, x0 - 3, y0 - 1, t, walk=True, lean=0)
    gx = x0 - 2
    line(img, gx + 12, 120, gx + 12, 140, "yellow"); dot(img, gx + 11, 139, "yellow"); dot(img, gx + 13, 139, "yellow")
    lab = "FLAT" if k < 0.3 else ("STEEP" if k < 0.75 else "CLIFF!")
    def ov(pil):
        chip(pil, "TILTING GROUND")
        ptext(pil, "GRAVITY", gx + 12, 110, "yellow", 8)
        counter(pil, "GROUND", lab, col="red" if k > 0.75 else "yellow")
    return img, ov, 0


def xt_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "slide", -0.2)) / 1.8)
    m, top = tree_earth(img, 90, 184, 130, 110, t, seas_k=k)
    star(img, 90, top - 4, 7, t)
    if 0.1 < k < 0.95:
        for i in range(14):
            q = (t * 1.2 + i / 14) % 1; x = 90 + (i - 7) * 5 * (0.5 + q); y = top + 20 + q * 70
            if 0 <= int(y) < H and m[int(y), int(np.clip(x, 0, W - 1))]: dot(img, x, y, "dsky2")
    def ov(pil):
        chip(pil, "OCEAN RING", bg="navy")
        counter(pil, "OCEANS", "DRAINING..." if k < 0.9 else "RING!", col="blue")
    return img, ov, 0


def xt_lights(t, d):
    img = canvas("void"); stars(img, t, 1.0)
    m, top = tree_earth(img, 90, 184, 130, 110, t, night=1.0)
    r2 = np.random.default_rng(3)
    k = ease((t - L("lights", "city", -0.2)) / 1.0)
    for i in range(int(90 * k)):
        x = 30 + r2.random() * 120; y = top + 15 + r2.random() * 110
        if m[int(y), int(x)] and (i + int(t * 3)) % 4: dot(img, x, y, "yellow" if i % 3 else "orange")
    if t > L("lights", "Christmas", -0.2): lights(img, m, t, 90, top, 130, 110)
    star(img, 90, top - 4, 7, t)
    def ov(pil):
        chip(pil, "CITY LIGHTS", bg="navy")
    return img, ov, 0


def xt_ornament(t, d):
    img = canvas(); stars(img, t, 0.9)
    m, top = tree_earth(img, 76, 184, 130, 110, t)
    lights(img, m, t, 76, top, 130, 110)
    star(img, 76, top - 4, 7, t)
    hx, hy = 132, 92
    k = ease((t - L("ornament", "hang", -0.2)) / 0.6)
    sw = 0.25 * math.sin(t * 2.2)
    ln_ = 14 + 18 * k
    mx, my = hx + ln_ * math.sin(sw), hy + ln_ * math.cos(sw)
    line(img, hx, hy, mx, my - 8, "lgray")
    rect(img, mx - 2, my - 10, mx + 3, my - 7, "gold" if "gold" in P else "yellow")
    moon_ball(img, mx, my + 3, 11)
    if int(t * 3) % 2: dot(img, mx - 4, my - 5, "white"); dot(img, mx - 5, my - 6, "white")
    def ov(pil):
        chip(pil, "MOON ORNAMENT")
    return img, ov, 0


def xt_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("collapse", "crush", -0.3); k = ease((t - t0) / 1.4)
    if k < 0.75:
        h = 130 * (1 - 0.6 * k); w = 110 * (1 - 0.3 * k)
        m, top = tree_earth(img, 90, 172 - 30 * k, h, w, t, trunk=k < 0.1)
        if t > L("collapse", "tall.", -0.2):
            for i in range(5):
                x = 70 + i * 10; line(img, x, top + 20 + i * 8, x + 6, top + 40 + i * 8, "s_dirt2")
    else:
        simple_earth(img, 90, 128, 36 * ease((k - 0.75) / 0.25) + 20 * (1 - ease((k - 0.75) / 0.25)) + 0, rot=t * 0.08)
    def ov(pil):
        chip(pil, "TOO TALL", bg="red")
        counter(pil, "SHAPE", "TREE" if k < 0.75 else "BALL", col="red" if k < 0.75 else "green")
    return img, ov, (2 if 0.05 < k < 0.8 else 0)


def mini_tree(img, x, y, col="tgreen"):
    dot(img, x, y - 3, col); rect(img, x - 1, y - 2, x + 2, y, col); dot(img, x, y, "trunk")


def xt_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    te = L("twist", "Earth", -0.1); cx, cy, er = 90, 128, 36
    simple_earth(img, cx, cy, er, rot=t * 0.06)
    if t < te: img[:] = img[..., [2, 0, 1]]
    else:
        k = ease((t - L("twist", "3", -0.3)) / 1.0)
        r2 = np.random.default_rng(9); n = 0
        land = np.all(np.abs(img - P["s_land"]) < 1, axis=-1)
        for i in range(260):
            x = cx + (r2.random() * 2 - 1) * er; y = cy + (r2.random() * 2 - 1) * er
            if i / 260 < k and land[int(y), int(x)]: mini_tree(img, x, y, "tgreen2" if i % 2 else "dgreen")
    if int(t * 30) % 11 == 0 and t >= te:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    val = 3.04 * ease((t - L("twist", "3", -0.3)) / 1.0)
    def ov(pil):
        if t < te: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "REAL TREES", bg="purple")
            counter(pil, "TREES ON EARTH", f"{val:.2f} TRILLION", y=244, col="green", size=12)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def xt_kicker(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    base = 172
    simple_ground(img, 0, W, base, H - base)
    td = L("kicker", "decorate", -0.2)
    k = ease((t - L("kicker", "400", -0.3)) / 1.2)
    n = int(422 * k)
    for i in range(n):
        x = 40 + (i % 34) * 4; y = 60 + (i // 34) * 8
        mini_tree(img, x, y)
        if t > td and i < int(422 * ease((t - td) / 2.5)) and i % 2 == 0: dot(img, x, y - 1, LIGHTC[i % 5])
    dude(img, 20, base, t, walk=False)
    days = int(422 * ease((t - td) / 2.5)) if t > td else 0
    def ov(pil):
        chip(pil, "TREES PER PERSON")
        if t > td: counter(pil, "ONE TREE A DAY", f"DAY {days}", col="green")
        else: counter(pil, "JUST FOR YOU", f"{n} TREES", col="green")
    return img, ov, 0


def xt_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    m, top = tree_earth(img, 90, 200, 140, 116, t)
    lights(img, m, t, 90, top, 140, 116)
    star(img, 90, top - 4, 8, t)
    snow(img, t, 40, 20)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 14, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 34, "white", 8)
        if t > L("outro", "merry", -0.2):
            c1, c2 = ("red", "green") if int(t * 3) % 2 else ("green", "red")
            ptext(pil, "MERRY", W / 2, 256, c1, 12); ptext(pil, "CHRISTMAS!", W / 2, 272, c2, 12)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=xt_hook, shape=xt_shape, tip=xt_tip, slopes=xt_slopes, oceans=xt_oceans,
          lights=xt_lights, ornament=xt_ornament, collapse=xt_collapse, twist=xt_twist, kicker=xt_kicker,
          outro=xt_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", tree_t() - 0.8), "riser", 0)); ev.append((g("hook", tree_t()), "hit", 0))
    ev.append((g("hook", tree_t() + 0.3), "chime", 1))
    for i in range(4): ev.append((g("shape", L("shape", "layers", -0.2) + i * 0.2), "pop", i))
    ev.append((g("tip", 0.2), "riser", 1)); ev.append((g("tip", L("tip", "air.", -0.2)), "whoosh", 0))
    for i in range(5): ev.append((g("slopes", L("slopes", "higher", -0.2) + i * 0.5), "tick", i))
    ev.append((g("slopes", L("slopes", "cliffs.", -0.1)), "thunk", 0))
    ev.append((g("oceans", L("oceans", "slide", -0.2)), "drain", 0))
    for i in range(10): ev.append((g("lights", L("lights", "Christmas", -0.2) + i * BEAT / 4), "blip", i))
    ev.append((g("ornament", L("ornament", "hang", -0.2)), "chime", 0)); ev.append((g("ornament", L("ornament", "ornament.", 0)), "sparkle", 0))
    ev.append((g("collapse", L("collapse", "crush", -0.3)), "rumble", 0))
    for i in range(4): ev.append((g("collapse", L("collapse", "crush", -0.3) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i in range(10): ev.append((g("twist", L("twist", "3", -0.3) + i * 0.1), "pop", i))
    for i in range(10): ev.append((g("kicker", L("kicker", "decorate", -0.2) + i * 0.25), "tick", i))
    ev.append((g("outro", L("outro", "merry", -0.2)), "chime", 1))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
