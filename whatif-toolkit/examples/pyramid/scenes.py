# "What if Earth was shaped like a pyramid" scenes. exec'd inside render.py's namespace.
from scipy.ndimage import distance_transform_edt as _edt

for k, v in dict(tag=(200, 110, 40), ocean=(40, 130, 230), land=(80, 190, 90), land2=(50, 150, 75),
                 atmo=(90, 160, 255), sea2=(90, 190, 250), sand=(230, 200, 120), sand2=(190, 150, 80),
                 rock=(140, 130, 120), rock2=(95, 88, 82), skin=(240, 190, 150), cice=(170, 230, 255),
                 cpur=(60, 30, 110), cpur2=(110, 60, 170), crs=(150, 150, 165), crs2=(100, 100, 120),
                 hud=(80, 255, 140), panel=(60, 110, 220), gold=(230, 190, 80), camel=(200, 150, 90)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)

BPM = 104; BEAT = 60 / BPM


def chip(pil, txt, y=34, col="white", bg="black"):
    d = ImageDraw.Draw(pil); f = font(FONT_PX, 8)
    w = d.textlength(txt, font=f); x0 = (W - w) / 2 - 6; x1 = (W + w) / 2 + 6; y0 = y - 5; y1 = y + 12
    d.rectangle([x0, y0, x1, y1], fill=C[bg]); d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["white"])
    d.text((W / 2, y), txt, font=f, fill=C[col], anchor="mt")
    px = pil.load()
    for cx_, cy_ in ((int(x0), int(y0)), (int(x1), int(y0)), (int(x0), int(y1)), (int(x1), int(y1))):
        if 0 <= cx_ < W and 0 <= cy_ < H:
            ox = min(W - 1, max(0, cx_ - 1 if cx_ == int(x0) else cx_ + 1)); px[cx_, cy_] = px[ox, cy_]


def counter(pil, label, value, y=226, col="yellow"):
    ptext(pil, label, W / 2, y, "lgray", 8)
    ptext(pil, value, W / 2, y + 12, col, 16)


def dot(img, x, y, col, r=0):
    if r <= 0:
        if 0 <= x < W and 0 <= y < H: img[int(y), int(x)] = P[col]
    else: put(img, disc_mask(x, y, r), col)


def L(sid, w, off=0.0): return word_time(sid, w) + off
def scene(sid): return next(x for x in timeline if x["id"] == sid)
def poly_mask(pts):
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(float(a), float(b)) for a, b in pts], fill=255)
    return np.asarray(m) > 0


def line(img, x0, y0, x1, y1, col, w=0):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        q = i / max(1, n); dot(img, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, col, w)


# ---------------- the pyramid planet ----------------
_K = 146.6 / 230.3 * 2           # height / half-base  (Great Pyramid proportions)
_HB = _K / 4                     # base sits _HB below the centre of mass
PV = np.array([[0, _K - _HB, 0], [1, -_HB, 1], [-1, -_HB, 1], [-1, -_HB, -1], [1, -_HB, -1]], float)
FACES = [(1, 2, 0), (2, 3, 0), (3, 4, 0), (4, 1, 0), (1, 4, 2)]       # 4 sides (A,B,apex) + base (A,B,C=corner)
PR = 0.80                         # equal-area-ish radius in model units for the morph


def _rot(v, yaw, pitch):
    pitch = -pitch
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    x = v[..., 0] * cy + v[..., 2] * sy; z = -v[..., 0] * sy + v[..., 2] * cy; y = v[..., 1]
    y2 = y * cp - z * sp; z2 = y * sp + z * cp
    return np.stack([x, y2, z2], -1)


