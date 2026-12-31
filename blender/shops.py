"""Inside Land Economy, AI and Projects. Same local space as the building: x right, y in from the street, z up from the floor."""
from kit import *
import history
from history import bookcase, globe_stand, openbook, poster, shelf, stack
cos, sin, tau = math.cos, math.sin, math.tau
W, D, H, X0, X1, Y1, C = 8.5, 8.5, 3.62, .22, 8.28, 8.2, 4.25
SIDE = (Matrix(((0, -1, 0, X0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))), Matrix(((0, 1, 0, X1), (-1, 0, 0, D), (0, 0, 1, 0), (0, 0, 0, 1))))      # along a side wall, facing -y into the room

# ---------- small parts ----------
def rod(B, m, a, b, r, n=8, r2=None):
    a, b = Vector(a), Vector(b); l = (b - a).length; B.lathe(m, [(0, 0), (r, 0), (r2 or r, l), (0, l)], n=n, M=Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(), cap=False)
def ball(B, m, p, r, n=12, k=7, squash=1.): B.lathe(m, [(r * sin(math.pi * i / k), -r * squash * cos(math.pi * i / k)) for i in range(k + 1)], p, n, cap=False)
def disc(B, m, p, r, t, n=20, axis='Y'):
    """Flat round thing whose face looks along -y (or up)."""
    M = Matrix.Translation(p) @ (Matrix.Rotation(math.pi / 2, 4, 'X') if axis == 'Y' else I); B.lathe(m, [(0, 0), (r, 0), (r, t), (0, t)], n=n, M=M, cap=False)
def ring(B, m, p, r, w, n=24, M=I): B.lathe(m, [(r - w, -w / 2), (r, -w / 2), (r, w / 2), (r - w, w / 2), (r - w, -w / 2)], n=n, M=Matrix.Translation(p) @ M, cap=False)
def gear(B, m, p, r, n, t, M=I, hub='brass'):
    P = []; h = min(.16 * r, .03)
    for i in range(n * 4): a = i * tau / (n * 4); q = r if i % 4 in (1, 2) else r - h; P.append((q * cos(a), q * sin(a)))
    k = len(P); T = Matrix.Translation(p) @ M; inner = [(.68 * r * cos(i * tau / k), .68 * r * sin(i * tau / k)) for i in range(k)]
    V = [(x, y, z) for z in (0, t) for x, y in P] + [(x, y, z) for z in (0, t) for x, y in inner]; f = []
    for i in range(k): j = (i + 1) % k; f += [(i, j, k + j, k + i), (k + i, k + j, 3 * k + j, 3 * k + i), (j, i, 2 * k + i, 2 * k + j), (2 * k + j, 2 * k + i, 3 * k + i, 3 * k + j)]
    B.mesh(m, V, f, M=T)
    for i in range(5): B.box(m, 0, .72 * r, -.065 * r, .065 * r, .15 * t, .85 * t, 0, M=T @ Matrix.Rotation(i * tau / 5, 4, 'Z'))
    B.lathe(hub, [(0, -.3 * t), (.16 * r, -.3 * t), (.16 * r, 1.4 * t), (.06 * r, 1.6 * t), (0, 1.6 * t)], n=14, M=T, cap=False)
def legs(B, m, x0, x1, y0, y1, h, r=.045):
    for x in (x0, x1):
        for y in (y0, y1): B.lathe(m, [(r * .7, 0), (r, .05), (r * .6, .1), (r * .75, h * .45), (r * 1.15, h * .7), (r * .7, h * .75), (r * 1.2, h * .8), (r * 1.2, h)], (x, y, 0), 14)
def table(B, x0, x1, y0, y1, h, m='mahogany', top=.045):
    B.box(m, x0, x1, y0, y1, h - top, h, .012); B.box(m, x0 + .06, x1 - .06, y0 + .06, y1 - .06, h - top - .1, h - top, .006); legs(B, m, x0 + .13, x1 - .13, y0 + .13, y1 - .13, h - top - .02)
def pendant(B, x, y, z, m, power=90, r=.24, color=(1., .72, .42)):
    """Enamel lampshade on a brass rod."""
    B.lathe('brass', [(.075, H - .03), (.07, H - .055), (.012, H - .07), (.012, z + .2), (.04, z + .18), (.05, z + .1)], (x, y, 0), 12, cap=False); B.lathe(m, [(r, z - .07), (r * .97, z - .055), (r * .62, z + .06), (.06, z + .13), (.045, z + .15)], (x, y, 0), 28, cap=False)
    B.lathe('shade', [(.05, z + .125), (r * .6, z + .052), (r * .95, z - .062)], (x, y, 0), 28, cap=False); ball(B, 'bulb', (x, y, z + .02), .04, 10, 5); light('SPOT', (x, y, z - .02), power, color, .07, B.M, aim=(x, y, 0), spot_size=2.5, spot_blend=.8); light('POINT', (x, y, z - .1), power * .22, color, .1, B.M)
def sconce(B, x, y, z, power=24):
    B.lathe('brass', [(.04, 0), (.05, .02), (.015, .05), (.015, .12), (.05, .14)], (x, y, z), 14); B.lathe('shade', [(.1, .12), (.065, .3)], (x, y, z), 24, cap=False); light('POINT', (x, y - .02, z + .2), power, (1., .68, .4), .05, B.M)
def roll(B, p, l, r, d=(1, 0, 0), m='pages', tie=True):
    """A rolled plan with its spiral end."""
    p, d = Vector(p), Vector(d).normalized(); rod(B, m, p, p + d * l, r, 12); rod(B, 'ink', p - d * .0008, p + d * (l + .0008), r * .32, 8)
    if tie: rod(B, 'oxblood', p + d * l * .47, p + d * (l * .47 + .014), r * 1.03, 12)
def chest(B, x0, x1, y0, y1, h, n, cols=1, m='mahogany'):
    """Plan chest: wide shallow drawers with cup handles, front at y0."""
    b = B.box; b(m, x0, x1, y0, y1, .08, h - .03, .006); b(m, x0 - .03, x1 + .03, y0 - .03, y1, h - .03, h, .01); b(m, x0 - .02, x1 + .02, y0 - .02, y1, 0, .09, .01); dh = (h - .15) / n
    for c in range(cols):
        a, e = x0 + (x1 - x0) * c / cols, x0 + (x1 - x0) * (c + 1) / cols
        for i in range(n):
            z = .11 + i * dh; b(m, a + .035, e - .035, y0 - .014, y0, z, z + dh - .016, .005)
            for f in (.22, .78) if e - a > .8 else (.5,): x = a + (e - a) * f; b('brass', x - .05, x + .05, y0 - .034, y0 - .014, z + dh * .5 - .012, z + dh * .5 + .008, .006); b('parchment', x - .035, x + .035, y0 - .017, y0 - .013, z + dh * .5 + .014, z + dh * .5 + .03, 0)

