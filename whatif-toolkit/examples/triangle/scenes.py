# "What if Earth was a 2D triangle" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), sand=(232, 196, 120), sand2=(205, 165, 95), haze=(98, 170, 255),
                 rock=(130, 100, 80), rock2=(95, 72, 60), sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150),
                 hexc=(110, 160, 220), moonc=(194, 195, 199), moond=(131, 131, 150), dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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


def tri_pts(cx, cy, R, rot=0.0, sx=1.0, sy=1.0):
    return [(cx + R * sx * math.sin(rot + k * 2.0944), cy - R * sy * math.cos(rot + k * 2.0944)) for k in range(3)]


def tri_earth(img, cx, cy, R, rot=0.0, sx=1.0, sy=1.0, day=True, thick=0, seas_k=0.0, spin=0.0, lam=None):
    """Flat triangle Earth seen face-on (sx, sy squash it for 3D tilts). thick: px of rock edge shown below."""
    pts = tri_pts(cx, cy, R, rot, sx, sy)
    if thick > 0:
        for j in range(int(thick), 0, -1):
            m2 = poly_mask([(x, y + j) for x, y in pts]); put(img, m2, "rock" if j % 3 else "rock2")
    m = poly_mask(pts)
    if not m.any(): return m
    u = (((XX - cx) / (R * max(sx, 0.05))) * 0.3 + 0.5 + spin) % 1.0
    v = np.clip(((YY - cy) / (R * max(sy, 0.05))) * 0.42 + 0.5, 0, 1)
    seas = None
    if seas_k > 0:
        iu = (u * LMW).astype(int) % LMW; iv = np.clip((v * LMH).astype(int), 0, LMH - 1)
        orig = ~LANDMAP[iv, iu]; d = np.hypot((XX - cx) / max(sx, 0.05), (YY - cy) / max(sy, 0.05))
        seas = (orig & (BAY > seas_k)) | (d < R * (0.18 + 0.14 * seas_k))
    if lam is None: lam = np.full((H, W), 1.0 if day else -1.0)
    simple_surface(img, m, u, v, lam, seas=seas)
    return m


def moon_ball(img, cx, cy, r):
    put(img, disc_mask(cx, cy, r), "moonc")
    for ox, oy, cr in ((-0.3, -0.2, 0.25), (0.3, 0.3, 0.2)): put(img, disc_mask(cx + ox * r, cy + oy * r, cr * r), "moond")


# ---------------- scenes ----------------
def flat_t(): return L("hook", "flat", -0.05)


def tr_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tf = flat_t(); k = ease((t - tf) / 0.35)
    if t < tf: simple_earth(img, 90, 140, 32, rot=t * 0.08)
    elif k < 0.5:
        simple_earth(img, 90, 140, 32, rot=t * 0.08)
        sq = 1 - 1.6 * k; img2 = img.copy(); img[:] = canvas(); stars(img, t, 0.8)
        ys = np.clip((140 + (YY - 140) / max(sq, 0.2)).astype(int), 0, H - 1); xs = np.clip((90 + (XX - 90) / (1 + k)).astype(int), 0, W - 1)
        mm = np.abs(YY - 140) < 32 * sq + 1
        img[mm] = img2[ys[mm], xs[mm]]
    else:
        tri_earth(img, 90, 145, 30 + 24 * ease((k - 0.5) * 2), day=True)
    if 0.45 < k < 0.6: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF EARTH WAS A", W / 2, 14, "white", 8)
        ptext(pil, "2D", W / 2, 28, "white", 16); ptext(pil, "TRIANGLE?", W / 2, 48, "yellow", 16)
    return img, ov, (2 if 0.4 < k < 0.8 else 0)


def tr_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    tl = math.sin(t * 0.9) * 0.5 + 0.5
    sy = 1 - 0.8 * tl
    tri_earth(img, 90, 128, 58, rot=t * 0.15, sy=sy, thick=int(2 + 8 * tl))
    def ov(pil):
        chip(pil, "FLAT EARTH (REALLY)")
        if t > L("shape", "100", -0.1): counter(pil, "THICKNESS", "100 KM", y=242)
    return img, ov, 0


