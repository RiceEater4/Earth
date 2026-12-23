# "What if there were 100 Earths" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), nsky=(16, 22, 50), nsky2=(30, 40, 80), sat=(230, 200, 140), sat2=(190, 150, 90),
                 ringc=(210, 190, 150), molt=(255, 120, 30), molt2=(200, 50, 20), crust=(80, 40, 30),
                 gal=(180, 170, 230), gal2=(110, 100, 170), core=(255, 240, 200), trunk=(110, 70, 45)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 108; BEAT = 60 / BPM
FULL = (0.0, 0.0, 1.0)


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


def mini_earth(img, x, y, r, t=0.0, light=(-0.95, 0.05, 0.3)):
    """Earth at any size: big ones get continents, tiny ones a blue/green dot."""
    if r >= 4: simple_earth(img, x, y, r, rot=t * 0.08, light=light); return
    if r < 1.3:
        dot(img, x, y, "s_ocean"); return
    put(img, disc_mask(x, y, r), "s_ocean")
    put(img, disc_mask(x - r * 0.3, y - r * 0.2, r * 0.45), "s_land")
    put(img, disc_mask(x + r * 0.4, y + r * 0.4, r * 0.6) & _CHK, "s_night")


def molten(img, cx, cy, r, t, seed=1):
    a = np.arctan2(YY - cy, XX - cx); d = np.hypot(XX - cx, YY - cy)
    rr = r * (1 + 0.16 * np.sin(a * 3 + seed + t * 2) + 0.08 * np.sin(a * 5 - t * 3 + seed))
    m = d <= rr; put(img, m, "molt")
    put(img, m & (np.sin((XX - cx) * 0.5 + seed) * np.cos((YY - cy) * 0.45 + t) > 0.45), "crust")
    put(img, m & ((XX - cx) * 0.7 + (YY - cy) * 0.7 > r * 0.35) & _CHK, "molt2")
    put(img, m & (d < r * 0.35), "yellow")
    dither(img, (d <= rr + 3) & ~m, 0.35, "red")


def ring(img, cx, cy, rin, rout, tilt, front=None, col1="ringc", col2="sat2"):
    dx = (XX - cx); dy = (YY - cy) / tilt; d = np.hypot(dx, dy)
    band = (d > rin) & (d < rout)
    if front is not None: band &= (YY > cy) if front else (YY <= cy)
    put(img, band & (BAY < 0.55), col1); put(img, band & (BAY > 0.85), col2)


def saturn(img, cx, cy, r):
    ring(img, cx, cy, r * 1.3, r * 2.1, 0.32, front=False)
    m = disc_mask(cx, cy, r); put(img, m, "sat")
    for i in range(-3, 4): put(img, m & (np.abs(YY - (cy + i * r / 3.5)) < 1), "sat2")
    put(img, m & ((XX - cx) * 0.9 + (YY - cy) * 0.3 > r * 0.45) & _CHK, "sat2")
    ring(img, cx, cy, r * 1.3, r * 2.1, 0.32, front=True)


# ---------------- scenes ----------------
def hook_t(): return L("hook", "100", -0.05)


