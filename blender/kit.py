"""Shared modelling kit: material library, mesh batches with metre-scale UVs, asset placement."""
import bmesh, bpy, math, os, random
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, 'assets')
R = random.Random(11)
WEB = bool(os.environ.get('NIGHT_WEB'))      # set by bake.py: lighter geometry for the browser
SCANS, PAINTS, GLOWS, LIGHTS = {}, {}, {}, []   # what the browser needs to rebuild each surface
X, Y, Z, I = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Matrix.Identity(4)
FONT = '/System/Library/Fonts/Supplemental/'

# ---------- materials ----------
class Nodes:
    """Tiny helper so node graphs read like expressions."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.t = s.m.node_tree; s.t.nodes.clear()
        s.out = s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s, kind, attrs={}, **inputs):
        n = s.t.nodes.new('ShaderNode' + kind)
        for k, v in attrs.items(): setattr(n, k, v)
        for k, v in inputs.items(): s.set(n, k.replace('_', ' '), v)
        return n
    def set(s, n, key, v):
        i = n.inputs[int(key[1:])] if key[0] == 'i' and key[1:].isdigit() else n.inputs[key]
        if isinstance(v, bpy.types.Node): v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        else: i.default_value = (*v, 1) if i.type == 'RGBA' and len(v) == 3 else v
    def math(s, op, a, b=0., c=0.): return s.n('Math', {'operation': op}, i0=a, i1=b, i2=c).outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.n('Mix', {'data_type': 'RGBA', 'blend_type': mode})
        for i, v in ((0, f), (6, a), (7, b)):
            s.set(n, f'i{i}', v)
        return n.outputs[2]
    def ramp(s, f, *stops):
        n = s.n('ValToRGB', Fac=f); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if hasattr(c, '__len__') else (c, c, c, 1)
        return n.outputs[0]
    def noise(s, scale, detail=4., vec=None, rough=.55):
        return s.n('TexNoise', Scale=scale, Detail=detail, Roughness=rough, **({'Vector': vec} if vec else {})).outputs[0]
    def pos(s): return s.n('NewGeometry').outputs['Position']
    def uv(s): return s.n('TexCoord').outputs['UV']
    def bsdf(s, **k):
        b = s.n('BsdfPrincipled', **k); s.set(s.out, 'Surface', b); return b

M = {}
def mat(f):
    """Registers a material builder; the material is made once, on first use."""
    M[f.__name__] = f; return f
def get(name):
    if callable(M[name]): M[name] = M[name](Nodes(name)) or bpy.data.materials[name]
    return M[name]

def image(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im

def scan(name, tex, size, tint=(1, 1, 1), rough=(0, 1), nor=1., stain=.45, base=0., wet=0., rot=0., hue=None, spec=.5):
    SCANS[name] = dict(tex=tex, size=size, tint=tint, rough=rough, nor=nor, stain=stain, base=base, wet=wet, rot=rot, hue=hue or (1, 1))
    """Photo-scanned surface. size = metres per tile, stain = large patchy variation, base = dirt near the ground."""
    def build(N):
        mp = N.n('Mapping', Vector=N.uv(), Scale=(1 / size,) * 3, Rotation=(0, 0, rot))
        tx = lambda f, d: N.n('TexImage', {'image': image(f'{A}/{tex}/{f}.jpg', d)}, Vector=mp).outputs[0]
        c = tx('diff', False)
        if hue: c = N.n('HueSaturation', Saturation=hue[0], Value=hue[1], Color=c).outputs[0]
        c = N.mix(1., c, tint, 'MULTIPLY')
        big = N.ramp(N.noise(.55, 6, N.pos()), (.32, 1 - stain), (.68, 1.))
        c = N.mix(1., c, big, 'MULTIPLY')
        if base:
            z = N.n('SeparateXYZ', Vector=N.pos()).outputs[2]
            h = N.math('ADD', z, N.math('MULTIPLY', N.noise(2.2, 5, N.pos()), -1.6))
            c = N.mix(1., c, N.ramp(h, (0., 1 - base), (.9, 1.)), 'MULTIPLY')
        r = N.n('MapRange', Value=tx('rough', True), To_Min=rough[0], To_Max=rough[1]).outputs[0]
        if wet:
            w = N.ramp(N.noise(.7, 5, N.pos()), (.35, 1 - wet), (.62, 1.))
            r = N.math('MULTIPLY', r, w)
        N.bsdf(Base_Color=c, Roughness=r, Specular_IOR_Level=spec,
               Normal=N.n('NormalMap', Strength=nor, Color=tx('nor', True)))
    M[name] = build

scan('setts', 'cobblestone_03', 1.7, (.62, .64, .70), (.05, .62), 1., .4, wet=.75)
scan('fans', 'patterned_cobblestone', 3.4, (.72, .72, .76), (.05, .62), 1., .4, wet=.75)
scan('flags', 'square_cobblestone', 2.6, (.62, .64, .70), (.05, .7), 1., .45, wet=.65, hue=(.35, 1.))
scan('quayflags', 'square_cobblestone', 2.6, (.95, .95, 1.), (.22, .85), 1., .45, hue=(.35, 1.))
scan('slate', 'roof_slates_03', 2.6, (.62, .66, .74), (.1, .75), 1.3, .4)
scan('tiles', 'roof_09', 3., (.62, .5, .46), (.15, .85), 1.2, .45, hue=(.75, .9))
scan('ashlar', 'white_sandstone_bricks_03', 2.6, (.86, .84, .8), (.15, 1), 1., .35, .5)
scan('rubble', 'medieval_blocks_05', 2.8, (.75, .73, .72), (.15, 1), 1., .35, .5, hue=(.6, .95))
scan('brick', 'red_brick_03', 1.9, (.95, .82, .78), (.15, 1), 1., .4, .5)
scan('darkstone', 'stone_brick_wall_001', 2.6, (1.25, 1.22, 1.2), (.1, .95), 1., .35, .4, hue=(.6, 1.1))
scan('render_cream', 'white_plaster_rough_01', 3.2, (1.35, 1.28, 1.12), (.3, 1), 1., .35, .5, hue=(.45, 1.35))
scan('render_ochre', 'white_plaster_rough_01', 3.2, (1.3, 1.0, .68), (.3, 1), 1., .35, .5, hue=(.5, 1.25))
scan('render_blue', 'white_plaster_rough_01', 3.2, (.62, .78, .92), (.3, 1), 1., .35, .5, hue=(.35, 1.15))
scan('render_rose', 'white_plaster_rough_01', 3.2, (1.25, .82, .72), (.3, 1), 1., .35, .5, hue=(.4, 1.15))
scan('oak', 'dark_wooden_planks', 1.6, (.62, .5, .42), (.15, .9), 1.1, .3)
scan('stone', 'plastered_wall_04', 1.4, (.66, .63, .58), (.45, 1), 1.5, .5, .4)
scan('basin', 'plastered_wall_04', 1., (.98, .92, .83), (.35, .95), 2.6, .5, .3)
scan('floor', 'old_wood_floor', 3.0, (1.2, .85, .62), (.02, .62), .8, .25, hue=(.9, 1.15))
scan('mahogany', 'dark_wood', 1.1, (.62, .5, .42), (.1, .55), .8, .2, hue=(.8, .85))
scan('leather', 'leather_red_02', .5, (.8, .7, .6), (.1, .8), 1., .15)
scan('plaster_green', 'plastered_wall_04', 1.8, (.15, .235, .19), (.5, 1), 1., .18)
scan('ceiling', 'plastered_wall_04', 1.8, (.85, .78, .66), (.6, 1), 1., .2)
scan('plaster_ochre', 'plastered_wall_04', 1.8, (.7, .48, .22), (.5, 1), 1., .18)
scan('plaster_navy', 'plastered_wall_04', 1.8, (.17, .25, .46), (.5, 1), 1., .18)
scan('ceiling_navy', 'plastered_wall_04', 1.8, (.13, .19, .38), (.6, 1), 1., .2)
scan('brick_room', 'red_brick_03', 1.9, (.95, .74, .66), (.3, 1), 1., .3, .2)
scan('parquet', 'herringbone_parquet', 2.4, (.72, .55, .4), (.03, .6), .8, .25)
scan('blackboards', 'black_painted_planks', 2.2, (2.6, 2.3, 2.1), (.05, .7), 1., .25)
scan('worn', 'old_wood_floor', 2.6, (1.5, 1.2, .95), (.2, .9), 1., .35, hue=(.7, 1.2))
scan('ash', 'dark_wooden_planks', 1.6, (1.7, 1.25, .8), (.3, .95), .7, .25, hue=(.8, 1.2))
scan('crate', 'dark_wooden_planks', 1.1, (1.25, .9, .58), (.4, 1), 1., .3, hue=(.8, 1.1))
scan('firebrick', 'red_brick_03', 1.2, (.45, .32, .28), (.4, 1), 1., .4)

def paint(name, c, rough=.32, metal=0., wear=.25):
    PAINTS[name] = dict(c=c, rough=rough, metal=metal, wear=wear)
    """Painted joinery or metal with slight brush texture and uneven sheen."""
    def build(N):
        k = N.ramp(N.noise(3.5, 6, N.pos()), (.3, 1 - wear), (.7, 1.))
        fine = N.n('TexNoise', Scale=1., Detail=5., Vector=N.n('Mapping', Vector=N.uv(), Scale=(6, 90, 1))).outputs[0]
        r = N.math('ADD', rough, N.math('MULTIPLY', N.math('SUBTRACT', N.noise(9, 5, N.pos()), .5), .3))
        N.bsdf(Base_Color=N.mix(1., c, k, 'MULTIPLY'), Roughness=r, Metallic=metal,
               Normal=N.n('Bump', Strength=.12, Distance=.004, Height=fine))
    M[name] = build
paint('white', (.62, .6, .55), .4); paint('black', (.012, .013, .015), .3); paint('iron', (.018, .019, .022), .38, .6)
paint('oxblood', (.085, .012, .011)); paint('green', (.012, .05, .036)); paint('navy', (.012, .026, .062)); paint('plum', (.05, .013, .04))
paint('door_teal', (.02, .09, .1)); paint('door_red', (.2, .022, .016)); paint('grey', (.12, .13, .14))
paint('brass', (.72, .47, .18), .24, 1., .35); paint('gilt', (1., .66, .24), .42, .55, .08); paint('lead', (.13, .14, .155), .5, .7)
paint('pages', (.66, .57, .42), .85); paint('parchment', (.66, .54, .36), .8, wear=.3); paint('ink', (.03, .022, .018), .6)
paint('coral', (.5, .1, .055), .7); paint('teal_ink', (.045, .13, .14), .7); paint('ochre_ink', (.5, .27, .06), .7); paint('soot', (.012, .01, .009), .95)

for n, c in dict(brown=(.095, .055, .030), navy=(.016, .026, .055), plum=(.075, .020, .055), dark=(.020, .019, .022), red=(.26, .035, .022), cream=(.52, .45, .33), gold=(.42, .24, .055)).items(): paint('wool_' + n, c, .92, wear=.35)
for n, c in dict(grey=(.16, .145, .13), white=(.46, .43, .38), brown=(.060, .028, .013)).items(): paint('hair_' + n, c, .62, wear=.45)
paint('skin', (.50, .27, .18), .52, wear=.12); paint('eye', (.62, .58, .52), .2, wear=0); paint('skin_deep', (.21, .095, .055), .48, wear=.12); paint('iris', (.05, .075, .085), .1, wear=0); paint('iris_dark', (.035, .016, .008), .1, wear=0); paint('pupil', (.002, .002, .002), .06, wear=0); paint('felt', (.016, .015, .017), .85); paint('ribbon', (.05, .012, .012), .5); paint('boot', (.022, .014, .010), .34); paint('glove', (.060, .032, .017), .6); paint('linen', (.6, .56, .48), .8)
paint('hill', (.006, .006, .013), .95); paint('steel', (.36, .37, .39), .34, .85, .3); paint('moss', (.05, .1, .035), .9); paint('blueprint', (.03, .085, .23), .8); paint('canvas', (.6, .5, .34), .85, wear=.15); paint('green_board', (.03, .07, .055), .6)

def glow(name, c, k):
    GLOWS[name] = dict(c=c, k=k)
    def build(N): N.set(N.out, 'Surface', N.n('Emission', Color=c, Strength=k))
    M[name] = build
for i in range(4): paint(f'poster{i}', (.66, .54, .36), .8)       # frames the browser fills from the notes
WARM = (1., .64, .34)
glow('room_light', (1., .64, .33), 34.); glow('room_dim', (1., .55, .25), 14.); glow('room_cool', (.75, .82, 1.), 5.)
glow('bulb', (1., .62, .3), 60.); glow('flame', (1., .42, .1), 28.); glow('shop_light', (1., .64, .34), 11.)
glow('candle', (1., .66, .34), 4.5); glow('shade', (1., .58, .28), 1.6); glow('valve', (1., .46, .13), 9.); glow('crt', (.02, .12, .16), 1.); glow('land_glow', (1., .46, .11), 7.); glow('ai_glow', (.12, .62, 1.), 7.); glow('projects_glow', (1., .27, .55), 7.)

@mat
def glass(N):
    """Thin old window glass: see-through, with wavy reflections."""
    b = N.n('Bump', Strength=.10, Distance=.03, Height=N.noise(2.6, 2, N.pos()))
    f = N.n('Fresnel', IOR=N.mix(N.n('NewGeometry').outputs['Backfacing'], (1.5,) * 3, (1 / 1.5,) * 3), Normal=b)     # same either side of the pane
    N.set(N.out, 'Surface', N.n('MixShader', Fac=f, i1=N.n('BsdfTransparent', Color=(.93, .95, .94)),
          i2=N.n('BsdfAnisotropic', Color=(1, 1, 1), Roughness=.02, Normal=b)))
@mat
def water(N):
    b = N.n('Bump', Strength=.25, Distance=.01, Height=N.noise(5., 3, N.pos()))
    f = N.n('Fresnel', IOR=1.33, Normal=b)
    N.set(N.out, 'Surface', N.n('MixShader', Fac=f, i1=N.n('BsdfTransparent', Color=(.55, .6, .62)),
          i2=N.n('BsdfAnisotropic', Color=(1, 1, 1), Roughness=.015, Normal=b)))
@mat
def lake(N):
    b = N.n('Bump', Strength=.2, Distance=.02, Height=N.noise(1.1, 3, N.n('Mapping', Vector=N.pos(), Scale=(1., .45, 1.))))
    N.bsdf(Base_Color=(.002, .003, .008), Roughness=.012, IOR=1.45, Specular_IOR_Level=.9, Normal=b)
@mat
def curtain(N):
    c = N.mix(N.noise(1.1, 1, N.pos()), (.5, .14, .08), (.6, .46, .28))
    N.set(N.out, 'Surface', N.n('MixShader', Fac=.45, i1=N.n('BsdfDiffuse', Color=c), i2=N.n('BsdfTranslucent', Color=c)))
@mat
def wallpaper(N):
    u = N.n('Mapping', Vector=N.uv(), Scale=(7, 7, 7))
    N.bsdf(Base_Color=N.mix(N.n('TexWave', Scale=1., Distortion=3., Vector=u).outputs[1], (.42, .27, .14), (.52, .37, .2)), Roughness=.9)
@mat
def books(N):
    """Leather and cloth spines. UV integer part is the book's seed, fraction is the place on its spine; colour is per book."""
    uv = N.n('SeparateXYZ', Vector=N.uv())
    u, v = N.math('FRACT', uv.outputs[0]), N.math('FRACT', uv.outputs[1])
    seed = N.n('TexWhiteNoise', {'noise_dimensions': '2D'}, Vector=N.n('CombineXYZ', X=N.math('FLOOR', uv.outputs[0]), Y=N.math('FLOOR', uv.outputs[1])))
    rnd = N.n('SeparateColor', Color=seed.outputs[1])
    band = 0.
    for p, w in ((.07, .012), (.1, .005), (.3, .008), (.62, .008), (.88, .005), (.92, .012)):
        band = N.math('MAXIMUM', band, N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', v, p)), w))
    inside = N.math('MULTIPLY', N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', v, .74)), .075), N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', u, .5)), .4))
    letters = N.n('TexNoise', Scale=1., Detail=1., Vector=N.n('CombineXYZ', X=N.math('MULTIPLY', uv.outputs[0], 16.), Y=N.math('MULTIPLY', uv.outputs[1], 46.))).outputs[0]
    text = N.math('MULTIPLY', inside, N.math('GREATER_THAN', letters, .54))
    c = N.mix(1., N.n('Attribute', {'attribute_name': 'col'}).outputs[0], N.ramp(N.noise(38, 5, N.pos()), (.25, .55), (.75, 1.)), 'MULTIPLY')
    label = N.math('MULTIPLY', inside, N.math('GREATER_THAN', rnd.outputs[0], .55))
    c = N.mix(label, c, N.mix(rnd.outputs[1], (.09, .012, .01), (.012, .02, .03)))
    gold = N.math('MULTIPLY', N.math('MAXIMUM', band, text), N.math('GREATER_THAN', rnd.outputs[2], .25))
    N.bsdf(Base_Color=N.mix(gold, c, (.8, .5, .16)), Metallic=gold, Roughness=N.mix(gold, (.55,) * 3, (.3,) * 3),
           Normal=N.n('Bump', Strength=.35, Distance=.003, Height=N.math('ADD', band, N.noise(90, 3, N.pos()))))
