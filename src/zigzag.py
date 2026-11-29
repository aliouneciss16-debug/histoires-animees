"""THE ZIGZAG STORIES — épisode « The Chicken Thief » (30 s, 9:16, 2D, sans musique).
Personnages dessinés en code d'après la bible fournie : Kofi, Auntie Ama, la poule. Voix Kokoro (EN), bruitages synthétiques.
python src/zigzag.py --tts | --still t out.png | out.mp4"""
import math, random, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, OL, WHITE, lerp, SS, W, H, FPS

ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
TOTAL = 30.0
KOFI_SKIN = (150, 92, 58); AMA_SKIN = (118, 70, 46)
GREEN = (72, 170, 90); BROWN = (128, 96, 60); PURPLE = (150, 70, 170); YEL = (250, 205, 40)


def ik(a, b, l1, l2, sign):
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-6, min(math.hypot(dx, dy), l1 + l2 - 1))
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0, l1 * l1 - x * x))
    ux, uy = dx / math.hypot(dx, dy), dy / math.hypot(dx, dy)
    return (a[0] + ux * x - uy * h * sign, a[1] + uy * x + ux * h * sign)


def limb(c, pts, w, fill):
    c.line(pts, w + 14, OL); c.line(pts, w, fill)


class Fig:
    """transformation locale -> écran : x' = ox + fx*s*x ; y' = oy + s*y"""
    def __init__(self, c, ox, oy, s, fx=1):
        self.c, self.ox, self.oy, self.s, self.fx = c, ox, oy, s, fx
    def p(self, x, y): return (self.ox + self.fx * self.s * x, self.oy + self.s * y)
    def ell(self, x, y, rx, ry, fill, ol=8):
        px, py = self.p(x, y); self.c.ell(px, py, rx * self.s, ry * self.s, fill, ol=int(ol * self.s) if ol else 0)
    def poly(self, pts, fill, ol=8): self.c.poly([self.p(*q) for q in pts], fill, ol=int(ol * self.s) if ol else 0)
    def limb(self, pts, w, fill): limb(self.c, [self.p(*q) for q in pts], w * self.s, fill)
    def line(self, pts, w, fill=OL): self.c.line([self.p(*q) for q in pts], w * self.s, fill)
    def arc(self, box, a0, a1, w):
        (x0, y0), (x1, y1) = self.p(box[0], box[1]), self.p(box[2], box[3])
        self.c.d.arc([min(x0, x1) * SS, min(y0, y1) * SS, max(x0, x1) * SS, max(y0, y1) * SS], a0, a1, fill=OL, width=int(w * self.s * SS))


def eye(f, x, y, look=(0, 0), wide=1.0, lid=0.0):
    f.ell(x, y, 30 * wide, 36 * wide, WHITE, ol=6); f.ell(x + 8 * look[0] + 4, y + 6 * look[1], 12, 12, OL, ol=0)
    if lid > 0: f.poly([(x - 32, y - 40), (x + 32, y - 40), (x + 32, y - 40 + 72 * lid), (x - 32, y - 40 + 72 * lid)], KOFI_SKIN, ol=0)


