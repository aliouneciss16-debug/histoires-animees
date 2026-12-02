"""STICKMAN « La ville des super-pouvoirs » — FR, voix off + bruitages, sans musique.
python src/stick_ep.py --tts | --still t out.png | out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, lerp, W, H, FPS, SS
from seed_ep import bg, txt, pop, ease, motes, YEL, WH
from agro_ep import finish, GREEN, RED


def big(over, s, x, y, size, a, b):
    fill, sc = (a, b) if isinstance(a, tuple) else (b, a); over.append(("big", s, x, y, size, sc, fill))

TOTAL = 31.0; GY = 1500
VOICES = [(0.3, "Dans cette ville, tout le monde a un super pouvoir."), (5.1, "Sauf Léo."), (7.6, "Un jour, un robot géant attaque la ville !"),
          (11.6, "Le feu, la glace, la force : rien ne marche."), (17.4, "Léo trouve le câble du robot, et le débranche."), (22.6, "Son vrai pouvoir ? Réfléchir."),
          (26.2, "Et toi, quel serait ton pouvoir ? Dis-le en commentaire !")]
SFX = [(0.2, "pop", .7), (5.0, "oops", .6), (7.5, "thud", 1.0), (8.2, "thud", .9), (9.0, "thud", .8), (12.2, "whoosh", .7), (13.7, "whoosh", .7), (15.4, "thud", .8),
       (12.9, "oops", .5), (14.5, "oops", .5), (16.2, "oops", .5), (19.9, "creak", .8), (20.6, "pop", 1.0), (20.7, "sad_boing", .8), (22.5, "ding", 1.0), (22.6, "sparkle", .8), (26.1, "pop", .7)]
COL = {"fire": (240, 90, 40), "ice": (80, 170, 240), "str": (250, 170, 30), "fly": (80, 200, 100), "leo": (240, 240, 240)}


def stick(c, x, gy, s, col, a_l=0.5, a_r=-0.5, l_l=0.15, l_r=-0.15, mood="smile", lift=0.0):
    gy = gy - lift; hip = (x, gy - 150 * s); neck = (x, gy - 270 * s); sh = (x, gy - 250 * s)
    def pt(o, L, a): return (o[0] + L * math.sin(a), o[1] + L * math.cos(a))
    for (a, side) in ((l_l, 0), (l_r, 1)):
        f = pt(hip, 150 * s, a); c.line([hip, f], 16 * s, (20, 20, 20)); c.ell(f[0] + 12 * s * (1 if a >= 0 else -1) * 0.6, f[1], 22 * s, 11 * s, (20, 20, 20), ol=0)
    for a in (a_l, a_r): c.line([sh, pt(sh, 100 * s, a)], 14 * s, (20, 20, 20))
    c.line([hip, neck], 34 * s, (20, 20, 20)); c.line([(hip[0], hip[1] - 8 * s), (neck[0], neck[1] + 8 * s)], 22 * s, col)
    hc = (x, gy - 318 * s); c.ell(hc[0], hc[1], 44 * s, 44 * s, (255, 255, 255), ol=int(8 * s) or 3)
    c.ell(hc[0] - 14 * s, hc[1] - 6 * s, 5 * s, 7 * s, (20, 20, 20), ol=0); c.ell(hc[0] + 14 * s, hc[1] - 6 * s, 5 * s, 7 * s, (20, 20, 20), ol=0)
    if mood == "smile": c.line([(hc[0] - 14 * s, hc[1] + 14 * s), (hc[0], hc[1] + 22 * s), (hc[0] + 14 * s, hc[1] + 14 * s)], 5 * s, (20, 20, 20))
    elif mood == "sad": c.line([(hc[0] - 14 * s, hc[1] + 22 * s), (hc[0], hc[1] + 14 * s), (hc[0] + 14 * s, hc[1] + 22 * s)], 5 * s, (20, 20, 20))
    else: c.ell(hc[0], hc[1] + 20 * s, 9 * s, 11 * s, (20, 20, 20), ol=0)
    return pt(sh, 100 * s, a_r), pt(sh, 100 * s, a_l), hc


def flame(c, x, y, sz, t):
    for k, col in enumerate(((240, 90, 30), (255, 170, 30), (255, 230, 90))):
        r = sz * (1 - 0.28 * k); w = 0.5 + 0.1 * math.sin(t * 20 + k)
        c.poly([(x, y - r * 1.6 * w * 1.6), (x + r * 0.7, y), (x, y + r * 0.5), (x - r * 0.7, y)], col, ol=0)


def icecrystal(c, x, y, sz):
    c.poly([(x, y - sz), (x + sz * .45, y), (x, y + sz), (x - sz * .45, y)], (170, 225, 255), ol=4)


def city(c, t):
    bg(c, (130, 200, 250), (225, 240, 250))
    for i, (x, w, h, col) in enumerate(((0, 230, 700, (110, 130, 170)), (230, 190, 900, (95, 115, 155)), (420, 260, 640, (120, 140, 180)), (680, 200, 980, (90, 110, 150)), (880, 240, 760, (110, 130, 170)))):
        c.rect(x, GY - h, x + w, GY, col, ol=0)
        for r in range(int(h // 90)):
            for k in range(int(w // 70)): c.rect(x + 22 + k * 60, GY - h + 30 + r * 80, x + 52 + k * 60, GY - h + 62 + r * 80, (250, 240, 170) if (r + k + i) % 3 else (150, 170, 200), ol=0)
    c.rect(0, GY, W, H, (90, 92, 98), ol=0); c.rect(0, GY, W, GY + 14, (170, 172, 178), ol=0)
    for k in range(7): c.rect(k * 170 + 20, GY + 120, k * 170 + 110, GY + 134, (240, 240, 240), ol=0)


def robot(c, x, t, power=1.0, tilt=0.0):
    sh = 4 * math.sin(t * 25) if power > 0.5 else 0
    bx = x + sh; c.rect(bx - 190, GY - 760, bx + 190, GY - 220, (150, 156, 168), ol=10); c.rect(bx - 120, GY - 640, bx + 120, GY - 420, (110, 116, 128), ol=6)
    c.rect(bx - 150, GY - 960, bx + 150, GY - 760, (170, 176, 188), ol=10)
    ec = (255, 50, 50) if power > 0.5 else (70, 70, 80)
    for dx in (-70, 70): c.ell(bx + dx, GY - 870, 38, 38, ec, ol=6)
    c.line([(bx, GY - 960), (bx, GY - 1040)], 10, (60, 60, 70)); c.ell(bx, GY - 1050, 16, 16, ec, ol=4)
    for sd in (-1, 1):
        c.line([(bx + sd * 190, GY - 700), (bx + sd * 300, GY - 520 + (40 * math.sin(t * 4) if power > .5 else 130))], 70, (130, 136, 148))
        c.rect(bx + sd * 90 - 70, GY - 220, bx + sd * 90 + 70, GY, (110, 116, 128), ol=8)


def frame(t):
    c = Cv(); over = []; city(c, t)
    if t < 5.0:
        sw = math.sin(t * 5)
        hx = [(190, "fire"), (430, "ice"), (670, "str"), (900, "fly")]
        for x, k in hx:
            s = 1.0; col = COL[k]; ent = ease((t - 0.3) / 0.8)
            if k == "fire":
                r, l, hc = stick(c, x, GY + 40, s, col, 2.4, -0.4, 0.15 * sw, -0.15 * sw); flame(c, r[0], r[1] - 20, 38, t); flame(c, l[0], l[1] - 20, 38, t + 1)
            elif k == "ice":
                r, l, hc = stick(c, x, GY + 40, s, col, 2.4, 2.1, 0.15 * sw, -0.15 * sw)
                for i in range(3): icecrystal(c, r[0] + 40 * math.cos(t * 3 + i * 2.1), r[1] - 30 + 24 * math.sin(t * 3 + i * 2.1), 20)
            elif k == "str":
                r, l, hc = stick(c, x, GY + 40, s, col, 2.9, -2.9, 0.1, -0.1); hy = GY + 40 - 347 * s; c.rect(x - 120, hy - 120, x + 120, hy - 10, (210, 60, 60), ol=8)
                c.ell(x - 70, hy - 8, 26, 26, (30, 30, 30), ol=0); c.ell(x + 70, hy - 8, 26, 26, (30, 30, 30), ol=0)
            else:
                lift = 430 + 40 * math.sin(t * 3); stick(c, x, GY + 40, s, col, 2.9, -0.3, 0.3, 0.5, "smile", lift)
                for i in range(3): c.line([(x - 70 + i * 30, GY + 40 - lift + 20), (x - 70 + i * 30 - 6, GY + 40 - lift + 90 + 20 * i)], 5, (255, 255, 255))
        big(over, "TOUT LE MONDE\nA UN POUVOIR", 540, 240, 120, YEL, pop(t, 0.3))
    elif t < 7.6:
        u = t - 5.0; x = lerp(1300, 540, ease(u / 1.4)); sw = math.sin(t * 8) * (0.3 if u < 1.4 else 0)
        stick(c, x, GY + 40, 1.4, COL["leo"], 0.3 * sw, -0.3 * sw, 0.3 * sw, -0.3 * sw, "sad")
        if u > 1.4: big(over, "?", 760, 1000, 200, 1.0, WH)
        big(over, "SAUF LÉO", 540, 240, 190, YEL, pop(t, 5.1))
    elif t < 11.6:
        u = t - 7.6; rx = lerp(1500, 540, ease(u / 1.4)) if u < 1.4 else 540; robot(c, rx, t)
        for x, k in ((140, "fire"), (940, "str")): stick(c, x, GY + 40, 0.9, COL[k], 2.5, 2.5, 0.2, -0.2, "o")
        big(over, "ROBOT GÉANT !", 540, 240, 150, RED, pop(t, 8.0))
    elif t < 17.4:
        robot(c, 800, t); u = t - 11.6
        k = 0 if u < 1.9 else 1 if u < 3.7 else 2; lu = (u - k * 1.9)
        names = ["fire", "ice", "str"]; x = 250
        if k == 0:
            r, l, hc = stick(c, x, GY + 40, 1.15, COL["fire"], 1.6, 1.6, 0.2, -0.1)
            for i in range(5): flame(c, r[0] + 60 + i * 55, r[1] - 10 + 8 * math.sin(t * 10 + i), 34, t + i)
            if lu > 1.0: c.ell(620, GY - 520, 30, 30, (255, 255, 255), ol=0)
        elif k == 1:
            r, l, hc = stick(c, x, GY + 40, 1.15, COL["ice"], 1.6, 1.6, 0.2, -0.1)
            for i in range(5): icecrystal(c, r[0] + 60 + i * 55 + (lu * 60 if lu < 1 else 60), r[1] - 10, 22)
        else:
            sw = lerp(0, 1, min(1, lu / 1.0)); x2 = lerp(250, 560, ease(lu / 0.8)); stick(c, x2, GY + 40, 1.15, COL["str"], 2.6, 2.6, 0.2, -0.2)
            if lu > 0.8: c.poly([(610, GY - 360), (650, GY - 420), (640, GY - 380), (700, GY - 380), (650, GY - 340)], (255, 230, 80), ol=4)
        big(over, "RIEN NE MARCHE", 540, 240, 140, RED, pop(t, 11.8))
        if lu > 1.0: big(over, "0 DÉGÂT", 540, 1700, 110, WH, pop(t, 11.6 + k * 1.9 + 1.0))
    elif t < 22.4:
        u = t - 17.4; off = u > 2.7; pw = 1.0 if u < 3.1 else 0.0
        robot(c, 540, t, pw, 0)
        plug_x = 960
        c.rect(plug_x, GY - 260, plug_x + 90, GY - 140, (240, 240, 240), ol=8); c.rect(plug_x + 50, GY - 215, plug_x + 100, GY - 185, (60, 60, 70), ol=4)
        px = plug_x - 20 if u < 3.1 else lerp(plug_x - 20, plug_x - 220, ease((u - 3.1) / 0.4))
        c.line([(540 + 190, GY - 160), (700, GY - 120), (px, GY - 200)], 14, (30, 30, 30)); c.rect(px - 30, GY - 220, px + 20, GY - 180, (255, 210, 40), ol=6)
        lx = lerp(250, 900 - (250 if False else 0), ease(u / 2.4)) if u < 2.7 else 900 - (0 if u < 3.1 else 90)
        stick(c, lx, GY + 40, 1.1, COL["leo"], 0.2 if u < 2.7 else 1.6, 1.8 if u > 2.6 else -0.2, 0.3 * math.sin(t * 9), -0.3 * math.sin(t * 9), "smile")
        big(over, "LÉO DÉBRANCHE", 540, 240, 140, YEL, pop(t, 17.5))
        if u > 3.1: big(over, "BZZZ…", 540, 1650, 130, WH, pop(t, 20.5))
    elif t < 26.0:
        robot(c, 800, t, 0.0)
        for x, k in ((150, "fire"), (380, "ice"), (950, "fly")): stick(c, x, GY + 40, 0.9, COL[k], 2.8, 2.8, 0.1, -0.1 * math.sin(t * 8), "smile", 40 * abs(math.sin(t * 6 + x)))
        stick(c, 600, GY + 40, 1.35, COL["leo"], 2.6, 2.6, 0.2, -0.2, "smile", 20 * abs(math.sin(t * 6)))
        big(over, "SON POUVOIR :\nRÉFLÉCHIR", 540, 280, 140, YEL, pop(t, 22.7))
    else:
        bg(c, (20, 110, 120), (10, 50, 70)); motes(c, t, (180, 255, 240), 26)
        big(over, "TON POUVOIR ?", 540, 480, 160, YEL, pop(t, 26.2)); big(over, "DIS-LE EN\nCOMMENTAIRE !", 540, 820, 110, WH, pop(t, 27.5)); over.append(("btn", 540, 1300, 1 + 0.04 * math.sin(t * 8)))
    return finish(c, over)


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (t, s) in enumerate(VOICES):
        a, sr = k.create(s, voice="ff_siwis", speed=1.0, lang="fr-fr"); sf.write(f"/tmp/st_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/st_raw{i}.wav", "-ar", "24000", "-ac", "1", f"/tmp/st_{i}.wav"], check=True)
        nxt = VOICES[i + 1][0] if i + 1 < len(VOICES) else TOTAL; e = t + len(a) / sr; print(i, t, round(e, 2), "OK" if e < nxt - .1 else "OVERLAP")


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.4
    for i, (t, s) in enumerate(VOICES):
        with wave.open(f"/tmp/st_{i}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.6
        j = int(t * sfx.SR); a[j:j + len(x)] += x[: len(a) - j]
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