@mat
def marble(N):
    p = N.n('Mapping', Vector=N.pos(), Scale=(1., 1., .55)); w = N.n('VectorMath', i0=p, i1=N.n('VectorMath', {'operation': 'SCALE'}, i0=N.n('TexNoise', Scale=2.2, Detail=6.).outputs[1], Scale=.9))
    v = N.math('ABSOLUTE', N.math('SUBTRACT', N.noise(2.6, 9, w.outputs[0], .55), .5))
    c = N.mix(N.ramp(v, (0., 1.), (.035, .25), (.11, 0.)), N.mix(N.noise(1.8, 6, N.pos()), (.5, .46, .40), (.68, .64, .57)), (.17, .14, .12))
    N.bsdf(Base_Color=c, Roughness=N.math('ADD', .22, N.math('MULTIPLY', N.noise(7, 5, N.pos()), .2)))
def weave(N, red=(.3, .025, .02), deep=(.17, .012, .012), dark=(.02, .03, .06)):
    """Woven rug; UV runs 0..1 over the rug."""
    s = N.n('SeparateXYZ', Vector=N.uv())
    d = [N.math('MULTIPLY', N.math('SUBTRACT', .5, N.math('ABSOLUTE', N.math('SUBTRACT', s.outputs[i], .5))), k) for i, k in ((0, 3.2), (1, 2.2))]
    e = N.math('MINIMUM', *d)
    v = N.n('TexVoronoi', {'distance': 'MANHATTAN'}, Scale=1., Randomness=0., Vector=N.n('Mapping', Vector=N.uv(), Scale=(16, 11, 1))).outputs[0]
    motif = N.ramp(v, (.0, (.45, .3, .14)), (.22, (.022, .035, .07)), (.36, red), (.62, deep))
    edge = N.ramp(e, (.0, (.4, .3, .17)), (.05, dark), (.09, (.42, .27, .12)), (.12, tuple(v * .67 for v in red)), (.26, (.42, .27, .12)), (.28, dark))
    c = N.mix(N.math('GREATER_THAN', e, .3), N.mix(N.math('LESS_THAN', v, .2), edge, (.4, .26, .12)), motif)
    N.bsdf(Base_Color=N.mix(1., c, N.ramp(N.noise(60, 4, N.pos()), (.3, .55), (.7, 1.)), 'MULTIPLY'), Roughness=.95, Sheen_Weight=.05,
           Normal=N.n('Bump', Strength=.6, Distance=.004, Height=N.noise(260, 2, N.pos())))
