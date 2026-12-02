"""JOUR 1 v2 « Réveil dans la préhistoire » — voix Piper (Tom / Pierre), bruitages CC0 (free-sfx-library), sous-titres colorés.
python src/jour2_ep.py out.mp4"""
import math, subprocess, sys, wave, shutil, glob
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import soundfile as sf
ROOT = Path(__file__).parent.parent
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
W, H, FPS, SR = 1080, 1920, 30, 24000
IMG = ROOT / "assets/jour1"; LIB = Path("/home/claude/sfxlib/sounds"); SFXD = ROOT / "assets/sfx"
V = {"N": dict(model="/home/claude/tts_models/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx", sid=None, pitch=1.0, ls=1.0, col=(255, 255, 255)),
     "L": dict(model="/home/claude/tts_models/vits-piper-fr_FR-upmc-medium/fr_FR-upmc-medium.onnx", sid=1, pitch=1.10, ls=0.95, col=(255, 214, 10)),
     "C": dict(model="/home/claude/tts_models/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx", sid=None, pitch=0.80, ls=1.15, col=(255, 140, 70))}
SFXF = {"whoosh": "sfx-kit/whooshes/whoosh-fast-medium.wav", "swish": "sfx-kit/whooshes/whoosh-medium-soft.wav", "roar": "plinkfx/creature/roar-1.wav", "thud": "plinkfx/world/thud-1.wav",
        "impact": "sfx-kit/impacts/impact-medium-firm.wav", "step": "plinkfx/footstep/step-gravel-1.wav", "step2": "plinkfx/footstep/step-gravel-2.wav", "rock": "plinkfx/world/rock-crumble-1.wav",
        "fire": "plinkfx/world/fire-crackle-1.wav", "ding": "sfx-kit/tones/tone-ding-low.wav", "record": "soundkit/sfx/record-rewind-whoosh.wav", "gun": "plinkfx/shoot/gunshot-1.wav",
        "pop": "sfx-kit/pops/pop-large-out.wav", "sparkle": "sfx-kit/shimmers/shimmer-short-sparkle.wav"}
# scène: (image, lignes[(voix,texte)], zoom0, zoom1, pan, sfx[(ancre('S' ou n° de ligne), dt, nom, vol)])
SCENES = [
 (3, [("N", "Ce matin, Léo se réveille. Devant lui : un mammouth.")], 1.0, 1.22, (0.3, 0.1), [("S", 0, "whoosh", .5), (0, 1.9, "roar", .9), (0, 2.6, "thud", .8)]),
 (1, [("L", "Attends... il y avait un mammouth dans ma chambre ?")], 1.0, 1.14, (0, -0.2), [("S", 0, "swish", .4)]),
 (2, [("C", "Toi. Pas de lance. Toi mourir."), ("L", "Il y a le wifi ici ?"), ("C", "Quoi... wifi ?")], 1.12, 1.0, (0.3, 0), [("S", 0, "whoosh", .4), (0, 0.1, "impact", .6), (2, 0.2, "record", .7)]),
 (4, [("N", "Le mammouth n'a pas aimé la question."), ("L", "Je suis végétarien, moi !")], 1.15, 1.0, (-0.2, 0), [("S", 0, "whoosh", .5), (0, 0.3, "roar", .6)] + [(1, 0.05 + k * 0.27, "step" if k % 2 else "step2", .6) for k in range(8)]),
 (5, [("L", "Dans les films, ça prend une seconde..."), ("N", "Trois heures plus tard.")], 1.0, 1.15, (0, 0.2), [("S", 0, "whoosh", .4)] + [(0, 1.7 + k * 0.4, "rock", .7) for k in range(4)] + [(1, 0.0, "ding", .5)]),
 (6, [("C", "Bon feu. Toi rester avec nous."), ("L", "Super... et le wifi ?"), ("C", "Quoi... wifi ?")], 1.12, 1.0, (0, -0.1), [("S", 0, "whoosh", .4), ("S", 0.1, "fire", .35), (0, 0.3, "sparkle", .4), (2, 0.2, "record", .7)]),
 (0, [("N", "Demain, Léo ouvre les yeux, et entend..."), ("N", "Un coup de feu !"), ("N", "Abonne-toi pour la suite !")], 1.0, 1.08, (0, 0), [("S", 0, "whoosh", .4), (1, -0.05, "gun", .8), (2, 0.0, "pop", .6)]),
]
GAP = 0.08; TAIL = 0.28; XF = 0.20
_imgs = {}


def load(i):
    if i not in _imgs: _imgs[i] = Image.open(IMG / f"s{i}.jpg").convert("RGB")
    return _imgs[i]


def plan(durs):
    cur = 0.2; sc = []; lines = []
    for si, s in enumerate(SCENES):
        t0 = 0.0 if si == 0 else cur - 0.1
        for li in range(len(s[1])):
            lines.append((cur, si, li, durs[(si, li)])); cur += durs[(si, li)] + GAP
        cur += TAIL - GAP; sc.append([t0, cur])
    for k in range(len(sc) - 1): sc[k][1] = sc[k + 1][0] + XF
    return sc, lines, cur + 0.3


def kb(i, z0, z1, pan, u):
    im = load(i); w, h = im.size; u = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * u; vw = w / z; vh = vw / (W / H)
    cx = w / 2 + pan[0] * (w - vw) * (u - 0.5); cy = h / 2 + pan[1] * (h - vh) * (u - 0.5)
    x0 = min(max(cx - vw / 2, 0), w - vw); y0 = min(max(cy - vh / 2, 0), h - vh)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + vw, y0 + vh))


