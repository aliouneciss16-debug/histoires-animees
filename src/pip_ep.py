"""PIP #1 « 1% battery » — 15 s, EN, voix + bruitages, sans musique.  python src/pip_ep.py --tts | --still t out.png | out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, lerp, W, H, FPS, SS
A = Path(__file__).parent.parent / "assets" / "pip"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
SPR = {f.stem: Image.open(f).convert("RGBA") for f in A.glob("*.png")}
TOTAL = 15.0; OLC = (42, 23, 16); YEL = (255, 214, 10)
GY = 1330                               # ligne mur/sol
FEET = 1560
VOICES = [("am_puck", 0.35, "One percent?!", 1.0, 1.28), ("am_puck", 2.7, "Where's the charger?!", 1.05, 1.28), ("am_puck", 7.0, "In the fridge?!", 1.0, 1.28), ("am_puck", 12.7, "Every. Single. Time.", 0.85, 1.2)]
SUBS = [(0.2, 2.5, "ONE PERCENT\nBATTERY!"), (2.6, 6.9, "WHERE'S THE\nCHARGER?!"), (6.9, 8.3, "IN THE\nFRIDGE?!"), (8.4, 11.4, "JUST MAKE IT\nTO THE OUTLET!"), (11.6, 12.6, "0%."), (12.7, 15.0, "EVERY.\nSINGLE.\nTIME.")]
SFX = [(0.2, "tick", .7), (0.6, "tick", .7), (1.0, "tick", .7), (2.6, "whoosh", .6), (3.9, "pop", .8), (4.7, "whoosh", .6), (5.6, "creak", .8), (7.0, "ding", .9), (8.3, "whoosh", .5), (11.4, "whoosh", .6), (11.7, "sad_boing", 1.0), (12.0, "thud", .5)]
for k in range(8): SFX.append((2.8 + k * 0.28, "step", .3))
for k in range(10): SFX.append((8.4 + k * 0.28, "step", .3))
for k in range(4): SFX.append((4.9 + k * 0.18, "step", .3))


def blit(c, name, cx, by, h, rot=0.0, flip=False, sx=1.0, sy=1.0):
    spr = SPR[name]; s = h * SS / spr.height
    im = spr.resize((max(2, int(spr.width * s * sx)), max(2, int(spr.height * s * sy))), Image.LANCZOS)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    w, hh = im.size; pad = int(hh * 0.25); can = Image.new("RGBA", (w + 2 * pad, hh + pad), (0, 0, 0, 0)); can.paste(im, (pad, pad))
    if abs(rot) > 0.05: can = can.rotate(rot, resample=Image.BICUBIC, center=(can.width / 2, can.height - 32 * s))
    c.im.paste(can, (int(cx * SS - can.width / 2), int(by * SS - can.height + 32 * s)), can)
    return (cx, by, h, flip, sx, sy, name)


def pt(info, px, py):
    cx, by, h, flip, sx, sy, name = info; spr = SPR[name]; s = h / spr.height
    return cx + (px - spr.width / 2) * s * sx * (-1 if flip else 1), by + 32 * s - (spr.height - py) * s * sy


def room(c, fridge_open=0.0, cushion=0.0):
    c.rect(0, 0, W, GY, (255, 226, 176), ol=0); c.rect(0, GY, W, H, (196, 138, 84), ol=0)
    for k in range(0, 1080, 135): c.line([(k, GY), (k - 90, H)], 5, (170, 116, 68))
    c.rect(0, GY - 26, W, GY, (255, 250, 238), ol=0); c.line([(0, GY)], 1)
    c.rect(380, 330, 700, 700, (140, 200, 235), ol=10, r=10); c.line([(540, 330), (540, 700)], 8, (255, 255, 255)); c.line([(380, 515), (700, 515)], 8, (255, 255, 255))   # fenêtre
    # frigo
    c.rect(30, 560, 300, 1420, (232, 238, 244), ol=10, r=18); c.rect(30, 560, 300, 1420, (232, 238, 244), ol=10, r=18)
    if fridge_open > 0:
        c.rect(60, 620, 270, 1380, (255, 244, 190), ol=8); c.rect(60, 920, 270, 940, (210, 200, 160), ol=0); c.rect(60, 1150, 270, 1170, (210, 200, 160), ol=0)
        wdt = 215 * (1 - 0.8 * fridge_open); c.rect(30, 560, 30 + max(40, wdt), 1420, (216, 224, 232), ol=10, r=10)
    else:
        c.line([(70, 700), (70, 850)], 14, (150, 160, 175)); c.line([(70, 1000), (70, 1100)], 14, (150, 160, 175)); c.line([(40, 900), (290, 900)], 8, (170, 180, 190))
    # canapé
    c.rect(450, 1090, 880, 1360, (84, 150, 112), ol=10, r=30); c.rect(430, 1230, 900, 1420, (110, 176, 136), ol=10, r=26)
    c.rect(470, 1210 - 120 * cushion, 860, 1300 - 120 * cushion, (130, 196, 156), ol=8, r=20)
    # prise + poubelle
    c.rect(985, 1150, 1055, 1250, (250, 250, 250), ol=8, r=10); c.ell(1005, 1180, 7, 7, (60, 40, 30), ol=0); c.ell(1035, 1180, 7, 7, (60, 40, 30), ol=0)


def phone(c, x, y, pct, s=1.0, rot=0):
    c.rect(x - 38 * s, y - 64 * s, x + 38 * s, y + 64 * s, (40, 44, 56), ol=6, r=12)
    col = (60, 220, 100) if pct > 5 else (230, 50, 50) if pct > 0 else (20, 22, 28)
    c.rect(x - 30 * s, y - 54 * s, x + 30 * s, y + 54 * s, (28, 30, 38) if pct else (8, 8, 10), ol=0, r=6)
    if pct: c.rect(x - 18 * s, y - 8 * s, x + 18 * s, y + 8 * s, col, ol=0)


def hud(c, d, pct, t):
    x, y = 540, 190
    d.rounded_rectangle([x - 190, y - 80, x + 190, y + 80], 30, outline=(255, 255, 255), width=14, fill=(30, 30, 36))
    d.rounded_rectangle([x + 196, y - 30, x + 222, y + 30], 8, fill=(255, 255, 255))
    if pct > 0:
        blink = 1 if int(t * 4) % 2 == 0 else 0.45
        d.rounded_rectangle([x - 170, y - 60, x - 150, y + 60], 8, fill=(int(235 * blink), int(40 * blink), int(40 * blink)))
    d.text((x + 40, y), f"{pct}%", font=ImageFont.truetype(ANTON, 110), fill=(255, 80, 80) if pct else (140, 140, 150), anchor="mm")


def frame(t):
    c = Cv(); sh = 0
    fr = 0.0 if t < 5.6 else min(1, (t - 5.6) / 0.6) if t < 8.3 else max(0, 1 - (t - 8.3) / 0.4)
    cu = 0.0 if t < 3.7 else min(1, (t - 3.7) / 0.3) if t < 4.4 else max(0, 1 - (t - 4.4) / 0.3)
    room(c, fr, cu)
    bob = abs(math.sin(t * 9)) * 22
    info = None; pct = 1
    if t < 2.6:
        x = 540 + (6 * math.sin(t * 40) if t > 1.0 else 0); nm = "pip_front_neutral" if t < 1.0 else "pip_front_panic"
        info = blit(c, nm, x, FEET, 640, rot=2 * math.sin(t * 30) if t > 1.0 else 0); phone(c, *pt(info, 650, 540), 1, 0.8)
    elif t < 3.7:
        x = lerp(540, 600, (t - 2.6) / 1.1); info = blit(c, "pip_side_panic", x, FEET - bob, 600, rot=6); phone(c, x + 110, FEET - 250 - bob, 1, 0.7)
    elif t < 4.7:
        info = blit(c, "pip_side_neutral", 600, FEET - (30 if 4.0 < t < 4.4 else 0), 600, rot=-4); phone(c, 720, FEET - 260, 1, 0.7)
        if 4.0 < t < 4.7: c.ell(520 + (t - 4) * 160, 960 - 160 * math.sin((t - 4.0) / 0.7 * math.pi), 24, 12, (230, 230, 240), ol=4)       # cuillère qui vole
    elif t < 5.6:
        x = lerp(600, 240, (t - 4.7) / 0.9); info = blit(c, "pip_side_panic", x, FEET - bob, 600, rot=6, flip=True); phone(c, x - 110, FEET - 250 - bob, 1, 0.7)
    elif t < 7.0:
        info = blit(c, "pip_front_panic", 330, FEET, 620, rot=3 * math.sin(t * 28)); phone(c, *pt(info, 650, 540), 1, 0.8)
    elif t < 8.4:
        jump = abs(math.sin((t - 7.0) * 6)) * 40; info = blit(c, "pip_front_happy", 330, FEET - jump, 620); hx, hy = pt(info, 650, 480)
        c.line([(hx, hy), (hx, hy - 110)], 12, (40, 40, 48)); c.rect(hx - 20, hy - 150, hx + 20, hy - 106, (240, 240, 240), ol=6, r=6)
    elif t < 11.4:
        u = (t - 8.4) / 3.0; x = lerp(330, 700, min(1, u / 0.85)) if t < 11.0 else 700 + 6 * math.sin(t * 50)
        lean = -10 if t > 10.2 else -5
        info = blit(c, "pip_side_panic" if t > 10.2 else "pip_side_happy", x, FEET - (bob if t < 10.2 else 0), 600, rot=lean); hx, hy = pt(info, 370 + 120, 560)
        c.line([(250, 1450), ((250 + hx) / 2, 1500 + (8 if t > 10.2 else 70)), (hx, hy)], 12, (40, 40, 48))
        if t > 10.2: c.line([(hx + 20, hy), (hx + 200 - 12 * math.sin(t * 40), hy - 20)], 4, (255, 255, 255))
    elif t < 12.6:
        info = blit(c, "pip_front_sad", 860, FEET, 560, rot=0); pct = 0
    else:
        info = blit(c, "pip_front_sleepy", 860, FEET, 560); pct = 0
    if 11.0 <= t < 11.7 and False: pass
    im = c.im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    hud(c, d, 1 if t < 11.55 else 0, t)
    if t < 1.2: d.text((130, 330), "PIP #1", font=ImageFont.truetype(ANTON, 70), fill=YEL, anchor="mm", stroke_width=8, stroke_fill=OLC)
    for a0, b0, s in SUBS:
        if a0 <= t < b0:
            n = s.count("\n") + 1; size = 92 if n < 3 else 78
            for i, ln in enumerate(s.split("\n")): d.text((W // 2, 1730 + i * (size + 12) - (n - 1) * 70), ln, font=ImageFont.truetype(ANTON, size), fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
    a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    a = a * (1 - 0.16 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (vo, t, txt, sp, pitch) in enumerate(VOICES):
        a, sr = k.create(txt, voice=vo, speed=sp, lang="en-us"); sf.write(f"/tmp/pip_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/pip_raw{i}.wav", "-af", f"asetrate={sr}*{pitch},aresample={sr},atempo={1 / pitch}", "-ar", "24000", "-ac", "1", f"/tmp/pip_{i}.wav"], check=True)
        print(i, round(len(a) / sr / pitch, 2), "s from", t)


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.5
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/pip_{i}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.5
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
