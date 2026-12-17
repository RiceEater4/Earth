# "What if Earth was 2D" scenes. exec'd inside render.py's namespace.
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())

for k, v in dict(tag=(200, 110, 40), shadow=(3, 3, 10), m_lit=(194, 195, 199), m_mar=(131, 131, 150),
                 m_night=(42, 41, 70), steel=(150, 160, 175), steel2=(95, 105, 125), pencil=(250, 200, 60),
                 pencil2=(200, 140, 30), wood=(230, 190, 140), lead=(60, 60, 70), tape=(235, 225, 170),
                 graph=(70, 75, 90), hex=(120, 230, 255), gold=(240, 200, 70), gold2=(190, 130, 30),
                 house=(220, 120, 80), roof=(150, 50, 60), trunk=(120, 80, 50), leaf=(40, 160, 60),
                 dsky=(74, 143, 216), dsky2=(126, 196, 240)).items():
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


def line(img, x0, y0, x1, y1, col, dash=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        if dash and (i // dash) % 2: continue
        q = i / max(1, n); dot(img, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, col)


def outline(img, m, col="white", shadow=True):
    """Paper-cutout look: drop shadow + 1px white edge."""
    edge = (np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~m
    if shadow:
        sh = np.roll(np.roll(m | edge, 3, 0), 2, 1) & ~(m | edge)
        dither(img, sh, 0.7, "shadow")
    put(img, edge, col)


def paper_earth(img, cx, cy, r, rot=0.0, sx=1.0, ang=0.0, hi=None):
    """Earth as a flat paper circle: no shading. sx squashes it sideways (turning edge-on)."""
    sx = max(sx, 0.02)
    ca, sa = math.cos(ang), math.sin(ang)
    dx = (XX - cx) * ca + (YY - cy) * sa; dy = -(XX - cx) * sa + (YY - cy) * ca
    nx = dx / (r * sx); ny = -dy / r; d2 = nx * nx + ny * ny
    m = d2 <= 1
    if r * sx < 1.2: m = (np.abs(dx) <= 0.6) & (np.abs(dy) <= r)
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    lat = np.arcsin(np.clip(ny, -1, 1)); lon = (np.arctan2(nx, nz) / (2 * math.pi) + 0.5 + rot) % 1.0
    simple_surface(img, m, lon, 0.5 - lat / math.pi, np.ones((H, W)))
    outline(img, m)
    return m


def tdude(img, x, y, t, walk=True, shirt="s_shirt", lean=0, flip=False):
    dude(img, x, y, t, walk=walk, shirt=shirt, lean=lean)


# ---------------- scenes ----------------
def hook_t(): return L("hook", "2D", -0.05)


def fl_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cx, cy = 90, 140
    if t < th: simple_earth(img, cx, cy, 30, rot=t * 0.08)
    else:
        k = t - th; w = 1 + 0.18 * math.exp(-k * 5) * math.sin(k * 30)
        paper_earth(img, cx, cy, 32, rot=t * 0.08, sx=w, ang=0.08 * math.sin(t * 2))
        if k < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "WAS", W / 2, 36, "white", 12)
        ptext(pil, "2D?", W / 2, 54, "yellow", 20)
    return img, ov, (4 if 0 < t - th < 0.4 else 0)


def turn_t(): return L("flat", "thickness", -0.3), L("flat", "circle.", -0.3)


def fl_flat(t, d):
    img = canvas(); stars(img, t, 0.8)
    a, b = turn_t()
    k = ease((t - a) / 0.9) * (1 - ease((t - b) / 0.7))
    sx = math.cos(k * math.pi / 2)
    r = 40; cx, cy = 90, 118
    paper_earth(img, cx, cy, r, rot=t * 0.05, sx=sx)
    w = max(0.5, r * sx)
    if k > 0.02:
        line(img, cx - w - 6, cy - r - 8, cx + w + 6, cy - r - 8, "yellow")
        for x in (cx - w - 6, cx + w + 6): line(img, x, cy - r - 11, x, cy - r - 5, "yellow")
    def ov(pil):
        chip(pil, "PAPER PLANET")
        counter(pil, "THICKNESS", f"{int(round(12742 * (1 - ease((t - a) / 0.9)))):,} KM" if t < b else "0 KM")
    return img, ov, 0


def zip_t(): return L("line", "line,", -0.4)


def fl_line(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy, r = 90, 120, 42
    m = paper_earth(img, cx, cy, r, rot=0.2)
    zt = zip_t(); k = ease((t - zt) / 1.6)
    if k > 0:
        ang = np.arctan2(YY - cy, XX - cx); ang = (ang + math.pi / 2) % (2 * math.pi)
        dd = np.hypot(XX - cx, YY - cy)
        ring = (dd > r - 1.2) & (dd < r + 1.8) & (ang <= k * 2 * math.pi)
        put(img, ring, "yellow")
        if k < 1:
            a = k * 2 * math.pi - math.pi / 2; dot(img, cx + (r + 1) * math.cos(a), cy + (r + 1) * math.sin(a), "white", 2)
    def ov(pil):
        chip(pil, "SURFACE = A LINE")
        if t < zt + 0.8: counter(pil, "SURFACE", "510M KM²")
        else: counter(pil, "SURFACE", f"{int(40075 * k):,} KM")
    return img, ov, 0


def crowd_n(t):
    return ease((t - 0.3) / max(0.6, L("crowd", "everyone", 0) - 0.3))


def fl_crowd(t, d):
    img = canvas(); stars(img, t, 0.6)
    cx, cy, R = 90, 470, 330
    dd = np.hypot(XX - cx, YY - cy); m = dd <= R
    put(img, m, "s_land"); put(img, m & (dd < R - 3), "s_dirt"); dither(img, m & (dd < R - 3) & (BAY < 0.3), 1, "s_dirt2")
    outline(img, m, shadow=False)
    k = crowd_n(t); sq = ease((t - L("crowd", "everyone", 0)) / 0.8)
    sp = 12 - 7 * k - 1 * sq
    n = int(k * 60) + 1
    xs = [90 + (i - n / 2) * sp for i in range(n)]
    for i, x in enumerate(xs):
        if not (2 <= x <= W - 3): continue
        y = cy - math.sqrt(max(0, R * R - (x - cx) ** 2)) - 1
        tdude(img, x, y, t + i * 0.13, walk=False, shirt=["s_shirt", "s_pants", "red", "orange", "pink"][i % 5])
    def ov(pil):
        chip(pil, "STANDING ROOM ONLY")
        if sq <= 0: counter(pil, "PEOPLE", f"{8 * k:.1f} BILLION")
        else: counter(pil, "SPACE EACH", "5 MM")
    return img, ov, (1 if 0 < sq < 0.4 else 0)


def bonk_t(): return L("pass", "past", -0.1)
def climb_t(): return L("pass", "climb", -0.2)


def fl_pass(t, d):
    img = canvas(); stars(img, t, 0.6)
    gy = 160
    put(img, (YY >= gy) & (YY < gy + 2), "s_land"); put(img, (YY == gy + 2), "white")
    bt = bonk_t(); ct = climb_t()
    xa = min(84, 30 + t * 22); xb = max(96, 150 - t * 22)
    ya = gy
    if t > ct:
        q = min(1, (t - ct) / 1.6)
        xa = 84 + q * 24 + max(0, t - ct - 1.6) * 22
        ya = gy - 11 * math.sin(math.pi * q)
    walking_b = t < bt
    tdude(img, xb, gy, t, walk=walking_b, shirt="s_pants")
    tdude(img, xa, ya, t, walk=(t < bt or t > ct))
    def ov(pil):
        chip(pil, "NO SIDEWAYS")
        if bt < t < ct and int(t * 4) % 2: ptext(pil, "BONK!", 90, 128, "white", 8)
        counter(pil, "WAYS TO PASS", "1")
    return img, ov, (1 if 0 < t - bt < 0.2 else 0)


def fl_see(t, d):
    img = canvas(); stars(img, t, 0.6)
    gy = 160
    put(img, (YY >= gy) & (YY < gy + 2), "s_land"); put(img, (YY == gy + 2), "white")
    # house (hidden) and tree (blocking)
    hx = 138
    rect(img, hx, gy - 16, hx + 22, gy, "house")
    for i in range(9): rect(img, hx - 2 + i, gy - 16 - i, hx + 24 - i, gy - 15 - i, "roof")
    tx = 86
    rect(img, tx - 1, gy - 12, tx + 2, gy, "trunk"); put(img, disc_mask(tx, gy - 20, 9), "leaf"); dither(img, disc_mask(tx + 2, gy - 18, 7), 0.4, "s_land")
    ex, ey = 32, gy - 8
    tdude(img, 32, gy, t, walk=False)
    sc = ease((t - 0.3) / 1.2)
    for i in range(7):
        yy = gy - 30 + i * 5
        x_end = tx - 8 if (gy - 30 <= yy <= gy) else ex + 90
        x_end = ex + (x_end - ex) * sc
        for x in range(ex + 3, int(x_end), 2): dot(img, x, ey + (yy - ey) * (x - ex) / max(1, tx - ex), "yellow")
    # what you see: 1D strip
    strip = []
    for i in range(40):
        yy = gy - 40 + i * 1.2
        strip.append("leaf" if gy - 29 <= yy <= gy - 11 else ("trunk" if gy - 11 < yy < gy else ("s_land" if yy >= gy else "dsky")))
    for i, c_ in enumerate(strip):
        rect(img, 30 + i * 3, 66, 33 + i * 3, 78, c_)
    rect(img, 28, 64, 152, 65, "white"); rect(img, 28, 79, 152, 80, "white"); rect(img, 28, 64, 29, 80, "white"); rect(img, 151, 64, 152, 80, "white")
    def ov(pil):
        chip(pil, "1D VISION")
        ptext(pil, "WHAT YOU SEE", W / 2, 52, "lgray", 8)
        if t > L("see", "behind", -0.3) and int(t * 3) % 2: ptext(pil, "HIDDEN", hx + 11, gy - 40, "red", 8)
    return img, ov, 0


def split_t(): return L("eat", "split", -0.05)


def big_dude(img, cx, cy, half=0, off=0.0, tube=0.0):
    """Big flat paper dude. half: 0 both, -1 left only, 1 right only (offset by off)."""
    m = np.zeros((H, W), bool); col = np.zeros((H, W), np.int8)
    head = disc_mask(cx, cy - 34, 10); body = (np.abs(XX - cx) <= 12) & (YY >= cy - 22) & (YY <= cy + 12)
    legs = ((np.abs(XX - (cx - 6)) <= 3) | (np.abs(XX - (cx + 6)) <= 3)) & (YY > cy + 12) & (YY <= cy + 30)
    arms = ((np.abs(XX - (cx - 16)) <= 3) | (np.abs(XX - (cx + 16)) <= 3)) & (YY >= cy - 20) & (YY <= cy + 4)
    parts = [(head, "s_skin"), (body | arms, "s_shirt"), (legs, "s_pants")]
    for side in ((-1, 1) if half == 0 else (half,)):
        sel = (XX < cx) if side < 0 else (XX >= cx)
        shift = int(round(off * side))
        mm = np.zeros((H, W), bool)
        for pm, c_ in parts:
            pm2 = np.roll(pm & sel, shift, 1); put(img, pm2, c_); mm |= pm2
        outline(img, mm)
        if half == 0 and off == 0:
            for e in (-4, 4): dot(img, cx + e, cy - 36, "black")
    if tube > 0 and off == 0:
        for y in range(int(cy - 28), int(cy - 28 + 60 * tube), 2): dot(img, cx, y, "yellow"); dot(img, cx - 1, y, "yellow")


def fl_eat(t, d):
    img = canvas(); stars(img, t, 0.6)
    st = split_t(); tube = ease((t - L("eat", "tube", -0.2)) / 1.0)
    if t < st: big_dude(img, 90, 128, tube=tube)
    else:
        q = ease((t - st) / 0.7); big_dude(img, 90, 128, off=4 + 14 * q)
        if (t - st) < 0.5:
            for i in range(8): dot(img, 90 + (i % 2) * 2 - 1, 100 + i * 7 + (t - st) * 30, "white")
    def ov(pil):
        chip(pil, "NO STOMACH")
        if t > st and int(t * 4) % 2: ptext(pil, "!", W / 2, 66, "yellow", 16)
    return img, ov, (2 if 0 < t - st < 0.3 else 0)


def orbit_th(t): return t * 1.9


def ros(th, cx, cy):
    r = 52 + 20 * math.cos(th * 0.72)
    return cx + r * math.cos(th), cy + r * 0.95 * math.sin(th)


def fl_orbit(t, d):
    img = canvas(); stars(img, t, 0.8)
    cx, cy = 90, 120
    th = orbit_th(t)
    n = int(th / 0.03)
    for i in range(0, n, 2):
        x, y = ros(i * 0.03, cx, cy); dot(img, x, y, "lav" if i < n - 60 else "yellow")
    paper_earth(img, cx, cy, 20, rot=t * 0.1)
    x, y = ros(th, cx, cy)
    m = disc_mask(x, y, 5); put(img, m, "m_lit"); put(img, m & disc_mask(x + 2, y - 1, 1.5), "m_mar"); outline(img, m)
    def ov(pil):
        chip(pil, "WEIRD ORBITS")
        counter(pil, "LOOPS", str(int(th / (2 * math.pi))))
    return img, ov, 0


def tw_times(): return L("twist", "2004,", -0.2), L("twist", "One", -0.3)


def hexgrid(img, t, s=9, glow=1.0):
    h = s * math.sqrt(3)
    for j in range(-1, int(H / h) + 2):
        for i in range(-1, int(W / (3 * s)) + 2):
            for ox in (0, 1.5 * s):
                bx = i * 3 * s + ox + (t * 4) % (3 * s); by = j * h + (h / 2 if ox else 0)
                pts = [(bx + s * math.cos(a * math.pi / 3), by + s * math.sin(a * math.pi / 3)) for a in range(6)]
                for a in range(6):
                    (x0, y0), (x1, y1) = pts[a], pts[(a + 1) % 6]
                    line(img, x0, y0, x1, y1, "hex" if glow > 0.5 else "graph")
                for x_, y_ in pts: dot(img, x_, y_, "white")


def fl_twist(t, d):
    t1, t2 = tw_times()
    if t < t1:
        img = canvas("void"); stars(img, t, 0.9)
        paper_earth(img, 90, 125, 36, rot=t * 0.1); img[:] = img[..., [2, 0, 1]]
    elif t < t2:
        img = canvas("void"); stars(img, t, 0.6)
        # pencil lying down
        rect(img, 20, 120, 130, 132, "pencil"); rect(img, 20, 126, 130, 127, "pencil2")
        for x in range(130, 150):
            hh = int(6 * (150 - x) / 20); rect(img, x, 126 - hh, x + 1, 127 + hh, "wood" if x < 144 else "lead")
        # tape peeling a flake
        q = ease((t - L("twist", "peeled", -0.1)) / 1.6)
        tx0 = 70; lift = 34 * q
        for x in range(tx0, tx0 + 40):
            yy = 118 - lift * ((x - tx0) / 40) ** 1.2
            rect(img, x, int(yy) - 3, x + 1, int(yy), "tape")
            if q > 0.2 and x > tx0 + 12: dot(img, x, int(yy) + 1, "graph")
    else:
        img = canvas("void")
        hexgrid(img, t, 9, 1.0)
        dither(img, np.ones((H, W), bool), 0.15, "void")
    if int(t * 30) % 11 == 0 and t >= t1:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < t1: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 66, "white", 24)
        elif t < t2: chip(pil, "STICKY TAPE", bg="purple"); counter(pil, "YEAR", "2004", col="hex")
        else: chip(pil, "GRAPHENE", bg="purple"); counter(pil, "THICKNESS", "1 ATOM", col="hex")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def medal_t(): return L("kicker", "Nobel", -0.3)


def fl_kicker(t, d):
    img = canvas(); stars(img, t, 0.6)
    k = ease((t - 0.3) / 1.4)
    # steel beam bending (left)
    for x in range(14, 80):
        u = (x - 47) / 33; sag = 14 * k * (1 - u * u)
        rect(img, x, int(125 + sag), x + 1, int(129 + sag), "steel"); dot(img, x, int(129 + sag), "steel2")
    rect(img, 10, 125, 14, 150, "steel2"); rect(img, 79, 125, 83, 150, "steel2")
    rect(img, 37, int(111 + 14 * k), 57, int(124 + 14 * k), "dgray")
    # graphene sheet holding (right)
    for x in range(100, 166):
        dot(img, x, 127, "hex" if (x // 3) % 2 else "graph"); dot(img, x, 128, "graph")
    rect(img, 96, 125, 100, 150, "steel2"); rect(img, 165, 125, 169, 150, "steel2")
    rect(img, 123, 113, 143, 126, "dgray")
    mt = medal_t()
    if t > mt:
        q = min(1, (t - mt) / 0.5); y = -20 + 100 * (1 - (1 - q) ** 3)
        line(img, 82, y - 30, 90, y - 10, "red"); line(img, 98, y - 30, 90, y - 10, "blue")
        m = disc_mask(90, y, 10); put(img, m, "gold"); put(img, m & disc_mask(92, y + 2, 7) & (BAY > 0.5), "gold2"); outline(img, m, shadow=False)
    def ov(pil):
        chip(pil, "STRONGER THAN STEEL")
        ptext(pil, "STEEL", 47, 155, "lgray", 8); ptext(pil, "GRAPHENE", 133, 155, "hex", 8)
        ptext(pil, "KG", 47, int(114 + 14 * k), "white", 8); ptext(pil, "KG", 133, 116, "white", 8)
        counter(pil, "STRENGTH", f"{int(1 + 199 * k)}X")
        if t > mt + 0.5: ptext(pil, "NOBEL 2010", W / 2, 108, "gold", 8)
    return img, ov, 0


def fl_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    paper_earth(img, 90, 140 + 2 * math.sin(t * 1.3), 34, rot=t * 0.08, ang=0.06 * math.sin(t * 1.7))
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


SCENES = {k: _tagged(v) for k, v in dict(hook=fl_hook, flat=fl_flat, line=fl_line, crowd=fl_crowd, **{"pass": fl_pass},
          see=fl_see, eat=fl_eat, orbit=fl_orbit, twist=fl_twist, kicker=fl_kicker, outro=fl_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 1.2), "riser", 0)); ev.append((g("hook", hook_t()), "fwip", 0))
    a, b = turn_t()
    ev.append((g("flat", a), "whoosh", 0))
    for i in range(6): ev.append((g("flat", a + i * 0.15), "tick", i))
    ev.append((g("flat", a + 0.95), "ding", 0)); ev.append((g("flat", b), "whoosh", 1))
    ev.append((g("line", zip_t()), "zip", 0)); ev.append((g("line", zip_t() + 1.6), "ding", 1))
    for i in range(14): ev.append((g("crowd", 0.3 + i * 0.25), "pop", i))
    ev.append((g("crowd", L("crowd", "everyone", 0)), "squish", 0))
    for i in range(4): ev.append((g("pass", 0.2 + i * 0.5), "step", i))
    ev.append((g("pass", bonk_t()), "bonk", 0))
    for i in range(4): ev.append((g("pass", climb_t() + i * 0.3), "climb", i))
    ev.append((g("pass", climb_t() + 1.6), "boing", 0))
    ev.append((g("see", 0.3), "scan", 0)); ev.append((g("see", L("see", "behind", -0.3)), "buzz", 0))
    ev.append((g("eat", L("eat", "Eating", 0)), "gulp", 0)); ev.append((g("eat", split_t()), "rip", 0))
    th0 = 0
    for i in range(1, 6):
        tt = i * 2 * math.pi / 1.9
        if tt < scene("orbit")["dur"]: ev.append((g("orbit", tt), "loop", i))
    ev.append((g("orbit", L("orbit", "flower", 0)), "sparkle", 0))
    t1, t2 = tw_times()
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", L("twist", "peeled", -0.1)), "rip", 1))
    ev.append((g("twist", t2), "sparkle", 1))
    ev.append((g("kicker", 0.3), "creak", 0)); ev.append((g("kicker", medal_t() + 0.5), "ding", 2))
    ev.append((g("kicker", medal_t() + 0.55), "sparkle", 2))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    ev.append((g("outro", 1.2), "ding", 1))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