def caption(im, text, col):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, 78); words = text.split(); lines = []; cur = ""
    for wd in words:
        if d.textlength((cur + " " + wd).strip(), font=f) > 940: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur); y = 1640 - (len(lines) - 1) * 46
    for l in lines:
        d.text((W / 2, y), l, font=f, fill=col, anchor="mm", stroke_width=12, stroke_fill=(20, 12, 8)); y += 92
    return im


def cta(im, t0, t):
    if t < t0: return im
    k = 1 + 0.04 * math.sin((t - t0) * 8); d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, int(90 * k))
    d.rounded_rectangle([W / 2 - 330 * k, 1250 - 70 * k, W / 2 + 330 * k, 1250 + 70 * k], 70, fill=(230, 40, 50), outline=(255, 255, 255), width=8); d.text((W / 2, 1250), "ABONNE-TOI", font=f, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 300), "JOUR 2 ?", font=ImageFont.truetype(ANTON, 150), fill=(255, 214, 10), anchor="mm", stroke_width=14, stroke_fill=(20, 12, 8))
    return im


PLAN = None


def frame(t):
    sc, lines, total = PLAN
    def sf(si):
        s = SCENES[si]; t0, t1 = sc[si]; u = (t - t0) / max(0.01, (t1 - t0)); return kb(s[0], s[2], s[3], s[4], min(1, max(0, u)))
    cur = next((i for i, (a, b) in enumerate(sc) if a <= t < b - (XF if i < len(sc) - 1 else 0)), len(sc) - 1)
    im = sf(cur)
    if cur + 1 < len(sc) and t >= sc[cur + 1][0]: im = Image.blend(im, sf(cur + 1), min(1, (t - sc[cur + 1][0]) / XF))
    for (a, si, li, d) in lines:
        if a - 0.05 <= t < a + d + 0.04: im = caption(im, SCENES[si][1][li][1], V[SCENES[si][1][li][0]]["col"])
    if cur == len(SCENES) - 1 and t > lines[-1][0] - 0.1: im = cta(im, lines[-1][0], t)
    return im


def tts():
    from piper import PiperVoice, SynthesisConfig
    vs = {}; durs = {}
    for si, s in enumerate(SCENES):
        for li, (sp, txt) in enumerate(s[1]):
            v = V[sp]
            if v["model"] not in vs: vs[v["model"]] = PiperVoice.load(v["model"])
            raw = f"/tmp/j2_raw_{si}_{li}.wav"
            with wave.open(raw, "wb") as w: vs[v["model"]].synthesize_wav(txt, w, syn_config=SynthesisConfig(speaker_id=v["sid"], length_scale=v["ls"]))
            with wave.open(raw) as w: sr0 = w.getframerate()
            p = v["pitch"]; af = f"asetrate={int(sr0 * p)},aresample={SR},atempo={1 / p:.4f}," if abs(p - 1) > .01 else f"aresample={SR},"
            af += "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ac", "1", f"/tmp/j2_{si}_{li}.wav"], check=True)
            with wave.open(f"/tmp/j2_{si}_{li}.wav") as w: durs[(si, li)] = w.getnframes() / w.getframerate()
    return durs


def lsfx(name, maxdur=2.5):
    SFXD.mkdir(parents=True, exist_ok=True); src = LIB / SFXF[name]; dst = SFXD / (name + ".wav")
    if not dst.exists(): shutil.copy(src, dst)
    x, sr = sf.read(str(dst)); x = x.mean(1) if x.ndim > 1 else x
    x = x[: int(maxdur * sr)]; x = np.interp(np.arange(int(len(x) * SR / sr)) / (SR / sr), np.arange(len(x)), x)
    n = int(0.05 * SR); x[-n:] *= np.linspace(1, 0, n); return x / max(1e-6, np.abs(x).max()) * 0.8


def audio(out):
    sc, lines, total = PLAN; a = np.zeros(int(total * SR) + SR)
    ls = {(si, li): t for (t, si, li, d) in lines}
    for si, s in enumerate(SCENES):
        for (anc, dt, nm, vol) in s[5]:
            base = sc[si][0] + (0.1 if si else 0.2) if anc == "S" else ls[(si, anc)]
            t = max(0, base + dt); x = lsfx(nm, 4.0 if nm in ("fire", "roar") else 2.0) * vol * 0.55; j = int(t * SR); a[j:j + len(x)] += x[: len(a) - j]
    for (t, si, li, d) in lines:
        with wave.open(f"/tmp/j2_{si}_{li}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        j = int(t * SR); a[j:j + len(x)] += x[: len(a) - j] * 1.9
    a = a[: int(total * SR)]; sf.write(out, (a / max(1e-6, np.abs(a).max()) * 0.9).astype(np.float32), SR)


def _render(args):
    global PLAN
    PLAN, a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.jpg", quality=93)


def main():
    global PLAN
    durs = tts(); PLAN = plan(durs); sc, lines, total = PLAN
    print("durée", round(total, 1), [round(d, 1) for d in durs.values()])
    out = Path(sys.argv[1]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True); nf = int(total * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(PLAN, a, min(nf, a + 60), od) for a in range(0, nf, 60)]))
    wav = od / "audio.wav"; audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.jpg"), "-i", str(wav), "-af", "highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__": main()
