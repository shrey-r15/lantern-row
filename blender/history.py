"""Inside the History shop. Same local space as the building: x right, y in from the street, z up from the floor."""
from kit import *
SPINES = [(.16, .028, .02), (.02, .055, .045), (.015, .03, .075), (.2, .1, .035), (.055, .03, .018), (.28, .2, .1), (.07, .012, .035), (.03, .03, .032), (.1, .11, .06), (.32, .26, .17)]
# Placeholder names for the picture only: on the website the posters come from the user's own folders.
POSTERS = [('MEDIEVAL', 'BRITAIN', 'coral'), ('THE TUDORS', '1485 – 1603', 'teal_ink'), ('AGE OF SAIL', 'TRADE & EMPIRE', 'ochre_ink'), ('INDUSTRY', 'STEAM & IRON', 'coral')]

def book(B, x, y, z, w, h, d, lean=0., M=None, flat=False):
    """One book standing with its spine towards -y (or lying flat): rounded spine, boards and page block."""
    c = [v * R.uniform(.7, 1.3) for v in R.choice(SPINES)]; T = Matrix.Translation((x, y, z)) @ (M or I) @ Matrix.Rotation(lean, 4, 'Y'); s, t = R.randrange(900), R.randrange(900)
    arc = [(0, .012), (w * .2, .002), (w * .5, -.003), (w * .8, .002), (w, .012)]; P = [(px, py, q) for q in (0, h) for px, py in arc]; e = [.0, .2, .5, .8, .9999]
    F = [(i, i + 1, i + 6, i + 5) for i in range(4)]; U = [[(s + e[i], t + .001), (s + e[i + 1], t + .001), (s + e[i + 1], t + .999), (s + e[i], t + .999)] for i in range(4)]
    k = len(P); P += [(0, d, 0), (w, d, 0), (0, d, h), (w, d, h)]; f = [(s + .01, t + .5)]
    F += [(k, 0, 5, k + 2), (4, k + 1, k + 3, 9)]; U += [[(s + .01, t + .45)] * 4] * 2
    if flat: F += [(5, 6, 7, 8, 9, k + 3, k + 2), (k + 1, 4, 3, 2, 1, 0, k)]; U += [[(s + .01, t + .45)] * 7] * 2
    B.mesh('books', P, F, uv=U, col=c, M=T)
    if not flat: g = .003; B.mesh('pages', [(g, .01, h - .006), (w - g, .01, h - .006), (w - g, d - .004, h - .006), (g, d - .004, h - .006)], [(0, 1, 2, 3)], M=T); B.mesh('books', [(0, .01, h), (g, .01, h), (g, d, h), (0, d, h), (w - g, .01, h), (w, .01, h), (w, d, h), (w - g, d, h)], [(0, 1, 2, 3), (4, 5, 6, 7)], uv=[f * 4] * 2, col=c, M=T)
    else: B.box('pages', .004, w - .004, .014, d + .002, .004, h - .004, 0, M=T)

def shelf(B, x0, x1, y, z, h, d=.24):
    x = x0 + .01
    while x < x1 - .06:
        q = R.random()
        if q < .05: x += R.uniform(.08, .22); continue
        if q < .08 and x < x1 - .4: stack(B, x + .14, y + .13, z, R.choice((3, 4, 5)), .12); x += .32; continue
        n = R.choice((1, 1, 1, 4, 7)); w, bh, bd = R.uniform(.022, .055), h * R.uniform(.62, .9), d * R.uniform(.7, .95); st = R.getstate()
        for _ in range(n):                                     # runs of matching volumes
            if x + w > x1 - .01: break
            if n > 1: st2 = R.getstate(); R.setstate(st); book(B, x, y + .01, z, w, bh, bd); R.setstate(st2)
            else: book(B, x, y + R.uniform(.004, .03), z, w, bh, bd, .1 * (R.random() < .07))
            x += w + .0015

