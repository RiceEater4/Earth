"""Richer planet surface + detailed character sprite. exec'd into render.py's namespace by a video's scenes.py:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look.py")).read())
"""
# ---------- materials: (lit, base, shade, dark, night) ----------
MAT = {
    "deep":    [(40, 105, 215), (28, 80, 185), (20, 55, 140), (14, 34, 92), (8, 16, 48)],
    "shallow": [(90, 195, 250), (55, 155, 235), (35, 115, 200), (22, 70, 140), (10, 22, 60)],
    "sand":    [(250, 228, 160), (232, 200, 125), (195, 155, 90), (130, 95, 70), (34, 30, 48)],
    "grass":   [(140, 225, 95), (92, 190, 72), (58, 145, 62), (34, 95, 55), (14, 34, 40)],
    "forest":  [(80, 175, 80), (46, 138, 62), (30, 102, 52), (20, 66, 44), (10, 26, 32)],
    "rock":    [(185, 165, 140), (145, 122, 102), (105, 88, 76), (70, 60, 60), (24, 22, 36)],
    "snow":    [(255, 255, 255), (232, 240, 252), (190, 205, 232), (130, 145, 190), (52, 62, 98)],
}
MATA = {k: np.array(v, np.float32) for k, v in MAT.items()}
CITY = np.array((255, 214, 110), np.float32)


def _fbm(w, h, seed, scales=(32, 16, 8, 4), amps=(0.5, 0.27, 0.15, 0.08)):
    a = sum(a_ * noise2(2 * w, h, s, seed + i) for i, (s, a_) in enumerate(zip(scales, amps)))
    x = np.arange(w) / w                      # blend two copies so the map wraps with no seam
    return a[:, w:] * (1 - x) + a[:, :w] * x


ELEV = _fbm(256, 128, 21)                    # elevation  (land where > 0.5)
MOIST = _fbm(256, 128, 41, (24, 10, 5), (0.6, 0.3, 0.1))
CLOUD = _fbm(256, 128, 61, (20, 9, 4), (0.55, 0.3, 0.15))
SPARK = np.random.default_rng(5).random((128, 256))


def surface(img, m, u, v, shade, t=0.0, clouds=True, lat=None, seas=None, ice_cap=None, night_lights=True):
    """Paint a planet surface into mask m.
    u, v: texture coords (any range, wrap); shade: per-pixel light 0..1 (<0 = night);
    lat: -1..1 for polar ice (optional); ice_cap: extra mask that is snow (e.g. pyramid tip);
    seas: optional mask that is forced to water (and everything else land)."""
    if not m.any(): return
    yy, xx = np.nonzero(m)
    uu = u[yy, xx]; vv = v[yy, xx]; sh = shade[yy, xx]
    ix = (uu * 256).astype(int) % 256; iy = (vv * 128).astype(int) % 128
    e = ELEV[iy, ix]; mo = MOIST[iy, ix]
    if seas is not None:
        sea = seas[yy, xx]; e = np.where(sea, 0.3 + 0.12 * e, 0.555 + 0.12 * (e - 0.3))
    mat = np.empty(len(yy), object)
    mat[:] = "grass"
    mat[e < 0.53] = "shallow"; mat[e < 0.47] = "deep"
    land = e >= 0.53
    mat[land & (e < 0.542)] = "sand"
    mat[land & (e >= 0.542) & (mo < 0.36)] = "sand"
    mat[land & (e >= 0.542) & (mo > 0.52)] = "forest"
    mat[land & (e > 0.64)] = "rock"
    mat[land & (e > 0.74)] = "snow"
    if lat is not None:
        la = np.abs(lat[yy, xx]); mat[la > 0.82] = "snow"; mat[(la > 0.74) & land] = "snow"
    if ice_cap is not None: mat[ice_cap[yy, xx]] = "snow"
    # light level -> tone index with ordered dithering between tones
    b = BAY[yy, xx]
    lv = np.clip(sh, -0.2, 1.0)
    tone = np.where(lv > 0.88, 0, np.where(lv > 0.5, 1, np.where(lv > 0.24, 2, np.where(lv > 0.05, 3, 4))))
    edges = np.array([0.88, 0.5, 0.24, 0.05])
    for k, ed in enumerate(edges):  # dither the band just below each edge toward the brighter tone
        band = (tone == k + 1) & (lv > ed - 0.08) & (b < (lv - (ed - 0.08)) / 0.08)
        tone[band] = k
    out = np.zeros((len(yy), 3), np.float32)
    for name, pal in MATA.items():
        sel = mat == name
        if sel.any(): out[sel] = pal[tone[sel]]
    # coast foam
    coast = (mat == "shallow") & (e > 0.52) & (tone < 3)
    out[coast] = out[coast] * 0.5 + MATA["shallow"][0] * 0.5 + 25
    # ocean glint on the lit side
    glint = np.isin(mat, ["deep", "shallow"]) & (lv > 0.9) & (b < (lv - 0.9) * 6)
    out[glint] = (235, 248, 255)
    # city lights on the night side
    if night_lights:
        nl = land & (tone >= 3) & (SPARK[iy, ix] > 0.93) & (mat != "snow")
        out[nl] = CITY
    # clouds (drift with t) + their soft shadow
    if clouds:
        cx_ = ((uu + t * 0.012) * 256).astype(int) % 256
        c = CLOUD[iy, cx_]
        cs = CLOUD[(iy + 2) % 128, (cx_ - 3) % 256]
        shadow = (cs > 0.64) & (c <= 0.64)
        out[shadow] *= 0.82
        cl = c > 0.64
        cl_dense = (c > 0.69) | ((c > 0.64) & (b < (c - 0.64) / 0.05))
        cloud_col = np.where((tone[:, None] <= 1), np.array((255, 255, 255), np.float32),
                    np.where(tone[:, None] == 2, np.array((215, 225, 240), np.float32),
                    np.where(tone[:, None] == 3, np.array((120, 135, 170), np.float32), np.array((40, 48, 78), np.float32))))
        out[cl & cl_dense] = cloud_col[cl & cl_dense]
    img[yy, xx] = out


