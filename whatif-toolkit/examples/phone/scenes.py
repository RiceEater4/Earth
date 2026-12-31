# "What if Earth was a phone" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), lace=(240, 240, 235), leather=(140, 80, 45), haum=(225, 225, 230), haum2=(170, 170, 185), sglow=(255, 240, 150), nova=(255, 140, 220), blood=(200, 30, 40), metal=(170, 175, 185), metal2=(120, 125, 140), bed=(90, 110, 200), bed2=(230, 230, 240), phone=(40, 40, 50), trunk=(110, 70, 45), glass=(20, 22, 30), lens=(60, 70, 110), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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






def ph_mask(cx, cy, w, h, rot=0.0, sx=1.0, sy=1.0, dy=0):
    ca, sa = math.cos(rot), math.sin(rot)
    X = XX - cx; Y = YY - cy - dy
    xr = (X * ca + Y * sa) / max(sx, 0.04); yr = (-X * sa + Y * ca) / max(sy, 0.04)
    rr = min(w, h) * 0.18
    qx = np.maximum(np.abs(xr) - (w / 2 - rr), 0); qy = np.maximum(np.abs(yr) - (h / 2 - rr), 0)
    return (np.hypot(qx, qy) <= rr), xr, yr


def phone_earth(img, cx, cy, w, h, rot=0.0, sx=1.0, sy=1.0, thick=0, back=False, seas_k=0.0, spin=0.0, bar=True):
    if thick > 0:
        for j in range(int(thick), 0, -1):
            m2, _, _ = ph_mask(cx, cy, w, h, rot, sx, sy, dy=j); put(img, m2, "metal" if j % 3 else "metal2")
    m, xr, yr = ph_mask(cx, cy, w, h, rot, sx, sy)
    if not m.any(): return m
    put(img, m, "glass")
    inner = m & (np.abs(xr) < w / 2 - 3) & (np.abs(yr) < h / 2 - 3)
    u = (xr / w * 0.5 + 0.5 + spin + (0.5 if back else 0)) % 1.0; v = np.clip(0.5 + yr / h * 0.8, 0, 1)
    seas = None
    if seas_k > 0:
        iu = (u * LMW).astype(int) % LMW; iv = np.clip((v * LMH).astype(int), 0, LMH - 1)
        d = np.hypot(xr / w, yr / h)
        seas = (~LANDMAP[iv, iu] & (BAY > seas_k)) | (d < 0.1 + 0.18 * seas_k)
    simple_surface(img, inner, u, v, np.full((H, W), 1.0), seas=seas)
    if seas_k > 0:
        corner = inner & (np.hypot(xr / w, yr / h) > 0.5) & (BAY < seas_k); put(img, corner, "rock")
    if not back and bar and sy > 0.5:
        put(img, inner & (yr < -h / 2 + 3 + 4 * sy) , "glass")
        put(img, inner & (np.abs(xr) < w * 0.1) & (yr < -h / 2 + 3 + 6 * sy), "black")
    if back:
        for ox, oy in ((-0.25, -0.38), (-0.25, -0.24), (-0.1, -0.31)):
            mm = m & (np.hypot(xr - ox * w, yr - oy * h) < w * 0.07); put(img, mm, "lens")
            put(img, mm & (np.hypot(xr - ox * w, yr - oy * h) < w * 0.035), "black")
    return m


# ---------------- scenes ----------------
def ph_t(): return L("hook", "phone?", -0.1)


def ph_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tt = ph_t(); k = ease((t - tt) / 0.35)
    if t < tt: simple_earth(img, 90, 135, 34, rot=t * 0.08)
    else: phone_earth(img, 90, 135, 50 + 20 * k, 50 + 70 * k, spin=t * 0.04)
    if 0 < t - tt < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 18, "white", 8)
        ptext(pil, "PHONE?", W / 2, 34, "s_ocean", 16)
        if t > tt + 0.3: ptext(pil, "12:00", 70, 82, "white", 8)
    return img, ov, (2 if 0 < t - tt < 0.3 else 0)


def ph_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    tl = math.sin(t * 0.9) * 0.5 + 0.5
    phone_earth(img, 90, 128, 70, 120, rot=0.15 * math.sin(t * 0.7), sy=1 - 0.55 * tl, thick=int(2 + 8 * tl), spin=t * 0.04)
    def ov(pil):
        chip(pil, "PHONE PLANET")
        if t > L("shape", "screen", -0.2): ptext(pil, "SCREEN SIDE", W / 2, 60, "yellow", 8)
    return img, ov, 0