def kofi(c, ox, gy, s=0.85, fx=1, ph=0.0, mode="stand", look=(0, 0), mouth=0.0, wide=1.0, crouch=0, belly=0.0, grab=None, sweat=False, tilt=0):
    if gy > 1200: c.ell(ox, gy + 6, 170 * s, 22 * s, (150, 126, 102), ol=0)
    f = Fig(c, ox, gy, s, fx); hip = -340 + crouch
    if mode == "run": sw, lift = 1.0, 70
    elif mode == "walk": sw, lift = 0.55, 38
    else: sw, lift = 0.0, 0
    fa = (math.sin(ph) * 95 * sw, -max(0, math.sin(ph)) * lift); fb = (math.sin(ph + math.pi) * 95 * sw, -max(0, math.sin(ph + math.pi)) * lift)
    if mode == "sit": fa, fb = (-35, -250), (40, -240)
    if mode == "stand": fa, fb = (-45, 0), (45, 0)
    if mode == "tip": fa, fb = (-60 + math.sin(ph) * 60, -max(0, math.sin(ph)) * 55), (60 + math.sin(ph + math.pi) * 60, -max(0, math.sin(ph + math.pi)) * 55)
    for sgn, ft, side in ((1, fb, 1), (-1, fa, -1)):
        h0 = (side * 42, hip); foot = (side * 42 + ft[0], ft[1]); kn = ik(h0, foot, 190, 190, side * 1)
        f.limb([h0, kn, foot], 74, BROWN)
        f.ell(foot[0] + 22, foot[1] - 4, 64, 22, (46, 36, 30), ol=7)
    sh = hip - 245
    f.poly([(-98, sh), (98, sh), (86, hip + 6), (-86, hip + 6)], (250, 250, 250), ol=8)
    f.poly([(-110, sh), (-34, sh), (-44, hip + 6), (-96, hip + 6)], GREEN, ol=8); f.poly([(110, sh), (34, sh), (44, hip + 6), (96, hip + 6)], GREEN, ol=8)
    if belly: f.ell(10, sh + 160, 92 + belly * 10, 70 + belly * 6, GREEN, ol=8)
    f.ell(0, sh - 118 + tilt * 0, 98, 100, KOFI_SKIN)
    hx, hy = 0, sh - 118
    for k in range(9):
        a = math.radians(200 + k * 17.5); f.ell(hx + math.cos(a) * 86, hy + math.sin(a) * 88, 38, 38, (24, 20, 20), ol=0)
    f.ell(hx, hy - 38, 86, 54, (24, 20, 20), ol=0)
    f.ell(hx - 98, hy + 6, 22, 34, KOFI_SKIN); f.ell(hx + 98, hy + 6, 22, 34, KOFI_SKIN)
    eye(f, hx - 42, hy, look, wide); eye(f, hx + 42, hy, look, wide)
    f.line([(hx - 76, hy - 46), (hx - 14, hy - 52 - 8 * (wide - 1) * 4)], 11); f.line([(hx + 14, hy - 52 - 8 * (wide - 1) * 4), (hx + 76, hy - 46)], 11)
    f.ell(hx, hy + 38, 14, 10, (120, 72, 46), ol=5)
    if mouth > 0.12: f.ell(hx, hy + 70, 36, 10 + 34 * mouth, (110, 30, 40), ol=7)
    else: f.arc((hx - 54, hy + 28, hx + 54, hy + 88), 20, 160, 9)
    if sweat: f.poly([(hx + 100, hy - 70), (hx + 118, hy - 30), (hx + 100, hy - 12), (hx + 82, hy - 30)], (120, 200, 255), ol=5)
    for side in (-1, 1):
        sp = (side * 100, sh + 30)
        if mode == "run": ph2 = ph + (math.pi if side > 0 else 0); hand = (70 + math.sin(ph2) * 120, sh + 120 - 70 * abs(math.cos(ph2)))
        elif mode in ("walk", "tip"): ph2 = ph + (math.pi if side > 0 else 0); hand = (side * 70 + math.sin(ph2) * 90 * max(sw, .4), sh + 190 - abs(math.cos(ph2)) * 40 * sw)
        elif mode == "sit": hand = (side * 120, sh - 60)
        else: hand = (side * 105, sh + 235)
        if grab is not None and side == 1: hand = grab
        if mode == "tip" and side == 1 and grab is None: hand = (110, sh + 60)
        el = ik(sp, hand, 150, 140, -side * 0.6)
        f.limb([sp, el], 58, GREEN); f.limb([el, hand], 44, KOFI_SKIN); f.ell(hand[0], hand[1], 30, 28, KOFI_SKIN, ol=6)
    return f


