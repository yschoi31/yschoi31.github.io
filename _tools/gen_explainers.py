"""Generate GIF-like storyboard SVG explainers.
Usage: python3 _tools/gen_explainers.py _includes/explainers
Palette follows the LaFlash figures: ~70% neutral gray, ~20% blue, ~10% red.
Each scene is a <g class="sc">; animation helpers (fade/pop/move/grow/flow) are styled in
_sass/_custom.scss and driven by assets/js/storyboard.js."""
import math, os, random, re, sys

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
    for name, col in [("r", RED), ("b", BLUE), ("k", INK), ("m", MUTED)] + ([("a", K)] if p in ("lf", "fx", "el", "rt", "sv", "sm") else []):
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
    """Redrawn from the paper: Fig. 2/4b (MoE x SD), Fig. 5 (elasticity), Fig. 1/6 (3D stack) animated with Fig. 7, Fig. 1 right."""
    p = "el"
    IMG = "{{ base_path }}/images/research/elmoe-3d/"
    GL = "#ececec"

    def spline(pts):
        dd = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for i in range(len(pts) - 1):
            a0, b, c, e = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            dd += (f" C{b[0] + (c[0] - a0[0]) / 6:.1f},{b[1] + (c[1] - a0[1]) / 6:.1f} "
                   f"{c[0] - (e[0] - b[0]) / 6:.1f},{c[1] - (e[1] - b[1]) / 6:.1f} {c[0]:.1f},{c[1]:.1f}")
        return dd

    def draw(dd, col, d, t=1.2, sw=3, marker=None):
        m = f' marker-end="url(#{p}-{marker})"' if marker else ""
        s = (f'<path d="{dd}" pathLength="1" fill="none" stroke="{col}" stroke-width="{sw}" '
             f'class="draw" style="--d:{d}s;--t:{t}s"/>')
        if marker:  # the arrow head appears once the line has arrived
            s += f'<path d="{dd}" fill="none" stroke="none" stroke-width="{sw}"{m} class="fade quick" style="--d:{d + t:.2f}s"/>'
        return s

    # colours of the paper figures
    ACT, ACT_LT, HBC, B1, B3 = "#d45472", "#f9dbe2", "#93c5e4", "#82ade8", "#d2e1f7"
    VIO, VIO_LT, PUR, PUR_LT, EXL, F2, HOT = "#7b78ff", "#dfdfff", "#9a6fb5", "#e8daf0", "#b9a0e8", "#f2f2f2", "#ff0000"
    MONO = "Consolas,'DejaVu Sans Mono',Menlo,monospace"

    def t(x, y, s, size=14, w=400, fill=K, anchor="middle", it=False, cls=None, d=None, font=None):
        s = re.sub(r"_\{(.+?)\}", r'<tspan dy="%.1f" font-size="%d">\1</tspan>' % (size * .2, size * .68), s)
        o = (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}"'
             + (' font-style="italic"' if it else "") + (f' font-family="{font}"' if font else "") + f">{s}</text>")
        return G(o, cls, d) if cls else o

    def rot(x, y, s, size=13, fill=K):
        return f'<g style="transform-box:view-box;transform-origin:0 0" transform="rotate(-90 {x} {y})">{t(x, y, s, size, 400, fill)}</g>'

    def cross(x, y, r, d, col=HOT, sw=3):
        return G(P(f"M{x - r},{y - r} L{x + r},{y + r} M{x + r},{y - r} L{x - r},{y + r}", col, sw), "pop", d)

    def both(dd):
        return f'<path d="{dd}" fill="none" stroke="{K}" stroke-width="1.8" marker-start="url(#{p}-a)" marker-end="url(#{p}-a)"/>'

    def box(x, y, w, h, s_, f=F2, st=K, size=15):
        return R(x, y, w, h, f, st, 4, 2) + t(x + w / 2, y + h / 2 + size * .35, s_, size)

    # ---- 1. MoE x SD ------------------------------------------------------
    def experts(x, y, lit, waste=()):
        s = "".join(R(x + 23 * (i % 8), y + 23 * (i // 8), 18, 18, "#fff", K, 5, 1.7) for i in range(24))
        for i, d in lit.items():
            s += R(x + 23 * (i % 8), y + 23 * (i // 8), 18, 18, ACT_LT, ACT, 5, 2.2, "fade", d)
        for i, d in waste:
            s += R(x + 23 * (i % 8), y + 23 * (i // 8), 18, 18, HOT, HOT, 5, 2.2, "fade", d)
        return s

    def chart(y, ttl, vmax, ticks, series):
        x0, w, h = 486, 218, 112
        X = lambda b: x0 + 12 + (b - 1) * (w - 24) / 31
        Y = lambda v: y + h - v * h / vmax
        s = t(x0 + w / 2, y - 10, ttl, 16, 700)
        for v in ticks:
            s += P(f"M{x0},{Y(v)} h{w}", G4, 1.2) + t(x0 - 7, Y(v) + 5, str(v), 13, anchor="end")
        s += R(x0, y, w, h, "none", K, 0, 2)
        for b in (1, 8, 16, 32):
            s += t(X(b), y + h + 16, str(b), 13)
        for vals, col, name, d, ly in series:
            pts = [(X(b), Y(v)) for b, v in zip((1, 4, 8, 16, 32), vals)]
            s += draw(spline(pts), col, d, 1, 3)
            s += G("".join(C(round(px, 1), round(py, 1), 3.2, "#fff", K, 1.5) for px, py in pts), "fade", d + .8)
            s += t(x0 + w + 8, Y(vals[-1]) + ly, name, 15, 700, col, "start", cls="fade", d=d + 1)
        return s

    s1 = t(28, 34, "Autoregressive Decoding (AR)", 16.5, 700, anchor="start")
    s1 += C(58, 85, 13, B3, K, 2, "pop", .2) + t(58, 119, "1 Token", 14.5)
    s1 += P("M80,85 H192", K, 2.2, f"{p}-a", "fade", .6) + t(136, 76, "Router", 14.5)
    s1 += experts(206, 54, {9: 1.0, 14: 1.0}) + t(296, 142, "Few Experts Loaded", 15, it=True, cls="fade", d=1.3)
    s1 += P("M28,164 H410", G3, 2, dash="2 5")
    s1 += t(28, 196, "Speculative Decoding (SD): Verify", 16.5, 700, anchor="start")
    nodes = [(42, 240), (82, 240), (122, 240), (162, 240), (82, 282), (122, 282), (162, 282)]
    for i, j in [(0, 1), (1, 2), (2, 3), (0, 4), (1, 5), (5, 6)]:
        (xa, ya), (xb, yb) = nodes[i], nodes[j]
        n = ((xb - xa) ** 2 + (yb - ya) ** 2) ** .5
        s1 += P(f"M{xa + 12 * (xb - xa) / n:.1f},{ya + 12 * (yb - ya) / n:.1f} L{xb - 13 * (xb - xa) / n:.1f},{yb - 13 * (yb - ya) / n:.1f}", K, 1.7, f"{p}-a", "fade", 2.1 + .12 * j)
    for i, (x, y) in enumerate(nodes):
        s1 += C(x, y, 11, B3, K, 2, "pop", 2 + .12 * i)
    s1 += t(102, 318, "Drafted Tokens", 14.5)
    s1 += P("M180,260 H198", K, 2.2, f"{p}-a", "fade", 3)
    sd = [9, 14, 1, 6, 12, 19, 3, 22, 8, 17, 4, 11, 16, 23]
    s1 += experts(206, 226, {e: 3.2 + .12 * i for i, e in enumerate(sd)}, [(e, 6.1) for e in sd[6:]])
    s1 += t(296, 318, "Most Experts Loaded", 15, it=True, cls="fade", d=4.8)
    for i in (2, 3, 4, 6):
        x, y = nodes[i]
        s1 += C(x, y, 11, F2, G3, 2, "fade", 5.5) + cross(x, y, 5, 5.6, HOT, 2.4)
    s1 += t(219, 356, "Experts Loaded Even for Rejected Tokens", 17, 700, HOT, it=True, cls="pop", d=6.2)
    s1 += chart(38, "Memory Access [GB]", 17, (0, 4, 8, 12, 16),
                [((1.5, 6.2, 9.0, 11.1, 13.6), MUTED, "AR", 1.2, 14), ((10.7, 14.1, 14.5, 14.6, 14.65), ACT, "Verify", 4.6, -2)])
    s1 += chart(220, "Latency per Token [ms]", 162, (0, 50, 100, 150),
                [((21, 60, 88, 122, 149), MUTED, "AR", 6.6, 5), ((42, 47, 51, 55, 70), "#4a86d8", "SD", 7.0, 5)])
    s1 += t(595, 370, "Batch Size", 15)
    s1 += G(R(491, 278, 14, 46, "none", HOT, 7, 2.2) + t(512, 323, "SD Slower", 14.5, 700, HOT, "start"), "pop", 8.2)

    # ---- 2. motivation: two elastic axes (Fig. 5a) meet in one map (Fig. 5b) ----
    s2 = t(192, 28, "Elastic Axis 1: Expert", 16.5, 700)
    GX, GY, GS = 66, 70, 34
    s2 += both(f"M{GX},58 H{GX + 8 * GS - 12}") + R(GX + 98, 48, 68, 20, "#fff", "none", 0) + t(GX + 132, 63, "Hotness", 15)
    s2 += both(f"M50,{GY - 1} V{GY + 99}") + R(42, GY + 18, 18, 60, "#fff", "none", 0) + rot(55, GY + 48, "Tokens", 14)
    for r in range(4):
        for c in range(8):
            s2 += R(GX + GS * c, GY + 26 * r, 24, 20, "#fff", K, 6, 1.8)
            if c > 3:
                s2 += R(GX + GS * c, GY + 26 * r, 24, 20, F2, G3, 6, 1.8, "fade", 1.0)
    for r, c, c0 in ((0, 1, 1), (0, 2, 6), (1, 0, 0), (1, 3, 3), (2, 2, 4), (2, 3, 7), (3, 3, 3), (3, 1, 5)):
        m = R(GX + GS * c, GY + 26 * r, 24, 20, ACT_LT, ACT, 6, 2)
        s2 += G(m, "move", 1.0, f"--dx:{GS * (c0 - c)}px") if c != c0 else m
    s2 += G(R(GX + 4 * GS + 16, GY + 29, 98, 40, "#fff", "none", 0, op=.85) + t(GX + 6 * GS - 5, GY + 46, "Not", 15) + t(GX + 6 * GS - 5, GY + 64, "Selected", 15), "fade", 2.0)
    s2 += P("M24,190 H350", K, 1.8) + t(192, 216, "Elastic Axis 2: Bit-Width", 16.5, 700)

    def bits(x, y, names, stroke=K, col=K, sgn=G4):
        s = ""
        for i, n in enumerate(names):
            s += R(x + GS * i, y, GS, 30, sgn if i == 0 else "#fff", stroke, 0, 2) + t(x + GS * i + GS / 2, y + 21, n, 16, fill=col, font=MONO)
        return s

    n8 = ["s", "b6", "b5", "b4", "b3", "b2", "b1", "b0"]
    s2 += t(GX - 6, 257, "INT8", 15, anchor="end") + bits(GX, 236, n8)
    s2 += P(f"M{GX},268 V310 M{GX + 4 * GS},268 V310", B1, 2, dash="2 4", cls="fade", d=2.2)
    s2 += G(G(bits(GX, 312, n8[:4], B1, "#4a86d8", F2), "move", 2.2, "--dy:-76px"), "fade quick", 2.2)
    s2 += t(GX + 2 * GS, 363, "MSB Slice", 16, fill="#4a86d8", cls="fade", d=2.8) + t(GX + 4 * GS + 14, 333, "No Memory Duplication", 14, it=True, anchor="start", cls="fade", d=2.8)
    s2 += G(P("M372,190 H384", K, 7) + f'<path d="M382,179 L400,190 L382,201 Z" fill="{K}"/>', "fade", 3.4)
    s2 += G(t(606, 28, "High Acceptance within HB Capacity", 16.5, 700)
            + f'<image href="{IMG}acceptance.jpg" x="408" y="42" width="386" height="295.7"/>', "fade", 3.6)
    s2 += G(C(615.3, 149.1, 17, "none", HOT, 3, "blink", 4.6), "pop", 4.6)
    s2 += G(R(414, 356, 13, 13, ACT, K, 0, 1.6) + t(433, 368, "HB-Cachable Draft Config.", 14.5, anchor="start") + R(632, 356, 13, 13, "#ffff00", K, 0, 1.6) + t(651, 368, "Optimal Point", 14.5, anchor="start"), "fade", 3.6)

    # ---- 3, 4. Elastic-SD on the 3D stack (Fig. 6, 7; Sec. IV-V): 16 HB banks, each right above its own PE -----
    # Draft: light passes, one per token, MSB slices of cached experts only. Verify: all tokens at once, so many
    # experts, and their LSB slices (or all 8 bits on a miss) stream in from EXT over the streamline link.
    # The memories are drawn logically (which expert), the logic die physically: MSB slices drop from each bank to
    # its own PE (tensor parallel), LSB slices pass every PE on the streamline (data parallel).
    DX, DY, GAP = 100, 128, 166
    HB, LG, EX = (14, 188), (14, 188 + GAP), (394, 354)
    rows = [(.79, .97), (.58, .76), (.24, .42), (.03, .21)]
    cells = [(9 + 79 * c, r) for r in rows for c in range(4)]
    CW = 74  # tile width; left half = MSB slice, right half = LSB slice

    def pt(pl, x, v):
        return pl[0] + x + DX * v, pl[1] - DY * v

    def poly(pl, x0, v0, x1, v1):
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in (pt(pl, x0, v0), pt(pl, x1, v0), pt(pl, x1, v1), pt(pl, x0, v1))) + " Z"

    def shp(dd, fill, st=K, sw=1.5, op=None):
        return f'<path d="{dd}" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-linejoin="round"' + (f' opacity="{op}"' if op else "") + "/>"

    def die(pl, w, fill="#fff"):
        (xa, ya), (xb, yb), (xc, yc) = pt(pl, 0, 0), pt(pl, w, 0), pt(pl, w, 1)
        return shp(poly(pl, 0, 0, w, 1), fill, K, 2) + P(f"M{xa},{ya + 1.5} H{xb + 1} L{xc + 1.5},{yc}", K, 4.5)

    def grid(pl, part, fill, st=K, sw=1.5, only=range(4)):
        """The same tile on all PEs (or on some columns), drawn as one shape."""
        a0, a1 = {"all": (0, CW), "msb": (0, CW / 2), "lsb": (CW / 2, CW)}[part]
        return shp(" ".join(poly(pl, x + a0, v0, x + a1, v1) for i, (x, (v0, v1)) in enumerate(cells) if i % 4 in only), fill, st, sw)

    def sl(cx, cy, w, h, part, lab="", f=None, st=K, sw=2, size=15, dash=None):
        """Weight slice: rounded left side = MSB slice, rounded right side = LSB slice."""
        x, r, y = round(cx - w / 2, 1), h / 2, round(cy - h / 2, 1)
        dd = (f"M{x + w},{y} H{x + r} A{r},{r} 0 0 0 {x + r},{y + h} H{x + w} Z" if part == "msb" else
              f"M{x},{y} H{x + w - r} A{r},{r} 0 0 1 {x + w - r},{y + h} H{x} Z")
        f = f or (HBC if part == "msb" else PUR_LT)
        return (f'<path d="{dd}" fill="{f}" stroke="{st}" stroke-width="{sw}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>"
                + (t(round(cx, 1), round(cy + size * .36, 1), lab, size, 700) if lab else ""))

    def dur(inner, t0, t1=None):
        g = G(inner, "fade quick", t0)
        return G(g, "out quick", t1) if t1 is not None else g

    def ride(inner, dx, dy, d, tm, t1=None):
        return dur(lin(inner, "move lin", d, tm, f"--dx:{dx:.1f}px;--dy:{dy:.1f}px"), d, t1)

    # expert, cached, time of the MSB drop, time of the stream from EXT; the first one is slower
    ver = [(0, True, .85, 1.05), (3, True, .5, .75), (4, True, .5, .75), (5, False, 0, 1.0), (6, False, 0, 2.0)]
    ly = LG[1] - DY * .5  # height of the streamline link
    beams = "".join("M%.1f,%.1f V%.1f " % (pt(LG, x + o, (v0 + v1) / 2) + (pt(LG, x, (v0 + v1) / 2)[1] - GAP,)) for x, (v0, v1) in cells for o in (15, 24))

    # back to front: external link, logic die, hybrid bonds, HB die
    s3 = shp(poly(LG, 323, .36, EX[0] - LG[0] + 8, .64), EXL, "none", 0)
    s3 += die(LG, 330) + grid(LG, "all", "#fff") + shp(poly(LG, 9, .47, 328, .53), K, K, 1)
    s3 += f'<path d="{beams}" fill="none" stroke="{VIO}" stroke-width="2" opacity=".28"/>'
    top = die(HB, 330, "#eaf4fa") + die(EX, 296)
    hbp = {e: pt(HB, x, v) for e, (x, v) in {0: (66, .72), 1: (163, .72), 3: (260, .72), 2: (66, .27), 4: (163, .27), 7: (260, .27)}.items()}
    exp_ = {e: pt(EX, 53 + 63 * (i % 4), (.72, .27)[i // 4]) for i, e in enumerate([0, 1, 3, 2, 4, 7, 5, 6])}
    SW, SH = 28, 31  # one 4-bit slice; a full INT8 expert is always two of them, in both memories

    def half_(x, y, part, lab, f, st=K, sw=2, col=K, dash=None):
        s = sl(x + (-SW / 2 if part == "msb" else SW / 2), y, SW, SH, part, "", f, st, sw, dash=dash)
        return s + (t(round(x + (-SW / 2 + 1 if part == "msb" else SW / 2 - 1), 1), round(y + 5.5, 1), lab, 15, 700, col) if lab else "")

    def hb(e, f=None, st=K, sw=2, col=K):  # the MSB half only
        return half_(*hbp[e], "msb", f"E{e}", f, st, sw, col)

    def ext(e, f=None, st=K, sw=2):  # the LSB half, or both halves if the expert is not cached
        x, y = exp_[e]
        if e in (5, 6):
            return "".join(half_(x, y, part, f"E{e}", f or PUR_LT, st, sw) for part in ("msb", "lsb"))
        return half_(x, y, "lsb", f"E{e}", f, st, sw)
    top += "".join(half_(*hbp[e], "lsb", "", "none", MUTED, 1.4, dash="3 3") for e in hbp)
    top += "".join(half_(*exp_[e], "msb", "", "none", MUTED, 1.4, dash="3 3") for e in hbp)
    top += "".join(hb(e) for e in hbp if e != 2) + "".join(ext(e) for e in exp_)
    top += t(10, 78, "HB MEM", 16, 700, anchor="start") + t(10, 96, "MSB Only", 14, it=True, anchor="start")
    top += t(10, 382, "Logic Die", 16, 700, anchor="start") + t(87, 382, "16 PEs", 14, it=True, anchor="start")
    top += t(500, 219, "EXT MEM", 16, 700, anchor="start") + t(580, 219, "LSB or Full INT8", 14, it=True, anchor="start")

    def phase(now):
        """Elastic-SD alternates between two phases; each has its own scene."""
        s = ""
        for i, (n, f) in enumerate((("Draft", HBC), ("Verify", "#d9c4ea"))):
            x, on = 10 + 96 * i, i == now
            s += R(x, 8, 88, 30, f if on else "#fff", K if on else G3, 5, 2.4 if on else 2) + t(x + 44, 29, n, 16.5, 700 if on else 400, K if on else MUTED)
        s += sl(225, 23, 36, 25, "msb", "", "#fff") + sl(261, 23, 36, 25, "lsb", "", "#fff")  # key to the slices
        s += t(227, 27.5, "MSB", 12.5, 700) + t(259, 27.5, "LSB", 12.5, 700)
        return s + t(350, 29, "Tokens", 14.5, anchor="end")

    key = lambda s_, c, t0, t1, z=19: dur(t(300, 384, s_, z, 700, c), t0, t1 and round(t1 - .2, 2))
    beam = lambda d: lin(f'<path d="{beams}" fill="none" stroke="{VIO}" stroke-width="3"/>', "flash lin", d, .6)
    low, high, lit, top = s3, top, "", hb(2) + phase(0)
    hbp[6] = hbp[2]  # E6 takes the place of E2 during verify
    def par(t0, t1, on=None, tag="LSB"):
        """Two lines naming the two data flows; the running one is black."""
        s = ""
        for i, (a_, b_) in enumerate((("MSB (TP):", "Each PE Gets Its Own Slice"), (f"{tag} (DP):", "All PEs Get the Same Slice"))):
            c = K if on == i else G3
            s += t(546, 374 + 18 * i, f'<tspan font-weight="700">{a_}</tspan> {b_}', 13.5, 400, c, "start")
        return dur(s, t0, t1)
    drop = lambda d, t1=None: ride(grid(LG, "msb", HBC, ACT, 2.2), 0, -GAP + 10, d, .4, t1)  # under the HB die

    # ---- draft: five light passes, the router can only pick experts that are in HB
    order = [0, 1, 3, 2, 4, 7, 6, 5]
    toks = [  # start, gating scores in this order, picked experts, missed expert
        (1.4, (75, 20, 46, 18, 39, 13, 54, 26), (0, 3), 6), (2.2, (70, 26, 22, 14, 52, 18, 30, 16), (0, 4), None),
        (2.9, (24, 20, 62, 16, 48, 18, 22, 55), (3, 4), 5), (3.6, (72, 30, 50, 12, 24, 22, 34, 18), (0, 3), None),
        (4.3, (56, 22, 30, 16, 66, 24, 20, 34), (4, 0), None)]
    gx, gb = 552, 178
    bx = {e: gx + 28 * i + 12 for i, e in enumerate(order)}
    q = t(662, 27, "Expert Throttling", 17, 700) + R(538, 38, 250, 164, F2, "none", 0) + R(gx - 4, 100, 170, gb - 100, HBC, "none", 0)
    for k, (d, sc, pick, miss) in enumerate(toks):
        b = ""
        for e, h in zip(order, sc):
            b += R(bx[e] - 10, gb - h, 20, h, *((PUR_LT, PUR) if e == miss and k else (ACT, K) if e in pick and k else ("#fff", K)), 0, 2)
            if k == 0 and (e in pick or e == miss):
                b += R(bx[e] - 10, gb - h, 20, h, *((PUR_LT, PUR) if e == miss else (ACT, K)), 0, 2, "fade", {0: .4, 6: .65, 3: 1.15}[e])
        hs = dict(zip(order, sc))
        ar = [P(f"M640,71 V84 H{bx[e]} V{gb - hs[e] - 3}", K, 2, f"{p}-a") for e in pick]
        mi = (P(f"M680,71 V84 H{bx[miss]} V{gb - hs[miss] - 3}", PUR, 2, f"{p}-m", dash="5 4") + cross(bx[miss], 103, 7.5, .9 if k == 0 else d - .15)) if miss is not None else ""
        if k == 0:  # the first pass shows the choice step by step
            b += G(ar[0], "fade", .3) + G(mi, "fade", .6) + t(762, 77, "Miss", 14, 700, HOT, cls="fade", d=.9) + G(ar[1], "fade", 1.1)
        else:
            b += mi + ar[0] + ar[1]
        t1 = toks[k + 1][0] - .2 if k < 4 else None
        q += dur(b, d - .2, t1) if k else G(b, "out quick", t1)
    q += R(545, 47, 13, 13, HBC, K, 0, 1.6) + t(563, 58, "HB", 14, anchor="start")
    q += P(f"M{gx - 8},{gb} H{gx + 222}", K, 2) + "".join(t(bx[e], gb + 17, f"E{e}", 14) for e in order) + box(600, 45, 120, 26, "Top-2 Router", "#fff", size=15)
    q += shp(poly(EX, 3, .02, 293, .98), "#fff", "none", 0, .68)
    for k, (d, sc, pick, miss) in enumerate(toks):
        t1 = toks[k + 1][0] if k < 4 else 9
        q += "".join(dur(hb(e, None, ACT, 4), (.35, 1.15)[j] if k == 0 else d - .15, t1 - .12) for j, e in enumerate(pick))
        if miss is not None:  # the missed expert is only in EXT, and draft does not go there
            q += dur(ext(miss, None, PUR, 3) + P(f"M{exp_[miss][0]:.1f},{exp_[miss][1] - 17:.1f} V{ly} H403", K, 2.2, f"{p}-a", dash="5 4") + cross(424, ly, 10, .9 if k == 0 else d - .15, HOT, 4), .65 if k == 0 else d - .2, t1 - .12)
        lit += drop(d, t1 - .05)
        lit += beam(d)
    top += q + key("MSB Only", "#1f6fa8", 1.5, None)
    tx = [372 + 25 * k for k in range(5)]
    for k, (d, *_) in enumerate(toks):
        top += C(tx[k], 24, 9.5, B3, K, 2, "pop", d + .35)

    top += dur(t(546, 374, '<tspan font-weight="700">MSB (TP):</tspan> Each PE Gets Its Own Slice', 13.5, anchor="start"), 1.5)

    inset = lambda s_: f'<g style="transform-box:view-box;transform-origin:0 0" transform="translate(50 24) scale(.875)">{s_}</g>'  # same text size and margins as the other scenes
    sD = inset(low + lit + high + top)

    # ---- verify: all tokens at once; every expert they route to is needed in full precision
    lit, top = "", phase(1) + "".join(C(x, 24, 9.5, B3, K, 2) for x in tx)
    top += G(R(tx[0] - 16, 8, 132, 32, "none", PUR, 16, 2.8), "pop", .3)
    q, d = t(662, 27, "Original Routing", 17, 700, cls=None), .8
    q += G(R(574, 40, 12, 12, HBC, K, 0, 1.6) + t(592, 51, "From HB", 14, anchor="start") + R(672, 40, 12, 12, "#c9aee6", K, 0, 1.6) + t(690, 51, "From EXT", 14, anchor="start"))
    for k, (e, hit, ta, tb) in enumerate(ver):
        y, d2 = 64 + 27 * k, round(d + ta, 2)
        t1 = round(d2 + tb, 2)  # MSB drop at d, stream at d2, PEs cleared at t1
        q += G(t(560, y + 15, f"E{e}", 15, 700) + R(580, y, 100, 20, "#fff", K, 0, 1.8) + R(680, y, 100, 20, "#fff", K, 0, 1.8))
        bar = lambda x, w, f, b, dt: R(x, y, w, 20, f, K, 0, 1.8, "growx lin", round(b, 2), extra=f"--t:{dt}s")
        q += bar(580, 100, HBC, d, .35) + bar(680, 100, "#c9aee6", d2, tb - .2) if hit else bar(580, 200, "#c9aee6", d2, tb - .2)
        if e == 6:  # hot but not cached: it replaces the cold E2 in HB
            TW = d2
            top += G(hb(2), "out quick", d2 + .1) + dur(hb(2, G5, G3, 2, MUTED), d2 + .1, round(d2 + 1.45, 2)) + G(hb(6, None, ACT, 4), "pop", round(d2 + 1.55, 2))
            q += t(680, y + 15, "Hot: MSB Also Written to HB", 13, 700, cls="fade", d=round(d2 + .35, 2))
        if hit:  # 1. every bank feeds its own PE at the same moment
            lit += beam(d) + drop(d, t1)
            q += dur(hb(e, None, ACT, 4), d - .1, d2 - .05) + par(d, d2, 0)
        q += dur(ext(e, "#c9aee6", ACT, 3), d2, t1 - .1) + par(d2, t1 if e != 6 else None, 1, "LSB" if hit else "8 Bits")
        tm = .85 if k == 0 else .6 if hit else .62 if e != 6 else 1.2  # 2. one chunk train passes the PE columns one after another
        for c in range(4):
            b = round(d2 + tm * (.3 + .2 * (3 - c)), 2)
            f = G(("" if hit else grid(LG, "msb", "#c9aee6", ACT, 2.2, (c,))) + grid(LG, "lsb", "#c9aee6", ACT, 2.2, (c,)), "fade quick", b)
            lit += G(f, "out quick", t1) if e != 6 else f
            if e == 6:  # this column computes E6 while its MSB slice is written up into the banks
                lit += lin(ride(grid(HB, "msb", HBC, ACT, 2.2, (c,)), 0, GAP, round(b + .25, 2), .5), "flash lin", round(b + .25, 2), .65)
        for j in range(2 if hit else 4 if e != 6 else 7):
            b = round(d2 + j * .13, 2)
            q += lin(lin(shp(poly(LG, 14, .44, 44, .56), "#c9aee6", K, 1.8), "move lin", b, tm, f"--dx:{EX[0] - LG[0]}px;--dy:0px"), "flash lin", b, tm)
        TM = TM if k > 2 else round(t1 + .12, 2)  # when the misses start
        d = round(t1 + .12, 2)
    TL = round(d - .1, 2)
    top += q + key("MSB + LSB = Full INT8", K, .8, TM) + key("Miss: All 8 Bits from EXT", K, TM, TW) + key("Compute E6 and Write Its MSB to HB", K, TW, TL, 17) + key("Full INT8: Lossless", HOT, TL, None)
    for k in range(5):
        ok, b = k < 3, TL + .1 * k
        top += C(tx[k], 24, 9.5, "#b9f3cf" if ok else F2, K if ok else G3, 2, "fade", round(b, 2))
        top += G(P(f"M{tx[k] - 4.5},23 l3.5,4 l6,-8", "#00a848", 2.6), "pop", round(b, 2)) if ok else cross(tx[k], 24, 4.5, round(b, 2), HOT, 2.4)

    sV = inset(low + lit + high + top)

    # ---- 4. results (Fig. 1 right, curves traced from the figure) ---------
    xs = [1512, 1560, 1600, 1640, 1662, 1700, 1740, 1780, 1816, 1860, 1925, 1990, 2050, 2120, 2200, 2300, 2420]
    crv = dict(
        ar=[366, 375, 393, 411, 421, 434, 446, 455, 462, 471, 485, 497, 505, 512, 518, 523, 527],
        sd=[485, 474, 460, 438, 422, 391, 352, 313, 281, 253, 224, 209, 203, 207, 225, 268, 335],
        sdx=[649, 644, 627, 605, 593, 573, 553, 534, 519, 500, 477, 459, 450, 449, 458, 479, 512],
        uni=[351, 361, 378, 397, 406, 373, 335, 297, 265, 238, 210, 195, 190, 194, 210, 253, 319])
    X = lambda v: 66 + (v - 1470) * .44
    Y = lambda v: 46 + (v - 143) * .5
    path = {k: spline([(X(x), Y(y)) for x, y in zip(xs, v)]) for k, v in crv.items()}
    s7 = t(290, 30, "On-Premises MoE Acceleration", 17.5, 700)
    for n in range(1, 7):
        y = Y(618 - 85 * (n - 1))
        s7 += P(f"M66,{y} H514", G4, 1.2) + t(58, y + 5, f"{n}×", 14.5, anchor="end")
    s7 += R(66, 46, 448, 280, "none", K, 0, 2) + rot(22, 186, "Speedup", 16)
    for b, x in ((1, 1535), (4, 1662), (8, 1816), (16, 2123), (24, 2430)):
        s7 += P(f"M{X(x):.1f},326 v-8", K, 2) + t(round(X(x), 1), 345, str(b), 14.5)
    s7 += t(290, 366, "Batch Size", 16)
    s7 += P(f"M{X(1512):.1f},{Y(618)} H{X(2420):.1f}", MUTED, 2.8, dash="5 4", cls="fade", d=.3) + t(502, Y(618) + 19, "xPU, AR", 14.5, fill=MUTED, anchor="end", cls="fade", d=.3)
    s7 += P(path["sdx"], B1, 2.8, dash="5 4", cls="fade", d=1.0) + t(430, 190, "xPU, SD", 14.5, fill="#4a86d8", anchor="start", cls="fade", d=1.0)
    s7 += draw(path["ar"], MUTED, 2.0, 1.2, 3.4) + t(502, 256, "HB, Expert Cache", 14.5, 700, MUTED, "end", cls="fade", d=2.8)
    s7 += draw(path["sd"], B1, 3.4, 1.2, 3.4) + t(342, 98, "HB, Elastic-SD", 14.5, 700, "#4a86d8", cls="fade", d=4.4)
    s7 += draw(path["uni"], HOT, 5.2, 1.6, 4) + t(342, 63, "ELMoE-3D", 15.5, 700, HOT, cls="fade", d=6.4)
    for i, (big, l1, l2, c) in enumerate((("6.6×", "Average Speedup", "vs. xPU", HOT), ("4.4×", "Energy Efficiency", "vs. xPU", K), ("2.2×", "Average Speedup", "vs. Best Prior", K))):
        y = 46 + 97 * i
        s7 += G(R(540, y, 244, 86, "#fff", K, 6, 2) + R(541, y + 1, 94, 84, F2, "none", 5) + t(588, y + 54, big, 30, 700, c)
                + t(646, y + 39, l1, 15.5, 700, anchor="start") + t(646, y + 60, l2, 14.5, anchor="start"), "pop", 6.8 + .4 * i)
    s7 += t(662, 350, "Batch 1–16, 4 Models, 8 GB HB", 14, it=True, cls="fade", d=7.6)

    return svg(p, "ELMoE-3D: elastic self-speculative decoding on hybrid-bonded 3D memory", [
        scene("Problem", "Speculative decoding verifies many tokens at once. In MoE this <b>loads most experts</b>, so SD is slower than AR at small batches.", s1, 8000, .75),
        scene("Motivation", "Using only <b>hot experts</b> and their <b>upper bits</b> gives a draft model that fits in HB memory and still agrees with the original model.", s2, 8000),
        scene("Elastic\u2011SD (Draft)", "Elastic-SD drafts with the <b>MSB slices of hot experts</b> in HB memory. A missed expert is replaced by the next best one in HB.", sD, 5800),
        scene("Elastic\u2011SD (Verify)", "All tokens are verified at once, with the missing bits read from external memory, so <b>the output is lossless</b>.", sV, 10400),
        scene("Results", "The cache helps at small batches and Elastic-SD at larger ones. Curves are from the paper’s overview figure.", s7, 8000, .7),
    ], 400)


# ---------------------------------------------------------------------------
def slicemoe():
    """SliceMoE in the author's slide style. Coordinates follow the original slides (1500 px wide) and are scaled per panel."""
    p = "sm"
    CA, CA1, CA2, CA3, CA4 = "#57aadd", "#79bce3", "#9acceb", "#ddeef8", "#eff7fc"
    HIT, MISS, MISSF, SEL, OFF, HOT = "#02df63", "#c90035", "#d94d72", "#9a13a9", "#a62861", "#ff0000"
    B1, B2, B3, YEL, F2 = "#82ade8", "#a8c6ee", "#d2e1f7", "#fec400", "#f2f2f2"
    MONO = "Consolas,'DejaVu Sans Mono',Menlo,monospace"
    FIRE, ICE = ("{{ base_path }}/images/research/slicemoe/" + f for f in ("fire.png", "ice.png"))

    def t(x, y, s, size=32, w=400, fill=K, anchor="middle", it=False, cls=None, d=None, font=None, bg=None, bw=0):
        s = re.sub(r"_\{(.+?)\}", r'<tspan dy="6" font-size="%d">\1</tspan><tspan dy="-6">&#8203;</tspan>' % (size * .65), s)
        s = re.sub(r"\^\{(.+?)\}", r'<tspan dy="-%.1f" font-size="%d">\1</tspan><tspan dy="%.1f">&#8203;</tspan>' % (size * .34, size * .62, size * .34), s)
        o = (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}"'
             + (' font-style="italic"' if it else "") + (f' font-family="{font}"' if font else "") + f">{s}</text>")
        if bg:
            x0 = {"middle": x - bw / 2, "start": x - 6, "end": x - bw + 6}[anchor]
            o = f'<rect x="{x0}" y="{y - size * .86}" width="{bw}" height="{size * 1.14}" fill="{bg}"/>' + o
        return G(o, cls, d) if cls else o

    def during(s, on, off=None):
        s = G(s, "fade quick", on)
        return G(s, "out quick", off) if off is not None else s

    def at(s, x, y, k):
        return f'<g style="transform-box:view-box;transform-origin:0 0" transform="translate({x} {y}) scale({k})">{s}</g>'

    def rot(s, x, y):
        return f'<g style="transform-box:view-box;transform-origin:0 0" transform="rotate(-90 {x} {y})">{s}</g>'

    def dome(cx, cy, r, up, fill="#fff", st=K, sw=3, dash=None, gap=1.5):
        y = cy - gap if up else cy + gap
        da = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<path d="M{cx - r},{y} A{r},{r} 0 0 {1 if up else 0} {cx + r},{y} Z" fill="{fill}" stroke="{st}" stroke-width="{sw}" stroke-linejoin="round"{da}/>'

    def draw(dd, col, d, tm=.6, sw=3, mk=None, dash=None):
        s = f'<path d="{dd}" pathLength="1" fill="none" stroke="{col}" stroke-width="{sw}" class="draw" style="--d:{d}s;--t:{tm}s"/>'
        return s + (f'<path d="{dd}" fill="none" stroke="none" stroke-width="{sw}" marker-end="url(#{p}-{mk})" class="fade quick" style="--d:{d + tm:.2f}s"/>' if mk else "")

    img = lambda h, x, y, w: f'<image href="{h}" x="{x}" y="{y}" width="{w}" height="{w}"/>'
    fatarrow = lambda x, y: P(f"M{x},{y} H{x + 36}", K, 8) + f'<path d="M{x + 30},{y - 13} L{x + 54},{y} L{x + 30},{y + 13} Z" fill="{K}"/>'

    # ---- 1. On-premises environment, decode execution, energy breakdown --------
    X = lambda y: 180 * (y - 70) / 360
    trap = lambda y0, y1, f: f'<path d="M{312 - X(y0)},{y0} H{312 + X(y0)} L{312 + X(y1)},{y1} H{312 - X(y1)} Z" fill="{f}" stroke="{MUTED}" stroke-width="3"/>'
    s = t(315, 45, "On-Premises Env.", 36, 700) + trap(70, 213, "#e6effa") + trap(221, 320, B3) + trap(328, 430, B2)

    def dbl(cy, w, h):
        return (f'<path d="M312,{cy - h} L{312 + w},{cy - h + 14} H{312 + w * .55} V{cy + h - 14} H{312 + w} L312,{cy + h} L{312 - w},{cy + h - 14} H{312 - w * .55} V{cy - h + 14} H{312 - w} Z" '
                f'fill="#fff" stroke="{MUTED}" stroke-width="3"/>')
    s += dbl(217, 44, 28) + dbl(326, 20, 28)
    s += t(312, 172, "XPU", 29) + t(312, 285, "DRAM(8GB)", 28) + t(312, 398, "Flash(256GB)", 28)
    for y, a1, a2, b, e in [(212, "▲", "▼", "16GB/s", "~2pJ/bit"), (320, "▼", "▲", "1.75GB/s", "103pJ/bit")]:
        s += G(t(106, y, a1 + " BW", 30, 400, HOT) + t(106, y + 37, b, 25, 400, HOT) + t(512, y, a2 + " R/W E", 30, 400, HOT) + t(512, y + 37, e, 25, 400, HOT), "fade", .2 if y < 300 else .6)
    ex = lambda cx, cy, f: C(cx, cy, 12, f, K, 3)
    s += lin(ex(312, 200, B2), "move lin", .5, .7, "--dy:52px") + lin(ex(312, 305, B1), "move lin", .9, 2.2, "--dy:58px")
    s1 = at(s, -30, 32, .68)

    def table(x, y, rows, title_):
        o = t(x + 400, y, title_, 35, 700)
        for i, (n, _) in enumerate(rows):
            o += R(x, y + 29 + 51 * i, 130, 50, F2, "none", 0) + t(x + 65, y + 65 + 51 * i, n, 33, 700)
        for i, (_, bl) in enumerate(rows):
            for (a0, a1, l, f, d) in bl:
                b = R(x + a0, y + 28 + 51 * i, a1 - a0, 51, f, K, 0, 3) + t(x + (a0 + a1) / 2, y + 64 + 51 * i, l, 31)
                o += G(b, "growx", d) if d is not None else b
        for i in range(4):
            o += P(f"M{x - 2},{y + 28 + 51 * i} h772", K, 3)
        return o
    r = table(0, 30, [("XPU", [(206, 286, "attn", "#fff", None), (286, 321, "g", "#fff", None), (440, 487, "ffn", B2, 1.4), (720, 767, "ffn", B1, 3.6)]),
                      ("DRAM", [(147, 265, "attn", "#fff", None), (321, 440, "Hit E_{#}", B2, .6), (587, 720, "Miss E_{#}", B1, 2.9)]),
                      ("Flash", [(321, 587, "Miss E_{#}", B1, 1.0)])], "Decode Execution")
    r += G(P("M497,82 H712", HOT, 4, f"{p}-r") + t(603, 93, "Stall", 31, 700, HOT, bg="#fff", bw=92), "fade", 3.8)
    ox, oy = 60, -240
    x0, x1, yb, y6, yt = ox + 198, ox + 670, oy + 863, oy + 843, oy + 628
    r += t(ox + 434, oy + 570, "MoE Energy Breakdown", 35, 700) + R(ox + 163, oy + 593, 537, 271, "#fff", K, 0, 3)
    r += R(x0, y6, x1 - x0, 20, B3, K, 0, 3) + P(f"M{ox + 163},{yt} H{x1}", G4, 3, dash="3 7")
    r += G(f'<path d="M{x0},{y6} L{x1},{yt} V{y6} Z" fill="{B1}" stroke="{K}" stroke-width="3" stroke-linejoin="round"/>', "growx", 4.2)
    for i, (f, l) in enumerate([(B1, "Flash &gt; DRAM"), (B3, "DRAM &gt; XPU")]):
        r += R(ox + 203, oy + 615 + 38 * i, 26, 26, f, K, 0, 3) + t(ox + 250, oy + 638 + 38 * i, l, 29, 400, K, "start")
    for v, l in ((yt, "115"), (oy + 763, "50"), (y6, "6")):
        r += P(f"M{ox + 163},{v} h18", K, 3) + t(ox + 156, v + 9, l, 26, 400, K, "end")
    for k, l in enumerate(("0", "50", "100")):
        xx = x0 + (x1 - x0) * k / 2
        r += P(f"M{xx},{yb} v10", K, 3) + t(xx, yb + 35, l, 25)
    r += t(ox + 434, yb + 68, "Miss-Rate (%)", 31) + rot(t(ox + 92, oy + 730, "Energy [J]", 31), ox + 92, oy + 730)
    r += G("".join(f'<text x="{ox + 644}" y="{oy + y}" font-size="33" text-anchor="end" fill="{HOT}" stroke="#fff" stroke-width="6" paint-order="stroke" font-weight="700">{w}</text>' for y, w in ((765, "Significant"), (811, "Miss Penalty"))), "pop", 4.9)
    s1 += at(r, 386, 8, .51)

    # ---- 2. DBSC: both caches side by side --------------------------------------
    LS = "#cfe6f6"
    hs, base, bw, gap = [104, 76, 44, 36, 14, 8], 264, 40, 10
    dm = lambda cx, cy, r, up, f: dome(cx, cy, r, up, f, K, 1.8, gap=1)

    def col(x, name, t0, sliced):
        bx = [x + 36 + (bw + gap) * k for k in range(6)]
        s = t(x + 183, 46, name, 16, 700)
        s += R(x + 22, 54, 322, 52, "#fff", CA, 9, 2) + R(x + 23, 60, 320, 40, CA4, "none", 0)
        s += t(x + 34, 77, "DRAM", 14, 700, K, "start") + t(x + 34, 94, f"# Exp = {5 if sliced else 3}", 14, 700 if sliced else 400, CA, "start", True)
        cached = [(0, 1, 0), (1, 1, 1), (2, 1, 0), (3, 1, 0), (4, 1, 0)] if sliced else [(1, 1, 1), (3, 1, 1), (4, 1, 1)]
        glyph = lambda cx, cy, r, m, l: (dm(cx, cy, r, True, CA1) if m else "") + (dm(cx, cy, r, False, LS) if l else "")
        for k in range(6):
            s += R(bx[k], base - hs[k], bw, hs[k], "#fff", "none", 0)
        for j, (e, m, l) in enumerate(cached):
            cx = x + (140 + 44 * j if sliced else 160 + 60 * j)
            s += glyph(cx, 80, 14, m, l)
            tx, ty, h = bx[e] + bw / 2, base - hs[e] - 16, hs[e]
            s += G(G(glyph(tx, ty, 11.5, m, l), "move", t0 + .1 * j, f"--dx:{cx - tx:.0f}px;--dy:{80 - ty}px"), "fade quick", t0 + .1 * j)
            if sliced:
                s += R(bx[e] + 5, base - h + 5, 13, h - 5, CA2, "none", 0, cls="grow", d=t0 + .7)
                if l:
                    s += R(bx[e] + 22, base - h + 5, 13, h - 5, CA3, "none", 0, cls="grow", d=t0 + .7)
            else:
                s += R(bx[e] + 5, base - h + 5, bw - 10, h - 5, CA2, "none", 0, cls="grow", d=t0 + .7)
        tm = t0 + 1.9
        for n, e in enumerate([0] if sliced else [0, 2]):
            h = hs[e]
            s += R(bx[e] + (22 if sliced else 5), base - h + 5, 13 if sliced else bw - 10, h - 5, MISSF, "none", 0, cls="grow", d=tm + .7 + .35 * n)
        for k in range(6):
            s += R(bx[k], base - hs[k], bw, hs[k], "none", K, 0, 1.8)
            if k < 3:
                s += R(bx[k], base - hs[k], bw, hs[k], "none", HOT if sliced and k == 0 else SEL, 0, 2.2, "fade", t0 + 1.1)
        s += P(f"M{x + 26},{base} H{x + 342}", K, 2)
        if sliced:
            s += G(rot(t(bx[0] - 6, base - 52, "Single-Head", 14, 400, HOT), bx[0] - 6, base - 52), "fade", t0 + 1.1)
        # what the token needs: one dot per slice (or per expert)
        dots = [(0, 11, HIT), (0, 29, MISS), (1, 11, HIT), (2, 11, HIT)] if sliced else [(0, 20, MISS), (1, 20, HIT), (2, 20, MISS)]
        xa, xb = bx[0] - 3, bx[2] + bw + 3
        s += G(P(f"M{xa},{base + 4} q1,14 12,14 H{xb - 12} q11,0 12,-14", SEL, 1.8) + "".join(C(bx[k] + dx, base + 10, 3.6, c, "none", 0) for k, dx, c in dots)
               + t((xa + xb) / 2, base + 32, "Required Experts", 13.5), "fade", t0 + 1.1)
        # misses come from Flash
        fx, fy = x + 318, 132
        s += G(R(fx - 27, fy - 13, 54, 26, "#fff", K, 0, 2) + t(fx, fy + 5, "Flash", 15), "fade", tm - .3)
        s += G(t(fx - 8, 163, "Lightweight" if sliced else "Offloading", 14, 700 if sliced else 400, OFF, it=sliced) + (t(fx - 8, 179, "Offloading", 14, 700, OFF, it=True) if sliced else ""), "fade", tm + .2)
        for n, e in enumerate([0] if sliced else [0, 2]):
            tx, ty = bx[e] + bw / 2, base - hs[e] - 16
            g = dm(tx, ty, 11.5, False, MISSF) if sliced else dm(tx, ty, 11.5, True, MISSF) + dm(tx, ty, 11.5, False, MISSF)
            s += G(G(g, "move", tm + .35 * n, f"--dx:{fx - 34 - tx:.0f}px;--dy:{fy - ty}px"), "fade quick", tm + .35 * n)
        s += G(R(x + 22, 303, 322, 40, "#fff", CA if sliced else K, 8, 2) + t(x + 33, 331, "25%" if sliced else "66.7%", 23, 700, K, "start")
               + t(x + (88 if sliced else 112), 320, "Miss Rate", 13.5, 700, K, "start") + t(x + (88 if sliced else 112), 336, "1 of 4 slices" if sliced else "2 of 3 experts", 12, 400, K, "start")
               + t(x + 334, 320, "Miss Penalty", 12.5, 400, K, "end") + t(x + 334, 337, "1× LSB Slice" if sliced else "2× Full", 15, 700, OFF, "end"), "pop", tm + 1.3)
        return s
    s2 = t(400, 21, "Same DRAM, Same Token, Same Gating Scores", 17.5, 700) + P("M400,36 V343", G4, 1.5)
    s2 += col(16, "Conventional High-bit Caching", .2, False) + col(418, "Dynamic Bit-Sliced Caching", 4.0, True)
    lg = ""
    lg += R(118, 349, 478, 20, F2, "none", 0) + dome(134, 363, 8, True, CA1, K, 1.6) + t(147, 364, "MSB Slice", 13.5, 400, K, "start") + dome(227, 355, 8, False, LS, K, 1.6) + t(240, 364, "LSB Slice", 13.5, 400, K, "start")
    for x, f, l in ((340, CA, "Cached"), (414, HIT, "Hit"), (462, MISS, "Miss"), (520, SEL, "Required")):
        lg += C(x, 359, 6, f, "none", 0) + t(x + 10, 364, l, 13.5, 400, K, "start")
    s2 += f'<g transform="translate(43 0)">{lg}</g>'

    # ---- 3. AMAT ------------------------------------------------------------
    z, st = 360, 17.5
    Y = lambda v: z - st * v
    s = R(149, 349, 980, 24, "#ccf9e0", "none", 0)
    s += t(373, 55, "Symmetric", 37, 700) + t(373, 98, "Vanilla Truncation", 37, 700) + t(373, 140, "Severe Accuracy Loss", 29) + fatarrow(570, 64)
    s += t(991, 55, "Proposed Calibration-Free", 37, 700) + t(991, 98, "Asymmetric Matryoshka Quant (AMAT)", 37, 700) + t(991, 140, "Accurate High-bit &amp; Compatible Low-bit", 29)

    def ladder(x, w, hi, lo, grad, lines=None):
        o = f'<rect x="{x}" y="{Y(hi)}" width="{w}" height="{Y(lo) - Y(hi)}" fill="url(#{p}-{grad})" stroke="{MUTED}" stroke-width="3"/>'
        return o + "".join(P(f"M{x},{Y(v)} h{w}", MUTED if grad != "gl" else G3, 2.5) for v in (lines or range(lo, hi + 1)))
    s += t(311, 205, "Symmetric", 28, font=MONO) + ladder(241, 130, 7, -8, "gb") + P(f"M241,{z} h130", HIT, 4)
    for v, l in ((7, "0111"), (0, "0000"), (-8, "1000")):
        s += P(f"M232,{Y(v)} h9", K, 3) + t(226, Y(v) + 9, l, 28, 400, K, "end", font=MONO)
    s += t(228, 330, "Global Zero", 27, 700, K, "end")
    s += f'<rect x="411" y="{Y(4)}" width="130" height="{12 * st}" fill="url(#{p}-gb)" stroke="{MUTED}" stroke-width="3"/>'
    for v, l in ((4, "01"), (0, "00"), (-4, "11"), (-8, "10")):
        s += P(f"M411,{Y(v)} h130", HOT, 3) + P(f"M541,{Y(v)} h10", K, 3) + t(558, Y(v) + 9, l, 28, 400, K, "start", font=MONO)
    dots = [(42, 7), (61, 3), (102, 6), (20, 2), (112, 5), (12, -1), (80, 1), (72, -2), (122, -3), (32, -5), (52, -7), (92, -3)]
    for dx, v in dots:
        lo = v // 4 * 4
        s += C(241 + dx, Y(v), 6.5, "#fff", K, 3)
        if v != lo:
            s += G(f'<circle cx="{411 + dx}" cy="{Y(v)}" r="6.5" fill="#fff" stroke="{HOT}" stroke-width="2.5" stroke-dasharray="3 2.5"/>' + P(f"M{411 + dx},{Y(v) + 8} V{Y(lo) - 8}", HOT, 2.5, f"{p}-r" if v - lo > 1 else None), "fade", 1.3)
        s += G(G(C(411 + dx, Y(lo), 6.5, "#fff", K, 3), "move", .9, f"--dy:{Y(v) - Y(lo)}px"), "fade", .2)
    s += t(476, 403, "Clipping", 30, 700, HOT, bg="#ffffffdd", bw=130, cls="pop", d=1.9)
    # asymmetric side: zero point 0110 -> 01
    ta = 2.8
    s += t(813, 182, "Asymmetric", 27, font=MONO) + ladder(748, 130, 9, -6, "gg") + P(f"M748,{z} h130", HIT, 4)
    for v, l in ((9, "1111"), (0, "0110"), (-6, "0000")):
        s += P(f"M739,{Y(v)} h9", K, 3) + t(733, Y(v) + 9, l, 28, 400, K, "end", font=MONO)
    s += G(f'<rect x="923" y="{Y(9)}" width="130" height="{15 * st}" fill="url(#{p}-gl)" stroke="{G3}" stroke-width="3"/>', "fade", ta)
    lv = ""
    for v, l in ((8, "11"), (4, "10"), (0, "01"), (-4, "00")):
        lv += P(f"M923,{Y(v)} h130", HIT if v == 0 else CA, 4 if v == 0 else 3) + P(f"M1053,{Y(v)} h12", K, 3) + t(1074, Y(v) + 9, l, 28, 700 if v == 0 else 400, "#00a848" if v == 0 else K, "start", font=MONO)
    s += G(G(lv, "move", ta + .9, f"--dy:{2 * st}px"), "fade", ta)
    for dx, v in [(42, 9), (61, 5), (102, 7), (20, 3), (112, 6), (12, -1), (80, 1), (72, -2), (122, -5), (32, -4), (52, -3)]:
        lo = 4 * ((v + 6) // 4 - 1)
        s += C(748 + dx, Y(v), 6.5, "#fff", K, 3)
        if v != lo:
            sg = 1 if v > lo else -1
            s += G(f'<circle cx="{923 + dx}" cy="{Y(v)}" r="6.5" fill="#fff" stroke="{CA}" stroke-width="2.5" stroke-dasharray="3 2.5"/>' + (P(f"M{923 + dx},{Y(v) + 8 * sg} V{Y(lo) - 8 * sg}", CA, 2.5) if abs(v - lo) > 1 else ""), "fade", ta + 2.5)
        s += G(G(C(923 + dx, Y(lo), 6.5, "#fff", K, 3), "move", ta + 2.2, f"--dy:{Y(v) - Y(lo)}px"), "fade", ta)
    s += G(f'<path d="M985,503 V488 H977 L988,470 L999,488 H991 V503 Z" fill="{CA}"/>' + P("M923,505 h314", SEL, 3) + t(1080, 535, "Zero Point Truncation", 30, 700, SEL), "fade", ta + .4)
    s += G(t(1246, 405, "ZP=01", 28, 700, "#00a848", "end", font=MONO) + R(1245, 380, 36, 34, "none", SEL, 0, 3) + t(1247, 405, "10", 28, 400, MUTED, "start", font=MONO), "fade", ta + .4)
    s += t(1208, 262, "Better Adaptation", 30, 700, CA, it=True, bg=CA4, bw=270, cls="pop", d=ta + 3.2)
    s3 = at(s, -16, -2, .555)
    s3 += P("M26,303 H774", K, 1.5) + t(34, 330, "PPL, 3-bit slice", 14, 700, K, "start") + t(34, 348, "of a 6-bit expert", 12.5, 400, K, "start")
    for i, (v, l, c) in enumerate([("3.7 × 10^{10}", "Vanilla Truncation", HOT), ("7.56", "AMAT", CA), ("7.29", "Separate 3-bit Copy", K), ("7.01", "6-bit Expert", K)]):
        s3 += t(264 + 154 * i, 332, v.replace("^{10}", '<tspan dy="-7" font-size="13">10</tspan>'), 21, 700, c, cls="pop", d=6.6 + .25 * i) + t(264 + 154 * i, 352, l, 13, 400, K, cls="fade", d=6.6 + .25 * i)

    # ---- 4. PCW: cache state at the end of prefill, side by side --------------------
    s4 = t(400, 21, "Fill the Cache for Decode while Prefill is Still Running", 17.5, 700)
    s4 += P("M400,36 V210", G4, 1.5) + P("M26,220 H774", K, 1.5)
    names = ["1^{st}", "2^{nd}", "3^{rd}", "…", "24^{th}", "25^{th}", "26^{th}"]
    lc = [(MISS, "#fae6eb"), ("#ff5a28", "#ffeeea"), (YEL, "#fff9e6"), None, ("#70ad47", "#eef5e8"), ("#0070c0", "#e6f1f9"), ("#a0507c", "#f6eaf0")]
    hot = {0: [(0, 1), (1, 0), (3, 0)], 1: [(0, 0), (2, 1)], 2: [(1, 0), (2, 0)], 4: [(0, 1)], 5: [(1, 0), (2, 0)], 6: [(0, 0), (2, 1)]}  # 16 slices on both sides

    def layers(x, warm, t0):
        s = t(x + 177, 46, "Predictive Cache Warmup" if warm else "Without Warmup", 16, 700)
        s += R(x, 54, 354, 118, "#fff", CA if warm else K, 9 if warm else 0, 2) + t(x + 9, 165, "DRAM", 14, 400, K, "start")
        s += t(x + 345, 165, "Hot slices of every layer stay" if warm else "Only the last layers stay", 13.5, 700 if warm else 400, CA if warm else MUTED, "end", True)
        step = .28
        for j, n in enumerate(names):
            cx = x + 33 + 48 * j
            if n == "…":
                s += t(cx, 112, "…", 20)
                continue
            on = t0 + step * j
            s += R(cx - 21, 74, 42, 68, lc[j][1], lc[j][0], 8, 1.8) + t(cx, 70, n, 13, it=True)
            pos = lambda q: (cx - 9.5 + 19 * (q % 2), 93 + 29 * (q // 2))
            cells = "".join(C(*pos(q), 8, "#fff", K, 1.8) for q in range(4))
            if not warm and j >= 5:
                s += G(cells, "pop", on)
            else:
                s += G(G(cells, "pop", on), "out quick", on + step * 2 + .1)
            if warm:
                s += "".join(f'<circle cx="{pos(q)[0]}" cy="{pos(q)[1]}" r="8" fill="none" stroke="{G3}" stroke-width="1.5" stroke-dasharray="2 2.4" class="fade quick" style="--d:{on + step * 2 + .1:.2f}s"/>' for q in range(4) if q not in [h[0] for h in hot[j]])
                s += G("".join(dm(*pos(q), 8, True, CA1) + (dm(*pos(q), 8, False, LS) if b else "") for q, b in hot[j]) + img(FIRE, cx + 9, 61, 17), "pop", on + step * 2)
            s += G(G(R(cx - 21, 74, 42, 68, "none", HIT, 8, 3.4), "fade quick", on), "out quick", on + step)
        td = t0 + step * 7 + .6
        s += t(x + 9, 199, "Decode", 14, 700, "#e0a800", "start", cls="fade", d=td)
        for j, n in enumerate(("L1", "L2", "L3")):
            bx_ = x + 72 + 93 * j
            s += G(R(bx_, 182, 93, 25, "#fff", K, 0, 1.8) + ("" if warm else img(ICE, bx_ + 27, 186, 16)) + t(bx_ + 8, 200, n, 14, 400, K, "start")
                   + (C(bx_ + 42, 195, 5, HIT, "none", 0) + t(bx_ + 52, 200, "Hit", 14, 700, "#00a848", "start") if warm else t(bx_ + 47, 200, "Miss", 14, 700, MISS, "start")), "pop", td + .2 + .25 * j)
        return s
    s4 += layers(26, False, .2) + layers(420, True, 3.6)
    s4 += t(190, 241, "Hotness-Aware Caching", 15, 700)
    for i, (lab, m, l, sub, ic) in enumerate([("High Score", 1, 1, "MSB + LSB", FIRE), ("Frequent", 1, 0, "MSB Only", FIRE), ("Cold", 0, 0, "Evicted", ICE)]):
        cx = 78 + 112 * i
        g = R(cx - 50, 250, 100, 112, "#fff", [CA, CA, G3][i], 8, 2) + img(ic, cx - 45, 256, 16) + t(cx + 8, 270, lab, 13.5, 700)
        g += dome(cx, 309, 19, True, CA1 if m else "none", K if m else G3, 2, None if m else "3 3") + dome(cx, 309, 19, False, LS if l else "none", K if l else G3, 2, None if l else "3 3")
        s4 += G(g + t(cx, 352, sub, 13.5), "pop", 3.9 + .25 * i)
    s4 += P("M400,230 V364", G4, 1.5) + t(590, 241, "Cache Warmup Schemes", 15, 700)
    for x, f, l in ((506, MISSF, "Decode Energy"), (630, YEL, "Decode Latency")):
        s4 += R(x, 250, 11, 11, f, K, 0, 1.3) + t(x + 16, 260, l, 13, 400, K, "start")
    for i, (nm, e, l) in enumerate([("Empty", 2.31, 1.96), ("Last", 1.84, 1.59), ("Random", 1.87, 1.62), ("PCW (Hot)", 1.0, 1.0)]):
        y, us, d = 268 + 25 * i, i == 3, 6.6 + .12 * i
        s4 += t(492, y + 15, nm, 13.5, 700 if us else 400, CA if us else K, "end")
        s4 += R(500, y, round(82 * e, 1), 10, MISSF, K, 0, 1.4, "growx", d) + R(500, y + 10, round(82 * l, 1), 10, YEL, K, 0, 1.4, "growx", d)
        s4 += t(508 + 82 * e, y + 15, f"×{e:g} / ×{l:g}", 13, 700, CA if us else K, "start", cls="fade", d=d + .5)

    # ---- 5. Results -----------------------------------------------------------
    DJ = "'DejaVu Sans',Verdana,sans-serif"
    PX, PY = (lambda v: 66 + 34 * v), (lambda v: 318 - 22.5 * (v - 26))
    s5 = t(236, 30, "Deepseek-V2-Lite", 16, 700, font=DJ) + t(236, 52, "AMAT6/3 with 2.4GB Cache", 13.5, font=DJ)
    for v_ in range(26, 37, 2):
        s5 += P(f"M66,{PY(v_)} H406", G4, 1, dash="4 2") + P(f"M61,{PY(v_)} h5", K, 1.2) + t(57, PY(v_) + 4.5, str(v_), 12, font=DJ, anchor="end")
    for v_ in range(0, 11, 2):
        s5 += P(f"M{PX(v_)},70 V318", G4, 1, dash="4 2") + P(f"M{PX(v_)},318 v5", K, 1.2) + t(PX(v_), 336, str(v_), 12, font=DJ)
    s5 += t(236, 357, "High-Bit Normalized Miss-Rate (%)", 12.5, font=DJ) + rot(t(26, 194, "GSM8K 5-shot Accuracy", 12.5, font=DJ), 26, 194)
    cv = [("6b", SEL, [(2.5, 26), (4.3, 30.25), (6.6, 32.3), (7.7, 34.1), (9.5, 35.8), (10, 35.8)]), ("Trunc3b", CA, [(.65, 30), (.85, 30.4), (2.25, 31.1), (6.2, 32.45), (10, 32.35)]),
          ("3b", HIT, [(.17, 26), (.3, 28.15), (.85, 31.15), (2.3, 32.15), (3.8, 31.85), (6.2, 32.5), (10, 33.7)])]
    for i, (n_, c, pts) in enumerate(cv):
        dd = "M" + " L".join(f"{PX(x):.1f},{PY(y):.1f}" for x, y in pts)
        s5 += draw(dd, c, .2 + .4 * i, 1, 2) + "".join(C(round(PX(x), 1), round(PY(y), 1), 4, c, K, .8, "fade", .5 + .4 * i + .08 * k) for k, (x, y) in enumerate(pts) if y > 26 and x < 10)
    s5 += R(66, 70, 340, 248, "none", K, 0, 1.3)
    star = lambda sx, sy, r: f'<path d="M' + " L".join(f"{sx + (r if k % 2 == 0 else r * .42) * math.sin(math.pi * k / 5):.1f},{sy - (r if k % 2 == 0 else r * .42) * math.cos(math.pi * k / 5):.1f}" for k in range(10)) + f' Z" fill="#ffd700" stroke="{K}" stroke-width="1"/>'
    s5 += G(star(PX(4.9), PY(34.87), 11), "pop", 2.0)
    s5 += R(298, 222, 102, 90, "#fff", G4, 4, 1.2) + t(349, 237, "Quant Config", 11.5, font=DJ)
    for i, (n_, c, _) in enumerate(cv):
        s5 += P(f"M306,{250 + 17 * i} h22", c, 2) + C(317, 250 + 17 * i, 4, c, K, .8) + t(336, 254 + 17 * i, n_, 11.5, 400, K, "start", font=DJ)
    s5 += star(317, 301, 7) + t(336, 305, "Proposed", 11.5, 400, K, "start", font=DJ)
    for i, (ttl, sub, rows) in enumerate([("Energy Gain", "Decode Energy", [("DeepSeek-V2-Lite", 2.37), ("Qwen1.5-MoE-A2.7B", 2.85)]), ("Speed-up", "Decode Latency", [("DeepSeek-V2-Lite", 1.81), ("Qwen1.5-MoE-A2.7B", 1.64)])]):
        xo = 436 + 178 * i
        s5 += t(xo + 78, 30, ttl, 17, 700) + t(xo + 78, 50, sub, 13.5)
        s5 += R(xo, 62, 160, 238, "#fff", K, 0, 1.6)
        for j, (n_, gn) in enumerate(rows):
            x, d, H_ = xo + 14 + 74 * j, 2.6 + .8 * i + .3 * j, 180
            s5 += R(x, 300 - H_, 27, H_, G4, K, 0, 1.5) + R(x + 31, round(300 - H_ / gn, 1), 27, round(H_ / gn, 1), CA, K, 0, 1.5, "grow", d)
            s5 += G(P(f"M{x + 31},{300 - H_} h29", HOT, 1.5, dash="4 3") + P(f"M{x + 44.5},{300 - H_ + 2} V{300 - H_ / gn - 4:.1f}", HOT, 1.8, f"{p}-r"), "fade", d + .5)
            s5 += t(x + 29, 300 - H_ - 12, f"×{gn:g}", 20, 700, HOT, cls="pop", d=d + .6)
            s5 += t(x + 29, 317, n_.split("-")[0], 12)
    s5 += R(464, 334, 290, 24, F2, "none", 0) + R(474, 340, 12, 12, G4, K, 0, 1.3) + t(492, 351, "High-bit Cache-Prior", 13.5, 400, K, "start") + R(636, 340, 12, 12, CA, K, 0, 1.3) + t(654, 351, "SliceMoE", 13.5, 400, K, "start")

    grad = lambda n_, a_, b_: f'<linearGradient id="{p}-{n_}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{a_}"/><stop offset=".5" stop-color="{b_}"/><stop offset="1" stop-color="{a_}"/></linearGradient>'
    defs = "<defs>" + grad("gb", CA, "#fff") + grad("gg", "#b8b8b8", "#fff") + grad("gl", "#e0e0e0", "#fff")
    s1 = defs + "</defs>" + s1
    return svg(p, "SliceMoE: miss penalty, dynamic bit-sliced caching, asymmetric Matryoshka quantization, predictive cache warmup, results", [
        scene("Problem", "MoE models do not fit in DRAM, so most experts stay in Flash. <b>Every miss costs time and energy.</b>", s1, 7500, .9),
        scene("DBSC", "<b>Dynamic Bit-Sliced Caching.</b> Only high-score experts need all bits. The rest run on the MSB slice, so more experts fit.", s2, 10500, .85),
        scene("AMAT", "<b>Asymmetric Matryoshka Quantization.</b> The low-bit expert is the front part of the high-bit one: no second copy, no calibration.", s3, 10500, .9),
        scene("PCW", "<b>Predictive Cache Warmup.</b> Experts used often in prefill are likely to be used in early decode, so they are kept.", s4, 10500, .9),
        scene("Results", "Accuracy stays near the high-bit model with fewer misses. Gains are for the decode stage, at matched accuracy.", s5, 7500, .9),
    ], 372)


# ---------------------------------------------------------------------------
def sevedo():
    """SVDQuant baseline (Fig. 1), then one scene per path: HGQ (Fig. 3-5) and SVD-MP (Fig. 6-9); results from Fig. 2 and Table II."""
    p = "sv"
    RES, LR, RES_LT, LR_LT, LR_MID = BLUE, RED, BLUE_LT, RED_LT, "#f2a3a3"

    def during(inner, on, off=None):
        s = G(inner, "fade quick", on)
        return G(s, "out quick", off) if off is not None else s

    def smooth(pts):
        dd = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
        for i in range(len(pts) - 1):
            a0, b, c, e = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            dd += (f" C{b[0] + (c[0] - a0[0]) / 6:.1f},{b[1] + (c[1] - a0[1]) / 6:.1f} "
                   f"{c[0] - (e[0] - b[0]) / 6:.1f},{c[1] - (e[1] - b[1]) / 6:.1f} {c[0]:.1f},{c[1]:.1f}")
        return dd

    def tracks(on, opt):
        """Two parallel paths shared by every scene. on: 0/1/None = active path; opt: number of paths already optimized."""
        s = P("M14,33 H30 M30,20 V46 M30,20 H48 M30,46 H48 M752,20 H770 M752,46 H770 M770,20 V46 M770,33 H786", INK, 2)
        for i, (n, base, new, col, lt) in enumerate([("Residual path", "INT4, group quantization", "HGQ", RES, RES_LT),
                                                     ("Low-rank path", "FP16", "SVD-MP", LR, LR_LT)]):
            y = 9 + 26 * i
            act = on == i or on is None
            s += R(48, y, 704, 22, (col if on == i else lt) if act else G5, "none", 4)
            tc = "#fff" if on == i else (INK if act else MUTED)
            s += T(62, y + 16, n, 13, 800, tc, "start")
            s += T(400, y + 16, base if i >= opt else ("INT4 with integer shifts" if i == 0 else "mixed-precision INT"), 12, 400, tc)
            if i < opt:
                s += T(738, y + 16, new, 13, 800, tc, "end")
        return s

    def head(on, opt, s):
        return tracks(on, opt) + T(400, 86, s, 16, 800, K)

    def hbar(x, y, w, col, d, h=16):
        return R(x, y, round(w, 1), h, col, "none", 0, cls="growx", d=d)

    # ---- 1. SVDQuant baseline ----------------------------------------------
    s1 = head(None, 0, "Baseline: SVDQuant splits each layer into two paths")
    s1 += R(50, 112, 88, 88, G4, MUTED, 0, 1.4) + R(50, 164, 88, 9, LR, "none", 0) + T(94, 148, "W", 20, 800)
    s1 += T(94, 218, "outlier channel", 11, 700, LR)
    s1 += T(170, 164, "=", 22, 700)
    s1 += G(R(246, 112, 88, 88, RES_LT, RES, 0, 1.6) + T(290, 162, "R", 20, 800, BLUE_DK), "move", .5, "--dx:-196px")
    s1 += T(290, 218, "INT4, outliers removed", 12, 700, BLUE_DK, cls="fade", d=1.4)
    s1 += T(420, 164, "+", 22, 700, cls="fade", d=1.2)
    s1 += G(R(520, 112, 18, 88, LR_LT, LR, 0, 1.6) + R(520, 164, 18, 9, LR, "none", 0), "move", .5, "--dx:-470px")
    s1 += G(T(558, 162, "×", 18, 700), "fade", 1.2)
    s1 += G(R(580, 147, 88, 18, LR_LT, LR, 0, 1.6), "move", .5, "--dx:-530px;--dy:-35px")
    s1 += T(529, 108, "L1", 12, 800, LR, cls="fade", d=1.4) + T(624, 140, "L2", 12, 800, LR, cls="fade", d=1.4)
    s1 += T(600, 218, "FP16, rank 16, holds the outliers", 12, 700, LR, cls="fade", d=1.4)
    s1 += P("M400,236 V352", G4, 1.3) + P("M30,232 H770", G4, 1.3)
    s1 += T(215, 256, "FP accumulation for every group", 13, 700, INK, cls="fade", d=2.2)
    s1 += T(585, 256, "Few operations, half of the power", 13, 700, INK, cls="fade", d=3.8)
    for i, (l, v, w, c) in enumerate([("INT4 MAC", "1×", 3, MUTED), ("FP accumulator", "67.5×", 195, RES)]):
        y = 272 + 28 * i
        s1 += G(T(132, y + 13, l, 12, 400, INK, "end"), "fade", 2.3) + hbar(140, y, w, c, 2.5 + .3 * i) + T(146 + w, y + 13, v, 13, 800, INK, "start", "fade", 2.9 + .4 * i)
    for i, (l, v, w, c) in enumerate([("operations", "2.51%", 5.6, MUTED), ("power", "46%", 103, LR)]):
        y = 272 + 28 * i
        s1 += G(T(502, y + 13, l, 12, 400, INK, "end") + R(510, y, 224, 16, G5, "none", 0), "fade", 3.9)
        s1 += hbar(510, y, w, c, 4.1 + .3 * i) + T(518 + w, y + 13, v, 13, 800, INK, "start", "fade", 4.5 + .4 * i)
    s1 += T(215, 344, "relative power", 11, 400, MUTED, cls="fade", d=2.3) + T(585, 344, "share of the low-rank path", 11, 400, MUTED, cls="fade", d=3.9)

    # ---- 2. HGQ -------------------------------------------------------------
    s2 = head(0, 1, "HGQ: one FP scale per base group, shifts inside")
    x0, gw, base, H = 66, 84, 262, 138
    peaks, sh = [.42, .19, 1.0, .095], [1, 2, 0, 3]
    pts = []
    for g, pk in enumerate(peaks):
        wd = .10 if g == 2 else .19
        for q in range(8):
            t = (q + .5) / 8
            pts.append((x0 + gw * (g + t), base - H * (.03 + (pk - .03) * 2.718281828 ** (-((t - .5625) / wd) ** 2 / 2))))
    pts = [(x0, base - H * .05)] + pts + [(x0 + 4 * gw, base - H * .04)]
    for e in range(4):
        yy = base - H / 2 ** e
        s2 += P(f"M{x0},{yy:.1f} H{x0 + 4 * gw}", G4, 1, dash="3 3") + T(x0 - 6, round(yy + 4, 1), ["Max", "1/2", "1/4", "1/8"][e], 10.5, 400, MUTED, "end")
    s2 += f'<path d="{smooth(pts)} L{x0 + 4 * gw},{base} L{x0},{base} Z" fill="{G4}" stroke="none"/>' + P(smooth(pts), INK, 1.8)
    for g in range(5):
        s2 += P(f"M{x0 + gw * g},{base - H - 6} V{base + 4}", LINE, 1.2)
    t0, t1 = .3, 2.4
    for g, pk in enumerate(peaks):
        gx = x0 + gw * g
        s2 += G(G(P(f"M{gx + 3},{base - H * pk - 2:.1f} h{gw - 6}", INK, 2.5), "growx", t0 + .15 * g)
                + G(R(gx + 14, base + 10, gw - 28, 22, G5, INK, 4, 1.4) + T(gx + gw / 2, base + 25, "FP16", 12, 700, INK), "pop", t0 + .15 * g), "out quick", t1)
        y2 = base - H / 2 ** sh[g]
        s2 += G(P(f"M{gx + 3},{y2:.1f} h{gw - 6}", RES, 3), "fade quick", t1 + .2) if pk == 1 else \
            G(G(P(f"M{gx + 3},{y2:.1f} h{gw - 6}", RES, 3), "move", t1 + .2, f"--dy:{(H / 2 ** sh[g] - H * pk):.1f}px"), "fade quick", t1 + .2)
        s2 += G(R(gx + 14, base + 10, gw - 28, 22, RES_LT, RES, 4, 1.4) + T(gx + gw / 2, base + 25, f"≫ {sh[g]}", 13, 800, BLUE_DK), "pop", t1 + .8 + .12 * g)
    s2 += during(T(x0 + 2 * gw, 112, "group quantization: FP16 scale per 32 channels", 12, 700, INK), t0, t1)
    s2 += during(T(x0 + 2 * gw, 112, "one FP16 scale per 128, power-of-two shift per 32", 12, 700, RES), t1 + .3)
    # accumulation flow (Fig. 4c)
    ax, t2 = 456, 4.0
    s2 += P("M428,100 V296", G4, 1.3)
    order = [2, 0, 1, 3]
    for i, g in enumerate(order):
        yy = 104 + 27 * i
        k = sh[g]
        s2 += G(G(R(ax + 46 + 22 * k, yy, 118, 21, "#fff", INK, 3, 1.4) + T(ax + 105 + 22 * k, yy + 15, f"INT MAC {g}", 12, 700), "move", t2 + .5 + .12 * i, f"--dx:{-22 * k}px"), "fade", t2)
        s2 += G(R(ax, yy, 38, 21, RES_LT, RES, 3, 1.4) + T(ax + 19, yy + 15, f"≫ {k}", 12, 800, BLUE_DK), "fade", t2)
    s2 += G(P(f"M{ax},217 H{ax + 240}", INK, 1.6) + R(ax + 46, 223, 190, 23, RES, "none", 3) + T(ax + 141, 239, "INT accumulation", 12.5, 700, "#fff"), "fade", t2 + 1.4)
    s2 += G(P(f"M{ax + 141},247 V262", INK, 2, f"{p}-k") + R(ax + 46, 265, 190, 23, G4, INK, 3, 1.4) + T(ax + 141, 281, "× base scale, FP once", 12.5, 700), "fade", t2 + 2.0)
    s2 += G(T(742, 180, "−75%", 20, 800, RES) + T(742, 197, "FP accum.", 11, 700), "pop", t2 + 2.4)
    t3 = t2 + 2.7
    s2 += P("M30,304 H770", G4, 1.2)
    s2 += G(T(96, 324, "Energy", 12, 700, INK, "end") + T(96, 341, "relative", 10.5, 400, MUTED, "end"), "fade", t3)
    for i, (l, e, acc, c) in enumerate([("G32", 100, "84.27%", G3), ("G128", 57.0, "83.43%", G3), ("HGQ", 63.9, "84.18%", RES)]):
        yy = 310 + 18 * i
        s2 += G(T(146, yy + 12, l, 12, 800 if i == 2 else 400, RES if i == 2 else INK, "end") + T(600, yy + 12, acc, 12, 800 if i == 2 else 400, RES if i == 2 else INK), "fade", t3)
        s2 += hbar(154, yy, 3.4 * e, c, t3 + .1 + .2 * i, 14) + T(160 + 3.4 * e, yy + 12, f"{e:g}", 12, 700, RES if i == 2 else INK, "start", "fade", t3 + .6 + .2 * i)
    s2 += T(462, 358, "−36.1%", 15, 800, RES, cls="fade", d=t3 + 1.2)
    s2 += G(T(690, 331, "ViT-Base", 11, 700, MUTED) + T(690, 346, "top-1 accuracy", 11, 400, MUTED), "fade", t3)

    # ---- 3. SVD-MP ----------------------------------------------------------
    s3 = head(1, 2, "SVD-MP: high precision only for sensitive channels")
    s3 += T(215, 112, "Offline SVD finds the sensitive part", 13, 700)
    wy = 126
    s3 += R(40, wy, 84, 84, LR_LT, MUTED, 0, 1.3) + T(82, wy + 36, "W", 18, 800) + R(40, wy + 54, 84, 10, LR, "none", 0)
    s3 += T(146, wy + 48, "=", 18, 700)
    s3 += R(168, wy, 20, 84, LR_LT, MUTED, 0, 1.3) + R(168, wy + 54, 20, 10, LR, "none", 0, 0, "move", .5, extra="--dx:-86px")
    s3 += T(206, wy + 48, "×", 16, 700)
    s3 += R(224, wy, 32, 32, "#fff", MUTED, 0, 1.3)
    for k in range(4):
        s3 += R(224 + 8 * k, wy + 8 * k, 8, 8, [LR, LR_MID, LR_LT, LR_LT][k], "none", 0)
    s3 += T(274, wy + 22, "×", 16, 700)
    s3 += R(292, wy, 100, 32, LR_LT, MUTED, 0, 1.3) + R(292, wy, 100, 9, LR, "none", 0, 0, "growx", 1.4)
    s3 += T(178, wy - 4 + 102, "L1", 12, 800) + T(240, wy + 46, "S", 12, 800) + T(342, wy + 46, "L2", 12, 800)
    s3 += G(T(82, wy + 98, "outlier channel", 11, 700, LR), "fade", .4)
    s3 += G(T(310, wy + 72, "largest singular", 11, 700, LR) + T(310, wy + 86, "values", 11, 700, LR), "fade", 1.5)
    # reorder and assign precision
    t1 = 2.6
    s3 += P("M30,240 H410", G4, 1.2) + P("M424,104 V304", G4, 1.3)
    s3 += G(T(112, 256, "activation", 11, 700) + T(318, 256, "weight", 11, 700), "fade", t1)
    cols = [2, 6, 9]
    a_, w_ = "", ""
    for k in range(12):
        if k > 2:
            a_ += R(46 + 11 * k, 262, 11, 36, LR_LT, "#fff", 0, .8)
            w_ += R(252 + 11 * k, 262, 11, 36, LR_LT, "#fff", 0, .8)
    for k, c in enumerate(cols):
        a_ += R(46 + 11 * k, 262, 11, 36, LR, "#fff", 0, .8, "move", t1 + .5, extra=f"--dx:{11 * (c - k)}px")
        w_ += R(252 + 11 * k, 262, 11, 36, LR, "#fff", 0, .8, "move", t1 + .5, extra=f"--dx:{11 * (c - k)}px")
    s3 += G(a_ + w_, "fade", t1)
    s3 += G(R(46, 262, 33, 36, LR, "none", 0) + R(252, 262, 33, 36, LR, "none", 0), "fade", t1 + 1.4)
    s3 += G(T(62, 285, "16b", 11.5, 800, "#fff") + T(128, 285, "INT8", 12, 700, LR) + T(268, 285, "8b", 11.5, 800, "#fff") + T(334, 285, "INT4", 12, 700, LR), "fade", t1 + 1.5)
    # bit-sliced PE
    t2 = 4.6
    s3 += T(598, 112, "One bit-sliced integer PE", 13, 700)
    s3 += G(R(444, 122, 320, 92, "#fff", LR, 6, 1.6) + T(456, 140, "Sensitive channels", 12, 800, LR, "start") + T(752, 140, "INT16 × INT8, 4 cycles", 12, 400, INK, "end"), "fade", t2 - .4)
    for k, (i1, i2, sft) in enumerate([("7:0", "3:0", "+0"), ("7:0", "7:4", "+4"), ("15:8", "3:0", "+8"), ("15:8", "7:4", "+12")]):
        xx = 455 + 76 * k
        s3 += R(xx, 150, 70, 54, G5, "none", 4)
        s3 += G(R(xx, 150, 70, 54, LR_LT, LR, 4, 1.4) + T(xx + 35, 168, f"A[{i1}]", 11.5, 700) + T(xx + 35, 183, f"W[{i2}]", 11.5, 700) + T(xx + 35, 198, f"shift {sft}", 10.5, 400), "pop", t2 + .3 * k)
    s3 += G(R(444, 224, 320, 76, "#fff", LINE, 6, 1.6) + T(456, 242, "The rest", 12, 800, INK, "start") + T(752, 242, "INT8 × INT4, 1 cycle", 12, 400, INK, "end"), "fade", t2 + 1.2)
    s3 += G(R(455, 250, 70, 42, G5, LINE, 4, 1.2) + T(490, 268, "A[7:0]", 11.5, 700) + T(490, 283, "W[3:0]", 11.5, 700), "pop", t2 + 1.5)
    t3 = t2 + 2.1
    s3 += P("M30,308 H770", G4, 1.2)
    for i, (l, v, pct) in enumerate([("Energy", 25, "−75%"), ("Area", 54, "−46%")]):
        yy = 316 + 22 * i
        s3 += G(T(96, yy + 12, l, 12, 700, INK, "end") + R(104, yy, 360, 15, G4, "none", 0) + T(456, yy + 12, "FP16", 11, 400, INK, "end"), "fade", t3)
        s3 += hbar(104, yy, 3.6 * v, LR, t3 + .4 + .2 * i, 15) + T(512, yy + 13, pct, 16, 800, LR, cls="fade", d=t3 + .9 + .2 * i)
    s3 += G(T(660, 329, "Accuracy loss within 0.2%p", 12.5, 700) + T(660, 346, "ViT-Base; energy on Llama2-7B", 11, 400, MUTED), "fade", t3 + 1.2)

    # ---- 4. Results ---------------------------------------------------------
    s4 = head(None, 2, "Both paths in one heterogeneous core")
    bw = lambda x, y, w, h, t, sub=None, st=INK, f="#fff", tc=INK: (R(x, y, w, h, f, st, 3, 1.5) + T(x + w / 2, y + h / 2 + (0 if sub else 4), t, 12, 700, tc)
                                                                  + (T(x + w / 2, y + h / 2 + 14, sub, 10.5, 400, tc if f != "#fff" else MUTED) if sub else ""))
    s4 += G(R(30, 104, 296, 148, "#eef5fd", RES, 6, 2) + T(178, 122, "Residual Matrix Core", 13, 800, BLUE_DK)
            + bw(40, 190, 72, 52, "Quant", "cache 2 KB") + bw(120, 130, 120, 32, "WMEM 16 KB") + bw(120, 170, 120, 72, "Tensor PE", "16 × 16 × 4, INT4") + bw(248, 130, 68, 112, "Accum."), "fade", .1)
    s4 += G(bw(40, 130, 72, 52, "HGQ", "unit", RES, RES, "#fff"), "pop", .9)
    s4 += G(R(30, 262, 296, 78, "#fdf0f0", LR, 6, 2) + T(178, 280, "Low-rank Vector Core", 13, 800, LR)
            + bw(40, 288, 72, 42, "WMEM", "1 KB") + bw(248, 288, 68, 42, "Accum."), "fade", .4)
    s4 += G(bw(120, 288, 120, 42, "Bit-sliced SIMD PE", "SVD-MP", LR, LR, "#fff"), "pop", 1.2)
    s4 += T(474, 112, "Energy efficiency (TOPS/W)", 13, 700)
    cb = 300
    s4 += P(f"M346,{cb} H604", INK, 1.5)
    for gi, (nm, col, lt, vs) in enumerate([("MEGA.mini", LINE, G4, [(13.4, "peak"), (8.13, "DGGAN"), (9.40, "LDM")]), ("SeVeDo", BLUE, BLUE_MID, [(13.8, "peak"), (12.7, "ViT-B"), (13.4, "Llama2")])]):
        for k, (v, l) in enumerate(vs):
            xx, h = 350 + 132 * gi + 40 * k, v * 11.4
            d = 1.6 + .9 * gi + .2 * k
            s4 += R(xx, round(cb - h, 1), 34, round(h, 1), lt if k == 0 else col, "none", 0, cls="grow", d=d)
            s4 += T(xx + 17, round(cb - h - 6, 1), f"{v:g}" if v != 9.4 else "9.40", 12, 800, BLUE if gi else INK, cls="fade", d=d + .5) + T(xx + 17, cb + 14, l, 10.5, 400, MUTED)
        s4 += T(350 + 132 * gi + 57, cb + 33, nm, 12.5, 800, BLUE if gi else INK)
    for i, (b, l, sub) in enumerate([("13.8", "TOPS/W peak, INT4", "28 nm, 0.9 V"), ("−54%", "energy", "vs. baseline design"), ("8.19", "TOPS, residual path", "250 MHz")]):
        yy = 104 + 80 * i
        s4 += G(R(626, yy, 146, 70, G6, "none", 8) + T(640, yy + 30, b, 22, 800, BLUE, "start") + T(640, yy + 47, l, 11.5, 700, INK, "start") + T(640, yy + 61, sub, 10.5, 400, MUTED, "start"), "pop", 3.6 + .25 * i)

    return svg(p, "SeVeDo: SVDQuant baseline, HGQ for the residual path, SVD-MP for the low-rank path, results", [
        scene("Baseline", "SVD moves outliers into a small low-rank path, so the residual fits INT4. <b>Both paths are still expensive in hardware.</b>", s1, 8000, .85),
        scene("HGQ", "<b>Residual path.</b> Each group of 32 rounds its scale to a power of two, so groups add up in integer and use FP once per 128.", s2, 11000, .85),
        scene("SVD-MP", "<b>Low-rank path.</b> SVD shows which channels are sensitive before runtime. Only those get INT16 × INT8.", s3, 10500, .85),
        scene("Results", "Efficiency stays close to the peak on real models. MEGA.mini (ISSCC’25) model results are projected to 0.9 V, as in the paper.", s4, 8000, .85),
    ], 372)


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
    """LightRot (Fig. 1, 4, 7) -> GyRot (Fig. 3) -> Revolver (Fig. 5, 7, 18-22). Scatter plots are real Hadamard products of toy vectors."""
    p = "rt"
    IMG = "{{ base_path }}/images/research/rotation/"
    rnd = random.Random(4)

    def had(i, j):
        return -1 if bin(i & j).count("1") % 2 else 1

    def rotate(x):
        n = len(x)
        return [sum(x[i] * had(i, j) for i in range(n)) / n ** .5 for j in range(n)]

    def hmat(x, y, n, c, lo=G6, hi=LINE):
        dd = "".join(f"M{x + c * j:.1f},{y + c * i:.1f}h{c}v{c}h-{c}z" for i in range(n) for j in range(n) if had(i, j) < 0)
        return R(x, y, n * c, n * c, lo, MUTED, 0, 1) + f'<path d="{dd}" fill="{hi}"/>'

    def dot(x, y, col, r=2.6, cls=None, d=None, extra=None):
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"{a(cls, d, extra)}/>'

    def during(inner, on, off=None):
        s = G(inner, "fade quick", on)
        return G(s, "out quick", off) if off is not None else s

    def strip(on):
        """Series banner shared by every scene; on = index of the active paper (None: none yet, 3: all done)."""
        s = ""
        for i, (n, k) in enumerate([("LightRot", "Algorithm"), ("GyRot", "Architecture"), ("Revolver", "Silicon")]):
            x = 30 + 248 * i
            lit, done = on == i, on is not None and i < on
            fill, col = (BLUE, "#fff") if lit else (BLUE_LT, BLUE_DK) if done else (G5, MUTED)
            s += (f'<path d="M{x},10 h232 l14,15 l-14,15 h-232 {"l14,-15 " if i else ""}z" fill="{fill}"/>')
            s += (f'<text x="{x + 123}" y="30" font-size="14" text-anchor="middle" fill="{col}">'
                  f'<tspan font-weight="800">{n}</tspan><tspan dx="8" font-size="12">{k}</tspan></text>')
        return s

    def head(on, s):
        return strip(on) + T(400, 70, s, 16, 800, K)

    # ---- 1. Problem -------------------------------------------------------
    s1 = head(None, "Goal: 4-bit activations and weights")
    n = 32
    x = [rnd.uniform(-11, 11) for _ in range(n)]
    x[7], x[21] = 98, -72
    y = rotate(x)
    ax = 205

    def bars(x0, v, col, t0, hot=()):
        s = ""
        for i, h in enumerate(v):
            top, ht = (ax - h, h) if h >= 0 else (ax, -h)
            c = RED if i in hot else col
            s += G(R(x0 + 8 * i, round(top, 1), 6, round(ht, 1), c, "none", 1), "pop", t0 + .015 * i)
        return s

    def levels(x0, v, d, col):
        lo, hi = min(v), max(v)
        s = "".join(P(f"M{x0 - 8},{ax - lo - (hi - lo) * k / 15:.1f} h270", col, .8) for k in range(16))
        s += P(f"M{x0 + 270},{ax - hi:.1f} h8 M{x0 + 274},{ax - hi:.1f} V{ax - lo:.1f} M{x0 + 270},{ax - lo:.1f} h8", INK, 1.5)
        return G(s, "fade", d)
    s1 += levels(40, x, .9, G3) + bars(40, x, MUTED, .1, (7, 21))
    s1 += T(167, 308, "Outliers stretch the INT4 range", 13, 700, RED, cls="fade", d=1.1)
    s1 += T(167, 327, "other values fall on 2–4 levels", 12, 400, INK, cls="fade", d=1.5)
    s1 += G(hmat(370, 173, 8, 8) + T(402, 258, "Hadamard", 12, 700) + T(402, 273, "rotation", 12, 700), "pop", 2.2)
    s1 += (f'<path d="M364,164 A56,56 0 0 1 440,164" pathLength="1" fill="none" stroke="{BLUE}" stroke-width="3" class="draw" style="--d:2.5s;--t:.6s"/>')
    s1 += G(f'<path d="M440,164 l-3,-12 l12,5 z" fill="{BLUE}" stroke="{BLUE}"/>', "fade quick", 3.1)
    s1 += levels(492, y, 3.9, G3) + bars(492, y, BLUE, 3.1)
    s1 += T(619, 308, "Rotation spreads the outliers", 13, 700, BLUE, cls="fade", d=3.9)
    s1 += T(619, 327, "same 16 levels, finer steps", 12, 400, INK, cls="fade", d=4.2)
    for i, t in enumerate(["before", "after"]):
        s1 += T(167 + 452 * i, 94, t + " rotation", 12, 400, MUTED, cls="fade", d=3.1 * i)

    # ---- 2. LightRot ------------------------------------------------------
    s2 = head(0, "Rotate in groups, and turn the outlier into a bias")
    s2 += T(125, 102, "Group rotation", 13, 700)
    mx, my, ms = 60, 116, 132
    s2 += R(mx, my, ms, ms, G5, LINE, 0, 1.2)
    s2 += G(hmat(mx, my, 16, ms / 16, BLUE_LT, BLUE_MID) + R(mx + 36, my + 52, 60, 28, "#fff", "none", 4)
            + T(mx + 66, my + 71, "d × d", 13, 700), "out", 1.2)
    for k in range(4):
        s2 += G(hmat(mx + 33 * k, my + 33 * k, 8, 33 / 8, BLUE_LT, BLUE_MID), "pop", 1.3 + .12 * k)
    s2 += G(T(125, 280, "9–36× fewer", 15, 800, BLUE) + T(125, 298, "rotation ops", 12), "fade", 2.0)
    s2 += P("M244,96 V320", G4, 1.5)

    cy0, c = 116, 16.5
    s2 += T(388, 102, "Outlier direction aligning", 13, 700)
    shade = [G3, G5, G4, G6, G3, G4, G5, G3]
    mv = 4.2
    for i in range(1, 8):
        if i != 5:
            s2 += R(284, cy0 + c * i, 26, c, shade[i], MUTED, 0, 1)
    s2 += R(284, cy0 + c * 5, 26, c, shade[0], MUTED, 0, 1, "move", mv, extra=f"--dy:{-c * 5}px")
    s2 += R(284, cy0, 26, c, RED, RED, 0, 1, "move", mv, extra=f"--dy:{c * 5}px")
    s2 += T(330, cy0 + c * 4 + 5, "×", 16, 700)
    mxx = 348
    s2 += R(mxx, cy0, 8 * 20, 8 * c, G6, MUTED, 0, 1)
    for i in range(8):
        for j in range(8):
            v = had(i, j)
            if v < 0:
                s2 += R(mxx + 20 * j, cy0 + c * i, 20, c, G3, "none", 0)
            s2 += T(mxx + 20 * j + 10, cy0 + c * i + 12.5, "1" if v > 0 else "−1", 10.5, 400, INK)
    s2 += during(R(mxx - 2, cy0 + c * 5 - 1, 164, c + 2, "none", RED, 2, 2.6) + T(mxx + 80, 272, "outlier meets a ±1 row", 12, 700, RED), 2.0, mv)
    s2 += during(R(mxx - 2, cy0 - 1, 164, c + 2, "none", BLUE, 2, 2.6) + T(mxx + 80, 272, "outlier meets the all-1 row", 12, 700, BLUE), mv + .8)
    bx, bw, b0 = 548, 190, 190
    s2 += R(bx, 106, bw, 168, "#fff", INK, 0, 1.5) + P(f"M{bx},{b0} h{bw}", MUTED, 1.2)
    s2 += T(bx - 10, b0 + 4, "0", 11, 400, MUTED)
    pts = []
    for t in range(6):
        v = [rnd.uniform(-19, 19) for _ in range(8)]
        o = rnd.uniform(136, 148)
        before, after = v[:], v[:]
        before[5] = o
        after[5], after[0] = v[0], o
        yb, ya = rotate(before), rotate(after)
        pts += [(bx + 12 + (bw - 24) * (8 * k + t * 1.25) / 63, yb[k], ya[k]) for k in range(8)]
    mid = (min(q[2] for q in pts) + max(q[2] for q in pts)) / 2  # after the zero-point the band is centered on 0
    zp = mv + 3.0
    dots = "".join(dot(px, b0 - (ya - mid), BLUE if yb > 0 else BLUE_MID, 2.8, "move", mv + .9, f"--dy:{ya - yb:.1f}px") for px, yb, ya in pts)
    s2 += G(G(dots, "move", zp, f"--dy:{-mid:.1f}px"), "fade", 2.2)
    s2 += during(T(bx + bw / 2, 182, "range wasted", 12, 700, RED), 2.6, mv)
    s2 += during(T(bx + bw / 2, 226, "one band + bias", 12, 700, BLUE), mv + 1.9, zp)
    s2 += during(T(bx + bw / 2, 250, "zero-point removes the bias", 12, 700, BLUE), zp + .7)
    s2 += G(T(bx + bw / 2, 298, "3.87× smaller range", 15, 800, BLUE) + T(bx + bw / 2, 316, "average over layers, top 5% outlier groups", 11, 400, MUTED), "fade", zp + .9)

    # ---- 3. GyRot ---------------------------------------------------------
    s3 = head(1, "Per-group dequantization made integer-only")
    R_, G_ = 32, 8
    hs = [0, 8, 16, 24]
    src = [5, 11, 19, 30]
    O = [1.0, -.88, .80, -.52]
    inl = [rnd.uniform(.03, .13) for _ in range(R_)]
    bb, pit = 236, 6
    s3 += T(132, 100, "Outlier channels", 12, 700)
    mv = 3.0
    s3 += P(f"M34,{bb} h198", INK, 1.5)
    for i in range(R_):
        if i not in hs:
            h = inl[i] * 100
            s3 += R(37 + pit * i, round(bb - h, 1), 4.5, round(h, 1), LINE, "none", 1)
    for k in range(4):
        h = abs(O[k]) * 108
        s3 += R(37 + pit * hs[k], round(bb - h, 1), 4.5, round(h, 1), RED, "none", 1, 0, "move", mv, extra=f"--dx:{pit * (src[k] - hs[k])}px")
        s3 += during(T(39 + pit * hs[k], bb + 14, ["0", "G", "2G", "3G"][k], 11, 700, BLUE), mv + .9)
    s3 += T(258, 172, "×", 17, 700)
    hx, hy, hc = 282, 108, 4
    s3 += T(hx + 64, 100, "Coarse rotation", 12, 700)
    s3 += hmat(hx, hy, R_, hc)
    for k, r in enumerate(hs):
        row = "".join(R(hx + 32 * g, hy + hc * r - 1.5, 32, 7, "#fff" if had(r, 8 * g) > 0 else BLUE, BLUE, 0, 1.4) for g in range(4))
        s3 += G(row, "pop", mv + .9 + .1 * k)
    s3 += T(hx + 64, bb + 14, "R = 1024", 11, 400, MUTED)
    s3 += P(f"M424,172 h24", INK, 2, f"{p}-k")
    gx, gw, g0 = 470, 72, 178
    s3 += T(gx + 2 * gw, 100, "Fine groups (G = 32)", 12, 700)
    s3 += R(gx, 108, 4 * gw, 128, "#fff", INK, 0, 1.5) + P(f"M{gx},{g0} h{4 * gw}", MUTED, 1.2)
    s3 += T(gx - 9, g0 + 4, "0", 11, 400, MUTED)
    for g in range(1, 4):
        s3 += P(f"M{gx + gw * g},108 v128", G4, 1.2)
    sc_ = 80
    grp = [[] for _ in range(4)]
    for t in range(4):
        v = [rnd.gauss(0, .055) for _ in range(R_)]
        o = [q * rnd.uniform(.95, 1.05) for q in O]
        b, aft = v[:], v[:]
        for k in range(4):
            b[src[k]] = o[k]
            aft[hs[k]] = o[k]
        yb, ya = rotate(b), rotate(aft)
        for j in range(R_):
            grp[j // G_].append((gx + gw * (j // G_) + 8 + (gw - 16) * (G_ * 0 + (j % G_) + t * .22) / 7.7, yb[j] * sc_, ya[j] * sc_))
    rot_t, zt = mv + 1.4, mv + 3.4
    for g, q in enumerate(grp):
        blo, bhi = min(v[1] for v in q), max(v[1] for v in q)
        alo, ahi = min(v[2] for v in q), max(v[2] for v in q)
        s3 += during(R(gx + gw * g + 3, round(g0 - bhi - 3, 1), gw - 6, round(bhi - blo + 6, 1), RED_LT, "none", 2), 1.7, rot_t)
        amid, ah = (alo + ahi) / 2, ahi - alo + 6
        inner = G(R(gx + gw * g + 3, round(g0 - ah / 2, 1), gw - 6, round(ah, 1), BLUE_LT, "none", 2), "fade", rot_t + .9)
        inner += "".join(dot(px, g0 - (y2 - amid), BLUE, 2.2, "move", rot_t, f"--dy:{(y2 - y1):.1f}px") for px, y1, y2 in q)
        s3 += G(G(inner, "move", zt, f"--dy:{-amid:.1f}px"), "fade", 1.5)
    s3 += during(T(gx + 2 * gw, bb + 15, "wide range in every group", 12, 700, RED), 1.9, rot_t)
    s3 += during(T(gx + 2 * gw, bb + 15, "narrow range + one offset per group", 12, 700, BLUE), rot_t + 1, zt)
    s3 += during(T(gx + 2 * gw, bb + 15, "INT8 zero-point removes the offset", 12, 700, BLUE), zt + .6)
    by, bh, b1, full = 284, 30, 108, 400
    it = zt + 1.2
    w = lambda q: round(full * q / 100, 1)
    s3 += P("M30,266 H770", G4, 1.2)
    s3 += T(98, by + 20, "PE area", 12, 700, INK, "end")
    s3 += R(b1, by, w(28.1), bh, MUTED, "none", 0) + T(b1 + w(14), by + 20, "INT MAC", 12, 700, "#fff")
    s3 += G(G(R(b1 + w(28.1), by, w(63.1), bh, RED, "none", 0) + T(b1 + w(59.6), by + 20, "FP dequantization  63%", 12, 700, "#fff")
              + R(b1 + w(91.2), by, w(8.8), bh, G3, "none", 0), "growx", .3), "out", it)
    s3 += G(R(b1 + w(28.1), by, w(28.8), bh, BLUE, "none", 0) + T(b1 + w(42.5), by + 20, "INT dequant", 12, 700, "#fff"), "fade", it + .4)
    s3 += G(P(f"M{b1 + w(97)},{by + 15} H{b1 + w(60)}", BLUE, 2, f"{p}-b") + R(b1 + w(69) + 8, by + 3, 54, 24, "#fff", "none", 0)
            + T(b1 + w(69) + 35, by + 21, "−43%", 16, 800, BLUE), "fade", it + .7)
    s3 += T(b1 + w(28.1), by + 45, "W4A4, group size 32", 11, 400, MUTED, "start")
    s3 += G(T(660, by + 8, "Perplexity with INT8 scale, zero-point", 11.5, 700)
            + f'<text x="660" y="{by + 32}" font-size="16" font-weight="800" text-anchor="middle"><tspan fill="{MUTED}">LightRot 30.1</tspan><tspan fill="{INK}" dx="6">→</tspan><tspan fill="{BLUE}" dx="6">GyRot 6.9</tspan></text>'
            + T(660, by + 48, "LLaMA-3-8B, group size 32", 11, 400, MUTED), "fade", it + 1.1)

    # ---- 4. Revolver ------------------------------------------------------
    s4 = head(2, "Integer datapath that follows the workload")
    rows = [("LLM", "Prefill", "W8A4", 2, "understands the prompt"), ("LLM", "Decode", "W4A8", 2, "loads weights every token"),
            ("Diffusion", "Early steps", "W4A4", 4, "draws the outline"), ("Diffusion", "Late steps", "W8A8", 1, "adds the details")]
    ry = [122, 168, 238, 284]
    tt = [.5, 2.4, 4.3, 6.2]
    s4 += T(30, 110, "LLM", 12, 700, MUTED, "start") + T(30, 226, "Diffusion", 12, 700, MUTED, "start")
    cx0, cw, cg = 330, 100, 12
    cols = [cx0 + (cw + cg) * k for k in range(4)]
    for k in cols:  # idle datapath, highlighted per mode below
        s4 += R(k, 108, cw, 34, G5, LINE, 4) + T(k + cw / 2, 130, "4b × 4b MAC", 12, 400, MUTED)
        s4 += R(k, 206, cw, 50, G5, LINE, 4) + T(k + cw / 2, 227, "× scale", 12, 400, MUTED) + T(k + cw / 2, 244, "− zero-point", 12, 400, MUTED)
    s4 += R(cx0, 164, 4 * cw + 3 * cg, 22, G6, LINE, 4) + T(cx0 + 218, 180, "slicing unit", 12, 400, INK)
    s4 += R(cx0, 278, 4 * cw + 3 * cg, 28, DARK, "none", 4) + T(cx0 + 218, 297, "INT32 accumulation", 13, 700, "#fff")
    s4 += T(cx0 + 218, 328, "INT8 scale and zero-point, no floating point", 13, 700, BLUE, cls="fade", d=1.0)
    for i, ((_, ph, mode, n_, why), yy, t) in enumerate(zip(rows, ry, tt)):
        s4 += R(30, yy, 250, 38, G6, G4, 6, 1.2) + T(42, yy + 17, ph, 13, 700, INK, "start") + T(42, yy + 31, why, 11, 400, MUTED, "start")
        s4 += T(268, yy + 25, mode, 14, 800, MUTED, "end")
        span = 4 // n_
        u = R(30, yy, 250, 38, BLUE_LT, BLUE, 6, 2) + T(42, yy + 17, ph, 13, 700, K, "start") + T(42, yy + 31, why, 11, 400, INK, "start") + T(268, yy + 25, mode, 14, 800, BLUE_DK, "end")
        if span > 1:
            u += R(cx0 - 1, 163, 4 * cw + 3 * cg + 2, 24, "#fff", "none", 0)
        for j in range(n_):
            x0 = cols[j * span]
            ww = span * cw + (span - 1) * cg
            u += R(x0, 108, ww, 34, BLUE, BLUE, 4) + T(x0 + ww / 2, 130, f"{mode} MAC", 13, 700, "#fff")
            if span > 1:
                u += R(x0, 164, ww, 22, BLUE_LT, BLUE, 4) + T(x0 + ww / 2, 180, "slice", 12, 700, BLUE_DK)
        act = 2 if n_ == 1 else 4
        for k in range(4):
            xx = cols[k]
            if k < act:
                u += R(xx, 206, cw, 50, "#fff", BLUE, 4, 2) + T(xx + cw / 2, 227, "× scale", 12, 700, BLUE_DK) + T(xx + cw / 2, 244, "− zero-point", 12, 700, BLUE_DK)
            else:
                u += T(xx + cw / 2, 270, "off", 11, 400, MUTED)
            for y1, y2 in [(142, 162), (186, 204), (256, 276)]:
                if k < act or y1 == 142:
                    u += P(f"M{xx + cw / 2},{y1} V{y2}", BLUE, 2.4, cls="flow")
        s4 += during(u, t, tt[i + 1] if i < 3 else None)

    # ---- 5. Results -------------------------------------------------------
    s5 = head(3, "The fabricated Revolver chip")
    s5 += G(f'<image href="{IMG}chip.jpg" x="44" y="92" width="224" height="224"/>' + T(156, 338, "4.5 × 4.5 mm, Samsung 28 nm", 12, 700), "fade", .1)
    s5 += T(318, 102, "Energy efficiency (TOPS/W), 250 MHz", 13, 700, INK, "start")
    eff = [(5.43, "Per-channel", "INT8", G3), (8.24, "+ Group quant", "INT4", LINE), (12.68, "+ Rotation", "INT8 scale", BLUE_MID), (13.73, "+ INT datapath", "no FP dequant", BLUE)]
    ey = 294
    s5 += P(f"M316,{ey} H588", INK, 1.5)
    for i, (v, l1, l2, col) in enumerate(eff):
        xx, h = 326 + 67 * i, v * 11.6
        s5 += R(xx, round(ey - h, 1), 46, round(h, 1), col, "none", 0, cls="grow", d=.5 + .45 * i)
        s5 += T(xx + 23, round(ey - h - 7, 1), str(v), 14, 800, BLUE if i == 3 else INK, cls="fade", d=1.1 + .45 * i)
        s5 += T(xx + 23, ey + 16, l1, 9.5, 700) + T(xx + 23, ey + 30, l2, 9.5, 400, MUTED)
    for i, (b, l, sub) in enumerate([("16.4 TOPS", "peak throughput, INT4", ""), ("2.10×", "faster LLM decoding", "up to, vs. INT8"), ("3.47×", "less energy in diffusion", "up to, vs. INT8")]):
        yy = 92 + 78 * i
        s5 += G(R(612, yy, 160, 68, G6, "none", 8) + T(626, yy + 29, b, 22, 800, BLUE, "start") + T(626, yy + 46, l, 11.5, 700, INK, "start")
                + (T(626, yy + 60, sub, 10.5, 400, MUTED, "start") if sub else ""), "pop", 2.4 + .3 * i)

    return svg(p, "LightRot, GyRot and Revolver: rotation-based 4-bit quantization from algorithm to chip", [
        scene("Problem", "Outlier channels stretch the 4-bit range. <b>Rotation</b> spreads them over all channels.", s1, 7000),
        scene("LightRot", "<b>Algorithm.</b> Small group rotations cut the cost, and the aligned outlier becomes a bias that asymmetric quantization removes.", s2, 10500, .85),
        scene("GyRot", "<b>Architecture.</b> Coarse rotation with fine groups (CoRFiG) turns outliers into per-group offsets, so INT8 scale and zero-point are enough.", s3, 11000, .85),
        scene("Revolver", "<b>Silicon.</b> Four 4-bit slices regroup for each phase, and every mode uses the same integer dequantization units.", s4, 9000),
        scene("Results", "16.4 TOPS and <b>13.7 TOPS/W</b> at INT4, with scale and zero-point applied to every group of 32.", s5, 8000, .85),
    ], 350)


for slug, fn in [("elmoe-3d", elmoe), ("slicemoe", slicemoe), ("sevedo", sevedo), ("laflash", laflash),
                 ("flashx", flashx), ("rotation", rotation)]:
    write(slug, fn())
print("ok")
