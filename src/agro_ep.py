"""MINI AGRONOME #2 « test de germination » et #3 « hybride F1/F2 » — FR, voix off + bruitages, sans musique.
python src/agro_ep.py germ|hybrid --tts | --still t out.png | out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, lerp, W, H, FPS, SS
from seed_ep import bg, txt, pop, ease, motes, leaf, lerpc, seed, ANTON, OLC, YEL, WH
EP = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("germ", "hybrid") else "germ"
GREEN = (80, 220, 110); RED = (240, 70, 70)
V = "ff_siwis"
if EP == "germ":
    TOTAL = 29.5
    VOICES = [(0.3, "Tes semences sont-elles bonnes ? Teste-les gratuitement.", 1.0), (4.8, "Prends dix graines, et du papier humide.", 1.0),
              (9.8, "Garde-les au chaud, à l'ombre, et toujours humides.", 1.0), (14.6, "Après quelques jours, compte celles qui ont germé.", 1.0),
              (19.6, "Huit sur dix ou plus ? Bonne semence.", 1.0), (23.2, "Moins de huit ? Change de lot.", 1.0), (26.4, "Abonne-toi pour d'autres astuces.", 1.0)]
    SFX = [(0.2, "pop", .7), (4.6, "whoosh", .6), (9.6, "whoosh", .6), (14.5, "ding", .6), (19.5, "ding", 1.0), (19.6, "sparkle", .8), (23.1, "oops", .8), (26.5, "pop", .7)]
    for i in range(10): SFX.append((5.0 + i * 0.25, "pop", .45))
    for k in range(8): SFX.append((10.4 + k * 0.5, "tick", .3))
else:
    TOTAL = 30.5
    VOICES = [(0.3, "Pourquoi ne faut-il pas replanter les graines d'un hybride ?", 1.0), (5.4, "Les plants hybrides de première génération sont tous pareils, vigoureux et productifs.", 1.0),
              (12.6, "Mais leurs graines mélangent les caractères des deux parents.", 1.0), (17.6, "Résultat : des plants irréguliers, et un rendement en baisse.", 1.0),
              (23.6, "Avec un hybride, on rachète des semences à chaque saison.", 1.0), (27.6, "Abonne-toi pour d'autres astuces.", 1.0)]
    SFX = [(0.2, "pop", .7), (5.2, "whoosh", .6), (5.5, "pop", .6), (12.4, "whoosh", .6), (17.4, "whoosh", .6), (18.0, "oops", .7), (23.4, "ding", .8), (27.7, "pop", .7)]


def plant(c, x, base, h, t, fruit=True, col=(96, 170, 70), sway=0.0):
    top = (x + sway * 10, base - h)
    c.line([(x, base), top], 18, col)
    for k in range(1, 5):
        y = base - h * k / 5.0
        for sd in (-1, 1): leaf(c, x + sway * 10 * k / 5, y, math.radians(-90 + sd * 62), h * 0.30, h * 0.06, (60 + 10 * k, 170, 80), 0.3)
    if fruit:
        for sd in (-1, 1): c.ell(x + sd * 46, base - h * 0.62, 30, 36, (226, 60, 40), ol=5)
        c.ell(top[0], top[1] - 10, 30, 36, (226, 60, 40), ol=5)


def finish(c, over):
    im = c.im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for o in over:
        if o[0] == "big":
            _, s, x, y, size, sc, fill = o
            if sc > 0.02: txt(d, s, x, y, size, fill, 12, sc)
        elif o[0] == "btn":
            _, x, y, k = o; d.rounded_rectangle([x - 330 * k, y - 70 * k, x + 330 * k, y + 70 * k], 70, fill=(230, 40, 50), outline=WH, width=8); txt(d, "ABONNE-TOI", x, y, 90, WH, 6, k)
        elif o[0] == "check":
            _, x, y, k = o; d.line([(x - 60 * k, y), (x - 20 * k, y + 50 * k), (x + 70 * k, y - 60 * k)], fill=GREEN, width=int(26 * k), joint="curve")
    a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    a = a * (1 - 0.18 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def big(over, s, x, y, size, sc=1.0, fill=WH): over.append(("big", s, x, y, size, sc, fill))


SEEDPOS = [(540 + (i % 5 - 2) * 130, 1050 + (i // 5) * 120) for i in range(10)]
GOOD = [0, 1, 2, 4, 5, 6, 8, 9]   # 8 graines germent


def plate(c, wet=True):
    c.ell(540, 1130, 430, 190, (235, 235, 240), ol=8); c.ell(540, 1120, 370, 150, (200, 220, 235) if wet else (245, 240, 225), ol=0)


def frame_germ(t):
    c = Cv(); over = []
    if t < 4.6:
        bg(c, (20, 70, 50), (10, 40, 40)); motes(c, t, (180, 255, 200))
        for i in range(10):
            x = 190 + (i % 5) * 175; y = 1000 + (i // 5) * 260 + 14 * math.sin(t * 3 + i); seed(c, x, y, 0.5)
        big(over, "TES SEMENCES\nSONT-ELLES BONNES ?", 540, 360, 118, pop(t, 0.3), YEL); big(over, "TESTE-LES\nGRATUITEMENT", 540, 1560, 84, pop(t, 2.6))
    elif t < 9.8:
        bg(c, (250, 215, 150), (235, 170, 110)); plate(c)
        for i, (x, y) in enumerate(SEEDPOS):
            t0 = 5.0 + i * 0.25
            if t >= t0:
                yy = lerp(300, y, (t - t0) / 0.3) if t < t0 + 0.3 else y; seed(c, x, yy, 0.3)
        big(over, "10 GRAINES", 540, 330, 160, pop(t, 4.9), YEL)
        if t > 7.0: big(over, "+ PAPIER HUMIDE", 540, 520, 96, pop(t, 7.0))
    elif t < 14.6:
        bg(c, (130, 200, 245), (210, 235, 250)); c.ell(860, 420, 110, 110, (255, 226, 130), ol=0)
        for (cx, cy, r) in [(800, 430, 100), (900, 400, 90), (700, 440, 80), (850, 470, 90)]: c.ell(cx, cy, r, r * 0.6, (245, 245, 250), ol=0)
        plate(c)
        for (x, y) in SEEDPOS: seed(c, x, y, 0.3)
        for k in range(8):
            ph = (t * 1.2 + k * 0.37) % 1; c.ell(300 + k * 70, 700 + ph * 330, 10, 16, (60, 140, 230), ol=0)
        big(over, "AU CHAUD\nÀ L'OMBRE", 540, 300, 120, pop(t, 9.9), YEL)
        if t > 12.0: big(over, "TOUJOURS HUMIDE", 540, 1640, 88, pop(t, 12.0))
    elif t < 19.6:
        bg(c, (250, 215, 150), (235, 170, 110)); plate(c)
        g = ease((t - 14.8) / 3.8)
        for i, (x, y) in enumerate(SEEDPOS):
            seed(c, x, y, 0.3)
            if i in GOOD and g > 0: c.line([(x, y - 22), (x + 6, y - 22 - 90 * g)], 8, (70, 170, 60)); leaf(c, x + 6, y - 22 - 90 * g, math.radians(-40), 50 * g, 12 * g, (80, 200, 90), 0.1)
        day = min(5, 1 + int((t - 14.8) / 1.0)); big(over, f"JOUR {day}", 540, 1560, 130, 1.0, YEL)
        big(over, "COMPTE CELLES\nQUI ONT GERMÉ", 540, 300, 100, pop(t, 14.7))
    else:
        bg(c, (30, 90, 60), (15, 50, 40)); plate(c)
        for i, (x, y) in enumerate(SEEDPOS):
            seed(c, x, y, 0.3)
            if i in GOOD: c.line([(x, y - 22), (x + 6, y - 112)], 8, (70, 170, 60)); leaf(c, x + 6, y - 112, math.radians(-40), 50, 12, (80, 200, 90), 0.1)
        if t < 23.0: big(over, "8 / 10", 540, 330, 300, pop(t, 19.7), GREEN); big(over, "BONNE SEMENCE", 540, 1640, 110, pop(t, 20.4), GREEN); over.append(("check", 540, 600, pop(t, 20.0)))
        elif t < 26.4: big(over, "MOINS DE 8 ?", 540, 330, 150, pop(t, 23.1), RED); big(over, "CHANGE DE LOT", 540, 1640, 110, pop(t, 24.0), WH)
        else: big(over, "D'AUTRES\nASTUCES ?", 540, 330, 150, pop(t, 26.4), YEL); over.append(("btn", 540, 1640, 1 + 0.04 * math.sin(t * 8)))
    return finish(c, over)


def frame_hybrid(t):
    c = Cv(); over = []; GY = 1500
    def ground(): c.rect(0, GY, W, H, (112, 76, 44), ol=0); c.rect(0, GY, W, GY + 36, (86, 170, 70), ol=0)
    if t < 5.4:
        bg(c, (30, 30, 70), (60, 40, 90)); motes(c, t, (200, 190, 255)); seed(c, 540, 1100 + 12 * math.sin(t * 2.2), 1.6)
        big(over, "SEMENCE HYBRIDE :\nPOURQUOI NE PAS\nREPLANTER ?", 540, 360, 100, pop(t, 0.3), YEL); big(over, "?", 540, 1100, 260, pop(t, 2.5), WH)
    elif t < 12.6:
        bg(c, (110, 190, 245), (200, 235, 250)); ground()
        for k, x in enumerate((240, 540, 840)):
            gr = ease((t - 5.6 - k * 0.3) / 1.2); plant(c, x, GY + 10, 520 * gr + 1, t, fruit=gr > .8, sway=math.sin(t * 1.5 + k) * 0.3)
        big(over, "HYBRIDE F1", 540, 280, 160, pop(t, 5.5), YEL)
        if t > 8.5: big(over, "TOUS PAREILS\nVIGOUREUX\nPRODUCTIFS", 540, 560, 90, pop(t, 8.5))
    elif t < 17.6:
        bg(c, (255, 190, 90), (255, 240, 190)); ground(); plant(c, 540, GY + 10, 520, t, True, sway=math.sin(t * 1.5) * 0.3)
        cols = [(230, 90, 40), (60, 120, 230)]
        for i in range(14):
            ph = ((t - 12.8) * 0.7 + i * 0.13) % 1
            if t > 12.8: x = 540 + (i - 7) * 70 * ph; y = 900 + ph * 580; c.ell(x, y, 22, 30, cols[(i * 7) % 2] if i % 3 else (150, 90, 200), ol=4)
        big(over, "LEURS GRAINES\nMÉLANGENT LES\nCARACTÈRES\nDES PARENTS", 540, 280, 90, pop(t, 12.7), YEL)
    elif t < 23.6:
        bg(c, (150, 150, 160), (200, 195, 200)); ground()
        for k, (x, h, fr) in enumerate(((240, 220, False), (540, 560, True), (840, 340, False))):
            gr = ease((t - 17.8 - k * 0.2) / 1.0); plant(c, x, GY + 10, h * gr + 1, t, fruit=fr and gr > .8, col=(120, 150, 80), sway=math.sin(t * 1.5 + k) * 0.3)
        big(over, "GÉNÉRATION F2", 540, 280, 140, pop(t, 17.7), YEL)
        if t > 20.0: big(over, "IRRÉGULIER\nRENDEMENT EN BAISSE", 540, 560, 84, pop(t, 20.0), RED)
    elif t < 27.6:
        bg(c, (20, 110, 120), (10, 50, 70)); motes(c, t, (180, 255, 240), 26)
        big(over, "HYBRIDE :\nON RACHÈTE\nLES SEMENCES", 540, 600, 130, pop(t, 23.7), YEL); big(over, "À CHAQUE SAISON", 540, 1300, 90, pop(t, 25.0))
    else:
        bg(c, (20, 110, 120), (10, 50, 70)); motes(c, t, (180, 255, 240), 26)
        big(over, "D'AUTRES\nASTUCES ?", 540, 600, 150, pop(t, 27.6), YEL); over.append(("btn", 540, 1300, 1 + 0.04 * math.sin(t * 8)))
    return finish(c, over)


frame = frame_germ if EP == "germ" else frame_hybrid


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (t, s, sp) in enumerate(VOICES):
        a, sr = k.create(s, voice=V, speed=sp, lang="fr-fr"); sf.write(f"/tmp/ag{EP}_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/ag{EP}_raw{i}.wav", "-ar", "24000", "-ac", "1", f"/tmp/ag{EP}_{i}.wav"], check=True)
        print(i, "from", t, "to", round(t + len(a) / sr, 2))


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.4
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/ag{EP}_{i}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.6
        j = int(v[0] * sfx.SR); a[j:j + len(x)] += x[: len(a) - j]
    sfx.write_wav(out, (a / max(1e-6, np.abs(a).max()) * 0.9).astype(np.float32))


def _render(args):
    a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.png")


def main():
    if "--tts" in sys.argv: tts(); return
    if "--still" in sys.argv:
        k = sys.argv.index("--still"); frame(float(sys.argv[k + 1])).save(sys.argv[k + 2]); return
    out = Path(sys.argv[2]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True); nf = int(TOTAL * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(a, min(nf, a + 45), od) for a in range(0, nf, 45)]))
    wav = od / "audio.wav"; audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.png"), "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__": main()