def ama(c, ox, gy, s=0.9, fx=1, mouth=0.0, mode="hips", pot=False, lid=0.5, bob=0.0):
    if gy > 1200: c.ell(ox, gy + 6, 230 * s, 26 * s, (150, 126, 102), ol=0)
    f = Fig(c, ox, gy + bob, s, fx)
    for side in (-1, 1): f.ell(side * 70, -30, 50, 24, (46, 36, 30), ol=7)
    for side in (-1, 1): f.limb([(side * 70, -250), (side * 70, -40)], 62, AMA_SKIN)
    f.poly([(-130, -620), (130, -620), (230, -240), (200, -230), (-200, -230), (-230, -240)], YEL, ol=9)
    rnd = random.Random(3)
    for i in range(26):
        x, y = rnd.uniform(-190, 190), rnd.uniform(-590, -260)
        if abs(x) < 120 + (y + 620) * 0.28:
            f.ell(x, y, 25, 25, (170, 80, 190), ol=0); f.ell(x, y, 9, 9, (255, 220, 60), ol=0)
    f.ell(0, -655, 110, 112, AMA_SKIN)
    f.ell(-18, -735, 130, 86, PURPLE); f.ell(120, -760, 56, 60, (170, 80, 190), ol=8); f.ell(-110, -760, 46, 50, (170, 80, 190), ol=8)
    f.ell(-112, -640, 20, 30, AMA_SKIN); f.ell(112, -640, 20, 30, AMA_SKIN)
    for sd in (-1, 1): f.ell(sd * 116, -600, 18, 18, None, ol=0); f.c.d.ellipse([(f.p(sd * 116, -600)[0] - 18 * s) * SS, (f.p(sd * 116, -600)[1] - 18 * s) * SS, (f.p(sd * 116, -600)[0] + 18 * s) * SS, (f.p(sd * 116, -600)[1] + 18 * s) * SS], outline=(245, 195, 40), width=int(7 * s * SS))
    for sd in (-1, 1):
        f.ell(sd * 42, -660, 28, 32, WHITE, ol=6); f.ell(sd * 42 + 6, -656, 11, 11, OL, ol=0)
        f.poly([(sd * 42 - 34, -700), (sd * 42 + 34, -700), (sd * 42 + 34, -700 + 64 * lid), (sd * 42 - 34, -700 + 64 * lid)], AMA_SKIN, ol=0)
        f.line([(sd * 42 - 34, -700 + 64 * lid), (sd * 42 + 34, -700 + 64 * lid)], 7)
        f.line([(sd * 42 - 36, -718 + sd * 8), (sd * 42 + 36, -718 - sd * 8)], 12)
    f.ell(0, -625, 16, 11, (96, 56, 38), ol=5)
    if mouth > 0.1: f.ell(0, -575, 40, 12 + 34 * mouth, (110, 30, 40), ol=7)
    else: f.line([(-34, -578), (34, -578)], 9)
    for side in (-1, 1):
        sp = (side * 170, -560); hand = (side * 235, -400) if mode == "hips" else (side * 150, -380)
        if pot and side == 1: hand = (170, -820)
        el = ik(sp, hand, 140, 140, side * 1.0 if mode == "hips" and not (pot and side == 1) else -side)
        f.limb([sp, el, hand], 56, AMA_SKIN)
        f.ell(hand[0], hand[1], 28, 26, AMA_SKIN, ol=6)
    if pot:
        px, py = 170, -860
        f.ell(px, py, 78, 56, (110, 110, 120)); f.ell(px, py - 30, 78, 22, (60, 60, 70)); f.line([(px - 100, py - 10), (px - 78, py - 10)], 12); f.line([(px + 78, py - 10), (px + 100, py - 10)], 12)
    return f


