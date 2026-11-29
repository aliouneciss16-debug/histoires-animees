"""Sketch 2D « Samba » : personnages dessinés en code (originaux), voix Kokoro françaises (hauteur modifiée),
bruitages src/sfx.py, aucune musique.   python src/skit.py quizzes/skit01.json out.mp4   |   --still t out.png"""
import json, math, random, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx

W, H, FPS, SS = 1080, 1920, 30, 2
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
OL = (35, 22, 20)
SKIN = (236, 184, 134); SKIN_D = (214, 160, 112)
WHITE = (255, 255, 255)
_f = {}
def font(s):
    if s not in _f: _f[s] = ImageFont.truetype(ANTON, s)
    return _f[s]


class Cv:
    def __init__(self):
        self.im = Image.new("RGB", (W * SS, H * SS)); self.d = ImageDraw.Draw(self.im)
    def rect(self, x0, y0, x1, y1, fill, ol=0, r=0):
        b = [x0 * SS, y0 * SS, x1 * SS, y1 * SS]
        if r: self.d.rounded_rectangle(b, r * SS, fill=fill, outline=OL if ol else None, width=ol * SS)
        else: self.d.rectangle(b, fill=fill, outline=OL if ol else None, width=ol * SS)
    def ell(self, cx, cy, rx, ry, fill, ol=10):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=fill, outline=OL if ol else None, width=ol * SS)
    def poly(self, pts, fill, ol=10):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if ol: self.d.line(p + [p[0]], fill=OL, width=ol * SS, joint="curve")
    def line(self, pts, w, fill=OL):
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=fill, width=int(w * SS), joint="curve")
        for q in (p[0], p[-1]):
            r = w * SS / 2; self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill)
    def arc(self, box, a0, a1, w):
        self.d.arc([v * SS for v in box], a0, a1, fill=OL, width=int(w * SS))


def lerp(a, b, t): return a + (b - a) * max(0, min(1, t))


# ---------- décor ----------
def room(c, clock):
    c.rect(0, 0, W, H, (128, 160, 214))
    c.rect(0, 1280, W, H, (150, 112, 84))                       # sol / bureau
    c.rect(0, 1240, W, 1290, (96, 70, 54))
    c.rect(60, 330, 460, 720, (190, 226, 250), ol=12, r=10)      # fenêtre
    c.line([(260, 330), (260, 720)], 10); c.line([(60, 525), (460, 525)], 10)
    c.ell(360, 440, 50, 50, (255, 214, 80), ol=8)
    c.rect(650, 480, 1030, 660, (30, 30, 34), ol=12, r=22)       # horloge digitale
    f = font(120); c.d.text((840 * SS, 570 * SS), clock, font=ImageFont.truetype(ANTON, 120 * SS), fill=(255, 50, 40), anchor="mm")
    c.rect(700, 1050, 1000, 1240, (245, 245, 235), ol=10, r=8)   # tableau
    for i in range(3): c.line([(730, 1100 + i * 45), (940 - i * 40, 1100 + i * 45)], 8, (80, 100, 160))