def stack(B, x, y, z, n, w=.16):
    for i in range(n):
        t, l, d = R.uniform(.022, .05), w * R.uniform(1.2, 1.7), w * R.uniform(.9, 1.15); a = R.uniform(-.35, .35)
        # lying flat, spine towards the viewer: thickness is up, length is across
        P = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((-l / 2, -d / 2, t)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); book(B, x, y, z, t, l, d, M=P, flat=True); z += t

def bookcase(B, x0, x1, y, h, n, d=.3, bays=None):
    """Bookcase standing against a wall behind y+d, facing -y, filled with books."""
    b, m = B.box, 'mahogany'; k = bays or max(1, round((x1 - x0) / 1.15)); b(m, x0, x1, y + d - .02, y + d, 0, h, 0, grain=Z); b(m, x0 - .04, x1 + .04, y - .05, y + d, 0, .16, .012); b(m, x0 - .05, x1 + .05, y - .05, y + d, h - .12, h, .01)
    for i, o in enumerate((.09, .13, .17)): b(m, x0 - o, x1 + o, y - o, y + d, h + i * .045, h + (i + 1) * .045, .012)
    for i in range(k + 1): x = x0 + (x1 - x0) * i / k; b(m, x - .03, x + .03, y - .03, y + d, .16, h - .12, .006); b(m, x - .015, x + .015, y - .042, y, .3, h - .25, .008)
    sh = (h - .32) / n
    for j in range(n):
        z = .2 + j * sh; b(m, x0, x1, y - .01, y + d, z - .03, z, .005); b('brass', x0, x1, y - .013, y - .009, z - .022, z - .008, .001)
        for i in range(k): p = x0 + (x1 - x0) * i / k + .03; shelf(B, p, p + (x1 - x0) / k - .06, y, z, sh - .04, d - .04)

def icon(B, kind, s, m, y):
    """Flat printed picture for a poster, drawn from polygons in a unit square."""
    lay = iter(range(99)); d = lambda: y - next(lay) * .00012               # each shape a hair in front of the last
    def P(*p): e = d(); B.quad(m, *[(a * s, e, b * s) for a, b in p])
    r = lambda x0, x1, z0, z1: P((x0, z0), (x1, z0), (x1, z1), (x0, z1))
    if kind == 0:                                              # castle
        r(-.42, .42, -.4, .02); [r(x, x + .1, .02, .1) for x in (-.24, -.05, .14)]
        for x in (-.42, .24): r(x, x + .18, .02, .3); [r(x + i * .07, x + i * .07 + .04, .3, .36) for i in range(3)]
        r(-.004, .004, .1, .5); P((.004, .36), (.24, .43), (.004, .5))
    elif kind == 1:                                            # crown
        r(-.36, .36, -.3, -.17); P((-.36, -.14), (.36, -.14), (.42, .22), (.2, .02), (.0, .34), (-.2, .02), (-.42, .22)); [B.mesh(m, [((x + .05 * math.cos(a * math.tau / 16)) * s, y - .003, (z + .05 * math.sin(a * math.tau / 16)) * s) for a in range(16)], [tuple(range(16))]) for x, z in ((-.42, .27), (0, .4), (.42, .27))]
    elif kind == 2:                                            # ship
        P((-.44, -.16), (-.32, -.36), (.3, -.36), (.46, -.12), (.1, -.2), (-.2, -.2)); r(-.012, .012, -.2, .46); r(-.262, -.242, -.2, .3); r(.25, .27, -.2, .32)
        for x, w, z, h in ((0, .15, -.1, .24), (0, .11, .18, .2), (-.25, .1, -.1, .2), (.26, .1, -.1, .2), (-.25, .07, .13, .13), (.26, .07, .13, .14)): P((x - w, z), (x + w, z), (x + w * .8, z + h), (x - w * .8, z + h))
        P((.3, -.08), (.5, -.04), (.28, .26))
    else:                                                      # mill with smoke
        r(-.44, .44, -.4, -.06); [P((x, -.06), (x + .22, -.06), (x + .22, .1)) for x in (-.44, -.22, 0)]; r(.27, .36, -.06, .34); r(.25, .38, .34, .38)
        [B.mesh(m, [((x + q * math.cos(a * math.tau / 20)) * s, y - .003 - q * .01, (z + q * .7 * math.sin(a * math.tau / 20)) * s) for a in range(20)], [tuple(range(20))]) for x, z, q in ((.26, .43, .05), (.17, .47, .07), (.04, .49, .085))]