def chicken(c, ox, gy, s=1.0, fx=1, ph=0.0, peck=0.0, beak=0.0, only_head=False):
    if gy > 1200 and not only_head: c.ell(ox, gy + 4, 90 * s, 14 * s, (150, 126, 102), ol=0)
    f = Fig(c, ox, gy, s, fx)
    if only_head:
        f.ell(0, -60, 44, 44, WHITE); f.poly([(-18, -98), (0, -140), (18, -98)], (225, 50, 40), ol=6); f.poly([(34, -62), (86, -70 + beak * 12), (34, -40)], (250, 165, 30), ol=6)
        f.ell(14, -70, 8, 8, OL, ol=0); f.ell(34, -22, 12, 20, (225, 50, 40), ol=5)
        if beak > 0.3: f.poly([(34, -48), (80, -34 + beak * 20), (34, -30)], (250, 165, 30), ol=6)
        return f
    for sd, k in ((1, 0), (-1, 1)):
        a = math.sin(ph + k * math.pi) * 38; f.line([(sd * 14, -62), (sd * 14 + a, -4)], 10, (250, 165, 30)); f.line([(sd * 14 + a - 12, -4), (sd * 14 + a + 22, -4)], 9, (250, 165, 30))
    f.poly([(-60, -92), (-130, -150), (-110, -100), (-140, -80), (-70, -60)], (230, 230, 225), ol=7)
    f.ell(0, -92, 72, 58, WHITE); f.ell(-14, -88, 40, 28, (235, 232, 225), ol=6)
    hx, hy = 52, -150 + peck * 70; hxx = hx + peck * 30
    f.limb([(30, -110), (hxx - 4, hy + 10)], 34, WHITE)
    f.ell(hxx, hy, 36, 34, WHITE)
    f.poly([(hxx - 18, hy - 30), (hxx, hy - 70), (hxx + 18, hy - 30)], (225, 50, 40), ol=6)
    f.poly([(hxx + 30, hy - 8), (hxx + 82, hy + 2 + beak * 8), (hxx + 30, hy + 14)], (250, 165, 30), ol=6)
    f.ell(hxx + 10, hy - 8, 7, 7, OL, ol=0); f.ell(hxx + 26, hy + 24, 9, 14, (225, 50, 40), ol=5)
    return f


# ---------- décors ----------
def sky(c, off=0):
    for i in range(0, 1100, 20): c.rect(0, i, W, i + 22, (int(lerp(110, 190, i / 1100)), int(lerp(190, 228, i / 1100)), 250))
    for x, y in ((140, 250), (700, 160), (950, 360)): c.ell((x + off * 0.1) % 1300 - 100, y, 120, 46, (255, 255, 255), ol=0)
    wx = (780 + off * 0.2) % 1500 - 200
    c.rect(wx, 380, wx + 150, 560, (62, 110, 180), ol=8); c.rect(wx + 50, 560, wx + 100, 760, (130, 130, 140), ol=6)


def houses(c, off=0, gy=1500):
    cols = [(244, 170, 190), (250, 215, 110), (140, 190, 240), (180, 220, 160), (240, 170, 120)]
    for i in range(-1, 6):
        x = i * 330 - (off * 0.5) % 330 * 1; h = 430 + (i * 53) % 160
        c.rect(x, gy - 140 - h, x + 310, gy - 140, cols[i % 5], ol=9)
        for r in range(2):
            for q in range(2): c.rect(x + 40 + q * 130, gy - 140 - h + 60 + r * 140, x + 130 + q * 130, gy - 140 - h + 160 + r * 140, (120, 90, 80) if (i + r + q) % 2 else (190, 226, 250), ol=7)


def ground(c, gy):
    c.rect(0, gy - 140, W, gy + 60, (176, 150, 126)); c.rect(0, gy + 60, W, H, (196, 170, 140))
    c.line([(0, gy + 60), (W, gy + 60)], 9)
    for x in range(0, W, 220): c.line([(x, gy + 200), (x + 120, gy + 200)], 12, (236, 214, 180))


