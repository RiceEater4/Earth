"""Custom soundtrack for 'What if Earth had Earth as a tennis racket'. Each scene restarts the beat grid on a downbeat and
gets its own style; SFX are pitched to the key and land on the grid so they play as part of the music."""
import os, sys
sys.path.insert(0, os.environ.get("ENGINE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine")))
os.environ.setdefault("SCENES", "scenes.py")
import numpy as np
import render as R
from soundlib import *

TOTAL = R.TOTAL
BEAT = 60 / float(os.environ.get("MUSIC_BPM", "108")); st = BEAT / 4   # tempo rule: 84-96 heavy/chill, 100-112 most, 120-130 chaotic
KEY = 2    # B minor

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
# Key: A minor (moody, space) -> C major for the twist. Progression Am - F - C - G (i - VI - III - VII).
# melodies: (midi or None, length in beats)
THEME = [(76,.5),(74,.5),(72,1),(69,1),(72,.5),(74,.5),      # "moon theme" - main hook
         (76,1.5),(79,.5),(76,1),(74,1),
         (72,.5),(74,.5),(76,1),(81,1),(79,.5),(76,.5),
         (74,3),(None,1)]
THEME_ROOTS = [45, 41, 48, 43]                                  # Am F C G, one per bar
BOX = [(81,1),(76,1),(84,1),(83,.5),(81,.5), (79,1),(76,1),(74,2),          # music-box lullaby for the night sky
       (77,1),(76,1),(72,1),(74,1), (76,3),(None,1)]
BOX_ROOTS = [45, 48, 41, 45]
BOUNCE = [(69,.5),(None,.5),(72,.5),(69,.5),(74,.5),(None,.5),(72,1),      # comedy bounce (weight)
          (69,.5),(None,.5),(67,.5),(69,.5),(64,1),(None,1)]
BOUNCE_ROOTS = [45, 43]
ARP = [(69,.5),(72,.5),(76,.5),(81,.5),(76,.5),(72,.5),(69,.5),(72,.5),    # watery arpeggios (tides, ring)
       (65,.5),(69,.5),(72,.5),(77,.5),(72,.5),(69,.5),(65,.5),(69,.5),
       (64,.5),(67,.5),(72,.5),(76,.5),(72,.5),(67,.5),(64,.5),(67,.5),
       (67,.5),(71,.5),(74,.5),(79,.5),(74,.5),(71,.5),(67,.5),(71,.5)]
ARP_ROOTS = [45, 41, 48, 43]
RIFF = [(57,.5),(57,.5),(60,.5),(57,.5),(62,.5),(60,.5),(59,.5),(55,.5)] * 2   # heavy riff (crash)
RIFF_ROOTS = [45, 45, 41, 43]
SHADOW = [(69,1),(None,.5),(70,.5),(69,1),(65,1), (64,2),(62,1),(64,1)]       # eclipse: dark, with a flat-2 sting
SHADOW_ROOTS = [45, 46]
BRIGHT = [(72,.5),(76,.5),(79,1),(81,.5),(79,.5),(76,1), (77,1),(76,.5),(74,.5),(72,2),   # twist: bright C major groove
          (72,.5),(76,.5),(79,1),(84,1),(83,.5),(79,.5), (81,3),(None,1)]
BRIGHT_ROOTS = [48, 43, 45, 41]
# 6/8 march (unit = eighth note, 3 per half-bar), in the pyramid video's carol style - original tune
MARCH = [(76,2),(74,1),(72,2),(69,1), (71,1),(72,1),(71,1),(69,3), (72,2),(74,1),(76,2),(79,1), (77,1),(76,1),(74,1),(76,3),
         (72,1),(72,1),(74,1),(76,1),(76,1),(79,1), (77,1),(76,1),(74,1),(72,3), (74,1),(72,1),(71,1),(69,3), (69,3),(None,3)]
MARCH_ROOTS = [45, 45, 43, 45, 41, 48, 41, 48, 45, 48, 41, 45, 43, 45, 45, 45]
SONG = dict(march=(MARCH, MARCH_ROOTS, 3, BEAT / 2), theme=(THEME, THEME_ROOTS, 4, BEAT), box=(BOX, BOX_ROOTS, 4, BEAT), bounce=(BOUNCE, BOUNCE_ROOTS, 4, BEAT),
            arp=(ARP, ARP_ROOTS, 4, BEAT), riff=(RIFF, RIFF_ROOTS, 4, BEAT), shadow=(SHADOW, SHADOW_ROOTS, 4, BEAT),
            bright=(BRIGHT, BRIGHT_ROOTS, 4, BEAT))
