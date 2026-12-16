"""Custom soundtrack for 'What if Earth was a T. rex'. Each scene restarts the beat grid on a downbeat and
gets its own style; SFX are pitched to the key and land on the grid so they play as part of the music."""
import os, sys
sys.path.insert(0, os.environ.get("ENGINE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine")))
os.environ.setdefault("SCENES", "scenes.py")
import numpy as np
import render as R
from soundlib import *

TOTAL = R.TOTAL
BEAT = R.BEAT; st = BEAT / 4
DM = [(38, [50, 53, 57]), (34, [46, 50, 53]), (36, [48, 52, 55]), (33, [45, 49, 52])]   # Dm Bb C A
DMAJ = [(38, [50, 54, 57]), (43, [55, 59, 62]), (45, [57, 61, 64]), (38, [50, 54, 57])]  # D G A D
SCALE = [62, 65, 67, 69, 72, 74, 77]
HERO = [(0, 62, 3), (3, 65, 1), (4, 69, 4), (8, 67, 2), (10, 65, 2), (12, 69, 4)]        # brass motif (16ths)

STYLE = dict(hook="intro", shape="tribal", teeth="tribal", mouth="water", arms="comedy", tail="wobble",
             collapse="crush", asteroid="doom", twist="bright", outro="tribal")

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


# ---------------- music, one section per scene ----------------
mus = Track(TOTAL)
for sc in R.timeline:
    style = STYLE[sc["id"]]; t0 = sc["start"]; t1 = t0 + sc["dur"]
    prog = DMAJ if style == "bright" else DM
    step = 0; t = t0
    if sc["id"] == "hook":
        roar = [e[0] for e in ev if e[1] == "roar"][0]
    while t < t1 - 1e-6:
        s16 = step % 16; bar = step // 16
        root, chord = prog[bar % 4]
        if style == "intro":
            if t < roar:
                if s16 in (0, 8): mus.add(t, tom(90, 50, 0.5), 0.7)
            else:
                if s16 in (0, 6, 10): mus.add(t, tom(), 0.8)
                if s16 == 0: mus.add(t, brass(chord[0] + 12, BEAT * 3.5), 0.25)
        if style in ("tribal",):
            if s16 in (0, 6, 10): mus.add(t, tom(), 0.8)
            if s16 in (4, 12): mus.add(t, tom(220, 140, 0.2), 0.45)
            if s16 % 2 == 0: mus.add(t, hat(seed=s16), 0.12)
            if s16 in (0, 3, 8, 11): mus.add(t, lowpass(osc(note(root - 12), int(st * 2.5 * SR), "saw"), 500) * adsr(int(st * 2.5 * SR), 0.005, 0.1, 0.6, 0.05), 0.35)
            if bar % 2 == 0 and s16 == 0 and sc["id"] in ("shape", "outro"):
                for s0, m, ln in HERO: mus.add(t + s0 * st, brass(m + 12, ln * st * 0.95), 0.22)
            if sc["id"] == "teeth" and s16 == 0: mus.add(t, brass(chord[0] + 12, BEAT * 3.6), 0.12)
        if style == "water":
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12, 0.5), 0.3)
            if s16 == 0:
                n = int(BEAT * 4 * SR); mus.add(t, lowpass(sum(osc(note(m), n, "tri") for m in chord), 1200) * adsr(n, 0.3, 0.4, 0.7, 0.5), 0.12)
            if s16 in (0, 8): mus.add(t, kick(0.7), 0.4)
        if style == "comedy":
            if s16 in (0, 8): mus.add(t, lowpass(osc(note(root - 12), int(st * 2 * SR), "square", 0.3), 900) * adsr(int(st * 2 * SR), 0.005, 0.05, 0.5, 0.05), 0.4)
            if s16 in (4, 12):
                for m in chord: mus.add(t, blip(m, st * 1.2, "square", 0.25), 0.12)
            if s16 in (4, 12): mus.add(t, snare(12), 0.25)
            if s16 in (0, 8): mus.add(t, kick(0.6), 0.45)
        if style == "wobble":
            if s16 % 4 == 0: mus.add(t, kick(1.0), 0.6)
            if s16 in (4, 12): mus.add(t, snare(13), 0.35)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.12)
        if style == "crush":
            if s16 % 4 == 0: mus.add(t, kick(1.6), 0.8)
            if s16 % 2 == 1: mus.add(t, tom(110, 55, 0.3), 0.4)
            if s16 == 0:
                n = int(BEAT * 4 * SR); sig = np.tanh(3 * osc(note(root - 12), n, "saw")) * 0.5
                mus.add(t, lowpass(sig, 600) * adsr(n, 0.02, 0.3, 0.7, 0.2), 0.4)
                mus.add(t, brass(root + 12, BEAT * 3.8), 0.18)
        if style == "doom":
            if s16 == 0:
                n = int(BEAT * 4 * SR)
                mus.add(t, lowpass(sum(osc(note(m - 12), n, "saw") for m in chord), 500) * adsr(n, 0.5, 0.5, 0.7, 0.5), 0.1)
        if style == "bright":
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12, 0.35), 0.3)
            if s16 in (0, 8): mus.add(t, kick(0.7), 0.5)
            if s16 in (4, 12): mus.add(t, snare(14), 0.3)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.1)
            if s16 in (0, 8): mus.add(t, lowpass(osc(note(root - 12), int(st * 3 * SR), "tri"), 700), 0.4)
        step += 1; t += st

