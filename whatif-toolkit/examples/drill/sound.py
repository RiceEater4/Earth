"""Custom soundtrack for 'What if Earth was a drill'. Each scene restarts the beat grid on a downbeat and
gets its own style; SFX are pitched to the key and land on the grid so they play as part of the music."""
import os, sys
sys.path.insert(0, os.environ.get("ENGINE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine")))
os.environ.setdefault("SCENES", "scenes.py")
import numpy as np
import render as R
from soundlib import *

TOTAL = R.TOTAL
BEAT = 60 / float(os.environ.get("MUSIC_BPM", "112")); st = BEAT / 4   # tempo rule: 84-96 heavy/chill, 100-112 most, 120-130 chaotic
# D double-harmonic ("desert") key: D Eb F# G A Bb C#
DH = [(38, [50, 54, 57]), (39, [51, 55, 58]), (38, [50, 54, 57]), (43, [55, 58, 62])]   # D Eb D Gm
DMAJ = [(38, [50, 54, 57]), (43, [55, 59, 62]), (45, [57, 61, 64]), (38, [50, 54, 57])]  # D G A D (sunrise)
DM = [(38, [50, 53, 57]), (34, [46, 50, 53]), (36, [48, 52, 55]), (33, [45, 49, 52])]    # Dm Bb C A (twist)
SCALE = [62, 64, 65, 67, 69, 70, 72, 74]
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


# ---------------- music: Christmas carols (public domain), one style per scene ----------------
# melodies: (midi or None, length in units). kings: unit = eighth note in 6/8 ; others: unit = beat in 4/4
KINGS = [(69,2),(67,1),(65,2),(62,1),(64,1),(65,1),(64,1),(62,3)] * 2 + \
        [(65,1),(65,1),(67,1),(69,1),(69,1),(72,1),(70,1),(69,1),(67,1),(69,3),(67,1),(69,1),(67,1),(65,2),(64,1),(62,3)]
KINGS_ROOTS = [38, 38, 45, 38, 38, 38, 45, 38, 41, 46, 43, 45, 43, 45, 38, 38]          # one per 3-eighth bar
GODREST = [(62,1),(62,1),(69,1),(69,1),(67,1),(65,1),(64,1),(62,1),(60,1),(62,1),(64,1),(65,1),(67,1),(69,3),
           (69,1),(70,1),(67,1),(69,1),(70,1),(72,1),(74,1),(69,1),(67,1),(65,1),(62,1),(64,1),(65,2),(67,1),(69,3)]
GODREST_ROOTS = [38, 38, 36, 38, 41, 43, 45, 38]                                           # one per 4-beat bar
HARK = [(69,1),(74,1),(74,1.5),(73,.5),(74,1),(78,1),(78,1),(76,1),(81,1),(81,1),(81,1.5),(79,.5),(78,1),(76,1),(78,2)]
HARK_ROOTS = [38, 38, 43, 38]
DECK = [(69,1.5),(67,.5),(66,1),(64,1),(62,1),(64,1),(66,1),(62,1),(64,.5),(66,.5),(67,.5),(64,.5),(66,1.5),(64,.5),(62,1),(61,1),(62,2)]
DECK_ROOTS = [38, 38, 45, 38]
SILENT = [(69,1.5),(71,.5),(69,1),(66,3),(69,1.5),(71,.5),(69,1),(66,3),(76,2),(76,1),(73,3),(74,2),(74,1),(69,3)]
SILENT_ROOTS = [38, 38, 38, 38, 45, 45, 38, 38]
CAROL = [(65,1),(64,.5),(65,.5),(62,1)] * 4 + [(67,1),(65,.5),(67,.5),(64,1)] * 2 + [(65,1),(64,.5),(65,.5),(62,1)] * 2
CAROL_ROOTS = [38, 34, 31, 33]
SONG = dict(kings=(KINGS, KINGS_ROOTS, 3, BEAT / 2), godrest=(GODREST, GODREST_ROOTS, 4, BEAT),
            hark=(HARK, HARK_ROOTS, 4, BEAT), deck=(DECK, DECK_ROOTS, 4, BEAT), silent=(SILENT, SILENT_ROOTS, 3, BEAT),
            carol=(CAROL, CAROL_ROOTS, 3, BEAT * 0.75))