# ---------- Samba ----------
def samba(c, mood, t, mouth, cx=540, cy=980, dy=0, paper=None, pen_y=0, hands=True):
    cy += dy
    c.poly([(cx - 380, 1920), (cx - 330, cy + 250), (cx + 330, cy + 250), (cx + 380, 1920)], (70, 170, 92))       # pull
    c.poly([(cx - 130, cy + 235), (cx, cy + 330), (cx + 130, cy + 235)], (52, 140, 74))
    c.ell(cx - 250, cy + 10, 42, 56, SKIN_D); c.ell(cx + 250, cy + 10, 42, 56, SKIN_D)                             # oreilles
    c.ell(cx, cy, 250, 235, SKIN)                                                                                    # tête
    c.poly([(cx - 255, cy - 40), (cx - 240, cy - 190), (cx - 90, cy - 300), (cx + 90, cy - 300), (cx + 240, cy - 190), (cx + 255, cy - 40),
            (cx + 250, cy - 90), (cx, cy - 150), (cx - 250, cy - 90)], (250, 206, 52))                                # bonnet
    c.rect(cx - 262, cy - 135, cx + 262, cy - 55, (232, 180, 30), ol=10, r=30)
    for k in range(-3, 4): c.line([(cx + k * 70, cy - 130), (cx + k * 70, cy - 60)], 6, (190, 140, 20))
    c.ell(cx, cy - 300, 36, 36, (250, 206, 52))
    lid, brow_l, brow_r, pup = {"happy": (0.15, -8, 8, 0), "calm": (0.1, 0, 0, 0), "shock": (-0.25, -26, 26, -6), "dead": (0.55, 6, -6, 0),
                                "sad": (0.35, 18, -18, 4)}[mood]
    for sx in (-1, 1):
        ex, ey = cx + sx * 85, cy + 20
        rx, ry = 54 * (1.18 if lid < 0 else 1), 62 * (1.2 if lid < 0 else 1)
        c.ell(ex, ey, rx, ry, WHITE, ol=9)
        c.ell(ex + pup * sx * 0 + (6 if mood != "shock" else 0), ey + 8, 22 if mood == "shock" else 24, 22 if mood == "shock" else 24, OL, ol=0)
        if lid >= 0.3:
            c.d.pieslice([(ex - rx) * SS, (ey - ry) * SS, (ex + rx) * SS, (ey + ry) * SS], 180, 360, fill=SKIN)
            c.line([(ex - rx, ey - ry + 2 * ry * lid * 0.5), (ex + rx, ey - ry + 2 * ry * lid * 0.5)], 9)
        c.line([(ex - 60, ey - 66 + (brow_l if sx < 0 else brow_r)), (ex + 60, ey - 66 - (brow_l if sx < 0 else brow_r) * 0.6)] if sx > 0 else
               [(ex - 60, ey - 66 - brow_l * 0.6 * -1 + 0), (ex + 60, ey - 66 + brow_l)], 16)
    c.ell(cx, cy + 90, 26, 20, SKIN_D, ol=7)                                                                         # nez
    my = cy + 165
    if mood == "happy" and mouth < 0.15: c.arc([cx - 90, my - 50, cx + 90, my + 40], 20, 160, 12)
    elif mouth > 0.12 or mood == "shock":
        o = max(mouth, 0.35 if mood == "shock" else 0)
        c.ell(cx, my + 10, 50 + 20 * o, 14 + 52 * o, (120, 30, 40), ol=9)
    elif mood == "sad": c.arc([cx - 70, my - 5, cx + 70, my + 80], 200, 340, 12)
    else: c.line([(cx - 60, my + 12), (cx + 60, my + 12)], 12)
    if mood in ("shock", "dead"):                                                                                    # goutte de sueur
        y = cy - 150 + ((t * 260) % 240)
        c.poly([(cx + 215, y - 50), (cx + 245, y), (cx + 215, y + 30), (cx + 185, y)], (120, 200, 255), ol=7)
    if paper is not None:
        c.poly([(cx - 330, 1500), (cx + 330, 1500), (cx + 400, 1860), (cx - 400, 1860)], (250, 250, 245))
        if paper: c.d.text((cx * SS, 1660 * SS), paper, font=ImageFont.truetype(ANTON, 90 * SS), fill=(40, 60, 160), anchor="mm")
        if hands:
            c.ell(cx + 140, 1620 + pen_y, 56, 50, SKIN); c.line([(cx + 120, 1590 + pen_y), (cx + 220, 1760 + pen_y)], 16, (40, 90, 200))


