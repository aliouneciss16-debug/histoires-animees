"""The Chicken Thief v4 — personnages issus de la BIBLE VISUELLE (rig SVG bible.py → sprites assets/zigzag2).
python src/zigzag3.py --still t out.png | out.mp4   (voix : python src/zigzag.py --tts avant)"""
import math, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import zigzag as Z
import zigzag2 as Z2
from skit import Cv, lerp, W, H, FPS

A = Path(__file__).parent.parent / "assets" / "zigzag2"
Z2.SPR.clear()
for f in A.glob("*.png"): Z2.SPR[f.stem] = Image.open(f).convert("RGBA")
blit, pt, shadow, stall, pot = Z2.blit, Z2.pt, Z2.shadow, Z2.stall, Z2.pot
TOTAL = Z.TOTAL
CHEST = (400, 720); NECK = (400, 640); HAND = (652, 876)


def frame(t):
    c = Cv(); gy = 1500; Z.load_envs()
    if t < 6:
        Z.sky(c); Z.houses(c, 0, gy); Z.ground(c, gy); Z.house_ama(c, gy)
        walking = t < 3.0; kx = lerp(1250, 640, t / 3.0) if walking else 640
        bob = abs(math.sin(t * 6)) * 14 if walking else 0
        flip = t < 4.4
        shadow(c, kx, gy + 60, 170)
        ki = blit(c, "kofi_side_smug", kx + (0 if flip else 40), gy + 60 - bob, 800, rot=(5 if walking else 8 if t < 3.7 else 0) * (1 + 0.2 * math.sin(t * 6)) if flip else -2, flip=flip)
        if t < 3.3: Z.chicken(c, 330, gy + 50, 1.7, 1, peck=0.5 + 0.5 * math.sin(t * 7))
        else:
            hx, hy = pt(ki, 330, 800); Z.chicken(c, hx + (-20 if flip else 20), hy + 30, 1.1, -1 if flip else 1, ph=t * 20, beak=0.6)
    elif t < 12:
        off = (t - 6) * 160; Z.sky(c, off); Z.houses(c, off, gy); Z.ground(c, gy)
        x = lerp(220, 860, (t - 6) / 6); bob = abs(math.sin(t * 6)) * 16
        shadow(c, x, gy + 60, 170)
        ki = blit(c, "kofi_side_smug", x, gy + 60 - bob, 820, rot=3 * math.sin(t * 6))
        bx, by_ = pt(ki, 470, 740); w = 0.5 + 0.5 * math.sin(t * 14)
        c.ell(bx, by_, 46 + 6 * w, 40 + 6 * w, (244, 240, 228), ol=3)
        if t > 9: Z.chicken(c, bx + 4, by_ - 40, 0.9, 1, only_head=True, beak=0.3)
    elif t < 18:
        Z.sky(c, 80); Z.houses(c, 80, gy); Z.ground(c, gy)
        if t >= 12.2:
            ax = lerp(-260, 250, min(1, (t - 12.2) / 0.5)); m = Z.mouth_for([3], t)
            blit(c, "ama_front_surprised" if m > 0.5 else "ama_front_angry", ax, 1700, 900, rot=2 * math.sin(t * 25) * m); stall(c, ax, 1560)
            if t > 12.7: c.d.text((ax * 2 + 240, 1640), "!", font=ImageFont.truetype(Z.ANTON, 150 * 2), fill=(230, 40, 40), anchor="mm")
        fear = 3.0 * math.sin(t * 35) if (t < 13.8 or 14.4 < t < 16) else 0
        ki = blit(c, "kofi_front_scared", 730, 2330, 1500, rot=fear)
        hx, hy = pt(ki, *NECK); Z.chicken(c, hx + 6, hy + 40, 1.6, 1, only_head=True, beak=0.9 if t < 14.6 or t > 15 else 0.2)
        if t > 13.2: c.poly([(hx + 190, hy - 330), (hx + 215, hy - 270), (hx + 190, hy - 240), (hx + 165, hy - 270)], (120, 200, 255), ol=7)
    elif t < 24:
        off = (t - 18) * 700; Z.sky(c, off); Z.houses(c, off, gy); Z.ground(c, gy)
        hop = abs(math.sin(t * 13)) * 46; shadow(c, 700, gy + 60, 170 - hop * 0.6)
        blit(c, "kofi_side_scared", 700, gy + 60 - hop, 820, rot=-10 + 3 * math.sin(t * 13), sy=1.0 - 0.04 * math.cos(t * 13))
        for k in range(4): c.line([(60 + k * 40 + (t * 900) % 200, gy - 500 + k * 130), (260 + k * 40 + (t * 900) % 200, gy - 500 + k * 130)], 8, (255, 255, 255))
        Z.chicken(c, 200 + 40 * math.sin(t * 5), gy + 60 - 16 * abs(math.sin(t * 26)), 1.9, 1, ph=t * 26, beak=0.8)
        for k2 in range(5): c.ell(430 - ((t * 400 + k2 * 90) % 300), gy + 30, 24, 14, (222, 200, 170), ol=0)
    else:
        Z.sky(c, 0); Z.houses(c, 0, gy); Z.ground(c, gy); Z.tree(c, 640, gy + 20, 1.0)
        blit(c, "kofi_side_scared", 760, gy - 500, 560, rot=3 * math.sin(t * 22), flip=True)
        c.poly([(900, gy - 940), (920, gy - 890), (900, gy - 870), (880, gy - 890)], (120, 200, 255), ol=6)
        m = Z.mouth_for([6], t); ax = 330
        blit(c, "ama_front_angry" if m > 0.5 else "ama_front_neutral", ax, gy + 200, 880, rot=2 * math.sin(t * 25) * m)
        stall(c, ax, gy + 70); pot(c, ax + 120, gy + 30, 1.1)
        Z.chicken(c, 860, gy + 140, 1.9, -1, ph=0, peck=0.3 + 0.3 * math.sin(t * 6))
    return Z2.finish(c, t) if hasattr(Z2, "finish") else _finish(c, t)


def _finish(c, t):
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