@mat
def rug(N): weave(N)
@mat
def rug_blue(N): weave(N, (.03, .1, .2), (.014, .045, .11), (.12, .02, .02))
@mat
def estate(N):
    """Hand-coloured estate map: fields with inked hedges, a river, a road and a sheet border. UV runs 0..1."""
    u = N.uv(); s = N.n('SeparateXYZ', Vector=u); w = N.n('VectorMath', i0=N.n('Mapping', Vector=u, Scale=(1.2, 1., 1.)), i1=N.n('VectorMath', {'operation': 'SCALE'}, i0=N.n('TexNoise', Scale=5., Detail=3., Vector=u).outputs[1], Scale=.07)).outputs[0]
    f = N.n('TexVoronoi', Scale=8., Randomness=.85, Vector=w); d = N.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Scale=8., Randomness=.85, Vector=w).outputs[0]; h = N.n('SeparateColor', Color=f.outputs[1]).outputs[0]
    c = N.ramp(h, (0., (.5, .42, .24)), (.25, (.36, .4, .18)), (.45, (.56, .44, .26)), (.62, (.28, .36, .2)), (.8, (.6, .36, .22)), (1., (.52, .47, .3))); c = N.mix(N.ramp(d, (.012, 1.), (.022, 0.)), c, (.06, .04, .025))
    lines = N.math('MULTIPLY', N.math('LESS_THAN', N.math('FRACT', N.math('MULTIPLY', N.math('ADD', s.outputs[0], N.math('MULTIPLY', s.outputs[1], 1.3)), 95.)), .16), N.math('GREATER_THAN', h, .66)); c = N.mix(N.math('MULTIPLY', lines, .5), c, (.1, .07, .04))
    y = lambda a, k, p, b: N.math('ABSOLUTE', N.math('SUBTRACT', s.outputs[1], N.math('ADD', N.math('MULTIPLY', N.math('SINE', N.math('ADD', N.math('MULTIPLY', s.outputs[0], k), p)), a), b)))
    r = y(.12, 6.5, .6, .42); c = N.mix(N.math('LESS_THAN', r, .034), c, (.06, .04, .025)); c = N.mix(N.math('LESS_THAN', r, .029), c, (.16, .3, .34)); q = y(.07, 4., 3.4, .7); c = N.mix(N.math('LESS_THAN', q, .013), c, (.06, .04, .025)); c = N.mix(N.math('LESS_THAN', q, .0095), c, (.66, .56, .38))
    e = N.math('MINIMUM', *[N.math('SUBTRACT', .5, N.math('ABSOLUTE', N.math('SUBTRACT', s.outputs[i], .5))) for i in (0, 1)]); c = N.mix(N.math('LESS_THAN', e, .055), c, (.62, .52, .34)); c = N.mix(N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', e, .05)), .003), c, (.05, .035, .02)); c = N.mix(N.math('LESS_THAN', N.math('ABSOLUTE', N.math('SUBTRACT', e, .035)), .0012), c, (.05, .035, .02))
    N.bsdf(Base_Color=N.mix(1., c, N.ramp(N.noise(4., 6, u), (.3, .72), (.7, 1.)), 'MULTIPLY'), Roughness=.8)
@mat
def globe(N):
    p = N.n('TexCoord').outputs['Object']
    land = N.ramp(N.noise(4.2, 9, p, .6), (.515, 0.), (.53, 1.))
    coast = N.ramp(N.noise(4.2, 9, p, .6), (.49, 0.), (.52, 1.), (.55, 0.))
    c = N.mix(land, (.10, .17, .16), N.mix(N.noise(9, 4, p), (.5, .33, .13), (.42, .36, .17)))
    N.bsdf(Base_Color=N.mix(N.math('MULTIPLY', coast, .6), c, (.05, .03, .02)), Roughness=.3, Coat_Weight=.6, Coat_Roughness=.12)
@mat
def embers(N):
    n = N.noise(14, 6, N.pos())
    N.bsdf(Base_Color=(.02, .015, .012), Roughness=.9, Emission_Color=N.ramp(n, (.42, (0, 0, 0)), (.6, (1., .16, .02)), (.75, (1., .5, .12))), Emission_Strength=22.)
@mat
def fire(N):
    """Flame tongues: hot at the base, fading to nothing at the tips. UV y runs up the flame."""
    v = N.n('SeparateXYZ', Vector=N.uv()).outputs[1]
    e = N.n('Emission', Color=N.ramp(v, (0., (1., .5, .14)), (.5, (1., .28, .04)), (1., (.8, .08, .01))), Strength=N.ramp(v, (0., 1.), (1., .2)))
    e2 = N.n('Emission', Color=N.ramp(v, (0., (1., .5, .14)), (.5, (1., .28, .04)), (1., (.8, .08, .01))), Strength=14.)
    w = N.n('LayerWeight', Blend=.35).outputs[1]
    a = N.math('MULTIPLY', N.math('SUBTRACT', 1., w), N.ramp(v, (.1, .85), (1., .0)))
    N.t.nodes.remove(e); N.set(N.out, 'Surface', N.n('MixShader', Fac=a, i1=N.n('BsdfTransparent'), i2=e2))
@mat
def clockface(N):
    r = N.n('VectorMath', {'operation': 'LENGTH'}, i0=N.n('TexCoord').outputs['Object']).outputs[1]
    N.set(N.out, 'Surface', N.n('Emission', Color=(1., .74, .42), Strength=N.math('MULTIPLY', N.ramp(N.math('DIVIDE', r, 2.), (0., 1.), (1., .4)), 1.5)))
@mat
def stained(N):
    """Leaded church glass lit from inside, brighter low down."""
    v = N.n('TexVoronoi', Scale=5.5, Vector=N.uv()); z = N.n('SeparateXYZ', Vector=N.uv()).outputs[1]
    c = N.ramp(N.n('SeparateColor', Color=v.outputs[1]).outputs[0], (.0, (1., .5, .16)), (.3, (.9, .2, .06)), (.5, (1., .62, .26)), (.68, (.12, .28, .6)), (.82, (1., .5, .18)), (1., (.16, .4, .22)))
    e = N.n('TexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Scale=5.5, Vector=N.uv()).outputs[0]
    k = N.math('MULTIPLY', N.math('GREATER_THAN', e, .035), N.n('MapRange', Value=N.noise(.8, 3, N.pos()), To_Min=.5, To_Max=2.6).outputs[0])
    N.set(N.out, 'Surface', N.n('Emission', Color=c, Strength=k))
@mat
def moon(N):
    p = N.n('TexCoord').outputs['Object']
    g = N.ramp(N.noise(1.6, 8, p, .6), (.36, (.42, .46, .54)), (.6, (1., .97, .9)))
    N.set(N.out, 'Surface', N.n('Emission', Color=g, Strength=3.2))

# ---------- mesh batches ----------
class Batch:
    """Collects geometry in local metres, then builds one mesh per material. M is the current placement."""
    def __init__(s, name, M=I): s.name, s.M, s.d = name, M, {}
    def _slot(s, m, bevel): return s.d.setdefault((m, bevel), ([], [], [], [], []))
    def mesh(s, m, pts, faces, grain=None, bevel=0, uv=None, col=(1, 1, 1), M=None, shift=True, smooth=False):
        v, f, u, c, r = s._slot(m, bevel); k = len(v); r.extend([smooth] * len(faces))
        pts = [Vector(p) for p in pts]; T = s.M @ M if M else s.M
        v.extend(T @ p for p in pts)
        o = (R.random() * 7, R.random() * 7) if shift and not uv else (0, 0)
        for i, q in enumerate(faces):
            f.append([k + j for j in q]); c.extend([col] * len(q))
            if uv: u.extend(uv[i]); continue
            n = (pts[q[1]] - pts[q[0]]).cross(pts[q[2]] - pts[q[0]]).normalized()
            if grain and abs(n.dot(grain)) < .9: t = (grain - n * n.dot(grain)).normalized()
            elif abs(n.z) > .95: t = X
            else: t = Z.cross(n).normalized()
            b = n.cross(t); u.extend((pts[j].dot(t) + o[0], pts[j].dot(b) + o[1]) for j in q)
    def quad(s, m, *p, **k): s.mesh(m, p, [tuple(range(len(p)))], shift=k.pop('shift', False), **k)
    def box(s, m, x0, x1, y0, y1, z0, z1, bevel=.006, grain='long', **k):
        if grain == 'long': grain = max(((x1 - x0, X), (y1 - y0, Y), (z1 - z0, Z)), key=lambda a: a[0])[1]
        s.mesh(m, [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))],
               [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], grain, bevel, **k)
    def beam(s, m, a, b, w, d, bevel=.006, **k):
        """Rectangular bar from a to b in the plane of the wall; w across, d deep."""
        a, b = Vector(a), Vector(b); t = (b - a).normalized(); T = Matrix.Translation(a) @ Matrix((t, Y if abs(t.y) < .9 else X, t.cross(Y if abs(t.y) < .9 else X))).transposed().to_4x4()
        s.box(m, 0, (b - a).length, -d / 2, d / 2, -w / 2, w / 2, bevel, M=T, **k)
    def lathe(s, m, prof, at=(0, 0, 0), n=24, bevel=0, M=None, cap=True):
        """Spins an (r, z) profile. Smooth shading is applied by angle at the end."""
        p = [(at[0] + r * math.cos(a * math.tau / n), at[1] + r * math.sin(a * math.tau / n), at[2] + z) for r, z in prof for a in range(n)]
        f = [(i * n + a, i * n + (a + 1) % n, i * n + n + (a + 1) % n, i * n + n + a) for i in range(len(prof) - 1) for a in range(n)]
        if cap and prof[-1][0] > 1e-4: f.append(tuple((len(prof) - 1) * n + a for a in range(n)))
        s.mesh(m, p, f, bevel=bevel, M=M, smooth=n > 8)
    def holed(s, m, w, z0, z1, holes, reveal=.2, trim=None, x0=0., y=0., cuts=()):
        """Wall facing -y with rectangular holes (x, z, w, h) and reveals."""
        xs = sorted({x0, w, *(h[0] for h in holes), *(h[0] + h[2] for h in holes)}); zs = sorted({z0, z1, *cuts, *(h[1] for h in holes), *(h[1] + h[3] for h in holes)})
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(zs, zs[1:]):
                cx, cz = (a + b) / 2, (c + d) / 2
                if not any(h[0] < cx < h[0] + h[2] and h[1] < cz < h[1] + h[3] for h in holes): s.quad(m, (a, y, c), (b, y, c), (b, y, d), (a, y, d))
        for x, z, W, H in holes:
            q, r, t = trim or m, y + reveal, (x + W, z + H)
            s.quad(q, (x, r, z), (x, r, t[1]), (x, y, t[1]), (x, y, z)); s.quad(q, (t[0], y, z), (t[0], y, t[1]), (t[0], r, t[1]), (t[0], r, z))
            s.quad(q, (t[0], r, t[1]), (t[0], y, t[1]), (x, y, t[1]), (x, r, t[1])); s.quad(q, (t[0], y, z), (t[0], r, z), (x, r, z), (x, y, z))
    def build(s, coll=None):
        out = []
        for (m, bevel), (v, f, u, c, r) in s.d.items():
            me = bpy.data.meshes.new(f'{s.name}.{m}'); me.from_pydata(v, [], f)
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(u, 'f').ravel())
            if m == 'books': me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER').data.foreach_set('color', np.c_[np.array(c, 'f'), np.ones(len(c), 'f')].ravel())
            if WEB: me.attributes.new('round', 'BOOLEAN', 'FACE').data.foreach_set('value', r)       # turned shapes: bake.py lights their corners, so they shade smoothly
            me.materials.append(get(m)); o = bpy.data.objects.new(me.name, me); (coll or bpy.context.scene.collection).objects.link(o)
            if bevel and (not WEB or s.name in ('history', 'land', 'ai', 'projects', 'room', 'kerbs')):
                b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 1 if WEB else 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40); b.harden_normals = WEB
            me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); out.append(o)
        s.d = {}; return out

