"""Bakes the town's Cycles light for the browser and writes everything the website loads into world/.
blender -b --python blender/bake.py -- [texel density, 1 = full] [samples] [folder, world] [zones, all]
The town is split into zones (the street, the square, each shop, the quay), each with its own light and meshes in world/<zone>/. Flat faces get their own rectangle in a light atlas; scanned models and lettering carry light per vertex.
Light is stored as (L / LMAX) ** (1/4) in 8 bits."""
import gzip, json, os, subprocess, sys, tempfile, time
os.environ['NIGHT_WEB'] = '1'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from kit import *
import town
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; Q = float(arg[0]) if arg else 1.; SPP = int(arg[1]) if len(arg) > 1 else 128
OUT = os.path.abspath(arg[2]) if len(arg) > 2 else os.path.normpath(os.path.join(HERE, '..', 'world')); ONLY = arg[3].split(',') if len(arg) > 3 else None; TMP = tempfile.mkdtemp() + '/'; LMAX, SIZE = 12., 4096 if Q > .6 else 2048
os.makedirs(OUT + '/tex', exist_ok=True); clock = time.time()
def log(*a): print('BAKE', round(time.time() - clock), 's', *a, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
town.town('street'); SUN = town.moonlight('street')
for im in bpy.data.images:            # bounced light only needs each surface's rough colour; full 2K textures would fill 8 GB of memory
    if not im.filepath.endswith('.hdr') and max(im.size) > 256: im.scale(256, 256)
log('town built'); p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for q in p.devices: q.use = q.type == 'METAL'
S.render.engine = 'CYCLES'; k = S.cycles; k.device = 'GPU'; k.use_light_tree = True; k.max_bounces = 8; k.diffuse_bounces = 5; k.transparent_max_bounces = 24; k.caustics_reflective = k.caustics_refractive = False; k.sample_clamp_indirect = 6
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35
HALF = town.HALF; SIZES = {k: (9., 9.2) if k == 'history' else (8.5, 8.5) for k in town.SHOPS}
def box(k, x0, x1, y0, y1, z0, z1): T = town.SHOPS[k][2]; c = [T @ Vector(p) for p in ((x0, y0, z0), (x1, y1, z1))]; return np.array([[min(a, b) for a, b in zip(*c)], [max(a, b) for a, b in zip(*c)]])
INSIDE = {k: box(k, .1, w - .1, .12, D + .2, -.2, 3.67) for k, (w, D) in SIZES.items()}
def room(p): return next((k for k, b in INSIDE.items() if (np.array(p) > b[0]).all() and (np.array(p) < b[1]).all()), None)
GATE = -10.02    # south of here is the quay, lit by its own galaxy sky as well as the moon
MOVES = {'boat', 'oarL', 'oarR', *(k + e for k in town.people.LOOKS for e in ('', '_arm', '_head'))}      # what the browser moves: kept as separate meshes, whole on every side
ZONES = {'street': ((0, 9.5, 1.7), [[-4, -11, -.2], [4, 90, 60]]), 'square': ((-7, 49, 1.7), [[-17, 42, -.2], [17, 74, 60]]), 'quay': ((0, -22.5, 1.8), [[-23, -316, -.2], [23, -17, 90]]), 'history': ((-8.4, 9.2, 1.75), box('history', .22, 8.78, .1, 8.9, 0, 3.62)),
         **{k: (tuple(town.SHOPS[k][2] @ Vector((4.25, 5.9, 1.62))), box(k, .22, 8.28, .1, 8.2, 0, 3.62)) for k in ('land', 'ai', 'projects')}}      # where each zone's reflections are taken from, and the box they are drawn on

# ---------- images ----------
def pixels(im): a = np.empty(im.size[0] * im.size[1] * 4, 'f'); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
def write(a, name, kind='WEBP', quality=92):
    im = bpy.data.images.new(name, a.shape[1], a.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color'; b = np.ones((*a.shape[:2], 4), 'f'); b[..., :3] = a[..., :3]
    im.pixels.foreach_set(b.ravel()); im.file_format = kind; os.makedirs(os.path.dirname(f'{OUT}/{name}'), exist_ok=True); im.save(filepath=f'{OUT}/{name}', quality=quality); bpy.data.images.remove(im)
def encode(a, top=LMAX): return np.clip((np.clip(a, 0, top) / top) ** .25 + (np.random.default_rng(1).random(a.shape) - .5) / 255, 0, 1).astype('f')
def exr(): im = bpy.data.images.load(TMP + 'r.exr'); a = pixels(im); bpy.data.images.remove(im); return a
def shoot(w, h, spp, denoise=True):
    r = S.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; k.samples = spp; k.use_denoising = denoise; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = TMP + 'r.exr'
    bpy.ops.render.render(write_still=True); return exr()
def camera(at):
    c = bpy.data.cameras.new('pano'); c.type = 'PANO'; (c if hasattr(c, 'panorama_type') else c.cycles).panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 2000
    o = bpy.data.objects.new('pano', c); S.collection.objects.link(o); o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.pi / 2, 4, 'X'); S.camera = o; return o

def probes():
    """What shiny things reflect: one panorama in each zone. Then the sky and the colour table."""
    for n, (at, _) in ZONES.items():
        if not os.path.exists(f'{OUT}/{n}/env.webp'): turn(n, 1); camera(at); write(encode(shoot(1024, 512, 48), 60.), n + '/env.webp', quality=95); log('panorama', n)
    turn('street')
    if os.path.exists(OUT + '/sky.webp'): return
    hid = [o for o in S.objects if o.type in ('MESH', 'FONT', 'LIGHT')]
    for o in hid: o.hide_render = True
    camera((0, 0, 1.7)); a = shoot(4096, 2048, 16, False); write(encode(a[1000:, :, :] * 4), 'sky.webp', quality=95)
    for o in hid: o.hide_render = False
    n = 48; g = 2. ** (np.arange(n) / (n - 1) * 16 - 11); a = np.ones((n, n * n, 4), 'f'); a[..., 0] = np.tile(g, n); a[..., 1] = g[:, None]; a[..., 2] = np.repeat(g, n)
    im = bpy.data.images.new('lut', n * n, n, float_buffer=True); im.pixels.foreach_set(a.ravel()); r = S.render.image_settings; r.file_format = 'PNG'; r.color_depth = '8'; r.color_mode = 'RGB'; im.save_render(OUT + '/lut.png', scene=S); log('sky, colours')

def paint_textures():
    """Rugs, the globe and the estate map become ordinary pictures."""
    S.cycles.samples = 16
    plane = lambda: bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 300)); sphere = lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(9, 0, 300))
    for n, (w, h), make in (('rug', (1024, 768), plane), ('rug_blue', (1024, 768), plane), ('estate', (1024, 856), plane), ('globe', (1024, 512), sphere)):
        if os.path.exists(f'{OUT}/tex/{n}.jpg'): continue
        make(); o = bpy.context.object; o.data.materials.append(get(n)); im = bpy.data.images.new('t', w, h); t = get(n).node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = im; t.nodes.active = q
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=4)
        im.file_format = 'JPEG'; im.save(filepath=f'{OUT}/tex/{n}.jpg', quality=88); t.nodes.remove(q); bpy.data.objects.remove(o); bpy.data.images.remove(im)