#           song      lead       oct  drums     bass     extra-perc
#           song      lead      oct  drums     bass     bells
CFG = dict(hook=("theme", "brass", 0, "68", "pulse", 1), shape=("march", "brass", 0, "68", "pulse", 1),
           size=("march", "square", 0, "68", "pulse", 1), holes=("bounce", "pluck", 12, "comedy", "bounce", 1),
           handle=("bounce", "square", 12, "comedy", "bounce", 1), oceans=("arp", "pluck", 0, "bounce", "bounce", 1),
           spin=("riff", "square", 0, "heavy", "dist", 1), flip=("riff", "square", 12, "heavy", "dist", 1),
           collapse=("riff", "brass", 0, "heavy", "dist", 1), twist=("shadow", "square", 0, "pop", "walk", 1),
           kicker=("bright", "pluck", 12, "pop", "walk", 1), outro=("bright", "brass", 0, "68", "pulse", 1))
SLOW = ("twist", "kicker")   # these play at 100 BPM
STYLE = {k: ("bright" if v[0] == "bright" else "minor") for k, v in CFG.items()}
DMIN = [69 + KEY, 72 + KEY, 76 + KEY]; DMAJC = [72 + KEY, 76 + KEY, 79 + KEY]        # SFX are tuned to A minor / C major


def third(r):                                     # diatonic chord quality (r is already transposed)
    return 3 if ((r - KEY) % 12) in (9, 2, 4) else 4


def musicbox(m, dur=0.5):
    x = T(max(dur, 0.6)); f = note(m)
    return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-x * 14)) * np.exp(-x * 5)


def bells(dur=0.12, seed=0):
    x = T(dur); n = len(x)
    return highpass(noise(n, 700 + seed), 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * x)) * np.exp(-x * 30)


def lead_note(kind, m, dur):
    if kind == "brass": return brass(m, dur) * 0.9
    if kind == "pluck": return pluck(m, max(dur, 0.35)) * 1.1
    if kind == "musicbox": return musicbox(m, dur) * 0.9
    if kind == "saw": return lowpass(np.tanh(2 * osc(note(m), int(dur * SR), "saw")), 2500) * adsr(int(dur * SR), 0.005, 0.05, 0.7, 0.03) * 0.7
    if kind == "tri": return lowpass(osc(note(m), int(dur * SR), "tri"), 3000) * adsr(int(dur * SR), 0.01, 0.1, 0.8, 0.08) * 0.9
    return blip(m, dur, "square", 0.25) * 0.8