def text(s, size, T, m, font='Baskerville.ttc', extrude=.004, align='CENTER', space=1., bevel=0.):
    c = bpy.data.curves.new(s[:20], 'FONT'); c.body = s; c.size = size; c.extrude = extrude; c.align_x = align; c.align_y = 'CENTER'; c.space_character = space; c.bevel_depth = bevel
    if WEB: c.resolution_u = 2; c.bevel_depth = 0
    c.font = bpy.data.fonts.load(FONT + font, check_existing=True); c.materials.append(get(m))
    o = bpy.data.objects.new(c.name, c); bpy.context.scene.collection.objects.link(o); o.matrix_world = T @ Matrix.Rotation(math.pi / 2, 4, 'X'); return o

# ---------- scanned models ----------
_lib = {}
KEEP = {'street_lamp_01': .16, 'street_lamp_02': .16, 'Chandelier_03': .4, 'book_encyclopedia_set_01': .06, 'brass_candleholders': .12, 'dutch_ship_medium': .4, 'gothic_statue': .3,
        'mantel_clock_01': .12, 'marble_bust_01': .5, 'potted_plant_01': .16, 'shrub_01': .05, 'planter_box_02': .12, 'wine_barrel_01': .3, 'antique_ceramic_vase_01': .25, 'magnifying_glass_01': .3,
        'seadogs_compass': .3, 'lantern_chandelier_01': .35, 'wooden_ladder_02': .3, 'standing_chalkboard_01': .4, 'island_tree_01': .1, 'vintage_grandfather_clock_01': .7, 'vintage_oil_lamp': .4}