def pyramid(img, cx, cy, s, yaw=0.0, pitch=0.35, light=(-0.65, 0.55, -0.55), seas=None, glow=True,
            lightmul=1.0, flat=None):
    """Draws the pyramid planet. Returns (mask, per-face masks)."""
    V = _rot(PV, yaw, pitch); sx = cx + V[:, 0] * s; sy = cy - V[:, 1] * s
    Lv = np.array(light, float); Lv /= np.linalg.norm(Lv)
    allm = np.zeros((H, W), bool); fm = []
    for fi, (a, b, c) in enumerate(FACES):
        A, B, Cc = V[a], V[b], V[c]; n = np.cross(B - A, Cc - A)
        cen = (A + B + Cc) / 3
        if np.dot(n, cen - _rot(np.zeros(3), yaw, pitch)) < 0: n = -n
        n /= np.linalg.norm(n)
        if n[2] >= 0: fm.append(None); continue
        if fi < 4: pts = [(sx[a], sy[a]), (sx[b], sy[b]), (sx[c], sy[c])]
        else: pts = [(sx[i], sy[i]) for i in (1, 4, 3, 2)]
        m = poly_mask(pts); fm.append(m)
        if not m.any(): continue
        # affine (s,t) on the face:  P = A + s(B-A) + t(C-A)
        ex1, ey1 = sx[b] - sx[a], sy[b] - sy[a]; ex2, ey2 = sx[c] - sx[a], sy[c] - sy[a]
        det = ex1 * ey2 - ex2 * ey1
        if abs(det) < 1e-6: continue
        px_, py_ = XX - sx[a], YY - sy[a]
        ss = (px_ * ey2 - py_ * ex2) / det; tt = (ex1 * py_ - ey1 * px_) / det
        if fi < 4: u = np.clip(ss / np.clip(1 - tt, 1e-3, None), 0, 1); v = np.clip(tt, 0, 1)
        else: u, v = np.clip(ss, 0, 1), np.clip(tt, 0, 1)
        land = EMAP[((v * 40 + 8 + fi * 5).astype(int)) % 64, ((u * 58 + fi * 30).astype(int)) % 128] > 0.5
        if seas is not None:
            if fi < 4: d = np.hypot((u - 0.5) * (1 - v) * 2.0, (v - 0.36) * 1.5)
            else: d = np.hypot(u - 0.5, v - 0.5) * 1.4
            water = d < 0.42 * seas[fi]; rim = (d < 0.42 * seas[fi] + 0.06) & ~water
            put(img, m, "land"); dither(img, m & (BAY > 0.7), 1, "land2"); put(img, m & rim, "sand")
            put(img, m & water, "ocean"); dither(img, m & water & (BAY > 0.85), 1, "sea2")
        else:
            put(img, m & ~land, "ocean"); put(img, m & land, "land"); dither(img, m & land & (BAY > 0.7), 1, "land2")
            put(img, m & land & (np.abs(v - 0.5) < 0.07) & (BAY < 0.5), "sand")
        if fi < 4: put(img, m & (v > 0.8), "white")
        lam = float(np.dot(n, Lv)) * lightmul if flat is None else flat[fi]
        if lam < 0.12:
            dk = m & ~(m & (v > 0.8) if fi < 4 else np.zeros_like(m))
            put(img, dk & ~(img[..., 2] > 200) , "dblue"); put(img, m & (img[..., 2] > 200) & (img[..., 0] < 100), "navy")
            if fi < 4: put(img, m & (v > 0.8), "navy")
        elif lam < 0.35: dither(img, m, 0.5, "navy")
        allm |= m
    # bright edges
    for i, j in [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (2, 3), (3, 4), (4, 1)]:
        pass
    if glow:
        dd = _edt(~allm); dither(img, (dd > 0) & (dd < 2.5), 0.55, "atmo")
    return allm


def sand_burst(img, cx, cy, k, n=60, seed=3):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.random() * 6.283; sp = 30 + r.random() * 90
        dot(img, cx + math.cos(a) * sp * k, cy + math.sin(a) * sp * k + 25 * k * k, "sand" if i % 3 else "sand2")


# ---------------- scenes ----------------
def hook_t(): return L("hook", "pyramid?", -0.05)


def pm_hook(t, d):
    img = canvas(); stars(img, t, 0.8)
    th = hook_t(); cy = 138
    if t < th:
        sphere(img, 90, cy, 44, "earth", rot=t * 0.15)
    else:
        k = t - th; sc = 48 * (1 + 0.25 * math.exp(-k * 7) * math.cos(k * 25))
        pyramid(img, 90, cy, sc, yaw=0.6 + t * 0.4)
        if k < 0.9: sand_burst(img, 90, cy, k)
        if k < 0.12: img[:] = img * 0.35 + P["white"] * 0.65
    def ov(pil):
        ptext(pil, "WHAT IF EARTH", W / 2, 22, "white", 8)
        ptext(pil, "WAS A", W / 2, 36, "white", 12)
        ptext(pil, "PYRAMID?", W / 2, 54, "sand", 20)
    return img, ov, (4 if 0 < t - th < 0.5 else 0)


