"""Bible visuelle de PIP (personnage rond, sans bouche détaillée) : face, profil, dos, 6 expressions, palette."""
import asyncio
from pathlib import Path
OUT = Path(__file__).parent.parent / "bible"; OL = "#2a1710"; SW = 6
PAL = {"corps": "#ff8a1f", "ventre": "#ffe3b8", "pieds/bras": "#e06a0a", "joues": "#ff6f7d", "contour": OL, "yeux": "#ffffff"}
def E(x, y, rx, ry, f, sw=SW, rot=0): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{OL if sw else "none"}" stroke-width="{sw}" transform="rotate({rot} {x} {y})"/>'
def L(d, w=SW, c=OL): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def P(d, f, sw=SW): return f'<path d="{d}" fill="{f}" stroke="{OL}" stroke-width="{sw}" stroke-linejoin="round"/>'

def eye(x, y, ex, sd=1, s=1.0):
    r = []
    if ex == "happy": return L(f"M{x-28} {y+8} Q{x} {y-30} {x+28} {y+8}", 9)
    if ex == "sleepy": return L(f"M{x-28} {y} Q{x} {y+16} {x+28} {y}", 8)
    w, h = (36, 46) if ex != "panic" else (42, 54)
    r.append(E(x, y, w*s, h*s, "#fff", 5))
    px, py = {"smug": (8, 8), "panic": (0, 0), "sad": (0, 10)}.get(ex, (6, 4)); pr = 9 if ex == "panic" else 15
    r.append(E(x+px*sd, y+py, pr, pr, OL, 0)); r.append(E(x+px*sd+4, y+py-5, 4, 4, "#fff", 0))
    if ex == "smug": r.append(f'<clipPath id="c{x}{y}"><ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}"/></clipPath><rect x="{x-w}" y="{y-h}" width="{2*w}" height="{h*0.95}" fill="#ff8a1f" clip-path="url(#c{x}{y})"/>' + L(f"M{x-w} {y-h*0.05} L{x+w} {y-h*0.05}", 6))
    return "".join(r)

def brow(x, ex, y, sd):
    a = {"neutral": (0, 0), "happy": (-6, -6), "panic": (-16, -16), "sad": (-14*sd*-1, 14*sd*-1), "smug": (6, -6), "sleepy": (4, 4)}[ex]
    if ex == "sad": return L(f"M{x-26} {y-sd*0+10*sd} L{x+26} {y-10*sd}", 8)
    if ex == "smug": return L(f"M{x-26} {y} L{x+26} {y-12*sd}", 8)
    return L(f"M{x-26} {y+a[0]*0.3} L{x+26} {y+a[1]*0.3}", 8)

def mouth(x, y, ex):
    return {"neutral": L(f"M{x-18} {y} Q{x} {y+8} {x+18} {y}", 6), "happy": P(f"M{x-30} {y-6} Q{x} {y+44} {x+30} {y-6}Z", "#7a1f2a", 5),
            "panic": E(x, y+10, 18, 26, "#7a1f2a", 5), "sad": L(f"M{x-24} {y+14} Q{x} {y-10} {x+24} {y+14}", 7),
            "smug": L(f"M{x-22} {y+4} Q{x+6} {y+12} {x+28} {y-12}", 7), "sleepy": E(x, y+6, 8, 9, "#7a1f2a", 4)}[ex]