def lighten(me, keep, name):
    """Fewer triangles for the browser: foliage loses whole leaves (the rest grow a little), solid things are decimated."""
    if name == 'potted_plant_01' and 20000 < len(me.polygons) < 90000 and len(me.materials) and 'leaves' not in me.materials[0].name: keep = .02     # pebbles
    tree = name == 'island_tree_01'; leafy = tree or name == 'shrub_01' or (name == 'potted_plant_01' and len(me.polygons) > 50000)
    if leafy:
        n = len(me.vertices); e = np.empty(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); lab = np.arange(n)
        while True:
            m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); new = lab.copy(); np.minimum.at(new, e[:, 0], m); np.minimum.at(new, e[:, 1], m); new = new[new]
            if (new == lab).all(): break
            lab = new
        co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); ids, inv, cnt = np.unique(lab, return_inverse=True, return_counts=True)
        big = cnt > (4000 if tree else n * .02)
        if tree:                                              # trunk stays whole, a quarter of the leaves and most twigs stay
            fv, st, mi = np.empty(len(me.loops), 'i'), np.empty(len(me.polygons), 'i'), np.empty(len(me.polygons), 'i'); me.loops.foreach_get('vertex_index', fv); me.polygons.foreach_get('loop_start', st); me.polygons.foreach_get('material_index', mi)
            kind = np.zeros(len(ids), 'i'); kind[inv[fv[st]]] = mi; big = kind == 0; share, more = np.array([1., .24, .6])[kind], np.array([1., 1.7, 1.])[kind]
        else: share, more = keep * 2, 1.35
        g = np.random.default_rng(3); stay = (g.random(len(ids)) < share) | big; mid = np.stack([np.bincount(inv, co[:, k]) for k in range(3)], 1) / cnt[:, None]
        grow = np.where(big, 1., more)[inv, None]; me.vertices.foreach_set('co', (mid[inv] + (co - mid[inv]) * grow).ravel()); print('LEAVES', name, len(ids), 'pieces')
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~stay[inv])[0]], context='VERTS'); bm.to_mesh(me); bm.free(); keep = .06 if tree else .5
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = keep
    out = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return out
