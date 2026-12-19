"""Custom soundtrack for 'What if Earth had 100 moons'. Each scene restarts the beat grid on a downbeat and
gets its own style; SFX are pitched to the key and land on the grid so they play as part of the music."""
import os, sys
sys.path.insert(0, os.environ.get("ENGINE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine")))
os.environ.setdefault("SCENES", "scenes.py")
import numpy as np
import render as R
from soundlib import *

TOTAL = R.TOTAL
BEAT = 60 / float(os.environ.get("MUSIC_BPM", "108")); st = BEAT / 4   # tempo rule: 84-96 heavy/chill, 100-112 most, 120-130 chaotic
ev = R.events()


def tom(f0=140, f1=70, dur=0.35):
    x = T(dur); f = f1 + (f0 - f1) * np.exp(-x * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 7)


def brass(m, dur):
    n = int(dur * SR); x = np.arange(n) / SR
    f = note(m) * (1 + 0.006 * np.sin(2 * np.pi * 5 * x) * np.minimum(1, x / 0.2))
    sig = osc(f, n, "saw") * 0.6 + osc(f * 1.003, n, "saw") * 0.5
    cut = 900 + 1800 * np.minimum(1, x / 0.06) * np.exp(-x * 2)
    out = lowpass(sig, 2200) * 0.6 + lowpass(sig, 700) * 0.4
    return out * adsr(n, 0.03, 0.15, 0.75, 0.08)


def pluck(m, dur=0.4):
    n = int(dur * SR); x = np.arange(n) / SR
    return (osc(note(m), n, "tri") * 0.8 + 0.3 * np.sin(2 * np.pi * note(m) * 2 * x)) * np.exp(-x * 9)


def bandpass(x, lo, hi):
    return lowpass(highpass(x, lo), hi)


# ---------------- music: 100% original, written for this video ----------------
# Key: A minor (Am F C G) for space and moons -> C major (C G Am F) for the twist. 16th-step grid,
# restarted on a downbeat every scene; each scene gets its own style (like the T. rex score).
AM = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]     # Am F C G
CMAJ = [(48, [60, 64, 67]), (43, [55, 59, 62]), (45, [57, 60, 64]), (41, [57, 60, 65])]   # C G Am F
SCALE = [69, 71, 72, 74, 76, 77, 79, 81]
# "moon theme": two bars of 16ths (step, midi, length)
HERO = [(0, 76, 2), (2, 74, 1), (3, 72, 1), (4, 69, 4), (8, 72, 2), (10, 74, 2), (12, 76, 4),
        (16, 79, 2), (18, 77, 2), (20, 76, 3), (23, 74, 1), (24, 72, 4), (28, 71, 2), (30, 74, 2)]
STYLE = dict(hook="intro", sky="lullaby", weight="comedy", bright="glow", tides="water", eclipse="doom",
             crash="crush", ring="sparkle", twist="bright", kicker="wobble", outro="theme")


def musicbox(m, dur=0.5):
    x = T(max(dur, 0.6)); f = note(m)
    return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-x * 14)) * np.exp(-x * 5)


def wub(m, dur):
    n = int(dur * SR); x = np.arange(n) / SR
    cut = 300 + 1400 * (0.5 - 0.5 * np.cos(2 * np.pi * 2 / BEAT * x))
    sig = osc(note(m), n, "saw") + osc(note(m) * 1.01, n, "saw")
    out = np.zeros(n); blk = 512
    for i in range(0, n, blk): out[i:i + blk] = lowpass(sig[i:i + blk], float(cut[i]))
    return out * adsr(n, 0.01, 0.1, 0.8, 0.1) * 0.5


def bassn(m, ln, kind="saw", cut=500):
    n = int(ln * SR); return lowpass(osc(note(m), n, kind), cut) * adsr(n, 0.005, 0.1, 0.6, 0.05)


def hero(t, inst, oct_=12, vol=0.2, t_end=1e9):
    for s0, m, ln in HERO:
        if t + s0 * st >= t_end - 0.05: break
        d = min(ln * st * 0.95, t_end - t - s0 * st)
        if inst == "brass": mus.add(t + s0 * st, brass(m + oct_ - 12, d), vol)
        elif inst == "box": mus.add(t + s0 * st, musicbox(m + oct_, d), vol)
        elif inst == "square": mus.add(t + s0 * st, blip(m + oct_ - 12, d, "square", 0.25), vol)
        else: mus.add(t + s0 * st, bassn(m + oct_ - 12, d, "tri"), vol * 1.3)


