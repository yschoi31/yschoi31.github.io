"""Generate GIF-like storyboard SVG explainers.
Usage: python3 _tools/gen_explainers.py _includes/explainers
Palette follows the LaFlash figures: ~70% neutral gray, ~20% blue, ~10% red.
Each scene is a <g class="sc">; animation helpers (fade/pop/move/grow/flow) are styled in
_sass/_custom.scss and driven by assets/js/storyboard.js."""
import os, random, sys

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

# --- LaFlash palette -------------------------------------------------------
K, INK, DARK, MUTED, LINE = "#000000", "#333333", "#404040", "#7f7f7f", "#a5a5a5"
G3, G4, G5, G6 = "#bfbfbf", "#d9d9d9", "#e8e8e8", "#f2f2f2"
BLUE, BLUE_DK, BLUE_MID, BLUE_LT = "#0a6bd8", "#06468c", "#56a3f8", "#c9e1fc"
RED, RED_LT = "#ee0000", "#fbd0d0"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def a(cls=None, d=None, extra=None):
    out = f' class="{cls}"' if cls else ""
    st = ([f"--d:{d}s"] if d is not None else []) + ([extra] if extra else [])
    return out + (f' style="{";".join(st)}"' if st else "")


def T(x, y, s, size=13, w=400, fill=INK, anchor="middle", cls=None, d=None):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}"{a(cls, d)}>{esc(s)}</text>')


