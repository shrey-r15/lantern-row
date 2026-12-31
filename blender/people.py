"""Three townspeople to talk to. Each is built facing local -y, in parts the browser moves: the body, the head and one forearm."""
from kit import *
S_, C_ = math.sin, math.cos

def loft(B, m, rings, n=48, cap=True, **k):
    """Skin through rings of points, bottom to top."""
    P = [p for r in rings for p in r]; F = [(i * n + a, i * n + (a + 1) % n, i * n + n + (a + 1) % n, i * n + n + a) for i in range(len(rings) - 1) for a in range(n)]
    if cap: F.append(tuple((len(rings) - 1) * n + a for a in range(n)))
    B.mesh(m, P, F, smooth=True, shift=False, **k)
def cloth(z, rx, ry, fold=0., k=9, ph=0., y=0., n=48, flat=1.):
    """One ring of a garment. Folds hang round the sides and back; the buttoned front stays flat."""
    out = []
    for i in range(n):
        a = i * math.tau / n; d = abs(math.atan2(S_(a + math.pi / 2), C_(a + math.pi / 2))); f = 1 - flat * math.exp(-(d / .5) ** 2); w = S_(k * a + ph) * .6 + S_(k * 1.7 * a + ph * 2.3 + 1) * .4; r = 1 + fold * f * (w + .25 * abs(w)); out.append((rx * r * C_(a), y + ry * r * S_(a), z))
    return out
def tube(B, m, pts, rad, n=14, **k):
    """A bent sleeve or strand through points, with a radius at each."""
    P = [Vector(p) for p in pts]; rings = []
    for i, (p, r) in enumerate(zip(P, rad)):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(X if abs(t.x) < .8 else Y).normalized(); v = t.cross(u); rings.append([tuple(p + (u * C_(-a * math.tau / n) + v * S_(-a * math.tau / n)) * r) for a in range(n)])
    N = len(rings); F = [(i * n + a, i * n + n + a, i * n + n + (a + 1) % n, i * n + (a + 1) % n) for i in range(N - 1) for a in range(n)]; F += [tuple(range(n)), tuple((N - 1) * n + a for a in range(n))[::-1]]
    B.mesh(m, [p for r in rings for p in r], F, smooth=True, shift=False, **k)
def ball(B, m, c, r, n=16, **k):
    rx, ry, rz = r if isinstance(r, tuple) else (r,) * 3; h = n // 2 + 1; V = [(c[0] + rx * S_(math.pi * i / h) * C_(a * math.tau / n), c[1] + ry * S_(math.pi * i / h) * S_(a * math.tau / n), c[2] - rz * C_(math.pi * i / h)) for i in range(h + 1) for a in range(n)]
    B.mesh(m, V, [(i * n + a, i * n + (a + 1) % n, i * n + n + (a + 1) % n, i * n + n + a) for i in range(h) for a in range(n)], smooth=True, shift=False, **k)

def done(B):
    """Builds a batch without the hard edges that suit walls and furniture."""
    for o in B.build():
        if 'pages' not in o.name and 'oxblood' not in o.name and 'sharp_edge' in o.data.attributes: o.data.attributes.remove(o.data.attributes['sharp_edge'])

FACE = [((0, -1, .0), .012, .16, .34), ((0, -1, -.13), .0165, .15, .12), ((.10, -1, -.17), .005, .07, .07), ((-.10, -1, -.17), .005, .07, .07), ((.36, -1, .13), -.0125, .17, .13), ((-.36, -1, .13), -.0125, .17, .13), ((.3, -1, .36), .0055, .3, .11), ((-.3, -1, .36), .0055, .3, .11), ((.62, -.85, -.1), .006, .25, .2), ((-.62, -.85, -.1), .006, .25, .2),
        ((0, -1, -.36), .0055, .26, .055), ((0, -1, -.44), -.0055, .3, .022), ((0, -1, -.52), .006, .22, .055), ((0, -1, -.64), -.004, .25, .06), ((0, -.9, -.86), .013, .3, .2), ((.7, -.35, -.75), .004, .3, .3), ((-.7, -.35, -.75), .004, .3, .3)]      # direction, how far out, width, height: nose, nostrils, eyes, brow, cheeks, lips, chin, jaw