def pm_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    pyramid(img, 90, 112 + 2 * math.sin(t * 1.3), 52, yaw=0.6 + t * 0.4, pitch=0.3)
    k = ease((t - L("shape", "seventeen", -0.3)) / 1.6)
    if k > 0:
        x0, x1 = 90 - 72 * k, 90 + 72 * k
        line(img, x0, 182, x1, 182, "yellow")
        for x in (x0, x1): line(img, x, 178, x, 186, "yellow")
    def ov(pil):
        chip(pil, "PYRAMID PLANET")
        if k > 0: counter(pil, "BASE", f"{int(17000 * k):,} KM")
    return img, ov, 0


def slope_k(t):
    return ease((t - L("slope", "Walk", -0.2)) / max(1.0, scene("slope")["dur"] - L("slope", "Walk", -0.2) - 0.6))


def pm_slope(t, d):
    img = canvas(); stars(img, t, 0.9, ymax=150)
    # ground = one flat face seen from the side; the edge is at the right, then the next face drops away
    gy = 150; ex = 150
    put(img, (YY >= gy) & (XX < ex), "land"); dither(img, (YY >= gy) & (XX < ex) & (YY > gy + 2), 0.5, "land2")
    put(img, (YY >= gy) & (XX < 60) & (YY < gy + 3), "ocean")
    put(img, (XX >= ex) & (YY >= gy + (XX - ex) * 1.3), "land2"); dither(img, (XX >= ex) & (YY >= gy + (XX - ex) * 1.3), 0.4, "dgreen")
    rect(img, 0, gy + 34, W, H, "void"); stars(img, t + 3, 0.6)
    put(img, (YY >= gy + 34) & (YY < gy + 36) & (XX < ex + 26), "land2")
    k = slope_k(t)
    x = 60 + 70 * k; step = int(t * (6 - 4 * k)) % 2
    ang = math.radians(50 * k)
    # the guy leans back toward the face centre
    lean = int(round(10 * k))
    for j in range(24):
        off = int(lean * (24 - j) / 24)
        col = "peach" if j < 6 else ("red" if j < 16 else "navy")
        w_ = 6 if j < 6 else 8
        if j >= 16 and step and k > 0.05 and j > 19: rect(img, x - off + 6, gy - 24 + j, x - off + 10, gy - 23 + j, "navy")
        rect(img, x - off + (1 if j < 6 else 0), gy - 24 + j, x - off + w_ + (1 if j < 6 else 0), gy - 23 + j, col)
    dot(img, x - lean + 4, gy - 21, "black")
    if k > 0.5 and int(t * 6) % 2: dot(img, x - lean + 9, gy - 26, "sky", 1); dot(img, x - lean + 11, gy - 22, "sky")
    # gravity arrow: straight down in the middle, tilting toward the centre near the edge
    ax, ay = x + 4, gy - 52; L_ = 22
    bx, by = ax - math.sin(ang) * L_, ay + math.cos(ang) * L_
    line(img, ax, ay, bx, by, "yellow")
    for s_ in (-0.5, 0.5):
        a2 = math.atan2(by - ay, bx - ax) + math.pi + s_
        line(img, bx, by, bx + math.cos(a2) * 5, by + math.sin(a2) * 5, "yellow")
    def ov(pil):
        chip(pil, "FLAT... BUT UPHILL")
        ptext(pil, "G", ax - 8, ay - 2, "yellow", 8)
        ptext(pil, "SEA", 30, gy + 8, "white", 8)
        ptext(pil, "EDGE", ex + 10, gy - 14, "lgray", 8)
        counter(pil, "FEELS LIKE", f"{int(round(50 * k))}°")
    return img, ov, 0


def sea_t(i): return L("oceans", "five", -0.2) + i * BEAT * 0.75


