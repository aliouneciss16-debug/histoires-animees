"""The Chicken Thief — version « comme sur l'image » : Kofi et Auntie Ama = découpes de la bible de personnages, animées (rebonds, tremblements, flips).
python src/zigzag2.py --still t out.png | out.mp4   (voix : python src/zigzag.py --tts avant)"""
import math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import zigzag as Z
from skit import Cv, lerp, SS, W, H, FPS

A = Path(__file__).parent.parent / "assets" / "zigzag"
KOFI = Image.open(A / "kofi.png").convert("RGBA"); AMA = Image.open(A / "ama.png").convert("RGBA")
SPR = {"kofi": KOFI, "ama": AMA}
TOTAL = Z.TOTAL


@lru_cache(maxsize=256)
def _sized(name, h, flip, sx, sy):
    spr = SPR[name]; s = h * SS / spr.height
    im = spr.resize((max(2, int(spr.width * s * sx)), max(2, int(spr.height * s * sy))), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def blit(c, name, cx, by, h, rot=0.0, flip=False, sx=1.0, sy=1.0):
    """pose le sprite, point d'appui = bas-centre (cx, by) ; rot en degrés (positif = anti-horaire)."""
    im = _sized(name, int(h), flip, round(sx, 2), round(sy, 2)); w, hh = im.size
    pad = int(hh * 0.3); cw, chh = w + 2 * pad, hh + pad
    can = Image.new("RGBA", (cw, chh), (0, 0, 0, 0)); can.paste(im, (pad, pad))
    if abs(rot) > 0.05: can = can.rotate(rot, resample=Image.BICUBIC, center=(cw / 2, chh))
    c.im.paste(can, (int(cx * SS - cw / 2), int(by * SS - chh)), can)
    return (cx, by, h, flip, sx, sy, name)


def pt(info, px, py):
    """point (px, py) du sprite d'origine -> écran (1x), sans rotation."""
    cx, by, h, flip, sx, sy, name = info; spr = SPR[name]; s = h / spr.height
    x = (px - spr.width / 2) * s * sx * (-1 if flip else 1)
    return cx + x, by - (spr.height - py) * s * sy


def shadow(c, x, y, rx): c.ell(x, y + 4, rx, rx * 0.12, (150, 126, 102), ol=0)


def ama_legs(c, x, by, h):
    s = h / AMA.height
    for sd in (-1, 1):
        c.rect(x + sd * 60 * s - 22 * s, by - 6 * s, x + sd * 60 * s + 22 * s, by + 90 * s, (146, 86, 52), ol=int(7 * s) or 4)
        c.ell(x + sd * 60 * s + 8 * s, by + 98 * s, 50 * s, 17 * s, (46, 36, 30), ol=int(6 * s) or 3)


def stall(c, x, top):
    c.rect(x - 250, top, x + 250, top + 40, (190, 140, 84), ol=9, r=6)
    c.rect(x - 230, top + 40, x + 230, 1920, (150, 104, 62), ol=9)
    for k in range(-2, 3): c.line([(x + k * 90, top + 60), (x + k * 90, 1900)], 7, (120, 80, 46))


def pot(c, x, y, s):
    c.ell(x, y, 80 * s, 56 * s, (120, 122, 132)); c.ell(x, y - 30 * s, 80 * s, 22 * s, (62, 62, 72))
    c.line([(x - 104 * s, y - 10 * s), (x - 80 * s, y - 10 * s)], 12 * s); c.line([(x + 80 * s, y - 10 * s), (x + 104 * s, y - 10 * s)], 12 * s)


def frame(t):
    c = Cv(); gy = 1500
    Z.load_envs()
    if t < 6:                                                       # SCENE 1 : le vol
        Z.sky(c); Z.houses(c, 0, gy); Z.ground(c, gy); Z.house_ama(c, gy)
        kx = lerp(1250, 640, t / 3.0) if t < 3.0 else 640
        walking = t < 3.0
        bob = abs(math.sin(t * 6)) * 14 if walking else 0
        lean = (9 if walking else 14 if t < 3.7 else 0) * (1 + 0.2 * math.sin(t * 6))
        flip = t < 4.4
        ki = blit(c, "kofi", kx + (0 if flip else 40), gy + 60 - bob, 720, rot=lean if flip else -lean * 0.3, flip=flip, sy=0.94 if walking else 1.0)
        shadow(c, kx, gy + 60, 170)
        if t < 3.3: Z.chicken(c, 330, gy + 50, 1.7, 1, peck=0.5 + 0.5 * math.sin(t * 7))
        else:
            hx, hy = pt(ki, 70, 330); Z.chicken(c, hx + (-20 if flip else 20), hy + 70, 1.1, -1 if flip else 1, ph=t * 20, beak=0.6)
    elif t < 12:                                                    # SCENE 2 : il s'éloigne fièrement
        off = (t - 6) * 160; Z.sky(c, off); Z.houses(c, off, gy); Z.ground(c, gy)
        x = lerp(220, 860, (t - 6) / 6); bob = abs(math.sin(t * 6)) * 16
        shadow(c, x, gy + 60, 170)
        ki = blit(c, "kofi", x, gy + 60 - bob, 760, rot=4 * math.sin(t * 6), flip=False)
        bx, by_ = pt(ki, 150, 265); w = 0.5 + 0.5 * math.sin(t * 14)
        c.ell(bx, by_, 46 + 6 * w, 40 + 6 * w, (244, 240, 228), ol=3)
        if t > 9: Z.chicken(c, bx + 4, by_ - 40, 0.9, 1, only_head=True, beak=0.3)
    elif t < 18:                                                    # SCENE 3 : le cri
        Z.sky(c, 80); Z.houses(c, 80, gy); Z.ground(c, gy)
        if t >= 12.2:
            ax = lerp(-260, 240, min(1, (t - 12.2) / 0.5)); m = Z.mouth_for([3], t)
            blit(c, "ama", ax, 1700, 780, rot=2 * math.sin(t * 25) * m, sy=1 + 0.03 * m); stall(c, ax, 1560)
            if t > 12.7: c.d.text((ax * SS + 120 * SS, 820 * SS), "!", font=ImageFont.truetype(Z.ANTON, 150 * SS), fill=(230, 40, 40), anchor="mm")
        fear = 3.0 * math.sin(t * 35) if (t < 13.8 or 14.4 < t < 16) else 0
        ki = blit(c, "kofi", 730, 2300, 1380, rot=fear, flip=False)
        hx, hy = pt(ki, 162, 215); Z.chicken(c, hx + 6, hy + 80, 1.6, 1, only_head=True, beak=0.9 if t < 14.6 or t > 15 else 0.2)
        if t > 13.2: c.poly([(hx + 150, hy - 220), (hx + 175, hy - 160), (hx + 150, hy - 130), (hx + 125, hy - 160)], (120, 200, 255), ol=7)
    elif t < 24:                                                    # SCENE 4 : la poursuite
        off = (t - 18) * 700; Z.sky(c, off); Z.houses(c, off, gy); Z.ground(c, gy)
        hop = abs(math.sin(t * 13)) * 46
        shadow(c, 700, gy + 60, 170 - hop * 0.6)
        blit(c, "kofi", 700, gy + 60 - hop, 760, rot=-12 + 3 * math.sin(t * 13), flip=False, sy=1.0 - 0.04 * math.cos(t * 13))
        for k in range(4): c.line([(60 + k * 40 + (t * 900) % 200, gy - 500 + k * 130), (260 + k * 40 + (t * 900) % 200, gy - 500 + k * 130)], 8, (255, 255, 255))
        Z.chicken(c, 200 + 40 * math.sin(t * 5), gy + 60 - 16 * abs(math.sin(t * 26)), 1.9, 1, ph=t * 26, beak=0.8)
        for k2 in range(5): c.ell(430 - ((t * 400 + k2 * 90) % 300), gy + 30, 24, 14, (222, 200, 170), ol=0)
    else:                                                           # SCENE 5 : dans l'arbre
        Z.sky(c, 0); Z.houses(c, 0, gy); Z.ground(c, gy); Z.tree(c, 640, gy + 20, 1.0)
        sh = 3 * math.sin(t * 22)
        blit(c, "kofi", 760, gy - 540, 520, rot=sh, flip=True)
        c.poly([(900, gy - 880), (920, gy - 830), (900, gy - 810), (880, gy - 830)], (120, 200, 255), ol=6)
        m = Z.mouth_for([6], t); ax = 330
        ai = blit(c, "ama", ax, gy + 200, 800, rot=2 * math.sin(t * 25) * m, sy=1 + 0.025 * m)
        stall(c, ax, gy + 70); pot(c, ax + 120, gy + 30, 1.1)
        Z.chicken(c, 860, gy + 140, 1.9, -1, ph=0, peck=0.3 + 0.3 * math.sin(t * 6))
    im = c.im.resize((W, H), Image.LANCZOS)
    st, en = next((a, b) for a, b in ((0, 6), (6, 12), (12, 18), (18, 24), (24, 30)) if a <= t < b) if t < 30 else (24, 30)
    z = 1.0 + 0.05 * (t - st) / (en - st); cw, ch = W / z, H / z
    im = im.crop((int(540 - cw / 2), int(1000 - ch * 0.52), int(540 + cw / 2), int(1000 + ch * 0.48))).resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.2 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 2
    a = a * vig[..., None] + np.random.RandomState(int(t * 30)).randn(H, W, 1) * 4
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if t < 2.2:
        d.text((W // 2, 250), "THE CHICKEN THIEF", font=ImageFont.truetype(Z.ANTON, 118), fill=Z.YEL, anchor="mm", stroke_width=12, stroke_fill=(30, 20, 10))
        d.text((W // 2, 350), "THE ZIGZAG STORIES", font=ImageFont.truetype(Z.ANTON, 54), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(30, 20, 10))
    for a0, b0, s in Z.SUBS:
        if a0 <= t < b0: Z.caption(im, s)
    return im


def _render(args):
    a, b, od = args
    for n in range(a, b): frame(n / FPS).save(od / f"f_{n:04d}.png")


def main():
    if "--still" in sys.argv:
        k = sys.argv.index("--still"); frame(float(sys.argv[k + 1])).save(sys.argv[k + 2]); return
    out = Path(sys.argv[1]); od = out.parent / (out.stem + "_frames"); od.mkdir(parents=True, exist_ok=True)
    nf = int(TOTAL * FPS)
    with ProcessPoolExecutor(2) as ex: list(ex.map(_render, [(a, min(nf, a + 60), od) for a in range(0, nf, 60)]))
    wav = od / "audio.wav"; Z.audio(wav)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(od / "f_%04d.png"), "-i", str(wav), "-af", "loudnorm=I=-15:TP=-1.5:LRA=9",
                    "-c:v", "libx264", "-crf", "29", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", str(out)], check=True)
    print("OK", out)


if __name__ == "__main__": main()
