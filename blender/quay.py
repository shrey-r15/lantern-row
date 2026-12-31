"""Behind the start of the street: a quay and jetty on still water under the galaxy sky, with a boat to row and buoys to mark how far.
It was first modelled north of the square, so it is still built there, then turned half round and set against the end of the street."""
from kit import *
import people
Y0, EDGE = 121., 133.75                      # house fronts, and the edge of the quay
O = Matrix.Translation((0, 128, .13)); LAKE = -.95; DRAWS = 143721      # random numbers used before the approved quay was drawn
HERE_ = Matrix.Translation((0, 104, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')      # where it stands now

def boat(x, y, z, rz):
    """The hull, and two oars laid along its sides. The browser moves all three."""
    T = O @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z'); B = Batch('boat', T); n, m = 14, 9; S = []
    for i in range(n + 1):
        t = i / n * 2 - 1; w = .62 * (1 - abs(t) ** 2.6) ** .8 + .015; lift = .16 * t * t
        S.append([(w * math.sin(a), 1.75 * t, .42 + lift - (.5 + lift * .4) * max(0, math.cos(a)) ** .7) for a in np.linspace(-math.pi / 2, math.pi / 2, m)])
    V = [p for r in S for p in r]; F = [(i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j) for i in range(n) for j in range(m - 1)]
    B.mesh('oxblood', V, [f[::-1] for f in F], smooth=True); B.mesh('ash', [(u * .95, v * .975, h + .015) for u, v, h in V], F, smooth=True)
    for y0 in (-.95, -.05, .85): B.box('ash', -.5 if abs(y0) < .5 else -.42, .5 if abs(y0) < .5 else .42, y0, y0 + .22, .3, .33, .004)
    for q in (-1, 1):                          # gunwales, rowlocks, and a coil of rope in the bow
        for a, b in zip(S, S[1:]): u, v = Vector(a[0 if q < 0 else -1]), Vector(b[0 if q < 0 else -1]); B.beam('oak', u + Z * .012, v + Z * .012, .035, .05, .008)
        B.lathe('iron', [(.03, .43), (.03, .445), (.012, .45), (.012, .475)], (q * .60, .42, 0), 12)
        for e in (-1, 1): B.beam('iron', (q * .60, .42 + e * .006, .47), (q * .60, .42 + e * .032, .53), .010, .010, .002)
    for e in (-1, 1): B.box('oak', -.032, .032, *sorted((e * 1.68, e * 1.775)), -.02, .64, .008)      # stem and stern posts
    for i in range(5): people.tube(B, 'linen', [((.13 - i * .012) * math.cos(a), 1.22 + (.13 - i * .012) * math.sin(a), .16 + i * .017) for a in np.linspace(0, math.tau, 26)], [.011] * 26, 8)
    lantern(B, 0, 1.52, .53, 5); B.build()
    for q, k in ((-1, 'oarL'), (1, 'oarR')):
        W = Batch(k, T @ Matrix.Translation((q * .60, .42, .50)) @ Matrix.Rotation(math.pi, 4, 'Z')); W.lathe('ash', [(0, -.62), (.017, -.62), (.017, -.45), (.021, -.44), (.021, 1.2), (.016, 1.35), (0, 1.36)], n=12, M=Matrix.Rotation(-math.pi / 2, 4, 'X'), cap=False)
        P = [(e * w, y0, c * .006 * (1 if w else 0)) for c in (-1, 1) for y0, w in ((1.18, .020), (1.32, .062), (1.62, .070), (1.70, .052)) for e in (-1, 1)]; f = [(i, i + 1, i + 3, i + 2) for i in (0, 2, 4)]; W.mesh('ash', P, [g[::-1] for g in f] + [tuple(j + 8 for j in g) for g in f] + [(0, 2, 10, 8), (2, 4, 12, 10), (4, 6, 14, 12), (9, 11, 3, 1), (11, 13, 5, 3), (13, 15, 7, 5), (6, 7, 15, 14), (8, 9, 1, 0)]); W.build()

def buoys(B):
    """Lantern buoys in an arc: as far as the boat will go."""
    for d in range(-78, 79, 26):
        x, y = 97 * math.sin(math.radians(d)), 12 + 97 * math.cos(math.radians(d)); B.lathe('oxblood', [(.0, -.3), (.42, -.25), (.5, .05), (.46, .22), (.2, .34)], (x, y, LAKE), 20, cap=False); B.lathe('white', [(.505, .02), (.5, .12), (.482, .16)], (x, y, LAKE), 20, cap=False); B.lathe('iron', [(.2, .33), (.09, 1.1), (.09, 1.14), (0, 1.14)], (x, y, LAKE), 10, cap=False); lantern(B, x, y, LAKE + 1.14, 40, 1.7)

def lantern(B, x, y, z, power, k=1.):
    """Small iron lantern standing on a pier or post."""
    L = lambda m, p, n=12: B.lathe(m, [(r * k, h * k) for r, h in p], (x, y, z), n, cap=False); L('iron', [(.055, 0), (.055, .02), (.03, .04)]); L('glass', [(.045, .04), (.06, .12), (.045, .22)], 14); L('iron', [(.06, .22), (.03, .28), (0, .30)]); L('flame', [(0, .06), (.016, .09), (.01, .14), (0, .17)], 9)
    light('POINT', (x, y, z + .13 * k), power, (1., .6, .28), .03, B.M)

def quay(building, near, ground, lamp, wall_lamp):
    old = set(bpy.data.objects); lit = len(LIGHTS); R.seed(11); R.getrandbits(32 * DRAWS); h = building
    for i, (x1, w, m, r, s, tb) in enumerate(((-4.5, 9.5, 'render_rose', 'tiles', 'l', True), (-14., 9., 'rubble', 'slate', None, False), (14., 9.5, 'render_cream', 'tiles', 'r', True), (23., 9., 'brick', 'slate', None, False))): h(f'Q{i}', near(x1, Y0), w, m, r, 2, D=7., side=s, timber=tb, jetty=.3 * tb, lit=.75, dormers=(i + 1) % 2, chim=(.12, .85), door=('door_teal', 'door_red')[i % 2])
    ground('pavement', 'quayflags', -23, 23, 114., EDGE - .6, .9, 2.6, 0, z=.126, lump=0)
    B = Batch('quay', O); b = B.box; e = EDGE - 128
    for i in range(-26, 26): b('darkstone', i * .9, i * .9 + .888, e - .65, e, -1.6, .03 + .008 * R.random(), .02)
    for q in (-1, 1):
        x = q * 2.55; b('ashlar', x - .36, x + .36, 4.2, 4.92, 0, 1.72, .02, grain=None); b('stone', x - .44, x + .44, 4.12, 5., 1.72, 1.86, .025); b('stone', x - .4, x + .4, 4.16, 4.96, 0, .2, .02); B.lathe('stone', [(.3, 0), (.3, .05), (.16, .1), (.13, .16)], (x, 4.56, 1.86), 24)
        a0, a1 = sorted((x + q * .36, q * 22.4)); b('rubble', a0, a1, 4.36, 4.76, 0, .84, .03); b('stone', a0, a1, 4.28, 4.84, .84, .95, .025); a0, a1 = sorted((q * 22.4, q * 22.9)); b('rubble', a0, a1, -7, e, -1.6, 2.2, .03); b('stone', a0 - .06, a1 + .06, -7, e, 2.2, 2.34, .025)
        B.lathe('iron', [(.05, 0), (.03, .05), (.025, .25)], (x, 4.56, 2.), 14)
        for t in range(4): c, s = math.cos(t * math.pi / 2 + .785), math.sin(t * math.pi / 2 + .785); B.beam('iron', (x + .09 * c, 4.56 + .09 * s, 2.26), (x + .155 * c, 4.56 + .155 * s, 2.66), .014, .014, .002)
        B.lathe('iron', [(.1, 2.24), (.135, 2.26), (.1, 2.28)], (x, 4.56, 0), 4); B.lathe('iron', [(.24, 2.66), (.24, 2.68), (.09, 2.82), (.05, 2.84), (.05, 2.9), (0, 2.96)], (x, 4.56, 0), 4); B.lathe('bulb', [(0, 2.36), (.03, 2.4), (.022, 2.47), (0, 2.52)], (x, 4.56, 0), 12, cap=False); light('POINT', (x, 4.56, 2.45), 130, size=.05, T=O)
    x0, x1 = -.95, .95                          # the jetty
    for i in range(82): y = e + i * .215; b('oak', x0 + R.uniform(-.03, .02), x1 + R.uniform(-.02, .03), y, y + .2, -.09 + R.uniform(-.006, .006), -.045 + R.uniform(-.004, .004), .006)
    for x in (x0 + .12, x1 - .12): b('oak', x - .06, x + .06, e, e + 17.6, -.24, -.1, .01)
    for i in range(8):
        y = 6.6 + i * 2.35
        for s, x in ((-1, x0 - .02), (1, x1 + .02)):
            B.lathe('oak', [(.085, -2.), (.085, .72), (.06, .77), (0, .78)], (x, y, 0), 14)
            if i < 7: q = [Vector((x, y + 2.35 * t, .66 - .2 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 10)]; [B.beam('oak', u, v, .03, .03, .008) for u, v in zip(q, q[1:])]
            if (i, s) in ((2, 1), (5, -1), (7, 1), (7, -1)): lantern(B, x, y, .78, 9)
    boat(2.05, 10.2, LAKE + .07, .08); buoys(B); b('darkstone', -2.42, 2.42, -14.1, -13.98, -.2, .002, .01); B.quad('lake', (-460, e - .2, LAKE), (460, e - .2, LAKE), (460, 460, LAKE), (-460, 460, LAKE))
    for d, top, sd in ((450, 9, 3), (385, 5, 9)):                                   # low hills far across the water
        r = random.Random(sd); ph = [r.uniform(0, 6) for _ in range(4)]; A_ = np.linspace(-1.5, 1.5, 200); z = [LAKE + top * max(.04, .42 + .3 * math.sin(a * 5 + ph[0]) + .2 * math.sin(a * 11 + ph[1]) + .08 * math.sin(a * 27 + ph[2]) + .04 * math.sin(a * 61 + ph[3])) * (.35 + .65 * min(1, abs(a) * 1.7)) * min(1, (1.5 - abs(a)) * 3) for a in A_]
        B.mesh('hill', [(d * math.sin(a), d * math.cos(a), q) for a, t in zip(A_, z) for q in (LAKE, t)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(199)])
    B.build(); lamp(6.6, 124.6, 0, power=340); lamp(-6.6, 124.6, 180, power=340); lamp(16., 127., 0, power=260); lamp(-16., 127., 180, power=260)
    for x, r in ((-5.1, 180), (7.6, 180)): place('painted_wooden_bench', O, (x, 3.55, 0), r, 1.25)
    place('wine_barrel_01', O, (4.4, 3.75, 0), 30, .95); place('wine_barrel_01', O, (-9.2, 3.7, 0), 80, .95)
    for x, r in ((-3.55, 20), (10.4, 80), (-12., 140)): place('potted_plant_01', O, (x, 3.8, 0), r, .9)
    for q in (-1, 1): T = Matrix.Translation((q * 4.5, 119.2, .13)) @ Matrix.Rotation(-q * math.pi / 2, 4, 'Z'); wall_lamp(T, 0, 2.05, 110)      # lanterns lighting the way through from the street
    people.person('boatman', O @ Matrix.Translation((3.5, 3.05, 0)) @ Matrix.Rotation(math.radians(-26), 4, 'Z'), people.LOOKS['boatman'])
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - old: o.matrix_world = HERE_ @ o.matrix_world
    for l in LIGHTS[lit:]: l['p'], l['d'] = tuple(HERE_ @ Vector(l['p'])), tuple(HERE_.to_3x3() @ Vector(l['d']))

def nebula(path, k=1., back=(.0012, .0016, .005)):
    """The galaxy sky as a Blender world. The picture spans 160 degrees round and 80 up, as fourth roots with 12 the brightest."""
    im = bpy.data.images.load(path); im.colorspace_settings.name = 'Non-Color'; im.scale(2080, 1040); w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., :3] ** 4 * 12 * .65 * k; bpy.data.images.remove(im)
    d = w / 160; W, H = int(360 * d), int(180 * d); o = np.zeros((H, W, 4), 'f'); o[..., :3] = back; o[..., 3] = 1; az = (np.arange(w) + .5) / d - 80; el = (np.arange(h) + .5) / d; sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); f = (sm((80 - abs(az)) / 22)[None] * sm((80 - el) / 18)[:, None])[..., None]
    c = (np.arange(w) + int((270 - 80) * d)) % W; r = slice(H // 2, H // 2 + h); o[r, c, :3] = o[r, c, :3] * (1 - f) + a * f
    e = bpy.data.images.new('nebula', W, H, float_buffer=True); e.colorspace_settings.name = 'Non-Color'; e.pixels.foreach_set(o.ravel()); e.pack(); wo = bpy.data.worlds.new('nebula'); wo.use_nodes = True; t = wo.node_tree; t.nodes.clear(); N = lambda q: t.nodes.new('ShaderNode' + q); im, bg, ou = N('TexEnvironment'), N('Background'), N('OutputWorld'); im.image = e; t.links.new(im.outputs[0], bg.inputs[0]); t.links.new(bg.outputs[0], ou.inputs[0]); return wo