def R(x, y, w, h, fill="#fff", stroke=LINE, rx=6, sw=1.5, cls=None, d=None, dash=None, extra=None, op=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{op}"' if op is not None else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{ds}{o}{a(cls, d, extra)}/>')


def C(cx, cy, r, fill="#fff", stroke=LINE, sw=1.5, cls=None, d=None):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{a(cls, d)}/>'


def P(dd, stroke=INK, sw=2, marker=None, cls=None, d=None, dash=None):
    m = f' marker-end="url(#{marker})"' if marker else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{dd}" fill="none" stroke="{stroke}" stroke-width="{sw}"{ds}{m}{a(cls, d)}/>'


def half(cx, cy, r, side, fill, cls=None, d=None, extra=None):
    sweep = 0 if side == "L" else 1
    return (f'<path d="M{cx},{cy - r} A{r},{r} 0 0 {sweep} {cx},{cy + r} Z" fill="{fill}" '
            f'stroke="#fff" stroke-width="1.2"{a(cls, d, extra)}/>')


def G(inner, cls=None, d=None, extra=None):
    return f"<g{a(cls, d, extra)}>{inner}</g>"


def markers(p):
    out = "<defs>"
    for name, col in [("r", RED), ("b", BLUE), ("k", INK), ("m", MUTED)] + ([("a", K)] if p == "lf" else []):
        out += (f'<marker id="{p}-{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
                f'markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker>')
    return out + "</defs>"


def title(s):
    return T(400, 42, s, 16, 800, K)


def takeaway(s, color=BLUE, d=2.2, y=322):
    return T(400, y, s, 15, 700, color, cls="fade", d=d)


def tile(x, y, w, h, big, label, sub=None, d=0.0, big_size=32):
    s = R(x, y, w, h, fill=G6, stroke="none", rx=10)
    s += T(x + 18, y + 44, big, big_size, 800, BLUE, "start")
    s += T(x + 18, y + 68, label, 13, 700, INK, "start")
    if sub:
        s += T(x + 18, y + 87, sub, 11, 400, MUTED, "start")
    return G(s, "pop", d)


def scene(name, cap, body, dur=None):
    du = f' data-dur="{dur}"' if dur else ""
    return f'<g class="sc"{du} data-title="{esc(name)}" data-cap="{esc(cap)}">{body}</g>'


def svg(slug, label, scenes, h=350):
    return (f'<figure class="sb" id="sb-{slug}" data-interval="6000"><div class="sb-stage">'
            f'<svg viewBox="0 0 800 {h}" role="img" aria-label="{esc(label)}">{markers(slug)}'
            f'<rect x="0" y="0" width="800" height="{h}" fill="#fff"/>' + "".join(scenes) + "</svg></div></figure>\n")


def write(slug, content):
    with open(os.path.join(OUT, f"{slug}.html"), "w") as f:
        f.write(content)


# ---------------------------------------------------------------------------
def elmoe():
    p = "el"
    ext = [(505 + 44 * i, 165 + 50 * r) for r in range(2) for i in range(6)]

    def frame():
        s = R(60, 80, 280, 76, fill=BLUE_LT, stroke=BLUE)
        s += T(78, 106, "HB memory", 14, 800, BLUE_DK, "start")
        s += T(78, 124, "fast · small", 11, 400, BLUE_DK, "start")
        for x in [85, 135, 185, 235, 285]:
            s += R(x, 158, 14, 30, fill=G3, stroke="none", rx=2)
        s += R(60, 190, 280, 56, fill=G6, stroke=INK)
        s += T(200, 223, "xPU", 14, 700)
        s += R(470, 80, 280, 166, fill=G6, stroke=LINE)
        s += T(610, 106, "External DRAM · large · slow", 12, 700, MUTED)
        return s

    s1 = title("Decode is memory-bound, and fast memory is small") + frame()
    for (x, y) in ext:
        s1 += C(x, y, 15, "#fff", MUTED)
    s1 += G(R(200, 90, 128, 56, fill="#fff", stroke=RED, dash="5 4") + T(264, 123, "draft model?", 12, 700, RED), "fade", 1.4)
    s1 += G(P("M214,96 L314,140", RED, 3) + P("M314,96 L214,140", RED, 3), "pop", 2.0)
    s1 += P("M468,218 L348,218", RED, 3, marker=f"{p}-r", cls="fade flow slow", d=0.4)
    s1 += takeaway("Weights stream from slow DRAM every step; no room for a draft model.", RED, 2.4)

    s2 = title("MoE is elastic: hot experts × MSB bits") + frame()
    hot = [0, 3, 7, 10]
    for k, (x, y) in enumerate(ext):
        s2 += half(x, y, 15, "L", BLUE)
        s2 += half(x, y, 15, "R", G3)
        if k in hot:
            s2 += C(x, y, 19, "none", INK, 2.5, cls="pop", d=0.3)
    finals = [(215, 120), (250, 120), (285, 120), (320, 120)]
    for j, k in enumerate(hot):
        ex, ey = ext[k]
        fx, fy = finals[j]
        s2 += half(fx, fy, 14, "L", BLUE, cls="move", d=0.9 + 0.25 * j, extra=f"--dx:{ex - fx}px;--dy:{ey - fy}px")
    s2 += G(half(500, 276, 8, "L", BLUE) + half(500, 276, 8, "R", G3) + T(514, 280, "MSB 4b + LSB 4b", 11, 600, INK, "start") +
            C(640, 276, 9, "none", INK, 2.5) + T(655, 280, "hot expert", 11, 600, INK, "start"), "fade", 0.2)
    s2 += takeaway("Hot experts' MSB slices in HB = a free self-draft.", BLUE, 2.2)

    s3 = title("Draft in HB, verify once")
    s3 += T(60, 112, "Draft", 15, 800, BLUE, "start")
    for i in range(4):
        x = 150 + 52 * i
        s3 += G(R(x, 92, 44, 32, fill=BLUE_LT, stroke=BLUE) + T(x + 22, 113, f"t{i + 1}", 13, 700, BLUE_DK), "pop", 0.3 + 0.3 * i)
        s3 += T(x + 22, 84, "✓", 15, 800, BLUE, cls="pop", d=2.6 + 0.1 * i)
    s3 += T(60, 186, "Verify", 15, 800, INK, "start")
    s3 += R(150, 166, 200, 34, fill=G6, stroke=INK, cls="growx", d=1.6)
    s3 += T(250, 188, "full model, one pass", 12, 700, INK, cls="fade", d=2.2)
    s3 += tile(420, 70, 330, 100, "6.6×", "speedup · 4.4× energy eff.", "vs. naive MoE on xPU", 0.6)
    s3 += tile(420, 184, 330, 100, "2.2×", "speedup · 1.4× energy eff.", "vs. prior accelerators", 1.2)
    return svg(p, "ELMoE-3D explainer", [
        scene("Problem", "MoE decoding is memory-bound, and fast hybrid-bonded (HB) memory is too small for a separate draft model.", s1),
        scene("Idea", "The MSB slices of the hot experts fit in HB and act as a draft model taken from the target model itself.", s2),
        scene("Result", "Drafts run at HB bandwidth and are verified in one pass: <b>6.6× faster</b> than naive MoE serving.", s3),
    ])


# ---------------------------------------------------------------------------
def slicemoe():
    p = "sm"
    flash = [(502 + 38 * i, 150 + 50 * r) for r in range(2) for i in range(7)]

    def dram():
        return R(50, 80, 310, 150, fill="#fff", stroke=BLUE, sw=2) + T(205, 104, "DRAM cache", 13, 800, BLUE_DK)

    s1 = title("DRAM holds only a few experts") + dram()
    s1 += R(470, 80, 290, 150, fill=G6, stroke=LINE) + T(615, 104, "Flash (all experts)", 13, 700, MUTED)
    for (x, y) in flash:
        s1 += C(x, y, 13, "#fff", MUTED)
    for x in [120, 205, 290]:
        s1 += C(x, 160, 26, DARK, "none")
    s1 += C(616, 150, 17, "none", RED, 3, cls="pop", d=0.8)
    s1 += P("M598,155 L366,165", RED, 3, marker=f"{p}-r", cls="fade flow", d=1.1)
    s1 += T(425, 148, "miss", 13, 800, RED, cls="fade blink", d=1.2)
    s1 += takeaway("A Flash miss is ~10× slower and >50× more energy.", RED, 1.8)

    s2 = title("Cache bit-slices, not whole experts") + dram()
    xs = [85, 130, 175, 220, 265, 310]
    for i, x in enumerate(xs):
        s2 += half(x, 160, 20, "L", BLUE, cls="pop", d=0.2 + 0.15 * i)
    for i in [0, 1]:
        s2 += half(xs[i], 160, 20, "R", G3, cls="pop", d=1.3)
    s2 += T(205, 212, "≈2× experts in the same space", 12, 700, BLUE, cls="fade", d=1.1)
    hs = [118, 62, 44, 32, 22, 14]
    for i, h in enumerate(hs):
        s2 += R(500 + 40 * i, 220 - h, 26, h, fill=BLUE if i == 0 else G3, stroke="none", rx=3, cls="grow", d=0.4 + 0.08 * i)
    s2 += T(536, 114, "critical → full bits", 12, 800, BLUE, "start", "fade", 1.5)
    s2 += T(580, 156, "rest → MSB only", 12, 700, MUTED, "start", "fade", 1.8)
    s2 += takeaway("Miss rate drops; only critical experts pay for full precision.", BLUE, 2.2)

    s3 = title("AMAT keeps the MSB slice accurate")
    for row, (y, lab) in enumerate([(84, "weight"), (150, "zero-point")]):
        s3 += T(48, y - 6, lab, 12, 700, INK, "start")
        for i in range(8):
            x = 48 + 40 * i
            s3 += R(x, y, 36, 32, fill=BLUE if i < 4 else G3, stroke="none", rx=5, cls="pop", d=0.2 + 0.05 * i + 0.5 * row)
        s3 += P(f"M208,{y + 2} L208,{y + 30}", RED, 2.5, dash="4 3", cls="fade", d=1.4)
    s3 += T(208, 220, "truncate the zero-point too", 13, 700, INK, cls="fade", d=1.7)
    s3 += T(208, 240, "no calibration · no extra copy", 12, 400, MUTED, cls="fade", d=1.9)
    s3 += tile(430, 64, 330, 100, "2.37×", "lower decode energy", "vs. high-bit Cache-Prior", 0.6)
    s3 += tile(430, 178, 330, 100, "1.81×", "faster decoding", "near high-bit accuracy", 1.1)
    return svg(p, "SliceMoE explainer", [
        scene("Problem", "On-device MoE caches a few experts in DRAM; every miss goes to slow, power-hungry Flash.", s1),
        scene("Idea", "Cache MSB/LSB slices instead: about twice as many experts fit, and only critical experts load full bits.", s2),
        scene("Result", "Asymmetric Matryoshka Quantization keeps the MSB slice accurate: <b>up to 2.37× lower energy</b>.", s3),
    ])


# ---------------------------------------------------------------------------
def sevedo():
    p = "sv"
    s1 = title("SVD splits a layer into two costly paths")
    s1 += R(40, 80, 120, 120, fill=G4, stroke="none", rx=4) + T(100, 146, "W", 22, 800, INK)
    s1 += T(182, 148, "=", 24, 700)
    s1 += R(205, 80, 24, 120, fill=DARK, stroke="none", rx=3, cls="pop", d=0.3)
    s1 += R(240, 80, 110, 24, fill=DARK, stroke="none", rx=3, cls="pop", d=0.4)
    s1 += T(378, 148, "+", 24, 700, cls="fade", d=0.6)
    s1 += R(400, 80, 120, 120, fill=G6, stroke=LINE, rx=4, cls="pop", d=0.6) + T(460, 146, "R", 22, 800, MUTED, cls="fade", d=0.6)
    s1 += T(278, 226, "low-rank, high precision", 12, 700, INK, cls="fade", d=0.5)
    s1 += T(460, 226, "low-bit residual", 12, 700, MUTED, cls="fade", d=0.7)
    for i, (lab, frac, val) in enumerate([("ops", 0.0251, "2.51%"), ("power", 0.46, "46%")]):
        y = 104 + 36 * i
        s1 += T(570, y + 13, lab, 12, 600, MUTED, "start")
        s1 += R(620, y, max(4, 140 * frac), 18, fill=RED if i else G3, stroke="none", rx=3, cls="growx", d=1.0 + 0.4 * i)
        s1 += T(628 + max(4, 140 * frac), y + 14, val, 12, 800, RED if i else INK, "start", "fade", 1.3 + 0.4 * i)
    s1 += T(570, 86, "low-rank path", 12, 800, INK, "start")
    s1 += takeaway("A tiny path burns half the power; group quant adds FP sums.", RED, 2.2)

    s2 = title("HGQ: integer inside, float once")
    random.seed(3)
    base, gw, sgmax, levels, shifts = 220, 120, [26, 47, 110, 52], [27.5, 55, 110, 55], [">>2", ">>1", ">>0", ">>1"]
    for g in range(4):
        gx = 50 + gw * g
        for b in range(8):
            h = sgmax[g] if b == 4 else sgmax[g] * (0.35 + 0.65 * random.random())
            s2 += R(gx + 6 + 13.5 * b, base - h, 9, h, fill=G3, stroke="none", rx=1.5, cls="grow", d=0.1 + 0.03 * b)
        s2 += P(f"M{gx + 2},{base - levels[g]} L{gx + gw - 10},{base - levels[g]}", BLUE, 2.5, cls="growx", d=0.9 + 0.2 * g)
        s2 += G(R(gx + 30, base + 12, 50, 24, fill="#fff", stroke=BLUE, rx=12) + T(gx + 55, base + 29, shifts[g], 13, 800, BLUE), "pop", 1.1 + 0.2 * g)
    s2 += T(285, 78, "one FP16 scale per 128 · shift per 32", 12, 700, INK)
    for i, (lab, col, bg) in enumerate([("INT MAC", INK, G6), ("shift ≫k", BLUE, BLUE_LT), ("INT accumulate", INK, G6), ("1 FP multiply", RED, RED_LT)]):
        y = 74 + 48 * i
        s2 += G(R(580, y, 180, 32, fill=bg, stroke=col) + T(670, y + 21, lab, 13, 700, col), "pop", 1.4 + 0.25 * i)
    s2 += takeaway("75% of FP accumulations become integer shifts.", BLUE, 2.6)

    s3 = title("SVD-MP: high precision only where needed")
    s3 += R(40, 70, 130, 150, fill=G6, stroke=LINE, rx=4) + T(105, 238, "L₁", 13, 800)
    for i, y in enumerate([86, 158]):
        s3 += R(40, y, 130, 12, fill=BLUE, stroke="none", rx=2, cls="growx", d=0.4 + 0.3 * i)
    s3 += R(200, 70, 170, 66, fill=G6, stroke=LINE, rx=4) + T(285, 154, "L₂", 13, 800)
    s3 += R(200, 70, 170, 14, fill=BLUE, stroke="none", rx=2, cls="growx", d=0.8)
    s3 += T(285, 196, "salient channels, found offline", 12, 700, BLUE, cls="fade", d=1.2)
    s3 += T(285, 214, "share one bit-sliced PE", 12, 400, MUTED, cls="fade", d=1.4)
    s3 += tile(430, 64, 330, 100, "13.8 TOPS/W", "peak energy efficiency", "28 nm", 0.6, 28)
    s3 += tile(430, 178, 330, 100, "−36.1%", "energy from HGQ", "vs. G32 group quantization", 1.1, 28)
    return svg(p, "SeVeDo explainer", [
        scene("Problem", "SVD makes 4-bit possible, but the tiny low-rank path takes 46% of power and group quantization adds FP sums.", s1),
        scene("Idea 1", "Hierarchical group quantization: one FP scale per base group, power-of-two shifts per sub-group.", s2),
        scene("Idea 2 · Result", "Only SVD-identified salient channels run at high precision: <b>13.8 TOPS/W</b> peak.", s3),
    ])


# ---------------------------------------------------------------------------
def laflash():
    """Redrawn from the paper figures (3-6, 9, 10, 11, 14, 16, 17) and played over time."""
    p = "lf"
    AO = "#2a87f5"  # active outline

    def lin(inner, cls, d, t, extra=""):
        return G(inner, cls, d, f"--t:{t}s" + (";" + extra if extra else ""))

    def star(cx, cy, r, cls=None, d=None):
        import math
        pts = " ".join(f"{cx + (r if i % 2 == 0 else r * .42) * math.sin(i * math.pi / 5):.1f},"
                       f"{cy - (r if i % 2 == 0 else r * .42) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
        return f'<polygon points="{pts}" fill="{RED}"{a(cls, d)}/>'

    def cross(cx, cy, cls=None, d=None, s=7):
        return G(P(f"M{cx - s},{cy - s} L{cx + s},{cy + s} M{cx + s},{cy - s} L{cx - s},{cy + s}", K, 2.6), cls, d)

    def axes(x, y, w, h, down=False):
        """Black L-shaped axes; down=True puts the origin at the top-left (plane axis)."""
        if down:
            return P(f"M{x},{y} H{x + w}", K, 2, f"{p}-a") + P(f"M{x},{y} V{y + h}", K, 2, f"{p}-a")
        return P(f"M{x},{y + h} H{x + w}", K, 2, f"{p}-a") + P(f"M{x},{y + h} V{y}", K, 2, f"{p}-a")

    # ---- BE vs. CDA (Fig. 6) ------------------------------------------------
    T0, DT, N = 0.8, 1.15, 6
    be = [[(0, "m"), (1, "x"), (2, "r"), (3, "m"), (4, "x"), (5, "r")],
          [(1, "r"), (2, "x"), (4, "r"), (5, "x")],
          [(0, "m"), (1, "m"), (2, "x"), (3, "r"), (4, "x")],
          [(2, "r"), (3, "x"), (4, "r"), (5, "m")]]
    cda = [[(t, "k" if t in (1, 4) else "m") for t in range(N)],
           [(t, "m" if t in (1, 4) else "k") for t in range(N)]]

    def timeline(x0, name, sub, rows):
        gx, pit, cw, ch, gy = x0 + 82, 47, 40, 26, 74
        s = T(x0 + 190, 30, name, 16, 700, K) + T(x0 + 190, 49, sub, 13, 400, MUTED)
        s += axes(gx - 8, gy - 10, 302, 142)
        s += T(gx + 290, gy + 149, "Turns", 12, 400, K, "end")
        n_re = 0
        for r, row in enumerate(rows):
            y = gy + 32 * r
            s += T(gx - 16, y + 18, f"Request {r}", 13, 400, K, "end")
            for t, k in row:
                x, d = gx + pit * t, round(T0 + DT * t, 2)
                cx, cy = x + cw / 2, y + ch / 2
                if k == "x":
                    s += cross(cx, cy, "pop", d)
                    continue
                s += R(x, y, cw, ch, G5 if k == "k" else BLUE_LT, LINE if k == "k" else AO, 7, 1.8, "fade", d)
                if k == "m":
                    s += C(cx, cy, 6.5, BLUE, "none", 0, "pop", d + .2)
                if k == "r":
                    s += star(cx, cy, 9.5, "pop", d + .2)
                    n_re += 1
        # what the same two-context memory holds at each turn
        my = 246
        s += T(gx - 16, my + 13, "HBF", 13, 700, K, "end") + T(gx - 16, my + 28, "capacity", 11, 400, MUTED, "end")
        s += R(gx - 4, my - 6, 2 * 88 + 14, 42, "#fff", K, 4, 2)
        for t in range(N):
            live = [(r, k) for r, row in enumerate(rows) for (tt, k) in row if tt == t and k != "x"]
            inner = ""
            for i, (r, k) in enumerate(live):
                inner += R(gx + 2 + 92 * i, my, 86, 30, G5 if k == "k" else BLUE_LT, LINE if k == "k" else AO, 6, 1.8)
                inner += T(gx + 45 + 92 * i, my + 20, f"Request {r}", 12, 400, K)
            d = round(T0 + DT * t, 2)
            s += G(inner, "fade", d) if t == N - 1 else G(G(inner, "fade", d), "out", round(d + DT, 2))
        # recomputation counter
        s += T(gx - 16, 312, "Recompute", 12, 700, RED if n_re else K, "end")
        if n_re:
            i = 0
            for t in range(N):
                for row in rows:
                    if (t, "r") in row:
                        s += star(gx + 6 + 22 * i, 308, 9, "pop", round(T0 + DT * t + .35, 2))
                        i += 1
            s += T(gx + 14 + 22 * i, 313, f"{n_re}", 15, 700, RED, "start", "pop", T0 + DT * N)
        else:
            s += T(gx - 2, 313, "0", 15, 700, BLUE, "start", "pop", T0 + DT * N)
        # time cursor
        s += lin(P(f"M{gx + pit * N - 4},{gy - 8} V{gy + 130}", MUTED, 1.5, dash="4 3"), "move lin", T0 - .1, DT * N, f"--dx:{-pit * N}px")
        return s

    s3 = timeline(8, "Batch Expansion", "more requests, dormant states evicted", be)
    s3 += P("M400,20 V318", G4, 1.5)
    s3 += timeline(412, "CDA (proposed)", "fewer requests, dormant states retained", cda)
    lx, ly = 84, 346
    s3 += R(lx, ly - 11, 18, 13, BLUE_LT, AO, 3, 1.6) + T(lx + 25, ly, "Active", 12, 400, K, "start")
    s3 += R(lx + 92, ly - 11, 18, 13, G5, LINE, 3, 1.6) + T(lx + 117, ly, "Retained (dormant)", 12, 400, K, "start")
    s3 += cross(lx + 256, ly - 4, s=5) + T(lx + 270, ly, "Evicted", 12, 400, K, "start")
    s3 += C(lx + 346, ly - 4, 5.5, BLUE, "none") + T(lx + 358, ly, "Memory access", 12, 400, K, "start")
    s3 += star(lx + 474, ly - 4, 8) + T(lx + 488, ly, "Recomputation", 12, 400, K, "start")

    # ---- data mapping (Fig. 11) ---------------------------------------------
    LEN = {0: 8, 1: 5, 2: 6, 3: 4, 4: 2, 5: 5, 6: 4, 7: 7}
    COL = {0: BLUE_LT, 1: BLUE_MID, 2: BLUE, 3: BLUE_DK}
    DOR = {0: G3, 2: MUTED, 4: G4, 5: G3, 6: MUTED, 7: DARK}
    WAKE = {5: G3, 7: DARK}
    BEFORE, AFTER = (0, 1, 2, 3), (1, 3, 5, 7)

    def m_flashaccel():
        rows = [0, 4, 1, 5, 2, 3, 6, 7]
        return [(q, r, c) for r, q in enumerate(rows) for c in range(LEN[q])]

    def m_hbflex():
        out = []
        for base, (x, y) in enumerate([(0, 2), (1, 7), (6, 5), (3, 4)]):
            for k in (0, 1):
                nx, ny = [(LEN[q] + 1 - k) // 2 for q in (x, y)]
                w = (LEN[x] + 1) // 2
                out += [(x, 2 * base + k, c) for c in range(nx)] + [(y, 2 * base + k, w + c) for c in range(ny)]
        return out

    def m_flint():
        return [(q, r, c) for c, q in enumerate([0, 1, 2, 3, 4, 5, 6, 7]) for r in range(LEN[q])]

    GROUP = {0: 0, 3: 0, 5: 0, 6: 0, 1: 1, 2: 1, 4: 1, 7: 1}
    SLOW = {0: 0, 3: 1, 5: 2, 6: 3, 1: 0, 2: 1, 7: 2}
    FAST = {0: 4, 5: 5, 1: 4, 2: 5, 4: 6, 7: 7}

    def m_laflash():
        out = []
        for q in range(8):
            base = 4 * GROUP[q]
            for i in range(LEN[q]):
                c = SLOW[q] if (i < 4 and q in SLOW) else FAST[q]
                out.append((q, base + i % 4, c))
        return out

    def util(cells, act):
        per = {}
        for q, r, c in cells:
            if q in act:
                per[r] = per.get(r, 0) + 1
        n = max(per.values())
        return [(1, sum(v > k for v in per.values()) / 8) for k in range(n)]

    def cell(x, y, w, h, q, t_sw):
        """A page: requests 0/2 go dormant and 5/7 wake up at t_sw."""
        dsh = R(x, y, w, h, "#fff", DOR.get(q, G3), 1.5, 1.3, dash="3 2")
        if q in (4, 6) or t_sw is None and q > 3:
            return dsh
        if q in (1, 3) or t_sw is None:
            return R(x, y, w, h, COL[q], "none", 1.5, 0)
        if q in (0, 2):
            return G(dsh, "fade", t_sw) + R(x, y, w, h, COL[q], "none", 1.5, 0, "out", t_sw)
        return dsh + R(x, y, w, h, WAKE[q], RED, 1.5, 1.8, "fade", t_sw)

    U, T1, TS = 0.5, 0.8, 5.4   # seconds per normalized read, first read, state transition
    T2 = TS + 1.2
    LF1, LF2 = [(1, 1), (1, 1), (.63, 1), (.45, .75)], [(1, 1), (1, 1), (.45, .75), (.38, 1)]

    def bars(x, yb, ux, hh, segs, d0, u):
        s, t = "", 0
        for w, v in segs:
            bx, bw, bh = x + ux * t, ux * w, hh * v
            b = R(bx, yb - bh, bw, bh, G6, "none", 0, 0) + P(f"M{bx:.1f},{yb - bh:.1f} h{bw:.1f}", K, 1.8)
            b += P(f"M{bx + bw:.1f},{yb - bh:.1f} V{yb}", K, 1, dash="2 2")
            s += lin(b, "growx lin", round(d0 + u * t, 2), round(u * w, 2))
            t += w
        return s, t

    def panel(x0, name, sub, cells, ours, bw, blk):
        gx, gy, px, py, w, h = x0 + 24, 80, 19.5, 14.5, 16, 10.5
        col = BLUE if ours else K
        s = T(x0 + 100, 22, name, 16, 700, col) + T(x0 + 100, 40, sub, 11.5, 400, MUTED)
        s += axes(gx - 6, gy - 7, 172, 128, True)
        s += T(gx + 76, gy - 13, "Pages", 11.5, 400, K)
        s += f'<g style="transform-box:view-box" transform="rotate(-90 {gx - 13} {gy + 56})">' + T(gx - 13, gy + 56, "Plane", 11.5, 400, K) + "</g>"
        if ours:
            s += R(gx - 3, gy - 3.5, 4 * 18.5 + 3, 8 * py + 3, "none", LINE, 2, 1.3)
            s += R(gx + 4 * 18.5 + 3, gy - 3.5, 4 * 18.5 + 3, 8 * py + 3, "none", RED, 2, 1.3)
        for q, r, c in cells:
            s += cell(round(gx + (18.5 * c + (6 if c > 3 else 0) if ours else px * c), 1), round(gy + py * r, 1), w, h, q, TS)
        yb, hh = 262, 42
        s += axes(gx - 6, yb - hh - 10, 172, hh + 10)
        s += T(gx - 10, yb - hh + 4, "100", 9.5, 400, K, "end") + T(gx - 10, yb, "0", 9.5, 400, K, "end")
        a1, n1 = bars(gx - 6, yb, px, hh, LF1 if ours else util(cells, BEFORE), T1, U)
        a2, n2 = bars(gx - 6, yb, px, hh, LF2 if ours else util(cells, AFTER), T2, U)
        f = lambda n: f"{n:g}"
        a1 += T(gx - 6 + px * n1, yb + 15, f(round(n1, 2)), 13, 700, col, cls="pop", d=round(T1 + U * n1, 2))
        a2 += T(gx - 6 + px * n2, yb + 15, f(round(n2, 2)), 13, 700, col, cls="pop", d=round(T2 + U * n2, 2))
        s += G(a1, "out", TS) + a2
        e = T2 + 4.2
        for i, (lab, v) in enumerate([("Avg. BW util.", bw), ("Avg. block util.", blk)]):
            bad = v < 60
            s += T(x0 + 54 + 94 * i, 303, lab, 11, 400, MUTED, cls="fade", d=e)
            s += T(x0 + 54 + 94 * i, 321, f"{v}%", 15, 700, RED if bad else col, cls="pop", d=e + .1)
        return s

    s4 = ""
    for i, (n, sub, m, bw, blk) in enumerate([
            ("FlashAccel", "one plane per request", m_flashaccel, 32, 83),
            ("HBFlex", "requests share planes", m_hbflex, 46, 79),
            ("Flint", "every request on all planes", m_flint, 63, 55),
            ("LaFlash", "session groups + fast pages", m_laflash, 63, 74)]):
        s4 += panel(6 + 198 * i, n, sub, m(), i == 3, bw, blk)
    s4 += G(R(286, 290, 228, 26, "#fff", RED, 13, 1.6) + T(400, 308, "State transition: 2 sleep, 2 wake", 12.5, 700, RED), "flash", TS - .5)
    lx, ly = 40, 346
    for i in range(4):
        s4 += R(lx + 17 * i, ly - 10, 14, 10, COL[i], "none", 1.5, 0)
    s4 += T(lx + 74, ly, "Active", 12, 400, K, "start")
    for i, c in enumerate([G4, G3, MUTED, DARK]):
        s4 += R(lx + 132 + 17 * i, ly - 10, 14, 10, "#fff", c, 1.5, 1.3, dash="3 2")
    s4 += T(lx + 206, ly, "Dormant", 12, 400, K, "start")
    for i, c in enumerate([G3, DARK]):
        s4 += R(lx + 278 + 18 * i, ly - 10, 14, 10, c, RED, 1.5, 1.8)
    s4 += T(lx + 319, ly, "Just woken", 12, 400, K, "start")
    s4 += T(770, ly, "Chart: BW util. (%) over normalized read latency", 11, 400, MUTED, "end")

    # ---- how LaFlash maps (Fig. 11b) ----------------------------------------
    S1, S2, S3 = 3.0, 6.2, 9.4
    gx, gy, px, py, w, h = 64, 98, 33, 23, 27, 16
    order0 = [0, 3, 5, 6, 1, 2, 4, 7]
    P1C = {0: 0, 3: 2, 5: 3, 6: 5, 1: 0, 2: 2, 4: 4, 7: 5}

    def yy(r, grp):
        return gy + py * r + (12 if grp and r >= 4 else 0)

    s5 = axes(gx - 8, gy - 10, 292, 214, True) + T(gx + 130, gy - 18, "Pages", 13, 400, K)
    s5 += f'<g style="transform-box:view-box" transform="rotate(-90 {gx - 18} {gy + 96})">' + T(gx - 18, gy + 96, "Plane", 13, 400, K) + "</g>"
    s5 += G(P(f"M{gx - 4},{gy + 4 * py + 2.5} H{gx + 8 * px + 4}", RED, 2), "fade", S1 + .9)
    s5 += G(R(gx - 5, gy - 5, 4 * px + 3, 8 * py + 16, "none", LINE, 3, 2) +
            R(gx + 4 * px + 3, gy - 5, 4 * px + 3, 8 * py + 16, "none", RED, 3, 2) +
            T(gx + 2 * px, gy + 8 * py + 28, "Slow pages", 13, 400, MUTED) +
            T(gx + 6 * px, gy + 8 * py + 28, "Fast pages", 13, 700, RED), "fade", S2 + .9)
    for r0, q in enumerate(order0):
        for i in range(LEN[q]):
            b = 4 * GROUP[q]
            x0, y0 = gx + px * i, yy(r0, False)
            x1, y1 = gx + px * (P1C[q] + i // 4), yy(b + i % 4, True)
            c2 = SLOW[q] if (i < 4 and q in SLOW) else FAST[q]
            x2, y2 = gx + px * c2 + (8 if c2 > 3 else 0), y1
            c = cell(x2, y2, w, h, q, S3)
            c = G(c, "move", S1, f"--dx:{x0 - x1}px;--dy:{y0 - y1}px")
            s5 += G(c, "move", S2, f"--dx:{x1 - x2}px;--dy:0px")
    tabs = [("Ctx Length Imbalance", "one request per plane", 0.2, 8),
            ("1. Session Grouping", "similar Σ(Ctx Len) per group", S1, 4),
            ("2. Fast-Page Allocation", "residual imbalance in fast pages: 1/3 parallelism required", S2, 3.08),
            ("3. Group FIFO", "group-wise admission on state transitions", S3, 2.83)]
    cells0 = [(q, r, c) for r, q in enumerate(order0) for c in range(LEN[q])]
    segs = [util(cells0, BEFORE), [(1, 1), (1, .625), (1, 1), (1, .25)], LF1, LF2]
    cx0, yb, ux, hh = 440, 244, 37, 110
    s5 += axes(cx0, yb - hh - 16, 326, hh + 16)
    s5 += T(cx0 - 8, yb - hh + 5, "100", 12, 400, K, "end") + T(cx0 - 8, yb - hh / 2 + 5, "50", 12, 400, K, "end") + T(cx0 - 8, yb + 4, "0", 12, 400, K, "end")
    s5 += T(cx0, yb - hh - 24, "BW Util (%)", 13, 400, K)
    s5 += T(cx0 + 150, yb + 36, "Normalized Latency per HBF Read", 13, 400, K)
    for i, (nm, sub, d, lat) in enumerate(tabs):
        b, n = bars(cx0, yb, ux, hh, segs[i], d + 1.0 if i else .6, .14)
        b += T(cx0 + ux * n, yb + 18, f"{lat:g}", 15, 700, BLUE if i else K, cls="pop", d=round((d + 1.0 if i else .6) + .14 * n, 2))
        hd = T(40, 32, nm, 18, 700, K, "start") + T(40, 53, sub, 13.5, 400, RED if i else MUTED, "start")
        g = G(hd, "fade", d) + b
        s5 += g if i == 3 else G(g, "out", round(tabs[i + 1][2] - .05, 2))
        s5 += T(cx0 + 18 + 78 * i, 322, f"{lat:g}", 20 if i == 3 else 17, 700, BLUE if i == 3 else MUTED, cls="pop", d=d + 1.6)
        if i:
            s5 += T(cx0 - 21 + 78 * i, 321, "▶", 12, 400, K, cls="fade", d=d + 1.5)

    # ---- agent states (Fig. 3, 4) -------------------------------------------
    def hexa(x, y, u, hh, fill=G6, cls=None, d=None):
        c = 4
        return (f'<path d="M{x},{y} l{c},{-hh / 2} h{u - 2 * c} l{c},{hh / 2} l{-c},{hh / 2} h{-(u - 2 * c)} Z" '
                f'fill="{fill}" stroke="{K}" stroke-width="1.5"{a(cls, d)}/>')

    def states(x0, name, labels, rows, t0, dt):
        gx, gy, pit, cw, ch, rp = x0 + 78, 92, 42, 35, 34, 52
        s = T(gx + 102, 34, name, 15, 700, K)
        s += axes(gx - 10, gy - 22, 232, 190) + T(gx + 214, gy + 188, "Turns", 13, 400, K, "end")
        for r, (lab, row) in enumerate(zip(labels, rows)):
            y = gy + rp * r
            s += T(gx - 18, y + 22, lab, 13, 400, K, "end")
            for t, k in enumerate(row):
                if k == "A":
                    s += R(gx + pit * t, y, cw, ch, BLUE_LT, AO, 7, 1.8, "pop", round(t0 + dt * t, 2))
                elif k == "D":
                    s += R(gx + pit * t, y, cw, ch, "#f9f9f9", G3, 7, 1.8, "fade", round(t0 + dt * t, 2), "4 3")
        return s, gx, gy, pit, cw, ch, rp

    t0, dt = .6, 1.1
    s1, gx, gy, pit, cw, ch, rp = states(2, "Tool Calls (0.1–100 s)", ["Request 0", "Request 1", "Request 2"],
                                         ["ADDAD", "-ADDD", "--ADD"], t0, dt)
    for r, c, n in [(0, 1, 1.6), (0, 4, .6), (1, 2, 2.6), (2, 3, 1.6)]:
        x, y, w = gx + pit * c - 3.5, gy + rp * r + ch / 2, pit * n
        s1 += P(f"M{x},{y - 20} V{y + 20}", RED, 2, cls="fade", d=round(t0 + dt * c - .2, 2))
        s1 += lin(P(f"M{x},{y} H{x + w}", RED, 2, f"{p}-r"), "growx lin", round(t0 + dt * c, 2), round(dt * n, 2))
    b, gx, gy, pit, cw, ch, rp = states(310, "Graph Transitions (~10 s)", ["Node A", "Node B", "Node C"],
                                        ["ADDAD", "-ADDA", "--ADD"], t0, dt)
    s1 += b
    for (c, r0, r1) in [(0, 0, 1), (1, 1, 2), (2, 2, 0), (3, 0, 1)]:
        xa, xb = gx + pit * c + cw - 3, gx + pit * (c + 1) + 4
        ya, yb = gy + rp * r0 + (ch if r1 > r0 else 0), gy + rp * r1 + (0 if r1 > r0 else ch)
        s1 += P(f"M{xa},{ya} L{xb},{yb}", RED, 2, f"{p}-r", "fade", round(t0 + dt * (c + 1) - .25, 2))
    bx, by = 662, 260
    s1 += T(bx + 54, 34, "State Amplification", 15, 700, K) + axes(bx - 10, 70, 134, by - 70)
    for i, (lab, v) in enumerate([("LLMs", 1), ("Agents", 4.2)]):
        s1 += lin(R(bx + 8 + 54 * i, by - 38 * v, 34, 38 * v, G6 if i == 0 else BLUE_LT, K if i == 0 else AO, 0, 2), "grow lin", 1.0 + .6 * i, .8 + 3 * i)
        s1 += T(bx + 25 + 54 * i, by - 38 * v - 8, f"{v:.1f}×", 16, 700, K if i == 0 else RED, cls="pop", d=1.8 + 3.6 * i)
        s1 += T(bx + 25 + 54 * i, by + 20, lab, 13, 400, K)
    s1 += T(bx + 52, by + 38, "(loop workflow)", 11, 400, MUTED)
    s1 += R(270, 334, 18, 14, BLUE_LT, AO, 3, 1.6) + T(296, 346, "Active states", 13, 400, K, "start")
    s1 += R(410, 334, 18, 14, "#f9f9f9", G3, 3, 1.6, dash="3 2") + T(436, 346, "Dormant states", 13, 400, K, "start")

    # ---- QLC-HBF (Fig. 5, 10) -----------------------------------------------
    u, q0, rate = 14.5, .6, .13   # px per bus slot, start, seconds per slot

    def pipe(lx, sx, name, dies, n, tr, ybus):
        s = T(lx, 30, name, 16, 700, K, "start")
        for die, y in dies:
            s += T(lx, y + 11, f"Die {die}", 12.5, 400, K, "start")
            s += lin(R(sx + u * die, y, u * tr, 13, G6, K, 0, 1.6), "growx lin", round(q0 + rate * die, 2), round(rate * tr, 2))
        s += T(lx, ybus + 5, "Bus", 12.5, 400, K, "start")
        s += lin(P(f"M{sx},{ybus} H{sx + u * tr - 2}", K, 1.6, f"{p}-a"), "growx lin", q0, round(rate * tr, 2))
        for i in range(n):
            s += hexa(sx + u * (tr + i), ybus, u, 14, cls="pop", d=round(q0 + rate * (tr + i), 2))
        return s

    s2 = pipe(16, 66, "SLC-HBF", [(i, 46 + 21 * i) for i in range(4)], 4, 4, 140)
    s2 += pipe(258, 318, "QLC-HBF", [(0, 46), (1, 67), (2, 88), (14, 130)], 15, 15, 160)
    s2 += T(340, 30, "4× capacity", 14, 700, BLUE, "start")
    s2 += T(262, 121, "⋮", 14, 700, K, "start") + T(560, 121, "⋱", 14, 700, K, cls="fade", d=2)
    s2 += T(318 + u * 7.5, 180, "α× longer read latency", 13.5, 700, RED, cls="fade", d=2.6)
    s2 += P("M592,50 L750,122", RED, 1.8, cls="fade", d=3.4, dash="4 3")
    s2 += T(784, 62, "α× larger parallelism", 13.5, 700, RED, "end", "fade", 3.4)
    s2 += P("M16,198 H784", G4, 1.5)
    h0 = 5.2
    s2 += T(16, 222, "QLC page read latency", 14, 700, K, "start", "fade", h0 - .4)
    for i, (lab, sens, us) in enumerate([("LSB", 1, 4), ("CSB", 2, 6), ("MSB", 6, 14), ("TSB", 6, 14)]):
        y, fast = 236 + 27 * i, i < 2
        s2 += T(16, y + 13, lab, 13, 400, K, "start", "fade", h0 - .2)
        s2 += lin(R(56, y, 13 * us, 17, BLUE_LT if fast else G4, AO if fast else MUTED, 0, 1.6), "growx lin", h0, round(.11 * us, 2))
        s2 += T(56 + 13 * us + 7, y + 13, f"{us} µs", 12.5, 700 if fast else 400, BLUE if fast else K, "start", "pop", round(h0 + .11 * us, 2))
    for y, lab, c, d in [(236, "Fast", BLUE, h0 + .9), (290, "Slow", MUTED, h0 + 1.8)]:
        s2 += G(P(f"M290,{y} h7 v44 h-7", c, 1.8) + T(304, y + 27, lab, 14, 700, c, "start"), "fade", d)
    s2 += T(400, 222, "Planes required to keep the bus busy", 14, 700, K, "start", "fade", 7.2)
    for j, (lab, n, c, fl, y) in enumerate([("Fast", 2, AO, BLUE_LT, 236), ("Slow", 6, MUTED, G4, 290)]):
        for i in range(6):
            x, on = 400 + 48 * i, i < n
            s2 += R(x, y, 42, 44, "#fff", K if on else G3, 3, 1.6, "fade", 7.2) if not on else R(x, y, 42, 44, "#fff", K, 3, 1.8, "fade", 7.2)
            if on:
                s2 += G(R(x + 5, y + 13, 32, 18, fl, c, 2, 1.6) + T(x + 21, y + 26.5, lab, 11.5, 700, BLUE if j == 0 else DARK), "pop", round(7.7 + .7 * j + .12 * i, 2))
    s2 += T(694, 264, "1/3", 20, 700, RED, "start", "pop", 9.3)

    # ---- results (Fig. 14, 16, 17) ------------------------------------------
    s6 = T(215, 28, "Normalized Throughput", 16, 700, K) + T(215, 46, "MiniMax-M2.7, loop workflow", 12, 400, MUTED)
    ax, sc6 = 142, 43
    for v in (0, 2, 4, 6):
        s6 += P(f"M{ax + sc6 * v},58 V222", G4 if v else K, 1.4 if v else 2) + T(ax + sc6 * v, 238, str(v), 12, 400, K)
    for i, (lab, v) in enumerate([("SLC-HBF", 1), ("Naïve QLC-HBF", .33), ("+ CDA", 2.84), ("+ Session Group", 5.31), ("+ Fast Page", 6.18)]):
        y, d = 66 + 31 * i, .5 + 1.2 * i
        s6 += T(ax - 10, y + 15, lab, 13, 400, K, "end", "fade", d)
        s6 += R(ax, y, sc6 * v, 21, BLUE if i > 1 else G3, "none", 0, 0, "growx", d)
        s6 += T(ax + sc6 * v + 7, y + 15.5, f"{v:g}×", 13, 700, RED if i == 1 else (BLUE if i > 1 else K), "start", "pop", d + .7)
    s6 += T(622, 28, "Throughput vs. Ideal CDA", 16, 700, K) + T(622, 46, "average across models and workflows", 12, 400, MUTED)
    vb, vh = 222, 150
    for v in (0, 50, 100):
        y = vb - vh * v / 100
        s6 += P(f"M490,{y} H772", G4 if v else K, 1.4 if v else 2) + T(482, y + 4, str(v), 12, 400, K, "end")
    for i, (lab, v) in enumerate([("FlashAccel", 38), ("HBFlex", 54), ("Flint", 62), ("LaFlash", 68)]):
        x, d, ours = 506 + 68 * i, 6.6 + .35 * i, i == 3
        s6 += R(x, vb - vh * v / 100, 44, vh * v / 100, BLUE if ours else [G4, G3, LINE][i], "none", 0, 0, "grow", d)
        s6 += T(x + 22, vb - vh * v / 100 - 7, f"{v}%", 14, 700, BLUE if ours else K, cls="pop", d=d + .7)
        s6 += T(x + 22, 238, lab, 12, 700 if ours else 400, BLUE if ours else K)
    s6 += P("M20,256 H780", G4, 1.5)
    for x, n, l1, l2, d in [(140, "7.04×", "throughput", "vs. SLC-HBF + batch expansion", 8.8),
                            (400, "10.96×", "energy efficiency", "vs. SLC-HBF + batch expansion", 9.2),
                            (660, "2.36×", "throughput", "vs. QLC-HBF + CDA", 9.6)]:
        s6 += T(x, 298, n, 32, 700, BLUE, cls="pop", d=d)
        s6 += T(x, 320, l1, 14, 700, K, cls="fade", d=d) + T(x, 339, l2, 12, 400, MUTED, cls="fade", d=d)

    # ---- system architecture (Fig. 9) ---------------------------------------
    X, Y = (lambda v: round(8 + v * .305, 1)), (lambda v: round(v * .305 + 1, 1))

    def B(x0, y0, x1, y1, fill="#fff", stroke=K, rx=1, sw=1.7, cls=None, d=None):
        return R(X(x0), Y(y0), round((x1 - x0) * .305, 1), round((y1 - y0) * .305, 1), fill, stroke, rx, sw, cls, d)

    def L(x, y, s, size=13, w=400, fill=K, cls=None, d=None, anchor="middle"):
        return T(X(x), Y(y), s, size, w, fill, anchor, cls, d)

    def V(x, y, s, size=12):
        return f'<g style="transform-box:view-box" transform="rotate(-90 {X(x)} {Y(y)})">' + L(x, y, s, size) + "</g>"

    def dot(xa, ya, xb, yb, d, t=.7, r=5):
        """A KV packet travelling from a to b, then disappearing."""
        c = C(X(xb), Y(yb), r, BLUE, "#fff", 1.2)
        m = lin(c, "move lin", d, t, f"--dx:{X(xa) - X(xb):.1f}px;--dy:{Y(ya) - Y(yb):.1f}px")
        return G(G(m, "fade quick", d), "out quick", round(d + t, 2))

    sa = L(455, 82, "Heterogeneous", 17, 700) + L(455, 162, "HBM-HBF System", 17, 700)
    for i in range(4):
        y = 255 + 170 * i
        sa += P(f"M{X(270)},{Y(y + 66)} H{X(333)} M{X(577)},{Y(y + 66)} H{X(640)}", K, 1.7)
        sa += B(25, y, 270, y + 133, G6 if i == 0 else INK, K, 3) + L(147, y + 83, "HBM" if i == 0 else "Q-HBF", 14, 400, K if i == 0 else "#fff")
        sa += B(639, y, 883, y + 133, INK, K, 3) + L(761, y + 83, "Q-HBF", 14, 400, "#fff")
    sa += B(333, 255, 577, 898, "#fff", K, 3) + L(455, 590, "GPU", 15)
    sa += P(f"M{X(563)},{Y(916)} v5 H{X(655)} v-5 M{X(609)},{Y(932)} v5", K, 1.5) + L(609, 992, "UCIe Interconnect", 12.5)
    # core die
    core = P(f"M{X(885)},{Y(253)} L{X(982)},{Y(96)} M{X(887)},{Y(385)} L{X(982)},{Y(951)}", K, 1.3, dash="3 2")
    core += L(1330, 78, "QLC-HBF Core Die", 14)
    for o in (3, 2, 1, 0):
        core += B(982 + 24 * o, 96 + 18 * o, 1685 + 24 * o, 951 + 18 * o)
    core += B(1023, 125, 1643, 567, G6) + L(1333, 182, "NAND Die", 13)
    core += B(1023, 651, 1643, 917, G6) + L(1333, 706, "CMOS Die", 13)
    for x in (1049, 1146):
        core += B(x, 205, x + 82, 547) + V(x + 56, 376, "Plane") + B(x, 729, x + 82, 899) + V(x + 56, 814, "Peri.")
    core += L(1276, 382, "···", 13, 700) + L(1276, 820, "···", 13, 700)
    core += B(1320, 205, 1617, 547) + L(1468, 256, "Plane", 12) + B(1343, 275, 1594, 470) + L(1468, 320, "Block", 11.5) + L(1470, 528, "⋮", 12, 700)
    for r in range(4):
        for c in range(4):
            core += B(1358 + 56.5 * c, 333 + 33 * r, 1410 + 56.5 * c, 356 + 33 * r, K, "none", 0, 0)
    core += B(1320, 729, 1617, 899) + V(1374, 814, "Peri.") + B(1400, 747, 1601, 808) + L(1500, 791, "Row Ctrl.", 10.5) + B(1400, 821, 1601, 881) + L(1500, 865, "Col Ctrl.", 10.5)
    for i in range(8):
        if i not in (3, 4):
            core += P(f"M{X(1107 + 67.5 * i)},{Y(572)} V{Y(647)}", AO, 1.6)
    core += L(1343, 626, "CBA", 12.5)
    sa += G(core, "fade", .9)
    # NAND string and base die
    st = P(f"M{X(1580)},{Y(333)} L{X(1887)},{Y(103)} M{X(1580)},{Y(356)} L{X(1833)},{Y(408)}", K, 1.3, dash="3 2")
    st += L(2183, 78, "NAND String", 14)
    for o in (3, 2, 1, 0):
        st += B(1833 + 18 * o, 157 - 18 * o, 2481 + 18 * o, 408 - 18 * o)
    st += L(2157, 222, "QLC Pages", 13) + L(1864, 262, "Fast", 11.5, 700, BLUE, anchor="start") + L(2456, 262, "Slow", 11.5, 400, MUTED, anchor="end")
    st += f'<path d="M{X(1866)},{Y(282)} H{X(2450)}" stroke="{RED}" stroke-width="2" marker-start="url(#{p}-r)" marker-end="url(#{p}-r)"/>'
    for i, n in enumerate(["LSB", "CSB", "MSB", "TSB"]):
        st += B(1855 + 155 * i, 311, 1993 + 155 * i, 382, BLUE_LT if i < 2 else G4, K) + L(1924 + 155 * i, 361, n, 12)
    sa += G(st, "fade", 1.8)
    bd = L(2183, 500, "QLC-HBF Base Die", 14) + B(1833, 521, 2536, 1004)
    bd += B(1861, 629, 2032, 896) + L(1946, 748, "NAND", 12) + L(1946, 796, "PHY", 12)
    bd += B(2056, 548, 2313, 976) + L(2184, 726, "Base Die", 12.5) + L(2184, 778, "Controller", 12.5)
    bd += B(2336, 629, 2508, 896) + L(2422, 748, "UCIe", 12) + L(2422, 796, "PHY", 12)
    for i in range(4):
        bd += f'<path d="M{X(1692)},{Y(632 + 55 * i)} L{X(1758)},{Y(681 + 55 * i)} H{X(1828)}" fill="none" stroke="{AO}" stroke-width="1.6" marker-end="url(#{p}-b)"/>'
    bd += L(1765, 622, "TSV", 12)
    sa += G(bd, "fade", 2.6)

    # read path: page -> CMOS die -> base die -> GPU
    r0 = 4.0
    hot = lambda x0, y0, x1, y1, d, e, sw=2.6: G(B(x0, y0, x1, y1, "none", BLUE, 1, sw, "fade quick", d), "out", e)
    re = 8.2
    for r in range(4):
        sa += G(B(1358, 333 + 33 * r, 1410, 356 + 33 * r, BLUE_MID, "none", 0, 0, "pop", r0 + .08 * r), "out", re)
    sa += hot(1320, 205, 1617, 547, r0, re)
    for k in range(3):
        o = .22 * k
        sa += dot(1384, 480, 1384, 760, round(r0 + .6 + o, 2))
        sa += dot(1660, 690, 1860, 760, round(r0 + 1.4 + o, 2), .6)
        sa += dot(1946, 850, 2422, 850, round(r0 + 2.1 + o, 2), .9)
        sa += dot(700, 321, 455, 321, round(r0 + 3.1 + o, 2), .7)
    sa += hot(1320, 729, 1617, 899, r0 + 1.2, re) + hot(1833, 521, 2536, 1004, r0 + 2.0, re) + hot(639, 255, 883, 388, r0 + 3.0, re) + hot(333, 255, 577, 898, r0 + 3.7, re)
    sa += G(T(400, 346, "Resume: dormant states are read from QLC-HBF", 14, 700, BLUE, cls="fade", d=r0), "out", re)
    # write path: GPU -> HBM buffer -> QLC-HBF
    w0 = 8.8
    for k in range(3):
        sa += dot(420, 321, 190, 321, round(w0 + .3 + .35 * k, 2))
        sa += dot(190, 360, 720, 360, round(w0 + 2.5 + .18 * k, 2), 1.0)
    sa += B(25, 255, 270, 388, "none", BLUE, 3, 2.8, "fade", w0) + B(639, 255, 883, 388, "none", BLUE, 3, 2.8, "fade", w0 + 3.3)
    sa += T(400, 346, "Write: fresh KV is buffered in HBM, then written back to QLC-HBF", 14, 700, BLUE, cls="fade", d=w0)

    return svg(p, "LaFlash explainer", [
        scene("States", "Agents keep pausing. Counting dormant states, they hold <b>4.2×</b> the state that is active.", s1, 8500),
        scene("CDA", "Same capacity. <b>CDA</b> keeps dormant states and reads them back; recomputing takes 2.7k× the latency.", s3, 10500),
        scene("QLC", "QLC provides the capacity for CDA, but slow reads need many planes working in parallel. Its <b>fast pages</b> need only a third of them.", s2, 12000),
        scene("System", "One HBM and seven QLC-HBF stacks around the GPU. HBM absorbs writes; QLC-HBF holds the states.", sa, 13500),
        scene("Mapping", "When requests sleep and wake, prior mappings leave planes idle or blocks half-empty. <b>LaFlash</b> keeps both utilizations high.", s4, 13000),
        scene("LaFlash", "Balance groups, absorb the residual in fast pages, and keep it balanced as states change: read latency <b>8 → 2.83</b>.", s5, 13500),
        scene("Results", "QLC alone is slower than SLC. With CDA and the LaFlash mapping it becomes <b>7.04×</b> faster on average.", s6, 12500),
    ], 360)


# ---------------------------------------------------------------------------
def flashx():
    p = "fx"
    s1 = title("Reusing experience skips steps, but search scales O(N)")
    s1 += T(40, 98, "no retrieval", 12, 700, MUTED, "start")
    for i in range(10):
        s1 += R(150 + 32 * i, 82, 28, 26, fill=G6, stroke=LINE, rx=4, cls="pop", d=0.05 * i)
    s1 += T(40, 162, "retrieval", 12, 700, INK, "start")
    s1 += R(150, 146, 118, 26, fill=RED_LT, stroke=RED, rx=4, cls="growx", d=0.8)
    s1 += T(209, 164, "search", 12, 800, RED, cls="fade", d=1.0)
    for i in range(2):
        s1 += R(272 + 32 * i, 146, 28, 26, fill=BLUE_LT, stroke=BLUE, rx=4, cls="pop", d=1.3 + 0.1 * i)
    s1 += R(600, 70, 140, 170, fill=G6, stroke=LINE, rx=10) + T(670, 94, "experience bank", 12, 800, INK) + T(670, 110, "on SSD", 11, 400, MUTED)
    for i in range(6):
        s1 += R(615, 220 - 20 * i, 110, 14, fill=G3, stroke="none", rx=3, cls="pop", d=0.8 + 0.25 * i)
    s1 += P("M598,180 C480,250 260,240 215,178", RED, 3, marker=f"{p}-r", cls="fade flow", d=1.6)
    s1 += T(470, 160, "all keys over PCIe", 12, 700, RED, cls="fade", d=1.6)
    s1 += takeaway("As the bank grows, the search eats the savings.", RED, 2.4, 300)

    s2 = title("Search inside the NAND")
    for i in range(4):
        x = 60 + 92 * i
        s2 += R(x, 70, 80, 96, fill=G6, stroke=LINE)
        s2 += R(x + 6, 76, 68, 16, fill=BLUE, stroke="none", rx=3)
        for j in range(3):
            s2 += R(x + 6, 98 + 20 * j, 68, 16, fill=G4, stroke="none", rx=3)
        s2 += T(x + 40, 88, "keys", 10, 800, "#fff")
        s2 += P(f"M{x + 40},168 L{x + 40},196", BLUE, 3, marker=f"{p}-b", cls="fade flow fast", d=0.6)
        s2 += G(R(x + 10, 200, 60, 30, fill=BLUE_LT, stroke=BLUE) + T(x + 40, 220, "CIF", 12, 800, BLUE_DK), "fade", 0.4)
    s2 += T(237, 252, "one compute-in-flash unit per plane", 12, 700, INK, cls="fade", d=0.8)
    s2 += G(R(470, 200, 70, 30, fill=BLUE_LT, stroke=BLUE) + T(505, 220, "top-k", 12, 800, BLUE_DK), "move", 1.8, "--dx:-60px;--dy:0px")
    s2 += P("M546,215 L600,215", INK, 2.5, marker=f"{p}-k", cls="fade", d=2.4)
    s2 += G(R(606, 196, 120, 38, fill=G6, stroke=INK) + T(666, 220, "robot SoC", 12, 800), "fade", 2.4)
    s2 += T(470, 100, "pSLC keys: fast sensing", 12, 600, INK, "start", "fade", 0.3)
    s2 += T(470, 122, "planes searched in parallel", 12, 600, INK, "start", "fade", 0.9)
    s2 += takeaway("Only the best matches leave the flash.", BLUE, 2.6, 300)

    s3 = title("Scan only where the robot is")
    for i in range(10):
        x, y = 60 + 84 * (i % 5), 74 + 74 * (i // 5)
        hit = i == 6
        s3 += R(x, y, 74, 62, fill=BLUE_LT if hit else G6, stroke=BLUE if hit else G4, sw=2.5 if hit else 1.2, rx=8)
        for k in range(3):
            s3 += R(x + 10, y + 12 + 14 * k, 54, 9, fill=BLUE if hit else G3, stroke="none", rx=2)
    s3 += G(C(181, 250, 9, INK, "none") + T(196, 254, "robot joint state", 11, 700, INK, "start"), "pop", 0.4)
    s3 += P("M181,240 L181,214", INK, 2.5, marker=f"{p}-k", cls="fade", d=0.6)
    s3 += G(R(154, 198, 54, 9, fill=BLUE_MID, stroke="none", rx=2), "move", 2.0, "--dx:300px;--dy:0px")
    s3 += G(R(500, 74, 260, 136, fill=G6, stroke="none", rx=12) +
            T(520, 104, "clustered by proprioception", 12, 700, INK, "start") +
            T(520, 134, "scan one cluster", 13, 800, BLUE, "start") +
            T(520, 158, "append new experience", 13, 800, BLUE, "start") +
            T(520, 182, "no re-indexing", 13, 800, BLUE, "start"), "pop", 0.8)
    s3 += takeaway("Experience reuse that scales with the robot's lifetime.", BLUE, 2.4, 312)
    return svg(p, "FlashX explainer", [
        scene("Problem", "Robot policies can warm-start from past experience, but scanning a growing bank over PCIe erases the gain.", s1),
        scene("Idea", "Keys live in fast pSLC pages of CMOS-bonded-array NAND, and every plane gets its own compute-in-flash unit.", s2),
        scene("Scaling", "Clustering by the robot's joint state limits each search to one cluster and allows online growth.", s3),
    ])


# ---------------------------------------------------------------------------
def rotation():
    p = "rt"
    random.seed(7)
    base = 210
    small = [random.uniform(10, 26) for _ in range(16)]
    outl = {3: 128, 11: 112}

    s1 = title("A few outliers break 4-bit quantization")
    for k in range(9):
        s1 += P(f"M52,{base - 16 * k} L448,{base - 16 * k}", G4, 1, dash="2 3")
    for i in range(16):
        h = outl.get(i, small[i])
        s1 += R(60 + 24 * i, base - h, 16, h, fill=RED if i in outl else MUTED, stroke="none", rx=2, cls="grow", d=0.04 * i)
    s1 += T(470, base - 120, "range set by outliers", 12, 700, RED, "start", "fade", 1.0)
    s1 += T(470, base - 6, "the rest: 1–2 levels", 12, 700, INK, "start", "fade", 1.3)
    s1 += takeaway("Group quant fixes accuracy but puts FP into every MAC.", RED, 1.8, 290)

    s2 = title("Cheap rotation × group quantization")
    for r in range(8):
        for c in range(8):
            s2 += R(50 + 15 * c, 84 + 15 * r, 14, 14, fill=DARK if bin(r & c).count("1") % 2 else G5, stroke="none", rx=1, cls="fade", d=0.02 * (r + c))
    s2 += T(110, 220, "local Hadamard", 11, 700, MUTED)
    s2 += P("M210,144 L245,144", INK, 2.5, marker=f"{p}-k")
    levels = [44, 78, 30, 62]
    for i in range(16):
        h = levels[i // 4] + random.uniform(-6, 6)
        s2 += R(260 + 24 * i, base - h, 16, h, fill=BLUE, stroke="none", rx=2, cls="shrink", d=0.6, extra=f"--s0:{outl.get(i, small[i]) / h:.2f}")
    for g in range(4):
        s2 += P(f"M{258 + 96 * g},{base - levels[g]} L{350 + 96 * g},{base - levels[g]}", INK, 2, cls="growx", d=1.8 + 0.15 * g)
    s2 += takeaway("Outliers become a per-group offset the zero-point absorbs.", BLUE, 2.2, 290)

    s3 = title("Fully-integer, multi-precision datapath")
    s3 += R(50, 70, 190, 190, fill=INK, stroke="none", rx=10)
    for i, (x, y) in enumerate([(62, 82), (148, 82), (62, 178), (148, 178)]):
        s3 += G(R(x, y, 78, 68, fill=DARK, stroke=MUTED, rx=4) + T(x + 39, y + 39, "core", 11, 600, G4), "pop", 0.2 + 0.1 * i)
    s3 += T(145, 284, "Revolver chip", 12, 800)
    for i, (m, n) in enumerate([("W4A4", 4), ("W4A8", 2), ("W8A4", 2), ("W8A8", 1)]):
        x = 290 + 122 * i
        s3 += T(x + 55, 92, m, 13, 800)
        w = 104 / n
        for k in range(n):
            s3 += R(x + 3 + w * k, 102, w - 4, 34, fill=BLUE_LT, stroke=BLUE, rx=4, cls="pop", d=0.4 + 0.2 * i)
        s3 += P(f"M{x + 55},142 L{x + 55},164", MUTED, 2, marker=f"{p}-m", cls="fade", d=1.2)
        s3 += R(x + 8, 168, 94, 28, fill=G6, stroke=INK, rx=5, cls="fade", d=1.3)
        s3 += T(x + 55, 187, "INT dequant", 11, 700, INK, cls="fade", d=1.3)
    s3 += T(530, 236, "same 4b×4b slice MACs for every precision", 13, 700, BLUE, cls="fade", d=1.8)
    return svg(p, "Rotation and integer datapath explainer", [
        scene("Problem", "Outlier channels waste the 4-bit range; group quantization fixes it but brings FP into every MAC.", s1),
        scene("Idea", "Cheap local rotation spreads outliers; aligned outliers become offsets absorbed by the zero-point.", s2),
        scene("Silicon", "Integer-only, bit-sliced MACs from W4A4 to W8A8, taped out as <b>Revolver</b> (ISSCC'26).", s3),
    ])


for slug, fn in [("elmoe-3d", elmoe), ("slicemoe", slicemoe), ("sevedo", sevedo), ("laflash", laflash),
                 ("flashx", flashx), ("rotation", rotation)]:
    write(slug, fn())
print("ok")
