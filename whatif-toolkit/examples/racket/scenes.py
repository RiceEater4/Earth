# "What if Earth was a tennis racket" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), lace=(240, 240, 235), leather=(140, 80, 45), haum=(225, 225, 230), haum2=(170, 170, 185), sglow=(255, 240, 150), nova=(255, 140, 220), blood=(200, 30, 40), metal=(170, 175, 185), metal2=(120, 125, 140), bed=(90, 110, 200), bed2=(230, 230, 240), phone=(40, 40, 50), trunk=(110, 70, 45), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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





def rk_mask(cx, cy, s, ang=0.0, sx=1.0):
    ca, sa = math.cos(ang), math.sin(ang)
    xr = ((XX - cx) * ca + (YY - cy) * sa) / s / max(abs(sx), 0.04); yr = (-(XX - cx) * sa + (YY - cy) * ca) / s
    hx, hy, ax, ay = 0.0, -0.32, 0.30, 0.38
    e = ((xr - hx) / ax) ** 2 + ((yr - hy) / ay) ** 2
    frame = (e <= 1) & (e >= 0.72)
    inside = e < 0.72
    strings = inside & ((np.abs(((xr + 1) / 0.085) % 1 - 0.5) > 0.32) | (np.abs(((yr + 1) / 0.085) % 1 - 0.5) > 0.32))
    throat = (yr > 0.0) & (yr < 0.2) & (np.abs(xr) < 0.06 + (0.2 - yr) * 0.4) & ~(e < 1.0)
    throat |= (yr > 0.0) & (yr < 0.2) & (np.abs(xr) < 0.06 + (0.2 - yr) * 0.4) & (e >= 0.72)
    handle = (yr >= 0.18) & (yr < 0.82) & (np.abs(xr) < 0.055)
    m = frame | strings | throat | handle
    return m, xr, yr, inside, handle


def racket(img, cx, cy, s, ang=0.0, sx=1.0, spin=0.0, seas_k=0.0, light=1.0):
    m, xr, yr, inside, handle = rk_mask(cx, cy, s, ang, sx)
    if not m.any(): return m
    u = (xr * 0.6 + 0.5 + spin) % 1.0; v = np.clip(0.5 + yr * 0.55, 0, 1)
    lam = np.full((H, W), light) - (xr * 0.6 if light > 0 else 0)
    iu = (u * LMW).astype(int) % LMW; iv = np.clip((v * LMH).astype(int), 0, LMH - 1)
    seas = ~LANDMAP[iv, iu] & ~handle
    if seas_k > 0:
        lake = np.hypot(xr, (yr - 0.08) * 1.4) < 0.08 + 0.12 * seas_k
        seas = (seas & (BAY > seas_k)) | lake
    simple_surface(img, m, u, v, lam, seas=seas, ice=handle & (yr > 0.72))
    put(img, m & handle & (yr > 0.45) & (yr <= 0.72) & (BAY < 0.6), "rock")
    return m


# ---------------- scenes ----------------
def rk_t(): return L("hook", "racket?", -0.1)


def rk_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tt = rk_t(); k = ease((t - tt) / 0.35)
    if t < tt: simple_earth(img, 90, 130, 34, rot=t * 0.08)
    else: racket(img, 90, 150, 60 + 100 * k, ang=0.3, spin=t * 0.04)
    if 0 < t - tt < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 14, "white", 8)
        ptext(pil, "TENNIS", W / 2, 28, "green", 16); ptext(pil, "RACKET?", W / 2, 48, "yellow", 16)
    return img, ov, (2 if 0 < t - tt < 0.3 else 0)


def rk_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    racket(img, 90, 150, 160, ang=0.3 * math.sin(t * 0.8), spin=t * 0.04)
    def ov(pil):
        chip(pil, "RACKET PLANET")
        if t > L("shape", "oval", -0.1): ptext(pil, "HEAD", 30, 70, "yellow", 8)
        if t > L("shape", "strings,", -0.3): ptext(pil, "STRINGS", 150, 70, "yellow", 8)
        if t > L("shape", "handle.", -0.3): ptext(pil, "HANDLE", 130, 220, "yellow", 8)
    return img, ov, 0


def rk_size(t, d):
    img = canvas(); stars(img, t, 0.9)
    racket(img, 70, 150, 150, ang=0.0, spin=t * 0.03)
    simple_earth(img, 150, 120, 8, rot=t * 0.1)
    k = ease((t - L("size", "stretch", -0.1)) / 1.5)
    top, bot = 150 + (-0.32 - 0.38) * 150, 150 + 0.82 * 150
    x = 132
    if k > 0: line(img, x, top, x, top + (bot - top) * k, "yellow", dash=2)
    def ov(pil):
        chip(pil, "MEGA RACKET")
        ptext(pil, "REAL", 154, 134, "s_ocean", 8); ptext(pil, "EARTH", 154, 144, "s_ocean", 8)
        if k > 0.3: counter(pil, "LENGTH", "10,000S OF KM", y=242, col="yellow", size=12)
    return img, ov, 0