def asset(name):
    if name in _lib: return _lib[name]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/{name}/{name}.gltf')
    new = [o for o in bpy.data.objects if o not in old]; bpy.context.view_layer.update(); _lib[name] = []
    for o in new:
        if o.type == 'MESH':
            for i, m in enumerate(o.data.materials):
                if m and m.name.startswith('Chandelier_03_glass'): o.data.materials[i] = get('candle')
                elif m and any(k in m.name for k in ('glass', 'lense')): o.data.materials[i] = get('glass')
                elif m and any(k in m.name for k in ('_bulb', '01_lamp')) and 'street' in name + m.name or m and m.name.startswith('lantern_chandelier_01_lamp'): o.data.materials[i] = get('bulb')
                elif m and 'flame' in m.name: o.data.materials[i] = get('flame')
            if WEB and name in KEEP: raw = o.data; o.data = lighten(raw, KEEP[name], name); bpy.data.meshes.remove(raw)
            _lib[name].append((o.name, o.data, o.matrix_world.copy()))
    for o in new: bpy.data.objects.remove(o)
    return _lib[name]
def place(name, T=I, at=(0, 0, 0), rz=0., k=1., only=None, tint=None):
    """Puts a scanned model in the scene at `at`, turned rz degrees. Meshes are shared between copies."""
    P = T @ Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(k, 4); out = []
    for n, me, w in asset(name):
        if only and only not in n: continue
        o = bpy.data.objects.new(n, me); o.matrix_world = P @ w; bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
def light(kind, at, power, color=WARM, size=.05, T=I, name='light', aim=None, **k):
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = color
    if kind == 'AREA': l.size = size
    elif kind != 'SUN': l.shadow_soft_size = size
    for a, v in k.items(): setattr(l, a, v)
    o = bpy.data.objects.new(name, l); p = T @ Vector(at); d = (T @ Vector(aim) - p) if aim else Vector((0, 0, -1))
    if kind != 'SUN': LIGHTS.append(dict(kind=kind, p=tuple(p), d=tuple(d.normalized()), c=tuple(color), e=power, cone=k.get('spot_size', 0)))
    o.matrix_world = Matrix.Translation(p) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); bpy.context.scene.collection.objects.link(o); return o