def ph_size(t, d):
    img = canvas(); stars(img, t, 0.9)
    phone_earth(img, 70, 120, 66, 140, spin=t * 0.03)
    simple_earth(img, 150, 120, 12, rot=t * 0.1)
    k1 = ease((t - L("size", "35,000", -0.2)) / 0.8)
    if k1 > 0: line(img, 110, 50, 110, 50 + 140 * k1, "yellow", dash=2)
    def ov(pil):
        chip(pil, "GIANT PHONE")
        ptext(pil, "REAL", 150, 138, "s_ocean", 8); ptext(pil, "EARTH", 150, 148, "s_ocean", 8)
        if k1 > 0.3: counter(pil, "TALL", "35,000 KM", y=226, col="yellow", size=12)
        if t > L("size", "2,000", -0.2): ptext(pil, "THICK: 2,000 KM", W / 2, 256, "orange", 8)
    return img, ov, 0


def ph_corners(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("corners", "corners", -0.2)) / max(1, d - L("corners", "corners", -0.2) - 0.3))
    gy = 196 - np.maximum(0, XX - 20) ** 2 * 0.0078
    air = YY > gy - 26 - 0 * XX
    dither(img, air & (YY < gy), 0.5, "haze"); dither(img, air & (YY < gy - 16), 0.4, "navy")
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2")
    put(img, grd & (YY < 140), "rock"); dither(img, grd & (YY < 140) & (YY > gy + 3), 0.3, "rock2"); put(img, grd & (YY < 80), "s_ice")
    dx = 14 + 100 * k; dy = 196 - max(0, dx - 20) ** 2 * 0.0078
    dude(img, dx, dy, t, walk=True, lean=1)
    def ov(pil):
        chip(pil, "CORNER PEAKS")
        if t > L("corners", "rising", -0.3): ptext(pil, "AIR ENDS", 40, 150, "haze", 8); ptext(pil, "SPACE!", 60, 70, "white", 8)
        counter(pil, "CORNERS", "HIGHEST POINTS", y=242, col="orange", size=12)
    return img, ov, 0




def ph_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "split", -0.2)) / 1.4)
    tb = L("oceans", "back.", -0.5)
    flip = ease((t - tb) / 0.5) if t > tb else 0
    sx = abs(math.cos(flip * math.pi))
    phone_earth(img, 90, 128, 80, 140, sx=sx, back=flip > 0.5, seas_k=max(0.01, k), bar=False)
    def ov(pil):
        chip(pil, "TWO OCEANS", bg="navy")
        if t > L("oceans", "one", -0.1): counter(pil, "OCEANS", "2" , y=242, col="blue")
        ptext(pil, "BACK" if flip > 0.5 else "SCREEN", W / 2, 60, "lgray", 8)
    return img, ov, 0


def ph_camera(t, d):
    img = canvas(); stars(img, t, 1.0)
    base = 190
    rect(img, 0, base, W, H, "metal"); dither(img, YY > base + 6, 0.3, "metal2")
    k = ease((t - L("camera", "bump", -0.2)) / 0.8)
    for i, (x, hh) in enumerate(((50, 60), (95, 75), (140, 55))):
        h2 = hh * k
        m = (np.abs(XX - x) < 18 - (base - YY) * 0.05) & (YY > base - h2) & (YY <= base)
        put(img, m, "lens"); put(img, m & (np.abs(XX - x) < 6) & (YY < base - h2 + 6), "white")
    dude(img, 20, base, t)
    def ov(pil):
        chip(pil, "CAMERA MOUNTAINS")
        if t > L("camera", "hundreds", -0.2): counter(pil, "BUMP HEIGHT", "100S OF KM", y=242, col="yellow", size=12)
    return img, ov, 0


def ph_edge(t, d):
    img = canvas(); stars(img, t, 1.0)
    top = 150; ex = 112
    rect(img, 0, top, ex, H, "metal")
    for y in range(top + 4, H, 7): rect(img, 0, y, ex, y + 2, "metal2")
    rect(img, 0, top, ex, top + 3, "s_land")
    for y in range(top, H, 3): dot(img, ex - 1 - (y % 2), y, "metal2")
    k = ease((t - 0.2) / 1.2)
    dude(img, 40 + 62 * k, top, t, walk=k < 1)
    if t > L("edge", "buttons", -0.3):
        for y0, y1 in ((170, 196), (204, 222)): rect(img, ex, y0, ex + 10, y1, "lgray"); rect(img, ex + 8, y0, ex + 10, y1, "metal2")
    for i in range(6):
        q = (t * 1.5 + i / 6) % 1; y = 90 + i * 12
        line(img, 100 + q * 80, y, 108 + q * 80, y, "lgray")
    def ov(pil):
        chip(pil, "EDGE CLIFF")
        if t > L("edge", "buttons", -0.3): ptext(pil, "BUTTONS", 150, 160, "lgray", 8)
        if t > L("edge", "cliff", -0.2): counter(pil, "CLIFF", "2,000 KM DROP", y=240, col="orange", size=12)
    return img, ov, 0