# ---------- prof ----------
def prof(c, t, mouth, dy=0, show_pile=None, hand=False):
    cx, cy = 540, 860 + dy
    c.poly([(cx - 400, 1920), (cx - 340, cy + 250), (cx + 340, cy + 250), (cx + 400, 1920)], (88, 100, 128))
    c.poly([(cx - 90, cy + 235), (cx, cy + 480), (cx + 90, cy + 235)], (245, 245, 240))
    c.poly([(cx - 30, cy + 250), (cx + 30, cy + 250), (cx + 45, cy + 520), (cx, cy + 570), (cx - 45, cy + 520)], (240, 170, 40))
    c.ell(cx - 235, cy + 20, 38, 52, SKIN_D); c.ell(cx + 235, cy + 20, 38, 52, SKIN_D)
    c.ell(cx, cy, 235, 255, (224, 170, 124))
    for sx in (-1, 1): c.ell(cx + sx * 215, cy - 120, 50, 70, (190, 190, 196), ol=8)
    for sx in (-1, 1):
        ex = cx + sx * 88
        c.ell(ex, cy - 15, 62, 56, WHITE, ol=0); c.ell(ex + 4, cy - 10, 17, 17, OL, ol=0)
        c.ell(ex, cy - 15, 66, 60, None, ol=11) if False else c.d.ellipse([(ex - 66) * SS, (cy - 75) * SS, (ex + 66) * SS, (cy + 45) * SS], outline=OL, width=11 * SS)
        c.line([(ex - 70, cy - 95), (ex + 70, cy - 108 if sx > 0 else cy - 82)], 15)
    c.line([(cx - 22, cy - 15), (cx + 22, cy - 15)], 10)
    c.ell(cx, cy + 70, 30, 24, (200, 140, 100), ol=7)
    c.poly([(cx - 130, cy + 110), (cx - 10, cy + 85), (cx, cy + 105), (cx + 10, cy + 85), (cx + 130, cy + 110), (cx + 60, cy + 150), (cx - 60, cy + 150)], (60, 50, 50), ol=0)
    my = cy + 185
    if mouth > 0.1: c.ell(cx, my + 8, 52, 12 + 36 * mouth, (110, 30, 40), ol=8)
    else: c.line([(cx - 55, my + 6), (cx + 55, my + 6)], 11)
    if show_pile is not None:
        py = show_pile
        for i in range(6): c.rect(cx - 330 + i * 4, py - i * 22, cx + 330 - i * 4, py + 40 - i * 22, (252, 252, 246), ol=7)
    if hand:
        c.poly([(cx + 280, cy + 320), (cx + 520, cy + 120), (cx + 580, cy + 180), (cx + 340, cy + 400)], (88, 100, 128))
        c.ell(cx + 560, cy + 150, 62, 56, (224, 170, 124))