def pm_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    seas = [ease((t - sea_t(i)) / 0.6) for i in range(5)]
    pyramid(img, 90, 118 + 2 * math.sin(t * 1.3), 54, yaw=0.3 + t * 0.55, pitch=0.3, seas=seas)
    # base face inset (top-right)
    bx, by, bw = 146, 54, 26
    rect(img, bx - 1, by - 1, bx + bw + 1, by + bw + 1, "white"); rect(img, bx, by, bx + bw, by + bw, "land")
    dither(img, (XX >= bx) & (XX < bx + bw) & (YY >= by) & (YY < by + bw), 0.3, "land2")
    put(img, disc_mask(bx + bw / 2, by + bw / 2, 10 * seas[4]), "ocean")
    n = sum(1 for s_ in seas if s_ > 0.3)
    def ov(pil):
        chip(pil, "FIVE OCEANS")
        ptext(pil, "BASE", bx + bw / 2, by + bw + 4, "lgray", 8)
        counter(pil, "OCEANS", str(max(1, n)) if t > sea_t(0) - 0.6 else "1")
    return img, ov, 0


def dawn_t(): return L("sunrise", "once.", -0.1)


def pm_sunrise(t, d):
    img = canvas(); stars(img, t, 0.9)
    td = dawn_t(); k = ease((t - (td - 1.4)) / 1.4)
    sun(img, 28, 130 - 70 * k, 12, t)
    on = t >= td
    pyramid(img, 100, 118, 64, yaw=0.0, pitch=0.12, flat=[1.0 if on else -1.0] * 4 + [-1.0], glow=on)
    if 0 <= t - td < 0.15: img[:] = img * 0.4 + P["yellow"] * 0.6
    if on:
        for i in range(7):
            x = 70 + i * 9; h = abs(math.sin((t - td) * 9 + i)) * 6
            y = 150 - (i % 3) * 8
            rect(img, x, y - h - 5, x + 2, y - h, "red"); rect(img, x, y - h - 7, x + 2, y - h - 5, "peach")
    def ov(pil):
        chip(pil, "INSTANT SUNRISE")
        if on and int(t * 4) % 2: ptext(pil, "GOOD MORNING!", 100, 175, "yellow", 8)
    return img, ov, (2 if 0 < t - td < 0.3 else 0)


def pm_air(t, d):
    img = canvas(); stars(img, t, 0.9)
    A, B, Cc = (90, 58), (18, 175), (162, 175)
    tri = poly_mask([A, B, Cc])
    k = ease((t - L("air", "rise", -0.3)) / 1.5)
    # air: lens of blue hugging the middle of each slanted face
    for (x0, y0), (x1, y1) in [(B, A), (Cc, A)]:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = (-(y1 - y0), x1 - x0); nl = math.hypot(nx, ny); nx, ny = nx / nl, ny / nl
        if x0 < 90: nx, ny = -nx, -ny
        for j in range(400):
            q = j / 399 - 0.5; px_, py_ = mx + (x1 - x0) * q * 0.9, my + (y1 - y0) * q * 0.9
            th = max(0, 12 * (1 - (q / 0.34) ** 2))
            for r in range(int(th)):
                xx, yy = int(px_ + nx * r), int(py_ + ny * r)
                if 0 <= xx < W and 0 <= yy < H and BAY[yy, xx] < 0.9 - r / 16: img[yy, xx] = P["atmo"]
    put(img, tri, "land"); dither(img, tri & (BAY > 0.7), 1, "land2")
    put(img, tri & (YY < 82), "white"); put(img, tri & (YY > 170), "rock2")
    # the ridge line pulses
    if k > 0:
        for (x0, y0) in (B, Cc):
            for j in range(40):
                q = j / 39
                if q < k: dot(img, A[0] + (x0 - A[0]) * q * 0.25, A[1] + (y0 - A[1]) * q * 0.25, "yellow")
    hx, hy = A[0], A[1] - 9
    put(img, disc_mask(hx, hy, 5), "white"); put(img, disc_mask(hx + 1, hy, 3), "dblue"); dot(img, hx + 2, hy - 1, "sky")
    if int(t * 3) % 2: dot(img, hx + 7, hy - 4, "sky"); dot(img, hx + 9, hy - 7, "sky", 1)
    def ov(pil):
        chip(pil, "NO AIR UP HERE")
        ptext(pil, "AIR", 34, 104, "sky", 8); ptext(pil, "AIR", 146, 104, "sky", 8)
        if k > 0: counter(pil, "RIDGE HEIGHT", f"{int(2000 * k):,}{'+' if k > 0.98 else ''} KM")
    return img, ov, 0