def skull(d, thin=1.):
    x, y, z = d; r = 1 / math.sqrt((x / .076) ** 2 + (y / .096) ** 2 + (z / .118) ** 2); r *= 1 - .10 * max(0, -z - .25) * (1 + abs(x)); q = 0.
    for (a, b, c), amp, w, h in FACE:
        l = math.sqrt(a * a + b * b + c * c); a, b, c = a / l, b / l, c / l
        if y * b + x * a + z * c < .3: continue
        q += amp * math.exp(-((x - a) / w) ** 2 - ((z - c) / h) ** 2)
    return r * thin + q
def head(B, look):
    """Origin at the middle of the head."""
    skin = look.get('skin', 'skin')
    n, h = 96, 72; dirs = [(S_(math.pi * i / h) * C_(a * math.tau / n), S_(math.pi * i / h) * S_(a * math.tau / n), -C_(math.pi * i / h)) for i in range(h + 1) for a in range(n)]; V = [tuple(c * skull(d) for c in d) for d in dirs]; quad = lambda i, a: (i * n + a, i * n + (a + 1) % n, i * n + n + (a + 1) % n, i * n + n + a)
    B.mesh(skin, V, [quad(i, a) for i in range(h) for a in range(n)], smooth=True, shift=False); tube(B, skin, [(0, .012, -.17), (0, .006, -.1), (0, 0, -.05)], [.05, .047, .05], 20)
    for s in (-1, 1):
        ball(B, 'eye', (s * .0285, -.0815, .0165), .0125, 18); ball(B, look.get('iris', 'iris'), (s * .0282, -.0898, .0150), (.0066, .0046, .0066), 14); ball(B, 'pupil', (s * .0282, -.0932, .0150), (.0030, .0018, .0030), 10); ball(B, skin, (s * .0286, -.0795, .0240), (.0158, .0142, .0098), 18); ball(B, skin, (s * .0286, -.0795, .0048), (.0140, .0126, .0062), 16); ball(B, skin, (s * .0785, .008, .0), (.010, .019, .030), 14)
        tube(B, look['hair'], [(s * .0150, -.0905, .0180), (s * .0286, -.0944, .0198), (s * .0425, -.0870, .0178)], [.0006, .0013, .0006], 8)
        tube(B, look['hair'], [(s * .012, -.1015, .0400), (s * .030, -.1010, .0465), (s * .050, -.0860, .0400)], [.0022, .0042, .0018], 8)
    r = random.Random(look['seed']); ph = [r.uniform(0, 6) for _ in range(6)]
    def shell(test, thick, m, k=17):         # hair and beard: the head's own surface, raised, with locks combed into it
        W = [test(d) for d in dirs]; keep = [quad(i, a) for i in range(h) for a in range(n) if min(W[j] for j in quad(i, a)) > 0]
        if not keep: return
        P = []
        for d, w in zip(dirs, W): a = math.atan2(d[1], d[0]); P.append(tuple(c * (skull(d) - .003 + thick * min(1, max(0, w) * 3) * (1 + .22 * S_(a * k + ph[0] + d[2] * 9) + .12 * S_(a * k * 1.7 + ph[1] - d[2] * 14))) for c in d))
        use = sorted({j for f in keep for j in f}); at = {j: i for i, j in enumerate(use)}; B.mesh(m, [P[j] for j in use], [tuple(at[j] for j in f) for f in keep], smooth=True, shift=False)
    back = lambda d: min(d[2] * .55 + d[1] * 1.05 + .16 + .3 * max(0, abs(d[0]) - .75), 1.)
    shell(back, look.get('mop', .012), look['hair'])
    if look.get('beard'):
        shell(lambda d: min((-.2 - d[2]) * 1.2 + min(0, (.28 - abs(d[0])) * -.0) - max(0, d[1] - .1) * 2 - (1.4 if look['beard'] < .02 and abs(d[0]) < .15 and -.455 < d[2] < -.375 and d[1] < 0 else 0), 1.), look['beard'], look['hair'], 13)
        for s in (-1, 1): tube(B, look['hair'], [(s * .002, -.1085, -.0335), (s * .016, -.1085, -.0375), (s * .032, -.0985, -.0450), (s * .044, -.0850, -.0540)], [.0045, .0075, .0060, .002], 10)
    if look.get('bun'): ball(B, look['hair'], (0, .108, .035), (.042, .036, .042), 20); tube(B, look['hair'], [(-.034, .1, .06), (0, .142, .055), (.034, .1, .06)], [.006, .012, .006], 10)
    hat = look['hat']; H = Matrix.Translation((0, .008, .066)) @ Matrix.Rotation(math.radians(-6), 4, 'X') @ Matrix.Diagonal((.94, 1.12, 1, 1)); L = lambda m, p, n=44: B.lathe(m, p, n=n, M=H, cap=False)
    if hat == 'top': L('felt', [(.084, -.006), (.128, -.002), (.146, .008), (.149, .014), (.145, .016), (.128, .006), (.088, .005), (.087, .03), (.084, .09), (.088, .15), (.094, .176), (.092, .181), (.05, .184), (0, .184)]); L('ribbon', [(.0885, .006), (.0885, .034), (.0865, .035)])
    if hat == 'cap':
        L('felt', [(.086, -.012), (.089, .0), (.089, .026), (.092, .03), (.116, .046), (.119, .054), (.112, .062), (.06, .072), (0, .074)]); L('ribbon', [(.0895, -.006), (.0900, .022), (.0880, .023)]); ball(B, 'gilt', (0, -.0935, .084), (.011, .004, .011), 12)
        P = [(x, -math.sqrt(max(0, .092 ** 2 - x * x)) * 1.1 + .008 - o * (1 - (x / .085) ** 2) ** .7, .060 - o * .42 + e) for e in (0, .003) for o in (0, .022, .045) for x in np.linspace(-.084, .084, 17)]; q = lambda k: [(k + r_ * 17 + i, k + r_ * 17 + i + 1, k + r_ * 17 + 18 + i, k + r_ * 17 + 17 + i) for r_ in range(2) for i in range(16)]; B.mesh('black', P, q(0) + [f[::-1] for f in q(51)], smooth=True, shift=False)
    if hat == 'brim': L('felt', [(.084, -.004), (.13, -.010), (.158, -.004), (.161, .001), (.156, .003), (.13, -.002), (.088, .004), (.086, .03), (.08, .066), (.06, .080), (0, .084)]); L('ribbon', [(.0885, .005), (.0885, .030), (.0865, .031)]); [ball(B, 'coral', (.09 + .012 * C_(a), -.02 + .014 * S_(a), .092 + .006 * S_(a * 2)), (.010, .012, .010), 10) for a in (0, 1.6, 3.1, 4.7)]