def shell(B, wall, trim, floor, ceil='ceiling', beam='oak', gap=.9, dado=None, high=.98):
    b, q = B.box, B.quad; q(floor, (X0, 1., .004), (X1, 1., .004), (X1, Y1, .004), (X0, Y1, .004)); [q(floor, (a, .05, .003), (e, .05, .003), (e, 1.02, .003), (a, 1.02, .003)) for a, e in ((X0, C - .85), (C + .85, X1))]
    q(ceil, (X0, .05, H), (X0, Y1, H), (X1, Y1, H), (X1, .05, H)); q(wall, (X0, .05, 0), (X0, Y1, 0), (X0, Y1, H), (X0, .05, H)); q(wall, (X1, Y1, 0), (X1, .05, 0), (X1, .05, H), (X1, Y1, H))
    q(wall, (X0, .32, 2.97), (X0, .32, H), (X1, .32, H), (X1, .32, 2.97)); b(trim, X0, X1, .28, .38, 2.9, 3.06, .01); [q(wall, (X0, Y1, a), (X1, Y1, a), (X1, Y1, e), (X0, Y1, e)) for a, e in ((0, 1.03), (1.03, H))]
    for i in range(5): y = 1.4 + i * 1.45; b(beam, X0, X1, y - .1, y + .1, H - .2, H, .015)
    b(beam, C - .13, C + .13, .3, Y1, H - .27, H - .02, .015)
    for z, o in ((3.44, .05), (3.5, .09), (3.56, .13)): b(trim, X0, X1, Y1 - o, Y1, z, z + .06, .012)
    m = dado or trim
    for a, e in ((X0, C - gap), (C + gap, X1)):
        b(m, a, e, Y1 - .03, Y1, 0, high, .004, grain=Z); b(m, a, e, Y1 - .06, Y1, 0, .16, .01); b(m, a, e, Y1 - .08, Y1, high - .02, high + .05, .012); n = 5
        for i in range(n): p, s = a + (e - a) * i / n, (e - a) / n; b(m, p + .07, p + s - .07, Y1 - .045, Y1, .26, high - .12, .014, grain=Z); b(m, p + .12, p + s - .12, Y1 - .058, Y1, .31, high - .17, .014, grain=Z)
    for i, x in enumerate((1.75, 2.9, W - 2.9, W - 1.75)): poster(B, x, Y1 - .002, 2.12, .94, 1.5, i)
    for a, e in ((.42, C - .85), (C + .85, W - .42)): light('AREA', ((a + e) / 2, .5, 2.86), 55, size=.6, T=B.M)
def shelflights(B, a, e, T, n=4, power=62):
    for x in np.linspace(a + .6, e - .6, n): B.beam('brass', (x, -.36, 3.16), (x, -.72, 3.22), .016, .016, .003); B.lathe('brass', [(.075, -.09), (.07, -.05), (.02, 0), (.012, .015)], (x, -.74, 3.21), 16); light('SPOT', (x, -.74, 3.14), power, size=.03, T=T, aim=(x, -.36, 1.4), spot_size=1.9, spot_blend=.95)

# ---------- Land Economy: a surveyor's map room ----------
HOUSES = [(-12.5, -4, a, e, h) for a, e, h in ((-10, -2.2, 8.8), (-2.2, 5, 8.8), (5, 14, 9.7), (14, 20, 9), (20, 28.5, 9.7), (28.5, 35, 8.8))] + [(4, 12.5, a, e, h) for a, e, h in ((-10, -2.5, 8.8), (-2.5, 4, 8.8), (4, 10, 8.9), (10, 18.5, 9.7), (18.5, 24.5, 8.8), (24.5, 33, 9.7))] \
    + [(-25.5, -17, a, e, h) for a, e, h in ((42, 50, 11.6), (50, 57.5, 8.8), (57.5, 66, 8.8), (66, 74, 11.6))] + [(17, 25.5, a, e, h) for a, e, h in ((42, 50, 11.6), (50, 58, 8.8), (58, 66, 8.8), (66, 74, 8.8))]