# ---------- geometry ----------
UNLIT = {*GLOWS, 'embers', 'fire', 'clockface', 'stained'}; CLEAR = {'glass', 'water', 'lake'}; TWO = {'curtain', 'glass', 'water', 'shade', 'fire', 'iron', 'brass'}
grid = lambda X, Y, Z=(-2.3, 2.5): np.array([(x, y, z) for x in X for y in Y for z in Z], 'f')
road, plaza = grid((-3.9, 3.9), (-9, 60)), grid((-15.5, 15.5), (42.5, 73.5)); pier = np.r_[grid((-3.5, 3.5), (-9, -17), (.5, 2.5)), grid((-21.5, 21.5), (-17.5, -27.5), (.5, 2.5)), grid((-.7, .7), (-29, -47), (-4.5, 2.5)), grid((-75, 0, 75), (-34, -80, -125), (-1.2, .6))]; shop = {k: grid(b[:, 0] + (.3, -.3), b[:, 1] + (.3, -.3), (1., 2.6)) for k, b in INSIDE.items()}; BUILT = {'L6', 'R6'}      # these two face the square from the street's end

class Part:
    """Plain arrays for one mesh in world space."""
    def __init__(s, o, dg):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); s.ok = len(me.polygons) > 0
        if not s.ok: return
        me.calc_loop_triangles(); nl, nf = len(me.loops), len(me.polygons); g = lambda c, a, n, t='f': (lambda b: (c.foreach_get(a, b), b)[1])(np.empty(n, t))
        s.v = g(me.vertices, 'co', len(me.vertices) * 3).reshape(-1, 3); s.li = g(me.loops, 'vertex_index', nl, 'i'); s.nr = g(me.corner_normals, 'vector', nl * 3).reshape(-1, 3)
        s.st, s.ct = g(me.polygons, 'loop_start', nf, 'i'), g(me.polygons, 'loop_total', nf, 'i'); s.mi = g(me.polygons, 'material_index', nf, 'i'); s.c = g(me.polygons, 'center', nf * 3).reshape(-1, 3); s.n = g(me.polygons, 'normal', nf * 3).reshape(-1, 3)
        s.tri = g(me.loop_triangles, 'loops', len(me.loop_triangles) * 3, 'i').reshape(-1, 3); s.tf = g(me.loop_triangles, 'polygon_index', len(me.loop_triangles), 'i')
        s.uv = g(me.uv_layers[0].data, 'uv', nl * 2).reshape(-1, 2) if len(me.uv_layers) else np.zeros((nl, 2), 'f'); s.col = g(me.color_attributes['col'].data, 'color', nl * 4).reshape(-1, 4)[:, :3] if 'col' in me.color_attributes else np.ones((nl, 3), 'f')
        s.round = g(me.attributes['round'].data, 'value', nf, '?') if 'round' in me.attributes else np.zeros(nf, bool); s.mats = [m for m in me.materials] or [None]; bpy.data.meshes.remove(me)

