# "What if Earth was shaped like a 20-sided die (icosahedron)" scenes.
exec(open(os.path.join(os.path.dirname(os.path.abspath(os.environ.get("SCENES", "scenes.py"))), "..", "_common.py")).read())

_p = (1 + 5 ** 0.5) / 2
ICO_V = np.array([(-1, _p, 0), (1, _p, 0), (-1, -_p, 0), (1, -_p, 0), (0, -1, _p), (0, 1, _p), (0, -1, -_p), (0, 1, -_p),
                  (_p, 0, -1), (_p, 0, 1), (-_p, 0, -1), (-_p, 0, 1)], dtype=float)
ICO_V /= np.linalg.norm(ICO_V[0])
ICO_F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
LIGHT3 = np.array([-0.5, -0.6, 0.62]); LIGHT3 /= np.linalg.norm(LIGHT3)


def rotm(a, b):
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    Ry = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]); Rx = np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]])
    return Rx @ Ry


def d20(img, cx, cy, s, t, a=0.0, b=0.35, seas_k=0.0, hl_face=None, virus=False, spikes=0.0, lit_dir=None):
    V = ICO_V @ rotm(a, b).T
    L3 = LIGHT3 if lit_dir is None else lit_dir
    faces = []
    for fi, (i, j, k) in enumerate(ICO_F):
        n = np.cross(V[j] - V[i], V[k] - V[i]); n /= np.linalg.norm(n)
        c = (V[i] + V[j] + V[k]) / 3
        if np.dot(n, c) < 0: n = -n
        if n[2] <= 0: continue
        faces.append((c[2], fi, (i, j, k), n, c))
    faces.sort()
    for _, fi, (i, j, k), n, c in faces:
        pts = [(cx + V[q][0] * s, cy - V[q][1] * s) for q in (i, j, k)]
        m = poly_mask(pts)
        lam = float(np.dot(n, L3))
        if virus:
            put(img, m, "virus" if lam > 0.2 else "virus2")
        else:
            u = ((XX - cx) / s * 0.3 + 0.5 + a * 0.08) % 1.0; v = np.clip(0.5 + (YY - cy) / s * 0.45, 0, 1)
            simple_surface(img, m, u, v, np.full((H, W), lam * 1.2 - 0.1))
            if seas_k > 0:
                fx, fy = cx + c[0] * s, cy - c[1] * s
                rr = s * 0.17 * seas_k * (0.4 + 0.6 * n[2])
                sea = m & (((XX - fx) / rr) ** 2 + ((YY - fy) / (rr * (0.5 + 0.5 * n[2]))) ** 2 <= 1)
                put(img, sea, "s_ocean" if lam > 0 else "s_night")
        if hl_face == fi:
            dither(img, m, 0.5, "yellow")
        for (p0, p1) in ((pts[0], pts[1]), (pts[1], pts[2]), (pts[2], pts[0])):
            line(img, p0[0], p0[1], p1[0], p1[1], "virus2" if virus else "rock")
    if spikes > 0:
        for q in range(12):
            if V[q][2] < -0.2: continue
            x0, y0 = cx + V[q][0] * s, cy - V[q][1] * s
            x1, y1 = cx + V[q][0] * s * (1 + 0.25 * spikes), cy - V[q][1] * s * (1 + 0.25 * spikes)
            line(img, x0, y0, x1, y1, "virus2"); put(img, disc_mask(x1, y1, 2.5), "virus")
    return V


def shape_hook(img, t, k):
    if k < 0.5: simple_earth(img, 90, 140, 38 - 8 * k, rot=t * 0.05)
    else: d20(img, 90, 140, 40 + 10 * (k - 0.5), t, a=t * 0.5)


def dz_shape(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("shape", "Cut", 0)) / 0.8)
    if k < 0.5: simple_earth(img, 90, 130, 40, rot=t * 0.05)
    else: d20(img, 90, 130, 60, t, a=t * 0.35)
    def ov(pil):
        chip(pil, "D20 PLANET")
        if t > L("shape", "twenty", -0.2): counter(pil, "FACES", "20", y=226, col="yellow")
        if t > L("shape", "thirty", -0.2): ptext(pil, "30 EDGES", 50, 262, "white", 8)
        if t > L("shape", "twelve", -0.2): ptext(pil, "12 CORNERS", 130, 262, "white", 8)
    return img, ov, 0


def dz_faces(t, d):
    img = canvas(); stars(img, t, 0.8)
    d20(img, 90, 130, 64, t, a=0.15 + t * 0.03, b=0.2, hl_face=1 if t < L("faces", "And", -0.2) else None)
    if t > L("faces", "middle", -0.2):
        line(img, 90, 80, 90, 126, "yellow", dash=2); put(img, disc_mask(90, 130, 3), "red")
    def ov(pil):
        chip(pil, "FLAT FACES")
        if t > L("faces", "Russia.", -0.2) and t < L("faces", "And", -0.2): counter(pil, "EACH FACE", "> RUSSIA", col="yellow")
        if t > L("faces", "lowest", -0.2): counter(pil, "FACE CENTER", "LOWEST POINT", col="red")
    return img, ov, 0


def dz_oceans(t, d):
    img = canvas(); stars(img, t, 0.8)
    k = ease((t - L("oceans", "split", -0.2)) / 1.4)
    d20(img, 90, 130, 64, t, a=0.15 + t * 0.15, seas_k=max(0.01, k))
    def ov(pil):
        chip(pil, "20 SEAS", bg="navy")
        if k > 0.5: counter(pil, "OCEANS", "20 ROUND SEAS", col="blue")
    return img, ov, 0


