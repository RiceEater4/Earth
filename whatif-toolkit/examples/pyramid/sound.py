"""Custom soundtrack for 'What if Earth was a pyramid'. Each scene restarts the beat grid on a downbeat and
gets its own style; SFX are pitched to the key and land on the grid so they play as part of the music."""
import os, sys
sys.path.insert(0, os.environ.get("ENGINE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine")))
os.environ.setdefault("SCENES", "scenes.py")
import numpy as np
import render as R
from soundlib import *

TOTAL = R.TOTAL
BEAT = R.BEAT; st = BEAT / 4
# D double-harmonic ("desert") key: D Eb F# G A Bb C#
DH = [(38, [50, 54, 57]), (39, [51, 55, 58]), (38, [50, 54, 57]), (43, [55, 58, 62])]   # D Eb D Gm
DMAJ = [(38, [50, 54, 57]), (43, [55, 59, 62]), (45, [57, 61, 64]), (38, [50, 54, 57])]  # D G A D (sunrise)
DM = [(38, [50, 53, 57]), (34, [46, 50, 53]), (36, [48, 52, 55]), (33, [45, 49, 52])]    # Dm Bb C A (twist)
SCALE = [62, 63, 66, 67, 69, 70, 73, 74]
HERO = [(0, 74, 2), (2, 73, 1), (3, 70, 1), (4, 69, 3), (7, 70, 1), (8, 69, 1), (9, 67, 1), (10, 66, 2), (12, 67, 1), (13, 66, 1), (14, 63, 2)]