#           song       lead     oct  drums    bass     bells
CFG = dict(hook=("deck", "brass", 0, "68", "pulse", 1), shape=("deck", "square", 12, "pop", "bounce", 1),
           tip=("godrest", "square", 12, "bounce", "bounce", 1), grooves=("godrest", "pluck", 12, "comedy", "bounce", 1),
           ocean=("silent", "square", 12, "pop", "walk", 1), spin=("deck", "square", 12, "68", "pulse", 1),
           collapse=("carol", "brass", 0, "heavy", "dist", 1), twist=("kings", "square", 12, "68", "pulse", 1),
           depth=("kings", "pluck", 12, "pop", "walk", 1), kicker=("hark", "square", 0, "pop", "walk", 1),
           outro=("deck", "brass", 0, "68", "pulse", 1))
SLOW = ("twist", "depth", "kicker")   # these play at 96 BPM (mysterious)
STYLE = {k: ("bright" if v[0] in ("hark", "deck", "silent") else "minor") for k, v in CFG.items()}
DMIN = [62, 65, 69]; DMAJC = [62, 66, 69]


def bells(dur=0.12, seed=0):
    x = T(dur); n = len(x)
    return highpass(noise(n, 700 + seed), 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * x)) * np.exp(-x * 30)


def lead_note(kind, m, dur):
    if kind == "brass": return brass(m, dur) * 0.9
    if kind == "pluck": return pluck(m, max(dur, 0.35)) * 1.1
    if kind == "tri": return lowpass(osc(note(m), int(dur * SR), "tri"), 3000) * adsr(int(dur * SR), 0.01, 0.1, 0.8, 0.08) * 0.9
    return blip(m, dur, "square", 0.25) * 0.8