ACROSS = [(-17, -4, 35, 42, 8.8), (4, 17, 35, 42, 8.8), (-17, -8.8, 74, 82, 11.6), (8.8, 17, 74, 82, 8.8)]
def tiny_town(B, x, y, z, k):
    """The architect's model on the table is Lantern Row itself: the street, the square, the church and the fountain."""
    T = B.M; B.M = T @ Matrix.Translation((x, y, z)) @ Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Scale(k, 4) @ Matrix.Translation((0, -38, 0)); b = B.box
    b('green', -28, 28, -13, 90, -.9, 0, .2); b('parchment', -4, 4, -10, 42, 0, .12, 0); b('grey', -2.5, 2.5, -10, 42, 0, .2, 0); b('grey', -17, 17, 42, 74, 0, .16, 0)
    for i, (a, e, c, d, h) in enumerate(HOUSES + ACROSS):
        g = .1; a, e, c, d = a + g, e - g, c + g, d - g; r = 3. + i % 3 * .3; m = ('pages', 'parchment', 'white')[i % 3]; p = 'oxblood' if i % 2 else 'grey'; al = i < len(HOUSES); b(m, a, e, c, d, 0, h, 0)
        P = [(a - .3, c, h), (e + .3, c, h), (e + .3, d, h), (a - .3, d, h), ((a + e) / 2, c, h + r), ((a + e) / 2, d, h + r)] if al else [(a, c - .3, h), (e, c - .3, h), (e, d + .3, h), (a, d + .3, h), (a, (c + d) / 2, h + r), (e, (c + d) / 2, h + r)]
        B.mesh(p, P, [(3, 0, 4, 5), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5)] if al else [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]); b(m, (a + e) / 2 - .5, (a + e) / 2 + .5, c + .6, c + 1.6, h + r - 1.2, h + r + 1.4, 0)
        for l in range(3):                                      # rows of little windows on the two long sides
            for q in range(3):
                f = (q + .5) / 3; u = 1. + l * 2.9
                for s in (0, 1): w = (e + .02 if s else a - .02) if al else (d + .02 if s else c - .02); o = (c + (d - c) * f) if al else (a + (e - a) * f); V = [(w, o - .5, u), (w, o + .5, u), (w, o + .5, u + 1.5), (w, o - .5, u + 1.5)] if al else [(o + .5, w, u), (o - .5, w, u), (o - .5, w, u + 1.5), (o + .5, w, u + 1.5)]; B.quad('ink', *(V if s else V[::-1]))
    b('pages', -2.9, 2.9, 74.6, 80.4, 0, 17, .15); B.mesh('grey', [(-2.9, 74.6, 17), (2.9, 74.6, 17), (2.9, 80.4, 17), (-2.9, 80.4, 17), (0, 77.5, 27)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); b('pages', -6, 6, 78.2, 89, 0, 6.8, 0); B.mesh('grey', [(-6.3, 78.2, 6.8), (6.3, 78.2, 6.8), (6.3, 89, 6.8), (-6.3, 89, 6.8), (0, 78.2, 11.6), (0, 89, 11.6)], [(3, 0, 4, 5), (1, 2, 5, 4), (0, 1, 4), (2, 3, 5)]); disc(B, 'brass', (0, 74.6, 10.4), 1.2, .15, 16)
    B.lathe('white', [(4.3, 0), (4.3, .4), (3.4, .5), (3.4, 1.3), (1.2, 1.35), (1.1, 2.9), (0, 2.9)], (0, 57, .16), 8, cap=False); rod(B, 'brass', (0, 57, 3), (0, 57, 5.4), .5, 8, .25)
    for p in ((-12, 64), (11.6, 62), (-22, -6), (-20, 12), (-19, 24), (20, 2), (21, 15), (19, 28), (-23, 33), (23, 34), (-12, 87), (13, 87), (22, 86)): rod(B, 'oak', (*p, 0), (*p, 2.2), .3, 6); ball(B, 'moss', (*p, 4.), 2.3, 9, 5)
    B.M = T
def theodolite(B, x, y):
    for a in range(3): t = a * tau / 3 + .4; rod(B, 'oak', (x + .42 * cos(t), y + .42 * sin(t), 0), (x + .05 * cos(t), y + .05 * sin(t), 1.22), .016, 8, .024); rod(B, 'brass', (x + .42 * cos(t), y + .42 * sin(t), 0), (x + .4 * cos(t), y + .4 * sin(t), .07), .017, 8)
    T = B.M; B.M = T @ Matrix.Translation((x, y, 1.2)) @ Matrix.Rotation(.7, 4, 'Z'); B.lathe('brass', [(.09, 0), (.1, .015), (.1, .035), (.05, .045), (.05, .07), (.11, .08), (.11, .1), (.03, .11), (.03, .14)], n=24)
    for s in (-1, 1): B.beam('brass', (s * .07, 0, .12), (s * .07, 0, .3), .03, .014, .003)
    B.box('brass', -.085, .085, -.018, .018, .115, .135, .004); rod(B, 'brass', (-.085, 0, .29), (.085, 0, .29), .012, 10); ring(B, 'brass', (.05, 0, .29), .085, .012, 28, Matrix.Rotation(math.pi / 2, 4, 'Y')); rod(B, 'brass', (0, .15, .27), (0, -.1, .305), .02, 14); rod(B, 'black', (0, -.1, .305), (0, -.18, .316), .028, 14); rod(B, 'black', (0, .15, .27), (0, .19, .264), .014, 12); B.M = T
def land(S):
    B = Batch('room', S); b = B.box; shell(B, 'plaster_ochre', 'mahogany', 'parquet')
    chest(B, C - .76, C + .76, Y1 - .72, Y1, .96, 7); U = [[(0, 0), (1, 0), (1, 1), (0, 1)]]          # plan chest under the estate map
    b('gilt', C - .74, C + .74, Y1 - .035, Y1, 1.52, 2.78, .012); b('black', C - .69, C + .69, Y1 - .04, Y1 - .03, 1.57, 2.73, 0); B.mesh('estate', [(C - .67, Y1 - .042, 1.59), (C + .67, Y1 - .042, 1.59), (C + .67, Y1 - .042, 2.71), (C - .67, Y1 - .042, 2.71)], [(0, 1, 2, 3)], uv=U)
    rod(B, 'brass', (C - .32, Y1 - .22, 2.95), (C + .32, Y1 - .22, 2.95), .028, 12); B.beam('brass', (C, Y1, 2.9), (C, Y1 - .2, 2.96), .014, .014, .003); light('AREA', (C, Y1 - .24, 2.9), 14, (1., .74, .44), .4, S, aim=(C, Y1, 2.1))
    place('vintage_oil_lamp', S, (C - .5, Y1 - .4, .96), 0, .82); light('POINT', (C - .5, Y1 - .42, 1.36), 22, (1., .6, .28), .04, S); place('brass_vase_03', S, (C + .56, Y1 - .3, .96), 0, 1.15)
    for i, (l, r, a) in enumerate(((.7, .035, .1), (.62, .028, -.12), (.66, .03, .02))): roll(B, (C - .25 + i * .04, Y1 - .5 + i * .085, .96 + r), l, r, (cos(a), sin(a), 0))
    T = B.M; B.M = S @ SIDE[0]; bookcase(B, 1.5, 5.6, -.36, 3.0, 8, .34, 4); shelflights(B, 1.5, 5.6, B.M, 4)      # books on the left
    B.M = S @ SIDE[1]; a, e, n, k = 1.35, 5.95, 14, 5; chest(B, a, e, -.5, 0, .92, 5, 4); b('mahogany', a, e, -.03, 0, .92, 2.72, 0, grain=Z); s = (e - a) / n; hh = 1.72 / k     # pigeonholes of rolled plans on the right
    for i in range(n + 1): b('mahogany', a + i * s - .011, a + i * s + .011, -.42, -.03, .92, 2.68, .003)
    for j in range(k + 1): b('mahogany', a, e, -.42, -.03, .94 + j * hh - .011, .94 + j * hh + .011, .003)
    b('mahogany', a - .05, e + .05, -.46, 0, 2.68, 2.78, .012); b('mahogany', a - .09, e + .09, -.5, 0, 2.78, 2.83, .012)
    for i in range(n):
        for j in range(k):
            x, z = a + (i + .5) * s, .95 + j * hh; b('brass', x - .03, x + .03, -.425, -.42, .94 + (j + 1) * hh - .008, .94 + (j + 1) * hh + .008, 0)
            for (dx, dz) in ((-.085, 0), (0, 0), (.085, 0), (-.043, .075), (.043, .075), (0, .15))[:R.choice((0, 2, 3, 4, 5, 6, 6))]: r = R.uniform(.031, .041); roll(B, (x + dx, -.42 - R.uniform(.0, .06), z + dz + .042), .36, r, (0, 1, 0), R.choice(('pages', 'parchment', 'pages', 'blueprint')), False)
    shelflights(B, a, e, B.M, 4, 70); B.M = T
    table(B, C - 1.42, C + 1.42, 3.42, 4.98, .8); tiny_town(B, C, 4.2, .84, 1 / 40.)                 # the town in miniature
    for x in (C - .72, C + .72): pendant(B, x, 4.2, 2.22, 'green', 120)
    place('magnifying_glass_01', S, (C - 1.05, 3.52, .816), 62, .8)[0].matrix_world @= Matrix.Rotation(math.pi / 2, 4, 'X'); theodolite(B, 1.55, 2.05); globe_stand(B, 1.3, 6.55, .34)
    for i in range(8): b('door_red' if i % 2 else 'white', 1.02, 1.09, Y1 - .16, Y1 - .13, .02 + i * .3, .32 + i * .3, .002)      # surveying staff
    # drawing desk with a plan being inked
    E = S @ Matrix.Translation((6.5, 6.2, 0)) @ Matrix.Rotation(math.radians(28), 4, 'Z'); B.M = E @ Matrix.Translation((0, 0, .98)) @ Matrix.Rotation(math.radians(17), 4, 'X'); b('oak', -.7, .7, -.45, .45, -.03, 0, .008); b('oak', -.7, .7, -.47, -.45, -.03, .025, .004); b('pages', -.55, .5, -.36, .34, .001, .003, 0)
    P = lambda x0, x1, y0, y1: B.quad('ink', (x0, y0, .0037), (x1, y0, .0037), (x1, y1, .0037), (x0, y1, .0037))
    for q in ((-.45, .4, -.28), (-.45, .4, .26), (-.45, -.05, .02), (.1, .4, -.05)): P(q[0], q[1], q[2], q[2] + .005)
    for q in ((-.45, -.28, .265), (.4, -.28, .265), (-.05, -.28, .1), (.1, -.28, -.05), (.1, .1, .265)): P(q[0], q[0] + .005, q[1], q[2])
    for i in range(9): P(-.42 + i * .035, -.418 + i * .035, .03, .25)
    b('mahogany', -.3, .62, -.13, -.085, .004, .009, .001); B.beam('brass', (.2, .0, .012), (.29, .2, .012), .008, .008, 0); B.M = E
    for x in (-.55, .55): b('oak', x - .03, x + .03, -.03, .03, .1, .97, .005); b('oak', x - .035, x + .035, -.36, .36, 0, .09, .008); B.beam('oak', (x, -.3, .06), (x, 0, .55), .04, .03, .004)
    b('oak', -.55, .55, -.02, .02, .28, .34, .004); B.M = S; B.lathe('oak', [(.2, .62), (.21, .64), (.21, .66), (.2, .68), (0, .68)], (6.95, 5.45, 0), 24, .003); [rod(B, 'oak', (6.95 + .2 * cos(t), 5.45 + .2 * sin(t), 0), (6.95 + .11 * cos(t), 5.45 + .11 * sin(t), .63), .016) for t in (.4, 1.97, 3.54, 5.11)]
    place('GreenChair_01', S, (2.75, 6.75, 0), 150, 1.02); place('potted_plant_01', S, (X1 - .5, 1.35, 0), 30, 1.); [stack(B, x, y, .01, n, .2) for x, y, n in ((2.2, 7.6, 6), (.95, 5.95, 4), (5.35, 7.75, 5))]; sconce(B, .62, Y1 - .12, 2.3)
    place('wine_barrel_01', S, (5.2, 6.95, 0), 0, .62); [roll(B, (5.2 + .12 * cos(i * 1.1), 6.95 + .12 * sin(i * 1.1), .3), .75, R.uniform(.024, .034), (.16 * cos(i * 1.1), .16 * sin(i * 1.1), 1), R.choice(('pages', 'parchment', 'blueprint'))) for i in range(7)]
    for i in range(4):                                          # window: little houses, plans and open books
        x = .85 + i * .72; g = Matrix.Translation((x, .6 + .1 * (i % 2), .59)); m = ('pages', 'parchment', 'white', 'pages')[i]; hh = .3 + .08 * (i % 3); b(m, -.16, .16, -.13, .13, 0, hh, .002, M=g); B.mesh(('oxblood', 'grey')[i % 2], [(-.19, -.15, hh), (.19, -.15, hh), (.19, .15, hh), (-.19, .15, hh), (-.19, 0, hh + .16), (.19, 0, hh + .16)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], M=g)
        for u in (-.09, 0, .09): [b('shade', u - .022, u + .022, -.1325, -.13, v, v + .06, 0, M=g) for v in np.arange(.06, hh - .06, .1)]
    for x in (5.5, 6.3, 7.1): openbook(B, x, .34, .6, .17, 55); roll(B, (x + .05, .72, .64), .6, .035, (1, .15, 0)); stack(B, x + .35, .62, .59, 3, .15)
    B.build(); light('POINT', (C, 2.0, H - .7), 120, (1., .72, .44), .15, S); light('POINT', (C, 6.4, H - .8), 130, (1., .72, .44), .18, S)

# ---------- AI: a cabinet of thinking machines ----------
def dial(B, x, y, z, r):
    disc(B, 'parchment', (x, y, z), r, .006, 24); B.lathe('brass', [(r, 0), (r, .012), (r + .012, .018), (r + .02, .008), (r + .02, 0)], n=24, M=Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), cap=False); a = R.uniform(.5, 2.6)
    for i in range(9): t = .4 + i * .295; B.beam('ink', (x + .74 * r * cos(t), y - .007, z + .74 * r * sin(t)), (x + .92 * r * cos(t), y - .007, z + .92 * r * sin(t)), .003, .001, 0)
    B.beam('door_red', (x, y - .009, z - .1 * r), (x + .8 * r * cos(a), y - .009, z + .8 * r * sin(a)), .005, .002, 0); disc(B, 'brass', (x, y - .008, z), .08 * r + .003, .006, 10)