def bounce_times():
    s = scene("corners"); t0 = 0.6; out = []
    while t0 < s["dur"] - 0.8: out.append(t0); t0 += BEAT * 3
    return out


def pm_corners(t, d):
    img = canvas(); stars(img, t, 0.9)
    # a base corner seen up close: a wedge pointing into space
    tip = (120, 150)
    wedge = poly_mask([tip, (-40, 110), (-40, 260), (120, 151)])
    put(img, wedge, "land"); dither(img, wedge & (BAY > 0.7), 1, "land2"); dither(img, wedge & (YY > 170), 0.5, "navy")
    put(img, wedge & (np.hypot(XX - 20, YY - 150) < 14), "ocean")
    k = ease((t - L("corners", "weigh", -0.3)) / 1.2)
    bt = bounce_times(); h = 0
    for b in bt:
        if b <= t < b + BEAT * 3:
            q = (t - b) / (BEAT * 3); h = 70 * 4 * q * (1 - q)
    x, y = 104, 138 - h
    rect(img, x, y, x + 4, y + 3, "peach"); rect(img, x - 1, y + 3, x + 5, y + 8, "red")
    rect(img, x, y + 8, x + 1, y + 11, "navy"); rect(img, x + 3, y + 8, x + 4, y + 11, "navy")
    if h > 20: rect(img, x - 3, y + 3, x - 1, y + 4, "peach"); rect(img, x + 5, y + 3, x + 7, y + 4, "peach")
    def ov(pil):
        chip(pil, "LIGHTWEIGHT")
        ptext(pil, "CORNER", 132, 160, "lgray", 8)
        counter(pil, "YOUR WEIGHT", f"{int(round(70 - 41 * k))} KG")
    return img, ov, 0


def crush_k(t, d):
    t0 = L("collapse", "crush", -0.2)
    return ease((t - t0) / max(0.6, d - t0 - 0.6))


def pm_collapse(t, d):
    img = canvas(); stars(img, t, 0.7)
    k = crush_k(t, d); cx, cy = 90, 128; yaw = 0.6 + t * 0.3
    tmp = canvas(); pm = pyramid(tmp, cx, cy, 54, yaw=yaw, pitch=0.3, glow=False)
    sp = canvas(); sm = sphere(sp, cx, cy, 40, "earth", rot=t * 0.1)
    sdp = np.where(pm, -_edt(pm), _edt(~pm)); sds = np.hypot(XX - cx, YY - cy) - 40
    sd = sdp + (sds - sdp) * k; m = sd < 0
    img[m & pm] = tmp[m & pm]; img[m & ~pm] = sp[m & ~pm]
    if k > 0.6: img[m] = img[m] * (1 - (k - 0.6) / 0.4) + sp[m] * ((k - 0.6) / 0.4)
    cr = 0.9 * (1 - abs(2 * k - 1)) if k > 0 else 0
    if cr > 0:
        crk = m & (np.sin(XX * 0.9 + t * 3) * np.cos(YY * 0.7 - t * 2) > 1 - cr * 0.7)
        put(img, crk, "magma"); dither(img, crk, 0.4, "yellow")
    dd = _edt(~m); dither(img, (dd > 0) & (dd < 2.5), 0.55, "atmo")
    if 0.03 < k < 0.97:
        for i in range(18):
            a = i * 0.35 + t; r = 44 + (t * 20 + i * 7) % 20
            dot(img, cx + r * math.cos(a), cy + r * math.sin(a), "rock" if i % 2 else "sand", 1)
    def ov(pil): chip(pil, "TOO HEAVY")
    return img, ov, (3 if 0.03 < k < 0.97 else (1 if t > L("collapse", "rock", -0.1) and k == 0 and int(t * 10) % 3 == 0 else 0))


def dawn_probe(img, x, y, t):
    rect(img, x - 3, y - 3, x + 3, y + 3, "gold"); rect(img, x - 2, y - 2, x + 2, y + 2, "orange")
    for s_ in (-1, 1):
        x0 = int(x + s_ * 4); x1 = int(x + s_ * 18)
        rect(img, min(x0, x1), y - 2, max(x0, x1), y + 3, "panel")
        for xx in range(min(x0, x1), max(x0, x1), 3): rect(img, xx, y - 2, xx + 1, y + 3, "navy")
    if int(t * 4) % 2: dot(img, x, y - 5, "red")