def caption(im, s, y, size=92):
    d = ImageDraw.Draw(im); lines = s.split("\n"); f = font(size)
    for i, ln in enumerate(lines):
        d.text((W // 2, y + i * (size + 12)), ln, font=f, fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))


# ---------- timeline ----------
CLIP = [  # (début, fin, plan)
    (0.0, 2.9, "prof1"), (2.9, 5.3, "samba_ok"), (5.3, 8.7, "pile"), (8.7, 13.4, "shock"),
    (13.4, 17.0, "wait"), (17.0, 19.3, "prof2"), (19.3, 23.2, "end")]
TOTAL = 23.2
CAPS = [(0.0, 2.9, "Quand le prof dit :\n« Petit contrôle de 5 minutes »", 330), (2.9, 5.3, "Moi :", 330), (5.3, 8.7, "Le contrôle :", 330),
        (9.0, 13.4, "5 minutes...", 330), (13.4, 17.0, "Samba, 2h45 plus tard :", 330), (19.5, 23.2, "Nom écrit : +0,5 point", 330)]
VOICES = [("prof", 0.35, "Petit contrôle de cinq minutes."), ("samba", 3.0, "Super !"), ("prof", 6.35, "Recto-verso."),
          ("samba", 10.0, "Cinq minutes... pour lire ?"), ("prof", 17.15, "Ramassez les copies."), ("samba", 20.2, "Zéro virgule cinq...")]
SFX = [(0.05, "pop", .8), (3.0, "pop", .9), (5.3, "whoosh", .7), (6.0, "thud", 1.0), (8.7, "oops", .6), (13.4, "tick", .6), (14.2, "tick", .6), (15.0, "tick", .6),
       (15.8, "tick", .6), (16.1, "oops", .8), (17.0, "whoosh", .5), (19.35, "sad_boing", .9), (21.8, "birds", .4)]
_env = {}


def load_envs():
    if _env: return
    for i, (who, t, txt) in enumerate(VOICES):
        with wave.open(f"/tmp/skit_{i}.wav") as w:
            n = w.getnframes(); sr = w.getframerate(); a = np.frombuffer(w.readframes(n), "<i2").astype(float) / 32768
        _env[i] = (t, sr, a)


def mouth_for(who, t):
    load_envs()
    for i, (w, st, txt) in enumerate(VOICES):
        if w != who: continue
        t0, sr, a = _env[i]
        k = int((t - t0) * sr)
        if 0 <= k < len(a):
            seg = a[max(0, k - 400): k + 400]
            return float(min(1, np.sqrt((seg ** 2).mean()) * 7))
    return 0.0


def clock_at(t):
    if t < 13.4: return "10:00"
    if t < 16.0:
        m = int(lerp(0, 165, (t - 13.4) / 2.6)); return f"{10 + m // 60}:{m % 60:02d}"
    return "12:45"


def frame(t):
    shot = next(s for a, b, s in CLIP if a <= t < b) if t < TOTAL else "end"
    st = next(a for a, b, s in CLIP if s == shot)
    lt = t - st
    c = Cv(); shake = (random.Random(int(t * 30)).uniform(-1, 1) * 14, random.Random(int(t * 31) + 5).uniform(-1, 1) * 14) if 6.0 <= t < 6.35 else (0, 0)
    if shot in ("prof1", "prof2", "pile"):
        c.rect(0, 0, W, H, (236, 224, 190)); c.rect(0, 1500, W, H, (146, 110, 84))
        c.rect(120, 300, 960, 740, (34, 70, 56), ol=14, r=10)
        for i in range(3): c.line([(200, 400 + i * 90), (780 - i * 120, 400 + i * 90)], 9, (225, 235, 225))
    else:
        room(c, clock_at(t))
    if shot == "prof1": prof(c, t, mouth_for("prof", t))
    elif shot == "prof2": prof(c, t, mouth_for("prof", t), hand=True)
    elif shot == "pile":
        y = lerp(-200, 1500, (lt / 0.7) ** 2) if lt < 0.7 else 1500 - 25 * max(0, math.sin((lt - 0.7) * 14)) * math.exp(-(lt - 0.7) * 4)
        prof(c, t, mouth_for("prof", t), show_pile=y)
    elif shot == "samba_ok": samba(c, "happy", t, mouth_for("samba", t), dy=lerp(-30, 0, lt * 3))
    elif shot == "shock":
        samba(c, "shock", t, mouth_for("samba", t), dy=-math.sin(lt * 40) * (6 if lt < 0.5 else 0.5), paper="")
    elif shot == "wait": samba(c, "dead", t, 0, paper="", pen_y=(120 if t > 16.1 else 0) * 0, hands=t < 16.1)
    elif shot == "end":
        samba(c, "sad", t, mouth_for("samba", t), paper="SAMBA", dy=lerp(0, 8, math.sin(lt * 5)), hands=False)
    im = c.im.resize((W, H), Image.LANCZOS)
    if shake != (0, 0): im = im.transform(im.size, Image.AFFINE, (1, 0, shake[0], 0, 1, shake[1]))
    for a, b, s, y in CAPS:
        if a <= t < b: caption(im, s, y, 80 if "\n" in s else 96)
    return im


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (who, t, txt) in enumerate(VOICES):
        a, sr = k.create(txt, voice="ff_siwis", speed=1.0 if who == "samba" else 0.92, lang="fr-fr")
        sf.write(f"/tmp/skit_raw{i}.wav", a, sr)
        r = 0.80 if who == "samba" else 0.66
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/skit_raw{i}.wav", "-af", f"asetrate={sr}*{r},aresample={sr},atempo={1 / r}", "-ar", "24000", "-ac", "1", f"/tmp/skit_{i}.wav"], check=True)


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.55
    for i, (who, t, txt) in enumerate(VOICES):
        with wave.open(f"/tmp/skit_{i}.wav") as w:
            sr = w.getframerate(); v = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        v = np.interp(np.arange(int(len(v) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(v)), v) * 1.4
        j = int(t * sfx.SR); a[j:j + len(v)] += v[: len(a) - j]
    a = a / max(1e-6, np.abs(a).max()) * 0.9
    sfx.write_wav(out, a.astype(np.float32))


def _render(args):
    a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.png")


def main():
    if "--still" in sys.argv:
        k = sys.argv.index("--still"); frame(float(sys.argv[k + 1])).save(sys.argv[k + 2]); return
    out = Path(sys.argv[2]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True)
    nf = int(TOTAL * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(a, min(nf, a + 60), od) for a in range(0, nf, 60)]))
    wav = od / "audio.wav"; audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.png"), "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__":
    if "--tts" in sys.argv: tts()
    else: main()