STYLE = dict(hook="intro", shape="march", slope="comedy", oceans="water", sunrise="bright", air="thin",
             corners="bounce", collapse="crush", twist="mystery", kicker="comedy", outro="march")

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
def prog_of(style): return DMAJ if style == "bright" else (DM if style == "mystery" else DH)
hook_hit = [e[0] for e in ev if e[1] == "thunk"][0]
for sc in R.timeline:
    style = STYLE[sc["id"]]; t0 = sc["start"]; t1 = t0 + sc["dur"]
    prog = prog_of(style); step = 0; t = t0
    while t < t1 - 1e-6:
        s16 = step % 16; bar = step // 16
        root, chord = prog[bar % 4]
        if style == "intro":
            if t < hook_hit:
                if s16 in (0, 8): mus.add(t, tom(90, 50, 0.5), 0.6)
                if s16 % 2 == 0: mus.add(t, blip(SCALE[(s16 // 2) % 8] + 12, st * 0.8, "square", 0.25), 0.1)
            else:
                if s16 in (0, 6, 10): mus.add(t, tom(), 0.8)
                if s16 % 2 == 0: mus.add(t, hat(seed=s16), 0.12)
                if s16 == 0:
                    for s0, m, ln in HERO: mus.add(t + s0 * st, blip(m, ln * st * 0.9, "square", 0.25), 0.22)
        if style == "march":
            if s16 in (0, 6, 10): mus.add(t, tom(), 0.75)
            if s16 in (4, 12): mus.add(t, snare(12), 0.3)
            if s16 % 2 == 0: mus.add(t, hat(seed=s16), 0.12)
            if s16 in (0, 3, 8, 11): mus.add(t, lowpass(osc(note(root - 12), int(st * 2.5 * SR), "saw"), 500) * adsr(int(st * 2.5 * SR), 0.005, 0.1, 0.6, 0.05), 0.35)
            if s16 == 0 and bar % 2 == 0:
                for s0, m, ln in HERO: mus.add(t + s0 * st, brass(m, ln * st * 0.95), 0.2)
            if s16 == 0 and bar % 2 == 1:
                for s0, m, ln in HERO: mus.add(t + s0 * st, pluck(m + 12, ln * st), 0.25)
        if style == "comedy":
            if s16 in (0, 8): mus.add(t, lowpass(osc(note(root - 12), int(st * 2 * SR), "square", 0.3), 900) * adsr(int(st * 2 * SR), 0.005, 0.05, 0.5, 0.05), 0.4)
            if s16 in (4, 12):
                for m in chord: mus.add(t, blip(m, st * 1.2, "square", 0.25), 0.12)
                mus.add(t, snare(12), 0.25)
            if s16 in (0, 8): mus.add(t, kick(0.6), 0.45)
        if style == "water":
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12, 0.5), 0.3)
            if s16 == 0:
                n = int(BEAT * 4 * SR); mus.add(t, lowpass(sum(osc(note(m), n, "tri") for m in chord), 1200) * adsr(n, 0.3, 0.4, 0.7, 0.5), 0.12)
            if s16 in (0, 8): mus.add(t, kick(0.7), 0.4)
        if style == "bright":
            if s16 % 2 == 0: mus.add(t, pluck(chord[(s16 // 2) % 3] + 12, 0.35), 0.3)
            if s16 in (0, 8): mus.add(t, kick(0.7), 0.5)
            if s16 in (4, 12): mus.add(t, snare(14), 0.3)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.1)
            if s16 in (0, 8): mus.add(t, lowpass(osc(note(root - 12), int(st * 3 * SR), "tri"), 700), 0.4)
        if style == "thin":
            if s16 == 0:
                n = int(BEAT * 4 * SR); mus.add(t, lowpass(osc(note(root - 12), n, "tri"), 400) * adsr(n, 0.4, 0.4, 0.7, 0.4), 0.45)
            if s16 in (6, 14): mus.add(t, pluck(SCALE[(bar * 3 + s16) % 8] + 12, 0.6), 0.12)
        if style == "bounce":
            if s16 % 4 == 0: mus.add(t, kick(0.8), 0.5)
            if s16 in (4, 12): mus.add(t, snare(13), 0.25)
            if s16 % 2 == 1: mus.add(t, hat(seed=s16), 0.1)
            if s16 in (0, 3, 6, 10): mus.add(t, blip(root + (12 if s16 % 2 else 0), st * 1.5, "square", 0.5), 0.2)
        if style == "crush":
            if s16 % 4 == 0: mus.add(t, kick(1.6), 0.8)
            if s16 % 2 == 1: mus.add(t, tom(110, 55, 0.3), 0.4)
            if s16 == 0:
                n = int(BEAT * 4 * SR); sig = np.tanh(3 * osc(note(root - 12), n, "saw")) * 0.5
                mus.add(t, lowpass(sig, 600) * adsr(n, 0.02, 0.3, 0.7, 0.2), 0.4)
                mus.add(t, brass(root + 12, BEAT * 3.8), 0.18)
        if style == "mystery":
            if s16 == 0:
                n = int(BEAT * 4 * SR)
                mus.add(t, lowpass(sum(osc(note(m - 12), n, "saw") for m in chord), 500) * adsr(n, 0.5, 0.5, 0.7, 0.5), 0.12)
            if s16 % 4 == 2: mus.add(t, pluck(chord[(s16 // 4) % 3] + 24, 0.4), 0.18)
            if s16 in (0, 10): mus.add(t, kick(0.5), 0.35)
        step += 1; t += st

# ---------------- SFX: loud, clear, in key ----------------
fx = Track(TOTAL)
def chord_at(t):
    sc = next(s for s in R.timeline if s["start"] <= t < s["start"] + s["dur"] + 1e-6)
    bar = int((t - sc["start"]) / (BEAT * 4) + 1e-6)
    return prog_of(STYLE[sc["id"]])[bar % 4]
def womp():
    out = np.zeros(int(1.4 * SR))
    for i, (m, ln) in enumerate([(57, 0.25), (56, 0.25), (55, 0.25), (54, 0.6)]):
        n = int(ln * SR); x = np.arange(n) / SR
        s = lowpass(osc(note(m) * (1 + (0.02 * np.sin(2 * np.pi * 6 * x) if i == 3 else 0)), n, "saw"), 1100) * adsr(n, 0.02, 0.05, 0.8, 0.08)
        o = int(i * 0.25 * SR); out[o:o + n] += s[:len(out) - o]
    return out * 0.5
for at, kind, p in ev:
    root, chord = chord_at(max(0.0, at))
    if kind == "riser": fx.add(at, riser(1.2 if p == 0 else 1.4, 200, 1600), 0.5)
    elif kind == "thunk": fx.add(at, thud(2.0), 1.2); fx.add(at, tom(70, 35, 0.8), 1.0); fx.add(at + 0.02, crunch(0.4, 400), 0.6)
    elif kind == "scrape": x = T(1.0); fx.add(at, bandpass(noise(len(x), 401), 300, 1800) * np.sin(np.pi * x / 1.0) * (1 + 0.5 * np.sin(2 * np.pi * 14 * x)), 0.5)
    elif kind == "tick": fx.add(at, blip(SCALE[p % 8] + 12, 0.06, "square", 0.25), 0.6)
    elif kind == "ding": fx.add(at, ding(chord[0] + 24, 1.0), 0.7)
    elif kind == "step": fx.add(at, blip(chord[p % 3], 0.07, "square", 0.4), 0.7); fx.add(at, lowpass(noise(int(0.05 * SR), 410 + p), 1500) * np.exp(-T(0.05) * 60), 0.5)
    elif kind == "huff": x = T(0.5); fx.add(at, bandpass(noise(len(x), 420), 400, 2500) * np.sin(np.pi * x / 0.5), 0.6)
    elif kind == "splash": fx.add(at, pop(SCALE[(p * 2) % 8] + 2), 1.0); x = T(0.4); fx.add(at, lowpass(noise(len(x), 430 + p), 2500) * np.exp(-x * 9), 0.5)
    elif kind == "sunup": fx.add(at, ding(chord[0] + 24, 1.4), 0.9); fx.add(at, sparkle(31, 6, 86), 0.6)
    elif kind == "jump": fx.add(at, boing(300 + p * 60, 700 + p * 80, 0.25), 0.5)
    elif kind == "wind": x = T(3.0); fx.add(at, bandpass(noise(len(x), 440), 200, 1200) * np.minimum(1, x / 0.5) * np.maximum(0, 1 - x / 3.0), 0.6)
    elif kind == "gasp": fx.add(at, blip(chord[2] + 12, 0.08, "square", 0.25), 0.7); fx.add(at + 0.1, blip(chord[2] + 24, 0.12, "square", 0.25), 0.7)
    elif kind == "boing": fx.add(at, boing(), 1.0)
    elif kind == "rumble": fx.add(at, rumble(3.0, 302), 1.0)
    elif kind == "crack": fx.add(at, crunch(0.5, 303 + p), 1.1); fx.add(at, tom(80 - p * 8, 40, 0.5), 0.6)
    elif kind == "settle": fx.add(at, thud(1.5), 1.0); fx.add(at + 0.05, brass(root, 1.2), 0.25)
    elif kind == "stinger": fx.add(at, ding(74, 1.6), 0.7); fx.add(at, sparkle(18, 6, 86), 0.6)
    elif kind == "beep": [fx.add(at + i * 0.18, blip(86, 0.08, "square", 0.25), 0.6) for i in range(2)]
    elif kind == "rise": fx.add(at, riser(1.8, 120, 900), 0.4); fx.add(at + 1.8, thud(1.0), 0.6)
    elif kind == "sparkle": fx.add(at, sparkle(51, 8, 86), 0.8)
    elif kind == "slip": fx.add(at, womp(), 0.9); fx.add(at, whoosh(0.3, False, 460), 0.5)
    elif kind == "blip": fx.add(at, blip([74, 78, 81][p] + 12, 0.1, "square", 0.25), 0.8)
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
