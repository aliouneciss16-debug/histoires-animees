"""Bible visuelle THE ZIGZAG STORIES : rig SVG paramétrique (même personnage = mêmes proportions/couleurs/visages dans toutes les vues).
python src/bible.py  -> bible/<perso>.svg|png (fiche), bible/lineup.png, bible/palette.json
Style : cartoon 2D africain, aplats + contour brun foncé, couleurs échantillonnées sur la bible d'origine."""
import json, math
from pathlib import Path

OUT = Path(__file__).parent.parent / "bible"
OL = "#2a1710"; SW = 5
WHITE = "#ffffff"


def E(cx, cy, rx, ry, fill, sw=SW, extra=""):
    col = "#f0b400" if "stroke=" in extra else (OL if sw else "none")
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{col}" stroke-width="{sw}"/>'
def P(d, fill, sw=SW, extra=""): return f'<path d="{d}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
def R(x, y, w, h, r, fill, sw=SW): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{OL if sw else "none"}" stroke-width="{sw}"/>'
def Ln(d, w=SW, col=OL): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


_cid = 0


def shade(hexc, k):
    c = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v * k))) for v in c)


# ---------- fiche technique des 5 personnages ----------
C = {
 "kofi": dict(label="KOFI", role="The Trouble Maker", age=22, quote="Relax! I have a plan!", skin="#bd6621", hair="#140a04",
   pal={"skin": "#bd6621", "hair": "#140a04", "chemise": "#44a337", "t-shirt": "#fefefd", "pantalon": "#754c23", "sandales": "#2f1a0c", "bracelet": "#2aa6a0"},
   head=(200, 175, 96, 104), sh_y=300, sh_w=104, hip_y=500, hip_w=84, ankle_y=818, leg_w=58, arm_w=38, heads="4.3 têtes · mince, un peu dégingandé"),
 "ama": dict(label="AUNTIE AMA", role="The Neighborhood Detective", age=48, quote="I saw everything!", skin="#9a4a22", hair="#7a3f86",
   pal={"skin": "#9a4a22", "foulard": "#8a4a9e", "robe": "#fdc708", "fleurs": "#b7609e", "centre fleur": "#ffd93a", "créoles": "#f0b400", "sandales": "#2f1a0c"},
   head=(200, 215, 108, 106), sh_y=345, sh_w=140, hip_y=560, hip_w=170, ankle_y=818, leg_w=56, arm_w=46, heads="3.9 têtes · forte, imposante"),
 "tunde": dict(label="TUNDE", role="The Clever Teenager", age=16, quote="That makes no sense!", skin="#d57529", hair="#050302",
   pal={"skin": "#d57529", "hair": "#050302", "t-shirt": "#156ec8", "bande": "#cfe3f5", "short": "#3a393d", "chaussettes": "#ffffff", "baskets": "#2f6fd0"},
   head=(200, 150, 90, 98), sh_y=272, sh_w=98, hip_y=480, hip_w=80, ankle_y=818, leg_w=48, arm_w=36, heads="4.5 têtes · adolescent élancé"),
 "baba": dict(label="UNCLE BABA", role="The Shopkeeper", age=55, quote="Cash first, my friend!", skin="#b36325", hair="#8d8d92",
   pal={"skin": "#b36325", "casquette": "#fdd99d", "chemise rayée": "#8fa9d6", "rayure claire": "#f9edd2", "tablier": "#fee8c4", "pantalon": "#8a6130", "moustache": "#1c1e21", "sandales": "#3a2a1c"},
   head=(200, 150, 96, 100), sh_y=285, sh_w=112, hip_y=500, hip_w=96, ankle_y=818, leg_w=54, arm_w=40, heads="4.6 têtes · carrure moyenne"),
 "zara": dict(label="ZARA", role="The Sensible Neighbor", age=24, quote="Can you people be serious?", skin="#b14920", hair="#0b1a1e",
   pal={"skin": "#b14920", "tresses": "#0b1a1e", "reflet tresses": "#1f5560", "haut": "#fb6b0e", "jupe": "#2b2a36", "créoles": "#f0b400", "ballerines": "#202d43"},
   head=(200, 118, 84, 96), sh_y=232, sh_w=92, hip_y=450, hip_w=88, ankle_y=818, leg_w=40, arm_w=30, heads="5.3 têtes · grande et élancée"),
}
EXPR = ["neutral", "happy", "surprised", "angry", "scared", "smug"]