def glow(img, m, strength=1.0):
    """Soft 3-band atmosphere halo around mask m."""
    from scipy.ndimage import distance_transform_edt as _e
    d = _e(~m)
    dither(img, (d > 0) & (d <= 1.5), 0.85 * strength, "sky")
    dither(img, (d > 1.5) & (d <= 3.0), 0.5 * strength, "atmo" if "atmo" in P else "blue")
    dither(img, (d > 3.0) & (d <= 4.5), 0.2 * strength, "navy")


def rim_light(img, m, lx=-1.0, ly=-1.0, col=(200, 235, 255)):
    """1px bright rim on the silhouette edge that faces the light."""
    sx, sy = int(np.sign(lx)), int(np.sign(ly))
    edge = m & ~np.roll(np.roll(m, -sy, 0), -sx, 1)
    img[edge] = img[edge] * 0.45 + np.array(col, np.float32) * 0.55


def earth_ball(img, cx, cy, r, rot=0.0, t=0.0, light=(-0.7, -0.5)):
    """Drop-in replacement for sphere(..., 'earth') with the richer surface."""
    m = disc_mask(cx, cy, r)
    nx = (XX - cx) / r; ny = (YY - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    lx, ly = light; ln = math.hypot(lx, ly, 0.7)
    shade = (nx * lx + ny * ly + nz * 0.7) / ln
    lon = (np.arctan2(nx, nz) / (2 * math.pi) + rot) % 1.0
    lat = np.arcsin(np.clip(ny, -1, 1)) / (math.pi / 2)
    v = lat * 0.5 + 0.5
    surface(img, m, lon, v * 0.9 + 0.05, shade * 1.1 + 0.05, t=t, lat=lat)
    rim_light(img, m, light[0], light[1])
    glow(img, m)
    return m


# ---------- detailed person sprite ----------
PERSON_PAL = dict(o=(16, 12, 24), h=(92, 52, 30), H=(140, 86, 48), s=(250, 200, 160), S=(214, 150, 115),
                  e=(20, 16, 30), w=(255, 255, 255), m=(170, 70, 70), r=(225, 50, 60), R=(165, 28, 48),
                  b=(52, 82, 170), B=(34, 52, 120), k=(60, 40, 35), K=(30, 22, 22), y=(250, 210, 60))
HEAD = ["...hhhh...",
        "..hhhhHh..",
        ".hhhhhhHh.",
        ".hhssssssh",
        ".hsssswess",
        ".hsssseesS",
        ".Ssssssss.",
        "..Sssmss..",
        "...SSSS...",
        "....SS...."]
TORSO = ["..rrrrrr..",
         ".rrrrrrRR.",
         ".rrrrrrRR.",
         ".rrrrrrRR.",
         ".rrrrrrRR.",
         ".yyyyyyyy.",
         ".bbbbbbBB."]


def _limb(buf, x0, y0, ang, length, width, col, end_col=None, end_len=2):
    for i in range(length):
        x = x0 + math.sin(ang) * i; y = y0 + math.cos(ang) * i
        c = end_col if (end_col and i >= length - end_len) else col
        for w in range(width):
            xi, yi = int(round(x + w)), int(round(y))
            if 0 <= yi < buf.shape[0] and 0 <= xi < buf.shape[1]: buf[yi, xi] = c


def person_sprite(phase=0.0, walk=1.0, mood="ok", shirt=None):
    """Returns an (h, w, 4) RGBA uint8 sprite ~26px tall facing right. phase: walk cycle (radians)."""
    Pp = dict(PERSON_PAL)
    if shirt: Pp["r"], Pp["R"] = shirt
    h, w = 28, 18; buf = np.zeros((h, w), object); buf[:] = None
    ox = 4
    sw = math.sin(phase) * walk
    # back leg + back arm (darker)
    _limb(buf, ox + 3, 17, -0.45 * sw, 9, 2, "B", "K", 2)
    _limb(buf, ox + 2, 11, 0.5 * sw, 7, 2, "R", "S", 2)
    # torso
    for j, row in enumerate(TORSO):
        for i, c in enumerate(row):
            if c != ".": buf[10 + j, ox + i - 1] = c
    # head (bob with the step)
    bob = 1 if abs(math.cos(phase)) > 0.7 and walk > 0.1 else 0
    for j, row in enumerate(HEAD):
        for i, c in enumerate(row):
            if c != ".": buf[j + bob, ox + i - 1] = c
    if mood == "tired":  # open mouth + sweaty brow
        buf[7 + bob, ox + 5] = "e"; buf[1 + bob, ox + 8] = None
    # front leg + front arm
    _limb(buf, ox + 5, 17, 0.45 * sw, 9, 2, "b", "k", 2)
    _limb(buf, ox + 5, 11, -0.5 * sw, 7, 2, "r", "s", 2)
    rgba = np.zeros((h, w, 4), np.uint8)
    filled = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            c = buf[y, x]
            if c is not None: rgba[y, x, :3] = Pp[c]; rgba[y, x, 3] = 255; filled[y, x] = True
    # 1px dark outline
    from scipy.ndimage import binary_dilation
    ol = binary_dilation(filled) & ~filled
    rgba[ol, :3] = Pp["o"]; rgba[ol, 3] = 255
    return rgba


def blit(img, spr, x, y, lean=0.0, flip=False):
    """Draw sprite with its feet at (x, y). lean: pixels of shear at the head (positive = lean left)."""
    if flip: spr = spr[:, ::-1]
    h, w = spr.shape[:2]
    for j in range(h):
        off = int(round(lean * (h - j) / h))
        yy = int(y) - h + j
        if not (0 <= yy < H): continue
        for i in range(w):
            if spr[j, i, 3]:
                xx = int(x) - w // 2 + i - off
                if 0 <= xx < W: img[yy, xx] = spr[j, i, :3]


def ground(img, m, t=0.0, shade=0.62, ox=0.0, oy=0.0, scale=1.0, seas=None):
    """Fill a flat 2-D ground area with the same rich land texture (close-up scenes)."""
    u = XX / (W * 1.6) * scale + ox; v = YY / (H * 0.35) * scale + oy
    sh = shade + 0.12 * np.sin(XX * 0.05) * 0 - (YY - YY[m].min() if m.any() else 0) * 0.004
    surface(img, m, u, v, sh, t=t, clouds=False, seas=seas, night_lights=False)