GRIDP = [(10 + (i % 10) * 17.8, 70 + (i // 10) * 13.5) for i in range(100)]


def em_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t()
    if t < th:
        mini_earth(img, 90, 140, 28, t)
    else:
        q = t - th; n = min(100, 1 + int(q * 140)); k = ease(q / 0.8)
        for i in range(n):
            gx, gy = GRIDP[i]
            mini_earth(img, 90 + (gx - 90) * k, 140 + (gy - 140) * k, 28 - 22.5 * k, t)
    if t >= th and t - th < 0.1: img[:] = img * 0.4 + P["white"] * 0.6
    def ov(pil):
        ptext(pil, "WHAT IF THERE WERE", W / 2, 18, "white", 8)
        ptext(pil, "100 EARTHS?" if t >= th else "1 EARTH?", W / 2, 34, "s_ocean" if t < th else "yellow", 12)
    return img, ov, (3 if 0 < t - th < 0.4 else 0)


def em_ring(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, R = 90, 125, 70
    sun(img, cx, cy, 10, t)
    for u in range(0, 360, 4):
        a = math.radians(u); dot(img, cx + R * math.cos(a), cy + R * math.sin(a), "navy")
    n = 1 if t < 0.5 else min(100, 1 + int((t - 0.5) * 60))
    for i in range(n):
        a = i / 100 * 6.283 + t * 0.25
        mini_earth(img, cx + R * math.cos(a), cy + R * math.sin(a), 1.6 if i else 3.5, t)
    def ov(pil):
        chip(pil, "EARTH NECKLACE")
        counter(pil, "EARTHS IN OUR ORBIT", str(n))
    return img, ov, 0


def em_sky(t, d):
    img = canvas("nsky"); dither(img, YY > 100, 0.5, "nsky2"); stars(img, t, 0.8, ymax=170)
    base = 172
    k = ease((t - L("sky", "glowing", -0.3)) / 1.0)
    for j in range(9):
        q = j / 8; x = 15 + 150 * q; y = 160 - 80 * math.sin(math.pi * q)
        dd = abs(j - 4)
        r = [6, 3.5, 2.2, 1.6, 1.2][dd]
        if r >= 2: dither(img, disc_mask(x, y, r + 3 + 2 * k), 0.25 + 0.3 * k, "blue")
        mini_earth(img, x, y, r, t, light=(0.6, 0.2, 0.8))
    simple_ground(img, 0, W, base, H - base)
    dude(img, 90, base, t, walk=False)
    km = 9.4 * ease((t - L("sky", "9 MILLION", -0.1)) / 0.8)
    def ov(pil):
        chip(pil, "EARTHS IN THE SKY", bg="navy")
        counter(pil, "NEXT EARTH", f"{km:.1f}M KM", y=242, col="blue")
    return img, ov, 0


def em_trip(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - 0.3) / max(1, d - 0.6))
    mini_earth(img, 30, 130, 20, t); mini_earth(img, 150, 130, 20, t + 3)
    for x in range(52, 129, 4): dot(img, x, 130 - 30 * math.sin(math.pi * (x - 52) / 76), "dgray")
    x = 52 + 76 * k; y = 130 - 30 * math.sin(math.pi * k); ang = math.atan2(-30 * math.pi / 76 * math.cos(math.pi * k), 1)
    ca, sa = math.cos(ang), math.sin(ang)
    for j in range(-4, 5):
        for w in (-1, 0, 1):
            dot(img, x + j * ca - w * sa, y + j * sa + w * ca, "white" if j > -3 else "lgray")
    dot(img, x + 5 * ca, y + 5 * sa, "red")
    for j in range(1, 8):
        dot(img, x - (4 + j) * ca + math.sin(t * 30 + j), y - (4 + j) * sa, "orange" if j < 4 else "yellow")
    day = max(1, int(round(73 * k)))
    def ov(pil):
        chip(pil, "NEXT-DOOR EARTH")
        counter(pil, "ROCKET TRIP", f"DAY {day}")
    return img, ov, 0


def em_people(t, d):
    img = canvas(); stars(img, t, 0.7)
    t0 = L("people", "people", -0.2)
    shown = 0
    for i in range(30):
        x = 18 + (i % 6) * 29; y = 70 + (i // 6) * 22
        mini_earth(img, x, y, 6, t + i)
        if t > t0 + i * 0.04:
            shown += 1
            for j in range(3):
                px = x - 4 + j * 4; py = y - 6 - (1 if int(t * 6 + i + j) % 2 else 0)
                dot(img, px, py - 2, "s_skin"); dot(img, px, py - 1, ["s_shirt", "blue", "yellow"][j]); dot(img, px, py, "s_pants")
    k = ease((t - L("people", "800", -0.4)) / 1.0)
    val = int(8 + 792 * k)
    def ov(pil):
        chip(pil, "100 EARTHS OF PEOPLE")
        counter(pil, "HUMANS", f"{val} BILLION", y=242, size=12)
    return img, ov, 0


def em_tug(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, R = 90, 125, 70
    sun(img, cx, cy, 10, t)
    k = ease((t - L("tug", "tug", -0.3)) / 2.0)
    for i in range(100):
        a = i / 100 * 6.283 + t * 0.25
        wob = k * (12 * math.sin(i * 1.7 + t * 2.5) + 8 * math.sin(i * 0.6 - t * 1.3))
        a += k * 0.08 * math.sin(i * 2.3 + t)
        mini_earth(img, cx + (R + wob) * math.cos(a), cy + (R + wob) * math.sin(a) * (1 - 0.2 * k * math.sin(i)), 1.6, t)
    def ov(pil): chip(pil, "ORBIT CHAOS", bg="red")
    return img, ov, (1 if k > 0.5 and int(t * 10) % 4 == 0 else 0)


def em_crash(t, d):
    img = canvas(); stars(img, t, 0.8)
    t0 = L("crash", "collide,", -0.2)
    pairs = [(40, 100), (130, 90), (70, 160), (150, 165), (30, 175), (95, 60)]
    left = 100
    for i, (x, y) in enumerate(pairs):
        e = t0 + i * 0.55; q = t - e
        if q < 0:
            mini_earth(img, x - 14, y, 8, t); mini_earth(img, x + 14, y, 8, t)
        elif q < 0.4:
            s = 14 * (1 - q / 0.4)
            mini_earth(img, x - s, y, 8, t); mini_earth(img, x + s, y, 8, t)
        else:
            molten(img, x, y, 11, t, i)
            if q < 0.6: put(img, disc_mask(x, y, 6 + (q - 0.4) * 60), "white")
            for j in range(12):
                a = j * 0.52 + i; rr = 12 + (q - 0.4) * 35
                if q < 2: dot(img, x + rr * math.cos(a), y + rr * math.sin(a), "orange" if j % 2 else "molt2")
    if t > t0: left = max(9, 100 - int((t - t0) / 0.035))
    def ov(pil):
        chip(pil, "EARTH SMASH", bg="red")
        counter(pil, "EARTHS LEFT", str(left), col="red" if left < 60 else "yellow")
    sh = any(0.4 < t - (t0 + i * 0.55) < 0.7 for i in range(len(pairs)))
    return img, ov, (2 if sh else 0)


def em_mass(t, d):
    img = canvas(); stars(img, t, 0.7)
    k = ease((t - L("mass", "more", -0.2)) / 1.0); ang = -0.26 * k
    px, py = 90, 132
    rect(img, 88, py, 92, 170, "lgray"); rect(img, 78, 168, 102, 171, "lgray")
    lx, ly = px - 60 * math.cos(ang), py - 60 * math.sin(ang); rx, ry = px + 60 * math.cos(ang), py + 60 * math.sin(ang)
    line(img, lx, ly, rx, ry, "white")
    for x_, y_ in ((lx, ly), (rx, ry)):
        line(img, x_, y_, x_ - 12, y_ + 18, "lgray"); line(img, x_, y_, x_ + 12, y_ + 18, "lgray")
        rect(img, x_ - 16, y_ + 18, x_ + 17, y_ + 20, "white")
    # pile of 100 earths on the left pan (they're heavier: left goes down when ang < 0)
    for i in range(100):
        row = i // 11; col_ = i % 11
        if row > 8: break
        mini_earth(img, lx - 13 + col_ * 2.6 + (row % 2) * 1.3, ly + 16 - row * 2.6, 1.4, t)
    saturn(img, rx, ry + 6, 8)
    def ov(pil):
        chip(pil, "WEIGH-IN")
        ptext(pil, "100 EARTHS", max(46, lx), ly - 12, "blue", 8); ptext(pil, "SATURN", min(150, rx), ry - 22, "sat", 8)
        counter(pil, "EARTH MASSES", "100 VS 95")
    return img, ov, 0


GAL = []
_r = np.random.default_rng(41)
for _ in range(900):
    arm = _r.integers(0, 2); u = _r.random() ** 0.8 * 4.2
    a = u * 1.25 + arm * math.pi + _r.normal(0, 0.18); rr = 6 + u * 16 + _r.normal(0, 2.5)
    GAL.append((rr * math.cos(a), rr * math.sin(a), _r.random()))
BLUES = [(x, y) for x, y, q in GAL if q < 0.12]


def em_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tg = L("twist", "Scientists", -0.1)
    cx, cy = 90, 125
    if t < tg:
        mini_earth(img, cx, cy, 30, t); img[:] = img[..., [2, 0, 1]]
    else:
        rot = t * 0.15
        cr, sr = math.cos(rot), math.sin(rot)
        put(img, disc_mask(cx, cy, 9), "gal2"); dither(img, disc_mask(cx, cy, 14), 0.5, "gal2"); put(img, disc_mask(cx, cy, 5), "core")
        for x, y, q in GAL:
            X = x * cr - y * sr; Y = (x * sr + y * cr) * 0.8
            dot(img, cx + X, cy + Y, "gal" if q > 0.5 else "gal2")
        kb = ease((t - L("twist", "300", -0.2)) / 1.2)
        for i, (x, y) in enumerate(BLUES):
            if i / len(BLUES) > kb: break
            X = x * cr - y * sr; Y = (x * sr + y * cr) * 0.8
            dot(img, cx + X, cy + Y, "s_ocean"); dot(img, cx + X + 1, cy + Y, "s_land")
    val = int(300 * ease((t - L("twist", "300", -0.2)) / 1.2))
    if int(t * 30) % 11 == 0 and t >= tg:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < tg: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        else:
            chip(pil, "OUR GALAXY", bg="purple")
            counter(pil, "EARTH-LIKE PLANETS", f"{val} MILLION", y=242, col="blue", size=12)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def em_kicker(t, d):
    img = canvas(); stars(img, t, 1.0)
    mini_earth(img, 22, 125, 14, t)
    put(img, disc_mask(158, 125, 10), "brown"); put(img, disc_mask(161, 128, 7) & _CHK, "dbrown"); put(img, disc_mask(154, 121, 3), "peach")
    mini_sun = None
    for x in range(38, 149, 3): dot(img, x, 125, "dgray")
    tv = L("kicker", "Voyager", -0.2)
    k = ease((t - tv) / max(1, d - tv - 0.2)) if t > tv else 0
    vx = 40 + 6 * k
    if t > tv:
        rect(img, vx - 1, 123, vx + 2, 127, "lgray"); line(img, vx - 5, 125, vx + 5, 125, "white")
        put(img, disc_mask(vx + 3, 121, 3) & (XX >= vx + 2), "white")
    yrs = int(73000 * ease((t - L("kicker", "70,000", -0.4)) / 1.0))
    def ov(pil):
        chip(pil, "PROXIMA B")
        ptext(pil, "EARTH", 24, 145, "s_ocean", 8); ptext(pil, "PROXIMA B", 140, 104, "peach", 8)
        if t > tv:
            ptext(pil, "VOYAGER", vx + 8, 136, "white", 8)
            counter(pil, "VOYAGER TRIP", f"{yrs:,} YEARS", col="orange", size=12)
        else: counter(pil, "DISTANCE", "4.2 LIGHT-YEARS", size=12)
    return img, ov, 0


def em_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    cx, cy = 90, 145 + 2 * math.sin(t * 1.3)
    pos = []
    for i in range(40):
        a = i / 40 * 6.283 + t * 0.4; pos.append((cx + 58 * math.cos(a), cy + 18 * math.sin(a), math.sin(a) > 0))
    for x, y, f in pos:
        if not f: mini_earth(img, x, y, 2.2, t)
    mini_earth(img, cx, cy, 28, t)
    for x, y, f in pos:
        if f: mini_earth(img, x, y, 2.6, t)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=em_hook, ring=em_ring, sky=em_sky, trip=em_trip, people=em_people,
          tug=em_tug, crash=em_crash, mass=em_mass, twist=em_twist, kicker=em_kicker, outro=em_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 0.9), "riser", 0)); ev.append((g("hook", hook_t()), "hit", 0))
    for i in range(8): ev.append((g("hook", hook_t() + 0.05 + i * 0.08), "pop", i))
    for i in range(10): ev.append((g("ring", 0.5 + i * 0.16), "pop", i))
    ev.append((g("sky", L("sky", "glowing", -0.3)), "shimmer", 0))
    ev.append((g("trip", 0.3), "launch", 0))
    for i in range(8): ev.append((g("trip", 0.5 + i * 0.3), "tick", i))
    ev.append((g("trip", scene("trip")["dur"] - 0.25), "ding", 0))
    for i in range(10): ev.append((g("people", L("people", "people", -0.2) + i * 0.12), "blip", i))
    ev.append((g("tug", L("tug", "tug", -0.3)), "wobble", 0))
    t0 = L("crash", "collide,", -0.2)
    for i in range(6): ev.append((g("crash", t0 + i * 0.55 + 0.4), "smash", i))
    ev.append((g("mass", L("mass", "more", -0.2)), "creak", 0)); ev.append((g("mass", L("mass", "more", 0.8)), "thunk", 0))
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0))
    for i in range(10): ev.append((g("twist", L("twist", "300", -0.2) + i * 0.12), "tick", i))
    ev.append((g("kicker", L("kicker", "Voyager", -0.2)), "beep", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