# ---------- visage ----------
def face(k, ex, view="front"):
    c = C[k]; cx, cy, rx, ry = c["head"]; s = []
    sk = c["skin"]; lidded = k in ("ama", "baba"); lash = k == "zara"
    if view == "side":
        ex_ = cx + rx * 0.42
        s.append(E(ex_, cy - ry * 0.05, 20, 24 if ex in ("surprised", "scared") else 18, WHITE, 4)); s.append(E(ex_ + 7, cy - ry * 0.03, 8, 8, OL, 0))
        if lidded or ex in ("smug", "angry"): s.append(P(f"M{ex_ - 22} {cy - ry * 0.1} L{ex_ + 22} {cy - ry * 0.1} L{ex_ + 22} {cy - ry * 0.3} L{ex_ - 22} {cy - ry * 0.3}Z", sk, 0))
        s.append(Ln(f"M{ex_ - 22} {cy - ry * 0.1} L{ex_ + 22} {cy - ry * 0.1}", 5)) if (lidded or ex in ("smug", "angry")) else None
        by = {"angry": -18, "surprised": -34, "scared": -30}.get(ex, -26)
        s.append(Ln(f"M{ex_ - 24} {cy - ry * 0.05 + by} L{ex_ + 26} {cy - ry * 0.05 + by + (8 if ex == 'angry' else -3)}", 9))
        my = cy + ry * 0.52; mx = cx + rx * 0.55
        s.append({"happy": Ln(f"M{mx - 30} {my - 4} Q{mx} {my + 22} {mx + 22} {my - 6}", 6), "surprised": E(mx, my + 4, 12, 18, "#6e1f2a", 5), "scared": Ln(f"M{mx - 28} {my + 8} Q{mx - 6} {my - 8} {mx + 20} {my + 6}", 6),
                  "angry": Ln(f"M{mx - 26} {my + 8} Q{mx} {my - 6} {mx + 20} {my + 6}", 6), "smug": Ln(f"M{mx - 26} {my} Q{mx - 4} {my + 8} {mx + 22} {my - 10}", 6)}.get(ex, Ln(f"M{mx - 24} {my} L{mx + 18} {my}", 6)))
        return "".join(x for x in s if x)
    dx = rx * 0.45; ey = cy - ry * 0.02
    big = {"surprised": 1.35, "scared": 1.3}.get(ex, 1.0)
    for sd in (-1, 1):
        x = cx + sd * dx; w, h = 26 * (1.12 if k in ("kofi", "tunde") else 1.0) * big, 33 * (1.12 if k in ("kofi", "tunde") else 0.95) * big
        s.append(E(x, ey, w, h, WHITE, 4.5))
        look = {"smug": sd * 0 + 6, "scared": 0, "angry": -sd * 2}.get(ex, 4)
        s.append(E(x + look, ey + 6, 11 if ex != "scared" else 7, 12 if ex != "scared" else 7, OL, 0)); s.append(E(x + look + 3, ey + 1, 3.5, 3.5, WHITE, 0))
        lid = {"neutral": 0.38 if lidded else 0, "happy": 0.12 if lidded else 0, "angry": 0.42, "smug": 0.52, "surprised": 0, "scared": 0}[ex]
        if lid > 0:
            global _cid; _cid += 1
            s.append(f'<clipPath id="cl{_cid}"><ellipse cx="{x}" cy="{ey}" rx="{w}" ry="{h}"/></clipPath><g clip-path="url(#cl{_cid})">')
            s.append(P(f"M{x - w - 3} {ey - h - 2} L{x + w + 3} {ey - h - 2} L{x + w + 3} {ey - h + 2 * h * lid} Q{x} {ey - h + 2 * h * lid + 6 * (1 if ex != 'angry' else -1)} {x - w - 3} {ey - h + 2 * h * lid}Z", sk, 0)); s.append("</g>")
            s.append(Ln(f"M{x - w} {ey - h + 2 * h * lid} Q{x} {ey - h + 2 * h * lid + 5} {x + w} {ey - h + 2 * h * lid}", 5))
        if lash: s.append(Ln(f"M{x - w} {ey - 4} Q{x} {ey - h - 8} {x + w + 2} {ey - 6}", 8)); s.append(Ln(f"M{x + sd * w} {ey - 6} l{sd * 12} -9", 5))
        bw = 40; byy = ey - h - 14 - {"surprised": 14, "scared": 8, "happy": 4}.get(ex, 0)
        tilt = {"angry": (-sd * 0 + 12, -12), "scared": (-10, 10), "smug": (4, -8), "happy": (-4, -4), "neutral": (0, 0), "surprised": (-4, -4)}[ex]
        a, b = (tilt[0], tilt[1]) if sd > 0 else (tilt[1], tilt[0])
        if ex == "angry": a, b = (-12, 14) if sd > 0 else (14, -12) if False else ((-12, 14) if sd > 0 else (14, -12))
        s.append(Ln(f"M{x - bw / 2} {byy + (a if sd < 0 else b) * 0.7} L{x + bw / 2} {byy + (b if sd < 0 else a) * 0.7}", 9 if k != "zara" else 6))
    s.append(P(f"M{cx - 9} {cy + 20} Q{cx} {cy + 34} {cx + 9} {cy + 20}", shade(sk, 0.8), 3.5))
    my = cy + ry * 0.55
    m = {"neutral": Ln(f"M{cx - 26} {my} Q{cx} {my + 6} {cx + 26} {my}", 6), "happy": P(f"M{cx - 44} {my - 8} Q{cx} {my + 52} {cx + 44} {my - 8}Z", "#7a1f2a", 5) + P(f"M{cx - 36} {my - 6} L{cx + 36} {my - 6} Q{cx} {my + 8} {cx - 36} {my - 6}Z", WHITE, 0),
         "surprised": E(cx, my + 10, 22, 32, "#6e1f2a", 5), "angry": Ln(f"M{cx - 34} {my + 14} Q{cx} {my - 8} {cx + 34} {my + 14}", 7),
         "scared": P(f"M{cx - 34} {my + 14} Q{cx} {my - 12} {cx + 34} {my + 14} Q{cx} {my + 30} {cx - 34} {my + 14}Z", "#6e1f2a", 5),
         "smug": Ln(f"M{cx - 32} {my + 4} Q{cx + 4} {my + 14} {cx + 36} {my - 14}", 7)}[ex]
    s.append(m)
    if k == "baba":
        s.append(P(f"M{cx - 52} {cy + 26} Q{cx - 26} {cy + 8} {cx} {cy + 24} Q{cx + 26} {cy + 8} {cx + 52} {cy + 26} Q{cx + 30} {cy + 52} {cx} {cy + 40} Q{cx - 30} {cy + 52} {cx - 52} {cy + 26}Z", "#1c1e21", 3))
    if ex == "scared": s.append(P(f"M{cx + rx * 0.95} {cy - ry * 0.5} q14 22 0 34 q-14 -12 0 -34Z", "#8fd0ff", 3.5))
    return "".join(s)


