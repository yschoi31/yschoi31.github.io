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
    for name, col in [("r", RED), ("b", BLUE), ("k", INK), ("m", MUTED)]:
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


def scene(name, cap, body):
    return f'<g class="sc" data-title="{esc(name)}" data-cap="{esc(cap)}">{body}</g>'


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
    p = "lf"
    s1 = title("Coding agents wait on tools, and their KV is evicted")
    lanes = [[(0, "a"), (1, "d"), (2, "d"), (3, "a*"), (4, "d")],
             [(1, "a"), (2, "d"), (3, "d"), (4, "d"), (5, "a*")],
             [(0, "a"), (1, "a"), (2, "d"), (3, "d"), (4, "a*")],
             [(2, "a"), (3, "d"), (4, "a"), (5, "d")]]
    for r, lane in enumerate(lanes):
        y = 72 + 38 * r
        s1 += T(40, y + 19, f"Req {r}", 12, 700, INK, "start")
        for (t, k) in lane:
            x = 100 + 62 * t
            if k.startswith("a"):
                s1 += R(x, y, 54, 26, fill=BLUE_LT, stroke=BLUE, cls="pop", d=0.15 * t)
                if k == "a*":
                    s1 += T(x + 27, y + 19, "★", 16, 800, RED, cls="pop", d=1.8 + 0.1 * r)
            else:
                s1 += R(x, y, 54, 26, fill=G6, stroke=LINE, dash="4 3", cls="fade", d=0.15 * t)
    s1 += G(R(100, 236, 12, 12, fill=BLUE_LT, stroke=BLUE, rx=3) + T(118, 246, "active", 11, 500, INK, "start") +
            R(170, 236, 12, 12, fill=G6, stroke=LINE, rx=3, dash="3 2") + T(188, 246, "dormant", 11, 500, INK, "start") +
            T(256, 247, "★", 13, 800, RED, "start") + T(272, 246, "recompute", 11, 500, INK, "start"))
    s1 += R(530, 72, 190, 156, fill=G6, stroke=INK) + T(625, 94, "HBM", 13, 800)
    for i in range(5):
        y = 104 + 23 * i
        dormant = i in (1, 2, 4)
        s1 += R(545, y, 160, 18, fill="#fff" if dormant else BLUE, stroke=LINE if dormant else "none", rx=4, dash="3 2" if dormant else None, cls="pop", d=0.3 + 0.1 * i)
        if dormant:
            s1 += T(625, y + 14, "evicted", 11, 800, RED, cls="pop", d=1.3 + 0.1 * i)
    s1 += takeaway("Dormant states outnumber active ones 3.0–4.2×.", RED, 2.0, 300)

    s2 = title("Keep dormant states in QLC flash instead")
    s2 += R(40, 120, 110, 100, fill="#fff", stroke=K) + T(95, 175, "GPU", 16, 800)
    s2 += R(200, 70, 220, 60, fill=G6, stroke=INK) + T(310, 105, "HBM · active", 13, 700)
    s2 += R(200, 150, 340, 118, fill=INK, stroke="none") + T(370, 174, "QLC-HBF · 4× capacity", 13, 800, "#fff")
    for i in range(14):
        s2 += R(216 + 44 * (i % 7), 188 + 34 * (i // 7), 36, 24, fill=DARK, stroke=MUTED, rx=4, cls="pop", d=0.2 + 0.05 * i)
    s2 += G(R(260, 222, 36, 24, fill=BLUE_LT, stroke=BLUE, sw=2.5, rx=4), "move", 1.0, "--dx:120px;--dy:-142px")
    s2 += P("M200,234 C175,234 165,212 152,202", BLUE, 3, marker=f"{p}-b", cls="fade flow", d=2.0)
    s2 += T(160, 262, "reload", 12, 800, BLUE, cls="fade", d=2.0)
    s2 += P("M200,100 L152,140", INK, 2, marker=f"{p}-k")
    s2 += T(580, 100, "Recompute", 12, 700, RED, "start", "fade", 1.4)
    s2 += R(580, 108, 180, 16, fill=RED, stroke="none", rx=3, cls="growx", d=1.4)
    s2 += T(580, 150, "Read back", 12, 700, BLUE, "start", "fade", 1.8)
    s2 += R(580, 158, 4, 16, fill=BLUE, stroke="none", rx=2, cls="fade", d=1.8)
    s2 += T(580, 200, "≈2,700× cheaper", 15, 800, BLUE, "start", "fade", 2.2)
    s2 += T(760, 88, "not to scale", 10, 400, MUTED, "end")
    s2 += takeaway("Spend capacity on retention, not a bigger batch.", BLUE, 2.6, 310)

    s3 = title("Make QLC fast and durable")
    for i, (lab, sens) in enumerate([("LSB", 1), ("CSB", 2), ("MSB", 6), ("TSB", 6)]):
        x = 50 + 78 * i
        s3 += R(x, 190 - 14 * sens, 52, 14 * sens, fill=BLUE if i < 2 else G3, stroke="none", rx=3, cls="grow", d=0.2 + 0.1 * i)
        s3 += T(x + 26, 208, lab, 12, 800, BLUE if i < 2 else MUTED)
    s3 += T(50, 82, "QLC page sensing steps", 11, 600, MUTED, "start")
    s3 += T(50, 240, "fast-page allocation · session grouping", 12, 700, INK, "start", "fade", 1.0)
    s3 += T(50, 258, "HBM write buffering", 12, 700, INK, "start", "fade", 1.2)
    s3 += tile(430, 64, 330, 100, "7.04×", "throughput · 10.96× energy eff.", "vs. SLC-HBF + batch expansion", 0.6)
    s3 += tile(430, 178, 330, 100, "2.36×", "throughput", "vs. QLC-HBF + CDA alone", 1.1)
    return svg(p, "LaFlash explainer", [
        scene("Problem", "Coding agents idle on tool calls; HBM can't keep their KV caches, so contexts are recomputed.", s1),
        scene("Idea", "Capacity-driven acceleration: retain dormant KV in QLC high-bandwidth flash and read it back on resume.", s2),
        scene("Result", "Page-aware placement and write buffering make QLC practical: <b>7.04× throughput</b>.", s3),
    ])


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
