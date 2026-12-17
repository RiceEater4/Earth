"""Render a short test clip of one scene (picture + that slice of the soundtrack).
Run inside a video folder after tts.py (and sound.py for audio):
    SCENES=scenes.py python3 ../../engine/clip.py <scene_id> [start_in_scene=0] [seconds=3] [out=clip_<id>.mp4]
"""
import os, subprocess, sys
sys.argv, args = sys.argv[:1], sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
sid = args[0]; a = float(args[1]) if len(args) > 1 else 0.0; dur = float(args[2]) if len(args) > 2 else 3.0
out = args[3] if len(args) > 3 else f"clip_{sid}.mp4"
t0 = R.scene(sid)["start"] + a if hasattr(R, "scene") else next(s for s in R.timeline if s["id"] == sid)["start"] + a
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(R.FPS), "-i", "-"]
if os.path.exists("mix.wav"): cmd += ["-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", "mix.wav", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-shortest", "-movflags", "+faststart", out]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(int(dur * R.FPS)): ff.stdin.write(R.render_frame(t0 + f / R.FPS).tobytes())
ff.stdin.close(); ff.wait(); print("clip ->", out)