# ---------- cheveux / couvre-chef ----------
def hair_front(k):
    c = C[k]; cx, cy, rx, ry = c["head"]; h = c["hair"]; s = []
    if k in ("kofi", "tunde"):
        top = cy - ry
        pts = [(cx + math.cos(math.radians(a)) * (rx * 0.94), cy - 8 + math.sin(math.radians(a)) * (ry * 0.96)) for a in range(188, 353, 14)]
        s.append(E(cx, cy - ry * 0.55, rx * 0.9, ry * 0.5, h, 0))
        for (x, y) in pts: s.append(E(x, y, 22 if k == "kofi" else 19, 22 if k == "kofi" else 19, h, 0))
        s.append(P(f"M{cx - rx * 0.88} {cy - ry * 0.1} Q{cx - rx * 0.5} {cy - ry * 0.52} {cx} {cy - ry * 0.46} Q{cx + rx * 0.5} {cy - ry * 0.52} {cx + rx * 0.88} {cy - ry * 0.1} L{cx + rx * 0.9} {cy - ry * 0.45} Q{cx} {cy - ry * 1.15} {cx - rx * 0.9} {cy - ry * 0.45}Z", h, 0))
    elif k == "ama":
        wrap = C[k]["pal"]["foulard"]
        s.append(P(f"M{cx - rx * 1.02} {cy - ry * 0.1} Q{cx - rx * 1.15} {cy - ry * 1.0} {cx} {cy - ry * 1.18} Q{cx + rx * 1.15} {cy - ry * 1.0} {cx + rx * 1.02} {cy - ry * 0.1} Q{cx + rx * 0.5} {cy - ry * 0.62} {cx} {cy - ry * 0.55} Q{cx - rx * 0.5} {cy - ry * 0.62} {cx - rx * 1.02} {cy - ry * 0.1}Z", wrap, SW))
        for i in range(-2, 3): s.append(Ln(f"M{cx + i * 30} {cy - ry * 1.12 + abs(i) * 6} Q{cx + i * 36} {cy - ry * 0.8} {cx + i * 44} {cy - ry * 0.6}", 3.5, shade(wrap, 0.7)))
        bx, by = cx + rx * 0.72, cy - ry * 1.12
        s.append(P(f"M{bx} {by} Q{bx + 70} {by - 66} {bx + 82} {by - 6} Q{bx + 70} {by + 50} {bx} {by}Z", wrap, SW)); s.append(P(f"M{bx} {by} Q{bx - 60} {by - 76} {bx - 72} {by - 10} Q{bx - 60} {by + 40} {bx} {by}Z", shade(wrap, 1.12), SW)); s.append(E(bx, by, 17, 17, shade(wrap, 0.85), SW))
    elif k == "baba":
        cap = c["pal"]["casquette"]
        s.append(P(f"M{cx - rx * 1.0} {cy - ry * 0.15} Q{cx - rx * 1.1} {cy - ry * 0.95} {cx - 10} {cy - ry * 1.1} Q{cx + rx * 1.1} {cy - ry * 1.0} {cx + rx * 1.02} {cy - ry * 0.2} Q{cx} {cy - ry * 0.45} {cx - rx} {cy - ry * 0.15}Z", cap, SW))
        s.append(P(f"M{cx - rx * 1.0} {cy - ry * 0.18} Q{cx - rx * 1.5} {cy - ry * 0.05} {cx - rx * 1.2} {cy + ry * 0.1} Q{cx - rx * 0.6} {cy - ry * 0.1} {cx - rx * 0.2} {cy - ry * 0.32}Z", shade(cap, 0.9), SW))
        s.append(E(cx - 2, cy - ry * 1.12, 12, 8, shade(cap, 0.9), SW))
    elif k == "zara":
        s.append(P(f"M{cx - rx * 1.02} {cy + 6} Q{cx - rx * 1.15} {cy - ry * 1.0} {cx} {cy - ry * 1.08} Q{cx + rx * 1.15} {cy - ry * 1.0} {cx + rx * 1.02} {cy + 6} Q{cx + rx * 0.5} {cy - ry * 0.55} {cx} {cy - ry * 0.5} Q{cx - rx * 0.5} {cy - ry * 0.55} {cx - rx * 1.02} {cy + 6}Z", h, SW))
    return "".join(s)


