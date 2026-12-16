# "What if Earth was shaped like a T. rex" scenes. exec'd inside render.py's namespace.
import sys as _sys
_sys.path.insert(0, ".")
from rexshape import REX
from scipy.ndimage import distance_transform_edt as _edt

for k, v in dict(sky1=(70, 160, 245), sky2=(140, 205, 255), hud=(80, 255, 140), skin=(240, 190, 150),
                 tag=(200, 110, 40), ocean=(40, 130, 230), land=(80, 190, 90), land2=(50, 150, 75),
                 icec=(225, 240, 255), atmo=(90, 160, 255), rock=(140, 130, 120), rock2=(95, 88, 82),
                 tooth=(250, 248, 235), sea2=(90, 190, 250), magma=(255, 80, 20), ash=(110, 100, 95),
                 hen=(250, 245, 235), comb=(230, 40, 40), beak=(250, 180, 40)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 100; BEAT = 60 / BPM
TEETH_UP = [(146, 102, 104), (152, 101, 103), (158, 100, 102), (164, 100, 101), (170, 99, 100)]   # upper jaw (x, y, y)
TEETH_LO = [(148, 110), (154, 114), (160, 118), (166, 122)]                                     # lower jaw
MOUTH = [(142, 106), (150, 102), (160, 100), (172, 99), (174, 112), (168, 124), (164, 120), (150, 112)]
ARM = (136, 146)

_rm = Image.new("L", (W, H), 0); ImageDraw.Draw(_rm).polygon(REX, fill=255)
_rm = np.asarray(_rm) > 0
RCX, RCY = float(XX[_rm].mean()), float(YY[_rm].mean())
RR = math.sqrt(_rm.sum() / math.pi)


# ---- notched black caption box (one pixel missing on each corner) ----
def chip(pil, txt, y=34, col="white", bg="black"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 6; x1 = (W + w) / 2 + 6; y0 = y - 5; y1 = y + 12
    d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0))
    for cx_, cy_ in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        d.point((cx_, cy_), fill=None)
    arr = None
    d.text((W / 2, y), txt, font=f, fill=(255, 255, 255), anchor="mt")
    px = pil.load()
    for cx_, cy_ in ((int(x0), int(y0)), (int(x1), int(y0)), (int(x0), int(y1)), (int(x1), int(y1))):
        if 0 <= cx_ < W and 0 <= cy_ < H:
            # punch out the corner pixel to the colour just outside the box
            ox = cx_ - 1 if cx_ == int(x0) else cx_ + 1
            ox = min(W - 1, max(0, ox))
            px[cx_, cy_] = px[ox, cy_]


def dot(img, x, y, col, r=0):
    if r <= 0:
        if 0 <= x < W and 0 <= y < H: img[int(y), int(x)] = P[col]
    else:
        put(img, disc_mask(x, y, r), col)


def L(sid, w, off=0.0):
    return word_time(sid, w) + off


def scene(sid):
    return next(x for x in timeline if x["id"] == sid)


def xf(cx, cy, s, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)
    def f(x, y):
        dx, dy = (x - RCX) * s, (y - RCY) * s
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)
    return f


def poly_mask(pts):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m) > 0