def tree(c, x, gy, big=1.0, scale_c=1.0):
    c.poly([(x - 70, gy), (x - 40, gy - 800 * big), (x + 40, gy - 800 * big), (x + 80, gy)], (130, 88, 56), ol=10)
    c.line([(x + 20, gy - 560 * big), (x + 220, gy - 700 * big)], 36, (130, 88, 56))
    for dx, dy, r in ((-150, -940, 190), (0, -1080, 230), (170, -950, 190), (-20, -880, 200)): c.ell(x + dx, gy + dy * big, r * big, r * big * 0.85, (76, 160, 80), ol=10)


def house_ama(c, gy):
    c.rect(-40, gy - 760, 470, gy - 140, (250, 215, 110), ol=10)
    c.poly([(-60, gy - 760), (210, gy - 900), (490, gy - 760)], (190, 90, 70), ol=10)
    c.rect(150, gy - 520, 320, gy - 140, (110, 80, 120), ol=9); c.ell(290, gy - 330, 9, 9, (250, 205, 40), ol=0)
    c.rect(20, gy - 640, 120, gy - 520, (190, 226, 250), ol=8)


# ---------- timeline ----------
VOICES = [("bm_george", 0.35, "In Zigzag, Kofi thought he had discovered the perfect crime.", 0.95, 1.0),
          ("am_puck", 4.7, "Nobody saw me!", 1.0, 1.0),
          ("bm_george", 6.2, "Unfortunately, the chicken had other plans.", 0.95, 1.0),
          ("af_nicole", 12.55, "MY CHICKEN!", 1.0, 0.86),
          ("am_puck", 14.5, "Oh, no!", 1.0, 1.0),
          ("bm_george", 18.25, "The hunter had become the hunted!", 0.95, 1.0),
          ("af_nicole", 24.3, "Come down. I need my chicken!", 1.0, 0.86),
          ("bm_george", 26.9, "In Zigzag, even chickens demand justice!", 1.1, 1.0)]
SUBS = [(0.35, 4.4, "In Zigzag, Kofi thought he had\ndiscovered the perfect crime."), (4.7, 6.1, "KOFI: Nobody saw me!"), (6.2, 9.4, "Unfortunately, the chicken\nhad other plans."),
        (12.55, 14.0, "AUNTIE AMA: MY CHICKEN!"), (14.5, 15.6, "KOFI: Oh, no!"), (18.25, 21.3, "The hunter had become\nthe hunted!"),
        (24.3, 26.8, "AUNTIE AMA: Come down.\nI need my chicken!"), (26.9, 30.0, "In Zigzag, even chickens\ndemand justice!")]
SFX = [(3.25, "pop", .7), (7.0, "cluck", .9), (7.9, "cluck", .8), (9.4, "cluck", .8), (11.5, "whoosh", .5), (12.0, "squawk", 1.0), (14.2, "squawk", .8), (15.2, "cluck", .8),
       (18.0, "whoosh", .6), (19.0, "cluck", .8), (20.4, "cluck", .8), (21.8, "cluck", .8), (23.2, "cluck", .8), (23.9, "pop", .8), (28.4, "cluck", 1.0), (29.2, "cluck", 1.0)]
for k in range(34): SFX.append((18.2 + k * 0.17, "step", 0.45))
for k in range(6): SFX.append((1.0 + k * 0.5, "step", 0.25))
_env = {}


def _mk_cluck():
    sr = sfx.SR; out = np.zeros(int(0.5 * sr))
    for st, f0 in ((0.0, 520), (0.2, 430)):
        n = int(0.16 * sr); t = np.arange(n) / sr; fr = f0 * (1 - 0.5 * t / 0.16)
        s = np.sin(2 * np.pi * np.cumsum(fr) / sr) + 0.5 * np.sin(4 * np.pi * np.cumsum(fr) / sr)
        s *= np.exp(-t * 22) * (1 + 0.5 * np.sin(2 * np.pi * 90 * t))
        i = int(st * sr); out[i:i + n] += s * 0.6
    return out.astype(np.float32)