def dz_corners(t, d):
    img = canvas(); stars(img, t, 0.9)
    k = ease((t - L("corners", "poke", -0.3)) / 1.0)
    top = 190 - 150 * k
    spike = (YY > top + np.abs(XX - 90) * 2.2) & (YY < 190)
    put(img, spike, "s_land"); put(img, spike & (XX > 90), "s_land2")
    line(img, 90, top, 90, 190, "rock")
    put(img, YY >= 190, "s_land"); dither(img, YY > 196, 0.4, "s_land2")
    dither(img, (YY > 160) & (YY < 190) & ~spike, 0.35, "dsky")
    dude(img, 20, 190, t)
    def ov(pil):
        chip(pil, "THE CORNERS")
        if t > L("corners", "air,", -0.3): ptext(pil, "AIR ENDS", 152, 154, "s_ocean", 8)
        if k > 0.6: counter(pil, "CORNERS", "IN SPACE", y=252, col="orange")
    return img, ov, 0


def dz_roll(t, d):
    img = canvas(); stars(img, t, 0.9)
    put(img, disc_mask(150, 66, 12), "yellow")
    step = int(t / (BEAT * 2)); frac = ease((t % (BEAT * 2)) / 0.4)
    a = (step + frac) * 1.1
    d20(img, 80, 140, 58, t, a=a, b=0.35 + 0.4 * (step + frac))
    def ov(pil):
        chip(pil, "DAILY ROLL")
        if t > L("roll", "die", -0.3): counter(pil, "EVERY DAY", "NEW FACE", col="yellow")
    return img, ov, 0


def dz_collapse_shape(img, t, k):
    if k < 0.6: d20(img, 90, 128, 60 * (1 - 0.3 * k), t, a=t * 0.3 + k * 4)
    else: simple_earth(img, 90, 128, 32, rot=t * 0.05)


def dz_twist(t, d):
    img = canvas(); stars(img, t, 0.9)
    tr = L("twist", "Nature", -0.2)
    if t < tr:
        d20(img, 90, 130, 60, t, a=t * 0.3); img[:] = img[..., [2, 0, 1]]
    else:
        k = ease((t - L("twist", "viruses", -0.3)) / 0.6)
        d20(img, 90, 128, 52, t, a=t * 0.3, virus=True, spikes=k)
    glitch(img, t)
    def ov(pil):
        if twist_ov(pil, t, tr, "VIRUS SHELLS"):
            if t > L("twist", "viruses", -0.3): counter(pil, "MANY VIRUSES", "ARE D20s", col="virus")
            if t > L("twist", "shell", -0.3): ptext(pil, "SAME PIECE, REPEATED", W / 2, 272, "lgray", 8)
    return img, ov, (3 if 0 < t - L("twist", "twist.") < 0.3 else 0)


def dz_kicker(t, d):
    img = canvas(); stars(img, t, 0.9)
    d20(img, 50, 130, 30, t, a=t * 0.8)
    d20(img, 130, 130, 30, t, a=-t * 0.6, virus=True, spikes=1)
    def ov(pil):
        chip(pil, "SAME SHAPE")
        ptext(pil, "=", 90, 126, "white", 16)
        if t > L("kicker", "board", -0.2): ptext(pil, "GAME DIE", 50, 176, "white", 8)
        if t > L("kicker", "cold.", -0.3): ptext(pil, "COLD VIRUS", 130, 176, "virus", 8); counter(pil, "ACHOO!", "SAME SHAPE", col="virus")
    return img, ov, 0


SCENES = {k: _tagged(v) for k, v in dict(
    hook=morph_hook(shape_hook, "20-SIDED|DIE?", "yellow", "die?"), shape=dz_shape, faces=dz_faces, oceans=dz_oceans,
    corners=dz_corners, roll=dz_roll,
    collapse=collapse_scene("collapse", "grind", dz_collapse_shape, "TOO POINTY", "D20"),
    twist=dz_twist, kicker=dz_kicker,
    outro=outro_scene(lambda img, t: d20(img, 90, 150, 56, t, a=t * 0.4))).items()}


def events():
    ev = []
    def g(sid, lt): return scene(sid)["start"] + lt
    ev.append((g("shape", L("shape", "Cut", 0)), "crunch", 0))
    for w, n in (("twenty", 0), ("thirty", 2), ("twelve", 4)): ev.append((g("shape", L("shape", w, -0.2)), "blip", n))
    ev.append((g("faces", L("faces", "Russia.", -0.2)), "ding", 0)); ev.append((g("faces", L("faces", "lowest", -0.2)), "down", 0))
    ev.append((g("oceans", L("oceans", "split", -0.2)), "slosh", 0))
    ev.append((g("corners", L("corners", "poke", -0.3)), "riser", 1)); ev.append((g("corners", L("corners", "space.", -0.3)), "thoom", 0))
    for i in range(int(scene("roll")["dur"] / (BEAT * 2)) + 1): ev.append((g("roll", i * BEAT * 2), "thunk", i % 3))
    ev.append((g("collapse", L("collapse", "grind", -0.25)), "rumble", 0))
    for i in range(3): ev.append((g("collapse", L("collapse", "grind", -0.25) + i * 0.25), "crunch", i))
    ev.append((g("twist", L("twist", "viruses", -0.3)), "zip", 0)); ev.append((g("twist", L("twist", "shell", -0.3)), "chime", 1))
    ev.append((g("kicker", L("kicker", "cold.", -0.3)), "bonk", 0))
    return std_events(ev, "die?")