def braids(k, view):
    cx, cy, rx, ry = C[k]["head"]; s = []
    if view == "front":
        for sd in (-1, 1):
            for i in range(4):
                x0 = cx + sd * (rx * 0.98 + i * 11); s.append(Ln(f"M{x0} {cy - 4} Q{x0 + sd * 14} {cy + 150} {x0 + sd * 6 - sd * i * 4} {cy + 340 + i * 14}", 14, C[k]["hair"])); s.append(Ln(f"M{x0 - sd * 3} {cy + 20} Q{x0 + sd * 12} {cy + 150} {x0 + sd * 3 - sd * i * 4} {cy + 330 + i * 14}", 3, C[k]["pal"]["reflet tresses"]))
    else:
        for i in range(-5, 6): s.append(Ln(f"M{cx + i * 15} {cy - ry * 0.5} Q{cx + i * 18} {cy + 160} {cx + i * 14} {cy + 380 - abs(i) * 8}", 15, C[k]["hair"])); s.append(Ln(f"M{cx + i * 15 - 3} {cy} Q{cx + i * 18} {cy + 160} {cx + i * 14 - 3} {cy + 370 - abs(i) * 8}", 3, C[k]["pal"]["reflet tresses"]))
    return "".join(s)


# ---------- corps ----------
def body(k, view):
    c = C[k]; cx = 200; sk = c["skin"]; sy, sw_, hy, hw, ay, lw, aw = c["sh_y"], c["sh_w"], c["hip_y"], c["hip_w"], c["ankle_y"], c["leg_w"], c["arm_w"]
    s = []
    if view == "front": s.append(E(cx, 862, 150, 16, "#00000022", 0))
    # jambes
    legc = c["pal"].get("pantalon") if k in ("kofi","baba") else sk
    lt = {"ama": 640, "zara": 640}.get(k, hy)
    for sd in (-1, 1):
        x = cx + sd * hw * 0.42
        s.append(P(f"M{x - lw / 2} {lt - 10} L{x - lw / 2 + 4} {ay} L{x + lw / 2 - 4} {ay} L{x + lw / 2} {lt - 10}Z", legc, SW))
        if k == "tunde":
            s.append(P(f"M{x - lw / 2 + 3} {ay - 90} L{x - lw / 2 + 4} {ay} L{x + lw / 2 - 4} {ay} L{x + lw / 2 - 3} {ay - 90}Z", "#fff", SW))
        shoe = c["pal"].get("sandales") or c["pal"].get("baskets") or c["pal"].get("ballerines")
        fx = x + (sd * 6 if view == "front" else 0)
        s.append(P(f"M{x - lw / 2 - 4} {ay - 6} L{x + lw / 2 + 4} {ay - 6} L{x + lw / 2 + 4 + (sd*10 if view=='front' else 22)} {ay + 30} Q{x + lw / 2 + 8} {ay + 46} {x} {ay + 46} L{x - lw / 2 - 12} {ay + 46} Q{x - lw / 2 - 12} {ay + 20} {x - lw / 2 - 4} {ay - 6}Z", shoe, SW))
        if k == "tunde": s.append(Ln(f"M{x - lw / 2 - 4} {ay + 38} L{fx + sd * 28} {ay + 38}", 9, "#ffffff"))
    # torse
    if k == "kofi":
        s.append(P(f"M{cx - hw} {hy - 20} L{cx - hw - 6} {hy + 130} L{cx - 6} {hy + 130} L{cx} {hy - 20}Z", c["pal"]["pantalon"], SW)); s.append(P(f"M{cx + hw} {hy - 20} L{cx + hw + 6} {hy + 130} L{cx + 6} {hy + 130} L{cx} {hy - 20}Z", c["pal"]["pantalon"], SW))
        s.append(P(f"M{cx - hw - 6} {hy + 60} h-24 v56 h24Z", shade(c["pal"]["pantalon"], 0.88), SW)); s.append(P(f"M{cx + hw + 6} {hy + 60} h24 v56 h-24Z", shade(c["pal"]["pantalon"], 0.88), SW))
        s.append(P(f"M{cx - sw_} {sy} Q{cx} {sy - 22} {cx + sw_} {sy} L{cx + hw} {hy + 4} L{cx - hw} {hy + 4}Z", WHITE if view == "front" else c["pal"]["chemise"], SW))
        if view == "front":
            s.append(P(f"M{cx - sw_ - 6} {sy - 4} L{cx - 18} {sy - 18} L{cx - 30} {hy + 6} L{cx - hw - 8} {hy + 6}Z", c["pal"]["chemise"], SW)); s.append(P(f"M{cx + sw_ + 6} {sy - 4} L{cx + 18} {sy - 18} L{cx + 30} {hy + 6} L{cx + hw + 8} {hy + 6}Z", c["pal"]["chemise"], SW))
    elif k == "tunde":
        s.append(P(f"M{cx - hw - 4} {hy - 18} L{cx - hw - 12} {hy + 120} L{cx - 4} {hy + 120} L{cx} {hy - 18}Z", c["pal"]["short"], SW)); s.append(P(f"M{cx + hw + 4} {hy - 18} L{cx + hw + 12} {hy + 120} L{cx + 4} {hy + 120} L{cx} {hy - 18}Z", c["pal"]["short"], SW))
        s.append(P(f"M{cx - sw_} {sy} Q{cx} {sy - 20} {cx + sw_} {sy} L{cx + hw + 6} {hy} L{cx - hw - 6} {hy}Z", c["pal"]["t-shirt"], SW))
        s.append(P(f"M{cx - sw_ + 8} {sy + 58} L{cx + sw_ - 8} {sy + 58} L{cx + sw_ - 12} {sy + 84} L{cx - sw_ + 12} {sy + 84}Z", c["pal"]["bande"], 0))
    elif k == "ama":
        s.append(P(f"M{cx - sw_} {sy} Q{cx} {sy - 28} {cx + sw_} {sy} Q{cx + hw + 40} {hy + 30} {cx + hw + 24} 650 L{cx - hw - 24} 650 Q{cx - hw - 40} {hy + 30} {cx - sw_} {sy}Z", c["pal"]["robe"], SW))
        import random; rnd = random.Random(7)
        for i in range(22):
            fx_, fy_ = cx + rnd.uniform(-1, 1) * 140, rnd.uniform(sy + 40, 620)
            if abs(fx_ - cx) < 80 + (fy_ - sy) * 0.38:
                for a in range(0, 360, 72): s.append(E(fx_ + math.cos(math.radians(a)) * 12, fy_ + math.sin(math.radians(a)) * 12, 11, 11, c["pal"]["fleurs"], 0))
                s.append(E(fx_, fy_, 7, 7, c["pal"]["centre fleur"], 0))
    elif k == "baba":
        s.append(P(f"M{cx - hw - 4} {hy - 18} L{cx - hw - 6} {ay - 30} L{cx - 4} {ay - 30} L{cx} {hy - 18}Z", c["pal"]["pantalon"], 0))
        s.append(P(f"M{cx - sw_} {sy} Q{cx} {sy - 22} {cx + sw_} {sy} L{cx + hw + 4} {hy} L{cx - hw - 4} {hy}Z", c["pal"]["chemise rayée"], SW))
        for i in range(-5, 6): s.append(Ln(f"M{cx + i * 20} {sy + 6} L{cx + i * 22} {hy - 6}", 7, c["pal"]["rayure claire"]))
        if view == "front":
            s.append(P(f"M{cx - 66} {sy + 22} L{cx + 66} {sy + 22} L{cx + hw} {hy + 150} L{cx - hw} {hy + 150}Z", c["pal"]["tablier"], SW)); s.append(R(cx - 40, sy + 120, 80, 62, 6, shade(c["pal"]["tablier"], 0.95), 4))
    elif k == "zara":
        s.append(P(f"M{cx - sw_} {sy} Q{cx} {sy - 18} {cx + sw_} {sy} L{cx + hw - 10} {hy - 90} L{cx - hw + 10} {hy - 90}Z", c["pal"]["haut"], SW))
        s.append(P(f"M{cx - hw + 14} {hy - 90} L{cx + hw - 14} {hy - 90} L{cx + hw + 14} {hy + 150} Q{cx} {hy + 168} {cx - hw - 14} {hy + 150}Z", c["pal"]["jupe"], SW))
    # bras
    for sd in (-1, 1):
        sx = cx + sd * (sw_ + 2); ex_ = cx + sd * (sw_ + 24); hxx = cx + sd * (sw_ + 22); hyy = sy + (hy - sy) * 0.82
        sl = c["pal"].get("chemise") if k=="kofi" else c["pal"].get("robe") if k=="ama" else c["pal"].get("t-shirt") if k=="tunde" else c["pal"].get("chemise rayée") if k=="baba" else c["pal"].get("haut")
        s.append(P(f"M{sx - aw / 2} {sy - 4} L{ex_ - aw / 2 + sd * 2} {hyy - 70} L{ex_ + aw / 2} {hyy - 70} L{sx + aw / 2} {sy - 4}Z", skin_or(sl, k), SW, extra=""))
        s.append(P(f"M{sx - aw / 2 - 4} {sy - 6} Q{sx} {sy - 22} {sx + aw / 2 + 4} {sy - 6} L{ex_ + aw / 2 + 4} {sy + 68} L{ex_ - aw / 2 - 4} {sy + 68}Z", sl, SW))
        s.append(P(f"M{ex_ - aw / 2 + 2} {sy + 66} L{hxx - aw / 2} {hyy - 4} L{hxx + aw / 2} {hyy - 4} L{ex_ + aw / 2 - 2} {sy + 66}Z", sk, SW))
        s.append(E(hxx, hyy + 14, aw * 0.62, aw * 0.78, sk, SW))
        if k == "kofi" and sd == 1: s.append(R(hxx - aw / 2 - 2, hyy - 18, aw + 4, 12, 5, c["pal"]["bracelet"], 3.5))
    return "".join(s)


