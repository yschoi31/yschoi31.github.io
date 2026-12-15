"""Generate GIF-like storyboard SVG explainers.
Usage: python3 _tools/gen_explainers.py _includes/explainers
Palette follows the LaFlash figures: ~70% neutral gray, ~20% blue, ~10% red.
Each scene is a <g class="sc">; animation helpers (fade/pop/move/grow/flow) are styled in
_sass/_custom.scss and driven by assets/js/storyboard.js."""
import os, random, re, sys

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


def lin(inner, cls, d, t, extra=""):
    """Group whose animation runs for exactly t seconds (pair with the .lin / .draw classes)."""
    return G(inner, cls, d, f"--t:{t}s" + (";" + extra if extra else ""))


def markers(p):
    out = "<defs>"
    for name, col in [("r", RED), ("b", BLUE), ("k", INK), ("m", MUTED)] + ([("a", K)] if p in ("lf", "fx") else []):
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


def scene(name, cap, body, dur=None, pace=1):
    """pace < 1 plays the scene faster by scaling every start time (--d) and constant-speed duration (--t)."""
    if pace != 1:
        body = re.sub(r"--([dt]):([\d.]+)s", lambda m: f"--{m[1]}:{float(m[2]) * pace:.2f}s", body)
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
    """Redrawn from the paper figures (5, 6, 9, 10, 11, 14, 16, 17) and played over time."""
    p = "lf"
    AO = "#2a87f5"  # active outline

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
        x = cx0 + 14 + 76 * i + (34 if i == 3 else 0)
        s5 += T(x, 318, f"{lat:g}", 20 if i > 1 else 17, 700, BLUE if i > 1 else MUTED, cls="pop", d=d + 1.6)
        if i in (1, 2):
            s5 += T(x - 38, 317, "▶", 12, 400, K, cls="fade", d=d + 1.5)
    xm = cx0 + 14 + 76 * 2.5 + 17
    s5 += P(f"M{xm},298 V344", RED, 1.6, cls="fade", d=S3, dash="4 3")
    s5 += T(xm - 10, 340, "before", 12, 400, RED, "end", "fade", S3) + T(xm + 10, 340, "after state transition", 12, 400, RED, "start", "fade", S3)

    # ---- QLC-HBF (Fig. 5, 10) -----------------------------------------------
    def hexa(x, y, u, hh, fill=G6, cls=None, d=None):
        c = 4
        return (f'<path d="M{x},{y} l{c},{-hh / 2} h{u - 2 * c} l{c},{hh / 2} l{-c},{hh / 2} h{-(u - 2 * c)} Z" '
                f'fill="{fill}" stroke="{K}" stroke-width="1.5"{a(cls, d)}/>')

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
    s6 += T(622, 28, "Throughput and Write Efficiency", 16, 700, K)
    for x, c, lab in [(498, MUTED, "Throughput (% of Ideal CDA)"), (668, G4, "Block utilization (%)")]:
        s6 += R(x, 37, 11, 11, c, K, 0, 1) + T(x + 16, 47, lab, 11.5, 400, K, "start")
    vb, vh = 222, 150
    for v in (0, 50, 100):
        y = vb - vh * v / 100
        s6 += P(f"M490,{y} H784", G4 if v else K, 1.4 if v else 2) + T(482, y + 4, str(v), 12, 400, K, "end")
    for i, (lab, thr, blk) in enumerate([("FlashAccel", 38, 83), ("HBFlex", 54, 79), ("Flint", 62, 55), ("LaFlash", 68, 74)]):
        x, d, ours = 498 + 72 * i, 6.6 + .5 * i, i == 3
        for k, (v, c) in enumerate([(thr, BLUE if ours else MUTED), (blk, BLUE_LT if ours else G4)]):
            h = vh * v / 100
            s6 += R(x + 31 * k, vb - h, 29, h, c, "none", 0, 0, "grow", d + .2 * k)
            s6 += T(x + 14.5 + 31 * k, vb - h - 6, str(v), 13, 700, BLUE if ours else K, cls="pop", d=d + .7 + .2 * k)
        s6 += T(x + 30, 238, lab, 12, 700 if ours else 400, BLUE if ours else K)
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
        scene("CDA", "Same capacity. <b>CDA</b> keeps dormant states and reads them back; recomputing takes 2.7k× the latency.", s3, 8000, .75),
        scene("QLC", "QLC gives 4× the capacity of SLC, but slow reads need many planes in parallel. Its <b>fast pages</b> need only a third.", s2, 8500, .68),
        scene("System", "One HBM and seven QLC-HBF stacks around the GPU. HBM absorbs the writes.", sa, 10000, .72),
        scene("Mapping", "Session grouping and fast pages cut read latency <b>8 → 3.08</b>. Group FIFO keeps it low when states change.", s5, 10000, .72),
        scene("vs. Prior", "When requests sleep and wake, prior mappings leave planes idle or blocks half-empty. <b>LaFlash</b> keeps both utilizations high.", s4, 10000, .72),
        scene("Results", "<b>7.04×</b> throughput on average, and the best balance of throughput and write efficiency among mappings.", s6, 8500, .6),
    ], 360)