mus = Track(TOTAL)
hook_hit = ([e[0] for e in ev if e[1] == "hit"] or [0.0])[0]
song_spans = []
for sc in R.timeline:
    sid = sc["id"]; song, lead, octv, drums, bass, bel = CFG[sid]
    mel, roots, bar_u, u = SONG[song]
    if sid in SLOW: u *= 112 / 100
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
            if m is not None: mus.add(tt, lead_note(lead, m + octv + KEY, min(dur, t1 - tt)), 0.24 if lead != "brass" else 0.2)
            tt += ln * u
    # bass, drums, bells on the song's own grid
    nb = int((t1 - start) / (bar_u * u)) + 1
    for k in range(nb):
        bt = start + k * bar_u * u
        if bt >= t1 - 0.02: break
        r = roots[k % len(roots)] + KEY; bl = bar_u * u
        if bass == "pulse":
            for q in range(bar_u): mus.add(bt + q * u, lowpass(osc(note(r - 12 + (7 if q == 2 else 0)), int(u * 0.8 * SR), "saw"), 500) * adsr(int(u * 0.8 * SR), 0.005, 0.1, 0.6, 0.05), 0.33)
        elif bass == "bounce":
            for q in range(bar_u): mus.add(bt + q * u, lowpass(osc(note(r - 12 + (12 if q % 2 else 0)), int(u * 0.5 * SR), "square", 0.3), 900) * adsr(int(u * 0.5 * SR), 0.005, 0.05, 0.5, 0.05), 0.35)
        elif bass == "walk":
            for q in range(bar_u): mus.add(bt + q * u, lowpass(osc(note(r - 12 + [0, 4, 7, 12][q % 4]), int(u * 0.8 * SR), "tri"), 700), 0.45)
        elif bass in ("pad", "drone"):
            n = int(bl * SR); ch = [r + 12, r + 12 + third(r), r + 19]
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
    elif kind == "pop": fx.add(at, pop(chord[p % 3] + 12 + (p % 2) * 12), 0.35)
    elif kind == "shimmer": fx.add(at, sparkle(61 + p, 10, 90), 0.5)
    elif kind == "creak": x = T(1.4); fx.add(at, lowpass(osc(90 + 30 * x, len(x), "saw"), 800) * np.sin(np.pi * x / 1.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * x)), 0.35)
    elif kind == "thunk": fx.add(at, thud(1.6), 1.0); fx.add(at, tom(80, 40, 0.5), 0.6); fx.add(at + 0.25, womp(), 0.8)
    elif kind == "ding": fx.add(at, ding(chord[p % 3] + 24, 1.0), 0.7)
    elif kind == "chime":
        for i, m in enumerate((DMAJC if p else DMIN) + [(DMAJC if p else DMIN)[0] + 12]): fx.add(at + i * BEAT / 4, ding(m + 12, 1.2), 0.45)
    elif kind == "glassup": fx.add(at, riser(1.0, 600, 3000), 0.3); fx.add(at + 1.0, ding(DMIN[2] + 24, 1.0), 0.4)
    elif kind == "plane": x = T(1.5); fx.add(at, bandpass(noise(len(x), 660), 300, 1500) * np.sin(np.pi * x / 1.5), 0.35)
    elif kind == "shake":
        for i in range(8): fx.add(at + i * BEAT / 4, highpass(noise(int(0.06 * SR), 670 + i), 4000) * np.exp(-T(0.06) * 40), 0.4)
        fx.add(at, sparkle(81, 12, DMIN[0] + 24), 0.5)
    elif kind == "bonk": fx.add(at, ding(DMIN[0] + 12, 0.8), 0.6); fx.add(at, thud(1.0), 0.6); fx.add(at + 0.1, boing(400, 150, 0.4), 0.5)
    elif kind == "down":
        fx.add(at, blip(DMIN[(5 - p) % 3] + 12 - p, 0.1, "square", 0.25), 0.5)
    elif kind == "air": x = T(1.6); fx.add(at, bandpass(noise(len(x), 680), 800, 5000) * np.minimum(1, x / 0.2) * np.minimum(1, (1.6 - x) / 0.4), 0.45); fx.add(at + 0.4, ding(DMAJC[0] + 24, 1.0), 0.4)
    elif kind == "boing": fx.add(at, boing(200 + 40 * p, 600 + 60 * p, 0.35), 0.5)
    elif kind == "cricket":
        for j in range(3):
            for i in range(4): fx.add(at + j * 0.45 + i * 0.03, osc(4200, int(0.02 * SR), "square") * np.linspace(1, 0, int(0.02 * SR)), 0.12)
    elif kind == "scratch":
        x = T(0.35); f = 300 + 900 * np.abs(np.sin(x * 18)); fx.add(at, lowpass(noise(len(x), 5), 3000) * np.sin(np.pi * x / 0.35) * (0.5 + 0.5 * np.sin(np.cumsum(f) / SR * 6.28)), 0.5)
    elif kind == "step": fx.add(at, tom(140 + 20 * (p % 2), 60, 0.12), 0.35)
    elif kind == "wind":
        x = T(2.5); fx.add(at, lowpass(noise(len(x), 77), 500) * np.sin(np.pi * x / 2.5), 0.5)
    elif kind == "drain":
        x = T(2.2); fx.add(at, lowpass(noise(len(x), 690), 900) * np.sin(np.pi * x / 2.2), 0.6)
        for i in range(6): fx.add(at + i * st * 2, pop(DMIN[i % 3] + 12 - i), 0.3)
    elif kind == "launch": fx.add(at, rumble(1.2, 640), 0.6); fx.add(at, riser(1.0, 150, 900), 0.4)
    elif kind == "shimmer": fx.add(at, sparkle(61 + p, 10, DMIN[0] + 24), 0.5)
    elif kind == "wobble":
        x = T(1.6); f = note(chord[0]) * (1 + 0.06 * np.sin(2 * np.pi * 5 * x)); fx.add(at, osc(f, len(x), "square", 0.25) * np.sin(np.pi * x / 1.6) * 0.25, 0.6)
    elif kind == "smash": fx.add(at, crunch(0.5, 650 + p), 0.9); fx.add(at, thud(1.5), 0.8); fx.add(at, tom(80 - p * 5, 40, 0.5), 0.5)
    elif kind == "beep":
        for i in range(3): fx.add(at + i * BEAT / 2, blip(chord[0] + 36, 0.08, "square", 0.25), 0.5)
    elif kind == "alarm":
        for i in range(4): fx.add(at + i * BEAT / 2, blip(chord[2] + 12 + (5 if i % 2 else 0), BEAT * 0.4, "square", 0.5), 0.5)
    elif kind == "thud": fx.add(at, thud(1.6), 1.0)
    elif kind == "rawr":
        x = T(0.7); f = 160 * (1 + 0.4 * np.exp(-x * 4)); fx.add(at, np.tanh(2 * (lowpass(osc(f, len(x), "saw"), 1200) + bandpass(noise(len(x), 610), 300, 2000))) * np.minimum(1, x / 0.05) * np.minimum(1, (0.7 - x) / 0.3), 0.5)
    elif kind == "boom": fx.add(at, explosion(611), 1.0); fx.add(at, thud(2.2), 0.8); fx.add(at, tom(60, 30, 1.0), 0.8)
    elif kind == "wave": x = T(2.6); fx.add(at, lowpass(noise(len(x), 620), 900) * np.minimum(1, x / 1.6) * np.minimum(1, (2.6 - x) / 0.5), 0.9); fx.add(at + 1.6, crunch(0.6, 621), 0.5)
    elif kind == "fire": x = T(3.0); fx.add(at, bandpass(noise(len(x), 630), 200, 3000) * (0.6 + 0.4 * (noise(len(x), 631) > 1.5)) * np.minimum(1, x / 0.5) * np.minimum(1, (3 - x) / 0.6), 0.45)
    elif kind == "ember": fx.add(at, pop(chord[p % 3] + 24), 0.25)
    elif kind == "zip":
        x = T(0.35); f = note(chord[p % 3] + 36) * (1.2 - 0.5 * x / 0.35); fx.add(at, osc(f, len(x), "square", 0.125) * np.exp(-x * 8) * 0.3, 0.5)
    elif kind == "sizzle": x = T(1.2); fx.add(at, highpass(noise(len(x), 520 + p), 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * x)) * np.sin(np.pi * x / 1.2), 0.45)
    elif kind == "boil":
        for i in range(14): fx.add(at + i * st, pop(chord[i % 3] + 12 * (i % 2)), 0.3)
    elif kind == "steam": x = T(1.6); fx.add(at, bandpass(noise(len(x), 530), 1500, 7000) * np.sin(np.pi * x / 1.6), 0.5)
    elif kind == "freeze":
        fx.add(at, sparkle(71, 10, chord[0] + 24), 0.6); x = T(0.6); fx.add(at, highpass(noise(len(x), 540), 4000) * np.exp(-x * 6), 0.5)
    elif kind == "slosh": x = T(0.8); fx.add(at, lowpass(noise(len(x), 480 + p), 1100) * np.sin(np.pi * x / 0.8), 0.8)
    elif kind == "thoom": fx.add(at, tom(70 - (p % 3) * 6, 35, 0.8), 0.7)
    elif kind == "crunch": fx.add(at, crunch(0.4, 303 + p), 0.7); fx.add(at, tom(90 - p, 45, 0.4), 0.4)
    elif kind == "whoosh": fx.add(at, whoosh(0.6, p % 2 == 0, 470 + p), 0.45)
    elif kind == "sparkle": fx.add(at, sparkle(51 + p, 8, 86), 0.7)
    elif kind == "stinger": fx.add(at, ding(DMAJC[0] + 12, 1.6), 0.7); fx.add(at, sparkle(18, 6, 86), 0.6)
    elif kind == "tick": fx.add(at, blip([64, 66, 67, 69, 71, 72, 74, 76][p % 8] + 12, 0.06, "square", 0.25), 0.55)
    elif kind == "rumble": fx.add(at, rumble(2.0, 302 + p), 0.8)
    elif kind == "blip": fx.add(at, blip(DMIN[p % 3] + 12 + 12 * (p // 3 % 2), 0.1, "square", 0.25), 0.8)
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
mo = (MG * music[:N] + FG * fxr[:N]) * fade; write_wav("music_only.wav", 0.9 * mo / (np.abs(mo).max() + 1e-9))
print("audio", round(N / SR, 2), "events", len(ev))
