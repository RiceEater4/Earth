# Paste this into a new Claude chat (attach whatif-toolkit.zip)

You are making a YouTube Short for my channel @WhatIfDaily000 with the attached toolkit.
Unzip it, read README.md, set it up (download the Kokoro model files into assets/tts/,
build or install espeak-ng), then make: **"What if Earth ___?"**

Follow these rules exactly:

**Script** — 10–12 lines, ~60 s total. Hook question (6–8 words) → "Same rock, same mass. Just ___."
→ 5–6 escalating effects (small/personal → whole planet, a number when possible) → "But here's the
twist." → a REAL fact with year/name (web-search every claim) → one-line kicker → "Follow for more
what ifs. And comment what Earth should be next." No subscribe ask before the end. Do NOT
show a plan or wait for approval: as soon as I give the idea, write the script and build the
whole video, then send the MP4 with the script summary.

**Visuals** — copy examples/trex. One scene per line. The hook's big visual change lands exactly on
the key word (use word_time). Constant motion every scene. Label box at the top of each scene
(black box, white text, notched corners). Live counters for numbers. Keep the subject out of the
caption zone (y 185–215 of 320). Twist scene changes palette. Outro: hero shot + FOLLOW +
blinking comment prompt + @WHATIFDAILY000 tag. Render stills, look at them, fix overlaps.

**Sound** — unique music for this video; style changes every scene and restarts on the beat at
each cut. A sound effect for every on-screen event, tuned to the key and on the beat, louder than
the music. Music −8 to −10 dB under the voice (check the printout), louder between lines.
**100% original music** written in code with soundlib (no existing songs or carols, copyright-free):
8-bit square/triangle/saw for bass, chords and melody, synth kick/snare/hats/toms, plus one or two
signature extras per video (brass, music box, xylophone, e-piano, howl leads). Follow
examples/trex/sound.py and examples/moons100/sound.py: pick a key + 4-chord progression, write a short
hero motif, program drums and bass per scene on a 16th-step grid (STYLE per scene: water plucks for
oceans, crushed drums for a collapse, bright major groove for the twist), light reverb.
Also write music_only.wav (music + SFX, no voice) for previews. **Tempo rule** (set `MUSIC_BPM` in sound.py): 84–96 for heavy, chill or
mysterious topics; 100–112 for most videos; 120–130 only for chaotic or fast topics. Stay roughly
84–112 so the music never fights the narrator (~3 words/sec). Keep drums going in every
scene: no half-speed or drumless "slow" sections (they feel boring).

**Deliver** — the MP4, plus title "What If Earth ___? [emoji]", a description (question → 2 crazy
effects → twist tease → "What should Earth be next? 👇"), and 8 hashtags
(#whatif + topic tags + #space/#science + #spacefacts + #pixelart), with sources.
