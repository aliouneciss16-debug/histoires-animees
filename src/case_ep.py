"""CASE #1 « The Missing Cake » — 52 s, EN, enquête à 3 suspects, voix off + bruitages, sans musique.
python src/case_ep.py --tts | --still t out.png | out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, lerp, W, H, FPS, SS
from seed_ep import bg, txt, pop, ease, motes, ANTON, OLC, YEL, WH
TOTAL = 52.0
VOICES = [(0.3, "Half of the birthday cake is gone. Three suspects. One thief.", 1.0),
          (4.9, "Lily has straight hair and wears sneakers. Tom has curly hair and wears boots. Rosa has curly hair and wears sneakers.", 1.05),
          (12.8, "Clue one. Flour footprints. Sneaker soles.", 1.0),
          (17.2, "Clue two. A curly hair, stuck in the frosting.", 1.0),
          (23.5, "Clue three. Tom has frosting on his sleeve. But he decorated the cake at two o'clock.", 1.05),
          (30.6, "Careful. Not every clue is a trap.", 1.0),
          (34.2, "Who did it? Comment your answer now!", 1.0),
          (42.6, "It was Rosa! Sneakers, and curly hair.", 1.0),
          (48.0, "Case two tomorrow. Follow!", 1.05)]
SFX = [(0.4, "pop", 1.0), (5.0, "pop", .5), (8.0, "pop", .5), (10.6, "pop", .5), (12.7, "whoosh", .6), (13.5, "step", .5), (14.0, "step", .5), (14.5, "step", .5), (17.1, "whoosh", .6), (18.5, "ding", .6),
       (23.4, "whoosh", .6), (25.5, "oops", .6), (30.5, "creak", .7), (34.0, "ding", .6), (42.4, "ding", 1.0), (42.5, "sparkle", .9), (48.0, "pop", .6)]
for k in range(5): SFX.append((37.6 + k * 0.8, "tick", .9))
COL = {"lily": (90, 170, 255), "tom": (90, 200, 110), "rosa": (240, 110, 170)}
SU = {"lily": ("straight", "sneaker"), "tom": ("curly", "boot"), "rosa": ("curly", "sneaker")}


def shoe(c, x, y, s, kind):
    if kind == "sneaker":
        c.ell(x, y + 6 * s, 52 * s, 28 * s, (250, 250, 250), ol=int(7 * s)); c.rect(x - 52 * s, y + 20 * s, x + 52 * s, y + 34 * s, (150, 150, 160), ol=0, r=6); c.ell(x + (22 * s), y, 20 * s, 14 * s, (230, 50, 60), ol=0)
    else:
        c.rect(x - 38 * s, y - 50 * s, x + 30 * s, y + 24 * s, (122, 78, 44), ol=int(7 * s)); c.ell(x + 14 * s, y + 14 * s, 54 * s, 24 * s, (122, 78, 44), ol=int(7 * s)); c.rect(x - 48 * s, y + 24 * s, x + 66 * s, y + 38 * s, (50, 32, 20), ol=0, r=5)


def hair(c, x, y, s, kind, col=(60, 36, 24)):
    if kind == "straight":
        for k in (-1, 0, 1): c.line([(x + k * 26 * s, y - 118 * s), (x + k * 40 * s, y - 190 * s)], 9 * s, col)
    else:
        for k, dy in ((-1, 0), (0, -14), (1, 0)): c.ell(x + k * 40 * s, y - 130 * s + dy * s, 28 * s, 28 * s, col, ol=0); c.ell(x + k * 40 * s, y - 130 * s + dy * s, 12 * s, 12 * s, (250, 200, 150), ol=0)


def bean(c, x, y, who, s=1.0, mood="n", bob=0, frost=False, dim=0):
    col = COL[who]; col = tuple(int(v * (1 - dim) + 120 * dim) for v in col); y = y - bob; hk, sk = SU[who]
    for sd in (-1, 1): shoe(c, x + sd * 46 * s, y + 118 * s, s * 0.75, sk)
    c.ell(x, y, 112 * s, 126 * s, col, ol=int(9 * s)); c.ell(x, y + 34 * s, 72 * s, 80 * s, tuple(min(255, v + 60) for v in col), ol=0)
    hair(c, x, y, s, hk)
    for sd in (-1, 1):
        c.ell(x + sd * 42 * s, y - 28 * s, 26 * s, 32 * s, WH, ol=int(5 * s)); c.ell(x + sd * 42 * s + 4 * s, y - 24 * s, 11 * s, 11 * s, OLC, ol=0)
        c.ell(x + sd * 128 * s, y + 20 * s, 26 * s, 40 * s, col, ol=int(7 * s))
    if mood == "happy": c.arc([x - 28 * s, y + 4 * s, x + 28 * s, y + 52 * s], 10, 170, 7 * s)
    else: c.line([(x - 20 * s, y + 30 * s), (x + 20 * s, y + 30 * s)], 7 * s)
    if frost: c.ell(x - 128 * s, y + 52 * s, 20 * s, 14 * s, (255, 245, 250), ol=int(4 * s))


def kitchen(c):
    bg(c, (255, 230, 190), (255, 210, 160)); c.rect(0, 1230, W, H, (170, 120, 80), ol=0)
    for k in range(0, 1080, 120): c.line([(k, 1230), (k - 70, H)], 5, (150, 104, 68))
    c.rect(0, 1230, W, 1250, (255, 250, 240), ol=0); c.rect(80, 340, 360, 620, (150, 200, 235), ol=10, r=10); c.line([(220, 340), (220, 620)], 8, WH); c.line([(80, 480), (360, 480)], 8, WH)
    c.rect(560, 340, 1000, 400, (200, 150, 100), ol=10, r=8); c.rect(600, 400, 960, 430, (170, 120, 80), ol=0)


def cake(c, x, y, s=1.0, half=False, hair_on=False):
    c.ell(x, y + 70 * s, 230 * s, 40 * s, (240, 240, 245), ol=int(6 * s))
    for k, (w, col) in enumerate([(200, (150, 90, 50)), (160, (255, 200, 220)), (120, (150, 90, 50))]):
        yy = y + 30 * s - k * 70 * s; x1 = x + (0 if half else w * s)
        c.rect(x - w * s, yy - 40 * s, x1, yy + 40 * s, col, ol=int(7 * s), r=int(14 * s) if not half else 0)
        if half: c.rect(x - 14 * s, yy - 40 * s, x + 4 * s, yy + 40 * s, (255, 238, 205), ol=int(5 * s))
    if not half: c.ell(x, y - 190 * s, 24 * s, 24 * s, (230, 40, 60), ol=int(5 * s))
    else: c.ell(x - 70 * s, y - 190 * s, 24 * s, 24 * s, (230, 40, 60), ol=int(5 * s))


def curl(c, x, y, s):
    pts = [(x + (8 + 3 * k) * s * math.cos(k * 1.1) , y + (8 + 3 * k) * s * math.sin(k * 1.1)) for k in range(14)]
    c.line(pts, 5 * s, (60, 36, 24))


def print_sole(c, x, y, s, kind="sneaker", a=1.0):
    col = (250, 245, 235)
    c.ell(x, y, 40 * s, 70 * s, col, ol=0)
    for k in range(-3, 4): c.line([(x - 30 * s, y + k * 18 * s), (x, y + k * 18 * s - 12 * s), (x + 30 * s, y + k * 18 * s)], 5 * s, (60, 50, 50))


def clock(c, x, y, s):
    c.ell(x, y, 80 * s, 80 * s, WH, ol=int(8 * s)); c.line([(x, y), (x, y - 50 * s)], 7 * s); c.line([(x, y), (x - 40 * s, y + 0)], 7 * s)


def ring(c, x, y, r, w=14):
    c.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], outline=(255, 214, 10), width=w * SS)
    a = math.radians(45); c.line([(x + r * math.cos(a), y + r * math.sin(a)), (x + (r + 120) * math.cos(a), y + (r + 120) * math.sin(a))], 20, (255, 214, 10))


def frame(t):
    c = Cv(); over = []; bobf = lambda k: abs(math.sin(t * 5 + k)) * 14
    if t < 12.6:                                                     # accroche + suspects
        kitchen(c); gone = t >= 0.4
        cake(c, 640 if not gone else 700, 820, 1.0, half=gone)
        if 0.4 <= t < 1.0: c.ell(760, 700, 180 * (t - 0.4) / 0.6, 140 * (t - 0.4) / 0.6, (255, 255, 255), ol=0)
        over.append(("big", "CASE #1", 540, 250, 170, pop(t, 0.2))); over.append(("big", "THE MISSING CAKE", 540, 410, 82, pop(t, 0.5)))
        for i, (who, t0) in enumerate((("lily", 4.9), ("tom", 8.0), ("rosa", 10.6))):
            if t >= t0:
                u = ease((t - t0) / 0.4); x = (200, 540, 880)[i]; bean(c, x, 1260 + 250 * (1 - u), who, 0.8, bob=0)
                over.append(("big", who.upper(), x, 1000, 70, u))
    elif t < 16.9:                                                   # indice 1
        bg(c, (60, 50, 60), (30, 24, 34)); c.rect(0, 0, W, H, (50, 42, 52), ol=0)
        for k in range(4):
            if t > 13.4 + k * 0.5: print_sole(c, 480 + 90 * (k % 2) * (1 if k % 2 else -1) * -1 + 90, 1500 - k * 230, 1.6)
        ring(c, 520, 1000, 230 + 8 * math.sin(t * 6)); over.append(("big", "CLUE 1", 540, 250, 150, pop(t, 12.7))); over.append(("big", "FLOUR FOOTPRINTS", 540, 420, 80, pop(t, 13.0)))
        if t > 14.6: shoe(c, 880, 1650, 1.3, "sneaker"); over.append(("big", "= SNEAKERS", 540, 1760, 100, pop(t, 14.6)))
    elif t < 23.3:                                                   # indice 2
        bg(c, (255, 230, 190), (240, 200, 150)); cake(c, 540, 1100, 1.5, half=True)
        curl(c, 640, 1010, 3.2); ring(c, 640, 1010, 130 + 8 * math.sin(t * 6)); over.append(("big", "CLUE 2", 540, 250, 150, pop(t, 17.1))); over.append(("big", "A CURLY HAIR", 540, 420, 90, pop(t, 17.4)))
        if t > 20.0: over.append(("big", "= CURLY HAIR", 540, 1700, 100, pop(t, 20.0)))
    elif t < 30.4:                                                   # indice 3 (fausse piste)
        bg(c, (200, 230, 210), (170, 210, 190)); bean(c, 540, 1050, "tom", 1.4, frost=True, bob=bobf(1)); over.append(("big", "CLUE 3", 540, 250, 150, pop(t, 23.4)))
        over.append(("big", "FROSTING ON TOM'S SLEEVE", 540, 420, 68, pop(t, 23.7)))
        if t > 26.5: clock(c, 880, 560, 1.2); over.append(("big", "2:00 PM", 880, 700, 70, pop(t, 26.5))); over.append(("big", "HE DECORATED\nTHE CAKE", 540, 1640, 90, pop(t, 27.0)))
    elif t < 34.0:                                                   # prudence
        kitchen(c); shake = 8 * math.sin(t * 40)
        for who, x in (("lily", 200), ("tom", 540), ("rosa", 880)): bean(c, x + shake, 1260, who, 0.8)
        over.append(("big", "NOT EVERY CLUE\nIS A TRAP", 540, 480, 130, pop(t, 30.5)))
    elif t < 42.4:                                                   # compte à rebours
        bg(c, (30, 30, 70), (60, 30, 90)); motes(c, t, (200, 190, 255))
        for who, x in (("lily", 200), ("tom", 540), ("rosa", 880)): bean(c, x, 1450, who, 0.7, bob=bobf(x))
        over.append(("big", "WHO DID IT?", 540, 280, 160, pop(t, 34.1)))
        if t >= 37.6:
            n = 5 - int((t - 37.6) / 0.8); n = max(1, n); fr = ((t - 37.6) % 0.8) / 0.8; over.append(("big", str(n), 540, 800, 520, 1.0 - 0.15 * fr))
        else: over.append(("big", "COMMENT NOW!", 540, 800, 110, pop(t, 34.8)))
    elif t < 47.8:                                                   # révélation
        bg(c, (255, 230, 120), (255, 170, 90)); bean(c, 200, 1500, "lily", 0.7, dim=0.7); bean(c, 880, 1500, "tom", 0.7, dim=0.7)
        u = ease((t - 42.5) / 0.5); bean(c, 540, 1150 - 40 * u, "rosa", 1.5, mood="happy", bob=abs(math.sin(t * 8)) * 20)
        over.append(("big", "IT WAS ROSA!", 540, 330, 160, pop(t, 42.5))); over.append(("big", "SNEAKERS + CURLY HAIR", 540, 1720, 70, pop(t, 44.5)))
        for i in range(40):
            x = (i * 137) % 1080; y = ((t - 42.5) * 500 + i * 83) % 1900; c.rect(x, y, x + 18, y + 28, [(255, 70, 90), (70, 150, 255), (90, 220, 110), (255, 214, 10)][i % 4], ol=0)
    else:                                                            # outro
        bg(c, (20, 110, 120), (10, 50, 70)); motes(c, t, (180, 255, 240))
        for who, x in (("lily", 200), ("tom", 540), ("rosa", 880)): bean(c, x, 1250, who, 0.8, bob=bobf(x))
        over.append(("big", "CASE #2\nTOMORROW", 540, 420, 150, pop(t, 47.9))); over.append(("btn", 540, 1700, 1 + 0.04 * math.sin(t * 8)))
    im = c.im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    for o in over:
        if o[0] == "big":
            _, s, x, y, size, sc = o
            if sc > 0.02: txt(d, s, x, y, size, YEL if size >= 120 else WH, 12, sc)
        elif o[0] == "btn":
            _, x, y, k = o; d.rounded_rectangle([x - 300 * k, y - 70 * k, x + 300 * k, y + 70 * k], 70, fill=(230, 40, 50), outline=WH, width=8); txt(d, "FOLLOW", x, y, 90, WH, 6, k)
    a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W]
    a = a * (1 - 0.16 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (t, s, sp) in enumerate(VOICES):
        a, sr = k.create(s, voice="bm_george", speed=sp, lang="en-gb"); sf.write(f"/tmp/cs_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/cs_raw{i}.wav", "-ar", "24000", "-ac", "1", f"/tmp/cs_{i}.wav"], check=True)
        print(i, "from", t, "to", round(t + len(a) / sr, 2))


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.4
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/cs_{i}.wav") as w:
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
    out = Path(sys.argv[1]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True); nf = int(TOTAL * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(a, min(nf, a + 60), od) for a in range(0, nf, 60)]))
    wav = od / "audio.wav"; audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.png"), "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__": main()
