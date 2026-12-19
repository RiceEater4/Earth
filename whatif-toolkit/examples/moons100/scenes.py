# "What if Earth had 100 moons" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), m_lit=(194, 195, 199), m_mar=(131, 131, 150), m_night=(42, 41, 70),
                 nsky=(22, 30, 70), nsky2=(44, 62, 120), dsky=(74, 143, 216), dsky2=(126, 196, 240),
                 sat=(230, 200, 140), sat2=(190, 150, 90), ringc=(210, 190, 150), wood=(110, 70, 45),
                 book=(240, 240, 230), dust=(170, 160, 150)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 112; BEAT = 60 / BPM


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


def line(img, x0, y0, x1, y1, col, dash=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        if dash and (i // dash) % 2: continue
        q = i / max(1, n); dot(img, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, col)


def moon(img, cx, cy, r, light=(-0.95, 0.05, 0.3)):
    """Small grey moon, snowflake style: flat grey, a dark sea, checker terminator."""
    if r < 1.2:
        dot(img, cx, cy, "m_lit"); return
    x0, x1 = int(max(0, cx - r - 1)), int(min(W, cx + r + 2)); y0, y1 = int(max(0, cy - r - 1)), int(min(H, cy + r + 2))
    if x1 <= x0 or y1 <= y0: return
    xx = XX[y0:y1, x0:x1]; yy = YY[y0:y1, x0:x1]
    nx = (xx - cx) / r; ny = -(yy - cy) / r; d2 = nx * nx + ny * ny; m = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    Lv = np.array(light, float); Lv /= np.linalg.norm(Lv)
    lam = nx * Lv[0] + ny * Lv[1] + nz * Lv[2]
    lit = (lam > 0.12) | ((lam > -0.06) & _CHK[y0:y1, x0:x1])
    sea = ((nx + 0.25) ** 2 + (ny - 0.2) ** 2 < 0.12) | ((nx - 0.3) ** 2 + (ny + 0.3) ** 2 < 0.06)
    col = np.where(lit[..., None], np.where(sea[..., None], P["m_mar"], P["m_lit"]), P["m_night"])
    sub = img[y0:y1, x0:x1]; sub[m] = col[m]


_r = np.random.default_rng(11)
MOONS = [dict(R=36 + _r.random() * 52, w=(0.25 + _r.random() * 0.9) * (1 if _r.random() < 0.8 else -1),
              a0=_r.random() * 6.28, tilt=0.15 + _r.random() * 0.35, rot=(_r.random() - 0.5) * 0.6,
              s=1.0 + _r.random() * 2.4) for _ in range(100)]


def moon_xy(mo, t, cx, cy, spread=1.0):
    a = mo["a0"] + t * mo["w"]
    x = mo["R"] * spread * math.cos(a); y = mo["R"] * spread * mo["tilt"] * math.sin(a)
    cr, sr = math.cos(mo["rot"]), math.sin(mo["rot"])
    return cx + x * cr - y * sr, cy + x * sr + y * cr, math.sin(a) >= 0


def earth_moons(img, cx, cy, er, t, n=100, scale=1.0, spread=1.0):
    pos = [(moon_xy(mo, t, cx, cy, spread), mo["s"] * scale) for mo in MOONS[:n]]
    for (x, y, front), s in pos:
        if not front: moon(img, x, y, s)
    simple_earth(img, cx, cy, er, rot=t * 0.08)
    for (x, y, front), s in pos:
        if front: moon(img, x, y, s)


def pop_n(t, t0, dur=1.2): return int(round(100 * ease((t - t0) / dur))) if t > t0 else 1


# ---------------- scenes ----------------
def hook_t(): return L("hook", "100", -0.05)


def mo_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    n = 1 if t < th else min(100, 1 + int((t - th) * 160))
    earth_moons(img, cx, cy, 28, t, n=n)
    if t >= th and t - th < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "HAD", W / 2, 36, "white", 12)
        ptext(pil, "100 MOONS?" if t >= th else "1 MOON?", W / 2, 54, "yellow", 16)
    return img, ov, (3 if 0 < t - th < 0.5 else 0)


SKY = [(int(_r.random() * 170) + 5, _r.random() * 150 + 10, 1.5 + _r.random() * 5, _r.random() * 6.28, 3 + _r.random() * 8)
       for _ in range(34)]


def night_bg(img, glow=0.0):
    put(img, np.ones((H, W), bool), "nsky")
    dither(img, YY > 40 + (1 - glow) * 140, 0.35 + 0.4 * glow, "nsky2")
    if glow > 0: dither(img, np.ones((H, W), bool), min(1, glow) * 0.6, "nsky2")
    if glow > 0.6: dither(img, np.ones((H, W), bool), (glow - 0.6) * 0.8, "dsky")


def sky_moons(img, t, full=0.0, n=34):
    for i, (x, y0, r, ph, sp) in enumerate(SKY[:n]):
        y = (y0 - t * sp) % 175
        a = ph * (1 - full)
        moon(img, x, y, r, light=(math.sin(a), 0.1, math.cos(a)))


def mo_sky(t, d):
    img = canvas(); night_bg(img); stars(img, t, 0.9, ymax=170)
    n = min(34, 1 + int(t * 14))
    sky_moons(img, t, 0, n)
    simple_ground(img, 0, W, 172, H - 172)
    dude(img, 84, 172, t, walk=False); dot(img, 84, 162, "s_skin")
    def ov(pil):
        chip(pil, "PACKED SKY")
        counter(pil, "MOONS UP RIGHT NOW", str(n))
    return img, ov, 0


def tip_k(t): return ease((t - L("weight", "together,", -0.2)) / 1.4)


def mo_weight(t, d):
    img = canvas(); stars(img, t, 0.7)
    k = tip_k(t); ang = 0.28 * k
    px, py = 90, 128
    rect(img, 88, py, 92, 160, "lgray"); rect(img, 78, 158, 102, 161, "lgray")
    lx, ly = px - 62 * math.cos(ang), py - 62 * math.sin(ang); rx, ry = px + 62 * math.cos(ang), py + 62 * math.sin(ang)
    line(img, lx, ly, rx, ry, "white")
    for x_, y_ in ((lx, ly), (rx, ry)):
        line(img, x_, y_, x_ - 12, y_ + 18, "lgray"); line(img, x_, y_, x_ + 12, y_ + 18, "lgray")
        rect(img, x_ - 16, y_ + 18, x_ + 17, y_ + 20, "white")
    simple_earth(img, lx, ly + 4, 13, rot=t * 0.1)
    rr = np.random.default_rng(2)
    n = pop_n(t, 0.2, 2.0)
    for i in range(n):
        row = i // 14; col_ = i % 14
        x_ = rx - 14 + col_ * 2.1 + (row % 2); y_ = ry + 16 - row * 2.2
        moon(img, x_, y_, 1.4)
    def ov(pil):
        chip(pil, "HEAVY MOONS")
        ptext(pil, "EARTH", lx, ly - 30, "white", 8); ptext(pil, "MOONS", min(150, rx), ry - 22, "white", 8)
        counter(pil, "MOONS VS EARTH", f"{1.23 * n / 100:.2f}X")
    return img, ov, 0


def full_k(t): return ease((t - 0.2) / max(0.6, L("bright", "full,", 0.2) - 0.2))
def glow_k(t): return ease((t - L("bright", "night", -0.2)) / 1.4)


def mo_bright(t, d):
    g = glow_k(t)
    img = canvas(); night_bg(img, g); stars(img, t, 0.9 * (1 - g), ymax=170)
    sky_moons(img, t, full_k(t))
    simple_ground(img, 0, W, 172, H - 172)
    dude(img, 84, 172, t, walk=False)
    if t > L("bright", "read", -0.3):
        rect(img, 86, 164, 91, 168, "book"); rect(img, 88, 164, 89, 168, "lgray")
    def ov(pil):
        chip(pil, "100X MOONLIGHT")
        counter(pil, "MOONLIGHT", f"{int(1 + 99 * g)}X")
    return img, ov, 0


def mo_tides(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, er = 90, 128, 30
    k = ease((t - L("tides", "pulling", -0.3)) / 1.0)
    ang = np.arctan2(YY - cy, XX - cx)
    bump = 3 + k * (4 * np.sin(ang * 3 + t * 4) + 3 * np.sin(ang * 5 - t * 6.3) + 2 * np.sin(ang * 2 + t * 2.1))
    m = np.hypot(XX - cx, YY - cy) <= er + np.clip(bump, 1, None)
    put(img, m, "s_ocean"); put(img, m & _CHK, "sky")
    earth_moons(img, cx, cy, er, t * 1.5, n=100, scale=0.8, spread=0.85)
    def ov(pil): chip(pil, "TIDE CHAOS")
    return img, ov, (1 if k > 0.5 and int(t * 10) % 5 == 0 else 0)


def mo_eclipse(t, d):
    img = canvas("dsky"); dither(img, YY > 100, 0.5, "dsky2")
    sx, sy = 90, 90
    sun(img, sx, sy, 13, t)
    cover = 0; n = 0
    for i in range(14):
        e = 0.15 + i * 0.32; q = (t - e) / 1.0
        yy = sy + ((i * 7) % 11 - 5) * 2
        if -0.1 < q < 1.1:
            x = -15 + 210 * q; moon(img, x, yy, 6 + (i % 3) * 2, light=(0, 0, -1))
            cover = max(cover, max(0, 1 - abs(x - sx) / 20) * (1 - abs(yy - sy) / 25))
        if q > 0.5: n += 1
    simple_ground(img, 0, W, 172, H - 172)
    dude(img, 70, 172, t, walk=False); dot(img, 70, 162, "s_skin")
    if cover > 0:
        img[:] = img * (1 - 0.6 * cover)
    def ov(pil):
        chip(pil, "ECLIPSE SEASON")
        counter(pil, "ECLIPSES THIS WEEK", str(n))
    return img, ov, 0


CRASH = [(0.25 + i * 0.16, (_r.random() - 0.5) * 120, (_r.random() - 0.5) * 70) for i in range(24)]


def mo_crash(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy = 90, 128
    t0 = L("crash", "tug", -0.3)
    left = 100
    for i, (e, ox, oy) in enumerate(CRASH):
        if t > t0 + e: left -= 3
    left = max(28, left)
    earth_moons(img, cx, cy, 22, t * (1 + 2 * ease((t - t0) / 2)), n=left, scale=0.9)
    for e, ox, oy in CRASH:
        q = t - (t0 + e)
        if 0 < q < 0.6:
            x, y = cx + ox, cy + oy
            if q < 0.1: put(img, disc_mask(x, y, 4), "white")
            for j in range(10):
                a = j * 0.63 + e * 10; r = 3 + q * 40
                dot(img, x + r * math.cos(a), y + r * math.sin(a), "orange" if j % 2 else "m_lit")
    def ov(pil):
        chip(pil, "MOON SMASH", bg="red")
        counter(pil, "MOONS LEFT", str(left), col="red" if left < 60 else "yellow")
    return img, ov, (2 if t > t0 and int(t * 10) % 3 == 0 else 0)


def ring_k(t): return ease((t - 0.2) / max(1.0, L("ring", "Earth...", 0) - 0.2))


def ring(img, cx, cy, rin, rout, tilt, k, t, front=None, col1="m_lit", col2="dust"):
    dx = (XX - cx); dy = (YY - cy) / tilt; d = np.hypot(dx, dy)
    band = (d > rin) & (d < rout)
    ang = (np.arctan2(dy, dx) + t * 0.3) % 6.283
    band &= (ang < k * 6.283 + 0.01)
    if front is not None: band &= (YY > cy) if front else (YY <= cy)
    put(img, band & (BAY < 0.55), col1); put(img, band & (BAY > 0.85), col2)


def mo_ring(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy = 90, 125; k = ring_k(t)
    ring(img, cx, cy, 38, 62, 0.3, k, t, front=False)
    simple_earth(img, cx, cy, 28, rot=t * 0.08)
    ring(img, cx, cy, 38, 62, 0.3, k, t, front=True)
    def ov(pil): chip(pil, "RING PLANET")
    return img, ov, 0


def sat_t(): return L("twist", "Saturn", -0.2)


def saturn(img, cx, cy, r, t, n_moons=0):
    ring(img, cx, cy, r * 1.3, r * 2.2, 0.32, 1, 0, front=False, col1="ringc", col2="sat2")
    m = disc_mask(cx, cy, r); put(img, m, "sat")
    for i in range(-3, 4):
        put(img, m & (np.abs(YY - (cy + i * r / 3.5)) < 1), "sat2")
    put(img, m & ((XX - cx) * 0.9 + (YY - cy) * 0.3 > r * 0.45) & _CHK, "sat2")
    ring(img, cx, cy, r * 1.3, r * 2.2, 0.32, 1, 0, front=True, col1="ringc", col2="sat2")
    rr = np.random.default_rng(5)
    for i in range(n_moons):
        a = rr.random() * 6.28 + t * (0.2 + rr.random() * 0.5); R = r * (2.4 + rr.random() * 2.2)
        dot(img, cx + R * math.cos(a), cy + R * 0.45 * math.sin(a), "white" if i % 4 else "lgray")


def mo_twist(t, d):
    t1 = sat_t()
    img = canvas(); stars(img, t, 0.9)
    found = L("twist", "128", -0.2)
    if t < t1:
        earth_moons(img, 90, 128, 26, t, n=100, scale=0.9); img[:] = img[..., [2, 0, 1]]
        n = 0
    else:
        q = ease((t - found) / 2.0)
        n = int(146 + 128 * q) if t > found else 146
        saturn(img, 90, 128, 24, t, n_moons=int(n * 0.55))
    if int(t * 30) % 11 == 0 and t >= t1:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < t1: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "SATURN, 2025", bg="purple")
            counter(pil, "SATURN'S MOONS", str(n), col="sat")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def lumpy(img, cx, cy, r, t, seed=1, col="m_lit", col2="m_mar"):
    a = np.arctan2(YY - cy, XX - cx); d = np.hypot(XX - cx, YY - cy)
    rr = r * (1 + 0.22 * np.sin(a * 3 + seed) + 0.12 * np.sin(a * 5 + seed * 2 + t * 0.2))
    m = d <= rr; put(img, m, col)
    put(img, m & ((XX - cx) * 0.8 + (YY - cy) * 0.4 > r * 0.3) & _CHK, col2)
    for ox, oy, cr in ((-0.3, -0.2, 0.2), (0.25, 0.3, 0.15)):
        put(img, m & disc_mask(cx + ox * r, cy + oy * r, cr * r), col2)
    return m


def chunk_t(): return L("kicker", "leftover", -0.2)


def mo_kicker(t, d):
    img = canvas(); stars(img, t, 0.8)
    ct = chunk_t()
    if t < ct:
        lumpy(img, 90, 120, 34, t, 1)
        line(img, 56, 168, 124, 168, "yellow"); line(img, 56, 164, 56, 172, "yellow"); line(img, 124, 164, 124, 172, "yellow")
    else:
        q = t - ct
        if q < 0.9:
            x1 = 30 + 50 * min(1, q / 0.5); x2 = 150 - 50 * min(1, q / 0.5)
            lumpy(img, x1, 120, 18, t, 2); lumpy(img, x2, 120, 14, t, 3)
            if q > 0.5: put(img, disc_mask(90, 120, 10 * (q - 0.5) * 4), "white")
        else:
            qq = q - 0.9
            rr = np.random.default_rng(8)
            for i in range(14):
                a = rr.random() * 6.28; sp = 18 + rr.random() * 40
                lumpy(img, 90 + math.cos(a) * sp * min(1.4, qq * 1.3), 120 + math.sin(a) * sp * min(1.4, qq * 1.3) * 0.7, 2 + rr.random() * 4, t, i)
    def ov(pil):
        chip(pil, "MOON CHUNKS")
        if t < ct: counter(pil, "SIZE", "A FEW KM")
        else: counter(pil, "MOON CRASH", "LEFTOVERS")
    return img, ov, (3 if 0.45 < t - ct < 0.8 else 0)


def mo_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    earth_moons(img, 90, 145 + 2 * math.sin(t * 1.3), 28, t, n=100)
    def ov(pil):
        ptext(pil, "FOLLOW", W / 2, 22, "yellow", 16)
        ptext(pil, "FOR MORE WHAT IFS", W / 2, 44, "white", 8)
        if int(t * 3) % 2: ptext(pil, "WHAT SHOULD", W / 2, 266, "pink", 8); ptext(pil, "EARTH GET NEXT?", W / 2, 278, "pink", 8)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=mo_hook, sky=mo_sky, weight=mo_weight, bright=mo_bright, tides=mo_tides,
          eclipse=mo_eclipse, crash=mo_crash, ring=mo_ring, twist=mo_twist, kicker=mo_kicker, outro=mo_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 0.9), "riser", 0)); ev.append((g("hook", hook_t()), "hit", 0))
    for i in range(8): ev.append((g("hook", hook_t() + 0.05 + i * 0.07), "pop", i))
    for i in range(10): ev.append((g("sky", 0.1 + i * 0.25), "pop", i))
    ev.append((g("sky", 3.0), "shimmer", 0))
    for i in range(8): ev.append((g("weight", 0.2 + i * 0.25), "pop", i))
    ev.append((g("weight", L("weight", "together,", -0.2)), "creak", 0)); ev.append((g("weight", L("weight", "together,", 1.2)), "thunk", 0))
    ev.append((g("bright", L("bright", "full,", 0.1)), "ding", 0)); ev.append((g("bright", L("bright", "night", -0.2)), "shimmer", 1))
    ev.append((g("tides", L("tides", "pulling", -0.3)), "slosh", 0)); ev.append((g("tides", L("tides", "slosh", -0.1)), "slosh", 1))
    for i in range(14):
        e = 0.15 + i * 0.32 + 0.5
        if e < scene("eclipse")["dur"] - 0.3 and i % 2 == 0: ev.append((g("eclipse", e), "thoom", i))
    t0 = L("crash", "tug", -0.3)
    for i, (e, _, _) in enumerate(CRASH):
        if i % 2 == 0: ev.append((g("crash", t0 + e), "crunch", i))
    ev.append((g("ring", 0.2), "whoosh", 0)); ev.append((g("ring", L("ring", "Saturn.", -0.1)), "sparkle", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", sat_t()), "whoosh", 1))
    for i in range(10): ev.append((g("twist", L("twist", "128", -0.2) + i * 0.2), "tick", i))
    ev.append((g("twist", L("twist", "274", -0.1)), "ding", 1))
    ev.append((g("kicker", chunk_t() + 0.5), "crunch", 30)); ev.append((g("kicker", chunk_t() + 0.9), "rumble", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    ev.append((g("outro", 1.2), "ding", 2))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
