"""MINI AGRONOME « Mon potager » — Shorts de conseils, FR, voix off + bruitages, sans musique.
python src/potager_ep.py tomate|balcon|compost|insectes --tts | --still t out.png | out.mp4"""
import math, subprocess, sys, wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import sfx
from skit import Cv, lerp, W, H, FPS, SS
from seed_ep import bg, txt, pop, ease, motes, leaf, YEL, WH
from agro_ep import plant, finish, big, GREEN, RED
EP = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("tomate", "balcon", "compost", "insectes") else "tomate"
GY = 1500
EPS = {
 "tomate": dict(hook=("TOMATES QUI\nPOURRISSENT ?", "3 ERREURS À ÉVITER"), hv="Tes tomates pourrissent ? Voici trois erreurs à éviter.",
   tips=[("ERREUR 1", "ARROSER\nLES FEUILLES", "ARROSE AU PIED, LE MATIN", "leafwet", "Un : ne mouille pas les feuilles. Arrose au pied, de préférence le matin."),
         ("ERREUR 2", "ARROSER\nÀ-COUPS", "ARROSE RÉGULIÈREMENT", "crack", "Deux : un arrosage irrégulier. Les à-coups peuvent faire éclater ou pourrir les fruits."),
         ("ERREUR 3", "PAS DE\nTUTEUR", "TUTEURE TES PLANTS", "stake", "Trois : oublier le tuteur. Il garde les fruits loin du sol humide.")]),
 "balcon": dict(hook=("UN POTAGER\nSUR TON BALCON", "3 RÈGLES SIMPLES"), hv="Tu veux un potager sur ton balcon ? Voici trois règles.",
   tips=[("RÈGLE 1", "DU SOLEIL", "AU MOINS 6 HEURES", "sun", "Un : choisis un coin avec au moins six heures de soleil."),
         ("RÈGLE 2", "DES POTS\nPERCÉS", "L'EAU DOIT S'ÉCOULER", "pot", "Deux : des pots percés au fond, pour que l'eau s'écoule."),
         ("RÈGLE 3", "BON TERREAU", "ARROSE SOUVENT", "soil", "Trois : un bon terreau, et arrose souvent, car les pots sèchent vite.")]),
 "compost": dict(hook=("TON COMPOST\nMAISON", "GRATUIT · 3 GESTES"), hv="Du compost gratuit à la maison, en trois gestes.",
   tips=[("GESTE 1", "VERT + BRUN", "ÉPLUCHURES + FEUILLES SÈCHES", "layers", "Un : mélange des déchets verts, comme les épluchures, et des déchets bruns, comme les feuilles sèches."),
         ("GESTE 2", "GARDE\nHUMIDE", "COMME UNE ÉPONGE ESSORÉE", "humid", "Deux : garde le tas humide, comme une éponge essorée."),
         ("GESTE 3", "RETOURNE-LE", "PAS DE VIANDE, LAIT, HUILE", "turn", "Trois : retourne-le de temps en temps. Et évite la viande, le lait et l'huile.")]),
 "insectes": dict(hook=("DES INSECTES\nSUR TES PLANTS ?", "3 RÉFLEXES NATURELS"), hv="Des insectes sur tes plants ? Trois réflexes sans produit chimique.",
   tips=[("RÉFLEXE 1", "REGARDE\nDESSOUS", "INSPECTE LES FEUILLES", "inspect", "Un : inspecte le dessous des feuilles chaque matin."),
         ("RÉFLEXE 2", "ENLÈVE-LES", "À LA MAIN OU AU JET D'EAU", "bugs", "Deux : enlève-les à la main, ou avec un jet d'eau."),
         ("RÉFLEXE 3", "PLANTE\nDES FLEURS", "ELLES ATTIRENT LES ALLIÉS", "flowers", "Trois : plante des fleurs et des aromatiques, elles attirent les insectes utiles.")])}
E_ = EPS[EP]; TS = [4.8, 11.9, 19.0]; CTA = 26.1; TOTAL = 29.8
VOICES = [(0.3, E_["hv"], 1.0)] + [(TS[i] + 0.2, E_["tips"][i][4], 1.0) for i in range(3)] + [(CTA + 0.2, "Abonne-toi pour ton potager.", 1.0)]
SFX = [(0.2, "pop", .7)] + [(t, "whoosh", .6) for t in TS] + [(t + .3, "pop", .6) for t in TS] + [(CTA, "ding", .8)]
SKY = (130, 200, 245)


def drops(c, t, x0, x1, y0, y1, n=7, sp=1.1):
    for k in range(n):
        ph = (t * sp + k * 0.31) % 1; c.ell(x0 + (x1 - x0) * ((k * 0.37) % 1), y0 + (y1 - y0) * ph, 11, 17, (60, 140, 230), ol=0)


