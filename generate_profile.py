"""Draw the profile README's images in the SIGNAL language of prageethbanuka.github.io.

Outputs (light + dark, picked by <picture> in README.md):
  assets/header-{light,dark}.svg   name and one line of labels
  assets/pixi-{light,dark}.svg     sign-off: Pixi with a thought bubble
  assets/avatar.svg                the dot-matrix self-portrait, for the profile photo

Fonts are subset from assets/fonts and embedded, because GitHub serves README SVGs as images,
which can't load web fonts.  Run:  pip install fonttools brotli && python generate_profile.py
"""
import base64
import math
import io
import os

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "assets", "fonts")
OUT = os.path.join(HERE, "assets")

# ---- content ---------------------------------------------------------------------------
NAME = ("Banuka", "Rajapaksha")
LABELS = ("Software engineer", "Choreo Labs · OpenChoreo", "Moratuwa, Sri Lanka")
BUBBLE = "Coffee runs through my circuits."

# ---- tokens, from assets/site.css on the website ---------------------------------------
THEMES = {
    "light": dict(bg="#F1F2EF", ink="#0B0E13", ink2="#434B57", ink3="#636B78", line="rgba(11,14,19,0.12)",
                  accent="#D62F24", screen="#0B0E13", scr="#E8EAE6"),
    "dark": dict(bg="#0B0E13", ink="#E8EAE6", ink2="#AEB5BF", ink3="#8A93A0", line="rgba(232,234,230,0.13)",
                 accent="#FF4A3D", screen="#05070A", scr="#E8EAE6"),
}

# 44 x 44 brightness levels (0-9) sampled from my headshot; the same data Pixi draws on the website
ME = (
    "00000000000000000000000000000000000000000000"
    "00000000000000000000000000000000000000000000"
    "00000000000000000000000000000000000000000000"
    "00000000000000000000000000000000000000000000"
    "00000000000000000000111111100000000000000000"
    "00000000000000000000010111110000000000000000"
    "00000000000000001111111111110000000000000000"
    "00000000000000011111111111110000000000000000"
    "00000000000000111100111111111000000000000000"
    "00000000000000111012454332111000000000000000"
    "00000000000000111256777777311100000000000000"
    "00000000000000111567888888511100000000000000"
    "00000000000000111567888888611100000000000000"
    "00000000000000111567888888731000000000000000"
    "00000000000000014556788544651000000000000000"
    "00000000000000014432354335543100000000000000"
    "00000000000000133432344435755000000000000000"
    "00000000000000145655577768874000000000000000"
    "00000000000000035677589678863000000000000000"
    "00000000000000015677646688862000000000000000"
    "00000000000000003667644688720000000000000000"
    "00000000000000000465445437610000000000000000"
    "00000000000000000254477766410000000000000000"
    "00000000000000000134644675200000000000000000"
    "00000000000000000113554553510000000000000000"
    "00000000000000000341111114651000000000000000"
    "00000000000000001554111246661100000000000000"
    "00000000000001111646544664951111100000000000"
    "00000000001111111956666657941111111100000000"
    "00000001111111111994666579931111111111100000"
    "00000001111111111997677889921111111111100000"
    "00000011111111112888799988911111111111100000"
    "00000011111111113899999999711111111111100000"
    "00000011111111113999999999611111111111110000"
    "00000111111111113999999999411111111111110000"
    "00000111111111113999999999211111111111111000"
    "00001111111111112999999999111111111111111000"
    "00001111111111111999999997111111111111112000"
    "00001111111111111999999994111111111111111100"
    "00011111111111111899999992111111111111111100"
    "00011111111111111799999981111111111111111100"
    "00011111111111111599999961111111111111111100"
    "00011111111111111399999931111111111111111100"
    "00000000000000000000000000000000000000000000"
)
PN = 44


# ---- fonts -----------------------------------------------------------------------------
def font_face(family, file, axes, text):
    f = TTFont(os.path.join(FONTS, file))
    f = instancer.instantiateVariableFont(f, axes)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    s = subset.Subsetter(opts)
    s.populate(text=text)
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}"


