"""Rebuilds the pixel-art SVGs used in README.md.

    pip install fonttools
    python assets/build.py

Text is drawn as paths, because GitHub blocks web fonts inside README images.
"""
from pathlib import Path
from random import Random
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
W = 840
INK, NIGHT, PANEL, SLOT = "#12142b", "#1f2350", "#232858", "#171a3c"
CREAM, GOLD, CORAL, LEAF, SKY, DIM = "#f7e8c6", "#f4b63f", "#ee6352", "#74c365", "#6cc5d9", "#aab0dc"


class Face:
    def __init__(self, name):
        self.font = TTFont(HERE / "fonts" / name)
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.upm

    def draw(self, text, x, y, size, fill, anchor="start", extra=""):
        if anchor != "start":
            x -= self.width(text, size) / (2 if anchor == "middle" else 1)
        k, pen = size / self.upm, SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += glyph.width * k
        return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'


TITLE, BODY = Face("press-start-2p.woff"), Face("vt323.woff")


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def sprite(rows, colors, x, y, px, mirror=False):
    out = []
    for r, row in enumerate(rows):
        row = row + row[::-1] if mirror else row
        c = 0
        while c < len(row):
            end = c
            while end < len(row) and row[end] == row[c]:
                end += 1
            if row[c] != ".":
                out.append(rect(x + c * px, y + r * px, (end - c) * px, px, colors[row[c]]))
            c = end
    return "".join(out)


def window(x, y, w, h):
    """Menu box with stepped pixel corners."""
    return (rect(x + 6, y, w - 12, h, INK) + rect(x, y + 6, w, h - 12, INK)
            + rect(x + 8, y + 4, w - 16, h - 8, CREAM) + rect(x + 4, y + 8, w - 8, h - 16, CREAM)
            + rect(x + 12, y + 8, w - 24, h - 16, PANEL) + rect(x + 8, y + 12, w - 16, h - 24, PANEL))


def save(name, h, label, body):
    css = """
    .bob{animation:bob 1s steps(1) infinite}.slow{animation-duration:1.6s}
    .blink{animation:blink 1.2s steps(1) infinite}.twinkle{animation:twinkle 3s steps(2) infinite}
    @keyframes bob{50%{transform:translateY(-4px)}}
    @keyframes blink{60%{opacity:0}}
    @keyframes twinkle{50%{opacity:.25}}
    @media (prefers-reduced-motion:reduce){*{animation:none!important}}"""
    (HERE / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
        f'role="img" aria-label="{escape(label)}" shape-rendering="crispEdges"><style>{css}</style>{body}</svg>\n')


HERO = ["....kkk", "...khhh", "..khhhh", "..khhhh", "..khhss", "..khsss", "..kssks", "..kssks",
        "...ksss", "..kkccc", ".kckccc", ".kckccc", ".kckccc", ".kskggg", "..kkppp", "...kppk",
        "...kppk", "...kbbk", "..kbbbk", "..kkkkk"]
HERO_C = dict(k=INK, h="#5a3325", s="#dba072", c=CORAL, g=GOLD, p="#3d5a98", b="#7a4a2b")
BUG = ["..k....", "...k...", "....kkk", "...krrr", "..krryr", "..krrrr", "kkkkkkk", "..kvvvk",
       "kkvvyvk", "..kvvvk", "kkvyvvk", "..kvvvk", "k..kkkk"]
BUG_C = dict(k=INK, r="#8d4fc0", y=GOLD, v="#b06fe0")
SWORD = ["..........kk", ".........kwk", "........kwwk", ".......kwwk.", "......kwwk..", ".kk..kwwk...",
         ".kgkkwwk....", "..kggwk.....", "..kkggk.....", ".kbkkggk....", "kbk..kkk....", "kk.........."]
SHIELD = ["kkkkkk", "kwwwwg", "kwcccg", "kwcccg", "kwcccg", "kwcccg", "kwcccg", ".kwccg", ".kwccg", "..kwcg", "...kwg", "....kk"]
POTION = ["...kkk", "...kbb", "...kbb", "...kww", "...kww", "..kwww", ".kwppp", "kwpppp", "kppwpp", "kppppp", ".kpppp", "..kkkk"]
KEY = ["...kkkkk....", "..kgggggk...", ".kggkkkggk..", ".kgk...kgk..", ".kgk...kgk..", ".kggkkkggk..",
       "..kgggggk...", "...kkgkkk...", "....kggggk..", "....kgkkk...", "....kgggk...", "....kkkk...."]