def hand(B, w, grip, s, m='glove'):
    """A gloved hand closed round something upright at `grip`."""
    g = Vector(grip); w = Vector(w); a = (g - w).normalized(); ball(B, m, tuple(g - a * .026), (.030, .034, .040), 16); up = Z; side = a.cross(up).normalized() * s
    for i in range(4): z = .030 - i * .0195; tube(B, m, [g - a * .012 + side * .024 + up * z, g + a * .020 + side * .020 + up * z, g + a * .026 - side * .006 + up * (z - .002), g + a * .010 - side * .020 + up * (z - .003)], [.0088, .0095, .0090, .0070], 10)
    tube(B, m, [g - a * .02 - side * .022 + up * .02, g + a * .006 - side * .026 + up * .034, g + a * .022 - side * .012 + up * .036], [.0100, .0095, .0070], 10)
def lantern(B, x, y, z, power):
    """Hand lantern hanging from (x, y, z)."""
    b = z - .335; tube(B, 'iron', [(x + .052 * C_(t), y, b + .235 + .10 * S_(t)) for t in np.linspace(0, math.pi, 12)], [.0035] * 12, 8); L = lambda m, p, n=20: B.lathe(m, p, (x, y, b), n, cap=False)
    L('iron', [(0, 0), (.062, 0), (.064, .018), (.050, .026), (.046, .03)]); L('glass', [(.044, .03), (.055, .09), (.050, .15), (.042, .178)]); L('iron', [(.050, .176), (.056, .186), (.050, .198), (.030, .222), (.034, .230), (.022, .242), (0, .246)]); L('flame', [(0, .05), (.011, .072), (.0085, .098), (0, .125)], 10)
    for t in range(4): c, s = C_(t * math.pi / 2 + .5), S_(t * math.pi / 2 + .5); tube(B, 'iron', [(x + .050 * c, y + .050 * s, b + .026), (x + .061 * c, y + .061 * s, b + .09), (x + .048 * c, y + .048 * s, b + .180)], [.0025] * 3, 6)
    light('POINT', (x, y, b + .09), power, (1., .6, .28), .03, B.M)