def xmark(c, x, y, r=120):
    c.line([(x - r, y - r), (x + r, y + r)], 34, RED); c.line([(x + r, y - r), (x - r, y + r)], 34, RED)


def ground(c): c.rect(0, GY, W, H, (112, 76, 44), ol=0); c.rect(0, GY, W, GY + 36, (86, 170, 70), ol=0)


def pot(c, x, y, s=1.0, soil=False):
    c.poly([(x - 170 * s, y - 150 * s), (x + 170 * s, y - 150 * s), (x + 120 * s, y + 130 * s), (x - 120 * s, y + 130 * s)], (200, 100, 60), ol=7)
    c.rect(x - 180 * s, y - 175 * s, x + 180 * s, y - 135 * s, (222, 124, 80), ol=7)
    if soil: c.rect(x - 160 * s, y - 135 * s, x + 160 * s, y - 100 * s, (70, 44, 26), ol=0)


def icon(kind, c, t, u):
    if kind == "leafwet":
        bg(c, SKY, (200, 235, 250)); ground(c); plant(c, 540, GY + 10, 600, t, True, sway=0.2); drops(c, t, 300, 780, 700, 1300, 10); xmark(c, 800, 900)
    elif kind == "crack":
        bg(c, (255, 225, 190), (240, 190, 150)); c.ell(540, 1000, 270, 250, (226, 60, 40), ol=10); c.ell(540, 760, 60, 30, (60, 160, 70), ol=6)
        c.line([(470, 860), (520, 960), (480, 1030), (545, 1120)], 14, (60, 20, 10)); c.line([(600, 880), (580, 960), (630, 1040)], 12, (60, 20, 10)); drops(c, t, 300, 780, 500, 1300, 6)
    elif kind == "stake":
        bg(c, SKY, (200, 235, 250)); ground(c); c.line([(640, GY), (640, GY - 780)], 22, (150, 100, 50)); plant(c, 540, GY + 10, 700, t, True, sway=0.1)
        for yy in (GY - 450, GY - 700): c.line([(540, yy), (640, yy)], 8, (230, 220, 200))
    elif kind == "sun":
        bg(c, (130, 200, 255), (220, 240, 255)); cx, cy = 540, 900
        for k in range(12):
            a = k * math.pi / 6 + t * 0.6; c.line([(cx + 260 * math.cos(a), cy + 260 * math.sin(a)), (cx + 380 * math.cos(a), cy + 380 * math.sin(a))], 26, (255, 200, 40))
        c.ell(cx, cy, 220, 220, (255, 216, 60), ol=10); pot(c, 540, 1500, 0.8, True); plant(c, 540, 1380, 240, t, False)
    elif kind == "pot":
        bg(c, (255, 235, 200), (240, 200, 150)); pot(c, 540, 1000, 1.4, True); plant(c, 540, 810, 220, t, False)
        c.ell(540, 1290, 36, 14, (30, 20, 10), ol=0); drops(c, t, 520, 560, 1290, 1600, 4, 0.9)
    elif kind == "soil":
        bg(c, (255, 235, 200), (240, 200, 150)); pot(c, 540, 1050, 1.4, True); plant(c, 540, 860, 260, t, False); drops(c, t, 400, 680, 450, 790, 8)
    elif kind == "layers":
        bg(c, (210, 190, 150), (170, 140, 100)); c.rect(240, 700, 840, 1500, (120, 90, 60), ol=10)
        for k in range(8): c.rect(250, 710 + k * 98, 830, 800 + k * 98, [(90, 170, 70), (140, 100, 60)][k % 2], ol=0)
    elif kind == "humid":
        bg(c, (210, 190, 150), (170, 140, 100)); c.rect(240, 900, 840, 1500, (120, 90, 60), ol=10); c.rect(250, 910, 830, 1490, (90, 60, 40), ol=0); drops(c, t, 300, 780, 500, 1300, 9)
        c.ell(540, 760, 250, 110, (240, 210, 90), ol=8)
        for k in range(6): c.ell(380 + k * 65, 760 + 20 * math.sin(k * 2), 22, 16, (200, 170, 60), ol=0)
    elif kind == "turn":
        bg(c, (210, 190, 150), (170, 140, 100)); c.rect(240, 900, 840, 1500, (120, 90, 60), ol=10); c.rect(250, 910, 830, 1490, (90, 60, 40), ol=0)
        a0 = t * 2.5
        for k in range(24): a = a0 + k * 0.26; c.line([(540 + 220 * math.cos(a), 760 + 220 * math.sin(a) * 0.6), (540 + 220 * math.cos(a + .26), 760 + 220 * math.sin(a + .26) * 0.6)], 30, (255, 220, 80))
    elif kind == "inspect":
        bg(c, (150, 210, 120), (90, 170, 90)); leaf(c, 120, 1350, math.radians(-30), 900, 240, (60, 170, 70), 0.1)
        c.ell(640, 960, 230, 230, (255, 255, 255), ol=12); c.line([(800, 1120), (940, 1280)], 36, (80, 60, 40))
        for k in range(4): c.ell(580 + 70 * k, 930 + 40 * math.sin(k * 2 + t * 2), 20, 14, (40, 30, 20), ol=0)
    elif kind == "bugs":
        bg(c, (150, 210, 120), (90, 170, 90)); leaf(c, 120, 1350, math.radians(-30), 900, 240, (60, 170, 70), 0.1)
        for k in range(7):
            ph = (t * 0.35 + k * 0.11) % 1; c.ell(380 + k * 70 + ph * 500, 1000 - 60 * math.sin(k) - ph * 500, 20, 14, (40, 30, 20), ol=0)
        drops(c, t, 250, 750, 500, 1100, 10, 1.6)
    elif kind == "flowers":
        bg(c, (150, 210, 245), (210, 240, 250)); ground(c)
        for k, (x, h, col) in enumerate(((220, 420, (240, 90, 140)), (440, 560, (255, 200, 40)), (660, 460, (170, 110, 230)), (860, 600, (255, 140, 60)))):
            c.line([(x, GY), (x + 6 * math.sin(t * 2 + k), GY - h)], 16, (70, 160, 70))
            for a in range(8): ang = a * math.pi / 4; c.ell(x + 6 * math.sin(t * 2 + k) + 62 * math.cos(ang), GY - h + 62 * math.sin(ang), 38, 38, col, ol=5)
            c.ell(x + 6 * math.sin(t * 2 + k), GY - h, 34, 34, (110, 60, 20), ol=5)


