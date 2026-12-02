"""JOUR 1 « Réveil dans la préhistoire » — images IA fournies, Ken Burns + voix FR continue + sous-titres + bruitages. Sans musique.
python src/jour_ep.py out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
W, H, FPS = 1080, 1920, 30
IMG = Path(__file__).parent.parent / "assets/jour1"
# (image, [lignes], zoom0, zoom1, pan(dx,dy en fraction), sfx relatifs [(dt,nom,vol)])
SCENES = [
 (1, ["Ce matin, Léo se réveille... mais quelque chose cloche.", "Il porte une peau de bête, et il est dans une grotte !"], 1.0, 1.14, (0, -0.2), [(0, "whoosh", .5), (3.4, "oops", .6)]),
 (2, ["Un chasseur le regarde, lance en main.", "Léo ne comprend rien du tout."], 1.12, 1.0, (0.3, 0), [(0, "whoosh", .5), (0.4, "thud", .7)]),
 (3, ["Dehors, c'est pire : un mammouth géant !"], 1.0, 1.18, (0.3, 0.1), [(0, "whoosh", .5), (1.2, "thud", .9), (1.7, "thud", .9)]),
 (4, ["Léo court de toutes ses forces,", "mais le mammouth est juste derrière lui !"], 1.15, 1.0, (-0.2, 0), [(0, "whoosh", .6)] + [(0.3 + k * 0.28, "step", .5) for k in range(12)]),
 (5, ["Pour survivre, il doit faire du feu,", "avec deux simples pierres."], 1.0, 1.15, (0, 0.2), [(0, "whoosh", .5)] + [(2.0 + k * 0.45, "tick", .6) for k in range(5)]),
 (6, ["Ça marche ! Il a semé le mammouth, allumé le feu,", "et le groupe l'adopte."], 1.12, 1.0, (0, -0.1), [(0, "whoosh", .5), (0.4, "sparkle", .8), (2.4, "ding", .7)]),
 (0, ["Demain, Léo se réveillera ailleurs.", "Abonne-toi pour le suivre !"], 1.0, 1.08, (0, 0), [(0, "whoosh", .5), (3.2, "pop", .8)]),
]
GAP = 0.10; TAIL = 0.40; XF = 0.30
_imgs = {}


def load(i):
    if i not in _imgs: _imgs[i] = Image.open(IMG / f"s{i}.jpg").convert("RGB")
    return _imgs[i]


def plan(durs):
    """durs: dict (scene,line)->secondes ; retourne scenes [(t0,t1)], lignes [(t,scene,idx)], total"""
    cur = 0.25; sc = []; lines = []
    for si, s in enumerate(SCENES):
        t0 = 0.0 if si == 0 else cur - 0.1
        for li in range(len(s[1])):
            lines.append((cur, si, li, durs[(si, li)])); cur += durs[(si, li)] + GAP
        cur += TAIL - GAP; sc.append([t0, cur])
    for k in range(len(sc) - 1): sc[k][1] = sc[k + 1][0] + XF
    return sc, lines, cur + 0.3


def kb(i, z0, z1, pan, u):
    im = load(i); w, h = im.size; z = z0 + (z1 - z0) * u; vw = w / z; vh = vw / (W / H)
    cx = w / 2 + pan[0] * (w - vw) * (u - 0.5) * 2 * 0.5; cy = h / 2 + pan[1] * (h - vh) * (u - 0.5) * 2 * 0.5
    x0 = min(max(cx - vw / 2, 0), w - vw); y0 = min(max(cy - vh / 2, 0), h - vh)
    return im.crop((int(x0), int(y0), int(x0 + vw), int(y0 + vh))).resize((W, H), Image.LANCZOS)


def caption(im, text, a):
    if a <= 0.02: return im
    d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, 76)
    words = text.split(); lines = []; cur = ""
    for wd in words:
        if d.textlength((cur + " " + wd).strip(), font=f) > 940: lines.append(cur); cur = wd
        else: cur = (cur + " " + wd).strip()
    lines.append(cur); y = 1640 - (len(lines) - 1) * 46
    for l in lines:
        d.text((W / 2, y), l, font=f, fill=(255, 255, 255), anchor="mm", stroke_width=12, stroke_fill=(20, 12, 8)); y += 92
    return im


def cta(im, t0, t):
    if t < t0: return im
    k = 1 + 0.04 * math.sin((t - t0) * 8); d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, int(90 * k))
    d.rounded_rectangle([W / 2 - 330 * k, 1250 - 70 * k, W / 2 + 330 * k, 1250 + 70 * k], 70, fill=(230, 40, 50), outline=(255, 255, 255), width=8); d.text((W / 2, 1250), "ABONNE-TOI", font=f, fill=(255, 255, 255), anchor="mm")
    f2 = ImageFont.truetype(ANTON, 150); d.text((W / 2, 300), "JOUR 2 ?", font=f2, fill=(255, 214, 10), anchor="mm", stroke_width=14, stroke_fill=(20, 12, 8))
    return im


PLAN = None


def frame(t):
    sc, lines, total = PLAN
    def sf(si):
        s = SCENES[si]; t0, t1 = sc[si]; u = (t - t0) / max(0.01, (t1 - t0)); return kb(s[0], s[2], s[3], s[4], min(1, max(0, u)))
    cur = next((i for i, (a, b) in enumerate(sc) if a <= t < b - (XF if i < len(sc) - 1 else 0)), None)
    if cur is None: cur = len(sc) - 1
    im = sf(cur)
    if cur + 1 < len(sc) and t >= sc[cur + 1][0]: im = Image.blend(im, sf(cur + 1), min(1, (t - sc[cur + 1][0]) / XF))
    for (a, si, li, d) in lines:
        if a - 0.05 <= t < a + d + 0.05: im = caption(im, SCENES[si][1][li], 1)
    if cur == len(SCENES) - 1: im = cta(im, sc[-1][0] + 0.6, t)
    return im


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin"); durs = {}
    for si, s in enumerate(SCENES):
        for li, txt in enumerate(s[1]):
            a, sr = k.create(txt, voice="ff_siwis", speed=1.02, lang="fr-fr"); sf.write(f"/tmp/jr_raw_{si}_{li}.wav", a, sr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/jr_raw_{si}_{li}.wav", "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "24000", "-ac", "1", f"/tmp/jr_{si}_{li}.wav"], check=True)
            with wave.open(f"/tmp/jr_{si}_{li}.wav") as w: durs[(si, li)] = w.getnframes() / w.getframerate()
    return durs


def audio(out, durs):
    sc, lines, total = PLAN; a = np.zeros(int(total * sfx.SR) + 10, dtype=np.float64)
    ev = []
    for si, s in enumerate(SCENES):
        for (dt, nm, vol) in s[5]: ev.append((sc[si][0] + dt + (0.1 if si else 0.2), nm, vol))
    a = sfx.mix([e for e in ev if e[0] < total], total)[: int(total * sfx.SR)] * 0.35
    for (t, si, li, d) in lines:
        with wave.open(f"/tmp/jr_{si}_{li}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.7
        j = int(t * sfx.SR); a[j:j + len(x)] += x[: len(a) - j]
    sfx.write_wav(out, (a / max(1e-6, np.abs(a).max()) * 0.9).astype(np.float32))


def _render(args):
    global PLAN
    PLAN, a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.jpg", quality=93)


def main():
    global PLAN
    durs = tts(); PLAN = plan(durs); sc, lines, total = PLAN
    print("durée", round(total, 1), [(round(a, 1), round(b, 1)) for a, b in sc])
    out = Path(sys.argv[1]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True); nf = int(total * FPS)
    if "--still" in sys.argv:
        k = sys.argv.index("--still"); frame(float(sys.argv[k + 1])).save(sys.argv[k + 2]); return
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(PLAN, a, min(nf, a + 60), od) for a in range(0, nf, 60)]))
    wav = od / "audio.wav"; audio(wav, durs)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.jpg"), "-i", str(wav), "-af", "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__": main()