def ph_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("collapse", "crush", -0.25); k = ease((t - t0) / 1.2)
    if k < 0.85: phone_earth(img, 90, 128, 70 * (1 - 0.4 * k), 130 * (1 - 0.6 * k), rot=k * 1.5, spin=t * 0.04)
    else: simple_earth(img, 90, 128, 36, rot=t * 0.08)
    def ov(pil):
        chip(pil, "TOO FLAT", bg="red")
        counter(pil, "SHAPE", "PHONE" if k < 0.85 else "BALL", col="red" if k < 0.85 else "green")
    return img, ov, (2 if 0.05 < k < 0.85 else 0)


def mini_phone(img, x, y, col="phone"):
    rect(img, x - 1, y - 2, x + 2, y + 2, col); dot(img, x, y - 1, "s_ocean")


def ph_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    te = L("twist", "Earth", -0.1)
    simple_earth(img, 90, 128, 40, rot=t * 0.06)
    if t < te: img[:] = img[..., [2, 0, 1]]
    else:
        k = ease((t - L("twist", "covered", -0.2)) / 1.2)
        land = np.all(np.abs(img - P["s_land"]) < 1, axis=-1)
        r2 = np.random.default_rng(5)
        for i in range(220):
            x = 50 + r2.random() * 80; y = 88 + r2.random() * 80
            if i / 220 < k and land[int(y), int(x)]: mini_phone(img, x, y, "glass")
    tm = L("twist", "more", -0.2)
    def ov(pil):
        if t < te: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "PHONE PLANET (REAL)", bg="purple")
            if t > tm:
                ptext(pil, "PHONE SUBSCRIPTIONS", W / 2, 230, "lgray", 8); ptext(pil, "> PEOPLE", W / 2, 244, "green", 16)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def ph_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    tc = L("kicker", "computer", -0.2)
    k = ease((t - L("kicker", "millions", -0.2)) / 1.0)
    # phone vs old computer
    phone_earth(img, 50, 120, 30, 56, bar=True, spin=t * 0.05)
    if t > tc:
        rect(img, 100, 96, 160, 150, "metal"); rect(img, 106, 102, 154, 118, "black")
        for i in range(8): dot(img, 110 + i * 5, 128, "red" if (i + int(t * 4)) % 2 else "yellow")
        for i in range(6): rect(img, 108 + i * 8, 136, 114 + i * 8, 142, "metal2")
        sm = 1 - ease((t - tc - 0.6) / 0.8)
        put(img, disc_mask(130, 70, 6), "moonc" if "moonc" in P else "lgray")
    def ov(pil):
        chip(pil, "POCKET POWER")
        ptext(pil, "YOU", 50, 156, "white", 8)
        if t > tc: ptext(pil, "MOON LANDING", 130, 156, "lgray", 8); ptext(pil, "COMPUTER", 130, 166, "lgray", 8)
        if k > 0.3: counter(pil, "YOUR PHONE IS", "MILLIONS X", y=242, col="green", size=12); ptext(pil, "MORE POWERFUL", W / 2, 270, "lgray", 8)
    return img, ov, 0


def ph_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    phone_earth(img, 90, 150, 70, 120, rot=0.12 * math.sin(t * 1.2), spin=t * 0.05)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHOULD", W / 2, 260, "pink", 8); ptext(pil, "EARTH BE NEXT?", W / 2, 272, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=ph_hook, shape=ph_shape, size=ph_size, corners=ph_corners, oceans=ph_oceans,
          camera=ph_camera, edge=ph_edge, collapse=ph_collapse, twist=ph_twist, kicker=ph_kicker, outro=ph_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", ph_t() - 0.8), "riser", 0)); ev.append((g("hook", ph_t()), "hit", 0)); ev.append((g("hook", ph_t() + 0.3), "beep", 0))
    ev.append((g("shape", L("shape", "Squash", 0)), "thunk", 0)); ev.append((g("shape", L("shape", "screen", -0.2)), "blip", 0))
    for i in range(6): ev.append((g("size", L("size", "35,000", -0.2) + i * 0.13), "tick", i))
    ev.append((g("size", L("size", "2,000", -0.2)), "ding", 0))
    for i in range(8): ev.append((g("corners", L("corners", "corners", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("corners", L("corners", "rising", -0.3)), "wind", 0))
    ev.append((g("oceans", L("oceans", "split", -0.2)), "drain", 0)); ev.append((g("oceans", L("oceans", "back.", -0.5)), "whoosh", 0))
    for i in range(3): ev.append((g("camera", L("camera", "bump", -0.2) + i * 0.2), "thoom", i))
    ev.append((g("edge", L("edge", "cliff", -0.2)), "wind", 0)); ev.append((g("edge", L("edge", "buttons", -0.2)), "blip", 2))
    ev.append((g("collapse", L("collapse", "crush", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "crush", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i in range(10): ev.append((g("twist", L("twist", "covered", -0.2) + i * 0.12), "blip", i))
    ev.append((g("twist", L("twist", "more", -0.2)), "ding", 1))
    ev.append((g("kicker", L("kicker", "computer", -0.2)), "beep", 0)); ev.append((g("kicker", L("kicker", "millions", -0.2)), "chime", 1))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