def rk_holes(t, d):
    img = canvas(); stars(img, t, 1.0)
    # side view of a string bridge slab with a hole
    sy0, sy1 = 120, 150
    rect(img, 0, sy0, 60, sy1, "s_land"); rect(img, 120, sy0, W, sy1, "s_land")
    rect(img, 0, sy0 + 4, 60, sy1, "rock"); rect(img, 120, sy0 + 4, W, sy1, "rock")
    rect(img, 0, sy1 - 4, 60, sy1, "s_land"); rect(img, 120, sy1 - 4, W, sy1, "s_land")
    tj = L("holes", "fall", -0.3)
    if t < tj: dude(img, 50 + 10 * ease(t / max(1, tj)), sy0, t, walk=True)
    else:
        q = t - tj; y = 135 - 45 * math.cos(q * 3.2) * math.exp(-q * 0.15)
        dude(img, 90, y + 3, t)
        line(img, 82, 135, 98, 135, "dgray", dash=2)
    def ov(pil):
        chip(pil, "HOLE IN THE STRINGS")
        ptext(pil, "SPACE", 90, 60, "lgray", 8); ptext(pil, "SPACE", 90, 230, "lgray", 8)
        if t > L("holes", "bounce", -0.2): counter(pil, "YOU", "YO-YO!", y=250, col="pink")
    return img, ov, 0


def rk_handle(t, d):
    img = canvas(); stars(img, t, 1.0)
    k = ease((t - L("handle", "walking", -0.2)) / max(1, d - L("handle", "walking", -0.2) - 0.3))
    gy = 196 - np.maximum(0, XX - 20) ** 2 * 0.0078
    air = YY > gy - 26 - 0 * XX
    dither(img, air & (YY < gy), 0.5, "haze"); dither(img, air & (YY < gy - 16), 0.4, "navy")
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.4, "s_land2")
    put(img, grd & (YY < 140), "rock"); dither(img, grd & (YY < 140) & (YY > gy + 3), 0.3, "rock2"); put(img, grd & (YY < 80), "s_ice")
    dx = 14 + 100 * k; dy = 196 - max(0, dx - 20) ** 2 * 0.0078
    dude(img, dx, dy, t, walk=True, lean=1)
    def ov(pil):
        chip(pil, "HANDLE HIKE")
        if t > L("handle", "right", -0.3): ptext(pil, "AIR ENDS", 40, 150, "haze", 8); ptext(pil, "SPACE!", 60, 70, "white", 8)
        counter(pil, "HANDLE", "ENDLESS CLIMB", y=242, col="orange", size=12)
    return img, ov, 0




def rk_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "slide", -0.2)) / 1.6)
    racket(img, 90, 140, 170, ang=0.0, spin=0.05, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "ONE BIG LAKE", bg="navy")
        if k > 0.6: counter(pil, "OCEANS", "IN THE THROAT", y=250, col="blue", size=12)
    return img, ov, 0


def rk_spin(t, d):
    img = canvas(); stars(img, t, 0.9)
    tf = L("spin", "flipping", -0.3)
    ph = t * 4.0
    sx = math.cos(t * 2.5) if t > tf else 1.0
    racket(img, 90, 132, 130, ang=ph, sx=sx, spin=t * 0.1, light=1.0 if sx > 0 else -1.0)
    def ov(pil):
        chip(pil, "FLIP!" if t > tf else "SPIN...", bg="red" if t > tf else "black")
    return img, ov, (1 if t > tf else 0)


def rk_flip(t, d):
    img = canvas(); stars(img, t, 1.0)
    tf = L("flip", "upside", -0.2)
    up = int(max(0, t - tf) * 1.6) % 2 == 1
    img = canvas("dsky"); dither(img, YY > 110, 0.5, "dsky2")
    put(img, YY >= 160, "s_land"); dither(img, YY > 166, 0.4, "s_land2")
    sun(img, 140, 60, 9, t)
    dude(img, 90, 160, t)
    if up: img[:] = img[::-1].copy()
    def ov(pil):
        chip(pil, "UPSIDE DOWN SKY")
        counter(pil, "SKY", "DOWN?!" if up else "UP", y=242, col="pink" if up else "s_ocean")
    return img, ov, (1 if 0 < (t - tf) % 0.625 < 0.1 and t > tf else 0)


def rk_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("collapse", "crush", -0.25); k = ease((t - t0) / 1.2)
    if k < 0.85:
        racket(img, 90, 128 + 10 * k, 160 * (1 - 0.6 * k), ang=k * 2, spin=t * 0.04)
    else: simple_earth(img, 90, 128, 36, rot=t * 0.08)
    def ov(pil):
        chip(pil, "TOO WEIRD", bg="red")
        counter(pil, "SHAPE", "RACKET" if k < 0.85 else "BALL", col="red" if k < 0.85 else "green")
    return img, ov, (2 if 0.05 < k < 0.85 else 0)