def frame(t):
    c = Cv(); over = []
    if t < TS[0]:
        bg(c, (30, 110, 60), (14, 60, 40)); motes(c, t, (200, 255, 200)); ground(c)
        for k, x in enumerate((240, 540, 840)): plant(c, x, GY + 10, (420 + 90 * (k % 2)) * ease((t - .2 - k * .2) / 1.0) + 1, t, False, sway=math.sin(t * 1.5 + k) * 0.3)
        big(over, E_["hook"][0], 540, 340, 130, pop(t, 0.3), YEL); big(over, E_["hook"][1], 540, 1700, 90, pop(t, 2.2))
    elif t < CTA:
        i = 0 if t < TS[1] else 1 if t < TS[2] else 2; lab, title, sub, ic, _ = E_["tips"][i]; u = t - TS[i]
        icon(ic, c, t, u)
        big(over, lab, 540, 160, 90, pop(t, TS[i] + 0.1), RED if "ERREUR" in lab else GREEN); big(over, title, 540, 330, 120 if "\n" in title else 130, pop(t, TS[i] + 0.3), YEL); big(over, sub, 540, 1740, 70, pop(t, TS[i] + 2.2), WH)
        if ic == "sun": big(over, "6 H", 540, 900, 160, pop(t, TS[i] + 1.0), (120, 70, 0))
    else:
        bg(c, (20, 110, 120), (10, 50, 70)); motes(c, t, (180, 255, 240), 26)
        big(over, "TON POTAGER\nCOMMENCE ICI", 540, 560, 130, pop(t, CTA + 0.1), YEL); over.append(("btn", 540, 1300, 1 + 0.04 * math.sin(t * 8)))
    return finish(c, over)


def tts():
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro("/home/claude/models/kokoro-v1.0.int8.onnx", "/home/claude/models/voices-v1.0.bin")
    for i, (t, s, sp) in enumerate(VOICES):
        a, sr = k.create(s, voice="ff_siwis", speed=sp, lang="fr-fr"); sf.write(f"/tmp/pg{EP}_raw{i}.wav", a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"/tmp/pg{EP}_raw{i}.wav", "-ar", "24000", "-ac", "1", f"/tmp/pg{EP}_{i}.wav"], check=True)
        nxt = VOICES[i + 1][0] if i + 1 < len(VOICES) else TOTAL
        print(i, "from", t, "to", round(t + len(a) / sr, 2), "OK" if t + len(a) / sr < nxt - .1 else "OVERLAP")


def audio(out):
    a = sfx.mix(SFX, TOTAL)[: int(TOTAL * sfx.SR)] * 0.4
    for i, v in enumerate(VOICES):
        with wave.open(f"/tmp/pg{EP}_{i}.wav") as w:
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