def valve(B, x, y, z, k=1., m='valve'):
    """Glass valve with a glowing heart, on a brass cap."""
    B.lathe('brass', [(.024 * k, 0), (.024 * k, .025 * k), (.018 * k, .03 * k)], (x, y, z), 10); B.lathe('glass', [(.018 * k, .03 * k), (.027 * k, .05 * k), (.029 * k, .1 * k), (.02 * k, .135 * k), (0, .145 * k)], (x, y, z), 10, cap=False); rod(B, m, (x, y, z + .045 * k), (x, y, z + .105 * k), .0085 * k, 6); rod(B, 'iron', (x - .013 * k, y, z + .04 * k), (x - .013 * k, y, z + .115 * k), .0015 * k, 4); rod(B, 'iron', (x + .013 * k, y, z + .04 * k), (x + .013 * k, y, z + .115 * k), .0015 * k, 4)
def reel(B, x, y, z, r):
    disc(B, 'leather', (x, y - .01, z), r * R.uniform(.6, .85), .02, 28); a = R.random() * 2
    for d in (0, .032): ring(B, 'brass', (x, y - d - .004, z), r, .012, 32, Matrix.Rotation(math.pi / 2, 4, 'X'))
    for i in range(3): t = a + i * tau / 3; B.beam('brass', (x, y - .036, z), (x + r * .97 * cos(t), y - .036, z + r * .97 * sin(t)), .03, .005, .001)
    disc(B, 'brass', (x, y - .036, z), .04, .014, 16); disc(B, 'black', (x, y - .05, z), .016, .012, 6)
def rack(B, x0, x1, y, h, kind):
    """One bay of the machine: walnut case, brass edging and a face full of instruments."""
    b = B.box; m = 'mahogany'; f = y + .03; b(m, x0, x1, f, 0, 0, h, .006, grain=Z); w, c = x1 - x0, (x0 + x1) / 2
    for a, e, u, v in ((x0, x0 + .05, 0, h), (x1 - .05, x1, 0, h), (x0, x1, 0, .12), (x0, x1, h - .07, h)): b(m, a, e, y, f + .01, u, v, .008)
    b('black', x0 + .05, x1 - .05, f - .006, f, .12, h - .07, 0); g = lambda z: b('brass', x0 + .05, x1 - .05, f - .014, f - .004, z - .006, z + .006, .002); [g(z) for z in (.125, .82, 1.5, h - .075)]
    for i in range(12): b('iron', x0 + .1, x1 - .1, f - .012, f - .004, .2 + i * .045, .222 + i * .045, .003)       # louvres
    if kind == 'reels': reel(B, c - w * .24, f - .006, 1.95, w * .2); reel(B, c + w * .24, f - .006, 1.95, w * .2); b('brass', c - .12, c + .12, f - .05, f, 1.58, 1.7, .01); [B.beam('leather', (c + s * w * .4, f - .03, 1.88), (c + s * .1, f - .04, 1.66), .003, .02, 0) for s in (-1, 1)]
    if kind == 'valves':
        for j in range(4):
            z = 1.56 + j * .235; b('brass', x0 + .09, x1 - .09, f - .1, f, z - .012, z, .002); [valve(B, x0 + .16 + i * (w - .32) / 6, f - .055, z, 1.15, R.choice(('valve', 'valve', 'ai_glow'))) for i in range(7)]
    if kind == 'lamps':
        for j in range(9):
            for i in range(11): x, z = x0 + .13 + i * (w - .26) / 10, 1.6 + j * .1; disc(B, 'brass', (x, f - .006, z), .021, .006, 10); s = R.random(); disc(B, 'ai_glow' if s < .42 else 'valve' if s < .55 else 'navy', (x, f - .011, z), .014, .008, 8)
    if kind == 'dials': [dial(B, x0 + w * u, f - .006, z, r) for u, z, r in ((.28, 2.2, .15), (.72, 2.2, .15), (.2, 1.74, .085), (.5, 1.74, .085), (.8, 1.74, .085))]
    n = 9                                                       # switches, keys and patch cords along the desk line
    for i in range(n): x = x0 + .13 + i * (w - .26) / (n - 1); disc(B, 'brass', (x, f - .006, 1.4), .016, .008, 10); B.beam('brass', (x, f - .012, 1.4), (x, f - .05, 1.4 + R.choice((-.022, .022))), .008, .008, .001); disc(B, R.choice(('valve', 'ai_glow', 'black')), (x, f - .006, 1.32), .009, .01, 8); disc(B, 'brass', (x, f - .006, .93), .014, .01, 10); disc(B, 'brass', (x, f - .006, 1.13), .014, .01, 10)
    for _ in range(5):
        i, j = R.randrange(n), R.randrange(n); a, e = (x0 + .13 + q * (w - .26) / (n - 1) for q in (i, j)); P = [Vector((a + (e - a) * t, f - .02 - .07 * sin(math.pi * t), 1.13 - .2 * t - .16 * sin(math.pi * t) * (1 - t * .5))) for t in np.linspace(0, 1, 9)]; m2 = R.choice(('door_red', 'ochre_ink', 'black', 'teal_ink')); [rod(B, m2, p, q, .0065, 6) for p, q in zip(P, P[1:])]