def tr_size(t, d):
    img = canvas(); stars(img, t, 0.9)
    cx, cy, R = 40, 128, 22
    tri_earth(img, cx, cy, R, rot=0)
    k = ease((t - L("size", "corner", -0.2)) / 1.0)
    p = tri_pts(cx, cy, R)[0]
    if k > 0: line(img, cx, cy, cx + (p[0] - cx) * k, cy + (p[1] - cy) * k, "yellow")
    km = ease((t - L("size", "Moon.", -0.6)) / 0.8)
    mx = cx + 4.1 * R
    moon_ball(img, mx + 18, cy, 6)
    if km > 0: line(img, cx, cy + 30, cx + (mx + 18 - cx) * km, cy + 30, "lgray", dash=2)
    def ov(pil):
        chip(pil, "MEGA TRIANGLE")
        if k > 0: ptext(pil, "90,000 KM", cx + 4, cy - 40, "yellow", 8)
        ptext(pil, "MOON", mx + 18, cy + 10, "lgray", 8)
        if km > 0.5: ptext(pil, "1/4 OF THE WAY", 90, cy + 36, "white", 8)
        counter(pil, "CENTER TO CORNER", f"{int(90000 * ease((t - L('size', '90,000', -0.2)) / 0.8)):,} KM")
    return img, ov, 0


def tr_gravity(t, d):
    img = canvas("void"); stars(img, t, 0.9)
    k = ease((t - L("gravity", "walking", -0.2)) / max(1, d - L("gravity", "walking", -0.2) - 0.3))
    gy = 172 - np.maximum(0, XX - 40) ** 2 * 0.006
    grd = YY > gy
    put(img, grd, "s_land"); dither(img, grd & (YY > gy + 3), 0.5, "s_land2")
    dx = 30 + 90 * k; dy = 172 - max(0, dx - 40) ** 2 * 0.006
    dude(img, dx, dy, t, walk=True, lean=1)
    put(img, disc_mask(18, 172, 6) & (YY < 172), "s_ocean")
    line(img, 30, 120, 12, 135, "yellow"); dot(img, 13, 133, "yellow"); dot(img, 14, 136, "yellow")
    def ov(pil):
        chip(pil, "UPHILL FOREVER")
        ptext(pil, "CENTER", 26, 160, "s_ocean", 8); ptext(pil, "GRAVITY", 36, 108, "yellow", 8)
        ptext(pil, "CORNER >", 150, 60, "white", 8)
        counter(pil, "SLOPE", "STEEP" if k < 0.6 else "STEEPER!", col="orange")
    return img, ov, 0


def tr_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "slide", -0.2)) / 1.6); kd = ease((t - L("oceans", "corners", -0.2)) / 1.0)
    cx, cy, R = 90, 132, 72
    m = tri_earth(img, cx, cy, R, rot=0, seas_k=max(0.01, k))
    dd = np.hypot(XX - cx, YY - cy)
    put(img, m & (dd > R * 0.55) & (BAY < kd), "sand"); dither(img, m & (dd > R * 0.7), kd * 0.4, "sand2")
    dither(img, disc_mask(cx, cy, R * 0.5) & ~disc_mask(cx, cy, R * 0.3), 0.25 * k, "haze")
    def ov(pil):
        chip(pil, "AIRLESS CORNERS", bg="red")
        counter(pil, "CORNERS", "DESERT" if kd > 0.5 else "DRYING...", col="sand")
    return img, ov, 0


def tr_sunrise(t, d):
    img = canvas(); stars(img, t, 0.8)
    sun(img, 18, 128, 9, t)
    ts = L("sunrise", "whole", -0.2)
    ph = t * 1.2 if t < ts else ts * 1.2 + (t - ts) * 2.5
    sx = math.cos(ph)
    day = sx > 0 if t > ts else False
    tri_earth(img, 100, 128, 58, rot=0, sx=max(0.08, abs(sx)), day=day, spin=0 if sx > 0 else 0.5)
    if t > ts and 0 < (t - ts) < 0.12: img[:] = img * 0.6 + P["yellow"] * 0.4
    def ov(pil):
        chip(pil, "SUNRISE EVERYWHERE", bg="orange" if day else "navy")
        counter(pil, "THIS SIDE", "DAY" if day else "NIGHT", col="yellow" if day else "blue")
    return img, ov, 0


