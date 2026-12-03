"""JOUR 2 « Le Parrain » — voix Piper (Tom / Pierre), bruitages CC0 (free-sfx-library), sous-titres colorés.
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
IMG = ROOT / "assets/jour2"; LIB = Path("/home/claude/sfxlib/sounds"); SFXD = ROOT / "assets/sfx"
TOM = "/home/claude/tts_models/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx"; UPMC = "/home/claude/tts_models/vits-piper-fr_FR-upmc-medium/fr_FR-upmc-medium.onnx"
V = {"N": dict(model=TOM, sid=None, pitch=1.0, ls=0.98, col=(255, 255, 255)),
     "L": dict(model=UPMC, sid=1, pitch=1.05, ls=0.95, col=(255, 214, 10)),
     "P": dict(model=TOM, sid=None, pitch=0.82, ls=1.12, col=(255, 110, 70)),
     "T": dict(model=TOM, sid=None, pitch=1.14, ls=0.95, col=(120, 220, 255))}
SFXF = {"whoosh": "sfx-kit/whooshes/whoosh-fast-medium.wav", "swish": "sfx-kit/whooshes/whoosh-medium-soft.wav", "roar": "plinkfx/creature/roar-1.wav", "thud": "plinkfx/world/thud-1.wav",
        "impact": "sfx-kit/impacts/impact-medium-firm.wav", "step": "plinkfx/footstep/step-gravel-1.wav", "step2": "plinkfx/footstep/step-gravel-2.wav", "rock": "plinkfx/world/rock-crumble-1.wav",
        "fire": "plinkfx/world/fire-crackle-1.wav", "ding": "sfx-kit/tones/tone-ding-low.wav", "record": "soundkit/sfx/record-rewind-whoosh.wav", "gun": "plinkfx/shoot/gunshot-1.wav",
        "pop": "sfx-kit/pops/pop-large-out.wav", "sparkle": "sfx-kit/shimmers/shimmer-short-sparkle.wav", "rain": "plinkfx/nature/rain-burst-1.wav", "thunder": "sfx-kit/cinematic-hits/cinematic-thunder-big.wav", "slam": "sfx-kit/cinematic-hits/cinematic-slam-big.wav", "clock": "sfx-kit/time/time-clock.wav", "beep": "plinkfx/alert/beep-1.wav", "scratch": "soundkit/sfx/vinyl-scratch.wav", "riser": "soundkit/sfx/glassy-tension-riser.wav"}
# scène: (image, lignes[(voix,texte)], zoom0, zoom1, pan, sfx[(ancre('S' ou n° de ligne), dt, nom, vol)])
SCENES = [
 (10, [("P", "Un million a disparu. Dix secondes.")], 1.0, 1.12, (0.5, 0.5), [("S", 0, "slam", .9), (0, 0.9, "impact", .6)]),
 (11, [("L", "Attends... pourquoi je porte un costume ?")], 1.0, 1.12, (0.5, 0.5), [("S", 0, "swish", .4)]),
 (1, [("N", "Jour 2. Léo s'est réveillé à la table du Parrain.")], 1.1, 1.1, (0.95, 0.05), [("S", 0, "whoosh", .5), ("S", 0.5, "clock", .15)]),
 (4, [("L", "Il y a le wifi ici ?"), ("P", "Quoi... wifi ?")], 1.0, 1.12, (0, 0), [("S", 0, "swish", .4), (1, 0.3, "scratch", .8)]),
 (3, [("N", "Vinnie, le comptable. Il transpire... mais ses chaussures sont sèches.")], 1.9, 1.5, (0.5, 0.5), [("S", 0, "whoosh", .4), (0, 1.5, "ding", .35)]),
 (0, [("N", "Sal, le cousin. Manteau trempé. Arrivé à vingt-et-une heures, devant tout le monde.")], 1.9, 1.5, (0.5, 0.5), [("S", 0, "whoosh", .4), ("S", 0.3, "rain", .5)]),
 (2, [("N", "Tony, le serveur. Chaussures mouillées. Il jure n'avoir jamais quitté la cuisine.")], 1.9, 1.5, (0.42, 0.42), [("S", 0, "whoosh", .4), (0, 2.0, "pop", .4)]),
 (6, [("N", "Au fond de la ruelle, sous la pluie : le sac. Vide.")], 1.7, 1.2, (0.7, 0.7), [("S", 0, "rain", .8), ("S", 1.2, "rain", .8), ("S", 2.4, "rain", .8), (0, 1.8, "thunder", .6)]),
 (7, [("N", "Qui a menti ? Écris le nom du voleur en commentaire !"), ("N", "Trois... deux... un.")], 1.7, 1.4, (0.55, 0.55), [("S", 0, "swish", .4), (1, 0.0, "beep", .8), (1, 0.62, "beep", .8), (1, 1.24, "beep", 1.0), (0, 0.0, "riser", .35)]),
 (8, [("L", "C'est toi, Tony !")], 1.9, 1.5, (0.28, 0.28), [("S", 0, "impact", .8), ("S", 0, "whoosh", .5)]),
 (12, [("T", "C'était pour le wifi, patron !"), ("P", "Le wifi, ENCORE ?!")], 1.0, 1.15, (0.5, 0.5), [("S", 0, "whoosh", .4), (1, 0.0, "slam", .8), (1, 0.1, "roar", .35)]),
 (5, [("N", "Demain, Léo se réveille dans")], 1.7, 1.35, (0.55, 0.55), [("S", 0, "swish", .4), ("S", 0.5, "thunder", .25)]),
]
GAP = 0.04; TAIL = 0.14; XF = 0.20
_imgs = {}


def load(i):
    if i not in _imgs: _imgs[i] = Image.open(IMG / f"i{i}.jpg").convert("RGB")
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
    im = load(i); w, h = im.size; u = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * u
    vh = min(h, w * H / W) / z; vw = vh * W / H
    fx = pan[0] + (pan[1] - pan[0]) * u
    cx = fx * w; cy = 0.45 * h
    x0 = min(max(cx - vw / 2, 0), w - vw); y0 = min(max(cy - vh / 2, 0), h - vh)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + vw, y0 + vh))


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
    for (a, si, li, d) in lines:
        if si == 8 and li == 1 and a <= t < a + d + 0.1:
            k = min(2, int((t - a) / (d / 3))); f = ImageFont.truetype(ANTON, 520 - 40 * (((t - a) / (d / 3)) % 1)); dd = ImageDraw.Draw(im)
            dd.text((W / 2, 760), str(3 - k), font=f, fill=(255, 214, 10), anchor="mm", stroke_width=18, stroke_fill=(20, 12, 8))
    return im


IDS = {(0,0):"01",(1,0):"02",(2,0):"03",(3,0):"04",(3,1):"04b",(4,0):"05",(5,0):"06",(6,0):"07",(7,0):"08",(8,0):"09",(8,1):"10",(9,0):"11",(10,0):"13",(10,1):"14",(11,0):"15"}
AUD = Path("/home/claude/aud")


def tts():
    from piper import PiperVoice, SynthesisConfig
    vs = {}; durs = {}
    for si, s in enumerate(SCENES):
        for li, (sp, txt) in enumerate(s[1]):
            ext = AUD / (IDS[(si, li)] + ".wav")
            if ext.exists():
                af = f"atempo=1.18,aresample={SR},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-18:TP=-2:LRA=7"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ext), "-af", af, "-ac", "1", "-ar", str(SR), f"/tmp/pa_{si}_{li}.wav"], check=True)
                with wave.open(f"/tmp/pa_{si}_{li}.wav") as w: durs[(si, li)] = w.getnframes() / w.getframerate()
                print("voix Ben", IDS[(si, li)]); continue
            v = V[sp]
            if v["model"] not in vs: vs[v["model"]] = PiperVoice.load(v["model"])
            raw = f"/tmp/pa_raw_{si}_{li}.wav"
            with wave.open(raw, "wb") as w: vs[v["model"]].synthesize_wav(txt, w, syn_config=SynthesisConfig(speaker_id=v["sid"], length_scale=v["ls"] * 0.85))
            with wave.open(raw) as w: sr0 = w.getframerate()
            p = v["pitch"]; af = f"asetrate={int(sr0 * p)},aresample={SR},atempo={1 / p:.4f}," if abs(p - 1) > .01 else f"aresample={SR},"
            af += "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ac", "1", f"/tmp/pa_{si}_{li}.wav"], check=True)
            with wave.open(f"/tmp/pa_{si}_{li}.wav") as w: durs[(si, li)] = w.getnframes() / w.getframerate()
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
        with wave.open(f"/tmp/pa_{si}_{li}.wav") as w: x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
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