# ---------------- NES-style instruments (override the soft/bubbly versions) ----------------
# 2 pulse channels (12.5/25/50% duty), 4-bit stepped triangle, noise drums, 16-step volume envelopes.
def _steps(env, lv=15): return np.round(np.clip(env, 0, 1) * lv) / lv
def _tri4(f, n): return np.round(osc(f, n, "tri") * 7.5) / 7.5
def _penv(n, decay, sus=0.0):
    x = np.arange(n) / SR; return _steps(sus + (1 - sus) * np.exp(-x * decay)) * np.minimum(1, (n - np.arange(n)) / (0.004 * SR))
def _nesnoise(n, seed=0, period=1):
    v = noise((n + period - 1) // period + 1, seed); v = np.sign(v); return np.repeat(v, period)[:n]
def pulse(m, dur, duty=0.25, decay=4.0, sus=0.35, vib=0.0):
    n = max(int(dur * SR), 1); x = np.arange(n) / SR
    f = note(m) * (1 + vib * np.sin(2 * np.pi * 6 * x) * (x > 0.18))
    return osc(f, n, "square", duty) * _penv(n, decay, sus) * 0.5
def musicbox(m, dur=0.5): return pulse(m, max(dur, 0.12), 0.125, 9, 0.0)
def pluck(m, dur=0.4): return pulse(m, dur, 0.25, 10, 0.1)
def brass(m, dur): return pulse(m, dur, 0.5, 2.0, 0.6, 0.012) * 0.9
def bassn(m, ln, kind="tri", cut=None):
    n = int(ln * SR)
    if kind == "tri": return _tri4(note(m), n) * _steps(adsr(n, 0.002, 0.05, 0.9, 0.02), 1) * 0.9
    if kind == "square": return osc(note(m), n, "square", 0.5) * _penv(n, 6, 0.5) * 0.5
    return osc(note(m), n, "square", 0.25) * _penv(n, 3, 0.6) * 0.5
def wub(m, dur):                                  # pulse-width sweep bass instead of a filter wobble
    n = int(dur * SR); x = np.arange(n) / SR
    duty = 0.5 - 0.4 * (0.5 - 0.5 * np.cos(2 * np.pi * 2 / BEAT * x))
    ph = (np.cumsum(np.full(n, note(m))) / SR) % 1
    return np.where(ph < duty, 1.0, -1.0) * _penv(n, 1.0, 0.7) * 0.45
def arp(chord, dur, oct_=12, duty=0.125, rate=0.05):   # chiptune fast arpeggio in place of pads
    n = int(dur * SR); idx = (np.arange(n) / SR / rate).astype(int) % len(chord)
    f = np.array([note(m + oct_) for m in chord])[idx]
    return osc(f, n, "square", duty) * _penv(n, 0.8, 0.5) * 0.35
def kick(heavy=1.0):
    x = T(0.18); f = 60 + 160 * np.exp(-x * 40)
    return (_tri4(f, len(x)) * _steps(np.exp(-x * 14)) + 0.3 * _nesnoise(len(x), 1, 8) * _steps(np.exp(-x * 80))) * min(1.2, heavy)
def snare(seed=2):
    x = T(0.16); return (_nesnoise(len(x), seed, 3) * 0.7 + 0.3 * _tri4(220 * np.exp(-x * 10), len(x))) * _steps(np.exp(-x * 22)) * 0.8
def hat(open_=False, seed=3):
    x = T(0.12 if open_ else 0.04); return _nesnoise(len(x), seed, 1) * _steps(np.exp(-x * (25 if open_ else 90))) * 0.6
def tom(f0=140, f1=70, dur=0.35):
    x = T(dur); f = f1 + (f0 - f1) * np.exp(-x * 18); return _tri4(f, len(x)) * _steps(np.exp(-x * 7))
def blip(m=84, dur=0.08, kind="square", duty=0.25): return pulse(m, dur, duty, 18, 0.0) * 1.6
def pop(m=79):                                   # coin-style two-step blip
    a = pulse(m, 0.05, 0.25, 0, 1.0); b = pulse(m + 5, 0.12, 0.25, 25, 0.0); return np.concatenate([a, b]) * 1.4
def ding(m=88, dur=1.2):
    a = pulse(m, 0.07, 0.5, 0, 1.0); b = pulse(m + 7, dur, 0.5, 4, 0.0); return np.concatenate([a, b]) * 1.2
def sparkle(seed=5, n_notes=6, base=84):
    r = np.random.RandomState(seed); out = []
    for i in range(n_notes): out.append(pulse(base + [0, 4, 7, 12, 16, 19][r.randint(6)], 0.06, 0.125, 0, 1.0) * (1 - i / n_notes))
    return np.concatenate(out) * 1.2
def drop(m):
    x = T(0.12); f = note(m) * (1.6 - 0.6 * x / 0.12); return osc(f, len(x), "square", 0.25) * _steps(np.exp(-x * 20)) * 0.7
def crush(x, bits=6, hold=3):                     # bit-depth + sample-rate crush for the 8-bit grit
    pk = np.abs(x).max() + 1e-9; q = np.round(x / pk * (2 ** (bits - 1))) / (2 ** (bits - 1)) * pk
    return np.repeat(q[::hold], hold)[:len(x)]
def echo(x, delay, fb=0.3, mix=0.25):
    d = int(delay * SR); y = x.copy()
    for k in range(1, 4): y[d * k:] += x[:-d * k] * mix * fb ** (k - 1)
    return y


mus = Track(TOTAL)
hook_hit = [e[0] for e in ev if e[1] == "hit"][0]
for sc in R.timeline:
    style = STYLE[sc["id"]]; t0 = sc["start"]; t1 = t0 + sc["dur"]
    prog = CMAJ if style == "bright" else AM
    step = 0; t = t0
    while t < t1 - 1e-6:
        s16 = step % 16; bar = step // 16
        root, chord = prog[bar % 4]
        if style == "intro":
            if t < hook_hit - 0.05:
                if s16 in (0, 8): mus.add(t, tom(90, 50, 0.5), 0.7)
                if s16 % 4 == 2: mus.add(t, hat(seed=s16), 0.1)
            elif s16 in (0, 6, 10): mus.add(t, tom(), 0.8)
        if style in ("theme",):                                   # outro: tribal toms + brass moon theme
            if s16 in (0, 6, 10): mus.add(t, tom(), 0.8)
            if s16 in (4, 12): mus.add(t, snare(12), 0.3)
            if s16 % 2 == 0: mus.add(t, hat(seed=s16), 0.12)
            if s16 in (0, 3, 8, 11): mus.add(t, bassn(root - 12, st * 2.5), 0.35)
            if bar % 2 == 0 and s16 == 0: hero(t, "brass", 12, 0.22, t1)
        if style == "lullaby":                                    # night sky: music-box arps, soft groove
            if s16 % 2 == 0: mus.add(t, musicbox(chord[[0, 1, 2, 1][(s16 // 2) % 4]] + 12 + (12 if s16 in (6, 14) else 0), 0.4), 0.2)
            if s16 in (0, 10): mus.add(t, kick(0.6), 0.45)
            if s16 in (4, 12): mus.add(t, snare(13), 0.18)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.09)
            if s16 in (0, 6, 8): mus.add(t, bassn(root - 12, st * 2, "tri", 700), 0.45)
        if style == "comedy":                                     # weight: bouncy square + chord stabs
            if s16 in (0, 8): mus.add(t, bassn(root - 12, st * 2, "square", 900), 0.32)
            if s16 in (6, 14): mus.add(t, bassn(root, st, "square", 900), 0.22)
            if s16 in (4, 12):
                for m in chord: mus.add(t, blip(m, st * 1.2, "square", 0.25), 0.11)
                mus.add(t, snare(12), 0.25)
            if s16 in (0, 8, 11): mus.add(t, kick(0.6), 0.45)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.08)
        if style == "glow":                                       # bright night: plucks + music-box theme
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12, 0.35), 0.22)
            if s16 in (0, 8): mus.add(t, kick(0.7), 0.5)
            if s16 in (4, 12): mus.add(t, snare(14), 0.25)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.1)
            if s16 in (0, 8): mus.add(t, bassn(root - 12, st * 3, "tri", 700), 0.4)
            if bar % 2 == 0 and s16 == 0: hero(t, "box", 12, 0.22, t1)
        if style == "water":                                      # tides: watery plucks, pad, rolling toms
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12 + (12 if s16 % 8 == 6 else 0), 0.5), 0.28)
            if s16 == 0:
                mus.add(t, arp(chord, BEAT * 4, 12), 0.12)
            if s16 in (0, 8): mus.add(t, kick(0.7), 0.45)
            if s16 in (4, 12): mus.add(t, snare(13), 0.16)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.07)
            if s16 in (0, 3, 6, 8, 11, 14): mus.add(t, bassn(root - 12, st * 2, "tri", 700), 0.35)
        if style == "doom":                                       # eclipse: dark pad, half-time heavy drums
            if s16 == 0:
                n = int(BEAT * 4 * SR)
                mus.add(t, arp(chord, BEAT * 4, 0, 0.5, 0.06), 0.12)
                mus.add(t, bassn(root - 12, BEAT * 3.8, "saw", 300), 0.35)
            if s16 == 0: mus.add(t, kick(1.3), 0.65)
            if s16 == 8: mus.add(t, snare(15), 0.3)
            if s16 % 4 == 2: mus.add(t, hat(seed=s16), 0.09)
            if s16 == 14 and bar % 2 == 1: mus.add(t, tom(160, 80, 0.3), 0.35)
            if bar % 2 == 0 and s16 == 0: hero(t, "tri", 0, 0.16, t1)
        if style == "crush":                                      # crash: distorted bass, heavy drums
            if s16 % 4 == 0: mus.add(t, kick(1.6), 0.8)
            if s16 in (4, 12): mus.add(t, snare(16), 0.35)
            if s16 % 2 == 1: mus.add(t, tom(110, 55, 0.3), 0.35)
            if s16 % 2 == 0:
                mus.add(t, bassn(root - 12 + (12 if s16 % 8 == 6 else 0), st * 1.8, "square"), 0.4)
            if s16 == 0: mus.add(t, brass(root + 12, BEAT * 3.8), 0.16)
        if style == "sparkle":                                    # ring: fast music-box arps around the chord
            mus.add(t, musicbox([chord[0], chord[1], chord[2], chord[1] + 12][s16 % 4] + 12, 0.25), 0.15)
            if s16 in (0, 8): mus.add(t, kick(0.8), 0.5)
            if s16 in (4, 12): mus.add(t, snare(13), 0.25)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.1)
            if s16 in (0, 6, 8, 14): mus.add(t, bassn(root - 12, st * 2, "tri", 700), 0.4)
        if style == "bright":                                     # twist: happy C-major groove
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12, 0.35), 0.28)
            if s16 in (0, 8, 10): mus.add(t, kick(0.7), 0.5)
            if s16 in (4, 12): mus.add(t, snare(14), 0.3)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.1)
            if s16 in (0, 8): mus.add(t, bassn(root - 12, st * 3, "tri", 700), 0.4)
            if s16 in (3, 11): mus.add(t, bassn(root, st, "tri", 700), 0.25)
        if style == "wobble":                                     # kicker: wobble bass on the beat
            if s16 % 4 == 0: mus.add(t, kick(1.0), 0.6)
            if s16 in (4, 12): mus.add(t, snare(13), 0.35)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.12)
            if s16 in (0, 8): mus.add(t, wub(root - 12, BEAT * 1.9), 0.5)
            if s16 in (2, 10): mus.add(t, musicbox(chord[2] + 12, 0.3), 0.12)
        step += 1; t += st

