"""Narrator: Kokoro TTS voice + espeak-ng pronunciation.
Run from inside a video folder that has script.json:
    python ../../engine/tts.py am_michael 1.12
Writes vo_<id>.wav for every line plus vo_meta.json (exact word timings for captions/animation).

Env vars (optional):
    KOKORO_MODEL   path to kokoro-v1.0.onnx    (default: <toolkit>/assets/tts/kokoro.onnx)
    KOKORO_VOICES  path to voices-v1.0.bin     (default: <toolkit>/assets/tts/voices.bin)
    ESPEAK         espeak-ng executable        (default: "espeak-ng" on your PATH)
    ESPEAK_DATA    espeak-ng-data folder (only needed for a custom espeak build)
    PAUSE          multiply all pauses between phrases (default 1.0)
    PHONFIX        pronunciation fixes, "wrong=>right;wrong2=>right2" in IPA, e.g.
                   PHONFIX="sˈaɪnɛstʃə=>sɪnˈɛstiə"
"""
import json, os, re, subprocess, sys, wave
import numpy as np, onnxruntime as ort

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ESPEAK = os.environ.get("ESPEAK", "espeak-ng")
VOCAB = json.load(open(os.path.join(ROOT, "assets", "tts", "config.json")))["vocab"]
VOICE = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 1.12
SR = 24000

sess = ort.InferenceSession(os.environ.get("KOKORO_MODEL", os.path.join(ROOT, "assets", "tts", "kokoro.onnx")),
                            providers=["CPUExecutionProvider"])
voices = np.load(os.environ.get("KOKORO_VOICES", os.path.join(ROOT, "assets", "tts", "voices.bin")))
inp = {i.name: i for i in sess.get_inputs()}
tok_name = "input_ids" if "input_ids" in inp else "tokens"


def phon(text):
    env = dict(os.environ)
    if os.environ.get("ESPEAK_DATA"): env["ESPEAK_DATA_PATH"] = os.environ["ESPEAK_DATA"]
    out = subprocess.run([ESPEAK, "-q", "--ipa", "-v", "en-us", text], capture_output=True, text=True, env=env).stdout
    ps = " ".join("".join(c for c in out.replace("\n", " ") if c in VOCAB).split())
    for pair in filter(None, os.environ.get("PHONFIX", "").split(";")):
        a, b = pair.split("=>"); ps = ps.replace(a, b)
    return ps


def infer(ps):
    tokens = [VOCAB[c] for c in ps if c in VOCAB]
    style = voices[VOICE][len(tokens) - 1]
    feeds = {tok_name: np.array([[0, *tokens, 0]], dtype=np.int64),
             "style": style.astype(np.float32), "speed": np.array([SPEED], dtype=np.float32)}
    a = np.asarray(sess.run(None, feeds)[0]).ravel()
    nz = np.where(np.abs(a) > 0.008)[0]
    return a[max(0, nz[0] - 300): nz[-1] + 1200]


def synth(text):
    # one inference per phrase, so phrase boundaries give exact caption timing
    clauses = re.findall(r"[^,.?!…]+(?:\.\.\.|[,.?!…])*", text)
    chunks, word_times, t, allps = [], [], 0.0, []
    for cl in clauses:
        cl = cl.strip()
        if not cl: continue
        punct = re.sub(r"[^,.?!]", "", cl[-3:]) or "."
        punct = "…" if "..." in cl else punct[-1]
        body = re.sub(r"[,.?!…]+$", "", cl)
        ps = phon(body) + punct
        allps.append(ps)
        a = infer(ps)
        words = cl.split()
        pw = ps.split()
        w_len = [len(p) for p in pw] if len(pw) == len(words) else [len(w) for w in words]
        tot = sum(w_len); dur = len(a) / SR; c = 0
        for w, L in zip(words, w_len):
            word_times.append([w, t + dur * c / tot, t + dur * (c + L) / tot]); c += L
        pause = {",": 0.12, ".": 0.28, "?": 0.32, "!": 0.28, "…": 0.45}[punct] * float(os.environ.get("PAUSE", "1"))
        chunks += [a, np.zeros(int(pause * SR), dtype=np.float32)]
        t += dur + pause
    audio = np.concatenate(chunks[:-1])
    return audio, word_times, " | ".join(allps)


def caption_fix(words):
    """capfix.json (optional, next to script.json) turns spoken words into on-screen text,
    e.g. {"Sixty six": "66", "twenty nineteen": "2019", "ten": "10"}."""
    if not os.path.exists("capfix.json"): return words
    fixes = [(k.split(), v) for k, v in json.load(open("capfix.json")).items()]
    fixes.sort(key=lambda kv: -len(kv[0]))
    strip = lambda w: re.sub(r"[,.?!…]+$", "", w)
    out, i = [], 0
    while i < len(words):
        for keys, val in fixes:
            seg = words[i:i + len(keys)]
            if len(seg) == len(keys) and [strip(w[0]) for w in seg] == keys:
                tail = seg[-1][0][len(strip(seg[-1][0])):]
                out.append([val + tail, seg[0][1], seg[-1][2]]); i += len(keys); break
        else:
            out.append(words[i]); i += 1
    return out


if __name__ == "__main__":
    lines = json.load(open("script.json"))
    meta = []
    for ln in lines:
        audio, wt, ps = synth(ln["text"])
        pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
        with wave.open(f"vo_{ln['id']}.wav", "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
        wt = caption_fix(wt)
        meta.append({"id": ln["id"], "text": ln["text"], "dur": len(audio) / SR, "words": wt})
        print(ln["id"], round(len(audio) / SR, 2), ps[:70])
    json.dump(meta, open("vo_meta.json", "w"), indent=1)
    print("total", round(sum(m["dur"] for m in meta), 1))