def _mk_squawk():
    sr = sfx.SR; n = int(0.8 * sr); t = np.arange(n) / sr; fr = 700 + 380 * np.sin(2 * np.pi * 9 * t) + 150 * t
    s = np.sin(2 * np.pi * np.cumsum(fr) / sr) + 0.7 * np.sin(4 * np.pi * np.cumsum(fr) / sr) + 0.3 * np.random.RandomState(1).randn(n)
    return (s * np.exp(-t * 2.2) * 0.6).astype(np.float32)


sfx.SOUNDS["cluck"] = _mk_cluck; sfx.SOUNDS["squawk"] = _mk_squawk


def load_envs():
    if _env: return
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/zz_{i}.wav") as w:
            n = w.getnframes(); sr = w.getframerate(); a = np.frombuffer(w.readframes(n), "<i2").astype(float) / 32768
        _env[i] = (v[1], sr, a)


def mouth_for(idxs, t):
    load_envs()
    for i in idxs:
        t0, sr, a = _env[i]; k = int((t - t0) * sr)
        if 0 <= k < len(a): return float(min(1, np.sqrt((a[max(0, k - 400):k + 400] ** 2).mean()) * 7))
    return 0.0


def caption(im, s, y=1640, size=64):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, size)
    for i, ln in enumerate(s.split("\n")): d.text((W // 2, y + i * (size + 14)), ln, font=f, fill=WHITE, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))


def frame(t):
    c = Cv(); gy = 1500; ph = t * 9
    if t < 6:                                                # SCENE 1
        sky(c); houses(c, 0, gy); ground(c, gy); house_ama(c, gy)
        grabbed = t >= 3.3
        kx = lerp(1250, 600, t / 3.0) if t < 3.0 else 600
        tip = "tip" if t < 3.0 else "stand"
        hand = (-135, -200) if (3.0 <= t < 3.7) else None
        k = kofi(c, kx, gy + 50, s=1.15, fx=-1, ph=ph * 0.6, mode=tip, crouch=60 if t < 3.0 else 20, look=(-1, 0) if t < 3.8 else (math.sin(t * 3), 0), mouth=mouth_for([1], t),
                 grab=(-170, -215) if hand else ((140, -330) if grabbed else None))
        if not grabbed: chicken(c, 330, gy + 50, 1.7, 1, ph=0, peck=0.5 + 0.5 * math.sin(t * 7), beak=0)
        else:
            hp = k.p(*((-170, -215) if t < 3.7 else (140, -330)))
            chicken(c, hp[0] + (0 if t < 3.7 else -60), hp[1] + 90, 1.0, -1, ph=t * 20, beak=0.6)
        if t < 2.0:
            d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    elif t < 12:                                             # SCENE 2
        off = (t - 6) * 160
        sky(c, off); houses(c, off, gy); ground(c, gy)
        x = lerp(220, 860, (t - 6) / 6)
        kofi(c, x, gy + 50 - 12 * abs(math.sin(t * 6)), s=1.2, fx=1, ph=t * 6, mode="walk", belly=0.5 + 0.5 * math.sin(t * 14), look=(1, 0) if t < 9 else (1, math.sin(t * 5) * 0.5), mouth=0.0)
    elif t < 18:                                             # SCENE 3
        sky(c, 80); houses(c, 80, gy); ground(c, gy)
        a_in = min(1, (t - 12.2) / 0.5) if t >= 12.2 else 0
        if t >= 12.2: ama(c, lerp(-250, 220, a_in), gy + 150, s=0.85, fx=1, mouth=mouth_for([3], t), lid=0.2 if t > 12.5 else 0.5)
        k = kofi(c, 700, gy + 760, s=1.55, fx=1, mode="stand", look=(-1, 0) if t > 12.5 else (1, 0), wide=1.35 if t > 12.0 else 1.0, mouth=mouth_for([4], t), sweat=t > 13, belly=0.5)
        hx, hy = k.p(0, -740 + 330 - 20)
        chicken(c, 712, 1480, 1.6, 1, only_head=True, beak=0.9 if t < 14.6 or t > 15 else 0.2)
    elif t < 24:                                             # SCENE 4
        off = (t - 18) * 700
        sky(c, off); houses(c, off, gy); ground(c, gy)
        kofi(c, 700, gy + 60 - 22 * abs(math.sin(t * 13)), s=1.2, fx=1, ph=t * 13, mode="run", look=(-1, 0), wide=1.3, sweat=True, mouth=0.4 + 0.3 * math.sin(t * 15))
        chicken(c, 200 + 40 * math.sin(t * 5), gy + 60 - 16 * abs(math.sin(t * 26)), 1.9, 1, ph=t * 26, peck=0, beak=0.8)
        for k2 in range(5): c.ell(120 - ((t * 400 + k2 * 90) % 300), gy + 30, 24, 14, (222, 200, 170), ol=0)
    else:                                                    # SCENE 5
        sky(c, 0); houses(c, 0, gy); ground(c, gy); tree(c, 640, gy + 20, 1.0)
        kofi(c, 690, gy - 640, s=0.85, fx=-1, mode="sit", look=(-0.5, 1), wide=1.3, sweat=True, mouth=0.0)
        ama(c, 330, gy + 170, s=1.1, fx=1, mouth=mouth_for([6], t), mode="hips", pot=True, lid=0.35)
        chicken(c, 850, gy + 140, 1.9, -1, ph=0, peck=0.3 + 0.3 * math.sin(t * 6), beak=0)
    im = c.im.resize((W, H), Image.LANCZOS)
    st, en = next((a, b) for a, b in ((0, 6), (6, 12), (12, 18), (18, 24), (24, 30)) if a <= t < b) if t < 30 else (24, 30)
    z = 1.0 + 0.07 * (t - st) / (en - st); cw, ch = W / z, H / z
    im = im.crop((int(540 - cw / 2), int(1000 - ch * 0.52), int(540 + cw / 2), int(1000 + ch * 0.48))).resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    a = a * vig[..., None] + np.random.RandomState(int(t * 30)).randn(H, W, 1) * 5
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if t < 2.2:
        f = ImageFont.truetype(ANTON, 118); d.text((W // 2, 250), "THE CHICKEN THIEF", font=f, fill=YEL, anchor="mm", stroke_width=12, stroke_fill=(30, 20, 10))
        d.text((W // 2, 350), "THE ZIGZAG STORIES", font=ImageFont.truetype(ANTON, 54), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(30, 20, 10))
    for a, b, s in SUBS:
        if a <= t < b: caption(im, s)
    return im


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (vo, t, txt, sp, pitch) in enumerate(VOICES):
        a, sr = k.create(txt, voice=vo, speed=sp, lang="en-us" if not vo.startswith("bm") else "en-gb")
        sf.write(f"/tmp/zz_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/zz_raw{i}.wav", "-af", f"asetrate={sr}*{pitch},aresample={sr},atempo={1 / pitch}", "-ar", "24000", "-ac", "1", f"/tmp/zz_{i}.wav"], check=True)
        print(i, vo, round(len(a) / sr, 2), "s from", t, "->", round(t + len(a) / sr, 2))


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.5
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/zz_{i}.wav") as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
        x = np.interp(np.arange(int(len(x) * sfx.SR / sr)) / (sfx.SR / sr), np.arange(len(x)), x) * 1.5
        j = int(v[1] * sfx.SR); a[j:j + len(x)] += x[: len(a) - j]
    a = a / max(1e-6, np.abs(a).max()) * 0.9
    sfx.write_wav(out, a.astype(np.float32))


def _render(args):
    a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.png")


def main():
    if "--still" in sys.argv:
        k = sys.argv.index("--still"); frame(float(sys.argv[k + 1])).save(sys.argv[k + 2]); return
    out = Path(sys.argv[1]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True)
    nf = int(TOTAL * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(a, min(nf, a + 60), od) for a in range(0, nf, 60)]))
    wav = od / "audio.wav"; audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.png"), "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__":
    if "--tts" in sys.argv: tts()
    else: main()