# ---------------- SFX: loud, clear, in key ----------------
fx = Track(TOTAL)
def chord_at(t):
    sc = next(x for x in R.timeline if x["start"] <= t < x["start"] + x["dur"] + 1e-6)
    bar = int((t - sc["start"]) / (BEAT * 4) + 1e-6)
    return (CMAJ if STYLE[sc["id"]] == "bright" else AM)[bar % 4]
def womp():
    out = np.zeros(int(1.4 * SR))
    for i, (m, ln) in enumerate([(57, 0.25), (56, 0.25), (55, 0.25), (54, 0.6)]):
        n = int(ln * SR); x = np.arange(n) / SR
        s = lowpass(osc(note(m) * (1 + (0.02 * np.sin(2 * np.pi * 6 * x) if i == 3 else 0)), n, "saw"), 1100) * adsr(n, 0.02, 0.05, 0.8, 0.08)
        o = int(i * 0.25 * SR); out[o:o + n] += s[:len(out) - o]
    return out * 0.5
def drop(m):
    x = T(0.25); f = note(m) * (1 + 0.8 * np.exp(-x * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14)
for at, kind, p in ev:
    root, chord = chord_at(max(0.0, at))
    if kind == "riser": fx.add(at, riser(0.9, 200, 1600), 0.5)
    elif kind == "hit": fx.add(at, thud(2.0), 1.1); fx.add(at, tom(90, 40, 0.6), 0.7); fx.add(at, sparkle(31, 6, 86), 0.4)
    elif kind == "pop": fx.add(at, pop(chord[p % 3] + 12 + (p % 2) * 12), 0.35)
    elif kind == "shimmer": fx.add(at, sparkle(61 + p, 10, 90), 0.5)
    elif kind == "creak": x = T(1.4); fx.add(at, lowpass(osc(90 + 30 * x, len(x), "saw"), 800) * np.sin(np.pi * x / 1.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * x)), 0.35)
    elif kind == "thunk": fx.add(at, thud(1.6), 1.0); fx.add(at, tom(80, 40, 0.5), 0.6); fx.add(at + 0.25, womp(), 0.8)
    elif kind == "ding": fx.add(at, ding(chord[0] + 12, 1.0), 0.6); fx.add(at + st, ding(chord[2] + 12, 1.0), 0.45)
    elif kind == "slosh":
        x = T(0.8); fx.add(at, lowpass(noise(len(x), 480 + p), 1100) * np.sin(np.pi * x / 0.8), 0.7)
        for k in range(4): fx.add(at + k * st * 2, drop(chord[(k + p) % 3] + 12 + 12 * (k % 2)), 0.5)
    elif kind == "thoom": fx.add(at, tom(70 - (p % 3) * 6, 35, 0.8), 0.7)
    elif kind == "crunch": fx.add(at, crunch(0.4, 303 + p), 0.7); fx.add(at, tom(90 - p, 45, 0.4), 0.4)
    elif kind == "whoosh": fx.add(at, whoosh(0.6, p % 2 == 0, 470 + p), 0.6)
    elif kind == "sparkle": fx.add(at, sparkle(51 + p, 8, 86), 0.7)
    elif kind == "stinger": fx.add(at, ding(72, 1.6), 0.7); fx.add(at + st * 2, ding(79, 1.4), 0.5); fx.add(at, sparkle(18, 6, 86), 0.6)
    elif kind == "tick": fx.add(at, blip(SCALE[p % 8] + 12, 0.06, "square", 0.25), 0.55)
    elif kind == "rumble": fx.add(at, rumble(2.0, 302 + p), 0.8)
    elif kind == "blip": fx.add(at, blip([69, 72, 76][p] + 12, 0.1, "square", 0.25), 0.8)
    elif kind == "swish": fx.add(at, whoosh(0.3, True, int(at * 10)), 0.4)