ITEM_C = dict(k=INK, w=CREAM, g=GOLD, b="#8a5530", c=CORAL, p=SKY)
TV = ["..kk......kk..", "...kk....kk...", "....kk..kk....", "kkkkkkkkkkkkkk", "kcccccccccccck", "kcnnnnnnnnnnck",
      "kcnnnwnnnnnnck", "kcnnnwwnnnnnck", "kcnnnwwwnnnnck", "kcnnnwwnnnnnck", "kcnnnwnnnnnnck", "kcnnnnnnnnnnck",
      "kccccccccgcgck", "kkkkkkkkkkkkkk", "..kk......kk.."]
PLANT = ["......kk......", ".....kffk.....", "..kkkfggfkkk..", ".kffkfggfkffk.", ".kfffkffkfffk.", "..kkkkllkkkk..",
         "..kk.kllk.kk..", ".kllkkllkkllk.", ".klllkllklllk.".replace(" ", "l"), "..kkkkllkkkk..", ".....kllk.....",
         "..kkkkkkkkkk..", "..kttttttttk..", "...kttttttk...", "...kkkkkkkk..."]
CARD_C = dict(k=INK, c=CORAL, g=GOLD, n="#2d3670", w=CREAM, f="#f08fb0", l=LEAF, t="#c0693f")


def banner():
    p, h, rnd = 6, 330, Random(11)
    b = "".join(rect(0, y, W, 54, c) for y, c in
                zip(range(0, 324, 54), ["#1a1d45", "#272a5e", "#41336f", "#6b3f78", "#a5506f", "#dc7560"]))
    for _ in range(46):
        b += rect(rnd.randrange(140) * p, rnd.randrange(26) * p, 3, 3, CREAM,
                  f'class="twinkle" style="animation-delay:-{rnd.random() * 3:.1f}s"')
    moon = ["..mmmm..", ".mmmmmm.", "mmmmnmmm", "mmmmmmmm", "mnmmmmmm", "mmmmmnmm", ".mmmmmm.", "..mmmm.."]
    b += sprite(moon, dict(m=CREAM, n="#dfc99b"), 54, 108, p)

    def ridge(base, amp, step, color):
        out, y = "", base
        for c in range(0, 140, step):
            y = max(base - amp, min(base + amp, y + rnd.choice([-2, -1, 1, 2])))
            out += rect(c * p, y * p, step * p, h - y * p, color)
        return out
    b += ridge(36, 5, 3, "#4a2f63") + ridge(42, 2, 4, "#33265a")
    castle = "#1d1a40"
    for x, y, w in [(612, 192, 36), (648, 216, 72), (720, 180, 42)]:
        b += rect(x, y, w, h - y, castle) + "".join(rect(i, y - 6, 6, 6, castle) for i in range(x, x + w, 12))
    for x, y in [(624, 210), (666, 234), (690, 234), (738, 198), (738, 222)]:
        b += rect(x, y, 6, 12, GOLD)
    b += rect(738, 144, 3, 30, castle) + rect(741, 144, 18, 12, CORAL)
    b += rect(0, 288, W, 42, "#2f5d50") + rect(0, 288, W, 6, LEAF)
    for _ in range(60):
        b += rect(rnd.randrange(140) * p, 300 + rnd.randrange(4) * p, 6, 6, rnd.choice(["#3c7360", "#26493f"]))
    b += f'<g class="bob">{sprite(HERO, HERO_C, 96, 208, 4, True)}{sprite(SWORD, ITEM_C, 146, 226, 4)}</g>'
    b += f'<g class="bob slow">{sprite(BUG, BUG_C, 500, 236, 4, True)}</g>'
    b += TITLE.draw("JRODRIGUEZ-LUNA", 424, 94, 44, INK, "middle") + TITLE.draw("JRODRIGUEZ-LUNA", 420, 90, 44, GOLD, "middle")
    b += TITLE.draw("FULL STACK SOFTWARE ENGINEER", 422, 134, 20, INK, "middle") + TITLE.draw("FULL STACK SOFTWARE ENGINEER", 420, 132, 20, CREAM, "middle")
    b += TITLE.draw("PRESS START", 420, 190, 18, CREAM, "middle", 'class="blink"')
    save("banner.svg", h, "JRodriguez-Luna, Full Stack Software Engineer", b)