def seen(p, two, k):
    """Faces turned towards somewhere a visitor (or the wet ground's reflection) can stand."""
    d = (p.c * p.n).sum(1); see = lambda B: (p.n @ B.T).max(1) > d; f = see(road)
    if k: f |= see(shop[k])
    else:
        f |= see(plaza) & (p.c[:, 1] > 33) | see(pier) & ((p.c[:, 1] < 45) | (p.c[:, 2] > 5))
        for q, b in INSIDE.items(): f |= see(shop[q]) & (p.c[:, 1] > b[0][1] - .3) & (p.c[:, 1] < b[1][1] + .3) & (p.c[:, 0] * b[0][0] > 0)       # a shop's own front, from inside
    return (f | two) & (p.c[:, 2] > np.where(p.c[:, 1] < GATE, -1.9, -.3))

def soup(name, parts, bakeuv=None):
    """One mesh out of many faces, each corner its own vertex."""
    V = np.concatenate([a['v'] for a in parts]); n = np.concatenate([a['ct'] for a in parts]); mats = []; mi = []
    for a in parts:
        if a['m'] not in mats: mats.append(a['m'])
        mi.append(np.full(len(a['ct']), mats.index(a['m'])))
    me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index', np.arange(len(V), dtype='i')); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(n)[:-1]].astype('i')); me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', np.concatenate(mi).astype('i')); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate([a['uv'] for a in parts]).astype('f').ravel())
    if bakeuv is not None: me.uv_layers.new(name='Bake').data.foreach_set('uv', bakeuv.astype('f').ravel())
    c = np.concatenate([a['col'] for a in parts]); me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[c, np.ones(len(c))].astype('f').ravel())
    me.uv_layers['UVMap'].active_render = True; me.polygons.foreach_set('use_smooth', np.ones(len(n), bool)); me.normals_split_custom_set(np.concatenate([a['nr'] for a in parts]).astype('f'))
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

def cut(p, faces, m):
    """The chosen faces of a part as stand-alone corners."""
    idx = np.concatenate([np.arange(a, a + c) for a, c in zip(p.st[faces], p.ct[faces])]) if len(faces) else np.zeros(0, 'i')
    remap = np.full(len(p.li), -1); remap[idx] = np.arange(len(idx)); keep = np.zeros(len(p.ct), bool); keep[faces] = True
    return dict(m=m, v=p.v[p.li[idx]], nr=p.nr[idx], uv=p.uv[idx], col=p.col[idx], ct=p.ct[faces], c=p.c[faces], tri=remap[p.tri[keep[p.tf]]])

