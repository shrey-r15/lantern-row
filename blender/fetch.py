"""Downloads the CC0 textures, models and sky from polyhaven.com into blender/assets/. Run: python3 blender/fetch.py"""
import hashlib, json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
TEX = '''cobblestone_03 patterned_cobblestone square_cobblestone cobblestone_floor_08 roof_slates_03 roof_09
white_sandstone_bricks_03 medieval_blocks_05 red_brick_03 white_plaster_rough_01 plastered_wall_04 stone_brick_wall_001
dark_wooden_planks old_wood_floor herringbone_parquet dark_wood black_painted_planks leather_red_02'''.split()
MODELS = '''street_lamp_01 street_lamp_02 book_encyclopedia_set_01 marble_bust_01 mantel_clock_01
vintage_grandfather_clock_01 GreenChair_01 brass_candleholders Chandelier_03 lantern_chandelier_01 dutch_ship_medium
seadogs_compass magnifying_glass_01 gothic_statue wooden_ladder_02 planter_box_02 painted_wooden_bench WoodenTable_01
GothicCabinet_01 fancy_picture_frame_01 fancy_picture_frame_02 potted_plant_01 brass_vase_03 antique_ceramic_vase_01
standing_chalkboard_01 shrub_01 island_tree_01 kite_shield wine_barrel_01 vintage_oil_lamp'''.split()
SKIES = ['kloppenheim_02_puresky', 'qwantani_moonrise_puresky']

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'}), timeout=120).read()

def plan(kind, name):
    f = json.loads(get('https://api.polyhaven.com/files/' + name))
    if kind == 'hdri':
        return [(f['hdri']['4k']['hdr'], f'{name}.hdr')]
    if kind == 'tex':
        out = []
        for short, names in {'diff': ('Diffuse', 'diffuse', 'col_1', 'col_01', 'coll1'), 'nor': ('nor_gl',), 'rough': ('Rough', 'rough'), 'disp': ('Displacement', 'disp')}.items():
            k = next((k for k in names if k in f), None)
            if k: out.append((f[k]['2k']['jpg'], f'{name}/{short}.jpg'))
            else: print('no', short, 'map for', name, list(f))
        return out
    if "gltf" not in f: return print("no gltf for", name, list(f)) or []
    g = f['gltf']['1k']['gltf']
    return [(g, f'{name}/{name}.gltf')] + [(v, f'{name}/{k}') for k, v in g['include'].items()]

def save(job):
    f, rel = job
    path = os.path.normpath(os.path.join(OUT, rel))
    assert path.startswith(OUT + os.sep), rel
    if os.path.exists(path) and os.path.getsize(path) == f['size']:
        return 0
    data = get(f['url'])
    assert hashlib.md5(data).hexdigest() == f['md5'], 'bad checksum: ' + rel
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as out:
        out.write(data)
    return len(data)

if __name__ == '__main__':
    with ThreadPoolExecutor(10) as ex:
        items = [('tex', n) for n in TEX] + [('model', n) for n in MODELS] + [('hdri', n) for n in SKIES]
        jobs = [j for p in ex.map(lambda i: plan(*i), items) for j in p]
        print(len(jobs), 'files,', round(sum(j[0]['size'] for j in jobs) / 1e6), 'MB in total')
        print('downloaded', round(sum(ex.map(save, jobs)) / 1e6), 'MB')