mus = Track(TOTAL)
hook_hit = [e[0] for e in ev if e[1] == "hit"][0]
song_spans = []
for sc in R.timeline:
    sid = sc["id"]; song, lead, octv, drums, bass, bel = CFG[sid]
    mel, roots, bar_u, u = SONG[song]
    if sid in SLOW: u *= 112 / 96                                   # slower, eerie versions
    t0 = sc["start"]; t1 = t0 + sc["dur"]
    start = hook_hit if sid == "hook" else t0
    song_spans.append((t0, t1, start, u, bar_u, roots, song))
    if sid == "hook":                                                      # before the hit: soft toms + bells
        tt = t0
        while tt < hook_hit - 0.05:
            mus.add(tt, tom(90, 50, 0.5), 0.5); mus.add(tt + BEAT / 2, bells(0.1, 1), 0.25); tt += BEAT
    # melody (loops)
    tt = start
    while tt < t1 - 0.05:
        for m, ln in mel:
            if tt >= t1 - 0.05: break
            dur = ln * u * 0.92
            if m is not None: mus.add(tt, lead_note(lead, m + octv, min(dur, t1 - tt)), 0.24 if lead != "brass" else 0.2)
            tt += ln * u
    # bass, drums, bells on the song's own grid
    nb = int((t1 - start) / (bar_u * u)) + 1
    for k in range(nb):
        bt = start + k * bar_u * u
        if bt >= t1 - 0.02: break
        r = roots[k % len(roots)]; bl = bar_u * u
        if bass == "pulse":
            for q in range(bar_u): mus.add(bt + q * u, lowpass(osc(note(r - 12 + (7 if q == 2 else 0)), int(u * 0.8 * SR), "saw"), 500) * adsr(int(u * 0.8 * SR), 0.005, 0.1, 0.6, 0.05), 0.33)
        elif bass == "bounce":
            for q in range(bar_u): mus.add(bt + q * u, lowpass(osc(note(r - 12 + (12 if q % 2 else 0)), int(u * 0.5 * SR), "square", 0.3), 900) * adsr(int(u * 0.5 * SR), 0.005, 0.05, 0.5, 0.05), 0.35)
        elif bass == "walk":
            for q in range(bar_u): mus.add(bt + q * u, lowpass(osc(note(r - 12 + [0, 4, 7, 12][q % 4]), int(u * 0.8 * SR), "tri"), 700), 0.45)
        elif bass in ("pad", "drone"):
            n = int(bl * SR); ch = [r + 12, r + 15 + (1 if song in ("hark", "deck", "silent") else 0), r + 19]
            mus.add(bt, lowpass(sum(osc(note(m), n, "tri") for m in ch), 1000) * adsr(n, 0.3, 0.3, 0.7, 0.3), 0.14 if bass == "pad" else 0.2)
        elif bass == "dist":
            n = int(bl * SR); sig = np.tanh(3 * osc(note(r - 12), n, "saw")) * 0.5; mus.add(bt, lowpass(sig, 600) * adsr(n, 0.02, 0.3, 0.7, 0.2), 0.4)
        # drums
        for q in range(bar_u * 2):                                        # 8th/16th sub-steps
            st_ = bt + q * u / 2
            if st_ >= t1 - 0.02: break
            if drums == "68":
                if q == 0: mus.add(st_, kick(1.0), 0.6); mus.add(st_, tom(), 0.4)
                if q == 3 and k % 2 == 1: mus.add(st_, snare(12), 0.3)
                if q % 2 == 0 and k % 2 == 0 and q == 4: mus.add(st_, tom(220, 140, 0.2), 0.35)
            elif drums in ("comedy", "pop", "bounce"):
                if q == 0: mus.add(st_, kick(0.7), 0.5)
                if q == 4 and drums != "bounce": mus.add(st_, snare(13), 0.25)
                if drums == "bounce" and q in (2, 6): mus.add(st_, snare(13), 0.18)
            elif drums == "soft":
                if q == 0: mus.add(st_, kick(0.6), 0.35)
            elif drums == "heavy":
                if q % 2 == 0: mus.add(st_, kick(1.6), 0.7)
                if q % 2 == 1: mus.add(st_, tom(110, 55, 0.3), 0.35)
            if bel and q % 2 == 1: mus.add(st_, bells(0.1, q + k), 0.22)
            if bel and q % 2 == 0: mus.add(st_, hat(seed=q), 0.07)

# ---------------- SFX: loud, clear, in key ----------------
fx = Track(TOTAL)
def chord_at(t):
    sc = next(x for x in R.timeline if x["start"] <= t < x["start"] + x["dur"] + 1e-6)
    return (38, DMAJC) if STYLE[sc["id"]] == "bright" else (38, DMIN)
def womp():
    out = np.zeros(int(1.4 * SR))
    for i, (m, ln) in enumerate([(57, 0.25), (56, 0.25), (55, 0.25), (54, 0.6)]):
        n = int(ln * SR); x = np.arange(n) / SR
        s = lowpass(osc(note(m) * (1 + (0.02 * np.sin(2 * np.pi * 6 * x) if i == 3 else 0)), n, "saw"), 1100) * adsr(n, 0.02, 0.05, 0.8, 0.08)
        o = int(i * 0.25 * SR); out[o:o + n] += s[:len(out) - o]
    return out * 0.5
def rip(dur=0.35, seed=0):
    x = T(dur); return bandpass(noise(len(x), 600 + seed), 1500, 6000) * (0.5 + 0.5 * (np.sin(2 * np.pi * 70 * x) > 0)) * np.exp(-x * 6)