def fig(view, ex):
    s = [E(200, 478, 150, 14, "#00000018", 0)]
    if view == "front":
        s += [E(142, 450, 42, 24, PAL["pieds/bras"]), E(258, 450, 42, 24, PAL["pieds/bras"])]
        s += [E(52, 330, 24, 40, PAL["pieds/bras"], rot=18), E(348, 330, 24, 40, PAL["pieds/bras"], rot=-18)]
        s += [E(200, 300, 150, 158, PAL["corps"]), E(200, 350, 92, 92, PAL["ventre"], 0)]
        s += [L("M170 148 Q160 100 140 92", 8), L("M200 144 Q200 90 200 78", 8), L("M230 148 Q242 100 262 92", 8)]
        s += [E(112, 330, 20, 12, PAL["joues"], 0), E(288, 330, 20, 12, PAL["joues"], 0)] if ex != "panic" else []
        s += [eye(150, 260, ex, -1), eye(250, 260, ex, 1), brow(150, ex, 195, -1), brow(250, ex, 195, 1), mouth(200, 322, ex)]
        if ex == "panic": s.append(P("M318 210 q18 28 0 42 q-18 -14 0 -42Z", "#8fd0ff", 4))
        if ex == "sad": s.append(P("M178 308 q10 20 0 30 q-10 -10 0 -30Z", "#8fd0ff", 3))
        if ex == "sleepy": s.append(f'<text x="310" y="170" font-family="Anton,Impact" font-size="56" fill="#2a1710">Z z</text>')
    elif view == "side":
        s += [E(210, 452, 52, 24, PAL["pieds/bras"])]
        s += [E(230, 300, 110, 158, PAL["corps"]), E(272, 350, 54, 80, PAL["ventre"], 0)]
        s += [L("M215 148 Q205 100 185 92", 8), L("M240 144 Q245 90 250 78", 8)]
        s += [E(205, 335, 24, 44, PAL["pieds/bras"], rot=-10), E(300, 330, 12, 10, PAL["joues"], 0)]
        s += [eye(292, 262, ex, 1, 0.9), brow(292, ex, 198, 1), mouth(318, 326, ex)]
    else:
        s += [E(142, 450, 42, 24, PAL["pieds/bras"]), E(258, 450, 42, 24, PAL["pieds/bras"])]
        s += [E(52, 330, 24, 40, PAL["pieds/bras"], rot=18), E(348, 330, 24, 40, PAL["pieds/bras"], rot=-18)]
        s += [E(200, 300, 150, 158, PAL["corps"]), E(200, 440, 22, 18, PAL["pieds/bras"])]
        s += [L("M170 148 Q160 100 140 92", 8), L("M200 144 Q200 90 200 78", 8), L("M230 148 Q242 100 262 92", 8)]
    return "".join(s)

def sheet():
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2340 1180" width="2340" height="1180"><rect width="2340" height="1180" fill="#fff6e0"/>',
         '<text x="50" y="80" font-family="Anton, Impact" font-size="64" fill="#2a1710">PIP</text>',
         '<text x="50" y="122" font-family="Arial" font-size="28" fill="#5a3a24">Le héros de la série « Pip » · boule orange, 3 mèches, pas de bouche détaillée · même forme dans toutes les vues</text>']
    for i, v in enumerate(["front", "side", "back"]):
        p.append(f'<g transform="translate({40+i*410} 190)"><rect width="400" height="920" rx="18" fill="#fff" stroke="#e0c9a0" stroke-width="3"/><g transform="translate(0 200) scale(1)">{fig(v,"neutral")}</g><text x="200" y="860" text-anchor="middle" font-family="Arial" font-size="26" fill="#5a3a24">{["FACE","PROFIL","DOS"][i]}</text></g>')
    for i, e in enumerate(["neutral", "happy", "panic", "sad", "smug", "sleepy"]):
        gx, gy = 1330 + (i % 3) * 330, 190 + (i // 3) * 340
        p.append(f'<g transform="translate({gx} {gy})"><rect width="310" height="310" rx="16" fill="#fff" stroke="#e0c9a0" stroke-width="3"/><g transform="translate(48 8) scale(0.55)">{fig("front", e)}</g><text x="155" y="302" text-anchor="middle" font-family="Arial" font-size="22" fill="#5a3a24">{e}</text></g>')
    p.append('<text x="1330" y="880" font-family="Arial" font-size="24" fill="#5a3a24">PALETTE</text>')
    for i, (n, c) in enumerate(PAL.items()):
        x, y = 1330 + (i % 3) * 330, 900 + (i // 3) * 80
        p.append(f'<rect x="{x}" y="{y}" width="48" height="48" rx="8" fill="{c}" stroke="#2a1710" stroke-width="3"/><text x="{x+58}" y="{y+22}" font-family="Arial" font-size="18">{n}</text><text x="{x+58}" y="{y+42}" font-family="Arial" font-size="15" fill="#6a4a30">{c}</text>')
    return "".join(p) + "</svg>"

async def main():
    from playwright.async_api import async_playwright
    OUT.mkdir(exist_ok=True); (OUT / "pip.svg").write_text(sheet(), encoding="utf-8")
    async with async_playwright() as pw:
        b = await pw.chromium.launch(); pg = await b.new_page(viewport={"width": 2340, "height": 1180})
        await pg.goto("file://" + str(OUT / "pip.svg")); await pg.screenshot(path=str(OUT / "pip.png")); await b.close()
if __name__ == "__main__": asyncio.run(main())