def chess(B, x, y):
    B.lathe('mahogany', [(.24, 0), (.22, .03), (.05, .09), (.04, .3), (.07, .4), (.035, .48), (.05, .62), (.2, .67)], (x, y, 0), 24); b = B.box; b('mahogany', x - .33, x + .33, y - .33, y + .33, .67, .715, .012); s = .066
    for i in range(8):
        for j in range(8): b('pages' if (i + j) % 2 else 'black', x + (i - 4) * s, x + (i - 3) * s, y + (j - 4) * s, y + (j - 3) * s, .715, .7185, 0)
    pr = {'p': .055, 'r': .065, 'n': .075, 'b': .085, 'q': .1, 'k': .11}
    for m, rows in (('white', (('p', 1), ('rnbqkbnr', 0))), ('oxblood', (('p', 6), ('rnbqkbnr', 7)))):
        for row, j in rows:
            for i in range(8):
                t = row[i % len(row)]; h = pr[t]; dj = 2 if (m, t, i) in (('white', 'p', 4), ('white', 'p', 3)) else -2 if (m, t, i) == ('oxblood', 'p', 4) else 0; p = (x + (i - 3.5) * s, y + (j + dj - 3.5) * s, .7185)
                B.lathe(m, [(.02, 0), (.021, .008), (.011, .016), (.008, h * .55), (.014, h * .62), (.007, h * .66), *(((.013, h * .7), (.015, h), (0, h)) if t == 'r' else ((.013, h * .82), (.008, h * .96), (0, h)))], p, 10, cap=False)
def network(B, x, y, z):
    """Layers of glass thoughts joined by brass: a little neural network."""
    L = [(-.72, 4), (-.24, 6), (.24, 6), (.72, 3)]; P = [[Vector((x + dx, y + .3 * cos(i * tau / n + dx * 3), z + .52 + .33 * sin(i * tau / n + dx * 3))) for i in range(n)] for dx, n in L]; B.box('mahogany', x - .95, x + .95, y - .2, y + .2, z, z + .05, .012); B.box('brass', x - .9, x + .9, y - .15, y + .15, z + .05, z + .056, .002)
    for (dx, n), Q in zip(L, P):
        rod(B, 'brass', (x + dx, y, z + .05), (x + dx, y, z + .2), .012, 10); ring(B, 'brass', (x + dx, y, z + .52), .32, .012, 40, Matrix.Rotation(math.pi / 2, 4, 'Y'))
        for p in Q: ball(B, 'glass', p, .062, 16, 9); ball(B, 'ai_glow' if R.random() < .75 else 'valve', p, .03, 10, 6)
    for a, b in zip(P, P[1:]): [rod(B, 'brass', p, q, .0028, 5) for p in a for q in b]
def ai(S):
    B = Batch('room', S); b = B.box; shell(B, 'plaster_navy', 'mahogany', 'blackboards', 'ceiling_navy', 'mahogany')
    for _ in range(420):                                        # gilt stars painted between the beams
        i = R.randrange(6); x, y, r = R.uniform(X0 + .1, X1 - .1), min(Y1 - .2, max(.5, 1.4 + (i - .5) * 1.45 + R.uniform(-.55, .55))), R.choice((.016, .022, .03, .05))
        if abs(x - C) < .2: continue
        q = [(x + (r if k % 2 == 0 else r * .38) * cos(k * tau / 10), y + (r if k % 2 == 0 else r * .38) * sin(k * tau / 10), H - .003) for k in range(10)]; B.mesh('gilt', q[::-1], [tuple(range(10))])
    T = B.M; B.M = S @ SIDE[0]; [rack(B, 1.45 + i * 1.02, 2.45 + i * 1.02, -.55, 2.62, k) for i, k in enumerate(('dials', 'reels', 'lamps', 'valves', 'reels'))]; b('mahogany', 1.4, 6.6, -.6, 0, 2.62, 2.72, .015); b('brass', 1.4, 6.6, -.605, -.595, 2.66, 2.68, .002)
    for i in range(9): x = 1.7 + i * .57; valve(B, x, -.3, 2.72, 2.6, 'valve' if i % 3 else 'ai_glow')
    shelflights(B, 1.5, 6.5, B.M, 5, 95); light('POINT', (3.9, -.95, 1.9), 9, (.2, .66, 1.), .3, B.M); light('POINT', (5, -.8, 1.9), 12, (1., .55, .2), .3, B.M)
    B.M = S @ SIDE[1]; bookcase(B, 1.35, 6.6, -.36, 3.0, 8, .34, 5); shelflights(B, 1.35, 6.6, B.M, 5); B.M = S @ Matrix.Translation((0, Y1, 0))
    rack(B, C - .76, C + .76, -.5, 2.85, 'valves'); b('mahogany', C - .82, C + .82, -.56, 0, 2.85, 2.95, .015); dial(B, C, -.476, 2.62, .11); [valve(B, C + x, -.28, 2.95, 2.4) for x in (-.6, -.3, 0, .3, .6)]; light('POINT', (C, -.8, 2.1), 16, (1., .52, .18), .25, B.M); B.M = T
    U = [[(0, 0), (1, 0), (1, 1), (0, 1)]]; B.mesh('rug_blue', [(C - 1.75, 3.15, .018), (C + 1.75, 3.15, .018), (C + 1.75, 5.75, .018), (C - 1.75, 5.75, .018)], [(0, 1, 2, 3)], uv=U)
    for x in np.arange(C - 1.74, C + 1.74, .022): [b('pages', x, x + .008, a, a + .07, .006, .012, 0) for a in (3.08, 5.75)]
    table(B, C - 1.15, C + 1.15, 4.0, 4.9, .82); network(B, C, 4.45, .82); light('POINT', (C, 4.45, 1.36), 16, (.16, .64, 1.), .2, S); openbook(B, C - .8, 4.12, .82, .13)
    chess(B, 1.95, 6.95); place('GreenChair_01', S, (1.95, 6.2, 0), 180, 1.)
    # the desk terminal: a round screen, keys and a lamp
    E = S @ Matrix.Translation((6.5, 6.6, 0)) @ Matrix.Rotation(math.radians(-38), 4, 'Z'); B.M = E; table(B, -.75, .75, -.4, .4, .76); b('mahogany', -.3, .3, -.02, .36, .76, 1.3, .03, grain=X); B.lathe('brass', [(.2, 0), (.2, .02), (.225, .03), (.235, .0)], n=32, M=Matrix.Translation((0, -.02, 1.06)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), cap=False); disc(B, 'crt', (0, -.018, 1.06), .2, .006, 32)
    for i in range(7): z = 1.17 - i * .036; l = .13 * math.sqrt(max(0, 1 - ((z - 1.06) / .17) ** 2)) + .02; b('ai_glow', -l, -l + 2 * l * R.uniform(.35, 1), -.0265, -.0255, z - .005, z + .005, 0)
    b('mahogany', -.28, .28, -.32, -.08, .76, .8, .012)
    for j in range(4): [B.lathe('pages', [(.0125, 0), (.0125, .012), (0, .013)], (-.225 + i * .045 + j * .01, -.29 + j * .05, .8 + j * .004), 10, cap=False) for i in range(10)]
    for i in range(5): disc(B, 'brass', (-.18 + i * .09, -.02, .815), .013, .02, 10)
    b('pages', .38, .62, -.3, .04, .761, .775, .001); B.M = S; place('vintage_oil_lamp', S, (6.93, 6.12, .76), 0, .82); light('POINT', (6.93, 6.12, 1.16), 20, (1., .6, .28), .04, S); light('POINT', (6.25, 6.28, 1.1), 7, (.2, .7, 1.), .1, S); place('GreenChair_01', S, (5.85, 6.0, 0), 128, 1.)
    globe_stand(B, 1.35, 1.75, .32); place('marble_bust_01', S, (X1 - .5, 1.3, 1.115), -60, 1.12); b('marble', X1 - .68, X1 - .32, 1.12, 1.48, 0, 1.08, .012); b('marble', X1 - .72, X1 - .28, 1.08, 1.52, 1.0, 1.1, .02); b('marble', X1 - .72, X1 - .28, 1.08, 1.52, 0, .14, .02); [stack(B, x, y, .01, n, .2) for x, y, n in ((5.35, 7.8, 6), (7.25, 7.6, 5), (3.2, 7.75, 4))]
    place('lantern_chandelier_01', S, (C, 2.35, H - .27), 0, 1.15); light('POINT', (C, 2.35, H - 1.0), 150, (1., .72, .44), .16, S); [pendant(B, C + x, 4.45, 2.55, 'navy', 85) for x in (-.8, .8)]; place('lantern_chandelier_01', S, (C, 6.5, H - .27), 0, 1.15); light('POINT', (C, 6.5, H - 1.0), 170, (1., .72, .44), .16, S)
    for i in range(6): valve(B, .72 + i * .5, .5 + .1 * (i % 2), .59, 2.9, 'ai_glow' if i % 2 else 'valve')         # window: big valves, gears and books
    for i, x in enumerate((5.45, 6.05, 6.6, 7.3)): r = (.2, .13, .17, .22)[i]; gear(B, 'brass', (x, .55 + .06 * (i % 2), .6 + r), r, (28, 18, 24, 32)[i], .02, Matrix.Rotation(math.pi / 2, 4, 'X')); stack(B, x + .1, .82, .59, 3, .14)
    light('POINT', (1.9, .5, 1.3), 7, (.2, .66, 1.), .15, S); B.build()