def tr_sunset(t, d):
    img = canvas(); stars(img, t, 1.0)
    sun(img, 18, 128, 9, t)
    k = ease((t - L("sunset", "edge-on", -0.3)) / 1.0)
    sx = 0.9 * (1 - k) + 0.04
    dk = ease((t - L("sunset", "dark", -0.3)) / 0.6)
    lam = np.where(XX < 100, 1.0, -1.0) if dk < 0.5 else np.full((H, W), -1.0)
    tri_earth(img, 100, 128, 58, rot=0, sx=sx, lam=np.full((H, W), 1.0 if dk < 0.5 else -1.0))
    if dk > 0: img[:] = img * (1 - 0.4 * dk)
    def ov(pil):
        chip(pil, "PLANET-WIDE DARK", bg="navy")
        counter(pil, "WHOLE PLANET", "DARK" if dk > 0.5 else "DAY", col="blue" if dk > 0.5 else "yellow")
    return img, ov, 0


def tr_edge(t, d):
    img = canvas(); stars(img, t, 1.0)
    top = 150; ex = 112
    rect(img, 0, top, ex, H, "rock")
    for y in range(top + 4, H, 7): rect(img, 0, y, ex, y + 2, "rock2")
    rect(img, 0, top, ex, top + 3, "s_land")
    for y in range(top, H, 3): dot(img, ex - 1 - (y % 2), y, "rock2")
    k = ease((t - 0.2) / 1.2)
    dude(img, 40 + 62 * k, top, t, walk=k < 1)
    for i in range(6):
        q = (t * 1.5 + i / 6) % 1; y = 90 + i * 12
        line(img, 100 + q * 80, y, 108 + q * 80, y, "lgray")
    def ov(pil):
        chip(pil, "EDGE OF THE WORLD")
        if t > L("edge", "cliff", -0.2): counter(pil, "CLIFF", "100 KM DROP", y=240, col="orange", size=12)
    return img, ov, 0


