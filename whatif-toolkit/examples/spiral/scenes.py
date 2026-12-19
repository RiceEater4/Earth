# "What if Earth was a spiral" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), side=(30, 120, 40), side2=(20, 80, 30), sdirt=(94, 70, 54),
                 sun2=(255, 220, 120)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM


def chip(pil, txt, y=34, col="white", bg="black"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 6; x1 = (W + w) / 2 + 6; y0 = y - 5; y1 = y + 12
    d.rectangle([x0, y0, x1, y1], fill=C[bg]); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["white"])
    d.text((W / 2, y), txt, font=f, fill=C[col], anchor="mt")


def counter(pil, label, value, y=226, col="yellow"):
    ptext(pil, label, W / 2, y, "lgray", 8)
    ptext(pil, value, W / 2, y + 12, col, 16)


def dot(img, x, y, col, r=0):
    if r <= 0:
        if 0 <= x < W and 0 <= y < H: img[int(y), int(x)] = P[col]
    else: put(img, disc_mask(x, y, r), col)


def L(sid, w, off=0.0): return word_time(sid, w) + off
def scene(sid): return next(x for x in timeline if x["id"] == sid)


# ---------------- the spiral planet ----------------
def spiral_mask(cx, cy, s, rot=0.0, turns=3.2, a=0.18, w=0.20, tilt=0.62, grow=1.0):
    """Archimedean coil seen from above at a slant. Returns (mask, along 0..1, across -1..1)."""
    b = (1.0 - a) / (2 * math.pi * turns)
    X = (XX - cx) / s; Y = (YY - cy) / (s * tilt)
    r = np.hypot(X, Y); phi = (np.arctan2(Y, X) - rot) % (2 * math.pi)
    n = np.round((r - a - b * phi) / (2 * math.pi * b))
    th = phi + 2 * math.pi * n
    dist = r - (a + b * th)
    thmax = 2 * math.pi * turns * grow
    wid = w * (0.55 + 0.45 * np.clip(1 - th / (2 * math.pi * turns), 0, 1))     # thicker in the middle
    m = (np.abs(dist) < wid / 2) & (th >= 0) & (th <= thmax)
    m |= (r < a + wid.max() * 0.2) & (grow > 0)                                    # hub
    along = np.clip(th / (2 * math.pi * turns), 0, 1); across = np.clip(dist / (wid / 2), -1, 1)
    return m, along, across


def spiral(img, cx, cy, s, rot=0.0, turns=3.2, tilt=0.62, grow=1.0, thick=4, light=1.0, sea_center=0.0):
    """Spiral Earth in the snowflake style: flat blue/green top, green side wall, polar-ice edges."""
    top, al, ac = spiral_mask(cx, cy, s, rot, turns, tilt=tilt, grow=grow)
    side = np.zeros_like(top)
    for k in range(1, thick + 1): side |= np.roll(top, k, 0)
    side &= ~top
    put(img, side, "side"); put(img, side & (np.roll(top, thick, 0) & ~np.roll(top, thick - 1, 0)), "side2")
    put(img, side & _CHK & ~np.roll(top, 2, 0), "sdirt")
    u = (al * 3.0) % 1.0; v = 0.5 + ac * 0.28
    ice = np.abs(ac) > 0.82
    sea = None
    if sea_center > 0:
        rr = np.hypot((XX - cx) / s, (YY - cy) / (s * tilt))
        sea = (rr < 0.45 * sea_center) | (~ice & (al < 0.25 * sea_center))
    lam = np.full((H, W), light)
    simple_surface(img, top, u, v, lam, ice=ice, seas=None)
    if sea is not None: put(img, top & sea & ~ice, "s_ocean")
    edge_light(img, top | side, 0.35)
    return top


def burst(img, cx, cy, k, n=50, seed=3):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.random() * 6.283; sp = 30 + r.random() * 90
        dot(img, cx + math.cos(a) * sp * k, cy + math.sin(a) * sp * k + 25 * k * k,
            ["s_land", "s_ocean", "white"][i % 3])


# ---------------- scenes ----------------
def hook_t(): return L("hook", "spiral?", -0.05)


def sp_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    if t < th:
        simple_earth(img, cx, cy, 30, rot=t * 0.08)
    else:
        k = t - th; sc = 62 * (1 + 0.22 * math.exp(-k * 7) * math.cos(k * 25))
        g = min(1.0, 0.25 + k * 2.5)
        spiral(img, cx, cy, sc, rot=-t * 1.2, grow=g)
        if k < 0.9: burst(img, cx, cy, k)
        if k < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "WAS A", W / 2, 36, "white", 12)
        ptext(pil, "SPIRAL?", W / 2, 54, "yellow", 20)
    return img, ov, (4 if 0 < t - th < 0.5 else 0)


def _todo(t, d):
    img = canvas(); stars(img, t, 0.8); spiral(img, 90, 130, 60, rot=-t * 0.6)
    return img, (lambda pil: None), 0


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


SCENES = {k: _tagged(_todo) for k in ("shape", "down", "sky", "sun", "ocean", "walk", "collapse", "twist", "kicker", "outro")}
SCENES["hook"] = _tagged(sp_hook)