def person(key, T, look):
    """Parts key, key_head and key_arm. PIVOTS tells the browser where each turns, in the town's coordinates."""
    k = look.get('tall', 1.); T = T @ Matrix.Scale(k, 4); B = Batch(key, T); c = look['coat']; f = look['seed'] * 1.3; skirt = look.get('skirt')
    if skirt: loft(B, look['under'], [cloth(z, x, y, d, 13, f, n=72, flat=.3) for z, x, y, d in ((.015, .34, .32, .085), (.03, .345, .325, .085), (.3, .285, .265, .06), (.56, .205, .185, .02), (.95, .15, .13, .0))], 72)
    else:
        for s in (-1, 1): tube(B, 'wool_dark', [(s * .085, .01, .09), (s * .088, .012, .35), (s * .09, .01, .7)], [.062, .066, .085], 18); loft(B, 'boot', [[(s * .088 + s * .006 + rx * C_(a), y + ry * S_(a), z) for a in np.linspace(0, math.tau, 24, False)] for z, rx, ry, y in ((0, .046, .132, -.035), (.02, .050, .138, -.036), (.045, .048, .130, -.03), (.075, .044, .098, -.004), (.11, .048, .066, .014), (.17, .056, .064, .012))], 24)
    low = .52 if skirt else .30
    loft(B, c, [cloth(z, x, y, d, 9, f, yy, 72) for z, x, y, d, yy in ((low, .245, .215, .07, .0), (low + .012, .25, .22, .07, .0), (low + .3, .222, .188, .05, .0), (.95, .196, .156, .022, .004), (1.06, .180, .140, .012, .004), (1.2, .198, .146, .0, .002), (1.36, .212, .142, .0, .006), (1.45, .178, .110, .0, .012), (1.50, .100, .080, .0, .012))], 72)
    e = lambda z: next(((y0 + (y1 - y0) * (z - z0) / (z1 - z0)) for (z0, y0), (z1, y1) in zip(E, E[1:]) if z0 <= z <= z1)); E = [(low, .215), (low + .3, .188), (.95, .152), (1.06, .136), (1.2, .144), (1.36, .136), (1.46, .098), (1.7, .09)]
    tube(B, c, [(.012, -e(z) - .003, z) for z in np.linspace(low + .02, 1.34, 14)], [.009] * 14, 10)              # edge of the coat front, and its buttons
    for z in (.92, 1.02, 1.12, 1.22): ball(B, 'brass', (-.022, -e(z) - .006, z), (.0115, .006, .0115), 12); ball(B, 'brass', (.052, -e(z) - .003, z), (.0115, .006, .0115), 12)
    if look.get('belt'): loft(B, 'boot', [cloth(z, .186 + o, .145 + o, n=72, y=.004) for z, o in ((1.035, .002), (1.037, .007), (1.075, .007), (1.077, .002))], 72, cap=False); B.box('brass', -.03, .03, -.160, -.150, 1.032, 1.080, .004)
    if look.get('cape', 1): loft(B, c, [cloth(z, x, y, d, 11, f + 2, .004, 72, .85) for z, x, y, d in ((1.115, .305, .232, .060), (1.125, .309, .236, .060), (1.24, .286, .212, .040), (1.36, .252, .176, .018), (1.44, .200, .130, .004), (1.485, .125, .096, .0), (1.505, .092, .084, .0))], 72, cap=False)
    else:
        for s in (-1, 1): ball(B, c, (s * .176, .006, 1.392), (.066, .072, .074), 22)
    loft(B, c, [cloth(z, x, y, n=48, y=yy, flat=0) for z, x, y, yy in ((1.478, .098, .092, .008), (1.530, .092, .092, .016), (1.555, .100, .100, .022), (1.552, .092, .092, .022), (1.49, .072, .070, .012))], 48, cap=False)      # turned-up collar
    r = random.Random(look['seed'] + 5); W = look['scarf']                                                         # scarf wound twice, one end hanging
    for z, q, t in ((1.500, .083, .028), (1.532, .076, .026)): p = [(q * 1.04 * C_(a), .004 + q * S_(a), z + .010 * S_(a + 1 + z * 40)) for a in np.linspace(0, math.tau, 40)]; tube(B, W, p, [t * (1 + .10 * S_(i / 39 * math.tau * 6)) for i in range(40)], 14)
    rows = [[(.050 + .034 * u + .006 * S_(j * .9), -e(max(1.0, 1.47 - j * .035)) - .020 - .008 * C_(u * 3) - (.09 if look.get('cape', 1) and j > 1 else .035 * j) * min(1, (j + 1) / 4) + .010 * S_(j * .8), 1.500 - j * .036) for u in np.linspace(-1, 1, 7)] for j in range(11)]; V = [p for q in rows for p in q]; V += [(x, y + .008, z) for x, y, z in V]; g = [(j * 7 + i, j * 7 + 7 + i, j * 7 + 8 + i, j * 7 + 1 + i) for j in range(10) for i in range(6)]; B.mesh(W, V, g + [tuple(i + 77 for i in q)[::-1] for q in g], smooth=True, shift=False)
    # the still arm holds the lantern (or the lamplighter's pole)
    s = -1; el, w = (s * .262, .035, 1.13), (s * .285, -.175, 1.085); g = (s * .290, -.232, 1.092); tube(B, c, [(s * .215, .012, 1.36), (s * .252, .030, 1.24), el, (s * .276, -.07, 1.108), w], [.057, .058, .058, .052, .055], 18); tube(B, 'linen', [(s * .284, -.165, 1.087), (s * .287, -.190, 1.087)], [.043, .041], 16); hand(B, w, g, s)
    if look.get('pole'): B.lathe('oak', [(.0, 0), (.013, 0), (.0125, 2.5), (0, 2.5)], (g[0], g[1], .0), 12); B.lathe('brass', [(.016, 2.44), (.018, 2.5), (.028, 2.56), (.022, 2.62), (.008, 2.64), (0, 2.64)], (g[0], g[1], 0), 16); B.lathe('flame', [(0, 2.635), (.012, 2.665), (.008, 2.70), (0, 2.735)], (g[0], g[1], 0), 10, cap=False); light('POINT', (g[0], g[1], 2.69), 9, (1., .6, .28), .03, B.M)
    else: lantern(B, g[0], g[1], g[2] + .004, 5)
    light('POINT', (.35, -1.15, 1.62), look.get('glow', 4), (1., .72, .45), .25, T).visible_camera = False       # so the face can be read under the hat
    done(B)
    A = Batch(key + '_arm', T); s = 1; el, w = Vector((s * .262, .030, 1.125)), Vector((s * .225, -.180, 1.115)); g = Vector((s * .200, -.235, 1.130)); tube(A, c, [(s * .214, .012, 1.35), (s * .250, .028, 1.23), el, (s * .252, -.075, 1.112), w], [.057, .058, .058, .052, .055], 18); tube(A, 'linen', [w + Vector((0, .01, 0)), w + Vector((-.006, -.016, .002))], [.043, .041], 16)
    if look.get('book'): hand(A, w, g + Vector((-.012, 0, -.03)), s); A.box('oxblood', .085, .270, -.262, -.225, 1.115, 1.355, .004); A.box('pages', .092, .264, -.257, -.230, 1.121, 1.349, .002); A.box('gilt', .125, .232, -.2635, -.262, 1.29, 1.30, .001)
    elif look.get('pipe'): hand(A, w, g, s); tube(A, 'oak', [g + Vector((-.01, -.03, .05)), g + Vector((-.05, -.05, .055)), g + Vector((-.10, -.045, .085))], [.006, .005, .004], 10); A.lathe('oak', [(0, -.012), (.015, -.006), (.018, .02), (.016, .04), (.012, .041), (.011, .02), (0, .018)], tuple(g + Vector((-.004, -.028, .045))), 18, cap=False)
    else: hand(A, w, g, s)
    done(A); D = Batch(key + '_head', T @ Matrix.Translation((0, -.004, 1.655))); head(D, look); done(D)
    return dict(at=T @ Vector((0, 0, 0)), head=T @ Vector((0, .012, 1.56)), arm=T @ Vector(el), front=(T.to_3x3() @ Vector((0, -1, 0))).normalized())

LOOKS = {'lamplighter': dict(seed=3, coat='wool_brown', scarf='wool_red', hair='hair_grey', hat='top', beard=.012, pole=1, glow=7, tall=1.0),
         'boatman': dict(seed=7, coat='wool_navy', scarf='wool_cream', hair='hair_white', hat='cap', beard=.030, belt=1, pipe=1, tall=1.04),
         'scholar': dict(seed=11, coat='wool_plum', scarf='wool_gold', hair='hair_brown', hat='brim', bun=1, mop=.014, skin='skin_deep', iris='iris_dark', skirt=1, under='wool_dark', book=1, glow=8, tall=.95)}