def layout(parts, scale):
    """Gives every face a rectangle of texels, big ones in atlas 0 and slivers in atlas 1."""
    rect = []; walk = np.array([[0, y] for y in range(-6, 47, 4)] + [[9 * math.cos(a), 57 + 9 * math.sin(a)] for a in np.linspace(0, math.tau, 9)[:-1]] + [[x, y] for x in (-13, 13) for y in (46, 57, 69)] + [(0, -14), (0, -22), (-8, -23), (8, -23), (-16, -23), (16, -23), (0, -30), (0, -37), (0, -45)], 'f')
    for a in parts:
        d = np.linalg.norm(a['c'][:, None, :2] - walk[None], axis=2).min(1); hi = np.maximum(a['c'][:, 2] - 4, 0); st = np.r_[0, np.cumsum(a['ct'])[:-1]]
        for f, (s, c) in enumerate(zip(st, a['ct'])):
            P = a['v'][s:s + c]; e = np.roll(P, -1, 0) - P; l = np.linalg.norm(e, axis=1); j = int(l.argmax()); t = e[j] / max(l[j], 1e-9)
            dens = (62. if a['zone'] in INSIDE else 34. / (1 + max(d[f] - 5, 0) * .11 + hi[f] * .12)) * scale
            if c == 4: w, h = max(l[0], l[2]), max(l[1], l[3]); q = None
            else:
                nrm = np.cross(e[j], np.roll(e, -1, 0)[j]); b = np.cross(nrm / max(np.linalg.norm(nrm), 1e-12), t); x, y = P @ t, P @ b; x, y = x - x.min(), y - y.min(); w, h = x.max(), y.max(); q = np.c_[x / max(w, 1e-9), y / max(h, 1e-9)]
            lo = 1 if c == 4 else 3; W, H = min(max(lo, math.ceil(w * dens)), 1500), min(max(lo, math.ceil(h * dens)), 1500); rect.append((W, H, q))
    ret = []
    for big in (True, False):
        ids = [i for i, r in enumerate(rect) if (min(r[0], r[1]) >= 7) == big]; ids.sort(key=lambda i: -rect[i][1]); g = 3 if big else 0; x = y = row = 0; at = {}
        for i in ids:
            W, H, _ = rect[i]
            if x + W + g > SIZE: x = 0; y += row; row = 0
            at[i] = (x, y); x += W + g; row = max(row, H + g)
        ret.append((at, y + row))
    return rect, ret

def atlas_bake(o, n, height, kind='DIFFUSE'):
    im = bpy.data.images.new(f'light{n}', SIZE, height, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; nodes = []
    for m in o.data.materials: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = im; m.node_tree.nodes.active = q; nodes.append((m, q))
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; k.samples = 1 if kind == 'POSITION' else SPP if n == 0 else SPP * 2
    bpy.ops.object.bake(type=kind, pass_filter={'DIRECT', 'INDIRECT'}, margin=3 if n == 0 else 2, margin_type='EXTEND', uv_layer='Bake', use_clear=True)
    for m, q in nodes: m.node_tree.nodes.remove(q)
    a = pixels(im)[..., :3].copy(); bpy.data.images.remove(im); return a

def smooth(a, owner, times=3):
    """Evens out grain along each sliver without ever mixing in its neighbours on the atlas."""
    a = np.minimum(a, 40)
    for _ in range(times):
        for ax in (0, 1):
            s, n = a * 2, np.full(owner.shape, 2., 'f')
            for d in (1, -1): same = (np.roll(owner, d, ax) == owner) & (owner >= 0); s += np.roll(a, d, ax) * same[..., None]; n += same
            a = s / n[..., None]
    return a

def denoise(a):
    """Runs the atlas through Open Image Denoise with a compositor-only scene."""
    global S
    im = bpy.data.images.new('n', a.shape[1], a.shape[0], float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], 'f')]).astype('f').ravel()); im.update()
    s = bpy.data.scenes.new('den'); g = bpy.data.node_groups.new('den', 'CompositorNodeTree'); s.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    i, d, o = g.nodes.new('CompositorNodeImage'), g.nodes.new('CompositorNodeDenoise'), g.nodes.new('NodeGroupOutput'); i.image = im; g.links.new(i.outputs[0], d.inputs[0]); g.links.new(d.outputs[0], o.inputs[0])
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = a.shape[1], a.shape[0], 100; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = TMP + 'r.exr'
    s.camera = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(s.camera); bpy.ops.render.render(write_still=True, scene='den'); out = exr()[..., :3].copy(); bpy.data.scenes.remove(s); return out