def wingnut(img, cx, cy, t, sc=1.0):
    ph = t * 2.2; flip = math.cos(t * 1.3)
    ca, sa = math.cos(ph), math.sin(ph)
    def P2(x, y): return (cx + (x * ca - y * sa) * sc * flip, cy + (x * sa + y * ca) * sc)
    put(img, disc_mask(*P2(0, 0), 5 * sc), "metal"); put(img, disc_mask(*P2(0, 0), 2 * sc), "void")
    for s in (-1, 1):
        pts = [P2(s * 4, -3), P2(s * 14, -9), P2(s * 15, 2), P2(s * 4, 3)]
        put(img, poly_mask(pts), "metal" if s > 0 else "metal2")


def rk_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "1985,", -0.3); tw = L("twist", "wing", -0.3)
    if t < tr:
        racket(img, 90, 140, 130, ang=t, spin=0.1); img[:] = img[..., [2, 0, 1]]
    else:
        rect(img, 0, 70, W, 110, "metal2"); rect(img, 0, 74, W, 106, "metal")
        for x in range(10, W, 30): rect(img, x, 80, x + 14, 92, "navy")
        if t > tw: wingnut(img, 90, 150, t - tw, 1.6)
        else: dude(img, 90, 160, t)
    if int(t * 30) % 11 == 0 and t > 0.68:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < tr: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "SPACE STATION, 1985", bg="purple")
            if t > L("twist", "Dzhanibekov", -0.2): counter(pil, "SEEN BY", "DZHANIBEKOV", y=244, col="yellow", size=12)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def rk_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    tp = L("kicker", "Toss", -0.2)
    if t < tp:
        racket(img, 90, 140, 120, ang=t * 3, sx=math.cos(t * 2), spin=0.1)
    else:
        rect(img, 20, 190, 160, 205, "bed"); rect(img, 20, 184, 160, 190, "bed2"); rect(img, 22, 205, 28, 214, "trunk"); rect(img, 152, 205, 158, 214, "trunk")
        q = t - tp; y = 180 - 90 * math.sin(min(math.pi, q * 1.1))
        a = q * 6; fl = math.cos(q * 2.4)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(90 + (x * ca - yy * sa), y + (x * sa + yy * ca) * fl) for x, yy in ((-5, -9), (5, -9), (5, 9), (-5, 9))]
        put(img, poly_mask(pts), "phone")
        dude(img, 40, 184, t)
    def ov(pil):
        chip(pil, "TENNIS RACKET THEOREM", bg="purple" if t < tp else "black")
        if t > L("kicker", "flip.", -0.4): counter(pil, "PHONE", "SURPRISE FLIP!", y=242, col="yellow", size=12)
    return img, ov, 0


def rk_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    racket(img, 90, 150, 150, ang=0.35 * math.sin(t * 1.2), spin=t * 0.04)
    put(img, disc_mask(150 + 6 * math.sin(t * 3), 70, 7), "yellow"); put(img, disc_mask(150 + 6 * math.sin(t * 3), 70, 7) & (np.abs(XX - 150 - 6 * math.sin(t * 3) - 2) < 1), "white")
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHAPE", W / 2, 260, "pink", 8); ptext(pil, "SHOULD EARTH BE?", W / 2, 272, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=rk_hook, shape=rk_shape, size=rk_size, holes=rk_holes, handle=rk_handle,
          oceans=rk_oceans, spin=rk_spin, flip=rk_flip, collapse=rk_collapse, twist=rk_twist, kicker=rk_kicker,
          outro=rk_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", rk_t() - 0.8), "riser", 0)); ev.append((g("hook", rk_t()), "hit", 0)); ev.append((g("hook", rk_t() + 0.2), "bonk", 0))
    for i, w in enumerate(["oval", "strings,", "handle."]): ev.append((g("shape", L("shape", w, -0.1)), "pop", i))
    ev.append((g("size", L("size", "stretch", -0.1)), "riser", 1))
    ev.append((g("holes", L("holes", "fall", -0.3)), "whoosh", 0))
    for i in range(3): ev.append((g("holes", L("holes", "bounce", -0.1) + i * 0.5), "boing", i))
    for i in range(8): ev.append((g("handle", L("handle", "walking", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("handle", L("handle", "right", -0.3)), "wind", 0))
    ev.append((g("oceans", L("oceans", "slide", -0.2)), "drain", 0))
    for i in range(4): ev.append((g("spin", L("spin", "flipping", -0.3) + i * 0.5), "whoosh", i))
    for i in range(3): ev.append((g("flip", L("flip", "upside", -0.2) + i * 0.625), "bonk", i))
    ev.append((g("collapse", L("collapse", "crush", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "crush", -0.25) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "1985,", -0.3)), "ding", 0))
    for i in range(4): ev.append((g("twist", L("twist", "flip", -0.2) + i * 0.4), "swish", i))
    ev.append((g("kicker", L("kicker", "Toss", -0.2)), "whoosh", 0)); ev.append((g("kicker", L("kicker", "flip.", -0.3)), "chime", 1))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
