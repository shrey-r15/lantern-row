"""Renders one of the approved views. Run:
blender -b --python blender/render.py -- street|square|history|quay [width] [samples] [out.png]"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from kit import *
import town
a = sys.argv[sys.argv.index('--') + 1:]; view = a[0]; width = int(a[1]) if len(a) > 1 else 960; spp = int(a[2]) if len(a) > 2 else 48
out = os.path.abspath(a[3]) if len(a) > 3 else os.path.join(HERE, '..', 'renders', view + '.png')
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; t0 = time.time()
H = town.SHOPS['history'][2]
VIEWS = {'street': ((1.6, -3.4, 1.62), (-.95, 14., 3.75), 23, .35), 'square': ((-9.5, 43.6, 1.7), (-1.9, 66., 6.6), 20, 1.), 'history': (H @ Vector((7.75, 1.75, 1.6)), H @ Vector((3.3, 8., 1.52)), 19, .3), 'quay': ((.5, -22., 1.79), (.1, -44., 6.73), 16.5, .35)}
eye, aim, lens, ev = VIEWS[view]
town.town(view, detail=width > 700); sun = town.moonlight(view)
if view == 'quay': bpy.data.objects['moon'].hide_render = True; s.world = town.Q.nebula(os.path.join(HERE, '..', 'world', 'nebula.webp')); s.world.use_nodes = True
c = bpy.data.cameras.new('cam'); c.lens = lens; c.clip_end = 2000; o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o; eye, aim = Vector(eye), Vector(aim); o.matrix_world = Matrix.Translation(eye) @ (aim - eye).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for q in p.devices: q.use = q.type == 'METAL'
r, k = s.render, s.cycles; r.engine = 'CYCLES'; k.device = 'GPU'; k.samples = spp; k.use_adaptive_sampling = True; k.adaptive_threshold = .015; k.use_denoising = True; k.denoiser = 'OPENIMAGEDENOISE'; k.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
k.max_bounces = 10; k.diffuse_bounces = 5; k.glossy_bounces = 5; k.transmission_bounces = 8; k.transparent_max_bounces = 24; k.sample_clamp_indirect = 6; k.caustics_reflective = k.caustics_refractive = False; k.use_light_tree = True
r.resolution_x, r.resolution_y, r.resolution_percentage = width, width * 9 // 16, 100; r.use_persistent_data = False
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = ev
# lens bloom around lamps and a little mist with distance
s.view_layers[0].use_pass_mist = True; s.world.mist_settings.start = 6; s.world.mist_settings.depth = 260; s.world.mist_settings.falloff = 'LINEAR'
g = bpy.data.node_groups.new('post', 'CompositorNodeTree'); s.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); r.use_compositing = True
rl, ou = g.nodes.new('CompositorNodeRLayers'), g.nodes.new('NodeGroupOutput'); gl = g.nodes.new('CompositorNodeGlare'); print('GLARE', [(i.name, i.type) for i in gl.inputs]); MIX = g.nodes.new('ShaderNodeMix'); MIX.data_type = 'RGBA'; mu = g.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
mu.inputs[1].default_value = 0. if view in ('history', 'quay') else .55; mu.use_clamp = True; MIX.inputs[7].default_value = (.03, .05, .09, 1)
g.links.new(rl.outputs['Mist'], mu.inputs[0]); g.links.new(mu.outputs[0], MIX.inputs[0]); g.links.new(rl.outputs['Image'], MIX.inputs[6]); g.links.new(MIX.outputs[2], gl.inputs['Image']); g.links.new(gl.outputs['Image'], ou.inputs[0])
for n, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 1.2), ('Strength', .32), ('Size', .55), ('Saturation', 1.)):
    if n in gl.inputs: gl.inputs[n].default_value = v
print('BUILD', round(time.time() - t0, 1), 's,', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH') // 1000, 'k polygons'); r.filepath = out; r.image_settings.file_format = 'PNG'
t0 = time.time(); bpy.ops.render.render(write_still=True); print('RENDERED', out, round(time.time() - t0, 1), 's')