def planet(img, cx, cy, s, morph=1.0, ang=0.0, light=(-0.6, -0.7), glow=True, crumble=0.0, t=0.0, teeth=1.0,
           bay=0.0, glint=-1):
    f = xf(cx, cy, s, ang)
    mr = poly_mask([f(x, y) for x, y in REX])
    sw = np.where(mr, -_edt(mr), _edt(~mr))
    sc = np.hypot(XX - cx, YY - cy) - RR * s
    sd = sc + (sw - sc) * morph
    m = sd < 0
    h = np.sqrt(np.clip(-sd, 0, None) * 2.0 / max(s, 0.3))
    gy, gx = np.gradient(h)
    shade = np.clip((-gx * light[0] - gy * light[1]) * 1.6 + 0.55, 0, 1)
    ca, sa = math.cos(-ang), math.sin(-ang)
    lx = ((XX - cx) * ca - (YY - cy) * sa) / s + RCX; ly = ((XX - cx) * sa + (YY - cy) * ca) / s + RCY
    landm = EMAP[(ly / 3.2).astype(int) % 64, (lx / 1.6).astype(int) % 128] > 0.52
    put(img, m & ~landm, "ocean"); put(img, m & landm, "land"); dither(img, m & landm & (BAY > 0.7), 1, "land2")
    if crumble > 0:
        cr = m & (np.sin(XX * 0.9 + t * 3) * np.cos(YY * 0.7 - t * 2) > 1 - crumble * 0.7)
        put(img, cr, "magma"); dither(img, cr, 0.4, "yellow")
    dark = m & (shade < 0.2); mid = m & (shade >= 0.2) & (shade < 0.36)
    put(img, dark, "dblue"); dither(img, mid, 0.5, "navy")
    if bay > 0:
        mm = poly_mask([f(x, y) for x, y in MOUTH])
        lvl = (YY > (f(160, 124 - 24 * bay)[1]))
        water = mm & lvl
        put(img, water, "ocean"); dither(img, water & (np.sin(XX * 0.7 + t * 5) > 0.6), 1, "sea2")
        for k in range(3):
            fx_, fy_ = f(150 + k * 8, 103)
            for j in range(int(10 * s)):
                dot(img, fx_ + math.sin(j + t * 9) * 0.6, fy_ + j, "sea2")
    if teeth > 0 and morph > 0.9:
        for i, (x, y0, y1) in enumerate(TEETH_UP):
            ax, ay = f(x - 1.5, y0); bx, by = f(x + 1.5, y0); tx, ty = f(x, y0 + 5 * teeth)
            ImageDraw_poly(img, [(ax, ay), (bx, by), (tx, ty)], "tooth" if glint != i else "yellow")
        for i, (x, y) in enumerate(TEETH_LO):
            ax, ay = f(x - 1.5, y); bx, by = f(x + 1.5, y); tx, ty = f(x, y - 5 * teeth)
            ImageDraw_poly(img, [(ax, ay), (bx, by), (tx, ty)], "tooth" if glint != i + 5 else "yellow")
    if glow:
        ring = (sd >= 0) & (sd < 2.5)
        dither(img, ring, 0.55, "atmo")
    return m


def ImageDraw_poly(img, pts, col):
    put(img, poly_mask(pts), col)


# ---------------- scenes ----------------
def roar_t():
    return L("hook", "rex?", -0.3)


def rx_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    tm = roar_t()
    k = max(0.0, min(1.0, ease((t - tm) / 0.45)))
    planet(img, 90, 160, 1.0, morph=k, teeth=k)
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "WAS A", W / 2, 36, "white", 12)
        ptext(pil, "T. REX?", W / 2, 54, "hud", 20)
    return img, ov, (4 if 0 < t - tm < 0.5 else 0)


def shape_roar_t():
    return L("shape", "roaring", -0.1)


def rx_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    tr = shape_roar_t()
    open_ = 1.0
    planet(img, 90, 160 + 2 * math.sin(t * 1.3), 1.0)
    if tr < t < tr + 1.6:
        k = (t - tr) / 1.6
        for i in range(3):
            r = 8 + 50 * ((k + i / 3) % 1)
            arc = (np.abs(np.hypot(XX - 174, YY - 112) - r) < 1) & (XX > 172)
            dither(img, arc, 0.9 * (1 - (k + i / 3) % 1), "white")
    def ov(pil):
        chip(pil, "DINO PLANET")
        if tr < t < tr + 1.6: ptext(pil, "RAWR", 150, 140, "white", 8)
    return img, ov, (2 if tr < t < tr + 0.8 else 0)


def glint_idx(t):
    return int(t / (BEAT / 2)) % 9


