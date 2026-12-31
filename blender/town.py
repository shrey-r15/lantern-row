"""The town. Metres, Z up. The street runs along +Y from y=-10 to 42, the square from y=42 to 74.
Every building is modelled facing -y in its own space: x to the viewer's right, y into the building, z up from the pavement."""
from kit import *
import history, shops
import people
import quay as Q
PAVE, HALF, SQ0, SQ1, SQX = .13, 4., 42., 74., 17.
def left(y0): return Matrix(((0, -1, 0, -HALF), (1, 0, 0, y0), (0, 0, 1, PAVE), (0, 0, 0, 1)))        # left of the street, facing +x
def right(y1): return Matrix(((0, 1, 0, HALF), (-1, 0, 0, y1), (0, 0, 1, PAVE), (0, 0, 0, 1)))        # right of the street, facing -x
def far(x0, y=SQ1): return Matrix.Translation((x0, y, PAVE))
def near(x1, y=SQ0): return Matrix(((-1, 0, 0, x1), (0, -1, 0, y), (0, 0, 1, PAVE), (0, 0, 0, 1)))
SHOPS = {'history': ('History', 'oxblood', left(5.)), 'land': ('Land Economy', 'green', left(20.)),
         'ai': ('AI', 'navy', right(18.5)), 'projects': ('Projects', 'plum', right(33.))}

DRAWS = {'land': 10077, 'ai': 9896, 'projects': 10276}     # random numbers each shopfront used in the approved pictures; fixed, so every later window stays lit or dark as approved

# ---------- windows ----------
def window(B, x, z, w, h, lit=None, bars=(2, 2), y=0., frame='white', sill='stone', room=True, arch=False):
    """Sash window with glazing bars, old glass, curtains and a real little room behind it."""
    b, g = B.box, y + .12
    b(sill, x - .09, x + w + .09, y - .09, y + .16, z - .09, z, .01)
    f = .055
    for a in ((x, x + f, z, z + h), (x + w - f, x + w, z, z + h), (x, x + w, z, z + f + .02), (x, x + w, z + h - f, z + h)): b(frame, a[0], a[1], g - .04, g + .05, a[2], a[3])
    b(frame, x, x + w, g - .02, g + .05, z + h * .5 - .025, z + h * .5 + .025)
    for i in range(1, bars[0] + 1): c = x + w * i / (bars[0] + 1); b(frame, c - .011, c + .011, g - .012, g + .02, z, z + h, .003)
    for i in range(bars[1]):
        for k in (0, .5): c = z + h * (k + .5 * (i + 1) / (bars[1] + 1)); b(frame, x, x + w, g - .012, g + .02, c - .011, c + .011, .003)
    B.quad('glass', (x, g, z), (x + w, g, z), (x + w, g, z + h), (x, g, z + h))
    if not room: return
    x0, x1, z0, z1, y0, y1 = x - .3, x + w + .3, z - .5, z + h + .45, y + .2, y + 1.7
    p = 'wallpaper' if lit else 'soot'
    B.quad(p, (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)); B.quad(p, (x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)); B.quad(p, (x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1))
    B.quad(p, (x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)); B.quad('soot', (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0))
    if lit: c = (x0 + x1) / 2 + R.uniform(-.2, .2); B.quad(lit, (c - .28, y + .75, z1 - .03), (c - .28, y + 1.25, z1 - .03), (c + .28, y + 1.25, z1 - .03), (c + .28, y + .75, z1 - .03))
    if lit and R.random() < .5: b('oak', x + w * .3, x + w * .75, y1 - .05, y1, z + h * .45, z + h * .8); b('parchment', x + w * .34, x + w * .71, y1 - .06, y1 - .04, z + h * .49, z + h * .76)
    k = R.choice((.18, .24, .3)) if lit else R.choice((.25, .5))
    for a, c in ((x - .05, x + w * k), (x + w * (1 - k), x + w + .05)):
        n = max(6, int((c - a) * 60)); P = [(a + (c - a) * i / n, y + .3 + .028 * math.sin(i * 1.9 + a * 9)) for i in range(n + 1)]
        B.mesh('curtain', [(px, py, q) for q in (z - .1, z + h + .1) for px, py in P], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)])

def roof(B, w, D, H, rise, m, over=.38, gable='brick'):
    """Pitched roof with its ridge along the street."""
    y0, y1, yr, s = -over, D + over, D / 2, rise / (D / 2); ze = H - over * s
    for a, b in (((0, y0, ze), (w, y0, ze)), ): B.quad(m, a, b, (w, yr, H + rise), (0, yr, H + rise))
    B.quad(m, (w, y1, ze), (0, y1, ze), (0, yr, H + rise), (w, yr, H + rise))
    B.quad('oak', (0, yr, H + rise - .12), (w, yr, H + rise - .12), (w, y0, ze - .12), (0, y0, ze - .12))
    for x, q in ((0, 1), (w, 0)):
        p = [(x, D, H), (x, 0, H), (x, yr, H + rise)]; B.quad(gable, *(p if q else p[::-1]))
        for (ya, za), (yb, zb) in (((y0, ze), (yr, H + rise)), ((y1, ze), (yr, H + rise))): B.beam('white', (x, ya, za - .06), (x, yb, zb - .06), .16, .05)
    n = int(w / .34)
    for i in range(n): B.box('tiles' if m == 'tiles' else 'lead', w * i / n, w * (i + 1) / n - .012, yr - .11, yr + .11, H + rise - .05, H + rise + .05 + R.uniform(0, .008), .03)
    # gutter and downpipe
    pr = [(.075 * math.cos(a), .075 * math.sin(a)) for a in [math.pi * (1 + i / 6) for i in range(7)]]
    P = [(x, y0 - .07 + c, ze + .02 + d) for x in (0, w) for c, d in pr]; B.mesh('iron', P, [(i + 1, i, i + 7, i + 8) for i in range(6)])
    B.box('white', 0, w, y0 - .005, y0 + .02, ze - .2, ze, .004)

def pipe(B, x, z1, r=.045):
    n = 12; B.lathe('iron', [(r, 0), (r, z1)], (x, -.08, .05), n)
    for z in np.arange(.5, z1, 1.8): B.lathe('iron', [(r, 0), (r + .018, .005), (r + .018, .07), (r, .075)], (x, -.08, z), n)
    B.lathe('iron', [(r, 0), (.12, .16), (.12, .3)], (x, -.08, z1 - .1), n)

def chimney(B, x, y, z, h=1.7, w=.95, d=.6, m='brick', pots=3):
    B.box(m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - 1.4, z + h, .01, grain=None)
    for k, e in ((0, .05), (.1, .1), (.2, .05)): B.box('stone', x - w / 2 - e, x + w / 2 + e, y - d / 2 - e, y + d / 2 + e, z + h + k - .1, z + h + k, .01)
    for i in range(pots): B.lathe('tiles', [(.12, 0), (.1, .1), (.09, .42), (.12, .45), (.12, .5), (.08, .5), (.07, .2)], (x + (i - (pots - 1) / 2) * w / pots, y, z + h + .1), 14)