# ---------------------------------------------------------------------------
def flashx():
    """Redrawn from the paper figures (1, 2, 4, 5, 6, 8-11) and played over time. Fig. 4 is the main scene."""
    p = "fx"
    AO, K1 = "#2a87f5", f"{p}-a"
    IMG = "{{ base_path }}/images/research/flashx/"

    def img(n, x, y, w, h, cls=None, d=None):
        return f'<image href="{IMG}{n}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none"{a(cls, d)}/>'

    def rot(x, y, s, size=12, w=400, fill=K):
        return f'<g style="transform-box:view-box" transform="rotate(-90 {x} {y})">' + T(x, y, s, size, w, fill) + "</g>"

    def draw(dd, col, d, t, sw=2.4):
        return f'<path d="{dd}" pathLength="1" fill="none" stroke="{col}" stroke-width="{sw}" class="draw" style="--d:{d}s;--t:{t}s"/>'

    def axes(x, y, w, h):
        return P(f"M{x},{y + h} H{x + w}", K, 2, K1) + P(f"M{x},{y + h} V{y}", K, 2, K1)

    # ---- small vs. large experience bank (Fig. 4) ---------------------------
    Z = .3106
    z = lambda v: round(v * Z, 1)

    def B(x0, y0, x1, y1, fill="#fff", stroke=K, sw=1.6, cls=None, d=None, dash=None):
        return R(z(x0), z(y0), round((x1 - x0) * Z, 1), round((y1 - y0) * Z, 1), fill, stroke, 0, sw, cls, d, dash)

    def L(x, y, s, size=13, w=400, fill=K, anchor="middle", cls=None, d=None):
        return T(z(x), z(y), s, size, w, fill, anchor, cls, d)

    def pic(n, x0, y0, x1, y1, cls=None, d=None):
        return img(n + ".jpg", z(x0), z(y0), round((x1 - x0) * Z, 1), round((y1 - y0) * Z, 1), cls, d)

    def line(pts, stroke=K, sw=1.8, arrow=True, cls=None, d=None, dash=None):
        return P("M" + " L".join(f"{z(x)},{z(y)}" for x, y in pts), stroke, sw, (f"{p}-m" if stroke == MUTED else K1) if arrow else None, cls, d, dash)

    def face(x, y, good, d):
        x, y = z(x), z(y)
        m = f"M{x - 4},{y + 2} q4,4 8,0" if good else f"M{x - 4},{y + 5} q4,-4 8,0"
        return G(C(x, y, 8, "#fff", K, 1.4) + C(x - 3, y - 2, 1, K, "none", 0) + C(x + 3, y - 2, 1, K, "none", 0) + P(m, K, 1.4), "pop", d)

    s1 = L(255, 68, "Experience bank", 15) + B(24, 100, 488, 1245, G6) + B(40, 173, 472, 497, G4)
    s1 += L(255, 150, "Large bank", 13) + L(255, 222, "Small bank", 13)
    s1 += pic("bank_s", 54, 245, 457, 483) + pic("bank_l", 54, 512, 457, 1232)
    s1 += B(551, 547, 774, 725) + pic("start", 555, 551, 771, 722) + L(663, 773, "t = 0 s")
    s1 += L(880, 455, "Small bank", 13.5, 700, K, "end") + L(880, 850, "Large bank", 13.5, 700, K, "end")
    s1 += B(554, 46, 965, 111) + L(760, 90, "top-1 ≥ threshold?", 12.5) + B(554, 1163, 965, 1227) + L(760, 1207, "top-1 ≥ threshold?", 12.5)
    s1 += line([(488, 393), (538, 393), (538, 78), (552, 78)], arrow=False) + line([(488, 781), (538, 781), (538, 1195), (552, 1195)], arrow=False)
    FX = [895, 1171, 1446, 1722, 1997, 2272]
    for i in range(6):
        s1 += L(FX[i] + 112, 651, f"t = {3.2 * (i + 1):.1f} s", 13, 400, K, "middle", "fade", .9 if i == 0 else round(1.4 + 1.7 * (i - 1) + 1.3, 2))
    s1 += line([(780, 626), (890, 515)], sw=2, cls="fade", d=.6) + line([(780, 648), (890, 757)], sw=2, cls="fade", d=.6)
    tile = {"s0": (155, 246, 255, 361), "s1": (357, 246, 457, 361), "s3": (55, 366, 154, 481),
            "l0": (155, 246, 255, 361), "l1": (257, 514, 356, 629), "l2": (55, 875, 154, 990), "l3": (357, 1115, 457, 1230)}
    small = [("ks0", "top-1", True), ("ks1", "top-240", False), None, ("ks3", "top-2k", False), None]
    large = [(f"kl{i}", "top-1", True) for i in range(4)]

    def rollout(up, steps):
        s = ""
        fy = 428 if up else 670
        fr = "s" if up else "l"
        s += G(B(FX[0], fy, FX[0] + 224, fy + 176, "#fff", LINE) + pic(fr + "0", FX[0] + 4, fy + 4, FX[0] + 220, fy + 172), "fade", .9)
        for i, st in enumerate(steps):
            b = round(1.4 + 1.7 * i, 2)
            x, cx = FX[i] + 167, FX[i] + 245
            kx = FX[i] + 112
            t = lambda o: round(b + o, 2)
            # key goes to the bank
            ky = (328, 413) if up else (860, 945)
            s += G(B(kx - 28, ky[0], kx + 28, ky[1], G4) + rot(z(kx + 9), z(sum(ky) / 2), "key", 11.5), "pop", b)
            path = [(kx, 328), (kx, 33), (520, 33), (520, 276), (480, 276)] if up else [(kx, 945), (kx, 1241), (520, 1241), (520, 1021), (496, 1021)]
            s += G(G(line(path, MUTED, 1.8, cls="flow"), "fade", t(.05)), "out", t(1.2))
            # nearest experience comes back
            if st:
                s += G(B(*tile[fr + str(i)], "none", BLUE, 3.2, "pop", t(.45)), "out", t(1.5))
            rail = [(967, 78), (cx, 78), (cx, 146)] if up else [(967, 1195), (cx, 1195), (cx, 1128)]
            ly = 115 if up else 1160
            if st:
                n, lab, good = st
                s += G(line(rail), "fade", t(.6)) if i == len(steps) - 1 else G(G(line(rail), "fade", t(.6)), "out", t(1.6))
                y0 = 148 if up else 992
                box = B(cx - 84, y0, cx + 84, y0 + 134, "#fff", K, 1.8)
                if up:
                    box += L(cx, 184, lab, 11.5) + pic(n, cx - 81, 196, cx + 81, 279)
                else:
                    box += L(cx, 1114, lab, 11.5) + pic(n, cx - 81, 995, cx + 81, 1078)
                s += G(box, "pop", t(.7)) + L(cx - 47, ly + 16, "hit", 14, 700, AO, "middle", "pop", t(.7)) + face(cx + 63, ly if up else 1160, good, t(.8))
            else:
                s += G(B(cx - 84, 148, cx + 84, 282, "#fff", RED, 1.8, dash="5 4"), "pop", t(.7)) + L(cx, 132, "miss", 14, 700, RED, "middle", "pop", t(.7))
            dy = 302 if up else 866
            s += G(B(cx - 88, dy, cx + 82, dy + 105) + L(cx - 3, dy + 40, "2-step" if st else "full-step", 12.5, 700, AO if st else RED) + L(cx - 3, dy + 88, "denoise", 12), "pop", t(1.0))
            # next frame
            nx = FX[i + 1]
            last = i == len(steps) - 1
            s += line([(cx, 407), (cx, 515), (nx - 3, 515)] if up else [(cx, 866), (cx, 757), (nx - 3, 757)], cls="fade", d=t(1.2))
            s += G(B(nx, fy, nx + 224, fy + 176, "#fff", (RED if up else BLUE) if last else LINE, 3.4 if last else 1.6) +
                   pic(fr + str(i + 1), nx + 4, fy + 4, nx + 220, fy + 172), "pop" if last else "fade", t(1.35))
        return s

    s1 += rollout(True, small) + rollout(False, large)
    s1 += L(2340, 1010, "top-k: rank in the", 11.5, 400, MUTED) + L(2340, 1055, "large bank", 11.5, 400, MUTED)

    # ---- warm start (Fig. 1) ------------------------------------------------
    rnd = random.Random(7)

    def noise(x, y, s, lv, cls=None, d=None):
        n, q = 9, s / 9
        out = f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#fff" stroke="{K}" stroke-width="1.6"/>'
        for col in (K, MUTED, G3):
            dd = "".join(f"M{x + q * i:.1f},{y + q * j:.1f}h{q:.1f}v{q:.1f}h-{q:.1f}z" for i in range(n) for j in range(n) if rnd.random() < lv * .4)
            if dd:
                out += f'<path d="{dd}" fill="{col}"/>'
        return G(out, cls, d)

    def action(x, y, d):
        pts = [(10, 30), (24, 19), (38, 14), (52, 24), (66, 35), (80, 37), (94, 26)]
        s = R(x, y, 104, 50, "#fff", K, 0, 1.8) + P("M" + " L".join(f"{x + i},{y + j}" for i, j in pts), K, 1.8)
        return G(s + "".join(C(x + i, y + j, 4, "#fff", K, 1.6) for i, j in pts), "pop", d)

    dx, dw, st = 128, 36, 51
    s2 = T(20, 34, "Full denoising", 17, 700, K, "start") + T(20, 214, "Warm start", 17, 700, BLUE, "start")
    s2 += noise(52, 62, 46, 1) + P("M102,85 H122", K, 1.8, K1) + T(75, 126, "noise", 12.5)
    for i in range(10):
        x, d = dx + st * i, round(.8 + .5 * i, 2)
        s2 += R(x, 50, dw, 72, "#fff", G3, 0, 1.6) + rot(x + dw / 2 + 5, 86, "DiT", 13, 400, G3)
        s2 += G(R(x, 50, dw, 72, G4, K, 0, 1.8) + rot(x + dw / 2 + 5, 86, "DiT", 13), "fade", d)
        s2 += noise(x + 7, 130, 22, max(0, .9 - .1 * i), "pop", round(d + .3, 2))
    ax = dx + st * 10 + 6
    s2 += P(f"M{ax - 18},85 H{ax + 8}", K, 1.8, K1, "fade", 5.8) + action(ax + 14, 60, 5.9) + T(ax + 66, 130, "action", 12.5) + T(ax + 66, 150, "10 steps", 15, 700, K, cls="pop", d=6)
    s2 += P("M20,178 H780", G4, 1.5)
    s2 += R(dx, 230, st * 8 - 15, 72, "#fff", RED, 0, 1.8, "fade", 2.2, "5 4") + T(dx + st * 4 - 8, 262, "Skip denoising steps", 16, 700, RED, cls="fade", d=2.2) + T(dx + st * 4 - 8, 284, "(10 → 2)", 15, 700, RED, cls="fade", d=2.2)
    for i in (8, 9):
        x, d = dx + st * i, round(2.6 + .5 * (i - 8), 2)
        s2 += R(x, 230, dw, 72, "#fff", G3, 0, 1.6) + rot(x + dw / 2 + 5, 266, "DiT", 13, 400, G3)
        s2 += G(R(x, 230, dw, 72, BLUE_LT, AO, 0, 1.8) + rot(x + dw / 2 + 5, 266, "DiT", 13), "fade", d)
    s2 += P(f"M{ax - 18},265 H{ax + 8}", K, 1.8, K1, "fade", 3.6) + action(ax + 14, 240, 3.7) + T(ax + 66, 310, "action", 12.5) + T(ax + 66, 330, "2 steps", 15, 700, BLUE, cls="pop", d=3.8)
    s2 += img("start.jpg", 20, 322, 80, 62) + R(20, 322, 80, 62, "none", K, 0, 1.6) + P("M102,353 H126", K, 1.8, K1, "fade", .6)
    s2 += G(R(132, 330, 54, 46, "#fff", K, 0, 1.8) + T(159, 358, "VLM", 14), "pop", .7) + P("M188,353 H212", K, 1.8, K1, "fade", 1)
    s2 += G("".join(noise(220 + 5 * o, 341 - 5 * o, 26, .7) for o in (2, 1, 0)) + T(272, 359, "Key", 14, 400, K, "start"), "pop", 1.1) + P("M302,353 H340", K, 1.8, K1, "fade", 1.4)
    bank = (f'<path d="M350,336 v36 a46,9 0 0 0 92,0 v-36" fill="{G6}" stroke="{K}" stroke-width="1.8"/>'
            f'<ellipse cx="396" cy="336" rx="46" ry="9" fill="#fff" stroke="{K}" stroke-width="1.8"/>')
    s2 += bank + T(396, 366, "Bank", 14) + P("M446,353 H478", K, 1.8, K1, "fade", 1.8)
    s2 += T(484, 350, "closest", 12.5, 700, BLUE, "start", "fade", 1.9) + T(484, 366, "success", 12.5, 700, BLUE, "start", "fade", 1.9)
    s2 += G(noise(dx + st * 8 + 1, 336, 34, .22) + R(dx + st * 8 + 1, 336, 34, 34, "none", AO, 0, 2.4), "pop", 2.0)
    s2 += P(f"M{dx + st * 8 + 18},333 V308", BLUE, 2, f"{p}-b", "fade", 2.3)

    # ---- bank scaling (Fig. 2) ----------------------------------------------
    import math
    gb = [.01, .1, .7, 2.8, 9, 22.5, 44.6]
    Q0, QT = .6, 4.6

    def plot(x0, yv, lo, hi, col, dots, d0=Q0):
        X = lambda v: x0 + 24 + (math.log10(v) + 2) * 62
        Yv = lambda v: 300 - (v - lo) / (hi - lo) * 220
        s, span = "", X(gb[-1]) - X(gb[0])
        tm = lambda v: round(d0 + QT * (X(v) - X(gb[0])) / span, 2)
        for i in range(len(gb)):
            if i:
                s += draw(f"M{X(gb[i - 1]):.1f},{Yv(yv[i - 1]):.1f} L{X(gb[i]):.1f},{Yv(yv[i]):.1f}", col, tm(gb[i - 1]), round(tm(gb[i]) - tm(gb[i - 1]), 2))
            s += C(round(X(gb[i]), 1), round(Yv(yv[i]), 1), 3.6, dots, "none", 0, "pop", tm(gb[i]))
        return s, X, Yv, tm

    def frame(x0, ttl, ticks, Yv, X, lab):
        s = T(x0 + 140, 34, ttl, 16, 700, K) + axes(x0, 58, 300, 242)
        for v in ticks:
            s += P(f"M{x0 - 5},{Yv(v):.1f} H{x0}", K, 1.6) + T(x0 - 10, round(Yv(v) + 4.5, 1), str(v), 13, 400, K, "end")
        for v, n in [(.01, "0.01"), (.1, "0.1"), (1, "1"), (10, "10"), (100, "100")]:
            s += P(f"M{X(v):.1f},300 v5", K, 1.6) + T(round(X(v), 1), 321, n, 13)
        return s + T(x0 + 148, 346, "Experience bank size (GB)", 13.5) + rot(x0 - 44, 180, lab, 13.5)

    xa, xb = 66, 466
    cu, X, Yv, tm = plot(xa, [43.4, 52.3, 55.7, 57.7, 58.8, 59.1, 59.8], 42, 61, RED, K)
    s3 = frame(xa, "Task success", [44, 48, 52, 56, 60], Yv, X, "Success rate (%)")
    s3 += P(f"M{xa},{Yv(56.7):.1f} H{xa + 285}", K, 1.8, dash="4 4") + T(round(X(44.6) - 7, 1), round(Yv(56.7) + 18, 1), "Full denoising", 13.5, 400, K, "end") + cu
    s3 += T(X(.1) + 6, round(Yv(57.6), 1), "Experience reuse", 13.5, 700, RED, cls="fade", d=3.2)
    s3 += lin(P(f"M{X(44.6):.1f},62 V300", MUTED, 1.4, dash="4 3"), "move lin", Q0, QT, f"--dx:{X(.01) - X(44.6):.1f}px")
    h1, X, Yv, tm = plot(xb, [69, 86, 92, 93, 95, 97, 98], 0, 105, K, K)
    h2, *_ = plot(xb, [43.4, 57, 61.5, 62.4, 64, 65.5, 66.3], 0, 105, AO, AO)
    s3 += frame(xb, "Hit rate and skipped compute", [20, 40, 60, 80, 100], Yv, X, "Rate (%)")
    for v in (20, 40, 60, 80, 100):
        s3 += P(f"M{xb},{Yv(v):.1f} H{xb + 285}", G3, 1.2, dash="3 4")
    s3 += h1 + h2 + T(X(4), round(Yv(82), 1), "Hit rate", 13.5, 700, K, cls="fade", d=3.4) + T(X(4), round(Yv(50), 1), "Compute skipped", 13.5, 700, AO, cls="fade", d=3.4)
    s3 += lin(P(f"M{X(44.6):.1f},62 V300", MUTED, 1.4, dash="4 3"), "move lin", Q0, QT, f"--dx:{X(.01) - X(44.6):.1f}px")
    s3 += T(400, 384, "OpenWAM-α on VLABench", 12, 400, MUTED)

    # ---- proprioception-aware clustering (Fig. 8) ---------------------------
    k4 = .365
    px, py = (lambda v: round(252 + (v - 850) * k4, 1)), (lambda v: round(62 + (v - 160) * k4, 1))
    s4 = T(118, 34, "Robot state", 16, 700, K) + img("robot.png", 8, 78, 226, 244)
    s4 += T(404, 34, "Experience clusters", 16, 700, K)
    for nm, o in [("open", 0), ("mid", 233), ("closed", 466)]:
        pts = [(920, 373 + o), (1092, 211 + o), (1624, 211 + o), (1450, 373 + o)]
        s4 += f'<polygon points="{" ".join(f"{px(x)},{py(y)}" for x, y in pts)}" fill="#f7f7f7" stroke="{MUTED}" stroke-width="1.5"/>'
        s4 += rot(px(886), py(292 + o), nm, 13, 700)
    s4 += P(f"M{px(920)},{py(842)} V{py(170)}", K, 1.6, K1) + T(px(935), py(186), "gripper", 12, 400, MUTED, "start")
    s4 += T(px(1180), py(885), "position · rotation", 12, 400, MUTED)
    CL = {1: (1113, 261, 1212, 246), 2: (1127, 321, 1212, 358), 3: (1300, 253, 1402, 246), 4: (1330, 315, 1420, 352), 5: (1510, 257, 1470, 318),
          6: (1093, 550, 1110, 492), 7: (1288, 502, 1262, 572), 8: (1420, 548, 1470, 496), 9: (1150, 773, 1120, 718), 10: (1425, 733, 1400, 806)}
    rc = random.Random(4)

    def blob(c, fill, stroke, sw):
        x, y, rx, ry, th = CL[c][0], CL[c][1], 74, 25, -.22
        pts = []
        for i in range(24):
            q = i * math.pi / 12
            u, v = rx * math.cos(q), ry * math.sin(q)
            pts.append(f"{px(x + u * math.cos(th) - v * math.sin(th))},{py(y + u * math.sin(th) + v * math.cos(th))}")
        return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'

    for c, (x, y, lx, ly) in CL.items():
        s4 += G(blob(c, G4, MUTED, 1.4) + T(px(lx), py(ly) + 4, f"C{c}", 12.5), "fade", 1.9)
        if c == 7:
            s4 += G(blob(c, BLUE_LT, BLUE, 2.6) + T(px(lx), py(ly) + 4, "C7", 12.5, 700, BLUE), "fade", 3.6)
        for i in range(7):
            q, r0 = rc.random() * 6.28, math.sqrt(rc.random())
            s4 += C(px(x + 56 * r0 * math.cos(q)), py(y + 15 * r0 * math.sin(q) - 12 * r0 * math.cos(q)), 2.7, DARK, "#fff", .6, "pop", round(.3 + rc.random() * 1.2, 2))
    s4 += G(C(px(1288), py(502), 6, BLUE, "#fff", 1.6), "move", 2.9, f"--dx:{px(560) - px(1288):.0f}px;--dy:40px")
    s4 += T(602, 34, "Search", 16, 700, K, "start")
    s4 += T(602, 66, "Keys scanned", 13.5, 700, K, "start")
    s4 += T(602, 88, "exhaustive", 12, 400, K, "start") + R(602, 94, 170, 17, G3, "none", 0, 0, "growx", 3.8) + T(770, 88, "100%", 13, 700, K, "end", "pop", 4.4)
    s4 += T(602, 132, "one cluster", 12, 400, K, "start") + R(602, 138, 15.3, 17, BLUE, "none", 0, 0, "growx", 4.4) + T(624, 152, "≈9%", 15, 700, BLUE, "start", "pop", 4.9)
    s4 += T(602, 192, "True top-1 still found", 13.5, 700, K, "start") + R(602, 200, 170, 17, "#fff", G3, 0, 1.4) + R(602, 200, 159, 17, BLUE, "none", 0, 0, "growx", 5.2)
    s4 += T(602, 236, "93.5% of queries", 13, 700, BLUE, "start", "pop", 5.9)
    nx, ny = px(1362), py(306)
    s4 += G(C(nx, ny, 5.4, RED, "#fff", 1.6), "pop", 6.6)
    s4 += T(602, 278, "New experience", 13.5, 700, RED, "start", "fade", 6.6) + T(602, 297, "added to its cluster,", 12.5, 400, K, "start", "fade", 6.8) + T(602, 314, "no re-clustering", 12.5, 400, K, "start", "fade", 6.8)
    s4 += T(400, 384, "Scan ratio and top-1 retention measured on VLABench", 12, 400, MUTED)

    # ---- CBA architecture (Fig. 5) ------------------------------------------
    def poly(pts, fill="#fff", sw=1.6, stroke=K):
        return f'<polygon points="{" ".join(f"{z(x)},{z(y)}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'

    def halo(x, y, s, size=13):
        return (f'<text x="{z(x)}" y="{z(y)}" font-size="{size}" fill="{K}" text-anchor="middle" stroke="#f2f2f2" stroke-width="4" '
                f'paint-order="stroke" stroke-linejoin="round">{s}</text>')

    def hump(x, w, yb, hh, col):
        return f'<path d="M{z(x - w / 2)},{z(yb)} Q{z(x)},{z(yb - 2 * hh)} {z(x + w / 2)},{z(yb)}" fill="none" stroke="{col}" stroke-width="1.7"/>'

    nd = L(533, 88, "NAND Die", 16, 700) + poly([(24, 132), (42, 109), (1024, 109), (1042, 132)]) + poly([(24, 132), (1042, 132), (755, 524), (311, 524)])
    for q in [[(54, 147), (1012, 147), (951, 230), (115, 230)], [(124, 240), (941, 240), (881, 324), (186, 324)],
              [(193, 335), (872, 335), (812, 418), (254, 418)], [(260, 429), (806, 429), (746, 512), (320, 512)]]:
        nd += poly(q, G6)
    for x0, x1 in [(466, 499), (600, 570)]:
        nd += line([(x0, 147), (x1, 512)], K, 4, False) + line([(x0, 145), (x1, 514)], "#fff", 1.6, False)
    nd += halo(533, 205, "Hybrid pSLC/TLC Plane", 14)
    cd = poly([(24, 988), (42, 1010), (1024, 1010), (1042, 988)]) + poly([(311, 595), (755, 595), (1042, 988), (24, 988)])
    for q, f_ in [([(320, 611), (746, 611), (783, 662), (283, 662)], G6), ([(275, 674), (791, 674), (834, 732), (232, 732)], G6),
                  ([(230, 743), (836, 743), (886, 812), (180, 812)], G4), ([(173, 824), (893, 824), (941, 890), (125, 890)], G6),
                  ([(114, 902), (952, 902), (1002, 971), (63, 971)], G6)]:
        cd += poly(q, f_)
    cd += L(533, 796, "CMOS Periphery", 14) + L(533, 955, "Control Circuits", 14) + L(533, 1072, "CMOS Die", 16, 700)
    sc = G(nd, "move", .5, "--dx:0px;--dy:-14px") + G(cd, "move", .5, "--dx:0px;--dy:14px")
    sc += G(L(238, 576, "Hybrid-Bonding", 13.5, 700, BLUE), "fade", 1.3)
    sc += G(f'<path d="M{z(175)},{z(420)} C{z(118)},{z(490)} {z(118)},{z(610)} {z(175)},{z(684)}" fill="none" stroke="{BLUE}" stroke-width="2" marker-start="url(#{p}-b)" marker-end="url(#{p}-b)"/>', "fade", 1.3)
    tri = lambda y: poly([(1408, y), (1550, y), (1480, y + 24)], K, 0)
    pl = L(1480, 72, "Hybrid pSLC/TLC Plane", 14.5, 700) + B(1150, 98, 1808, 408, G6, "none", 0) + B(1150, 418, 1808, 490, G6, "none", 0)
    for r in range(3):
        for c in range(4):
            x, y = 1165 + 161 * c, 138 + 92 * r
            for o in (2, 1, 0):
                pl += B(x + 8 * o, y - 7 * o, x + 129 + 8 * o, y + 50 - 7 * o, "#fff", K, 1.3)
            pl += L(x + 64, y + 38, "TLC", 11.5)
    for c in range(4):
        pl += B(1165 + 161 * c, 430, 1310 + 161 * c, 480, "#fff", AO, 1.8) + L(1237 + 161 * c, 468, "pSLC", 11.5, 400, BLUE)
    pl += rot(z(1124), z(253), "values", 12.5) + L(1138, 470, "keys", 12.5, 700, BLUE, "end")
    sc += G(pl, "fade", 1.6)
    cc = tri(508) + L(1480, 590, "Control Circuits", 14.5, 700) + B(1150, 604, 1808, 724, G6, "none", 0) + L(1136, 652, "SAs", 12.5, anchor="end") + L(1136, 711, "PBs", 12.5, anchor="end")
    for c in range(4):
        x = 1165 + 161 * c
        cc += poly([(x, 620), (x + 145, 620), (x + 72, 652)]) + B(x, 677, x + 145, 714) + P(f"M{z(x)},{z(685)} L{z(x + 15)},{z(695.5)} L{z(x)},{z(706)}", K, 1.3)
    sc += G(cc, "fade", 2.1)
    pe = tri(748) + L(1480, 836, "CMOS Periphery", 14.5, 700) + B(1150, 857, 1808, 1092, G4, "none", 0)
    pe += B(1172, 876, 1786, 967, "#fff", RED, 2.2) + L(1480, 938, "Compute in Flash (CIF)", 15, 700, RED)
    for i, n in enumerate(["Ctrlr.", "SRAM", "PHY"]):
        pe += B(1172 + 210 * i, 983, 1366 + 210 * i, 1074) + L(1269 + 210 * i, 1044, n, 13.5)
    sc += G(pe, "fade", 2.6)
    vt = line([(1838, 158), (1918, 40)], K, 1.4, False, dash="3 3") + line([(1838, 490), (1918, 527)], K, 1.4, False, dash="3 3")
    vt += L(2240, 72, "Cell Read", 14.5, 700) + L(2240, 138, "TLC 3b/Cell", 13) + line([(1948, 248), (2536, 248)], K, 1.7, False) + hump(2015, 100, 248, 88, K)
    vt += "".join(hump(2110 + 63.5 * i, 38, 248, 88, K) for i in range(7))
    vt += L(2240, 308, "pSLC 1b/Cell", 13, 700, BLUE) + line([(1948, 419), (2536, 419)], K, 1.7, False) + hump(2015, 100, 419, 88, AO) + hump(2340, 340, 419, 88, AO)
    vt += L(2240, 490, "pSLC reads ~3× faster", 13.5, 700, BLUE)
    sc += G(vt, "fade", 3.2)
    bf = line([(1838, 664), (1918, 620)], K, 1.4, False, dash="3 3") + line([(1838, 726), (1918, 1085)], K, 1.4, False, dash="3 3")
    bf += L(2240, 652, "Shared Page Buffer", 14.5, 700) + L(2240, 722, "TLC programming", 12.5, 400, MUTED)
    bf += R(z(1944), z(843), z(2540) - z(1944), 25.8, G4, K, 4, 1.6)
    for i, n in enumerate(["LSB", "CSB", "MSB"]):
        x = 1967 + 188.5 * i
        bf += L(x + 86, 806, n, 13) + B(x, 861, x + 172, 908) + P(f"M{z(x)},{z(872)} L{z(x + 18)},{z(884.5)} L{z(x)},{z(897)}", K, 1.3) + L(x + 86, 990, f"PB{i}", 13, 700, BLUE)
    bf += L(2240, 1062, "pSLC key search", 12.5, 700, BLUE)
    sc += G(bf, "fade", 3.8)
    # keys flow from the pSLC row, through the bonded interface, into the search engine

    def hop(x0, y0, x1, y1, d, t):
        m = lin(C(z(x1), z(y1), 4.6, BLUE, "#fff", 1.2), "move lin", d, t, f"--dx:{z(x0) - z(x1):.1f}px;--dy:{z(y0) - z(y1):.1f}px")
        return G(G(m, "fade quick", d), "out quick", round(d + t, 2))

    for k in range(3):
        d = round(4.7 + .95 * k, 2)
        sc += hop(705, 470, 534, 470, d, .45) + hop(534, 470, 534, 778, round(d + .45, 2), .75)
        for c in range(4):
            x = 1165 + 161 * c
            sc += G(G(B(x, 430, x + 145, 480, BLUE_MID, BLUE, 1.8) + L(x + 72, 468, "pSLC", 11.5, 700, "#fff"), "fade quick", d), "out quick", round(d + .45, 2))
            sc += hop(x + 72, 490, x + 72, 695, round(d + .2, 2), .5) + hop(x + 72, 714, x + 72, 900, round(d + .7, 2), .5)
        x = 1967 + 188.5 * k
        sc += G(B(x, 861, x + 172, 908, BLUE_MID, BLUE, 1.8) + L(x + 86, 899, f"page {k}", 11.5, 700, "#fff"), "fade quick", round(d + .6, 2))
    sc += G(B(1172, 876, 1786, 967, RED, RED, 2) + L(1480, 938, "Compute in Flash (CIF)", 15, 700, "#fff"), "fade", 5.6)
    sc += T(400, 378, "Keys are compared on the CMOS die, right under the plane that stores them", 14, 700, BLUE, cls="fade", d=5.6)

    # ---- in-flash search (Fig. 5, 6) ----------------------------------------
    H0, HU = .7, .42      # start, seconds per pSLC read
    s5 = T(150, 28, "CBA NAND, per plane", 16, 700, K)
    s5 += R(14, 42, 272, 118, G6, K, 2, 1.8) + T(24, 60, "NAND die", 12.5, 700, K, "start") + T(276, 60, "values: dense TLC", 12, 400, MUTED, "end")
    for r in range(2):
        for c in range(4):
            s5 += R(26 + 63 * c, 69 + 25 * r, 57, 20, "#fff", K, 0, 1.4) + T(54.5 + 63 * c, 83.5 + 25 * r, "TLC", 11.5)
    for c in range(4):
        s5 += R(26 + 63 * c, 122, 57, 20, BLUE_LT, AO, 0, 1.8) + T(54.5 + 63 * c, 136.5, "pSLC", 11.5, 700, BLUE)
    s5 += T(150, 155, "keys: fast pSLC (3× faster reads)", 11.5, 400, BLUE)
    s5 += "".join(P(f"M{60 + 90 * i},162 V186", AO, 1.8, f"{p}-b") for i in range(3)) + T(196, 179, "bonding", 11.5, 400, MUTED)
    s5 += R(14, 190, 272, 152, G6, K, 2, 1.8) + T(24, 208, "CMOS die", 12.5, 700, K, "start") + T(276, 208, "reused TLC latches", 12, 400, MUTED, "end")
    for c in range(3):
        x = 26 + 84 * c
        s5 += R(x, 216, 78, 22, "#fff", AO, 0, 1.8) + T(x + 39, 231.5, f"PB{c}", 12.5) + P(f"M{x + 39},240 V254", AO, 1.8, f"{p}-b")
        s5 += R(x, 258, 78, 26, "#fff", AO, 0, 1.8) + T(x + 39, 276, f"CIF{c}", 12.5) + P(f"M{x + 39},286 V302", K, 1.6, K1)
        for i in range(c, 11, 3):
            t = round(H0 + HU * (i + 1), 2)
            s5 += G(G(R(x, 216, 78, 22, BLUE_MID, BLUE, 0, 2) + T(x + 39, 231.5, f"page {i}", 12.5, 700, "#fff") + R(x, 258, 78, 26, BLUE, BLUE, 0, 2) + T(x + 39, 276, f"CIF{c}", 12.5, 700, "#fff"), "fade quick", t), "out quick", round(t + HU * 2.53, 2))
    s5 += R(26, 306, 246, 24, "#fff", K, 0, 1.8) + T(149, 322.5, "Top-1", 12.5)
    tx, u = 376, 34
    end = 12
    CT = 2.53

    def seg(y, h, t0, t1, lab, fill, stroke, hexa=False):
        t1c = min(t1, end)
        if t0 >= end:
            return ""
        x, w = tx + u * t0, u * (t1c - t0)
        shp = (f'<path d="M{x:.1f},{y + h / 2} l5,{-h / 2} H{x + w - 5:.1f} l5,{h / 2} l-5,{h / 2} H{x + 5:.1f} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>' if hexa
               else R(round(x, 1), y, round(w, 1), h, fill, stroke, 0, 1.5))
        return lin(shp, "growx lin", round(H0 + HU * t0, 2), round(HU * (t1c - t0), 2)) + (T(round(x + w / 2, 1), y + h / 2 + 4.5, str(lab), 12, 400, K, cls="fade", d=round(H0 + HU * t0 + .1, 2)) if w > 14 else "")

    s5 += T(316, 34, "One CIF per plane (Lincoln, pSLC)", 14.5, 700, K, "start") + T(784, 34, "CIF-bound", 13.5, 700, RED, "end")
    s5 += T(316, 60, "Read", 12.5, 400, K, "start") + T(316, 87, "CIF", 12.5, 400, K, "start")
    s5 += seg(44, 22, 0, 1, 0, G6, K) + seg(44, 22, 1, 2, 1, G6, K)
    for i in range(5):
        e = 1 + CT * (i + 1)
        s5 += seg(71, 22, 1 + CT * i, e, i, G6, K) + seg(44, 22, e, e + 1, i + 2, G6, K)
        a0 = 2 if i == 0 else 1 + CT * i + 1
        if a0 < end:
            w = min(e, end) - a0
            s5 += R(round(tx + u * a0 + 3, 1), 46, round(u * w - 6, 1), 18, "#fff", RED, 0, 1.5, "fade", round(H0 + HU * a0, 2), "4 3")
    s5 += T(316, 128, "Three interleaved CIFs (FlashX)", 14.5, 700, BLUE, "start") + T(784, 128, "Sensing-bound", 13.5, 700, BLUE, "end")
    s5 += T(316, 154, "Read", 12.5, 400, K, "start")
    for i in range(12):
        s5 += seg(138, 22, i, i + 1, i, G6, K)
    for c in range(3):
        s5 += T(316, 182 + 22 * c, f"PB{c}", 12.5, 400, K, "start") + T(316, 252 + 22 * c, f"CIF{c}", 12.5, 400, K, "start")
        for i in range(c, 11, 3):
            s5 += seg(168 + 22 * c, 18, i + 1, i + 1 + CT, i, "#e4effd", AO, True) + seg(238 + 22 * c, 18, i + 1, i + 1 + CT, i, "#8fbcf0", BLUE)
    s5 += lin(P(f"M{tx + u * end},40 V302", MUTED, 1.4, dash="4 3"), "move lin", H0, round(HU * end, 2), f"--dx:{-u * end}px")
    e = round(H0 + HU * end, 2)
    s5 += T(316, 332, "Search throughput (GB/s per die)", 12.5, 700, K, "start")
    for i, (lab, v) in enumerate([("Lincoln", 2.13), ("FlashX", 5.46)]):
        y = 341 + 24 * i
        s5 += T(316, y + 14, lab, 12.5, 700 if i else 400, BLUE if i else K, "start") + R(tx, y, round(52 * v, 1), 18, BLUE if i else G3, "none", 0, 0, "growx", e)
        s5 += T(round(tx + 52 * v + 7, 1), y + 14, f"{v}", 13.5, 700, BLUE if i else K, "start", "pop", round(e + .7, 2))
    s5 += T(784, 382, "2.57×", 22, 700, RED, "end", "pop", round(e + .9, 2))
    s5 += T(150, 366, "16 KB pages rotate through", 12, 400, MUTED) + T(150, 382, "latches that TLC writes already need", 12, 400, MUTED)

    # ---- results (Fig. 9, 10) -----------------------------------------------
    s6 = T(200, 28, "Task Success Rate (%)", 16, 700, K)
    s6 += R(108, 38, 11, 11, G3, K, 0, 1) + T(124, 48, "Full denoising", 12, 400, K, "start") + R(222, 38, 11, 11, BLUE, K, 0, 1) + T(238, 48, "FlashX", 12, 400, K, "start")
    vb, vh = 216, 146
    for v in (0, 50, 100):
        y = vb - vh * v / 100
        s6 += P(f"M42,{y} H376", G4 if v else K, 1.4 if v else 2) + T(36, y + 4, str(v), 12, 400, K, "end")
    for i, (b1, full, ours) in enumerate([("VLABench", 33.8, 44.6), ("LIBERO-Plus", 85.7, 86.8), ("VLABench", 56.7, 59.3), ("LIBERO-Plus", 72.2, 78.7)]):
        x, d = 52 + 82 * i, .5 + .45 * i
        for k, (v, c) in enumerate([(full, G3), (ours, BLUE)]):
            hh = round(vh * v / 100, 1)
            s6 += R(x + 33 * k, round(vb - hh, 1), 31, hh, c, "none", 0, 0, "grow", round(d + .2 * k, 2))
            s6 += T(x + 15.5 + 33 * k, round(vb - hh - 5, 1), f"{v:.0f}", 13, 700, BLUE if k else K, cls="pop", d=round(d + .8 + .2 * k, 2))
        s6 += T(x + 32, 232, b1, 11.5)
    s6 += T(125, 249, "VLA (π0.5)", 12.5, 700) + T(289, 249, "WAM (OpenWAM-α)", 12.5, 700)
    s6 += T(606, 28, "Normalized Latency", 16, 700, K)
    for x, c, lab in [(452, G3, "Encode"), (526, "#595959", "Denoising"), (618, "#d40000", "Experience retrieval")]:
        s6 += R(x, 38, 11, 11, c, K, 0, 1) + T(x + 16, 48, lab, 12, 400, K, "start")
    uy = 31
    for v in range(5):
        s6 += P(f"M440,{vb - uy * v} H784", G4 if v else K, 1.4 if v else 2) + T(433, vb - uy * v + 4, str(v), 12, 400, K, "end")
    names = [("Full", "DiT"), ("SSD", "search"), ("Naïve", "CIF"), ("FlashX", "")]
    groups = [("VLA", [(.86, 0, .57), (.86, 2.98, .11), (.86, 3.64, .10), (.86, .03, .11)]), ("WAM", [(0, 0, 3.73), (.26, .76, .73), (.26, .92, .73), (.26, .02, .72)])]
    for g, (gn, rows) in enumerate(groups):
        for i, (en, re_, dn) in enumerate(rows):
            x, d = 450 + 172 * g + 40 * i, round(2.6 + .35 * i + .25 * g, 2)
            y, st_ = vb, ""
            for v, c in [(en, G3), (re_, "#d40000"), (dn, "#595959")]:
                if v:
                    st_ += R(x, round(y - uy * v, 1), 28, round(uy * v, 1), c, K, 0, .8)
                    y -= uy * v
            s6 += lin(st_, "grow", d, .9)
            s6 += T(x + 14, round(y - 5, 1), f"{en + re_ + dn + 1e-6:.1f}", 12, 700, BLUE if i == 3 else K, cls="pop", d=round(d + .8, 2))
            s6 += T(x + 14, 231, names[i][0], 10.5, 700 if i == 3 else 400, BLUE if i == 3 else K) + T(x + 14, 243, names[i][1], 10.5)
        s6 += T(450 + 172 * g + 74, 260, gn, 12.5, 700)
    s6 += T(612, 276, "LIBERO-Plus, Orin NX, INT8 + 2:4", 11, 400, MUTED) + T(207, 268, "FP16, largest bank, clustered search", 11, 400, MUTED)
    s6 += P("M20,290 H780", G4, 1.5)
    for x, n, l1, l2, d in [(140, "+12.24%p", "task success", "up to, vs. full denoising", 5.0), (400, "132×", "faster retrieval", "vs. SSD-based search", 5.4), (660, "1.29–3.95×", "end-to-end speedup", "vs. SSD-based warm start", 5.8)]:
        s6 += T(x, 332, n, 30, 700, BLUE, cls="pop", d=d) + T(x, 354, l1, 14, 700, K, cls="fade", d=d) + T(x, 373, l2, 12, 400, MUTED, cls="fade", d=d)

    return svg(p, "FlashX explainer", [
        scene("Reuse", "Each step reuses the closest past success. With a <b>large bank</b>, matches are better and the task succeeds.", s1, 11000, .92),
        scene("Denoise", "The retrieved latent is already partly denoised, so only <b>2 of 10</b> steps run, adapted to the current observation.", s2, 7000),
        scene("Scaling", "More experience raises <b>success and skipped compute together</b>, instead of trading one for the other.", s3, 6800),
        scene("Clusters", "Scenes vary, but the robot's body does not. Grouping by robot state searches <b>about 9%</b> of the keys.", s4, 8500, .88),
        scene("CBA", "<b>CBA NAND</b> builds the CMOS logic as its own die and bonds it under the cell array, leaving room for search engines at every plane.", sc, 8500),
        scene("In flash", "Three interleaved engines keep up with fast pSLC reads, with no added page buffers.", s5, 8500, .9),
        scene("Results", "Higher task success than full denoising, and retrieval no longer cancels the saved compute.", s6, 8000, .9),
    ], 400)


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
