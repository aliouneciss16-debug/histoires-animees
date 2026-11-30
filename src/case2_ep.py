"""CASE #2 « Murder at Blackwood Manor » — voix + bruitages (visuel : src3d/page2.html rendu par run2.js)."""
import subprocess, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import sfx
TOTAL = 62.0
VOICES = [(0.3, "Blackwood Manor. Lord Blackwood is dead. Five suspects. One killer.", 1.0),
          (6.8, "The butler says he was in the kitchen.", 1.05), (9.9, "Lady Violet says she was in the garden.", 1.05), (13.2, "Max, the son, says he was asleep upstairs.", 1.05),
          (16.5, "Marco, the chef, says he was cooking.", 1.05), (18.95, "And Daisy, the maid, was washing dishes.", 1.05),
          (22.0, "Clue one. Muddy footprints, coming from the garden.", 1.0), (26.4, "Clue two. A gold cuff button, torn from a sleeve.", 1.0),
          (31.4, "Clue three. Wine on the butler's glove.", 1.0), (34.4, "But he served the wine at nine. That proves nothing.", 1.0),
          (38.3, "Now look closely at their shoes.", 1.0), (41.7, "And at their sleeves.", 1.0),
          (45.2, "Who is the killer? Comment your answer now!", 1.0),
          (51.4, "It was Max! Muddy shoes from the garden, and a missing cuff button. His alibi was a lie.", 1.05), (58.2, "Case three tomorrow. Follow!", 1.05)]
SFX = [(0.4, "thud", .8), (4.2, "creak", .7), (6.7, "pop", .5), (9.8, "pop", .5), (13.1, "pop", .5), (16.4, "pop", .5), (19.1, "pop", .5), (21.3, "whoosh", .6), (26.3, "whoosh", .6), (27.6, "ding", .7), (31.3, "whoosh", .6),
       (38.2, "whoosh", .6), (41.6, "whoosh", .6), (45.1, "ding", .6), (51.3, "ding", 1.0), (51.4, "sparkle", .8), (58.2, "pop", .6)]
for k in range(6): SFX.append((22.0 + k * .35, "step", .35))
for k in range(5): SFX.append((47.2 + k * .8, "tick", .9))
def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (t, s, sp) in enumerate(VOICES):
        a, sr = k.create(s, voice="bm_george", speed=sp, lang="en-gb"); sf.write(f"/tmp/c2_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/c2_raw{i}.wav", "-ar", "24000", "-ac", "1", f"/tmp/c2_{i}.wav"], check=True)
        print(i, "from", t, "to", round(t + len(a) / sr, 2))
def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.4
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/c2_{i}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.6
        j = int(v[0] * sfx.SR); a[j:j + len(x)] += x[: len(a) - j]
    sfx.write_wav(out, (a / max(1e-6, np.abs(a).max()) * 0.9).astype(np.float32))
if __name__ == "__main__":
    tts() if "--tts" in sys.argv else audio(sys.argv[1])