def dormer(B, x, H, s, m, lit, wall):
    y, w, h = .7, 1.15, 1.15; z = H + y * s; top = z + h + .15
    T = B.M; B.M = T @ Matrix.Translation((x - w / 2 - .15, y, 0))
    B.holed(wall, w + .3, z - .3, top, [(.15, z + .08, w, h - .08)], .12, 'white'); window(B, .15, z + .08, w, h - .08, lit, (2, 1))
    W, pk = w + .3, top + .55; d = (pk - H) / s
    B.quad(wall, (0, 0, top), (W, 0, top), (W / 2, 0, pk)); B.quad(wall, (0, d, z - .3), (0, 0, z - .3), (0, 0, top), (0, d, top)); B.quad(wall, (W, 0, z - .3), (W, d, z - .3), (W, d, top), (W, 0, top))
    e = .14; sl = .55 / (W / 2)
    B.quad(m, (-e, d, top - e * sl), (-e, -.15, top - e * sl), (W / 2, -.15, pk), (W / 2, d, pk)); B.quad(m, (W + e, -.15, top - e * sl), (W + e, d, top - e * sl), (W / 2, d, pk), (W / 2, -.15, pk))
    for a in (-e, W + e): u = [(a, -.15, top - e * sl - .012), (a, d, top - e * sl - .012), (W / 2, d, pk - .012), (W / 2, -.15, pk - .012)]; B.quad('white', *(u if a > 0 else u[::-1]))     # underside of the eaves
    B.beam('white', (-e, -.16, top - e * sl - .05), (W / 2, -.16, pk - .05), .12, .04); B.beam('white', (W + e, -.16, top - e * sl - .05), (W / 2, -.16, pk - .05), .12, .04); B.M = T