# ---------------- SFX: loud, clear, in key ----------------
fx = Track(TOTAL)


def roar(size=1.0, seed=0):
    x = T(1.5 * size); n = len(x)
    f = 95 * (1 + 0.6 * np.exp(-x * 3)) * (1 - 0.25 * x / x[-1])
    tone = osc(f, n, "saw") * 0.6 + osc(f * 1.5, n, "saw") * 0.3
    growl = (1 + 0.6 * np.sin(2 * np.pi * 32 * x))
    breath = bandpass(noise(n, 200 + seed), 300, 2400) * 1.2
    env = np.minimum(1, x / 0.08) * np.minimum(1, (x[-1] - x) / 0.5)
    return np.tanh(2.2 * (lowpass(tone, 1400) + breath) * growl) * env * 0.8


def wub(m):
    n = int(BEAT * 0.9 * SR); x = np.arange(n) / SR
    cut = 300 + 1500 * (0.5 + 0.5 * np.sin(2 * np.pi * 4 / BEAT * x))
    sig = osc(note(m), n, "saw") + osc(note(m) * 1.01, n, "saw")
    out = np.zeros(n); blk = 512
    for i in range(0, n, blk):
        out[i:i + blk] = lowpass(sig[i:i + blk], float(cut[i]))
    return out * adsr(n, 0.01, 0.1, 0.8, 0.1) * 0.6


def bawk(m):
    x = T(0.16); f = note(m) * (1.4 - 0.5 * x / 0.16)
    tone = osc(f, len(x), "square", 0.3) + 0.5 * noise(len(x), int(m))
    return bandpass(tone, 500, 3500) * np.minimum(1, x / 0.005) * np.exp(-x * 14) * 0.6


def womp():
    out = np.zeros(int(1.6 * SR))
    for i, (m, ln) in enumerate([(57, 0.3), (56, 0.3), (55, 0.3), (54, 0.7)]):
        n = int(ln * SR); x = np.arange(n) / SR
        f = note(m) * (1 + (0.02 * np.sin(2 * np.pi * 6 * x) if i == 3 else 0))
        s = lowpass(osc(f, n, "saw"), 1100) * adsr(n, 0.02, 0.05, 0.8, 0.08)
        o = int(i * 0.3 * SR); out[o:o + n] += s[:len(out) - o]
    return out * 0.5


def chord_at(t):
    sc = next(s for s in R.timeline if s["start"] <= t < s["start"] + s["dur"] + 1e-6)
    bar = int((t - sc["start"]) / (BEAT * 4) + 1e-6)
    return (DMAJ if STYLE[sc["id"]] == "bright" else DM)[bar % 4]


