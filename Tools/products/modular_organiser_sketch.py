"""Pencil-style concept sketch of a stackable drawer organiser.

Study of the VAULT system shown by alimpdesign / ussa_design
(instagram.com/p/DeFMEN2KFCo). Sizes are estimated by eye from the video.

Run:  python Tools/products/modular_organiser_sketch.py
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

OUT = Path(__file__).resolve().parents[2] / "Contents/ModularOrganiser/sketch_v1.png"
W, D, U, R = 150.0, 150.0, 50.0, 8.0      # module width, depth, 1U height, corner radius
PAPER, INK, ORANGE = "#f7f3ea", "#2e2c2a", "#ee8a3c"
LIGHT, MID, SIDE, DARK, BLACK = "#fbf9f4", "#eae5da", "#d9d3c7", "#8d877e", "#5c5853"
rng = np.random.default_rng(7)
HAND = fm.FontProperties(fname="C:/Windows/Fonts/segoepr.ttf")
HANDB = fm.FontProperties(fname="C:/Windows/Fonts/segoeprb.ttf")

fig = plt.figure(figsize=(24, 17), dpi=110, facecolor=PAPER)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 2400); ax.set_ylim(0, 1700); ax.axis("off")
Z = [0]


def z():
    Z[0] += 1
    return Z[0]


def stroke(p, lw=2.0, color=INK, wob=0.9, passes=2, close=False):
    """Polyline with a slight hand wobble, drawn twice like a pencil line."""
    p = np.asarray(p, float)
    if close:
        p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    if s[-1] < 1e-6:
        return
    n = max(int(s[-1] / 5), 2)
    t = np.union1d(np.linspace(0, s[-1], n), s)
    q = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
    for k in range(passes):
        kn = max(int(s[-1] / 55), 2) + 1
        off = [np.interp(t, np.linspace(0, s[-1], kn), rng.normal(0, wob, kn)) for _ in "xy"]
        if close:
            off = [o + (o[0] - o[-1]) * t / s[-1] for o in off]
        ax.plot(q[:, 0] + off[0], q[:, 1] + off[1], color=color, lw=lw * (1 if k == 0 else .55),
                alpha=.9 if k == 0 else .5, solid_capstyle="round", solid_joinstyle="round", zorder=z())


def fill(p, c, a=1.0):
    p = np.asarray(p)
    ax.fill(p[:, 0], p[:, 1], color=c, alpha=a, lw=0, zorder=z())


def shape(p, c=None, lw=2.0, color=INK):
    if c:
        fill(p, c)
    stroke(p, lw, color, close=True)


def text(x, y, s, size=17, ha="left", bold=False, color=INK):
    ax.text(x, y, s, fontproperties=HANDB if bold else HAND, fontsize=size, ha=ha, va="center",
            color=color, zorder=z() + 5000, linespacing=1.35)


def label(tx, ty, s, px, py, start="l", ha="left", size=16):
    """Text with a leader line; start = side of the text the line leaves from (l, r, t, b)."""
    lines = s.split("\n")
    tw, hh = max(map(len, lines)) * size * .80, len(lines) * size * 1.12
    sx, sy = {"l": (tx-10, ty), "r": (tx+tw+10, ty), "t": (tx+tw*.4, ty+hh+4), "b": (tx+tw*.4, ty-hh-4)}[start]
    stroke([(sx, sy), (px, py)], 1.2, "#6d675f", .25, 1)
    ax.plot(px, py, "o", ms=5, color="#6d675f", zorder=z() + 4000)
    text(tx, ty, s, size, ha)


def hull(p):
    p = sorted(map(tuple, np.asarray(p)))

    def half(q):
        h = []
        for a in q:
            while len(h) > 1 and ((h[-1][0]-h[-2][0])*(a[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(a[0]-h[-2][0])) <= 0:
                h.pop()
            h.append(a)
        return h
    return np.array(half(p)[:-1] + half(p[::-1])[:-1])


def rrect(x0, z0, x1, z1, r, n=9):
    """Rounded rectangle, counter-clockwise."""
    out = []
    for cx, cz, a in ((x1-r, z0+r, -90), (x1-r, z1-r, 0), (x0+r, z1-r, 90), (x0+r, z0+r, 180)):
        t = np.radians(np.linspace(a, a + 90, n))
        out += list(zip(cx + r*np.cos(t), cz + r*np.sin(t)))
    return np.array(out)


class Cam:
    """Parallel projection. az: 0 looks along +y (at the front), 180 looks at the back."""
    def __init__(self, az, el, scale, ox, oy):
        a, e = np.radians(az), np.radians(el)
        self.r = np.array([np.cos(a), -np.sin(a), 0])
        f = np.array([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), -np.sin(e)])
        self.u = np.cross(self.r, f)
        self.s, self.o = scale, np.array([ox, oy])

    def __call__(self, pts):
        p = np.atleast_2d(np.asarray(pts, float))
        return np.c_[p @ self.r, p @ self.u] * self.s + self.o

    def xz(self, prof, y):
        return self(np.c_[prof[:, 0], np.full(len(prof), y), prof[:, 1]])

    def xy(self, prof, zz):
        return self(np.c_[prof[:, 0], prof[:, 1], np.full(len(prof), zz)])

    def extrude_y(self, prof, ynear, yfar, end=LIGHT, body=SIDE, lw=2.0):
        a, b = self.xz(prof, ynear), self.xz(prof, yfar)
        h = hull(np.vstack([a, b]))
        fill(h, body); stroke(h, lw, close=True)
        return lambda: shape(a, end, lw)

    def extrude_z(self, prof, z0, z1, top=LIGHT, body=SIDE, lw=1.7):
        prof = np.asarray(prof, float)
        a, b = self.xy(prof, z0), self.xy(prof, z1)
        n = len(prof)
        for i in range(n):             # walls that face the viewer (profile is counter-clockwise)
            j = (i + 1) % n
            e = prof[j] - prof[i]
            nrm = np.array([e[1], -e[0], 0])
            if nrm @ np.cross(self.u, self.r) < 0:
                continue
            fill([a[i], a[j], b[j], b[i]], body)
            if n < 12:
                stroke([a[i], a[j], b[j], b[i]], lw * .8, close=True)
        shape(b, top, lw)


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def top_face(c, zt):
    """Rails on the top face that the module above slides into."""
    c.extrude_z(box(40, 12, 110, 52), zt, zt + 1.5, MID)
    for m in (lambda q: q, lambda q: [(W - a, b) for a, b in q][::-1]):
        c.extrude_z(m(box(20, 14, 26, 150)), zt, zt + 4)
        c.extrude_z(m(box(32, 112, 37, 134)), zt, zt + 4)


def module_top_shade(c, zt, y0, y1):
    fill(c([(R*.5, y0, zt), (W-R*.5, y0, zt), (W-R*.5, y1, zt), (R*.5, y1, zt)]), LIGHT)
    e = rrect(0, zt - U, W, zt, R)
    stroke(hull(np.vstack([c.xz(e, y0), c.xz(e, y1)])), 2.0, close=True)


# ---------------------------------------------------------------- hero: drawer open
c = Cam(38, 30, 3.55, 520, 830)
O = -88.0                                                  # how far the drawer is pulled out
t = np.linspace(0, 1, 60)
sh = np.array([c([(-60, O-30, 0)])[0], c([(170, O-30, 0)])[0], c([(200, 160, 0)])[0], c([(-25, 170, 0)])[0]])
fill(sh, "#e6dfd1", .75)
front = c.extrude_y(rrect(0, 0, W, U, R), 0, D)
module_top_shade(c, U, 0, D)
front()
top_face(c, U)
shape(c.xz(rrect(4, 4, W-4, U-4, 5), 0), BLACK, 1.6)
x0, x1, zb, zl, zh, w = 8, 142, 6, 36, 42, 3
wall = [(O, zh), (O+22, zh), (O+30, zh-1), (O+36, zl+1), (O+44, zl), (0, zl)]
shape(c([(x0, O, zb), (x1, O, zb), (x1, 0, zb), (x0, 0, zb)]), DARK, 1.4)                    # floor
shape(c([(x1-w, O, zb), (x1-w, 0, zb)] + [(x1-w, y, h) for y, h in wall[::-1]]), "#a59e94", 1.6)  # far wall
shape(c([(x1-w, y, h) for y, h in wall] + [(x1, y, h) for y, h in wall[::-1]]), "#c4bdb2", 1.4)
shape(c([(x0, O, zb), (x0, 0, zb)] + [(x0, y, h) for y, h in wall[::-1]]), "#77716a", 1.8)    # near wall
shape(c([(x0, y, h) for y, h in wall] + [(x0+w, y, h) for y, h in wall[::-1]]), "#c4bdb2", 1.4)
shape(c([(x0-2.5, 0, 11), (x0-2.5, -36, 11), (x0-2.5, -44, 15), (x0-2.5, -44, 27), (x0-2.5, -36, 31), (x0-2.5, 0, 31)]),
      LIGHT, 1.8)                                                                             # side runner
pf = c.extrude_y(rrect(0, 0, W, U, R), O-11, O)
pf()
yf = O - 11
rec = np.vstack([[(10, 13)], [(40 + 12*np.cos(a), 25 + 12*np.sin(a)) for a in np.linspace(-np.pi/2, np.pi/2, 20)], [(10, 37)]])
shape(c.xz(rec, yf), MID, 1.5)
a = np.linspace(0, 2*np.pi, 60)
ring = lambda cx, cz, r: np.c_[cx + r*np.cos(a), cz + r*np.sin(a)]
shape(c.xz(ring(75, 25, 17.5), yf), BLACK, 1.8)
shape(c.xz(ring(106, 25, 4.5) * [1, 1], yf), MID, 1.3)
grip = rrect(59, 19.5, 91, 30.5, 5)
c.extrude_y(grip, yf-13, yf-3)()
top_hero = c([(75, 60, U)])[0]

text(70, 1630, "Modular drawer organiser", 34, bold=True)
text(72, 1572, "Concept sketch no. 1.  Study of the VAULT system by USSA / alimpdesign", 17, color="#6d675f")

P = lambda *q: c([q])[0]
label(90, 1440, "Rails on top: the next\nmodule slides onto these", *P(23, 80, U+4), "b")
label(800, 1480, "Shell: one hollow block,\nrounded long edges", *P(144, 110, U-1), "b")
label(60, 800, "Side runner comes out\nwith the drawer", *P(x0-2.5, -22, 18), "r")
label(1010, 1185, "Open tray,\none big bay", *P(120, -10, zb+1), "l")
label(230, 640, "Finger recess", *P(25, yf, 20), "r")
label(330, 545, "Twist knob\nflat = open, upright = locked", *P(75, yf-13, 22), "t")
label(900, 560, "Front plate, same size\nas the shell face", *P(132, yf, 9), "t")

# ---------------------------------------------------------------- stack, seen from the back
s = Cam(180 + 36, 24, 2.25, 1900, 735)


def back_module(z0, units, shift=0.0):
    h = units * U
    prof = rrect(0, z0, W, z0 + h, R)
    end = s.extrude_y(prof, D + shift, shift)
    fill(s([(R*.5, shift, z0+h), (W-R*.5, shift, z0+h), (W-R*.5, D+shift, z0+h), (R*.5, D+shift, z0+h)]), LIGHT)
    stroke(hull(np.vstack([s.xz(prof, shift), s.xz(prof, D + shift)])), 2.0, close=True)
    end()
    y = D + shift
    for k in range(units):
        zc = z0 + U * (k + .5)
        for cx in (25, 125):
            shape(s.xz(ring(cx, zc, 10), y), DARK, 1.4)
            fill(s.xz(ring(cx, zc, 4.5), y), "#3f3b37")
        shape(s.xz(rrect(49, zc-10, 101, zc+10, 9.9), y), DARK, 1.4)
        fill(s.xz(rrect(56, zc-5, 94, zc+5, 4.9), y), "#3f3b37")


def tongue(z0):
    """Clip tongue and the two barbs sticking out at the back under a module."""
    for x, r in ((52, 5), (98, 5), (75, 11)):
        p = np.r_[[(x-r, D-6)], [(x-r, D+2)], [(x - r*np.cos(b), D+2+r*.8*np.sin(b)) for b in np.linspace(0, np.pi, 14)], [(x+r, D-6)]]
        s.extrude_z(p[::-1], z0-4, z0, ORANGE, "#d9752a", 1.3)


gap = 5
z1, z2, z3 = 0, U + gap, 3*U + 2*gap
for zz, n in ((z1, 1), (z2, 2), (z3, 4)):
    tongue(zz)
    back_module(zz, n)
top_face(s, z3 + 4*U)
text(1480, 1630, "Stacked, from the back", 24, bold=True)
S = lambda *q: s([q])[0]
for zz, n, nm in ((z1, 1, "1U"), (z2, 2, "2U"), (z3, 4, "4U")):
    px, py = S(0, D, zz + n*U/2)
    text(px + 24, py, nm, 22, bold=True)
label(1330, 1330, "Each unit of height\nrepeats the same\nthree openings", *S(134, D, z3 + 3.5*U), "r", size=15)
label(1330, 600, "Orange clip locks\neach joint", *S(86, D+8, z2-2), "r", size=15)

# ---------------------------------------------------------------- flat views
def flat(ox, oy, k):
    return lambda p: np.asarray(p, float) * k + [ox, oy]


def dim(p, q, txt, off, vertical=False):
    p, q = np.array(p, float), np.array(q, float)
    o = np.array([off, 0]) if vertical else np.array([0, off])
    for e in (p, q):
        stroke([e + o*.2, e + o*1.15], 1, "#6d675f", .3, 1)
    stroke([p + o, q + o], 1.2, "#6d675f", .4, 1)
    d = (q - p) / np.hypot(*(q - p)); n = np.array([-d[1], d[0]])
    for e, sg in ((p + o, 1), (q + o, -1)):
        stroke([e + d*sg*11 + n*5, e, e + d*sg*11 - n*5], 1.3, "#6d675f", .2, 1)
    m = (p + q)/2 + o
    if vertical:
        ax.text(m[0] + (-16 if off < 0 else 16), m[1], txt, fontproperties=HAND, fontsize=15, rotation=90,
                ha="center", va="center", color=INK, zorder=z() + 5000)
    else:
        text(m[0], m[1] + (-17 if off < 0 else 17), txt, 15, "center")


stroke([(60, 462), (2340, 462)], 1.1, "#b9b1a3", .8, 1)

# front, locked
f = flat(130, 175, 2.6)
text(130, 415, "Front (locked)", 21, bold=True)
shape(f(rrect(0, 0, W, U, R)), LIGHT, 2.2)
shape(f(rec), MID, 1.5)
shape(f(ring(75, 25, 17.5)), BLACK, 1.8)
shape(f(ring(106, 25, 4.5)), MID, 1.3)
shape(f(rrect(69.5, 9, 80.5, 41, 5)), LIGHT, 1.8)
stroke([f((106, 29.5)), (430, 345)], 1.1, "#6d675f", .4, 1)
text(438, 350, "lock mark", 15)
dim(f((0, 0)), f((W, 0)), "about 150 mm", -48)
dim(f((0, 0)), f((0, U)), "about 50", -44, True)

# underside with clip
g = flat(760, 62, 2.02)
text(760, 425, "Underside", 21, bold=True)
shape(g(rrect(0, 0, W, D, 7)), LIGHT, 2.2)
stroke(g([(1, D-8), (W-1, D-8)]), 1.2)
for x in (21, 126):
    shape(g(box(x, 4, x+3, 130)), MID, 1.3)
for x in (30, 116.5):
    shape(g(rrect(x, 22, x+3.5, 48, 1.7)), MID, 1.2)
shape(g([(40, 102), (45, 95), (105, 95), (110, 102), (110, 130), (40, 130)]), MID, 1.4)
shape(g(rrect(38, 0.5, 112, 63, 4)), SIDE, 1.5)
Mx = lambda q: [(W - x, y) for x, y in q]
b = np.linspace(np.pi, np.pi/2, 20)
arch = [(47, 57), (47, 12), (49, 7), (53, 7), (55.5, 11), (55.5, 30)] + [(75 + 19.5*np.cos(q), 32 + 20*np.sin(q)) for q in b]
barb = [(46, 13), (36, 6), (44, 2), (54, 3)]
pad = [(43, 61), (53, 61), (55, 57), (49, 50), (43, 50)]
q = np.linspace(0, np.pi, 20)
tong = [(81, 53), (80, 36), (84, 8)] + [(75 + 9*np.cos(v), 2 - 9*np.sin(v)) for v in q] + [(66, 8), (70, 36), (69, 53)]
px_pt = 2.02 * 1.1 * 72 / 110                              # mm on this view -> line width in points
for col, grow in ((INK, 2.6), (ORANGE, 0)):                # outline first, then colour
    for m in (lambda p: p, Mx):
        p = g(m(arch))
        ax.plot(p[:, 0], p[:, 1], color=col, lw=6.5*px_pt + grow, solid_joinstyle="round", solid_capstyle="butt", zorder=z())
        for k in (barb, pad):
            p = g(m(k)); ax.fill(p[:, 0], p[:, 1], fc=col, ec=col, lw=grow, joinstyle="round", zorder=z())
    p = g(tong); ax.fill(p[:, 0], p[:, 1], fc=col, ec=col, lw=grow, joinstyle="round", zorder=z())
shape(g(rrect(69.5, D, 80.5, D+9, 3)), LIGHT, 1.5)
label(1105, 330, "Long rails", *g((127.5, 112)), size=15)
label(1105, 215, "Orange spring clip\nsnaps the joint shut", *g((103, 30)), size=15)
label(1105, 95, "Tongue sticks out\nat the back", *g((80, -2)), size=15)

# latch, inside of front plate
h = flat(1480, 150, 5.2)
text(1480, 415, "Behind the front plate", 21, bold=True)
shape(h(rrect(0, 0, W, 43, 8)), LIGHT, 2.2)
shape(h(rrect(8, 6, W-8, 37, 4)), MID, 1.6)
for mir in (False, True):
    m = (lambda q: [(W - x, y) for x, y in q]) if mir else (lambda q: q)
    shape(h(m(box(11, 8, 28, 35))), ORANGE, 1.4)
    shape(h(m(ring(19, 21.5, 4.5))), LIGHT, 1.3); shape(h(m(ring(19, 21.5, 1.4))), BLACK, 1)
    zig, x, up = [(28, 11)], 28.0, False
    for i in range(5):
        ye, sg = (11, -1) if up else (32, 1)
        zig += [(x, 21.5), (x, ye - sg*2)]
        if i < 4:
            zig += [(x + 2.5 - 2.5*np.cos(q), ye - sg*2 + sg*2.5*np.sin(q)) for q in np.linspace(0, np.pi, 9)]
            x += 5
        up = not up
    zig += [(52, 21.5), (58, 21.5)]
    q = h(m(zig))
    ax.plot(q[:, 0], q[:, 1], color=INK, lw=12.5, solid_joinstyle="round", solid_capstyle="round", zorder=z())
    ax.plot(q[:, 0], q[:, 1], color=ORANGE, lw=9, solid_joinstyle="round", solid_capstyle="round", zorder=z())
n = 160
th = np.linspace(0, 2*np.pi, n, endpoint=False)
teeth = np.where(np.abs(np.cos(th)) > .72, 1.1*np.sign(np.sin(th*26)), 0)
shape(h(np.c_[75 + (17.5+teeth)*np.cos(th), 21.5 + (13.8+teeth*.6)*np.sin(th)]), BLACK, 1.5)
shape(h(ring(75, 21.5, 7)), DARK, 1.3)
label(1500, 95, "Printed zigzag springs push\non the knob from both sides", *h((38, 12)), "t", size=15)
label(1960, 95, "Toothed knob hub", *h((80, 12)), "t", size=15)

text(2335, 30, "Proportions read off the video; millimetres are estimates", 13, "right", color="#6d675f")
OUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT, facecolor=PAPER)
print(OUT)