def drill_buzz(dur=0.8, f0=70):
    x = T(dur); f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 9 * x))
    return lowpass(np.tanh(3 * osc(f, len(x), "saw")), 1800) * np.minimum(1, x / 0.05) * np.minimum(1, (dur - x) / 0.15)
for at, kind, p in ev:
    root, chord = chord_at(max(0.0, at))
    if kind == "riser": fx.add(at, riser(0.9, 200, 1600), 0.5)
    elif kind == "hit": fx.add(at, thud(2.0), 1.1); fx.add(at, tom(90, 40, 0.6), 0.7); fx.add(at, sparkle(31, 6, 86), 0.4)
    elif kind == "drill": fx.add(at, drill_buzz(0.9), 0.45)
    elif kind == "whoosh": fx.add(at, whoosh(0.6, p % 2 == 0, 470 + p), 0.6)
    elif kind == "tick": fx.add(at, blip(SCALE[p % 8] + 12, 0.06, "square", 0.25), 0.55)
    elif kind == "ding": fx.add(at, ding(chord[0] + 24, 1.0), 0.7)
    elif kind == "boing": fx.add(at, boing(), 0.9)
    elif kind == "trickle":
        for i in range(8): fx.add(at + i * 0.13, pop(chord[i % 3] + 24), 0.25)
    elif kind == "swirl": x = T(1.4); fx.add(at, bandpass(noise(len(x), 700), 300, 2000) * np.sin(np.pi * x / 1.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * x)), 0.6)
    elif kind == "slosh": x = T(0.7); fx.add(at, lowpass(noise(len(x), 480 + p), 1100) * np.sin(np.pi * x / 0.7), 0.8)
    elif kind == "splash": x = T(0.9); fx.add(at, lowpass(noise(len(x), 490), 3000) * np.exp(-x * 4), 0.9); fx.add(at, thud(1.0), 0.5)
    elif kind == "whee": fx.add(at, boing(400, 1200, 0.5), 0.5)
    elif kind == "rumble": fx.add(at, rumble(2.5, 302 + p), 0.9)
    elif kind == "crack": fx.add(at, crunch(0.5, 303 + p), 1.0); fx.add(at, tom(80 - p * 8, 40, 0.5), 0.6)
    elif kind == "settle": fx.add(at, thud(1.5), 1.0); fx.add(at + 0.05, brass(root, 1.2), 0.25)
    elif kind == "stinger": fx.add(at, ding(74, 1.6), 0.7); fx.add(at, sparkle(18, 6, 86), 0.6)
    elif kind == "drone": fx.add(at, drill_buzz(2.6, 55), 0.3)
    elif kind == "womp": fx.add(at, womp(), 0.8)
    elif kind == "sizzle": x = T(2.0); fx.add(at, highpass(noise(len(x), 730), 3000) * np.minimum(1, x / 0.5) * (1 - x / 2.0), 0.35)
    elif kind == "bloop": fx.add(at, boing(300, 80, 0.4), 0.8); fx.add(at + 0.15, pop(chord[0] + 12), 0.5)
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
MG, FG = float(os.environ.get("MG", "0.27")), float(os.environ.get("FG", "0.45"))
mus_b = MG * music[:N] * (1 - DUCK * env[:N]) * fade
fx_b = FG * fxr[:N] * (1 - 0.25 * env[:N]) * fade
sp = env[:N] > 0.5


def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


print("music vs voice (speech) %.1f dB | music between lines %.1f dBFS | voice %.1f dBFS | sfx peak %.1f dBFS"
      % (db(mus_b[sp]) - db(v[:N][sp]), db(mus_b[~sp]), db(v[:N][sp]), 20 * np.log10(np.abs(fx_b).max() + 1e-9)))
mix = np.tanh((v[:N] + mus_b + fx_b) * 1.1) / np.tanh(1.1)
write_wav("mix.wav", mix)
print("audio", round(N / SR, 2), "events", len(ev))