def building(name, T, w, wall='brick', roofm='slate', floors=2, ground=3.1, D=8.5, shop=None, timber=False, door='door_teal', lit=.5, rise=None, jetty=0., side=None, bays=None, dormers=0, chim=(.9,), trim='stone', fh=2.85):
    """One house or shop. lit = share of windows with the light on. side = 'l'/'r' puts windows in that end wall."""
    B = Batch(name, T); H = ground + fh * floors; rise = rise or R.uniform(2.6, 3.4); n = bays or max(2, round(w / 2.5)); lamp = lambda: R.choice(('room_light', 'room_light', 'room_dim')) if R.random() < lit else None
    s = rise / (D / 2); up = T @ Matrix.Translation((0, -jetty, 0)); ww, wh = (.95, 1.55) if not timber else (1.05, 1.25)
    if not shop:
        dx = R.choice(range(n)); cx = [(i + .5) * w / n for i in range(n)]; holes = [(c - .5, 0 if i == dx else .85, 1., 2.55 if i == dx else 1.6) for i, c in enumerate(cx)]
        g = 'darkstone' if timber else wall; B.holed(g, w, -.13, ground, holes, .2, trim)
        for i, (c, h) in enumerate(zip(cx, holes)):
            if i == dx: entrance(B, h[0], door, lit > R.random())
            else: window(B, *h, lamp())
            if not timber: B.box(trim, h[0] - .12, h[0] + 1.12, -.03, .1, h[1] + h[3], h[1] + h[3] + .2, .01)
        B.box('darkstone', 0, w, -.05, .02, -.13, .45, .015)
    if jetty: B.M = up; B.box('oak', 0, w, -.02, jetty + .1, ground - .12, ground + .16, .02); [B.box('oak', x - .07, x + .07, -.1, jetty + .1, ground - .26, ground - .1, .015) for x in np.arange(.2, w, .55)]
    holes = []; cx = [(i + .5) * w / n for i in range(n)]
    for k in range(floors): holes += [(c - ww / 2, ground + k * fh + (.75 if not timber else .95), ww, wh * (1 if k == 0 else .92)) for c in cx]
    B.holed(wall, w, ground, H, holes, .16, 'white' if timber else trim)
    for x, z, a, b in holes:
        window(B, x, z, a, b, lamp())
        if not timber: B.box(trim, x - .12, x + a + .12, -.03, .1, z + b, z + b + .2, .01); B.box(trim, x + a / 2 - .1, x + a / 2 + .1, -.055, .1, z + b - .01, z + b + .24, .01)
    if timber:
        t, yb = .17, -.012; bm = lambda a, b, v=t: (lambda y: B.beam('oak', (a[0], y, a[1]), (b[0], y, b[1]), v + R.uniform(-.02, .02), .09, .012))(yb + R.uniform(-.014, .014))     # uneven depths, so crossings never share a face
        for k in range(floors + 1): bm((0, ground + k * fh - (.08 if k == floors else -.08)), (w, ground + k * fh - (.08 if k == floors else -.08)), .22)
        for k in range(floors):
            z = ground + k * fh; bm((0, z + .83), (w, z + .83), .13)
            for x in [.09, w - .09] + [c + e for c in cx for e in (-ww / 2 - .09, ww / 2 + .09)]: bm((x, z), (x, z + fh))
            for i in range(n - 1): m = (cx[i] + cx[i + 1]) / 2; bm((m, z), (m, z + fh), .14)
            bm((.12, z + .1), (cx[0] - ww / 2 - .12, z + .8)); bm((w - .12, z + .1), (cx[-1] + ww / 2 + .12, z + .8))
            for i in range(n): bm((cx[i] - ww / 2, z + .8), (cx[i], z + .1), .12); bm((cx[i] + ww / 2, z + .8), (cx[i], z + .1), .12)
    else:
        B.box(trim, 0, w, -.05, .05, ground - .04, ground + .14, .012)
        for i in range(int(w / .3)): B.box(trim, i * .3 + .05, i * .3 + .2, -.16, .02, H - .3, H - .16, .008)
        B.box(trim, 0, w, -.2, .02, H - .16, H - .03, .015)
        for i in range(int((H - ground) / .32)):
            q = .34 if i % 2 else .22
            for a, b in ((-.02, q), (w - q, w + .02)): B.box(trim, a, b, -.03, .05, ground + .15 + i * .32, ground + .15 + i * .32 + .31, .012)
    roof(B, w, D, H, rise, roofm, gable=wall)
    for x, r in ((0, 'l'), (w, 'r')):          # end walls
        E = T @ (Matrix(((0, 1, 0, 0), (-1, 0, 0, D), (0, 0, 1, 0), (0, 0, 0, 1))) if r == 'l' else Matrix(((0, -1, 0, w), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
        B.M = E; hs = [(D * f - .45, z, .9, 1.45) for f in (.3, .7) for z in [.95] + [ground + k * fh + .8 for k in range(floors)]] if side == r else []
        B.holed(wall, D, -.13, H, hs, .16, trim)
        for h in hs: window(B, *h, lamp()); B.box(trim, h[0] - .1, h[0] + h[2] + .1, -.03, .1, h[1] + h[3], h[1] + h[3] + .18, .01)
    B.M = T; B.quad(wall, (w, D, -.13), (0, D, -.13), (0, D, H), (w, D, H))
    B.quad('soot', (0, 0, H - .05), (0, D, H - .05), (w, D, H - .05), (w, 0, H - .05))
    B.M = up
    if jetty: B.quad(wall, (0, jetty, ground), (0, 0, ground), (0, 0, H), (0, jetty, H)); B.quad(wall, (w, 0, ground), (w, jetty, ground), (w, jetty, H), (w, 0, H))      # cheeks of the overhang
    for i in range(dormers): dormer(B, w * (i + .5) / dormers, H, s, roofm, lamp(), 'lead' if not timber else wall)
    for f in chim: chimney(B, w * f, D / 2 + R.uniform(-.3, .3), H + rise, R.uniform(1.1, 1.7), R.uniform(.9, 1.3), m='brick', pots=R.choice((2, 3, 4)))
    pipe(B, w - .16, H - .35)
    B.M = T
    if shop:
        r = R.getstate(); shopfront(B, w, ground, *shop)
        if shop[0] in DRAWS: R.setstate(r); R.getrandbits(32 * DRAWS[shop[0]])
    B.build(); return B

def entrance(B, x, m, lit):
    """Panelled front door with fanlight, step, hood and a wall lamp."""
    b = B.box; b('darkstone', x - .15, x + 1.15, -.38, .2, -.13, .06, .02)
    for a, c in ((x, x + .07), (x + .93, x + 1.)): b('white', a, c, .05, .2, .06, 2.55)
    b('white', x, x + 1., .05, .2, 2.08, 2.16); b(m, x + .07, x + .93, .14, .19, .06, 2.08)
    for px in (x + .14, x + .53):
        for z, h in ((.2, .55), (.9, .95)): b(m, px, px + .33, .115, .15, z, z + h, .018)
    B.lathe('brass', [(.0, 0), (.032, .01), (.036, .03), (.02, .05), (.02, .07)][::-1], (0, 0, 0), 14, M=Matrix.Translation((x + .84, .07, 1.05)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    b('brass', x + .36, x + .64, .125, .145, 1.02, 1.08, .008); B.quad('glass', (x, .12, 2.16), (x + 1, .12, 2.16), (x + 1, .12, 2.55), (x, .12, 2.55))
    for i in range(1, 4): b('white', x + i * .25 - .01, x + i * .25 + .01, .1, .14, 2.16, 2.55, .003)
    B.quad('room_dim' if lit else 'soot', (x, .3, 2.1), (x + 1, .3, 2.1), (x + 1, .3, 2.6), (x, .3, 2.6))
    b('white', x - .2, x + 1.2, -.42, .05, 2.66, 2.74, .012); b('lead', x - .23, x + 1.23, -.45, .05, 2.74, 2.77, .008)
    for q in (x - .1, x + 1.02): b('white', q, q + .08, -.3, .05, 2.42, 2.66, .02)

# ---------- shopfronts ----------
def shopfront(B, w, G, key, title, m):
    """Victorian shopfront: stall risers, multi-pane windows, recessed door, pilasters, fascia with gilt letters."""
    b, c, dw = B.box, w / 2, .85; b0, b1, sill, head = .42, w - .42, .62, 2.95
    for x in (0, w - .42):                                         # pilasters with raised panels and scrolled brackets
        b(m, x, x + .42, -.1, .3, -.13, 3.05); b('darkstone', x - .02, x + .44, -.16, .3, -.13, .22, .012); b(m, x + .07, x + .35, -.125, 0, .4, 2.55, .012); b(m, x + .12, x + .3, -.14, 0, .5, 2.45, .012)
        b(m, x - .03, x + .45, -.16, .3, 2.72, 2.84, .014); b('gilt', x - .035, x + .455, -.165, .3, 2.84, 2.865, .005)
        for i in range(6): t = i / 5; b(m, x + .04, x + .38, -.14 - .24 * t ** 1.6, 0, 2.9 + i * .125, 3.03 + i * .125, .02)
    b(m, .42, w - .42, -.06, .3, 2.95, 3.66, .01); b(m, .42, w - .42, -.1, -.05, 3.08, 3.13); b(m, .42, w - .42, -.1, -.05, 3.52, 3.57)
    for i, (z, o) in enumerate(((3.66, .2), (3.74, .3), (3.8, .4), (3.88, .44))): b(m, -.03, w + .03, -o, .1, z, z + (.09 if i < 3 else .05), .012)
    b('lead', -.05, w + .05, -.47, .1, 3.93, 3.96, .006)
    for i in range(int(w / .2)): b(m, i * .2 + .05, i * .2 + .15, -.28, 0, 3.6, 3.68, .006)
    text(title.upper(), .40, B.M @ Matrix.Translation((c, -.075, 3.31)), 'gilt', extrude=.012, space=1.22, bevel=.004)
    for a, e in ((b0, c - dw), (c + dw, b1)):                      # display windows either side of the door
        b(m, a, e, -.02, .1, 0, sill - .06); b(m, a, e, -.07, .16, sill - .08, sill, .012); b('darkstone', a, e, -.05, .12, -.13, .12, .012); n = 3
        for i in range(n): p = a + (e - a) * i / n; q = (e - a) / n; b(m, p + .1, p + q - .1, -.045, 0, .2, sill - .16, .014); b(m, p + .16, p + q - .16, -.06, 0, .26, sill - .22, .014)
        for i in range(n + 1): p = a + (e - a) * i / n; b(m, p - .03, p + .03, -.02, .07, sill, head)
        b(m, a, e, -.02, .07, sill, sill + .05); b(m, a, e, -.025, .075, 2.3, 2.36)
        for i in range(n * 3): p = a + (e - a) * (i + .5) / (n * 3); b(m, p - .01, p + .01, 0, .05, 2.36, head, .003) if i % 3 != 1 else None
        b(m, a, e, 0, .05, 2.64, 2.66, .003); B.quad('glass', (a, .025, sill), (e, .025, sill), (e, .025, head), (a, .025, head))
        s = e if e < c else a; b(m, s - .04, s + .04, -.02, 1.05, 0, sill, .008); b(m, s - .03, s + .03, .95, 1.05, 0, head)      # return pane beside the recess
        for z in (sill, 2.3, head - .05): b(m, s - .025, s + .025, 0, 1., z, z + .05)
        B.quad('glass', (s, 0, sill), (s, 1., sill), (s, 1., head), (s, 0, head)); b('oak', a, e, .1, 1., sill - .09, sill - .03, .01)
    b(m, c - dw, c + dw, .95, 1.05, 2.3, 2.38); B.quad('glass', (c - dw, 1., 2.38), (c + dw, 1., 2.38), (c + dw, 1., head), (c - dw, 1., head)); b(m, c - dw, c + dw, -.02, 1.05, head, head + .02)
    for i in range(int(2 * dw / .2)):                              # chequered tile threshold
        for j in range(5): b('white' if (i + j) % 2 else 'black', c - dw + i * .2125, c - dw + (i + 1) * .2125 - .004, j * .2, j * .2 + .196, -.02, .012 + R.uniform(0, .002), .002)
    b('darkstone', c - dw, c + dw, -.1, .02, -.13, .012, .015)
    for a in (c - dw + .03, c + dw - .1): b(m, a, a + .07, .95, 1.05, 0, 2.3)
    # door leaf, standing open
    T = B.M; L = 2 * dw - .2; B.M = T @ Matrix.Translation((c - dw + .1, 1., 0)) @ Matrix.Rotation(math.radians(78), 4, 'Z')
    for x0, x1, z0, z1 in ((0, .13, .02, 2.29), (L - .13, L, .02, 2.29), (.13, L - .13, .02, .3), (.13, L - .13, .82, .98), (.13, L - .13, 2.16, 2.29)): b(m, x0, x1, -.025, .025, z0, z1)
    b(m, .13, L - .13, -.01, .01, .3, .82); b(m, .22, L - .22, -.028, .028, .38, .74, .02); B.quad('glass', (.13, 0, .98), (L - .13, 0, .98), (L - .13, 0, 2.16), (.13, 0, 2.16))
    for z in (1.37, 1.77): b(m, .13, L - .13, -.012, .012, z - .01, z + .01, .003)
    b(m, L / 2 - .01, L / 2 + .01, -.012, .012, .98, 2.16, .003); b('brass', L - .1, L - .05, -.03, .03, .95, 1.25, .01); b('brass', L - .095, L - .055, -.09, .09, 1.05, 1.075, .008); b('brass', .13, L - .13, -.032, .032, .08, .24, .006); B.M = T
    # hanging sign on an iron bracket
    x = w - .1; b('iron', x - .02, x + .02, -1.35, -.02, 4.55, 4.59, .006); B.beam('iron', (x, -.03, 4.1), (x, -.95, 4.55), .025, .02, .004); B.lathe('gilt', [(0, -.05), (.05, 0), (0, .06)], (x, -1.38, 4.57), 12)
    for y in (-1.2, -.42): b('iron', x - .006, x + .006, y - .006, y + .006, 4.36, 4.55, .001)
    b(m, x - .03, x + .03, -1.3, -.32, 3.62 + .1, 4.38, .012); b('gilt', x - .034, x + .034, -1.26, -.36, 3.76, 3.775, .003); b('gilt', x - .034, x + .034, -1.26, -.36, 4.325, 4.34, .003)
    for r in (90, -90):
        S = B.M @ Matrix.Translation((x + (.036 if r > 0 else -.036), -.81, 4.05)) @ Matrix.Rotation(math.radians(r), 4, 'Z'); text(title, min(.27, 1.45 / len(title)), S, 'gilt', extrude=.003, bevel=.001)
    # shaded lamps over the fascia, wall lanterns beside it
    for i in range(3):
        x = w * (i + .5) / 3; B.beam('brass', (x, -.4, 3.98), (x, -.72, 4.1), .02, .02, .003)
        B.lathe('brass', [(.11, -.12), (.1, -.06), (.03, 0), (.02, .02)], (x, -.74, 4.08), 18); B.lathe('bulb', [(0, -.1), (.03, -.08), (.03, -.05), (0, -.03)], (x, -.74, 4.08), 10)
        light('SPOT', (x, -.86, 3.9), 130, size=.04, T=B.M, aim=(x, -.05, 3.22), spot_size=2.4, spot_blend=.9)

# ---------- ground ----------
def ground(name, m, x0, x1, y0, y1, step, size, amp, crown=0., z=0., lump=.018, cut=None):
    """Cobbles displaced for real from the scan's height map, so puddles settle between them."""
    nx, ny = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1; gx, gy = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    if WEB: amp = lump = 0       # cobbles come from the normal map there
    tex = {'setts': 'cobblestone_03', 'fans': 'patterned_cobblestone', 'flags': 'square_cobblestone', 'quayflags': 'square_cobblestone'}[m]; im = image(f'{A}/{tex}/disp.jpg', True); W, Hh = im.size
    px = np.empty(W * Hh * 4, 'f'); im.pixels.foreach_get(px); h = px.reshape(Hh, W, 4)[..., 0]; bpy.data.images.remove(im)
    u, v = (gx / size) % 1 * (W - 1), (gy / size) % 1 * (Hh - 1); i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j; i1, j1 = (i + 1) % W, (j + 1) % Hh
    d = (h[j, i] * (1 - fu) + h[j, i1] * fu) * (1 - fv) + (h[j1, i] * (1 - fu) + h[j1, i1] * fu) * fv; d = (d - h.mean()) * amp
    un = sum(a * np.sin(gx * f + p) * np.sin(gy * g + q) for a, f, g, p, q in ((.5, 1.1, .7, 1, 2), (.35, 2.3, 1.7, 4, .5), (.25, .6, 3.1, 2, 5))) * lump
    zz = z + d + un - crown * (gx / HALF) ** 2
    V = np.c_[gx.ravel(), gy.ravel(), zz.ravel()].astype('f'); q = np.arange((nx - 1) * (ny - 1)); a = q + q // (nx - 1); F = np.c_[a, a + 1, a + nx + 1, a + nx]
    if cut is not None: F = F[~cut(gx.ravel()[a] + step / 2, gy.ravel()[a] + step / 2)]
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype('i'))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, 'i')); me.update(calc_edges=True)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', V[F.ravel(), :2].ravel()); me.materials.append(get(m)); me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)

def streets(detail=True):
    s = .022 if detail else .08
    if WEB: s = .4
    ground('road', 'setts', -2.42, 2.42, -10, SQ0, s, 1.7, .035, crown=.12, z=.03)
    ground('square', 'fans', -SQX + 2, SQX - 2, SQ0 + 0, SQ1 - 2, s * 1.8, 3.4, .03, z=-.02, lump=.02)
    B = Batch('kerbs')
    for x0, x1 in ((-HALF, -2.58), (2.58, HALF)): ground('pavement', 'flags', x0, x1, -10, SQ0, s * 1.3, 2.6, .014, z=PAVE - .004, lump=.004)
    for q in (-1, 1):
        y = -10.
        while y < SQ0: l = R.uniform(.7, 1.05); e = .006 * R.random(); a, b = sorted((q * 2.4, q * 2.6)); B.box('darkstone', a, b, y, y + l - .012, -.2, PAVE + e, .018); y += l
    ring = ((-SQX, -2.58, SQ0, SQ0 + 2), (2.58, SQX, SQ0, SQ0 + 2), (-SQX, -SQX + 2, SQ0 + 2, SQ1), (SQX - 2, SQX, SQ0 + 2, SQ1), (-SQX + 2, SQX - 2, SQ1 - 2, SQ1), (-9, 9, SQ1, SQ1 + 5))
    for r in ring: ground('pavement', 'flags', *r, s * 2.5, 2.6, .014, z=PAVE - .004, lump=.004)
    def kerb(x0, x1, y0, y1):
        along = x1 - x0 > y1 - y0; p, end = (x0, x1) if along else (y0, y1)
        while p < end - .05: l = min(R.uniform(.7, 1.05), end - p); B.box('darkstone', *((p, p + l - .012, y0, y1) if along else (x0, x1, p, p + l - .012)), -.2, PAVE + .006 * R.random(), .018); p += l
    for q in (-1, 1): a, b = sorted((q * 2.6, q * (SQX - 1.95))); kerb(a, b, SQ0 + 1.9, SQ0 + 2.1); a, b = sorted((q * 2.4, q * 2.6)); kerb(a, b, SQ0, SQ0 + 2.1); a, b = sorted((q * (SQX - 1.9), q * (SQX - 2.1))); kerb(a, b, SQ0 + 2.1, SQ1 - 2.1)
    kerb(-SQX + 2.1, SQX - 2.1, SQ1 - 2.1, SQ1 - 1.9)
    if not WEB: B.quad('water', (-2.42, -10, -.052), (2.42, -10, -.052), (2.42, SQ0, -.052), (-2.42, SQ0, -.052)); B.quad('water', (-SQX + 2, SQ0, -.036), (SQX - 2, SQ0, -.036), (SQX - 2, SQ1 - 2, -.036), (-SQX + 2, SQ1 - 2, -.036))
    B.quad('soot', (-60, -29, -.35), (60, -29, -.35), (60, 140, -.35), (-60, 140, -.35)); B.build()

# ---------- street things ----------
def lamp(x, y, rz=0, z=PAVE, k=1., power=170):
    place('street_lamp_01', at=(x, y, z), rz=rz, k=k); light('POINT', (x, y, z + 3.42 * k), power, size=.07)
def wall_lamp(T, x, z=2.6, power=70):
    place('street_lamp_02', T, (x, -.02, z), 0, .62); light('POINT', (x, -.36, z + .46), power, size=.05, T=T)
def planter(T, x, y, k=1.):
    place('planter_box_02', T, (x, y, 0), 0, k); place('shrub_01', T, (x, y, .36 * k), 0, .46 * k); place('shrub_01', T, (x + .1, y + .1 * k, .34 * k), 180, .42 * k)
def bollards(B, pts):
    for x, y in pts: B.lathe('iron', [(.13, 0), (.13, .08), (.09, .12), (.075, .2), (.065, .75), (.09, .78), (.09, .83), (.06, .86), (.085, .93), (.06, 1.), (0, 1.03)], (x, y, 0), 20)

def fountain():
    B = Batch('fountain', Matrix.Translation((0, 57, 0)) @ Matrix.Rotation(math.pi / 8, 4, 'Z')); n = 8
    for i, (r, h) in enumerate(((4.3, .17), (3.9, .34))): B.lathe('basin', [(r, -.2), (r, h - .03), (r - .03, h), (0, h)], n=n, bevel=.015)
    B.lathe('basin', [(3.3, .3), (3.3, .45), (3.15, .5), (3.15, .95), (3.34, 1.02), (3.34, 1.16), (3.28, 1.2), (2.86, 1.2), (2.8, 1.15), (2.8, .4), (0, .4)], n=n, bevel=.02)
    B.lathe('water', [(2.82, .96), (0, .961)], n=n)
    for i in range(n):
        a = (i + .5) * math.tau / n; P = Matrix.Rotation(a, 4, 'Z'); B.box('basin', 3.3 * .925, 3.3 * .925 + .1, -.75, .75, .56, .9, .02, M=P)
    B.lathe('basin', [(1.25, .4), (1.25, 1.35), (1.1, 1.45), (1.02, 1.5), (1.02, 2.5), (1.12, 2.58), (1.3, 2.68), (1.3, 2.8), (1.2, 2.84), (0, 2.84)], n=n, bevel=.02)
    for i in range(0, n, 2):                                          # spouts with falling water
        a = i * math.tau / n + math.pi / n; P = Matrix.Rotation(a, 4, 'Z'); B.lathe('brass', [(.06, 0), (.045, .12), (.06, .16), (.03, .17)], n=14, M=P @ Matrix.Translation((.94, 0, 1.95)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
        p = [(1.1 + .55 * t, 1.95 - .95 * t * t) for t in np.linspace(0, 1, 12)]; ring = lambda q, r: [(q[0] + r * math.cos(b * math.tau / 8), r * math.sin(b * math.tau / 8), q[1] + r * .4 * math.cos(b * math.tau / 8)) for b in range(8)]
        B.mesh('water', [v for k, q in enumerate(p) for v in ring(q, .022 + .012 * math.sin(k * 1.7) ** 2)], [(k * 8 + j, k * 8 + (j + 1) % 8, k * 8 + 8 + (j + 1) % 8, k * 8 + 8 + j) for k in range(11) for j in range(8)], M=P)
    r = R.getstate()                                                  # carving: corner posts, beaded panels, rosettes (random numbers handed back, so later choices stay as approved)
    for i in range(n):
        P = Matrix.Rotation((i + .5) * math.tau / n, 4, 'Z'); Q = Matrix.Rotation(i * math.tau / n, 4, 'Z'); B.box('basin', 3.06, 3.22, -.1, .1, .5, .98, .015, M=Q); B.box('basin', 3.2, 3.24, -.06, .06, .58, .9, .012, M=Q)
        for z in (.575, .87): B.box('basin', 3.14, 3.175, -.735, .735, z, z + .018, .005, M=P)
        for y in (-.735, .717): B.box('basin', 3.14, 3.175, y, y + .018, .575, .888, .005, M=P)
        for y in (-.46, 0, .46): B.lathe('basin', [(.115, 0), (.115, .012), (.1, .024), (.086, .012), (.055, .01), (.04, .034), (.02, .046), (0, .048)], n=20, M=P @ Matrix.Translation((3.15, y, .73)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), cap=False)
        for y in (-.46, 0, .46): [B.lathe('basin', [(.02, 0), (.016, .012), (0, .018)], n=10, M=P @ Matrix.Translation((3.16, y + .07 * math.cos(k * math.pi / 4), .73 + .07 * math.sin(k * math.pi / 4))) @ Matrix.Rotation(math.pi / 2, 4, 'Y'), cap=False) for k in range(8)]
    R.setstate(r)
    B.build(); place('gothic_statue', at=(0, 57, 2.84), rz=0, k=1.45)
    for i in range(8): a = i * math.tau / 8 + math.pi / 8; light('POINT', (3.72 * math.cos(a), 57 + 3.72 * math.sin(a), .47), 11, size=.04).visible_camera = False
    for a in (45, 135, 225, 315): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); light('POINT', (2.1 * c, 57 + 2.1 * s, 1.12), 14, size=.06); light('SPOT', (3.5 * c, 57 + 3.5 * s, 1.35), 330, size=.05, aim=(0, 57, 4.8), spot_size=1., spot_blend=.7)

CH = far(-2.9, SQ1 + .6) @ Matrix.Scale(.8, 4)
def church():
    """Stone clock tower with belfry, pinnacles and spire, nave behind."""
    B = Batch('church', CH); w, H = 7.2, 21.; b = B.box
    door = (2.35, 0, 2.5, 3.9); bel = [(1.5, 15.6, 1.5, 3.4), (4.2, 15.6, 1.5, 3.4)]; lan = [(2.75, 6.6, 1.7, 3.6)]
    for r in range(4):
        B.M = CH @ Matrix.Translation((w / 2, w / 2, 0)) @ Matrix.Rotation(r * math.pi / 2, 4, 'Z') @ Matrix.Translation((-w / 2, -w / 2, 0))
        B.holed('ashlar', w, -.13, H, ([door] if r == 0 else []) + lan + bel, .55, 'stone')
        for x, z, a, h in bel:
            for i in range(11): B.mesh('oak', [(x, .15, z + i * h / 11), (x + a, .15, z + i * h / 11), (x + a, .5, z + i * h / 11 + .24), (x, .5, z + i * h / 11 + .24)], [(0, 1, 2, 3)], X)
        for x, z, a, h in bel + lan + ([door] if r == 0 else []):       # pointed heads carved as stone tracery
            for q in (0, 1):
                e = x + a * q; d = 1 if q == 0 else -1; P = [(e, z + h)] + [(e + d * a / 2 * (1 - math.cos(t)) , z + h - a * .8 + a * .8 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 8)][::1]
                f = [(px, y, pz) for y in (.1, .3) for px, pz in P]; k = len(P); B.mesh('stone', f, [tuple(range(k))[::-1] if d > 0 else tuple(range(k)), *[((i, i + 1, i + 1 + k, i + k) if d < 0 else (i + 1, i, i + k, i + 1 + k)) for i in range(1, k - 1)]])
            b('stone', x - .22, x, -.07, .12, z, z + h, .02); b('stone', x + a, x + a + .22, -.07, .12, z, z + h, .02); b('stone', x - .3, x + a + .3, -.12, .12, z + h, z + h + .22, .02)
            if z: b('stone', x - .3, x + a + .3, -.14, .2, z - .2, z, .02)
        x, z, a, h = lan[0]; B.quad('stained', (x, .35, z), (x + a, .35, z), (x + a, .35, z + h), (x, .35, z + h))
        for i in range(1, 3): b('stone', x + a * i / 3 - .05, x + a * i / 3 + .05, .22, .4, z, z + h, .015)
        for i in range(1, 9): b('lead', x, x + a, .33, .36, z + h * i / 9 - .008, z + h * i / 9 + .008, .002)
        for z, o in ((-.13, .28), (5.4, .16), (10.9, .16), (15., .16), (20.2, .28), (20.6, .4)): b('stone', -o, w + o, -o, .2, z, z + (.9 if z < 0 else .3), .03)
        for x in (-.32, w - .5):                                          # stepped corner buttresses
            for z0, z1, d in ((0, 7., .85), (7, 13., .6), (13, 19.6, .38)): b('ashlar', x, x + .82, -d, .1, z0, z1, .02, grain=None); b('stone', x - .04, x + .86, -d - .06, .1, z1, z1 + .22, .03)
        for i in range(9): b('ashlar', i * .82, i * .82 + .48, -.4, -.1, 20.9, 21.85, .02); b('stone', i * .82 - .03, i * .82 + .51, -.44, -.06, 21.85, 21.95, .015)
        b('ashlar', -.4, w + .4, -.4, -.1, 20.6, 21.3, .02)
        C = B.M @ Matrix.Translation((w / 2, -.12, 13.0))                  # clock
        bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1.42, fill_type='NGON'); o = bpy.context.object; o.matrix_world = C @ Matrix.Rotation(math.pi / 2, 4, 'X'); o.data.materials.append(get('clockface'))
        B2 = Batch('clock', C)
        B2.lathe('stone', [(1.42, 0), (1.42, .12), (1.5, .16), (1.72, .16), (1.78, .1), (1.78, -.1)][::-1], n=64, M=Matrix.Rotation(math.pi / 2, 4, 'X'), cap=False)
        B2.lathe('black', [(1.30, .012), (1.30, .016), (1.33, .016), (1.33, .012)][::-1], n=64, M=Matrix.Rotation(math.pi / 2, 4, 'X'), cap=False); B2.lathe('black', [(.92, .012), (.92, .016), (.94, .016), (.94, .012)][::-1], n=64, M=Matrix.Rotation(math.pi / 2, 4, 'X'), cap=False)
        for i, t in enumerate('XII I II III IIII V VI VII VIII IX X XI'.split()):
            a = -i * math.tau / 12; text(t, .3, C @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Translation((0, -.02, 1.12)), 'black', extrude=.004, bevel=.004)
        for a, l, v in ((-(10 + 10 / 60) * 30, .75, .085), (-60, 1.15, .055)): S = Matrix.Rotation(math.radians(-a), 4, 'Y'); B2.box('black', -v, v, -.055, -.03, -.22, l, .01, M=S)
        B2.build()
    B.M = CH; b('oak', *(door[0], door[0] + door[2]), .5, .6, 0, 3.9)
    for i in range(1, 6): b('oak', door[0] + i * .417 - .03, door[0] + i * .417 + .03, .46, .52, 0, 3.9, .012)
    for z in (.6, 1.9, 3.): b('iron', door[0], door[0] + door[2], .44, .5, z, z + .08, .008)
    for i in range(3): b('darkstone', door[0] - .9 + i * .25, door[0] + door[2] + .9 - i * .25, -1.5 + i * .4, .5, -.13 + i * .13, i * .13, .02)
    c = w / 2                                                             # spire and pinnacles
    B.mesh('slate', [(c + 3.0 * math.cos(a * math.pi / 4 + math.pi / 8), c + 3.0 * math.sin(a * math.pi / 4 + math.pi / 8), 21.) for a in range(8)] + [(c, c, 33.5)], [(a, (a + 1) % 8, 8) for a in range(8)]); B.lathe('gilt', [(.03, 0), (.03, .9), (.16, 1.), (.16, 1.12), (.02, 1.2), (.02, 2.2)], (c, c, 33.2), 12); b('gilt', c - .4, c + .4, c - .02, c + .02, 34.9, 34.95, .005)
    for x in (-.1, w + .1):
        for y in (-.1, w + .1): B.box('ashlar', x - .3, x + .3, y - .3, y + .3, 20.6, 23., .02, grain=None); B.lathe('stone', [(.42, 0), (.34, .15), (.05, 1.9), (.12, 2.), (0, 2.2)], (x, y, 23.), 4, .01)
    # nave
    N0, N1, D0, D1, h, r = -4., w + 4., 4.5, 26., 8.5, 6.; hs = [(1., 1.6, 1.4, 5.), (N1 - N0 - 2.4, 1.6, 1.4, 5.)]
    B.M = CH @ Matrix.Translation((N0, D0, 0)); W = N1 - N0; B.holed('ashlar', W, -.13, h, hs, .4, 'stone'); B.quad('ashlar', (0, 0, h), (W, 0, h), (W / 2, 0, h + r)); B.box('stone', 0, W, -.1, .1, -.13, .7, .03)
    for x, z, a, hh in hs: B.quad('stained', (x, .25, z), (x + a, .25, z), (x + a, .25, z + hh), (x, .25, z + hh)); b('stone', x + a / 2 - .05, x + a / 2 + .05, .15, .32, z, z + hh, .01); b('stone', x - .25, x + a + .25, -.1, .1, z + hh, z + hh + .25, .02); b('stone', x - .25, x + a + .25, -.12, .1, z - .2, z, .02); [b('lead', x, x + a, .24, .27, z + hh * i / 12, z + hh * i / 12 + .02, .002) for i in range(1, 12)]
    L = D1 - D0
    for q, x in ((1, 0), (-1, W)): p = [(x - q * .4, -.2, h - .4), (W / 2, -.2, h + r + .1), (W / 2, L, h + r + .1), (x - q * .4, L, h - .4)]; B.quad('slate', *(p[::-1] if q > 0 else p)); p = [(x, L, -.1), (x, 0, -.1), (x, 0, h), (x, L, h)]; B.quad('ashlar', *(p if q > 0 else p[::-1]))
    B.build()

def sky(moon_dir, cloud=.03, cover=1.):
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = lambda k: t.nodes.new('ShaderNode' + k)
    im = image(f'{A}/kloppenheim_02_puresky.hdr'); W, H = im.size; px = np.empty(W * H * 4, 'f'); im.pixels.foreach_get(px); lum = px.reshape(H, W, 4)[..., :3].sum(2); lum[:H // 2] = 0; j, i = divmod(int(lum.argmax()), W)
    print('SKY moon elevation', round(j / H * 180 - 90, 1), 'median', float(np.median(lum[H // 2:])), 'max', float(lum.max()))
    want = math.atan2(moon_dir.y, moon_dir.x); e, mp, c, o = N('TexEnvironment'), N('Mapping'), N('TexCoord'), N('OutputWorld'); e.image = im
    mp.inputs['Rotation'].default_value[2] = -(i / W - .5) * math.tau - want  # turn the photographed moonlit clouds to sit around our moon
    h, b, lim = N('HueSaturation'), N('Background'), N('VectorMath'); lim.operation = 'MINIMUM'; lim.inputs[1].default_value = (2.5, 2.5, 2.5); h.inputs['Saturation'].default_value = .85; b.inputs[1].default_value = cloud
    for a, q in ((c.outputs['Generated'], mp.inputs[0]), (mp.outputs[0], e.inputs[0]), (e.outputs[0], lim.inputs[0]), (lim.outputs[0], h.inputs['Color']), (h.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])): t.links.new(a, q)
    # thin cloud, silver near the moon and slate blue away from it
    def m(op, a, b_=0., c_=0., kind='Math'):
        n = N(kind); n.operation = op
        for k, v in enumerate((a, b_, c_)):
            if k >= len(n.inputs) or (kind == 'VectorMath' and k > 1): break
            t.links.new(v, n.inputs[k]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[k], 'default_value', v)
        return n.outputs['Value']
    d = c.outputs['Generated']; sp = N('SeparateXYZ'); t.links.new(d, sp.inputs[0]); zz = m('ADD', m('MAXIMUM', sp.outputs[2], 0.), .16); cb = N('CombineXYZ')
    for k in (0, 1): t.links.new(m('DIVIDE', sp.outputs[k], zz), cb.inputs[k])
    ns = N('TexNoise'); t.links.new(cb.outputs[0], ns.inputs['Vector'])
    for k, v in (('Scale', .95), ('Detail', 9.), ('Roughness', .58), ('Distortion', .5)): ns.inputs[k].default_value = v
    mask = m('MULTIPLY', m('POWER', m('MULTIPLY', m('SUBTRACT', ns.outputs[0], .44), 3.6), 1.4), cover); near_ = m('MAXIMUM', m('DOT_PRODUCT', d, tuple(moon_dir), kind='VectorMath'), 0.)
    k_ = m('ADD', .022, m('ADD', m('MULTIPLY', m('POWER', near_, 14.), .07), m('MULTIPLY', m('POWER', near_, 160.), .30)))
    cl = N('Background'); cl.inputs[0].default_value = (.62, .76, 1., 1); t.links.new(m('MULTIPLY', m('MAXIMUM', mask, 0.), k_), cl.inputs[1]); ad = N('AddShader')
    t.links.new(b.outputs[0], ad.inputs[0]); t.links.new(cl.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], o.inputs[0])

MOON = Vector((math.sin(math.radians(3.)), math.cos(math.radians(3.)), math.tan(math.radians(18.5)))).normalized()
def sunward(view): return Vector((MOON.x + (.48 if view == 'square' else .16), MOON.y, math.tan(math.radians(31)))).normalized()     # turned a little in the square to clear the fountain
def moonlight(view):
    """Night sky, visible moon and the light it casts."""
    sky(MOON); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=MOON * 900); m = bpy.context.object; m.name = 'moon'; m.scale = (13,) * 3; m.data.materials.append(get('moon')); m.data.shade_smooth()
    sun = light('SUN', (0, 0, 50), 1.5, (.52, .68, 1.)); sun.data.angle = math.radians(1.2); sun.matrix_world = sunward(view).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return sun

def trees():
    for x, y, r, k in ((-12, 64, 40, 1.45), (11.6, 62, 200, 1.35)):
        place('island_tree_01', at=(x, y, .12), rz=r, k=k); C = Batch('tree', Matrix.Translation((x, y, 0))); C.lathe('stone', [(1.35, -.1), (1.35, .42), (1.3, .46), (1.05, .46), (1.02, .2), (0, .22)], n=32, bevel=.015); C.build()

def town(view, detail=True):
    """view: 'street', 'square' or 'history'. Only leaves out what that camera cannot see."""
    h = building
    # left of the street
    h('L0', left(-10.), 7.8, 'render_ochre', 'tiles', 2, chim=(.5,)); h('L1', left(-2.2), 7.2, 'render_cream', 'tiles', 2, timber=True, jetty=.35, lit=.7, door='door_red', chim=(.15,))
    h('history', SHOPS['history'][2], 9., 'brick', 'slate', 2, 4.0, 9.2, shop=('history', 'History', 'oxblood'), dormers=2, lit=.6, chim=(.04, .96))
    h('L3', left(14.), 6., 'render_blue', 'slate', 2, ground=3.3, lit=.4, dormers=1, door='door_red', chim=(.9,)); h('land', SHOPS['land'][2], 8.5, 'ashlar', 'slate', 2, 4., shop=('land', 'Land Economy', 'green'), chim=(.95,), lit=.5)
    h('L5', left(28.5), 6.5, 'render_cream', 'tiles', 2, timber=True, jetty=.3, lit=.6, chim=(.5,)); h('L6', near(-4.), 13., 'rubble', 'slate', 2, D=7., side='l', lit=.6, dormers=2, chim=(.05, .95), door='door_red')
    # right of the street
    h('R0', right(-2.5), 7.5, 'brick', 'slate', 2, chim=(.5,)); h('R1', right(4.), 6.5, 'render_rose', 'tiles', 2, lit=.6, dormers=1, chim=(.1,)); h('R2', right(10.), 6., 'rubble', 'slate', 2, ground=3.2, lit=.5, chim=(.9,))
    h('ai', SHOPS['ai'][2], 8.5, 'render_cream', 'slate', 2, 4., shop=('ai', 'AI', 'navy'), lit=.5, chim=(.05,), dormers=2); h('R4', right(24.5), 6., 'render_ochre', 'tiles', 2, timber=True, jetty=.35, lit=.7, chim=(.8,))
    h('projects', SHOPS['projects'][2], 8.5, 'brick', 'slate', 2, 4., shop=('projects', 'Projects', 'plum'), lit=.5, chim=(.95,)); h('R6', near(17.), 13., 'render_cream', 'tiles', 2, D=7., side='r', lit=.6, timber=True, jetty=.3, chim=(.2, .8)); h('R5', right(35.), 2., 'brick', 'slate', 2, D=7., chim=())
    # round the square
    side = lambda y0: Matrix(((0, -1, 0, -SQX), (1, 0, 0, y0), (0, 0, 1, PAVE), (0, 0, 0, 1))); other = lambda y1: Matrix(((0, 1, 0, SQX), (-1, 0, 0, y1), (0, 0, 1, PAVE), (0, 0, 0, 1)))
    for i, (w, m, r, f, tb) in enumerate(((8., 'render_ochre', 'tiles', 3, False), (7.5, 'brick', 'slate', 2, False), (8.5, 'render_cream', 'tiles', 2, True), (8., 'ashlar', 'slate', 3, False))): h(f'W{i}', side(SQ0 + [0, 8, 15.5, 24][i]), w, m, r, f, timber=tb, jetty=.3 * tb, lit=.6, dormers=i % 2, chim=(.92,), door=R.choice(('door_teal', 'door_red', 'grey')))
    for i, (w, m, r, f, tb) in enumerate(((8., 'brick', 'slate', 3, False), (8., 'render_rose', 'tiles', 2, False), (8., 'render_cream', 'tiles', 2, True), (8., 'render_blue', 'slate', 2, False))): h(f'E{i}', other(SQ0 + 8 + 8 * i), w, m, r, f, timber=tb, jetty=.3 * tb, lit=.6, dormers=(i + 1) % 2, chim=(.08,))
    h('F0', far(-17.), 8.2, 'brick', 'slate', 3, lit=.55, side='r', chim=(.1, .9)); h('F1', far(8.8), 8.2, 'render_ochre', 'tiles', 2, timber=True, jetty=.3, lit=.7, side='l', chim=(.5,)); church()
    # churchyard walls, and rooftops beyond so no gap opens on to nothing
    G = Batch('yard')
    for a, e in ((-8.8, -6.1), (6.1, 8.8)):
        G.box('rubble', a, e, SQ1 + .9, SQ1 + 1.3, -.1, 2.5, .02); G.box('stone', a, e, SQ1 + .8, SQ1 + 1.4, 2.5, 2.66, .03)
    G.build()
    for i, (x, w, m, f) in enumerate(((-33, 9, 'rubble', 2), (-24, 10, 'brick', 3), (-14, 9.5, 'render_ochre', 2), (4.5, 9.5, 'render_rose', 2), (14, 10, 'brick', 3), (24, 9, 'rubble', 2))): h(f'B{i}', far(x, 104 + i % 2 * 1.5), w, m, ('slate', 'tiles')[i % 2], f, lit=.45, chim=(.2, .85))
    streets(detail); fountain()
    for x, y, r in ((2.95, -3.5, 0), (-2.95, 3.2, 180), (2.95, 11.2, 0), (-2.95, 21., 180), (2.95, 26.5, 0), (-2.95, 34.5, 180)): lamp(x, y, r)
    for x, y in ((-13.3, 53.5), (3., 49.2), (12.6, 50.5), (-8.2, 67.5), (8.2, 67.5), (-4.8, 71), (4.8, 71)): lamp(x, y, z=0., k=1.1, power=230)
    T = {k: v[2] for k, v in SHOPS.items()}
    for k, w in (('history', 9.), ('land', 8.5), ('ai', 8.5), ('projects', 8.5)): wall_lamp(T[k], .21, 1.9); wall_lamp(T[k], w - .21, 1.9)
    planter(T['history'], 1.9, -.42, .85); planter(T['history'], 7.1, -.42, .85); planter(T['ai'], 1.9, -.42, .85); planter(T['projects'], 6.6, -.42, .85); planter(T['land'], 6.5, -.42, .85)
    place('standing_chalkboard_01', T['history'], (3.05, -1.0, 0), 12, .72); place('wine_barrel_01', T['land'], (.95, -.5, 0), 20, .8); place('wine_barrel_01', right(10.), (5.2, -.5, 0), 70, .9); place('painted_wooden_bench', left(14.), (3.2, -.36, 0), 0, 1.05); place('painted_wooden_bench', right(4.), (1.15, -.36, 0), 0, 1.05); place('potted_plant_01', right(24.5), (.7, -.42, 0), 0, .8); place('potted_plant_01', left(-2.2), (6.7, -.4, 0), 40, .8)
    S = Batch('bollards'); bollards(S, [(x, SQ0 + 1.1) for x in (-1.7, 0, 1.7)]); S.build()
    for x, y, r in ((13.9, 55, -90), (-6.2, 71.3, 0), (6.4, 71.3, 0)): place('painted_wooden_bench', at=(x, y, 0), rz=r, k=1.3)
    if view != 'history' and not WEB: trees()
    history.room(T['history'], 9., 9.2)
    for k, room in shops.ROOMS.items(): room(T[k])
    if WEB: trees()
    # behind the start of the street, and the people to talk to (last, so they leave the others' random choices alone)
    Q.quay(building, near, ground, lamp, wall_lamp); people.person('lamplighter', Matrix.Translation((-3.25, 1.75, PAVE)) @ Matrix.Rotation(math.radians(38), 4, 'Z'), people.LOOKS['lamplighter']); people.person('scholar', Matrix.Translation((-5.3, 51.2, -.02)) @ Matrix.Rotation(math.radians(-32), 4, 'Z'), people.LOOKS['scholar'])