def skin_or(sl, k): return sl


def neck(k):
    cx, cy, rx, ry = C[k]["head"]; return P(f"M{cx - 26} {cy + ry - 12} L{cx - 30} {C[k]['sh_y'] + 6} L{cx + 30} {C[k]['sh_y'] + 6} L{cx + 26} {cy + ry - 12}Z", shade(C[k]["skin"], 0.92), SW)


def head(k, view, ex, nobraid=False):
    c = C[k]; cx, cy, rx, ry = c["head"]; sk = c["skin"]; s = []
    if view == "front":
        if k == "zara" and not nobraid: s.append(braids(k, "front"))
        s.append(E(cx - rx + 2, cy + 10, 17, 26, sk, SW)); s.append(E(cx + rx - 2, cy + 10, 17, 26, sk, SW))
        if k in ("ama", "zara"):
            for sd in (-1, 1): s.append(E(cx + sd * (rx + 6), cy + 52, 16, 20, "none", 7, 'stroke="#f0b400"'))
        s.append(E(cx, cy, rx, ry, sk, SW)); s.append(hair_front(k)); s.append(face(k, ex, "front"))
        if k == "baba": s.append(E(cx - rx + 6, cy + 14, 12, 30, c["hair"], 0)); s.append(E(cx + rx - 6, cy + 14, 12, 30, c["hair"], 0))
    elif view == "back":
        s.append(E(cx - rx + 2, cy + 10, 17, 26, sk, SW)); s.append(E(cx + rx - 2, cy + 10, 17, 26, sk, SW))
        hc = (c["pal"].get("foulard") if k=="ama" else c["pal"].get("casquette") if k=="baba" else c["hair"])
        s.append(E(cx, cy, rx, ry, sk, SW)); s.append(E(cx, cy - 6, rx + 4, ry - 6, hc, SW))
        if k in ("kofi", "tunde"):
            for a in range(0, 360, 24): s.append(E(cx + math.cos(math.radians(a)) * (rx - 4), cy - 6 + math.sin(math.radians(a)) * (ry - 12), 20, 20, hc, 0))
        if k == "ama":
            s.append(E(cx + rx * 0.7, cy - ry, 32, 36, shade(hc, 1.1), SW))
            for i in range(-3, 4): s.append(Ln(f"M{cx + i * 26} {cy - ry + 8} Q{cx + i * 30} {cy} {cx + i * 24} {cy + ry * 0.55}", 3.5, shade(hc, 0.7)))
        if k == "baba": s.append(P(f"M{cx - rx - 8} {cy - 20} L{cx + rx + 8} {cy - 20} L{cx + rx} {cy - 4} L{cx - rx} {cy - 4}Z", shade(hc, 0.9), SW)); s.append(E(cx, cy - ry - 4, 10, 8, shade(hc, 0.9), SW))
        if k == "zara": s.append(braids(k, "back"))
    else:                                                                                                  # profil vers la droite
        s.append(E(cx - 6, cy, rx * 0.9, ry, sk, SW))
        nose = cy + 12; s.append(P(f"M{cx + rx * 0.82} {nose - 24} Q{cx + rx * 1.18} {nose + 4} {cx + rx * 0.8} {nose + 24}Z", sk, SW))
        s.append(E(cx - rx * 0.2, cy + 12, 14, 24, shade(sk, 0.9), SW))
        if k in ("ama", "zara"): s.append(E(cx - rx * 0.2, cy + 52, 15, 18, "none", 7, 'stroke="#f0b400"'))
        hc = (c["pal"].get("foulard") if k=="ama" else c["pal"].get("casquette") if k=="baba" else c["hair"])
        if k in ("kofi", "tunde"):
            s.append(E(cx - 14, cy - ry * 0.45, rx * 0.88, ry * 0.58, hc, 0))
            for a in range(170, 350, 15): s.append(E(cx - 8 + math.cos(math.radians(a)) * rx * 0.84, cy - 6 + math.sin(math.radians(a)) * ry * 0.92, 20, 20, hc, 0))
            s.append(E(cx - rx * 0.55, cy + 4, 22, 54, hc, 0))
        if k == "ama":
            s.append(P(f"M{cx - rx * 1.0} {cy + 10} Q{cx - rx * 1.05} {cy - ry * 1.05} {cx + 10} {cy - ry * 1.15} Q{cx + rx * 0.9} {cy - ry * 0.9} {cx + rx * 0.9} {cy - ry * 0.3} Q{cx + rx * 0.2} {cy - ry * 0.5} {cx - rx * 0.4} {cy - ry * 0.15}Z", hc, SW)); s.append(E(cx - rx * 0.7, cy - ry * 1.0, 34, 38, shade(hc, 1.12), SW))
        if k == "baba":
            s.append(P(f"M{cx - rx} {cy - ry * 0.2} Q{cx - rx * 0.9} {cy - ry * 1.05} {cx} {cy - ry * 1.1} Q{cx + rx * 0.8} {cy - ry * 0.95} {cx + rx * 0.9} {cy - ry * 0.3} Z", hc, SW)); s.append(P(f"M{cx + rx * 0.7} {cy - ry * 0.35} L{cx + rx * 1.5} {cy - ry * 0.22} L{cx + rx * 0.9} {cy - ry * 0.12}Z", shade(hc, 0.88), SW))
        if k == "zara":
            s.append(P(f"M{cx - rx * 0.95} {cy + 10} Q{cx - rx} {cy - ry * 1.05} {cx} {cy - ry * 1.05} Q{cx + rx * 0.8} {cy - ry * 0.9} {cx + rx * 0.82} {cy - ry * 0.3} Q{cx + rx * 0.2} {cy - ry * 0.55} {cx - rx * 0.4} {cy - ry * 0.1}Z", hc, SW))
            for i in range(4): s.append(Ln(f"M{cx - 20 - i * 12} {cy - 10} Q{cx - 36 - i * 12} {cy + 160} {cx - 28 - i * 12} {cy + 330}", 14, hc))
        s.append(face(k, ex, "side"))
        if k == "baba": s.append(P(f"M{cx + rx * 0.5} {cy + 38} Q{cx + rx * 0.9} {cy + 26} {cx + rx * 1.0} {cy + 40} Q{cx + rx * 0.7} {cy + 56} {cx + rx * 0.5} {cy + 52}Z", "#1c1e21", 3))
    return "".join(s)