def fonts_css(display_text, sans_text, mono_text):
    return "".join([
        font_face("D", "InstrumentSans-VF.woff2", {"wght": 600, "wdth": 82}, display_text),
        font_face("S", "InstrumentSans-VF.woff2", {"wght": 400, "wdth": 100}, sans_text),
        font_face("M", "GeistMono-VF.woff2", {"wght": 500}, mono_text),
    ])


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---- Pixi: 15 x 10 dot matrix, eyes drawn as rounded rects and sampled per cell ---------
def pixi_cells(eye_h=18.0):
    W, H, CELL, ew, gap, r = 60, 40, 4, 14, 10, 5
    eyes = [(W / 2 + sd * (gap / 2 + ew / 2) - ew / 2, H / 2 - eye_h / 2) for sd in (-1, 1)]

    def in_rr(x, y, rx, ry, w, h, rad):
        rad = min(rad, w / 2, h / 2)
        if not (rx <= x <= rx + w and ry <= y <= ry + h):
            return False
        qx = max(rx + rad - x, x - (rx + w - rad), 0)
        qy = max(ry + rad - y, y - (ry + h - rad), 0)
        return qx * qx + qy * qy <= rad * rad

    def in_body(i, j):
        x, y, rr = (i + .5) * CELL, (j + .5) * CELL, 12
        qx, qy = max(rr - x, x - (W - rr), 0), max(rr - y, y - (H - rr), 0)
        return qx * qx + qy * qy <= rr * rr

    out = []
    n = 6  # supersamples per pixel axis inside a cell
    for j in range(H // CELL):
        for i in range(W // CELL):
            hit = 0
            for v in range(CELL * n):
                for u in range(CELL * n):
                    x, y = i * CELL + (u + .5) / n, j * CELL + (v + .5) / n
                    if any(in_rr(x, y, ex, ey, ew, eye_h, r) for ex, ey in eyes):
                        hit += 1
            a = hit / (CELL * n) ** 2
            cx, cy = (i + .5) * CELL, (j + .5) * CELL
            if a > 0.06:
                out.append(("on", cx, cy, 0.7 + 1.05 * a))
            elif in_body(i, j):
                out.append(("off", cx, cy, 0.65))
    return out


def pixi_group(t, cls, eye_h):
    dots = []
    for kind, x, y, r in pixi_cells(eye_h):
        if kind == "on":
            dots.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:.2f}" fill="{t["ink"]}"/>')
        else:
            dots.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:.2f}" fill="{t["ink3"]}" opacity=".45"/>')
    return f'<g class="{cls}">' + "".join(dots) + "</g>"


def pixi(t):
    """Pixi with open and shut eyes stacked; CSS swaps them to blink."""
    return pixi_group(t, "eo", 18) + pixi_group(t, "es", 2.5)


# ---- header: the name and one line of labels, nothing else -------------------------------
def header(theme):
    t = THEMES[theme]
    W, H = 1280, 210
    full = " ".join(NAME)
    line = "  ·  ".join(s.upper() for s in LABELS)
    css = fonts_css(full + ".", "", line)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(full)}. {esc(" · ".join(LABELS))}.">