# ---------- Projects: the workshop ----------
def crate(B, x, y, z, w, d, h, rz=0.):
    T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z'); n = max(2, round(h / .11)); e = h / n; b = B.box
    for i in range(n): u, v = i * e + .004, (i + 1) * e - .004; [b('crate', *q, u, v, .003, M=T) for q in ((-w / 2, w / 2, -d / 2, -d / 2 + .014), (-w / 2, w / 2, d / 2 - .014, d / 2), (-w / 2, -w / 2 + .014, -d / 2 + .014, d / 2 - .014), (w / 2 - .014, w / 2, -d / 2 + .014, d / 2 - .014))]
    for a in (-1, 1): [b('crate', a * (w / 2 - .03) - .02, a * (w / 2 - .03) + .02, c * (d / 2 + .005) - .008, c * (d / 2 + .005) + .008, 0, h, .003, M=T) for c in (-1, 1)]
    b('crate', -w / 2 + .01, w / 2 - .01, -d / 2 + .01, d / 2 - .01, 0, .012, 0, M=T)
def jar(B, x, y, z, m, r=.045, h=.13): B.lathe('glass', [(r, 0), (r, h * .85), (r * .8, h)], (x, y, z), 14, cap=False); B.lathe(m, [(0, .004), (r * .92, .004), (r * .92, h * R.uniform(.35, .75)), (0, h * .6)], (x, y, z), 14, cap=False); B.lathe('brass', [(r * .86, h), (r * .86, h + .02), (0, h + .022)], (x, y, z), 14, cap=False)
def tools(B, a, e, y):
    """A wall board of hand tools, each on its peg. y = board face."""
    b = B.box; x = a + .1
    def hammer(x, z): b('ash', x - .013, x + .013, y - .04, y - .015, z - .3, z, .006); b('steel', x - .065, x + .055, y - .045, y - .01, z - .035, z + .005, .006)
    def saw(x, z): B.mesh('steel', [(x, y - .02, z), (x + .5, y - .02, z - .02), (x + .5, y - .02, z - .07), (x, y - .02, z - .14)] + [(x, y - .017, z), (x + .5, y - .017, z - .02), (x + .5, y - .017, z - .07), (x, y - .017, z - .14)], [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 7, 6)]); b('ash', x - .12, x + .03, y - .03, y - .008, z - .13, z - .09, .008); b('ash', x - .12, x + .03, y - .03, y - .008, z - .03, z + .01, .008); b('ash', x - .12, x - .085, y - .03, y - .008, z - .13, z + .01, .008)
    def chisel(x, z): rod(B, 'ash', (x, y - .03, z), (x, y - .03, z - .12), .015, 10, .012); b('steel', x - .009, x + .009, y - .033, y - .027, z - .29, z - .12, .001)
    def spanner(x, z, k): b('steel', x - .011 * k, x + .011 * k, y - .024, y - .014, z - .24 * k, z, .003); [ring(B, 'steel', (x, y - .019, u), .03 * k, .012 * k, 12, Matrix.Rotation(math.pi / 2, 4, 'X')) for u in (z, z - .25 * k)]
    def square(x, z): b('ash', x, x + .2, y - .03, y - .01, z - .04, z, .003); b('steel', x, x + .035, y - .024, y - .018, z - .3, z - .04, .001)
    for z, row in ((2.34, 'HsCCCCqHWWWsCCCqHWWWHCCsHH'), (1.86, 'WWWWsHqCCCCCHsHqCCCCsWWHH')):
        x = a + .14
        for t in row:
            wd = {'H': .19, 's': .74, 'C': .085, 'q': .3, 'W': .12}[t]
            if x + wd > e: break
            {'H': lambda: hammer(x, z), 's': lambda: saw(x + .1, z), 'C': lambda: chisel(x, z), 'q': lambda: square(x, z), 'W': lambda: spanner(x, z, R.uniform(.7, 1.1))}[t](); x += wd