GALAXY = {0: S.world}
def main():
    probes(); paint_textures()      # delete a zone's env.webp, or world/, to redo them
    dg = bpy.context.evaluated_depsgraph_get(); flat, model, raw = ({z: [] for z in ZONES} for _ in range(3)); hidden, glow = [], []; moon = bpy.data.objects.get('moon')
    for o in list(S.objects):
        if o.type not in ('MESH', 'FONT') or o is moon: continue
        p = Part(o, dg)
        if not p.ok: continue
        own, name = o.type == 'MESH' and '.' in o.name and o.name.split('.')[1] in M, o.name.split('.')[0]
        batch = own or name in ('road', 'square', 'pavement') or (len(p.ct) < 1500 or len(p.ct) < 9000 and any(m and 'grandfather' in m.name for m in p.mats)) and o.type == 'MESH'
        for i, m in enumerate(p.mats):
            f = np.nonzero(p.mi == i)[0]; n = m.name if m else 'black'
            if not len(f): continue
            k = room(p.c[f].mean(0)) if not own or name == 'room' else None; vis = seen(p, n in TWO or not batch and n not in M or name in MOVES, k)[f]; out = (p.c[f, 1] > 41.95) | (name in BUILT)
            if n in UNLIT or n in CLEAR: glow.append(cut(p, f, m))
            elif (~vis).any(): hidden.append(cut(p, f[~vis], m))
            far = p.c[f, 1] < GATE; part = name if name in MOVES else ''
            for z, g in ((k, f[vis]),) if k else (('street', f[vis & ~out & ~far]), ('square', f[vis & out]), ('quay', f[vis & far])):
                if n in UNLIT or n in CLEAR or not batch: parts = ((raw if n in UNLIT or n in CLEAR else model, g),)
                else: parts = (flat, g[~p.round[g]]), (model, g[p.round[g]])
                for to, h in parts:
                    if len(h): to[z].append(dict(cut(p, h, m), zone=z, part=part))
        bpy.data.objects.remove(o)          # everything is rebuilt below; a leftover copy would shade its twin
    for z in ZONES: log(z, 'faces', sum(len(a['ct']) for a in flat[z]), 'model corners', sum(len(a['v']) for a in model[z]))
    # the light must fall on plain matt surfaces: no bump, no metal
    for m in bpy.data.materials:
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.type in ('NORMAL_MAP', 'BUMP'): n.inputs['Strength'].default_value = 0; [m.node_tree.links.remove(l) for l in n.inputs['Strength'].links]
            if n.type == 'BSDF_PRINCIPLED': i = n.inputs['Metallic']; [m.node_tree.links.remove(l) for l in i.links]; i.default_value = 0
    soup('hidden', hidden); soup('glow', glow); plan = {z: atlas(z, flat[z]) + (soup(z + '.models', model[z]),) for z in ZONES}; log('scene ready')
    for z in ONLY or ZONES: turn(z); bake(z, *plan[z], model[z], raw[z])