def character():
    h = 276
    b = window(0, 0, W, h) + rect(32, 32, 176, 212, SLOT) + rect(32, 220, 176, 24, "#2f5d50") + rect(32, 220, 176, 4, LEAF)
    b += f'<g class="bob">{sprite(HERO, HERO_C, 50, 64, 8, True)}</g>'
    for i, (k, v) in enumerate([("CLASS", "Full Stack Software Engineer"), ("GUILD", "LearningFuze graduate"),
                                ("MAIN QUEST", "B.S. Computer Science, SNHU"), ("PARTY", "Open to new opportunities")]):
        y = 66 + i * 54
        b += TITLE.draw(k, 240, y, 16, GOLD) + BODY.draw(v, 420, y + 3, 32, CREAM)
        if i < 3:
            b += rect(240, y + 20, 564, 2, "#3b4180")
    save("character.svg", h, "Character sheet", b)


def inventory():
    h, b = 516, ""
    b += window(0, 0, W, h)
    rows = [("LANGUAGES", SWORD, False, ["TypeScript", "JavaScript", "Python", "C++", "HTML", "CSS"]),
            ("FRONTEND", SHIELD, True, ["React", "Tailwind CSS", "Vite", "Responsive UI"]),
            ("BACKEND", POTION, True, ["Node.js", "Express", "PostgreSQL", "REST APIs"]),
            ("TOOLS", KEY, False, ["Git", "GitHub", "JWT", "Argon2"])]
    for i, (name, art, mirror, items) in enumerate(rows):
        y = 28 + i * 118
        b += rect(28, y, 104, 104, INK) + rect(32, y + 4, 96, 96, SLOT) + sprite(art, ITEM_C, 44, y + 16, 6, mirror)
        b += TITLE.draw(name, 154, y + 22, 16, GOLD)
        x, ty = 154, y + 34
        for item in items:
            w = int(BODY.width(item, 28)) + 22
            if x + w > W - 24:
                x, ty = 154, ty + 38
            b += rect(x, ty, w, 32, SLOT) + rect(x, ty + 30, w, 2, "#4a51a0") + BODY.draw(item, x + 11, ty + 23, 28, CREAM)
            x += w + 8
    save("inventory.svg", h, "Inventory", b)


def quest(name, title, art, status, color, goals, loot):
    h = 286
    b = window(0, 0, W, h) + rect(32, 36, 172, 214, SLOT) + f'<g class="bob slow">{sprite(art, CARD_C, 41, 66, 11)}</g>'
    b += TITLE.draw(title, 232, 66, 26, GOLD)
    w = int(TITLE.width(status, 14)) + 24
    b += rect(W - 32 - w, 40, w, 30, color) + TITLE.draw(status, W - 20 - w, 63, 14, INK)
    for i, g in enumerate(goals):
        y = 112 + i * 36
        b += rect(232, y - 14, 12, 12, LEAF) + BODY.draw(g, 256, y, 29, CREAM)
    b += rect(232, 206, 572, 2, "#3b4180") + TITLE.draw("LOOT", 232, 240, 14, GOLD) + BODY.draw(loot, 308, 242, 29, SKY)
    save(name, h, title, b)


def heading(name, text):
    x = W / 2
    w = TITLE.width(text, 24)
    b = window(int(x - w / 2) - 44, 0, int(w) + 88, 64) + TITLE.draw(text, x, 45, 24, GOLD, "middle")
    b += rect(0, 30, int(x - w / 2) - 56, 4, GOLD) + rect(int(x + w / 2) + 56, 30, W, 4, GOLD)
    save(name, 64, text, b)


banner()
character()
inventory()
heading("h-inventory.svg", "INVENTORY")
heading("h-quests.svg", "QUEST LOG")
quest("quest-anigui.svg", "ANIGUI", TV, "ACTIVE", GOLD,
      ["Browse, search and play anime on macOS", "Resume exactly where you stopped", "Your data stays on your Mac"],
      "Python, PySide6 (Qt 6), mpv, IINA")
quest("quest-mindbloom.svg", "MINDBLOOM", PLANT, "CLEARED", LEAF,
      ["Log your mood and journal every day", "Take on wellness challenges", "Keep your streak and grow a plant"],
      "React, TypeScript, Express, PostgreSQL")