<title>{esc(full)}</title>
<style>{css}
.dn{{font:600 128px D,'Arial Narrow',sans-serif;letter-spacing:-.04em;fill:{t["ink"]}}}
.lb{{font:500 17px M,ui-monospace,monospace;letter-spacing:.08em;fill:{t["ink3"]}}}
</style>
<text class="dn" x="-6" y="122">{esc(full)}<tspan fill="{t["accent"]}">.</tspan></text>
<text class="lb" x="2" y="186">{esc(line)}</text>
</svg>
'''


# ---- avatar: the portrait on Pixi's screen, laid out for GitHub's circular crop ------------
def avatar():
    t = THEMES["dark"]
    S, PS = 460, 9
    c = S / 2
    R = c - 14                              # dots stay inside the crop, with a margin
    ox, oy = (S - PN * PS) / 2, (S - PN * PS) / 2 + 14   # nudge down: head sits nearer the centre
    dots = []
    for j in range(PN):
        for i in range(PN):
            x, y = ox + i * PS + PS / 2, oy + j * PS + PS / 2
            d = ((x - c) ** 2 + (y - c) ** 2) ** 0.5
            if d > R:
                continue
            edge = min(1.0, (R - d) / 34)   # soft fade over the last ~4 dots
            v = int(ME[j * PN + i])
            if v:
                r = min(PS * 0.62, (0.45 + 1.45 * v / 9) * PS / 4)
                dots.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:.2f}" fill="{t["scr"]}" opacity="{0.35 + 0.65 * edge:.2f}"/>')
            else:
                dots.append(f'<circle cx="{x:g}" cy="{y:g}" r="{0.45 * PS / 4:.2f}" fill="{t["scr"]}" opacity="{0.12 * edge:.3f}"/>')
    # one faint ring of dots on the rim, and the red signature dot on it at 4:30
    ring = []
    n = 96
    for k in range(n):
        a = 6.28318 * k / n
        ring.append(f'<circle cx="{c + R * math.cos(a):.1f}" cy="{c + R * math.sin(a):.1f}" r="1" fill="{t["scr"]}" opacity=".18"/>')
    k = R * 0.7071
    sig = f'<circle cx="{c + k:.1f}" cy="{c + k:.1f}" r="7" fill="{t["accent"]}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">'
            f'<rect width="{S}" height="{S}" fill="{t["screen"]}"/>{"".join(ring)}{"".join(dots)}{sig}</svg>\n')


# ---- sign-off --------------------------------------------------------------------------
def signoff(theme):
    t = THEMES[theme]
    W, H, ps = 520, 120, 1.5
    css = fonts_css("", "", BUBBLE)
    bx, by, bw, bh = 128, 22, 360, 46
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Pixi says: {esc(BUBBLE)}">
<title>Pixi</title>
<style>{css}
.b{{font:500 14px M,ui-monospace,monospace;fill:{t["ink"]}}}
.eo{{animation:open 4s 1s infinite}} .es{{opacity:0;animation:shut 4s 1s infinite}}
@keyframes open{{0%,90%,100%{{opacity:1}}92%,96%{{opacity:0}}}}
@keyframes shut{{0%,90%,100%{{opacity:0}}92%,96%{{opacity:1}}}}
.bob{{animation:bob 1.25s ease-in-out infinite alternate}}
@keyframes bob{{to{{transform:translateY(-4px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<ellipse cx="{24 + 30 * ps}" cy="{H - 14}" rx="{24 * ps}" ry="4" fill="{t["ink"]}" opacity=".08"/>
<g class="bob"><g transform="translate(24,{H - 22 - 40 * ps}) scale({ps})">{pixi(t)}</g></g>
<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="16" fill="{t["bg"]}" stroke="{t["line"]}"/>
<circle cx="{bx - 8}" cy="{by + bh + 6}" r="5" fill="{t["bg"]}" stroke="{t["line"]}"/>
<circle cx="{bx - 18}" cy="{by + bh + 16}" r="3" fill="{t["bg"]}" stroke="{t["line"]}"/>
<text class="b" x="{bx + 18}" y="{by + 29}">{esc(BUBBLE)}</text>
</svg>
'''


if __name__ == "__main__":
    for theme in THEMES:
        for name, fn in (("header", header), ("pixi", signoff)):
            path = os.path.join(OUT, f"{name}-{theme}.svg")
            with open(path, "w", encoding="utf-8") as f:
                f.write(fn(theme))
            print(f"{path}  {os.path.getsize(path) / 1024:.0f} KB")
    path = os.path.join(OUT, "avatar.svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(avatar())
    print(f"{path}  (export to PNG for the GitHub profile photo)")