def ceres(img, cx, cy, r, t):
    m = disc_mask(cx, cy, r); put(img, m, "crs")
    for ox, oy, rr in [(-0.3, -0.2, 0.2), (0.3, 0.25, 0.16), (0.05, 0.5, 0.12), (0.45, -0.35, 0.1)]:
        put(img, m & disc_mask(cx + ox * r, cy + oy * r, rr * r), "crs2")
    ax, ay = cx + 0.1 * r, cy - 0.15 * r
    put(img, m & disc_mask(ax, ay, 2), "white")
    nx = (XX - cx) / r; ny = (YY - cy) / r
    dither(img, m & (nx * 0.7 + ny * 0.3 > 0.3), 0.5, "cpur"); put(img, m & (nx * 0.7 + ny * 0.3 > 0.65), "cpur")
    return m


def ahuna(img, bx, by, hgt, t, sparkle=False):
    w = hgt * 1.05
    m = poly_mask([(bx - w, by), (bx - 3, by - hgt), (bx + 3, by - hgt), (bx + w, by)])
    put(img, m, "crs"); dither(img, m & (XX > bx), 0.6, "crs2"); put(img, m & (YY < by - hgt * 0.7), "cice")
    for i in range(int(hgt / 4)):
        yy = by - i * 4; dot(img, bx - w * (1 - i * 4 / hgt) + 3, yy - 1, "crs2")
    if sparkle:
        for i in range(6):
            if (int(t * 8) + i) % 3 == 0:
                x = bx + (i - 3) * 6; y = by - hgt * 0.75 + (i % 2) * 5; dot(img, x, y, "white"); dot(img, x + 1, y, "cice"); dot(img, x - 1, y, "cice")


def tw_times():
    return L("twist", "In", -0.15), L("twist", "Ahuna", -0.15)


def pm_twist(t, d):
    t1, t2 = tw_times()
    img = canvas("cpur" if t >= t1 else "void")
    stars(img, t, 0.9)
    if t < t1:
        pyramid(img, 90, 130, 50, yaw=0.6 + t * 0.4, pitch=0.3)
        img[:] = img[..., [2, 0, 1]]
    elif t < t2:
        ceres(img, 95, 140, 48, t)
        a = (t - t1) * 0.9; dawn_probe(img, 95 + 70 * math.cos(a + 2.4), 140 + 26 * math.sin(a + 2.4), t)
    else:
        k = ease((t - t2) / 1.8)
        rect(img, 0, 176, W, H, "crs2"); dither(img, (YY >= 176), 0.25, "crs")
        for cxr, cyr, rr in [(30, 190, 8), (150, 200, 11), (100, 230, 6)]:
            put(img, (((XX - cxr) / rr) ** 2 + ((YY - cyr) / (rr * 0.35)) ** 2) <= 1, "cpur")
        ahuna(img, 90, 176, 8 + 62 * k, t, sparkle=t > L("twist", "ice", -0.1))
    if int(t * 30) % 11 == 0 and t >= t1:
        y = int(rng.integers(0, H - 6)); img[y:y + 4] = np.roll(img[y:y + 4], int(rng.integers(-10, 11)), 1)
    def ov(pil):
        if t < t1: chip(pil, "THE TWIST", bg="purple"); ptext(pil, "?", W / 2, 70, "cice", 24)
        elif t < t2:
            chip(pil, "DAWN PROBE", bg="purple"); ptext(pil, "CERES", 95, 196 - 4, "cice", 8) if False else None
            counter(pil, "YEAR", "2015", col="cice")
        else:
            chip(pil, "AHUNA MONS", bg="purple")
            counter(pil, "HEIGHT", f"{4 * ease((t - t2) / 1.8):.1f} KM", y=230, col="cice")
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def slip_t(): return L("kicker", "ice.", -0.1)