def poster(B, x, y, z, w, h, i):
    a, sub, m = POSTERS[i]; T = B.M; B.M = T @ Matrix.Translation((x, y, z)); b = B.box; f = .055
    for q in ((-w / 2 - f, w / 2 + f, -h / 2 - f, -h / 2), (-w / 2 - f, w / 2 + f, h / 2, h / 2 + f), (-w / 2 - f, -w / 2, -h / 2, h / 2), (w / 2, w / 2 + f, -h / 2, h / 2)): b('black', q[0], q[1], -.045, 0, q[2], q[3], .008); 
    for q in ((-w / 2, w / 2, -h / 2, -h / 2 + .012), (-w / 2, w / 2, h / 2 - .012, h / 2), (-w / 2, -w / 2 + .012, -h / 2, h / 2), (w / 2 - .012, w / 2, -h / 2, h / 2)): b('gilt', q[0], q[1], -.035, 0, q[2], q[3], .003)
    B.quad(f'poster{i}' if WEB else 'parchment', (-w / 2, -.012, -h / 2), (w / 2, -.012, -h / 2), (w / 2, -.012, h / 2), (-w / 2, -.012, h / 2), **(dict(uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]]) if WEB else {})); t, u = h / 2 - .06, w / 2 - .06
    if not WEB: B.quad(m, (-u, -.0135, -.1), (u, -.0135, -.1), (u, -.0135, t), (-u, -.0135, t))
    O = B.M; B.M = O @ Matrix.Translation((0, 0, (t - .1) / 2)); WEB or icon(B, i, min(w, h * .55) * .82, 'parchment', -.015); B.M = O
    if not WEB: text(a, min(.15, w * 1.25 / len(a)), B.M @ Matrix.Translation((0, -.0145, -.23)), 'ink', extrude=.0004); text(sub, min(.07, w * .95 / len(sub)), B.M @ Matrix.Translation((0, -.0145, -.36)), 'ink', extrude=.0004, space=1.1)
    if not WEB: B.box('ink', -u * .5, u * .5, -.014, -.0125, -.44, -.436, 0)
    # brass picture light
    B.beam('brass', (0, .0, h / 2 + .12), (0, -.2, h / 2 + .19), .014, .014, .003); B.lathe('brass', [(.028, -.2), (.03, -.19), (.03, .19), (.028, .2)], n=14, M=Matrix.Translation((0, -.21, h / 2 + .18)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    light('AREA', (0, -.2, h / 2 + .13), 7, size=.3, T=B.M, aim=(0, 0, -.1), color=(1., .72, .42)); B.M = T

def globe_stand(B, x, y, r=.36):
    b = B.lathe; c = .86
    b('mahogany', [(.05, .12), (.035, .2), (.06, .28), (.03, .36), (.045, .42)], (x, y, 0), 18)
    for a in range(3): t = a * math.tau / 3; B.beam('mahogany', (x, y, .24), (x + .3 * math.cos(t), y + .3 * math.sin(t), .02), .045, .045, .01)
    n = 48; ring = lambda R0, R1, h: [(R0, -h), (R1, -h), (R1, h), (R0, h), (R0, -h)]
    b('mahogany', ring(r + .03, r + .12, .016), (x, y, c), n, .004)
    for a in range(4): t = a * math.pi / 2 + .78; B.beam('mahogany', (x + (r + .08) * math.cos(t), y + (r + .08) * math.sin(t), c), (x + .05 * math.cos(t), y + .05 * math.sin(t), .4), .028, .028, .006)
    b('brass', ring(r + .012, r + .03, .006), n=n, M=Matrix.Translation((x, y, c)) @ Matrix.Rotation(math.radians(23), 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=B.M @ Vector((x, y, c))); o = bpy.context.object; o.scale = (r,) * 3; o.rotation_euler = (.2, .4, 1.9); o.data.materials.append(get('globe')); o.data.shade_smooth()

def fireplace(B, c, y):
    """Stone chimneypiece with a burning log fire. y = wall face."""
    b = B.box
    for q in (-1, 1): a, e = sorted((c + q * .62, c + q * .95)); b('marble', a, e, y - .22, y, 0, 1.18, .012); b('marble', a - .03, e + .03, y - .26, y, 0, .16, .012); b('marble', a + .06, e - .06, y - .24, y, .28, 1.0, .015); b('marble', a - .03, e + .03, y - .27, y, 1.08, 1.18, .015)
    b('marble', c - .95, c + .95, y - .24, y, 1.18, 1.42, .012); b('marble', c - .55, c + .55, y - .265, y, 1.23, 1.37, .015); b('marble', c - 1.05, c + 1.05, y - .36, y, 1.42, 1.5, .02); b('mahogany', c - 1.1, c + 1.1, y - .4, y, 1.5, 1.55, .01)
    b('darkstone', c - 1.15, c + 1.15, y - .75, y + .4, -.02, .05, .012)
    x0, x1, y1, h = c - .62, c + .62, y + .29, 1.18; q = B.quad
    q('firebrick', (x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)); q('firebrick', (x0, y - .1, 0), (x0, y1, 0), (x0, y1, h), (x0, y - .1, h)); q('firebrick', (x1, y1, 0), (x1, y - .1, 0), (x1, y - .1, h), (x1, y1, h)); q('soot', (x0, y, h), (x0, y1, h), (x1, y1, h), (x1, y, h))
    for i in range(9): x = c - .36 + i * .09; b('iron', x - .01, x + .01, y - .02, y + .25, .2, .222, .003); b('iron', x - .008, x + .008, y - .04, y - .02, .1, .36, .003)
    for x in (c - .42, c + .42): b('iron', x - .02, x + .02, y - .05, y - .01, .05, .5, .006); B.lathe('brass', [(0, -.035), (.035, 0), (0, .04)], (x, y - .03, .53), 14)
    for x, yy, z, r, l, t in ((c, y + .1, .28, .06, .72, .08), (c - .05, y + .2, .29, .065, .66, -.1), (c + .04, y + .14, .4, .055, .6, .3)): B.lathe('embers', [(r * .9, -l / 2), (r, -l / 2 + .02), (r * .94, 0), (r, l / 2 - .02), (r * .9, l / 2)], n=14, M=Matrix.Translation((x, yy, z)) @ Matrix.Rotation(t, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    q('embers', (c - .4, y - .01, .225), (c + .4, y - .01, .225), (c + .4, y + .28, .225), (c - .4, y + .28, .225))
    for i in range(11):                                       # flames
        x, yy, fh, fr, k = c - .3 + i * .06, y + .08 + .1 * R.random(), R.uniform(.22, .5) * (1.15 - abs(i - 5) * .12), R.uniform(.035, .06), 14; ph = R.random() * 6
        P = [(x + fr * math.sin(math.pi * min(1, .12 + t * .88)) ** .8 * (1 - t * .55) * math.cos(a * math.tau / 10) + .05 * t * math.sin(t * 5 + ph), yy + fr * .7 * (1 - t) ** .6 * math.sin(a * math.tau / 10), .33 + fh * t) for t in [j / k for j in range(k + 1)] for a in range(10)]
        F = [(j * 10 + a, j * 10 + (a + 1) % 10, j * 10 + 10 + (a + 1) % 10, j * 10 + 10 + a) for j in range(k) for a in range(10)]; B.mesh('fire', P, F, uv=[[(0, j / k), (0, j / k), (0, (j + 1) / k), (0, (j + 1) / k)] for j in range(k) for a in range(10)])
    light('POINT', (c, y - .02, .55), 110, (1., .46, .16), .16, B.M); light('POINT', (c - .2, y + .1, .4), 30, (1., .36, .1), .1, B.M)

def room(T, w, D):
    B = Batch('room', T); b, q = B.box, B.quad; x0, x1, y1, H = .22, w - .22, D - .3, 3.62
    # shell: floor, ceiling with beams, panelled dado, green plaster, cornice
    q('floor', (x0, 1., .004), (x1, 1., .004), (x1, y1, .004), (x0, y1, .004)); [q('floor', (a, .05, .003), (e, .05, .003), (e, 1.02, .003), (a, 1.02, .003)) for a, e in ((x0, w / 2 - .85), (w / 2 + .85, x1))]
    q('ceiling', (x0, .05, H), (x0, y1, H), (x1, y1, H), (x1, .05, H)); q('plaster_green', (x0, .05, 0), (x0, y1, 0), (x0, y1, H), (x0, .05, H)); q('plaster_green', (x1, y1, 0), (x1, .05, 0), (x1, .05, H), (x1, y1, H))
    q('plaster_green', (x0, .32, 2.97), (x0, .32, H), (x1, .32, H), (x1, .32, 2.97)); b('mahogany', x0, x1, .28, .38, 2.9, 3.06, .01)
    c = w / 2; B.holed('plaster_green', x1, 0, H, [(c - .62, 0, 1.24, 1.18)], .0, x0=x0, y=y1, cuts=(1.03,))
    for i in range(6): y = 1.3 + i * 1.42; b('oak', x0, x1, y - .1, y + .1, H - .2, H, .015)
    b('oak', c - .13, c + .13, .3, y1, H - .27, H - .02, .015)
    for z, o in ((3.44, .05), (3.5, .09), (3.56, .13)): b('mahogany', x0, x1, y1 - o, y1, z, z + .06, .012)
    for a, e in ((x0, c - 1.), (c + 1., x1)):                   # dado panelling either side of the fire
        b('mahogany', a, e, y1 - .03, y1, 0, .98, .004, grain=Z); b('mahogany', a, e, y1 - .06, y1, 0, .16, .01); b('mahogany', a, e, y1 - .08, y1, .96, 1.03, .012); n = 5
        for i in range(n): p, s = a + (e - a) * i / n, (e - a) / n; b('mahogany', p + .07, p + s - .07, y1 - .045, y1, .26, .86, .014, grain=Z); b('mahogany', p + .12, p + s - .12, y1 - .058, y1, .31, .81, .014, grain=Z)
    fireplace(B, c, y1)
    for i, x in enumerate((1.75, 2.9, w - 2.9, w - 1.75)): poster(B, x, y1 - .002, 2.12, .94, 1.5, i)
    # bookcases down both side walls
    S = B.M
    for r, L in ((0, S @ Matrix(((0, -1, 0, x0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))), (1, S @ Matrix(((0, 1, 0, x1), (-1, 0, 0, D), (0, 0, 1, 0), (0, 0, 0, 1))))):
        B.M = L; a, e = (1.5, 7.55) if r == 0 else (1.65, 7.7); bookcase(B, a, e, -.36, 3.0, 8, .34, 5)
        b('brass', a - .1, e + .1, -.52, -.49, 2.62, 2.65, .008); [b('brass', x - .012, x + .012, -.5, -.36, 2.62, 2.65, .004) for x in np.linspace(a + .1, e - .1, 5)]
        for x in np.linspace(a + .6, e - .6, 5): B.beam('brass', (x, -.36, 3.16), (x, -.72, 3.22), .016, .016, .003); B.lathe('brass', [(.075, -.09), (.07, -.05), (.02, 0), (.012, .015)], (x, -.74, 3.21), 16); light('SPOT', (x, -.74, 3.14), 62, size=.03, T=L, aim=(x, -.36, 1.5), spot_size=1.9, spot_blend=.95)
        if r == 0:                                             # library ladder on the rail
            for x in (3.05, 3.5): B.beam('oak', (x, -1.12, 0), (x, -.5, 2.72), .07, .032, .008)
            for i in range(1, 9): t = i / 9; b('oak', 3.05, 3.5, -1.12 + .62 * t - .045, -1.12 + .62 * t + .045, 2.72 * t - .014, 2.72 * t + .014, .005)
    B.M = S
    # reading corner and tables
    U = [[(0, 0), (1, 0), (1, 1), (0, 1)]]; B.mesh('rug', [(c - 1.75, 5.25, .018), (c + 1.75, 5.25, .018), (c + 1.75, 7.85, .018), (c - 1.75, 7.85, .018)], [(0, 1, 2, 3)], uv=U)
    for x in np.arange(c - 1.74, c + 1.74, .022): [b('pages', x, x + .008, a, a + .07, .006, .012, 0) for a in (5.18, 7.85)]
    place('GreenChair_01', S, (c - 1.12, 7.0, .02), 128, 1.02); place('GreenChair_01', S, (c + 1.12, 6.9, .02), -132, 1.02)
    tb = lambda x, y, r, k: place('WoodenTable_01', S, (x, y, 0), r, k)
    tb(c, 3.55, 0, 1.38); th = .55 * 1.38; tx, ty = c, 3.55     # big table: open book, lamp, compass, ship
    place('dutch_ship_medium', S, (tx + .62, ty + .05, th + .075), 24, .031); b('mahogany', tx + .27, tx + .97, ty - .07, ty + .17, th, th + .02, .006)
    place('vintage_oil_lamp', S, (tx - .1, ty + .22, th), 0, .82); light('POINT', (tx - .1, ty + .22, th + .4), 26, (1., .6, .28), .04, S)
    place('seadogs_compass', S, (tx - .12, ty - .24, th), 30, 1.); place('magnifying_glass_01', S, (tx - .4, ty - .26, th + .016), 62, .8)[0].matrix_world @= Matrix.Rotation(math.pi / 2, 4, 'X')
    openbook(B, tx - .62, ty - .02, th, .25); stack(B, tx - 1., ty + .15, th, 5, .19); stack(B, tx + .18, ty - .22, th, 2, .17); b('parchment', tx - .3, tx + .12, ty - .1, ty + .1, th + .001, th + .003, 0)
    globe_stand(B, 2.0, 2.35, .34)
    for x, y, n in ((w - 1.75, 8.1, 7), (w - 2.05, 8.2, 4), (c - 1.9, 7.35, 6), (c + 1.95, 6.55, 5), (x0 + .85, 4.4, 6)): stack(B, x, y, .02, n, .2)
    for r, z in ((.27, .6), ): B.lathe('mahogany', [(.16, .02), (.14, .05), (.03, .1), (.028, z - .06), (.1, z - .02), (r, z - .015), (r, z), (0, z)], (c - .35, 7.1, 0), 32, .004)
    stack(B, c - .43, 7.1, .6, 3, .14); place('brass_candleholders', S, (c - .24, 7.14, .6), 40, .42, only='02'); light('POINT', (c - .24, 7.14, .82), 7, (1., .6, .28), .03, S)
    for x in (w - .72, ): B.lathe('brass', [(.04, 0), (.05, .02), (.015, .05), (.015, .12), (.05, .14)], (x, y1 - .12, 2.5), 14); B.lathe('shade', [(.1, .12), (.065, .3)], (x, y1 - .12, 2.5), 24, cap=False); light('POINT', (x, y1 - .12, 2.7), 24, (1., .68, .4), .05, S)
    place('vintage_grandfather_clock_01', S, (.74, y1 - .27, .12), 0, 1.04); light('SPOT', (1.1, y1 - 1.5, 3.3), 60, size=.06, T=S, aim=(.74, y1 - .3, 1.5), spot_size=.75, spot_blend=.9)
    m = 1.55; place('mantel_clock_01', S, (c, y1 - .2, m + .05), 0, 1.); place('brass_candleholders', S, (c - .72, y1 - .2, m), 0, .62, only='01'); place('antique_ceramic_vase_01', S, (c + .74, y1 - .2, m), 0, .85); place('brass_vase_03', S, (c + .42, y1 - .2, m), 0, 1.1)
    place('fancy_picture_frame_01', S, (c, y1 - .03, 2.42), 0, 2.05)
    b('marble', w - 1.18, w - .82, 7.98, 8.34, 0, 1.08, .012); b('marble', w - 1.22, w - .78, 7.94, 8.38, 1.0, 1.1, .02); b('marble', w - 1.22, w - .78, 7.94, 8.38, 0, .14, .02); place('marble_bust_01', S, (w - 1., 8.16, 1.115), -25, 1.12)
    place('potted_plant_01', S, (x1 - .55, 1.25, 0), 30, 1.)
    # window displays, seen from the street
    for a, e in ((.42, c - .85), (c + .85, w - .42)):
        n = 7
        for i in range(n): x = a + (e - a) * (i + .5) / n; stack(B, x, .62 + R.uniform(-.12, .12), .59, R.choice((2, 3, 4, 6)), .15)
        for i in range(3): x = a + (e - a) * (i + .5) / 3; openbook(B, x, .3, .6, .16, 55)
        light('AREA', ((a + e) / 2, .5, 2.86), 60, size=.6, T=S)
    place('marble_bust_01', S, (1.9, .66, .62), 0, .95); place('antique_ceramic_vase_01', S, (w - 1.5, .66, .6), 0, 1.); place('book_encyclopedia_set_01', S, (w - 3.2, .72, .59), 0, 1.)
    place('Chandelier_03', S, (c, 4.45, H - .24), 0, 1.25); light('POINT', (c, 4.45, H - 1.25), 300, (1., .7, .42), .22, S); light('POINT', (c, 2.1, H - .6), 110, (1., .7, .42), .15, S); B.build()

def openbook(B, x, y, z, s, tilt=0):
    """An open book: two curved page blocks on a leather cover."""
    P = Matrix.Translation((x, y, z + (.012 if not tilt else s * .5))) @ Matrix.Rotation(math.radians(tilt), 4, 'X') @ Matrix.Rotation(.12 * (not tilt), 4, 'Z'); n = 9
    B.box('leather', -s - .008, s + .008, -s * .72, s * .72, -.012, -.002, .003, M=P)
    for q in (-1, 1):
        C = [(q * s * i / n, .035 * (1 - (i / n - .28) ** 2 * 1.6) * min(1, .25 + i / n * 3)) for i in range(n + 1)]; V = [(a, e, h) for e in (-s * .7, s * .7) for a, h in C]
        F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]; B.mesh('pages', V, F if q > 0 else [f[::-1] for f in F], M=P); V = [(a, e, h) for e in (-s * .7, s * .7) for a, h in C + [(q * s, -.002), (0, -.002)]]; k = n + 3; F = [tuple(range(k))[::-1], tuple(range(k, 2 * k))]; B.mesh('pages', V, F if q > 0 else [f[::-1] for f in F], M=P)
        B.quad('pages', (q * s, -s * .7, -.002), (q * s, s * .7, -.002), (q * s, s * .7, C[-1][1]), (q * s, -s * .7, C[-1][1]), M=P)
        for i in range(21):                                    # printed lines that follow the curve of the page
            if i == 0 and q < 0: continue
            e = s * (.58 - i * .056); l = n - 1 if R.random() < .85 else n // 2 + 1; L = C[1:l + 1]; V = [(a, e + o, h + .0007) for o in (-.0011, .0011) for a, h in L]; k = len(L)
            F = [(j, j + 1, k + 1 + j, k + j) for j in range(k - 1)]; B.mesh('ink', V, F if q > 0 else [f[::-1] for f in F], M=P)