def rx_teeth(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease(t / 1.2); s = 1.0 + 1.6 * k
    cx = 90 - (160 - RCX) * (s - 1.0) * 0.95; cy = 160 - (110 - RCY) * (s - 1.0) * 0.95
    planet(img, cx, cy, s, glint=glint_idx(t) if t > 1.2 else -1, glow=False)
    ex, ey = 34, 250  # Everest for scale
    put(img, (YY > ey - 6 + np.abs(XX - ex) * 1.1) & (YY < ey), "rock"); put(img, (YY > ey - 6) & (YY < ey - 4) & (np.abs(XX - ex) < 2), "white")
    def ov(pil):
        chip(pil, "MOUNTAIN TEETH")
        ptext(pil, "EVEREST", ex, 254, "lgray", 8)
        ptext(pil, "TOOTH", 128, 254, "tooth", 8)
    return img, ov, 0


def bay_k(t):
    return ease((t - L("mouth", "pour", -0.3)) / 2.2)


def rx_mouth(t, d):
    img = canvas(); stars(img, t, 0.9)
    s = 2.6; cx = 90 - (160 - RCX) * (s - 1.0) * 0.95; cy = 160 - (110 - RCY) * (s - 1.0) * 0.95
    planet(img, cx, cy, s, glow=False, bay=bay_k(t), t=t)
    def ov(pil): chip(pil, "BIGGEST BAY")
    return img, ov, 0


def rx_arms(t, d):
    img = canvas(); stars(img, t, 0.9)
    s = 3.4; ax, ay = ARM
    cx = 90 - (ax - RCX) * s; cy = 150 - (ay - RCY) * s
    planet(img, cx, cy, s, glow=False)
    # little arm flails toward a snack it can never reach
    reach = 0.5 + 0.5 * math.sin(t * (2 * math.pi / BEAT) / 2)
    bx, by = 90 + 4 * s * 0.3, 150
    tipx, tipy = bx + 14 + 10 * reach, by + 8 - 6 * reach
    for j in range(10):
        p = j / 9; rect(img, bx + (tipx - bx) * p - 2, by + (tipy - by) * p - 2, bx + (tipx - bx) * p + 3, by + (tipy - by) * p + 3, "land")
    for c in range(2): rect(img, tipx + 2, tipy - 2 + c * 4, tipx + 6, tipy - 1 + c * 4, "tooth")
    mx, my = 150, 150
    put(img, disc_mask(mx, my, 9), "comb"); put(img, disc_mask(mx + 3, my - 3, 3), "white"); rect(img, mx, my - 13, mx + 2, my - 8, "brown")
    def ov(pil):
        chip(pil, "COUNTRY-SIZED ARM")
        ptext(pil, "SO CLOSE", W / 2, 236, "lgray", 8)
    return img, ov, 0


SPIN_W = 0.9


def rx_tail(t, d):
    img = canvas(); stars(img, t, 0.8)
    ang = t * SPIN_W
    wob = 0.18 * math.sin(t * (2 * math.pi / BEAT))
    planet(img, 90, 150, 0.82, ang=ang + wob)
    for a in range(0, 360, 10):
        dot(img, 90 + 72 * math.cos(math.radians(a)), 150 + 72 * math.sin(math.radians(a)), "dgray")
    def ov(pil): chip(pil, "WOBBLE WOBBLE")
    return img, ov, (1 if abs(wob) > 0.15 else 0)


def crush_k(t, d):
    t0 = L("collapse", "crush", -0.2)
    return ease((t - t0) / max(0.6, d - t0 - 0.5))


def rx_collapse(t, d):
    img = canvas(); stars(img, t, 0.7)
    k = crush_k(t, d)
    planet(img, 90, 160, 1.0, morph=1 - k, crumble=0.9 * (1 - abs(2 * k - 1)), t=t, teeth=1 - k)
    for i in range(18 if 0.03 < k < 0.97 else 0):
        a = i * 0.35 + t; r = RR + 6 + (t * 20 + i * 7) % 20
        dot(img, 90 + r * math.cos(a), 160 + r * math.sin(a), "rock" if i % 2 else "orange", 1)
    def ov(pil): chip(pil, "TOO HEAVY")
    return img, ov, (3 if 0.03 < k < 0.97 else 0)


def impact_t():
    return L("asteroid", "slammed", -0.1)


def rx_asteroid(t, d):
    img = canvas(); stars(img, t, 0.8)
    ti = impact_t()
    sphere(img, 90, 170, 48, "earth", rot=0.12 + t * 0.01, light=(-1, -0.4))
    hx, hy = 72, 160
    if t < ti:
        p = max(0.0, (t - (ti - 1.6)) / 1.6)
        if p > 0:
            ax, ay = 180 - (180 - hx) * p, 20 + (hy - 20) * p
            put(img, disc_mask(ax, ay, 4), "rock")
            for j in range(12): dot(img, ax + j * 2.2, ay - j * 2.4, "orange" if j < 4 else ("red" if j < 8 else "dgray"))
    else:
        lt = t - ti
        if lt < 0.25: img[:] = img * 0.3 + P["white"] * 0.7
        put(img, disc_mask(hx, hy, 3 + 30 * ease(lt / 2.5)) & disc_mask(90, 170, 48) & (BAY < 0.8), "ash")
        put(img, disc_mask(hx, hy, 2 + 6 * min(1, lt)), "magma")
        dither(img, disc_mask(90, 170, 48), min(0.6, lt / 4), "ash")
    def ov(pil):
        chip(pil, "66 MILLION YEARS AGO")
        if t > ti: ptext(pil, "~10 KM ROCK", W / 2, 236, "orange", 8)
    return img, ov, (5 if 0 < t - ti < 0.6 else 0)


def hen(img, x, y, t, peck=0.0):
    body = (((XX - x) / 11) ** 2 + ((YY - y) / 8) ** 2) <= 1
    put(img, body, "hen"); dither(img, body & (YY > y + 2), 0.3, "lgray")
    hy = y - 9 + 4 * peck
    put(img, disc_mask(x + 9, hy, 5), "hen")
    put(img, disc_mask(x + 9, hy - 5, 2), "comb"); put(img, disc_mask(x + 7, hy - 5, 2), "comb")
    rect(img, x + 13, hy - 1, x + 17, hy + 2, "beak"); dot(img, x + 10, hy - 1, "black")
    rect(img, x + 12, hy + 2, x + 14, hy + 5, "comb")
    for lx in (-3, 3): rect(img, x + lx, y + 7, x + lx + 1, y + 13, "beak")
    put(img, (((XX - x + 12) / 5) ** 2 + ((YY - y + 3) / 6) ** 2) <= 1, "hen")


def bawk_times(d):
    tb = L("twist", "chickens.", -0.2)
    return [tb, tb + BEAT / 2, tb + BEAT]


def rx_twist(t, d):
    img = canvas(); stars(img, t, 0.8)
    tb = L("twist", "Birds", -0.2)
    k = ease((t - tb) / 1.0)
    planet(img, 60 - 10 * k, 140, 0.62, glow=True)
    if k > 0:
        peck = 1.0 if any(0 < t - bt < 0.18 for bt in bawk_times(d)) else 0.0
        hen(img, 140, 150 + 60 * (1 - k), t, peck)
    if t > L("twist", "chickens.", -0.2):
        for i in range(3):
            put(img, disc_mask(104 + i * 6, 120, 2) & (BAY < 0.8), "comb")
    def ov(pil):
        chip(pil, "LIVING DINOSAURS" if t < L("twist", "related", -0.2) else "T. REX + CHICKEN = COUSINS")
    return img, ov, 0


def rx_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    planet(img, 90, 165 + 2 * math.sin(t * 1.3), 0.95)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHOULD", W / 2, 266, "pink", 8); ptext(pil, "EARTH BE NEXT?", W / 2, 278, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=rx_hook, shape=rx_shape, teeth=rx_teeth, mouth=rx_mouth, arms=rx_arms,
          tail=rx_tail, collapse=rx_collapse, asteroid=rx_asteroid, twist=rx_twist, outro=rx_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", roar_t()), "roar", 1.0))
    ev.append((g("shape", shape_roar_t()), "roar", 0.8))
    s = scene("teeth"); k = 1.2 - (1.2 % (BEAT / 2)) + BEAT / 2
    while k < s["dur"] - 0.2:
        ev.append((g("teeth", k), "glint", glint_idx(k + 1e-3))); k += BEAT / 2
    tp = L("mouth", "pour", -0.3)
    ev.append((g("mouth", tp), "pour", 0))
    for i in range(6): ev.append((g("mouth", tp + 0.2 + i * BEAT / 2), "drop", i))
    s = scene("arms"); k = 0.0
    while k < s["dur"] - 0.3:
        ev.append((g("arms", k), "reach", int(k / BEAT) % 4)); k += BEAT
    ev.append((g("arms", L("arms", "short", -0.1)), "womp", 0))
    s = scene("tail"); k = BEAT / 4
    while k < s["dur"] - 0.2:
        ev.append((g("tail", k), "wub", int(k / BEAT) % 4)); k += BEAT
    t0 = L("collapse", "crush", -0.2)
    ev.append((g("collapse", t0), "rumble", 0))
    for i, w in enumerate(["teeth,", "tail,", "arms,"]):
        ev.append((g("collapse", L("collapse", w, -0.05)), "crack", i))
    ev.append((g("collapse", scene("collapse")["dur"] - 0.5), "settle", 0))
    ev.append((g("asteroid", impact_t() - 1.6), "whistle", 0))
    ev.append((g("asteroid", impact_t()), "impact", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i, bt in enumerate(bawk_times(scene("twist")["dur"])): ev.append((g("twist", bt), "bawk", i))
    ev.append((g("outro", 0.3), "roar", 0.6))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