# ---------------- voice + mix ----------------
vo = Track(TOTAL)
for s_ in R.timeline: vo.add(s_["vo"], load_wav(f"vo_{s_['id']}.wav"))
v = vo.x / (np.abs(vo.x).max() + 1e-9) * 0.9
env = np.convolve(np.abs(v), np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
env = np.clip(env / (env.max() * 0.35), 0, 1)
DUCK = float(os.environ.get("DUCK", "0.55"))
music = echo(crush(mus.x), BEAT * 0.75, 0.35, 0.22); fxr = crush(fx.x, 7, 2)
N = int((TOTAL + 0.3) * SR)
fade = np.minimum(1, (TOTAL + 0.3 - np.arange(N) / SR) / 1.0)
MG, FG = float(os.environ.get("MG", "0.31")), float(os.environ.get("FG", "0.45"))
mus_b = MG * music[:N] * (1 - DUCK * env[:N]) * fade
fx_b = FG * fxr[:N] * (1 - 0.25 * env[:N]) * fade
sp = env[:N] > 0.5


def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


print("music vs voice (speech) %.1f dB | music between lines %.1f dBFS | voice %.1f dBFS | sfx peak %.1f dBFS"
      % (db(mus_b[sp]) - db(v[:N][sp]), db(mus_b[~sp]), db(v[:N][sp]), 20 * np.log10(np.abs(fx_b).max() + 1e-9)))
mix = np.tanh((v[:N] + mus_b + fx_b) * 1.1) / np.tanh(1.1)
write_wav("mix.wav", mix)
mo = (MG * music[:N] + FG * fxr[:N]) * fade; write_wav("music_only.wav", 0.9 * np.tanh(1.2 * mo / (np.abs(mo).max() + 1e-9)))   # music + SFX, no voice
print("audio", round(N / SR, 2), "events", len(ev))