def pm_kicker(t, d):
    img = canvas("cpur"); stars(img, t, 0.9)
    rect(img, 0, 176, W, H, "crs2"); dither(img, (YY >= 176), 0.25, "crs")
    ahuna(img, 112, 176, 70, t, sparkle=True)
    ts = slip_t(); x = -40 + min(t, ts) * 26
    fall = max(0.0, t - ts)
    y = 164
    Z = 2
    def r2(x, y, x0, y0, x1, y1): rect(img, x + x0 * Z, y + y0 * Z, x + x1 * Z, y + y1 * Z, "camel")
    if fall <= 0:
        r2(x, y, 0, -6, 12, 0); r2(x, y, 3, -9, 7, -6); r2(x, y, 12, -12, 14, -3); r2(x, y, 12, -13, 17, -10)
        dot(img, x + 15 * Z, y - 12 * Z, "black")
        for lx in (1, 4, 8, 11): r2(x, y, lx, 0, lx + 1, 6 - (2 if (int(t * 6) + lx) % 2 else 0))
    else:
        xx = x + 18 * min(1, fall)
        r2(xx, y, 0, -2, 13, 4); r2(xx, y, 3, 4, 7, 7); r2(xx, y, 13, 0, 18, 2)
        for lx in (1, 4, 8, 11): r2(xx, y, lx, -7, lx + 1, -2)
        dot(img, xx + 16 * Z, y + 1 * Z, "black")
    def ov(pil):
        chip(pil, "CLOSE ENOUGH")
        if fall > 0.1 and int(t * 4) % 2: ptext(pil, "SLIP!", W / 2, 130, "white", 8)
    return img, ov, (2 if 0 < fall < 0.25 else 0)


def pm_outro(t, d):
    img = canvas(); stars(img, t * 2, 1.0)
    pyramid(img, 90, 140 + 2 * math.sin(t * 1.3), 54, yaw=0.6 + t * 0.5, pitch=0.32)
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


SCENES = {k: _tagged(v) for k, v in dict(hook=pm_hook, shape=pm_shape, slope=pm_slope, oceans=pm_oceans,
          sunrise=pm_sunrise, air=pm_air, corners=pm_corners, collapse=pm_collapse, twist=pm_twist,
          kicker=pm_kicker, outro=pm_outro).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("hook", hook_t() - 1.2), "riser", 0)); ev.append((g("hook", hook_t()), "thunk", 0))
    ts = L("shape", "seventeen", -0.3)
    ev.append((g("shape", 0.2), "scrape", 0))
    for i in range(8): ev.append((g("shape", ts + i * BEAT / 2), "tick", i))
    ev.append((g("shape", ts + 4 * BEAT), "ding", 0))
    s = scene("slope"); k = 0.3; i = 0
    while k < s["dur"] - 0.5:
        ev.append((g("slope", k), "step", i)); i += 1; k += BEAT * (0.5 + slope_k(k))
    ev.append((g("slope", L("slope", "hill.", 0.1)), "huff", 0))
    for i in range(5): ev.append((g("oceans", sea_t(i)), "splash", i))
    ev.append((g("sunrise", dawn_t() - 1.4), "riser", 1)); ev.append((g("sunrise", dawn_t()), "sunup", 0))
    for i in range(4): ev.append((g("sunrise", dawn_t() + 0.3 + i * BEAT / 2), "jump", i))
    ev.append((g("air", 0.2), "wind", 0)); ev.append((g("air", L("air", "no", -0.05)), "gasp", 0))
    for b in bounce_times(): ev.append((g("corners", b), "boing", 0))
    ev.append((g("corners", L("corners", "half", 0.0)), "ding", 1))
    ev.append((g("collapse", crush_k.__code__ and L("collapse", "crush", -0.2)), "rumble", 0))
    for i, w in enumerate(["edges", "corners", "ball."]): ev.append((g("collapse", L("collapse", w, -0.05)), "crack", i))
    ev.append((g("collapse", scene("collapse")["dur"] - 0.6), "settle", 0))
    t1, t2 = tw_times()
    ev.append((g("twist", L("twist", "twist.")), "stinger", 0)); ev.append((g("twist", t1), "beep", 0))
    ev.append((g("twist", t2), "rise", 0)); ev.append((g("twist", L("twist", "ice", -0.1)), "sparkle", 0))
    ev.append((g("kicker", slip_t()), "slip", 0))
    for i in range(3): ev.append((g("outro", 0.2 + i * BEAT / 2), "blip", i))
    for sc in timeline[1:]: ev.append((sc["start"] - 0.05, "swish", 0))
    return ev