def tr_collapse(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("collapse", "crumple", -0.2); k = ease((t - t0) / 1.4)
    if k < 0.7:
        cx, cy = 90, 128; R = 62 * (1 - 0.5 * k)
        tri_earth(img, cx, cy, R, rot=k * 1.5, sy=1 - 0.3 * k)
        if k > 0:
            for i in range(9):
                a = i * 0.7 + k * 3; line(img, cx, cy, cx + R * 0.8 * math.cos(a), cy + R * 0.8 * math.sin(a), "s_dirt2")
    else:
        q = ease((k - 0.7) / 0.3); simple_earth(img, 90, 128, 24 + 10 * q, rot=t * 0.08)
    def ov(pil):
        chip(pil, "TOO FLAT", bg="red")
        counter(pil, "SHAPE", "TRIANGLE" if k < 0.7 else "BALL", col="red" if k < 0.7 else "green")
    return img, ov, (2 if 0.05 < k < 0.8 else 0)


def ring(img, cx, cy, rin, rout, tilt, front=None):
    dx = (XX - cx); dy = (YY - cy) / tilt; dd = np.hypot(dx, dy)
    band = (dd > rin) & (dd < rout)
    if front is not None: band &= (YY > cy) if front else (YY <= cy)
    put(img, band & (BAY < 0.55), "ringc"); put(img, band & (BAY > 0.85), "sat2")


def saturn_hex(img, cx, cy, r, t):
    ring(img, cx, cy, r * 1.3, r * 2.0, 0.35, front=False)
    m = disc_mask(cx, cy, r); put(img, m, "sat")
    for i in range(-3, 4): put(img, m & (np.abs(YY - (cy + 4 + i * r / 3.5)) < 1), "sat2")
    hx, hy, hr = cx, cy - r * 0.55, r * 0.5
    pts = [(hx + hr * math.cos(t * 0.2 + j * 1.0472), hy + hr * 0.42 * math.sin(t * 0.2 + j * 1.0472)) for j in range(6)]
    hm = poly_mask(pts) & m
    put(img, hm, "hexc"); dither(img, hm & disc_mask(hx, hy, hr * 0.3), 0.6, "white")
    for j in range(6): line(img, *pts[j], *pts[(j + 1) % 6], "white")
    put(img, m & ((XX - cx) * 0.8 + (YY - cy) * 0.4 > r * 0.5) & _CHK, "sat2")
    ring(img, cx, cy, r * 1.3, r * 2.0, 0.35, front=True)
    return pts


def tr_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    ts = L("twist", "Saturn", -0.2)
    if t < ts:
        tri_earth(img, 90, 128, 50, rot=t * 0.2); img[:] = img[..., [2, 0, 1]]
    else:
        pts = saturn_hex(img, 86, 132, 40, t)
        if t > L("twist", "each", -0.2):
            simple_earth(img, 150, 70, 7, rot=t * 0.1)
            line(img, *pts[0], *pts[1], "yellow")
    if int(t * 30) % 11 == 0 and t >= ts:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < ts: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "SATURN'S HEXAGON", bg="purple")
            if t > L("twist", "each", -0.2):
                ptext(pil, "EARTH", 150, 82, "s_ocean", 8); ptext(pil, "12,742 KM", 140, 94, "s_ocean", 8)
                counter(pil, "EACH HEXAGON SIDE", "14,500 KM", y=244, col="hexc")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def tr_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    saturn_hex(img, 90, 132, 40, t)
    k = ease(t / 2.2)
    vx, vy = -10 + 200 * k, 60 + 20 * k
    if k < 1:
        rect(img, vx - 1, vy - 1, vx + 2, vy + 2, "lgray"); line(img, vx - 5, vy, vx + 5, vy, "white")
        put(img, disc_mask(vx + 2, vy - 4, 3) & (YY <= vy - 3), "white")
    def ov(pil):
        chip(pil, "VOYAGER, 1981")
        if k < 1: ptext(pil, "VOYAGER", vx, vy + 8, "white", 8)
        if t > L("kicker", "decades", -0.2): counter(pil, "THE HEXAGON", "STILL THERE", col="hexc")
        else: counter(pil, "FIRST SPOTTED", "1981", col="hexc")
    return img, ov, 0


def tr_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    tl = math.sin(t * 0.9) * 0.3 + 0.4
    tri_earth(img, 90, 145, 54, rot=t * 0.3, sy=1 - 0.7 * tl, thick=int(3 + 6 * tl))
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


SCENES = {k: _tagged(v) for k, v in dict(hook=tr_hook, shape=tr_shape, size=tr_size, gravity=tr_gravity, oceans=tr_oceans,
          sunrise=tr_sunrise, sunset=tr_sunset, edge=tr_edge, collapse=tr_collapse, twist=tr_twist, kicker=tr_kicker,
          outro=tr_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", flat_t() - 0.8), "riser", 0)); ev.append((g("hook", flat_t() + 0.17), "hit", 0))
    ev.append((g("shape", L("shape", "press", -0.1)), "thunk", 0))
    for i in range(8): ev.append((g("size", L("size", "corner", -0.2) + i * 0.12), "tick", i))
    ev.append((g("size", L("size", "Moon.", -0.2)), "ding", 0))
    for i in range(8): ev.append((g("gravity", L("gravity", "walking", -0.2) + i * BEAT / 2), "step", i))
    ev.append((g("oceans", L("oceans", "slide", -0.2)), "drain", 0))
    ev.append((g("sunrise", L("sunrise", "whole", -0.2)), "chime", 1))
    ev.append((g("sunset", L("sunset", "dark", -0.3)), "down", 0))
    ev.append((g("edge", L("edge", "cliff", -0.2)), "wind", 0))
    ev.append((g("collapse", L("collapse", "crumple", -0.2)), "rumble", 0))
    for i in range(4): ev.append((g("collapse", L("collapse", "crumple", -0.2) + i * 0.3), "crunch", i))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "Saturn", -0.2)), "whoosh", 0))
    ev.append((g("kicker", 0.3), "beep", 0)); ev.append((g("kicker", L("kicker", "decades", -0.2)), "ding", 1))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
