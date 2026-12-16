"""Reusable synth instruments + satisfying SFX for per-video soundtracks."""
import math, wave
import numpy as np

SR = 44100


def T(sec):
    return np.arange(int(sec * SR)) / SR


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def adsr(n, a=0.005, d=0.1, s=0.6, r=0.1, hold=None):
    x = np.arange(n) / SR
    hold = hold if hold is not None else max(0, n / SR - r)
    e = np.where(x < a, x / max(a, 1e-4), 1.0)
    e = np.where((x >= a) & (x < a + d), 1 - (1 - s) * (x - a) / max(d, 1e-4), e)
    e = np.where((x >= a + d) & (x < hold), s, e)
    e = np.where(x >= hold, s * np.maximum(0, 1 - (x - hold) / max(r, 1e-4)), e)
    return e


def osc(freq, n, kind="square", duty=0.5, phase0=0.0):
    f = np.broadcast_to(np.asarray(freq, dtype=np.float64), (n,))
    ph = (np.cumsum(f) / SR + phase0) % 1
    if kind == "square": return np.where(ph < duty, 1.0, -1.0)
    if kind == "tri": return 4 * np.abs(ph - 0.5) - 1
    if kind == "saw": return 2 * ph - 1
    return np.sin(2 * np.pi * ph)


def lowpass(x, cutoff):
    a = math.exp(-2 * math.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    # vectorised one-pole via lfilter-like recursion in chunks
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def noise(n, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, n)


# ---------- drums ----------
def kick(heavy=1.0):
    t = T(0.45 * heavy)
    f = 40 + 120 * np.exp(-t * 28 / heavy)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7 / heavy) + 0.15 * noise(len(t), 1) * np.exp(-t * 120)


def snare(seed=2):
    t = T(0.25)
    return 0.55 * lowpass(noise(len(t), seed), 6000) * np.exp(-t * 18) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)


def hat(open_=False, seed=3):
    t = T(0.18 if open_ else 0.05)
    return 0.4 * highpass(noise(len(t), seed), 7000) * np.exp(-t * (14 if open_ else 80))


# ---------- satisfying SFX ----------
def thud(size=1.0, seed=4):
    t = T(0.6 * size)
    body = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 6 / size)
    dirt = lowpass(noise(len(t), seed), 900) * np.exp(-t * 14)
    return 0.9 * body + 0.6 * dirt


def boing(f0=180, f1=520, dur=0.45):
    t = T(dur)
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 9)) + 25 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5)
    return 0.5 * osc(f, len(t), "tri") * np.exp(-t * 4)


def blip(m=84, dur=0.08, kind="square", duty=0.25):
    n = int(dur * SR)
    return 0.35 * osc(note(m), n, kind, duty) * adsr(n, 0.002, dur * 0.4, 0.3, dur * 0.4)


def pop(m=79):
    t = T(0.12)
    f = note(m) * (1 + 1.5 * np.exp(-t * 60))
    return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35)


def ding(m=88, dur=1.2):
    t = T(dur)
    return 0.3 * (np.sin(2 * np.pi * note(m) * t) + 0.4 * np.sin(2 * np.pi * note(m) * 2.76 * t) * np.exp(-t * 4)) * np.exp(-t * 3)


def sparkle(seed=5, n_notes=6, base=84):
    out = np.zeros(int(0.9 * SR)); r = np.random.default_rng(seed)
    scale = [0, 4, 7, 11, 12, 14, 16, 19]
    for i in range(n_notes):
        s = ding(base + scale[r.integers(0, len(scale))], 0.5) * 0.6
        o = int(i * 0.055 * SR); out[o:o + len(s)] += s[:len(out) - o]
    return out


def whoosh(dur=0.6, rise=True, seed=6):
    t = T(dur); n = len(t)
    env = np.sin(np.pi * t / dur) ** 2
    x = noise(n, seed)
    lo = lowpass(x, 600); hi = lowpass(x, 4000)
    mix = np.linspace(0, 1, n) if rise else np.linspace(1, 0, n)
    return 0.6 * (lo * (1 - mix) + hi * mix) * env


def rumble(dur=1.5, seed=7):
    t = T(dur)
    return 0.8 * lowpass(noise(len(t), seed), 120) * np.minimum(1, t / 0.15) * np.exp(-np.maximum(0, t - dur * 0.6) * 6)


def crunch(dur=0.5, seed=8):
    t = T(dur)
    grit = noise(len(t), seed) * (np.random.default_rng(seed + 1).random(len(t)) < 0.15)
    out = 0.7 * lowpass(grit, 3000) * np.exp(-t * 7)
    th = thud(0.8)[:len(t)]; out[:len(th)] += 0.5 * th
    return out


def explosion(seed=9):
    t = T(1.6)
    out = 0.9 * lowpass(noise(len(t), seed), 500) * np.exp(-t * 2.8)
    th = thud(1.4)[:len(t)]; out[:len(th)] += 0.8 * th
    return out


def heartbeat():
    out = np.zeros(int(0.5 * SR))
    for o, a in [(0.0, 1.0), (0.18, 0.7)]:
        t = T(0.16); s = a * np.sin(2 * np.pi * np.cumsum(45 + 40 * np.exp(-t * 40)) / SR) * np.exp(-t * 22)
        i = int(o * SR); out[i:i + len(s)] += s
    return 0.9 * out


def creak(dur=0.5, seed=10):
    t = T(dur)
    f = 140 + 60 * np.sin(2 * np.pi * 3 * t) + 30 * noise(len(t), seed).cumsum() / SR * 30
    return 0.25 * osc(f, len(t), "saw") * np.sin(np.pi * t / dur) ** 2


def riser(dur=1.5, f0=200, f1=1600):
    t = T(dur); f = f0 * (f1 / f0) ** (t / dur)
    return 0.22 * osc(f, len(t), "square", 0.3) * (t / dur) ** 2


def tick():
    t = T(0.03)
    return 0.4 * highpass(noise(len(t), 11), 3000) * np.exp(-t * 200)


# ---------- helpers ----------
class Track:
    def __init__(self, dur):
        self.x = np.zeros(int((dur + 2) * SR))

    def add(self, at, sig, gain=1.0):
        i = int(at * SR)
        if i < 0: sig = sig[-i:]; i = 0
        j = min(len(self.x), i + len(sig))
        if j > i: self.x[i:j] += gain * sig[:j - i]


def reverb(x, wet=0.25):
    out = x.copy()
    for d, g in [(0.029, 0.5), (0.037, 0.45), (0.047, 0.4), (0.071, 0.33), (0.113, 0.25), (0.163, 0.18), (0.241, 0.12)]:
        k = int(d * SR); out[k:] += wet * g * x[:-k]
    return out


def load_wav(path):
    with wave.open(path) as f:
        a = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        sr = f.getframerate()
    idx = np.arange(int(len(a) * SR / sr)) * sr / SR
    return np.interp(idx, np.arange(len(a)), a)


def write_wav(path, x):
    x = x / (np.abs(x).max() + 1e-9) * 0.89
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((x * 32767).astype(np.int16).tobytes())