def biplane(B, P, s=1.):
    """Model aeroplane: fabric wings on ash ribs, hung from the beams."""
    T = B.M; B.M = T @ P; prof = lambda y: .035 * math.sqrt(max(0, (y + .16) / .32)) * (1 - (y + .16) / .32) * 2.2; b = B.box
    for z, w in ((.17, .95), (-.13, .85)):
        ys = np.linspace(-.16, .16, 9); up, lo = [(y, z + prof(y)) for y in ys], [(y, z - .004) for y in ys]; V = [(x, y, h) for x in (-w, w) for y, h in up + lo]; k = 18; B.mesh('canvas', V, [(i, k + i, k + i + 1, i + 1) for i in range(8)] + [(9 + i + 1, k + 9 + i + 1, k + 9 + i, 9 + i) for i in range(8)] + [tuple(list(range(9)) + list(range(17, 8, -1))), tuple([k + q for q in list(range(9, 18)) + list(range(8, -1, -1))])])
        for x in np.linspace(-w, w, 11): rod(B, 'ash', (x, -.165, z + .003), (x, .165, z + .003), .006, 6)
        rod(B, 'ash', (-w, -.16, z + .008), (w, -.16, z + .008), .009, 8)
    for x in (-.7, -.32, .32, .7): [rod(B, 'ash', (x, y, -.12), (x, y, .18), .007, 6) for y in (-.1, .1)]
    for s_ in (-1, 1): [rod(B, 'steel', (s_ * .7, y, -.12), (s_ * .32, y, .18), .0018, 4) or rod(B, 'steel', (s_ * .7, y, .18), (s_ * .32, y, -.12), .0018, 4) for y in (-.1, .1)]
    B.lathe('canvas', [(.0, -.8), (.03, -.78), (.055, -.5), (.085, -.05), (.092, .28), (.078, .4), (0, .41)], n=14, M=Matrix.Rotation(math.pi / 2, 4, 'X'), cap=False)
    b('canvas', -.32, .32, .62, .8, .015, .025, .004); B.mesh('oxblood', [(-.005, .58, .02), (-.005, .82, .02), (-.005, .82, .24), (-.005, .7, .22), (.005, .58, .02), (.005, .82, .02), (.005, .82, .24), (.005, .7, .22)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    disc(B, 'brass', (0, -.41, 0), .03, .05, 14); B.beam('ash', (-.24, -.45, -.06), (.24, -.45, .06), .04, .012, .005)
    for x in (-.17, .17): ring(B, 'black', (x, -.12, -.3), .085, .03, 20, Matrix.Rotation(math.pi / 2, 4, 'Y')); disc(B, 'ash', (x, -.12, -.3), .02, .02, 8); rod(B, 'ash', (x, -.12, -.3), (x * .5, -.12, -.07), .007, 6); [B.beam('steel', (x, -.12, -.3), (x, -.12 + .07 * cos(t), -.3 + .07 * sin(t)), .004, .004, 0) for t in np.arange(0, tau, tau / 6)]
    rod(B, 'ash', (-.17, -.12, -.3), (.17, -.12, -.3), .006, 6); B.M = T
def stove(B, x, y):
    b = B.lathe; [B.beam('iron', (x + .2 * cos(t), y + .2 * sin(t), .24), (x + .27 * cos(t), y + .27 * sin(t), .02), .05, .035, .008) for t in (.8, 2.35, 3.93, 5.5)]
    b('iron', [(0, .2), (.26, .2), (.3, .24), (.28, .3), (.25, .34), (.27, .6), (.25, .95), (.29, 1.0), (.31, 1.03), (.31, 1.06), (.12, 1.1), (.09, 1.14)], (x, y, 0), 28); b('iron', [(.085, 1.1), (.085, H)], (x, y, 0), 18); [b('iron', [(.085, 0), (.1, .008), (.1, .03), (.085, .038)], (x, y, z), 18, cap=False) for z in (1.6, 2.4, 3.2)]
    b_ = B.box; b_('iron', x - .15, x + .15, y - .3, y - .22, .42, .82, .012); [b_('embers', x - .11, x + .11, y - .304, y - .3, .5 + i * .06, .535 + i * .06, 0) for i in range(4)]; B.quad('embers', (x - .12, y - .3015, .46), (x + .12, y - .3015, .46), (x + .12, y - .3015, .74), (x - .12, y - .3015, .74)); [b_('iron', x - .13, x + .13, y - .315, y - .3, .472 + i * .06, .5 + i * .06, .004) for i in range(5)]; B.lathe('brass', [(0, 0), (.014, .005), (.014, .05), (0, .055)], n=10, M=Matrix.Translation((x + .12, y - .3, .78)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    light('POINT', (x, y - .42, .6), 42, (1., .4, .12), .1, B.M); B.box('darkstone', x - .6, x + .6, y - .75, Y1, -.02, .045, .012)
def frame_house(B, x, y, z):
    """Half-built timber house: studs, joists and rafters, one side already boarded."""
    T = B.M; B.M = T @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(-.25, 4, 'Z'); b = B.box; a, d, h, s = .42, .28, .3, .009
    b('crate', -a - .06, a + .06, -d - .06, d + .06, 0, .015, .003)
    for zz in (.015, h * .52, h): [b('ash', -a, a, q - s, q + s, zz, zz + .014, .001) for q in (-d, d)]; [b('ash', q - s, q + s, -d, d, zz, zz + .014, .001) for q in (-a, a)]
    for u in np.linspace(-a, a, 10): [b('ash', u - .006, u + .006, q - s, q + s, .015, h, .001) for q in (-d, d)]; b('ash', u - .006, u + .006, -d, d, h * .52, h * .52 + .02, 0); [B.beam('ash', (u, q * (d + .04), h - .01), (u, 0, h + .23), .014, .01, .001) for q in (-1, 1)]
    for v in np.linspace(-d, d, 7): [b('ash', q - s, q + s, v - .006, v + .006, .015, h, .001) for q in (-a, a)]
    b('ash', -a - .03, a + .03, -.006, .006, h + .215, h + .24, .001); [b('crate', -a, a * .35, d + s, d + s + .005, .02 + i * .028, .045 + i * .028, 0) for i in range(10)]
    for i in range(6): t = i / 9; B.box('oxblood', -a - .02, a * .1, 0, .055, 0, .005, 0, M=Matrix.Translation((0, d + .05 - t * (d + .04), h - .012 + t * .24)) @ Matrix.Rotation(math.pi - math.atan2(.24, d + .04), 4, 'X'))
    B.M = T
def projects(S):
    B = Batch('room', S); b = B.box; shell(B, 'brick_room', 'plum', 'worn', beam='oak'); stove(B, C, Y1 - .55)
    T = B.M; B.M = S @ SIDE[0]; a, e = 1.5, 6.9                 # the long bench
    b('ash', a, e, -.78, 0, .84, .92, .008); b('oak', a + .05, e - .05, -.7, -.66, .66, .84, .006); b('oak', a, e, -.62, -.04, .2, .24, .006)
    for x in np.linspace(a + .1, e - .1, 5): [b('oak', x - .045, x + .045, y - .045, y + .045, 0, .84, .008) for y in (-.66, -.08)]
    b('green_board', a, e, -.03, 0, 1.15, 2.62, .004); [b('oak', *q, .005) for q in ((a - .03, e + .03, -.045, 0, 2.6, 2.66), (a - .03, e + .03, -.045, 0, 1.11, 1.17))]; tools(B, a, e, -.03); b('oak', a, e, -.26, 0, 1.28, 1.31, .004); [jar(B, x, -.13, 1.31, R.choice(('ochre_ink', 'coral', 'teal_ink', 'parchment', 'plum', 'brass')), R.uniform(.035, .055), R.uniform(.1, .16)) for x in np.arange(a + .12, e - .1, .17)]
    b('oak', a, e, -.3, 0, 2.78, 2.81, .005); x = a + .25
    while x < e - .3: w = R.uniform(.28, .42); crate(B, x, -.16, 2.81, w, .26, R.uniform(.16, .28)); x += w + .06
    b('iron', a + .5, a + .7, -.86, -.7, .92, 1.06, .012); b('iron', a + .5, a + .7, -.98, -.9, .92, 1.06, .012); rod(B, 'steel', (a + .6, -1.12, .97), (a + .6, -.7, .97), .016, 10); rod(B, 'steel', (a + .5, -1.1, .97), (a + .7, -1.1, .97), .007, 8)         # vice
    b('ash', 3.6, 3.85, -.5, -.42, .92, .99, .012); b('steel', 3.7, 3.74, -.485, -.435, .97, 1.03, .003); [b('ash', 2.7 + i * .03, 3.4 + i * .05, -.62 + i * .1, -.56 + i * .1, .92, .94 + i * .012, .003) for i in range(3)]; [B.lathe('pages', [(.012, 0), (.018, .012), (.013, .02)], (3.95 + R.uniform(-.25, .25), -.5 + R.uniform(-.2, .2), .921), 7, cap=False) for _ in range(40)]
    gear(B, 'steel', (4.75, -.4, .925), .13, 24, .022); gear(B, 'brass', (4.98, -.46, .925), .09, 18, .02); gear(B, 'brass', (4.86, -.2, .925), .07, 14, .03); stack(B, 5.6, -.4, .92, 4, .18); place('vintage_oil_lamp', B.M, (6.35, -.35, .92), 0, .82); light('POINT', (6.35, -.37, 1.32), 20, (1., .6, .28), .04, B.M); shelflights(B, a, e, B.M, 5, 75)
    [crate(B, x, -.33, .24, .5, .42, h) for x, h in ((2.1, .3), (2.75, .36), (4.2, .3), (5.5, .34), (6.1, .26))]
    B.M = S @ SIDE[1]; a, e, n = 1.35, 6.5, 4                   # open shelving: crates, plans, paints, books
    for i in range(n + 1): x = a + (e - a) * i / n; [b('oak', x - .03, x + .03, y, y + .05, 0, 2.7, .005) for y in (-.46, -.05)]
    for j, z in enumerate((.2, .78, 1.3, 1.82, 2.34)):
        b('ash', a - .04, e + .04, -.47, 0, z, z + .03, .005)
        for i in range(n):
            p, q = a + (e - a) * i / n + .06, a + (e - a) * (i + 1) / n - .06; k = R.choice(('crates', 'rolls', 'paint', 'books', 'crates', 'jars')) if j else 'crates'; z1 = z + .03
            if k == 'crates': m = R.choice((1, 2)); s = (q - p) / m; [crate(B, p + (u + .5) * s, -.24, z1, s - .06, .38, R.uniform(.24, .38)) for u in range(m)]
            if k == 'rolls': [roll(B, (p + .07 + (u % 7 + (u // 7) * .5) * .13, -.44, z1 + .05 + (u // 7) * .095), .4, R.uniform(.035, .05), (0, 1, 0), R.choice(('blueprint', 'pages', 'parchment')), False) for u in range(17) if u % 7 + (u // 7) * .5 < 7]
            if k == 'paint': [(B.lathe('steel', [(.06, 0), (.06, .13), (.063, .135), (.05, .14)], (p + .08 + u * .145, -.3, z1), 16), B.lathe(R.choice(('coral', 'teal_ink', 'ochre_ink', 'plum', 'navy')), [(.0605, .03), (.0605, .1)], (p + .08 + u * .145, -.3, z1), 16, cap=False)) for u in range(int((q - p) / .145))]
            if k == 'books': shelf(B, p, q, -.44, z1, .4, .26)
            if k == 'jars': [jar(B, p + .07 + u * .14, -.3 + .08 * (u % 2), z1, R.choice(('ochre_ink', 'coral', 'parchment', 'brass')), .05, .17) for u in range(int((q - p) / .14))]
    shelflights(B, a, e, B.M, 4, 66); B.M = T
    table(B, C - 1.3, C + 1.3, 3.75, 4.95, .84, 'ash'); b('blueprint', C - .35, C + .75, 3.9, 4.7, .841, .844, 0)      # table: the drawing and the thing itself
    P = lambda x0, x1, y0, y1: B.quad('pages', (C + .2 + x0, 4.3 + y0, .8447), (C + .2 + x1, 4.3 + y0, .8447), (C + .2 + x1, 4.3 + y1, .8447), (C + .2 + x0, 4.3 + y1, .8447))
    for x0, x1, y in ((-.45, .45, -.3), (-.45, .45, .3), (-.45, 0, .05), (.12, .45, -.04), (-.45, .1, -.35)): P(x0, x1, y, y + .006)
    for x, y0, y1 in ((-.45, -.3, .306), (.45, -.3, .306), (0, -.12, .306), (.12, -.3, -.034), (-.2, .05, .306)): P(x, x + .006, y0, y1)
    [P(x, x + .002, -.38, .38) for x in np.arange(-.5, .52, .1)]; [P(-.52, .52, y, y + .002) for y in np.arange(-.35, .37, .1)]
    frame_house(B, C - .82, 4.4, .84); place('magnifying_glass_01', S, (C + .95, 4.05, .856), 30, .8)[0].matrix_world @= Matrix.Rotation(math.pi / 2, 4, 'X'); stack(B, C + 1.0, 4.65, .84, 4, .17); [rod(B, m, (C + .3 + i * .05, 3.84, .85), (C + .42 + i * .05, 3.86, .85), .004, 6) for i, m in enumerate(('door_red', 'ochre_ink', 'teal_ink'))]
    for x in (C - .75, C + .75): pendant(B, x, 4.35, 2.3, 'black', 125, .27)
    biplane(B, Matrix.Translation((6.1, 5.3, 2.78)) @ Matrix.Rotation(math.radians(38), 4, 'Z') @ Matrix.Rotation(math.radians(-8), 4, 'Y') @ Matrix.Rotation(math.radians(-6), 4, 'X') @ Matrix.Scale(1.05, 4)); [rod(B, 'iron', (6.1 + x, 5.3 + y, 2.96), (6.1 + x, 5.3 + y, H), .0022, 4) for x, y in ((-.35, -.3), (.35, .3))]
    place('standing_chalkboard_01', S, (1.9, 7.0, 0), 28, .98); place('wooden_ladder_02', S, (X1 - .6, 7.45, 0), 20, 1.15); place('wine_barrel_01', S, (3.0, 7.5, 0), 40, .7); [b('ash', *q, .004, M=Matrix.Translation((3.0, 7.5, .35)) @ Matrix.Rotation(.13 * cos(i * 1.3), 4, 'X') @ Matrix.Rotation(.13 * sin(i * 1.3), 4, 'Y')) for i, q in enumerate(((-.02 + .05 * cos(i), .02 + .05 * cos(i), -.015 + .05 * sin(i), .015 + .05 * sin(i), 0, .7 + .1 * (i % 4)) for i in range(8)))]
    for x in (5.95, 7.0):                                       # sawhorses and a plank half cut
        b('ash', x - .04, x + .04, 6.0, 6.75, .62, .7, .006); [B.beam('ash', (x + s * .2, y, 0), (x + s * .02, y + .02, .64), .06, .03, .004) for s in (-1, 1) for y in (6.1, 6.62)]
    b('crate', 5.6, 7.4, 6.18, 6.42, .7, .735, .004); b('crate', 5.75, 7.55, 6.46, 6.6, .7, .73, .004); crate(B, 5.35, 7.55, 0, .55, .42, .36, .2); crate(B, 5.4, 7.58, .36, .42, .34, .26, -.15); B.lathe('ash', [(.2, .5), (.21, .52), (.21, .54), (.2, .56), (0, .56)], (2.75, 5.45, 0), 24, .003); [rod(B, 'ash', (2.75 + .2 * cos(t), 5.45 + .2 * sin(t), 0), (2.75 + .11 * cos(t), 5.45 + .11 * sin(t), .51), .016) for t in (.4, 1.97, 3.54, 5.11)]
    for i in range(3): roll(B, (7.55, 7.0 + i * .02, .0), .9 + .1 * i, .035, (.08 * i - .02, .12, 1), ('blueprint', 'pages', 'blueprint')[i])
    for a, e in ((.5, C - .95), (C + .95, W - .5)):             # window: a string of coloured lanterns over models and gears
        N = 9; Q = [Vector((a + (e - a) * i / N, .42, 2.72 - .22 * sin(math.pi * i / N))) for i in range(N + 1)]; [rod(B, 'iron', p, q, .004, 5) for p, q in zip(Q, Q[1:])]
        for i, p in enumerate(Q[1:-1]): m = ('projects_glow', 'shop_light', 'projects_glow', 'ai_glow')[i % 4]; B.lathe('brass', [(.018, -.01), (.026, -.03), (.026, -.045)], p, 10); B.lathe(m, [(.026, -.045), (.043, -.08), (.043, -.115), (.02, -.15), (0, -.152)][::-1], p, 12, cap=False)
        light('POINT', ((a + e) / 2, .42, 2.3), 9, (1., .4, .55), .2, S)
    place('dutch_ship_medium', S, (1.3, .55, .66), 20, .028); b('mahogany', .95, 1.65, .45, .65, .59, .61, .005); frame_house(B, 2.65, .55, .59)
    for i, x in enumerate((5.5, 6.0, 6.45)): r = (.22, .15, .19)[i]; gear(B, ('brass', 'steel', 'brass')[i], (x, .52 + .05 * (i % 2), .6 + r), r, (30, 20, 26)[i], .024, Matrix.Rotation(math.pi / 2, 4, 'X'))
    stack(B, 7.0, .6, .59, 5, .16); jar(B, 7.4, .5, .59, 'coral', .06, .2); jar(B, 7.6, .62, .59, 'teal_ink', .06, .17); light('POINT', (C, 2.0, H - .75), 130, (1., .7, .42), .15, S); light('POINT', (C, 6.2, H - .75), 120, (1., .7, .42), .18, S); B.build()
ROOMS = {'land': land, 'ai': ai, 'projects': projects}
