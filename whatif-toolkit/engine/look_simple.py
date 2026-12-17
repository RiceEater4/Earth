"""Simple, clean planet look (the 'snowflake video' style): flat bright ocean + land with real continent
shapes, a hard day/night line with a checker band, polar ice, and a tiny simple person.
exec'd into render.py's namespace by a video's scenes.py:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "look_simple.py")).read())
"""
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANDMAP = np.asarray(Image.open(os.path.join(_ROOT, "assets", "earth_land.png"))) > 127   # 256 x 512, real coastlines
LMH, LMW = LANDMAP.shape
for k, v in dict(s_ocean=(58, 159, 240), s_land=(47, 191, 58), s_ice=(232, 240, 255), s_night=(26, 42, 90),
                 s_nland=(31, 53, 96), s_nice=(108, 123, 176), s_skin=(255, 207, 158), s_shirt=(224, 48, 58),
                 s_pants=(59, 58, 94), s_dirt=(122, 90, 64), s_dirt2=(94, 70, 54), s_rim=(255, 255, 255)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)
_CHK = ((XX + YY).astype(int) & 1).astype(bool)
for k, v in dict(s_land2=(34, 150, 52), s_land3=(118, 214, 74), s_ice2=(190, 208, 240), s_ice3=(255, 255, 255),
                 s_nland2=(24, 42, 80), s_nice2=(88, 102, 156)).items():
    C[k] = v; P[k] = np.array(v, dtype=np.float32)


def _tex_noise(seed, gh, gw):
    """Seamless (in longitude) smooth noise on the LANDMAP grid."""
    rg = np.random.default_rng(seed).random((gh + 1, gw))
    yy = np.linspace(0, gh, LMH, endpoint=False); xx = np.linspace(0, gw, LMW, endpoint=False)
    y0 = yy.astype(int); x0 = xx.astype(int); fy = (yy - y0)[:, None]; fx = (xx - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = rg[y0][:, x0]; b = rg[y0][:, (x0 + 1) % gw]; c = rg[y0 + 1][:, x0]; d = rg[y0 + 1][:, (x0 + 1) % gw]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


_N = _tex_noise(7, 20, 40) * 0.65 + _tex_noise(11, 56, 112) * 0.35
_S = _tex_noise(23, 90, 180)
# texture tone per map cell: 0 base, 1 dark patch, 2 light speck
TEXMAP = np.zeros((LMH, LMW), np.int8)
# texture is off: the snowflake-video Earth is flat colour only (set USE_TEX = True to bring the patches back)
USE_TEX = False
if USE_TEX:
    TEXMAP[_N > 0.58] = 1
    TEXMAP[(_N < 0.4) & (_S > 0.72)] = 2


def simple_surface(img, m, u, v, lam, ice=None, seas=None, land_only=False):
    """u: longitude 0..1 (wraps), v: latitude 0..1 (0 = north). lam: light (>0.12 day, -0.06..0.12 checker, else night).
    ice: extra mask painted as ice. seas: if given, water exactly there and land everywhere else."""
    if not m.any(): return
    iu = (np.asarray(u) * LMW).astype(int) % LMW; iv = np.clip((np.asarray(v) * LMH).astype(int), 0, LMH - 1)
    land = LANDMAP[iv, iu]
    if seas is not None: land = ~seas
    elif land_only: land = np.ones_like(land)
    polar = np.abs(np.asarray(v) - 0.5) > 0.355
    isice = polar if ice is None else (polar | ice)
    if seas is not None or land_only: isice = ice if ice is not None else np.zeros_like(land)
    tx = TEXMAP[iv, iu]
    dk = (tx == 1)[..., None]; lt = (tx == 2)[..., None]
    landc = np.where(dk, P["s_land2"], np.where(lt, P["s_land3"], P["s_land"]))
    icec = np.where(dk, P["s_ice2"], np.where(lt, P["s_ice3"], P["s_ice"]))
    nland = np.where(dk, P["s_nland2"], P["s_nland"]); nice = np.where(dk, P["s_nice2"], P["s_nice"])
    day = np.where(isice[..., None], icec, np.where(land[..., None], landc, P["s_ocean"]))
    night = np.where(land[..., None] & ~isice[..., None], nland, P["s_night"])
    lit = (lam > 0.12) | ((lam > -0.06) & _CHK)
    col = np.where(lit[..., None], day, night)
    img[m] = col[m]


def edge_light(img, m, strength=0.45):
    """Upper-left rim highlight + lower-right rim shadow, like the snowflake planet."""
    ul = m & ~np.roll(np.roll(m, 1, 0), 1, 1)
    dr = m & ~np.roll(np.roll(m, -1, 0), -1, 1)
    img[ul] = img[ul] * (1 - strength) + P["s_rim"] * strength
    img[dr] = img[dr] * 0.65


def simple_earth(img, cx, cy, r, rot=0.0, light=(-0.95, 0.05, 0.3), tilt=0.3):
    """Round Earth: real continents, hard terminator with checker band."""
    m = disc_mask(cx, cy, r)
    nx = (XX - cx) / r; ny = -(YY - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    ct, st_ = math.cos(tilt), math.sin(tilt)
    wx = nx * ct + ny * st_; wy = -nx * st_ + ny * ct
    lat = np.arcsin(np.clip(wy, -1, 1)); lon = (np.arctan2(wx, nz) / (2 * math.pi) + 0.5 + rot) % 1.0
    L = np.array(light, float); L /= np.linalg.norm(L)
    lam = nx * L[0] + ny * L[1] + nz * L[2]
    simple_surface(img, m, lon, 0.5 - lat / math.pi, lam)
    return m


def simple_ground(img, x0, x1, top, depth=26, ice_from=None, t=0.0):
    """Side-view ground strip: 3px grass on top, dithered dirt below, icy end (snowflake-video style)."""
    for x in range(int(max(0, x0)), int(min(W, x1))):
        for d in range(depth):
            y = top + d
            if not (0 <= y < H): continue
            if ice_from is not None and x >= ice_from: col = "s_ice" if d < 3 else "s_nice"
            elif d < 3: col = "s_land"
            else:
                n = math.sin(x * 0.21) * math.cos(y * 0.33) + math.sin(x * 0.07 + y * 0.11)
                col = "s_dirt" if n > 0.2 else "s_dirt2"
            img[y, x] = P[col]


def dude(img, x, y, t=0.0, walk=True, shirt="s_shirt", lean=0):
    """Tiny simple person (3px wide, 9px tall) with feet at (x, y). lean: pixels of tilt at the head."""
    x = int(round(x)); y = int(round(y))
    def px(dx, dy, c):
        off = int(round(lean * (9 - dy) / 9)) if dy < 9 else 0
        xx, yy = x + dx - off, y - 9 + dy
        if 0 <= xx < W and 0 <= yy < H: img[yy, xx] = P[c]
    for dy in range(3):
        for dx in (-1, 0, 1): px(dx, dy, "s_skin")
    for dy in range(3, 7):
        for dx in (-1, 0, 1): px(dx, dy, shirt)
    px(-2, 4, shirt); px(2, 4, shirt)
    ph = int(t * 6) % 2 if walk else 0
    px(-1, 7, "s_pants"); px(1, 7, "s_pants"); px(-1 - ph, 8, "s_pants"); px(1 + ph, 8, "s_pants")
