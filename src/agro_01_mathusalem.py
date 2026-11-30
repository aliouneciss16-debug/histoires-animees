"""MINI AGRONOME #1 « Mathusalem » — 21 s, FR, voix off + bruitages, sans musique.
python src/seed_ep.py --tts | --still t out.png | out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, lerp, W, H, FPS, SS
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
TOTAL = 22.6; OLC = (42, 23, 16); YEL = (255, 214, 10); WH = (255, 255, 255)
VOICES = [("ff_siwis", 0.3, "Cette graine a dormi deux mille ans... puis elle s'est réveillée.", 0.98),
          ("ff_siwis", 4.5, "Trouvée dans les ruines de Massada, en Israël.", 1.0),
          ("ff_siwis", 8.3, "En deux mille cinq, des chercheurs l'ont plantée. Et elle a poussé.", 1.0),
          ("ff_siwis", 14.1, "On l'a appelée Mathusalem. Elle est toujours vivante.", 1.0),
          ("ff_siwis", 17.7, "Toi, tu attendrais deux mille ans ?", 1.05),
          ("ff_siwis", 19.8, "Abonne-toi pour d'autres secrets de graines.", 1.1)]
SFX = [(0.2, "pop", .7), (3.2, "whoosh", .8), (6.5, "thud", .7), (8.9, "thud", .6), (9.8, "pop", 1.0), (14.2, "ding", 1.0), (14.3, "sparkle", .8), (17.7, "pop", .6), (19.9, "pop", .7)]
for k in range(26): SFX.append((3.3 + k * 0.12, "tick", .45))
for k in range(6): SFX.append((10.3 + k * 0.6, "whoosh", .25))


def ease(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def lerpc(a, b, u): return tuple(int(a[i] + (b[i] - a[i]) * max(0, min(1, u))) for i in range(3))


@lru_cache(maxsize=64)
def _grad(top, bot):
    y = np.linspace(0, 1, H * SS)[:, None, None]; a = np.array(top)[None, None, :] * (1 - y) + np.array(bot)[None, None, :] * y
    return Image.fromarray(np.repeat(a, 2, axis=1)[:, :1].repeat(W * SS, axis=1).astype(np.uint8))


def bg(c, top, bot, q=6):
    top = tuple(int(v // q * q) for v in top); bot = tuple(int(v // q * q) for v in bot); c.im.paste(_grad(top, bot), (0, 0))


def motes(c, t, col=(255, 255, 255), n=22):
    for i in range(n):
        x = (i * 173 + 40 * math.sin(t * 0.7 + i)) % W; y = (i * 331 - t * (30 + i % 5 * 10)) % H
        c.ell(x, y, 4 + i % 3 * 2, 4 + i % 3 * 2, col, ol=0)


def seed(c, x, y, s=1.0, rot=0):
    c.ell(x, y, 62 * s, 96 * s, (126, 78, 38), ol=int(9 * s) or 4); c.ell(x - 18 * s, y - 28 * s, 14 * s, 34 * s, (176, 122, 70), ol=0)
    c.line([(x + 6 * s, y - 70 * s), (x + 14 * s, y), (x + 4 * s, y + 70 * s)], 8 * s, (82, 48, 22))


def leaf(c, x0, y0, ang, L, wmax, col, droop=0.35):
    up, lo = [], []
    for k in range(15):
        s = k / 14; px = x0 + math.cos(ang) * L * s; py = y0 + math.sin(ang) * L * s + droop * L * s * s
        w = wmax * math.sin(math.pi * s) ** 0.8; nx, ny = -math.sin(ang), math.cos(ang)
        up.append((px + nx * w, py + ny * w)); lo.append((px - nx * w, py - ny * w))
    c.poly(up + lo[::-1], col, ol=5)
    c.line([(x0, y0)] + [((up[k][0] + lo[k][0]) / 2, (up[k][1] + lo[k][1]) / 2) for k in range(1, 15)], 3, (30, 110, 50))


def palm(c, x, base, g, sc=1.0, sway=0.0, t=0):
    g = max(0, min(1, g))
    if g <= 0.02: return
    if g < 0.25:
        u = g / 0.25; h = 150 * u * sc
        c.line([(x, base), (x + 4, base - h)], 12 * sc, (96, 170, 70))
        for sd in (-1, 1): leaf(c, x + 4, base - h, math.radians(-90 + sd * 55), 130 * u * sc, 30 * u * sc, (76, 190, 90), 0.15)
        return
    u = (g - 0.25) / 0.75; H_ = (150 + 820 * u) * sc; top = (x + sway * 30 * u, base - H_)
    pts = [(x + sway * 30 * u * (k / 12) ** 2 + 8 * math.sin(k * 0.5), base - H_ * k / 12) for k in range(13)]
    for k in range(12):
        c.line([pts[k], pts[k + 1]], (34 - 10 * k / 12) * sc * (0.5 + 0.5 * min(1, u * 2)), (150, 104, 62))
    for k in range(1, 12): c.line([(pts[k][0] - 14 * sc, pts[k][1]), (pts[k][0] + 14 * sc, pts[k][1] + 6 * sc)], 5 * sc, (110, 72, 40))
    n = 9
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2) * 24 + 4 * math.sin(t * 2 + i)); leaf(c, top[0], top[1], a, (170 + 260 * u) * sc, (30 + 34 * u) * sc, (52 + 10 * (i % 3), 160 + 12 * (i % 2), 70), 0.5)
    for k in range(3): c.ell(top[0] + (k - 1) * 22 * sc, top[1] + 26 * sc, 14 * sc, 18 * sc, (170, 70, 20), ol=3)


def txt(d, s, x, y, size, fill=WH, stroke=10, sc=1.0, anchor="mm"):
    f = ImageFont.truetype(ANTON, max(8, int(size * sc)))
    for i, ln in enumerate(s.split("\n")): d.text((x, y + i * size * sc * 1.1), ln, font=f, fill=fill, anchor=anchor, stroke_width=int(stroke * sc), stroke_fill=OLC)


def pop(t, t0, dur=0.25): return ease((t - t0) / dur) * (1 + 0.15 * math.sin(min(1, (t - t0) / dur) * math.pi)) if t >= t0 else 0


def frame(t):
    c = Cv(); over = []
    GY = 1500
    if t < 3.2:                                                       # accroche
        bg(c, (20, 24, 60), (60, 40, 90)); motes(c, t, (180, 170, 255))
        bob = 12 * math.sin(t * 2.2); c.ell(540, 1120 + bob + 120, 160, 28, (20, 14, 40), ol=0); seed(c, 540, 1100 + bob, 1.9)
        for i in range(3):
            zt = (t * 0.8 + i * 0.33) % 1; over.append(("Z", 720 + zt * 140 + i * 8, 1000 - zt * 340, 70 + 50 * zt, 1 - zt))
        over.append(("big", "2 000", 540, 470, 330, pop(t, 0.3))); over.append(("big", "ANS", 540, 700, 190, pop(t, 0.5)))
    elif t < 8.3:                                                     # rembobinage + Masada
        u = ease((t - 3.2) / 3.2); sky = lerpc((255, 150, 80), (110, 70, 140), 1 - u); bg(c, (110, 70, 150), sky); motes(c, t, (255, 220, 180))
        c.ell(820, 700, 110, 110, (255, 226, 160), ol=0); c.rect(0, 1450, W, H, (180, 130, 80), ol=0)
        off = (t - 3.2) * 240 if t < 6.4 else 3.2 * 240
        for i in range(9):
            x = (i * 290 - off) % 1600 - 260; hgt = 160 + (i * 97) % 220
            c.rect(x, 1450 - hgt, x + 150, 1450, (110, 74, 50), ol=0)
            for j in range(3): c.rect(x + 12 + j * 46, 1450 - hgt + 14, x + 40 + j * 46, 1450 - hgt + 44, (180, 140, 100), ol=0)
        v = lerp(2005, 70, u) if t < 6.4 else 70; ad = t >= 6.2
        over.append(("big", f"{int(v)}", 540, 620, 300, 1.0))
        if ad: over.append(("big", "APRÈS J.-C.", 540, 860, 80, 1.0))
        if t < 6.4: over.append(("big", "RETOUR EN ARRIÈRE", 540, 860, 70, 1.0))
        else:
            seed(c, 540, 1390 - 40 * max(0, 1 - (t - 6.4) * 4), 1.0); over.append(("pin", 540, 1230, 1.0))
    elif t < 14.0:                                                    # plantation + pousse
        cyc = (t - 8.3) * 0.55; day = 0.5 + 0.5 * math.sin(cyc * 2 * math.pi - 1.2)
        bg(c, lerpc((18, 24, 70), (110, 190, 245), day), lerpc((40, 40, 100), (200, 235, 250), day)); a = (t - 8.3) * 1.1
        c.ell(540 + 420 * math.cos(a + 3.4), 760 - 380 * abs(math.sin(a + 3.4)), 90, 90, (255, 226, 130) if day > 0.5 else (235, 240, 255), ol=0)
        c.rect(0, GY, W, H, (112, 76, 44), ol=0); c.rect(0, GY, W, GY + 36, (86, 170, 70), ol=0)
        if t < 9.3:
            y = lerp(300, GY - 20, (t - 8.3) / 0.6)
            if t > 8.9: y = GY - 20 - 90 * abs(math.sin((t - 8.9) * 6)) * max(0, 1 - (t - 8.9) * 3)
            seed(c, 540, y, 0.7)
        elif t < 9.8: c.ell(540, GY, 90, 26, (96, 62, 34), ol=0)
        g = ease((t - 9.8) / 4.0) if t > 9.8 else 0
        palm(c, 540, GY + 10, g, 0.9, math.sin(t * 2) * 0.3, t)
        if t > 9.7: over.append(("big", "2005", 540, 300, 150, 1.0)); over.append(("big", "ACCÉLÉRÉ", 540, 450, 56, 1.0))
    elif t < 17.0:                                                    # Methuselah
        bg(c, (255, 190, 90), (255, 240, 190)); motes(c, t, (255, 255, 255), 30)
        c.rect(0, GY, W, H, (112, 76, 44), ol=0); c.rect(0, GY, W, GY + 36, (86, 170, 70), ol=0)
        palm(c, 540, GY + 10, 1.0, 0.9, math.sin(t * 1.5) * 0.5, t)
        over.append(("big", "METHUSELAH", 540, 300, 190 if t < 15 else 170, pop(t, 14.1, 0.35))); over.append(("big", "TOUJOURS VIVANTE", 540, 1680, 84, pop(t, 15.0, 0.3)))
        for i in range(10):
            ph = (t - 14.2) * 1.6 + i * 0.7; over.append(("spark", 150 + (i * 97) % 800, 500 + (i * 211) % 800, 16 + 10 * math.sin(ph * 3) ** 2, 1.0))
    else:                                                             # question + follow
        bg(c, (20, 110, 120), (10, 50, 70)); motes(c, t, (180, 255, 240), 26)
        c.rect(0, GY + 40, W, H, (24, 70, 80), ol=0); palm(c, 540, GY + 50, 1.0, 0.55, math.sin(t * 1.5) * 0.5, t)
        over.append(("big", "TU ATTENDRAIS\n2 000 ANS ?", 540, 330, 130, pop(t, 17.7, 0.3)))
        if t > 19.8:
            bw = 1 + 0.04 * math.sin(t * 8); over.append(("btn", 540, 1650, bw))
    im = c.im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for o in over:
        if o[0] == "big":
            _, s, x, y, size, sc = o
            if sc > 0.02: txt(d, s, x, y, size, YEL if size > 120 and "ATTENDRAIS" not in s else WH, 12, sc)
        elif o[0] == "Z": d.text((o[1], o[2]), "Z", font=ImageFont.truetype(ANTON, int(o[3])), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=OLC)
        elif o[0] == "pin":
            d.ellipse([o[1] - 34, o[2] - 34, o[1] + 34, o[2] + 34], fill=(230, 40, 50), outline=OLC, width=6); d.polygon([(o[1] - 26, o[2] + 18), (o[1] + 26, o[2] + 18), (o[1], o[2] + 80)], fill=(230, 40, 50), outline=OLC)
            d.ellipse([o[1] - 12, o[2] - 12, o[1] + 12, o[2] + 12], fill=WH); txt(d, "MASSADA, ISRAËL", 540, 1700, 92)
        elif o[0] == "spark":
            x, y, r = o[1], o[2], o[3]; d.polygon([(x, y - r * 1.6), (x + r * 0.4, y - r * 0.4), (x + r * 1.6, y), (x + r * 0.4, y + r * 0.4), (x, y + r * 1.6), (x - r * 0.4, y + r * 0.4), (x - r * 1.6, y), (x - r * 0.4, y - r * 0.4)], fill=(255, 255, 255))
        elif o[0] == "btn":
            _, x, y, k = o; d.rounded_rectangle([x - 300 * k, y - 70 * k, x + 300 * k, y + 70 * k], 70, fill=(230, 40, 50), outline=WH, width=8); txt(d, "ABONNE-TOI", x, y, 90, WH, 6, k)
    a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    a = a * (1 - 0.18 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (vo, t, s, sp) in enumerate(VOICES):
        a, sr = k.create(s, voice=vo, speed=sp, lang="fr-fr"); sf.write(f"/tmp/mf_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/mf_raw{i}.wav", "-ar", "24000", "-ac", "1", f"/tmp/mf_{i}.wav"], check=True)
        print(i, "from", t, "to", round(t + len(a) / sr, 2))


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.4
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/mf_{i}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.6
        j = int(v[1] * sfx.SR); a[j:j + len(x)] += x[: len(a) - j]
    sfx.write_wav(out, (a / max(1e-6, np.abs(a).max()) * 0.9).astype(np.float32))


def _render(args):
    a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.png")


def main():
    if "--tts" in sys.argv: tts(); return
    if "--still" in sys.argv:
        k = sys.argv.index("--still"); frame(float(sys.argv[k + 1])).save(sys.argv[k + 2]); return
    out = Path(sys.argv[1]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True); nf = int(TOTAL * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(a, min(nf, a + 45), od) for a in range(0, nf, 45)]))
    wav = od / "audio.wav"; audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.png"), "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__": main()