def figure(k, view, ex="neutral"):
    c = C[k]; cx = 200
    if view == "side":
        b = f'<g transform="translate({cx} 0) scale(0.62 1) translate({-cx} 0)">{body(k, "back")}</g>'
        hd = head(k, "side", ex)
        return b + neck(k) + hd
    return body(k, view) + neck(k) + head(k, view, ex)


def sheet(k):
    c = C[k]; parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2340 1180" width="2340" height="1180"><rect width="2340" height="1180" fill="#fff6e0"/>']
    parts.append(f'<text x="50" y="80" font-family="Anton, Impact, sans-serif" font-size="64" fill="#2a1710">{c["label"]}</text>')
    parts.append(f'<text x="50" y="122" font-family="Arial" font-size="28" fill="#5a3a24">{c["role"]} · {c["age"]} ans · {c["heads"]}</text>')
    parts.append(f'<text x="50" y="160" font-family="Arial" font-size="26" font-style="italic" fill="#8a4a1a">“{c["quote"]}”</text>')
    for i, v in enumerate(["front", "side", "back"]):
        parts.append(f'<g transform="translate({40 + i * 410} 190) scale(1)"><rect x="0" y="0" width="400" height="920" rx="18" fill="#ffffff" stroke="#e0c9a0" stroke-width="3"/>{figure(k, v)}</g>')
        parts.append(f'<text x="{40 + i * 410 + 200}" y="1130" text-anchor="middle" font-family="Arial" font-size="26" fill="#5a3a24">{["FACE", "PROFIL", "DOS"][i]}</text>')
    for i, e in enumerate(EXPR):
        gx, gy = 1330 + (i % 3) * 330, 190 + (i // 3) * 340
        cx, cy = c["head"][0], c["head"][1]
        parts.append(f'<g transform="translate({gx} {gy})"><rect width="310" height="310" rx="16" fill="#fff" stroke="#e0c9a0" stroke-width="3"/><g transform="translate({155 - cx * 0.78} {150 - cy * 0.78}) scale(0.78)">{head(k, "front", e, True)}</g><text x="155" y="296" text-anchor="middle" font-family="Arial" font-size="22" fill="#5a3a24">{e}</text></g>')
    parts.append('<text x="1330" y="880" font-family="Arial" font-size="24" fill="#5a3a24">PALETTE</text><g font-family="Arial" font-size="18" fill="#2a1710">')
    for i, (n, col) in enumerate(c["pal"].items()):
        x = 1330 + (i % 3) * 330; y = 900 + (i // 3) * 80
        parts.append(f'<rect x="{x}" y="{y}" width="48" height="48" rx="8" fill="{col}" stroke="#2a1710" stroke-width="3"/><text x="{x + 54}" y="{y + 22}" font-size="15">{n}</text><text x="{x + 54}" y="{y + 40}" font-size="14" fill="#6a4a30">{col}</text>')
    parts.append("</g></svg>")
    return "".join(parts)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for k in C: (OUT / f"{k}.svg").write_text(sheet(k), encoding="utf-8")
    json.dump({k: {"role": v["role"], "age": v["age"], "palette": v["pal"], "proportions": v["heads"]} for k, v in C.items()}, open(OUT / "palette.json", "w"), ensure_ascii=False, indent=1)
    print("ok", list(C))
