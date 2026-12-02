"""Generates ChipDeck icon concept SVGs (1024x1024).

Each concept is split into a background layer and a foreground layer so the
same art can feed Android adaptive icons. The foreground keeps its motif
inside the adaptive-icon safe circle (radius 313 of 1024).
"""
import sys, pathlib

S = 1024
C = S / 2
VB = f"{S/6:.0f} {S/6:.0f} {S*2/3:.0f} {S*2/3:.0f}"  # visible 72dp of the 108dp adaptive canvas
RAINBOW = ["#FF5F6D", "#FFB86B", "#7CE38B", "#5CE1E6"]

BG = f'''<defs>
  <radialGradient id="bg" cx="50%" cy="35%" r="75%">
    <stop offset="0" stop-color="#262A4A"/>
    <stop offset="1" stop-color="#0E0F1A"/>
  </radialGradient>
</defs>
<rect width="{S}" height="{S}" fill="url(#bg)"/>'''


def chip():
    w, h = 440, 300
    x0, y0 = C - w / 2, C - h / 2
    out = []
    # pins
    n = 7
    pw, ph = 26, 52
    gap = (w - 60) / (n - 1)
    for i in range(n):
        px = x0 + 30 + i * gap - pw / 2
        for py in (y0 - ph + 8, y0 + h - 8):
            out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw}" height="{ph}" rx="5" fill="#B8BED9"/>')
    out.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="34" fill="#1A1C33" stroke="#4A4F86" stroke-width="10"/>')
    # notch
    out.append(f'<path d="M {x0+5} {C-34} A 34 34 0 0 1 {x0+5} {C+34}" fill="#0E0F1A" stroke="#4A4F86" stroke-width="8"/>')
    # four stacked square waves in the rainbow colours
    sw = 14
    for i, col in enumerate(RAINBOW):
        dy = (i - 1.5) * 22
        hi, lo = C - 50 + dy, C + 50 + dy
        xs = [x0 + 60, x0 + 140, x0 + 140, x0 + 260, x0 + 260, x0 + 340, x0 + 340, x0 + w - 50]
        ys = [lo, lo, hi, hi, lo, lo, hi, hi]
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')
    return "\n".join(out)


def cassette():
    w, h = 470, 300
    x0, y0 = C - w / 2, C - h / 2
    o = []
    o.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="30" fill="#1A1C33" stroke="#4A4F86" stroke-width="10"/>')
    # label with rainbow stripes
    lx, ly, lw, lh = x0 + 34, y0 + 30, w - 68, 170
    o.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="16" fill="#E9E6F5"/>')
    for i, col in enumerate(RAINBOW):
        o.append(f'<rect x="{lx}" y="{ly + 14 + i*14}" width="{lw}" height="10" fill="{col}"/>')
    # window
    wx, wy, ww, wh = lx + 50, ly + 80, lw - 100, 72
    o.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="36" fill="#0B0C16"/>')
    # reels
    for cx in (wx + 36, wx + ww - 36):
        cy = wy + wh / 2
        o.append(f'<circle cx="{cx}" cy="{cy}" r="27" fill="#8E7CFF"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="#0B0C16"/>')
        for k in range(6):
            import math
            a = k * math.pi / 3
            o.append(f'<rect x="{cx-3}" y="{cy-16}" width="6" height="7" fill="#8E7CFF" transform="rotate({k*60} {cx} {cy})"/>')
    # scope trace between reels
    mx0, mx1 = wx + 72, wx + ww - 72
    cy = wy + wh / 2
    step = (mx1 - mx0) / 4
    pts = []
    for i in range(5):
        x = mx0 + i * step
        pts += [(x, cy + (12 if i % 2 else -12))]
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    o.append(f'<path d="{d}" fill="none" stroke="#5CE1E6" stroke-width="6" stroke-linejoin="round"/>')
    # bottom trapezoid
    bx0, bx1, by = x0 + 90, x0 + w - 90, y0 + h
    o.append(f'<path d="M {bx0} {by-6} L {bx0+26} {by-70} L {bx1-26} {by-70} L {bx1} {by-6} Z" fill="#23264A" stroke="#4A4F86" stroke-width="8" stroke-linejoin="round"/>')
    for hx in (bx0 + 70, bx1 - 70):
        o.append(f'<circle cx="{hx}" cy="{by-36}" r="11" fill="#0B0C16"/>')
    return "\n".join(o)


def pixel_play():
    # A chunky pixel-art play triangle, one colour per row (a nod to the
    # rainbow raster bars of the 8/16-bit demo scene).
    u = 44
    rows = 9
    colors = ["#FF5F6D", "#FF8A6A", "#FFB86B", "#FFD166", "#7CE38B",
              "#5CE1E6", "#5CB8F0", "#7D94FF", "#8E7CFF"]
    width = 10 * u
    height = rows * u
    x0 = C - width * 0.42
    y0 = C - height / 2
    gap = 5
    o = []
    for r in range(rows):
        cells = 2 * (min(r, rows - 1 - r) + 1)
        for c in range(cells):
            o.append(f'<rect x="{x0 + c*u + gap/2}" y="{y0 + r*u + gap/2}" width="{u-gap}" height="{u-gap}" rx="4" fill="{colors[r]}"/>')
    return "\n".join(o)


def svg(body, bg=True, crop=False):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VB if crop else f'0 0 {S} {S}'}" width="{S}" height="{S}">\n{BG if bg else ""}\n{body}\n</svg>\n'


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("a-chip", chip), ("b-cassette", cassette), ("c-pixel-play", pixel_play)):
        (out / f"{name}.svg").write_text(svg(fn(), crop=True))
        (out / f"{name}-fg.svg").write_text(svg(fn(), bg=False))