for at, kind, p in ev:
    root, chord = chord_at(max(0.0, at))
    if kind == "roar": fx.add(at, roar(p, int(at)), 1.1 * p + 0.2); fx.add(at, thud(1.4), 0.6 * p)
    elif kind == "glint":
        m = chord[p % 3] + 24 + 12 * (p // 3 % 2)
        fx.add(at, ding(m, 0.6), 0.75); fx.add(at, highpass(noise(int(0.06 * SR), 300 + p), 6000) * np.exp(-T(0.06) * 60), 0.5)
    elif kind == "pour":
        x = T(2.4); fx.add(at, lowpass(noise(len(x), 301), 1200) * np.sin(np.pi * x / 2.4), 0.7)
    elif kind == "drop": fx.add(at, pop(SCALE[(p * 2) % len(SCALE)] - 2), 1.0)
    elif kind == "reach": fx.add(at, blip(chord[p % 3] + 12, 0.12, "square", 0.3), 0.8); fx.add(at + BEAT / 2, blip(chord[(p + 1) % 3] + 12, 0.09, "square", 0.3), 0.6)
    elif kind == "womp": fx.add(at, womp(), 0.9)
    elif kind == "wub": fx.add(at, wub(root - 12), 0.9)
    elif kind == "rumble": fx.add(at, rumble(3.0, 302), 1.0)
    elif kind == "crack": fx.add(at, crunch(0.5, 303 + p), 1.1); fx.add(at, tom(80 - p * 8, 40, 0.5), 0.6)
    elif kind == "settle": fx.add(at, thud(1.5), 1.0); fx.add(at + 0.05, brass(root, 1.2), 0.25)
    elif kind == "whistle":
        x = T(1.6); f = 1800 - 1300 * (x / 1.6) ** 1.5
        fx.add(at, 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.3), 0.8)
        fx.add(at, lowpass(noise(len(x), 304), 2000) * (x / 1.6) ** 2, 0.5)
    elif kind == "impact":
        fx.add(at, explosion(305), 1.4); fx.add(at, thud(2.0), 1.0)
        x = T(4.0); fx.add(at + 0.6, lowpass(noise(len(x), 306), 400) * np.exp(-x * 0.6), 0.4)  # ash wind
    elif kind == "stinger": fx.add(at, ding(74, 1.6), 0.7); fx.add(at, sparkle(18, 6, 86), 0.6)
    elif kind == "bawk": fx.add(at, bawk([74, 78, 81][p]), 1.1)
    elif kind == "swish": fx.add(at, whoosh(0.3, True, int(at * 10)), 0.4)

# ---------------- voice + mix ----------------
vo = Track(TOTAL)
for s_ in R.timeline: vo.add(s_["vo"], load_wav(f"vo_{s_['id']}.wav"))
v = vo.x / (np.abs(vo.x).max() + 1e-9) * 0.9
env = np.convolve(np.abs(v), np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
env = np.clip(env / (env.max() * 0.35), 0, 1)
DUCK = float(os.environ.get("DUCK", "0.55"))
music = reverb(mus.x, 0.28); fxr = reverb(fx.x, 0.15)
N = int((TOTAL + 0.3) * SR)
fade = np.minimum(1, (TOTAL + 0.3 - np.arange(N) / SR) / 1.0)
MG, FG = float(os.environ.get("MG", "0.36")), float(os.environ.get("FG", "0.45"))
mus_b = MG * music[:N] * (1 - DUCK * env[:N]) * fade
fx_b = FG * fxr[:N] * (1 - 0.25 * env[:N]) * fade
sp = env[:N] > 0.5


def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


print("music vs voice (speech) %.1f dB | music between lines %.1f dBFS | voice %.1f dBFS | sfx peak %.1f dBFS"
      % (db(mus_b[sp]) - db(v[:N][sp]), db(mus_b[~sp]), db(v[:N][sp]), 20 * np.log10(np.abs(fx_b).max() + 1e-9)))
mix = np.tanh((v[:N] + mus_b + fx_b) * 1.1) / np.tanh(1.1)
write_wav("mix.wav", mix)
print("audio", round(N / SR, 2), "events", len(ev))