def atlas(z, flat):
    """Lays a zone's flat faces out on its two light atlases."""
    scale = Q
    while True:
        rect, ((at0, h0), (at1, h1)) = layout(flat, scale)
        if max(h0, h1) <= SIZE: break
        scale *= .88
    log(z, 'atlas heights', h0, h1, 'at density', round(scale, 2)); hs = [max(256, -(-h // 64) * 64) for h in (h0, h1)]; i = 0; sets = ([], []); owner = np.full((hs[1], SIZE), -1, 'i')
    for a in flat:
        nf = len(a['ct']); st = np.r_[0, np.cumsum(a['ct'])[:-1]]; which = np.zeros(nf, 'i'); full = np.zeros((len(a['v']), 2)); inset = full.copy()
        for f in range(nf):
            W, H, q = rect[i]; b = 0 if i in at0 else 1; x, y = (at0, at1)[b][i]; which[f] = b; owner[y:y + H, x:x + W] = i if b else owner[y:y + H, x:x + W]; s, c = st[f], a['ct'][f]; q = np.array([(0, 0), (1, 0), (1, 1), (0, 1)]) if q is None else q
            full[s:s + c] = (np.array((x, y)) + q * (W, H)) / (SIZE, hs[b]); inset[s:s + c] = (np.array((x + .5, y + .5)) + q * (W - 1, H - 1)) / (SIZE, hs[b]); i += 1
        lf = np.repeat(which, a['ct'])
        for b in (0, 1):
            if not (which == b).any(): continue
            r = np.full(len(lf), -1); r[lf == b] = np.arange((lf == b).sum()); t = a['tri'][lf[a['tri'][:, 0]] == b]
            sets[b].append(dict(m=a['m'], part=a['part'], v=a['v'][lf == b], nr=a['nr'][lf == b], uv=a['uv'][lf == b], col=a['col'][lf == b], ct=a['ct'][which == b], tri=r[t], full=full[lf == b], l=inset[lf == b]))
    return sets, hs, owner, [soup(f'{z}.flat{b}', sets[b], np.concatenate([a['full'] for a in sets[b]])) for b in (0, 1)]

def turn(z, k=7.):
    """The sky and moon for a zone. The galaxy lights the quay more strongly than it looks, so its colours reach the stone."""
    SUN.matrix_world = town.sunward(z).to_track_quat('Z', 'Y').to_matrix().to_4x4(); q = z == 'quay'; bpy.data.objects['moon'].hide_render = q
    if q and k not in GALAXY: GALAXY[k] = town.Q.nebula(OUT + '/nebula.webp', k, (.0012, .0016, .005) if k == 1 else (.014, .017, .042))
    S.world = GALAXY[k] if q else GALAXY[0]
FADE = {'square': lambda y: (y - 42.5) / 9.5, 'quay': lambda y: (-10. - y) / 9}
def bake(z, sets, hs, owner, obs, mo, model, raw):
    for b in (0, 1):
        a = atlas_bake(obs[b], b, hs[b])
        if z in FADE and b == 0:                                # the sky or the moon's angle differs from the street's: fade the ground from one to the other
            turn('street'); near = atlas_bake(obs[b], b, hs[b]); turn(z); at = atlas_bake(obs[b], b, hs[b], 'POSITION'); t = np.clip(FADE[z](at[..., 1]), 0, 1); t = np.maximum(t * t * (3 - 2 * t), at[..., 2] > .35)[..., None]; a = a * t + near * (1 - t)
        write(encode(denoise(a) if b == 0 else smooth(a, owner)), f'{z}/light{b}.webp', quality=93); log(z, 'light', b, a.shape, 'mean', round(float(a.mean()), 3), '99.9%', round(float(np.percentile(a, 99.9)), 2))
    c = mo.data.color_attributes.new('L', 'FLOAT_COLOR', 'CORNER'); mo.data.color_attributes.active_color = c; mo.data.color_attributes.render_color_index = list(mo.data.color_attributes).index(mo.data.color_attributes['L']); bpy.ops.object.select_all(action='DESELECT'); mo.select_set(True); bpy.context.view_layer.objects.active = mo; k.samples = SPP * 2
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); L = np.empty(len(mo.data.loops) * 4, 'f'); mo.data.color_attributes['L'].data.foreach_get('color', L); L = L.reshape(-1, 4)[:, :3]; log(z, 'light on models', round(float(L.mean()), 3)); j = 0
    for a in model:                                             # smooth over corners that share a point and a direction
        n = len(a['v']); q = L[j:j + n]; j += n; _, inv = np.unique(np.c_[np.round(a['v'] * 2000), np.round(a['nr'] * 1.5)].astype('i8'), axis=0, return_inverse=True); inv = inv.ravel(); w = np.bincount(inv); p = np.stack([np.bincount(inv, np.minimum(q[:, e], 40)) / w for e in range(3)], 1); t = inv[a['tri']]
        for _ in range(2): p = p * .5 + .5 * np.stack([(np.bincount(t.ravel(), p[:, e][t].sum(1).repeat(3), len(p))) / np.maximum(np.bincount(t.ravel(), minlength=len(p)) * 3, 1) for e in range(3)], 1)
        a['L'] = p[inv]
    export(z, [(0, a) for a in sets[0]] + [(1, a) for a in sets[1]] + [(2, a) for a in model] + [(3, a) for a in raw])

# ---------- files for the browser ----------
def pictures(used):
    """Small pictures of each scan and model texture, and a description of each surface."""
    mats = {}
    def webp(src, dst, size):
        if not os.path.exists(f'{OUT}/tex/{dst}'): im = bpy.data.images.load(src); im.scale(size, size); im.file_format = 'WEBP'; im.save(filepath=f'{OUT}/tex/{dst}', quality=90); bpy.data.images.remove(im)
        return dst
    for n in used:
        if n in SCANS: s = SCANS[n]; mats[n] = dict(kind='scan', **{q: v for q, v in s.items() if q != 'tex'}, **{q: webp(f"{A}/{s['tex']}/{f}.jpg", f"{s['tex']}_{f}.webp", 1024) for q, f in (('diff', 'diff'), ('nor_', 'nor'), ('rough_', 'rough'))})
        elif n in PAINTS: mats[n] = dict(kind='paint', **PAINTS[n])
        elif n in GLOWS: mats[n] = dict(kind='glow', **GLOWS[n])
        elif n in M: mats[n] = dict(kind=n)
    for d in sorted(os.listdir(A)):
        f = f'{A}/{d}/{d}.gltf'
        if not os.path.exists(f): continue
        g = json.load(open(f)); uri = lambda t: f"{A}/{d}/" + g['images'][g['textures'][t['index']]['source']]['uri']; big = 1024 if d in ('WoodenTable_01', 'GreenChair_01', 'marble_bust_01', 'street_lamp_01', 'vintage_grandfather_clock_01', 'dutch_ship_medium', 'fancy_picture_frame_01', 'gothic_statue', 'painted_wooden_bench') else 512
        for m in g['materials']:
            n = m['name']
            if n not in used: continue
            pb = m.get('pbrMetallicRoughness', {}); o = dict(kind='model', c=pb.get('baseColorFactor', [1, 1, 1, 1])[:3], rough=pb.get('roughnessFactor', 1), metal=pb.get('metallicFactor', 1), mask=m.get('alphaMode') == 'MASK')
            for key, t in (('diff', pb.get('baseColorTexture')), ('nor', m.get('normalTexture')), ('arm', pb.get('metallicRoughnessTexture'))):
                if not t: continue
                src = uri(t)
                if key == 'diff' and o['mask']: dst = f'{n}_diff.png'; os.path.exists(f'{OUT}/tex/{dst}') or subprocess.run(['sips', '-Z', '512', '-s', 'format', 'png', src, '--out', f'{OUT}/tex/{dst}'], check=True, capture_output=True); o[key] = dst
                else: o[key] = webp(src, f'{n}_{key}.webp', big)
            mats[n] = o
    return mats

def steps(c, t):
    """Each number as its step from the one before, low bytes together. Packs a third smaller; town.js undoes it."""
    a = np.ascontiguousarray(c).view(t).reshape(len(c), -1); d = a.copy(); d[1:] -= a[:-1]; return np.ascontiguousarray(d.T).view('u1').reshape(-1, a.itemsize).T

def export(z, items):
    groups = {}
    for kind, a in items: groups.setdefault((kind, a['m'].name if a['m'] else 'black', a['part']), []).append(a)
    blob, meshes, off = [], [], 0
    def add(x): nonlocal off; b = x.tobytes(); b += b'\0' * (-len(b) % 4); blob.append(b); off += len(b); return off - len(b)
    for (kind, n, part), L in sorted(groups.items(), key=lambda g: g[0]):
        v = np.concatenate([a['v'] for a in L]); nr = np.concatenate([a['nr'] for a in L]); uv = np.concatenate([a['uv'] for a in L]).copy(); s = np.cumsum([0] + [len(a['v']) for a in L]); tri = np.concatenate([a['tri'] + b for a, b in zip(L, s)])
        if n == 'books': uv = np.floor(uv) % 48 + uv % 1 * .96 + .02
        rows = [v[:, [0, 2, 1]] * (1, 1, -1), nr[:, [0, 2, 1]] * (1, 1, -1), uv]
        if kind < 2: rows.append(np.concatenate([a['l'] for a in L]))
        extra = np.concatenate([a['L'] for a in L]) if kind == 2 else np.concatenate([a['col'] for a in L]) if n == 'books' else None
        if extra is not None: extra = (encode(extra) if kind == 2 else np.clip(extra, 0, 1) ** .5)
        lo = rows[0].min(0); ext = float((rows[0].max(0) - lo).max()) or 1.; ul = uv.min(0); ue = np.maximum(uv.max(0) - ul, 1e-6)
        q = np.c_[np.round((rows[0] - lo) / ext * 65535), np.zeros(len(v))].astype('<u2'); nq = np.c_[np.round(rows[1] * 127), np.zeros(len(v))].astype('i1'); uq = np.round((uv - ul) / ue * 65535).astype('<u2')
        raw8 = lambda x: np.frombuffer(np.ascontiguousarray(x).tobytes(), 'u1').reshape(len(v), -1); cols = [raw8(q), raw8(nq), raw8(uq)]
        if kind < 2: cols.append(raw8(np.round(rows[3] * 65535).astype('<u2')))
        if extra is not None: cols.append(np.c_[np.round(extra * 255), np.full(len(v), 255)].astype('u1'))
        all_ = np.ascontiguousarray(np.concatenate(cols, 1)); u, first, inv = np.unique(all_.view([('', all_.dtype, all_.shape[1])]).ravel(), return_index=True, return_inverse=True); order = np.argsort(first); rank = np.empty(len(u), 'i'); rank[order] = np.arange(len(u)); keep = first[order]; ix = rank[inv.ravel()][tri]
        ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])]; at = 0; o = dict(m=n, part=part, kind=kind, n=len(keep), lo=lo.tolist(), ext=ext, uv=[*ul.tolist(), *ue.tolist()], tris=len(ix))
        for name, c in zip(['p', 'nr', 'u'] + (['l'] if kind < 2 else []) + (['x'] if extra is not None else []), cols): o[name] = add(steps(c[keep], 'u1' if name in ('nr', 'x') else '<u2'))
        t = '<u4' if len(keep) > 65535 else '<u2'; o['i'] = add(steps(ix.reshape(-1, 1).astype(t), t)); o['big'] = len(keep) > 65535; meshes.append(o)
    data = gzip.compress(b''.join(blob), 9); open(f'{OUT}/{z}/mesh.bin.gz', 'wb').write(data); mats = pictures({m['m'] for m in meshes}); flip = lambda p: [float(p[0]), float(p[2]), -float(p[1])]
    here = lambda l: room(l['p']) == z if z in INSIDE else not room(l['p']) and l['kind'] == 'POINT' and l['e'] in (170, 70) and GATE < l['p'][1] < 41 if z == 'street' else not room(l['p']) and (l['p'][1] < GATE and abs(l['p'][0]) < 25 and l['p'][1] > -50 if z == 'quay' else l['p'][1] > 42)     # lamps the browser shades bumps and highlights with
    lights = [dict(kind=l['kind'], p=flip(l['p']), d=flip(l['d']), c=l['c'], e=l['e'], cone=l['cone']) for l in sorted((l for l in LIGHTS if l['kind'] != 'AREA' and here(l)), key=lambda l: -l['e'])[:16]]; at, (lo, hi) = ZONES[z]
    json.dump(dict(lmax=LMAX, meshes=meshes, mats=mats, lights=lights, probe=flip(at), boxA=[lo[0], lo[2], -hi[1]], boxB=[hi[0], hi[2], -lo[1]], sun=flip(town.sunward(z))), open(f'{OUT}/{z}/info.json', 'w'), separators=(',', ':'), default=float)
    log(z, 'wrote', len(meshes), 'meshes', sum(m['tris'] for m in meshes), 'triangles', round(len(data) / 1e6, 1), 'MB; missing', [m['m'] for m in meshes if m['m'] not in mats])
main()
