"""Bake native ODM diffuse lighting with Cycles. Run using Blender's background Python.

Profiles are JSON (a YAML subset). Geometry and base textures remain unchanged.
Output is version-4 OpenYAMM lighting plus a dependency/quality report.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bake_geometry import (TERRAIN_CELL_TRIANGLES, chart_basis, chart_size, covering_faces, fnv,
                           pack_lightmap_charts, point_in_polygon, rgbm, rle_bgra, terrain_triangles_on_floors)
import black_faces
from bake_assets import (bake_texture_paths, dependency_file, dependency_name, liquid_face_colours,
                         texture_logical_scale)
import land_shade

sys.path.insert(0, str(ROOT / 'tools/mm_export'))
from map_export import parse_odm_file


# A Python 3 with PyYAML for the helpers Blender's own Python cannot run (it bundles no PyYAML); OPENYAMM_PYTHON3
# names another one, e.g. MSYS2's on Windows.
PYTHON3 = os.environ.get('OPENYAMM_PYTHON3', '/usr/bin/python3')

# The glTF importer turns glTF's Y-up space into Blender's Z-up one: Blender = GLTF_TO_BLENDER @ glTF.
GLTF_TO_BLENDER = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def casts_shadow(material):
    """The runtime shadow rule (ModelRenderer): blended and camera-facing (openyamm_billboard) materials cast none."""
    return material is None or (material.blend_method != 'BLEND' and not material.get('openyamm_billboard'))


def casting_faces_only(obj):
    """Deletes the faces of non-casting materials from an imported mesh; False when none remain."""
    silent = {index for index, slot in enumerate(obj.material_slots) if not casts_shadow(slot.material)}
    if silent:
        mesh = bmesh.new()
        mesh.from_mesh(obj.data)
        bmesh.ops.delete(mesh, geom=[face for face in mesh.faces if face.material_index in silent], context='FACES')
        mesh.to_mesh(obj.data)
        mesh.free()
    return len(obj.data.polygons) > 0


def terrain_tile_table_name(assets, world):
    """The engine's terrain tile table for a world (game/maps/TerrainTileData.cpp): MM6, MM7 and MM8 their own; another
    world the tileset its world.yml names in terrainTileset (Xeen: mm7), MM8's when it names none (Hesper)."""
    if world not in ('mm6', 'mm7', 'mm8'):
        manifest = assets / 'worlds' / world / 'world.yml'
        named = re.search(r'^terrainTileset:\s*(\w+)', manifest.read_text(), re.M) if manifest.exists() else None
        world = named.group(1).lower() if named else 'mm8'
        if world not in ('mm6', 'mm7', 'mm8'):
            raise ValueError(f'{manifest}: terrainTileset must be mm6, mm7 or mm8')
    return {'mm6': 'terrain_tile_data_3.txt', 'mm7': 'terrain_tile_data_2.txt'}.get(world, 'terrain_tile_data.txt')


def decoration_model_casters(game_binary, profile, out, dependency, assets, extra_sources, changing):
    """Shadow-only copies of every 3D decoration placement; returns the objects and the decoration entity indices.

    The placements come from the game itself (openyamm --headless-export-decoration-models), so heights, height
    jitter, yaw and offsets match the rendered models. Each model is imported once (its LOD0 meshes) and linked into
    every placement. Like the sprite cards, the copies only cast: they are invisible to the camera and to bounces.
    Faces of blended or camera-facing materials (flame cards, foam) are removed first: the runtime shadows skip them
    too, since a camera-facing card has no fixed shadow and a flipbook card would cast its whole atlas."""
    export = out / 'decoration_models.json'
    subprocess.check_call([str(game_binary), '--asset-root', str(assets), '--world', profile['world'],
                           '--headless-export-decoration-models', profile['map'], str(export)], cwd=ROOT,
                          stdout=subprocess.DEVNULL)
    placements = json.loads(export.read_text())
    # The engine manifest binds every world's decorations; a world may extend it with its own.
    dependency(assets / 'engine/models/decorations.yml')
    world_manifest = assets / 'worlds' / profile['world'] / 'models/decorations.yml'
    if world_manifest.exists():
        dependency(world_manifest)
    to_bake = Matrix.Scale(1 / 128, 4)
    casters, modelled = [], set()
    for model in placements['models']:
        # A hidden or replaceable model has no fixed silhouette to bake into the ground.
        modelled.update(p['entity'] for p in model['placements'])
        fixed = [p for p in model['placements'] if p['entity'] not in changing]
        if not fixed:
            continue
        # The model's source (assets_source): a cooked runtime copy references .oytex textures Blender cannot read.
        path = dependency_file(assets, model['model'], extra_sources)
        dependency(path)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(path))
        imported = [obj for obj in bpy.data.objects if obj not in before]
        sources = [obj for obj in imported if obj.type == 'MESH' and casting_faces_only(obj)]
        for placement in fixed:
            values = placement['matrix']
            world = Matrix([[values[column * 4 + row] for column in range(4)] for row in range(4)])
            for source in sources:
                caster = source.copy()
                caster.parent = None
                bpy.context.scene.collection.objects.link(caster)
                caster.matrix_world = to_bake @ world @ GLTF_TO_BLENDER.inverted() @ source.matrix_world
                caster.visible_camera = False
                caster.visible_diffuse = False
                caster.visible_glossy = False
                caster.visible_transmission = False
                casters.append(caster)
        for obj in imported:
            bpy.data.objects.remove(obj, do_unlink=True)
    print('DECORATION MODEL CASTERS', len(placements['models']), 'models', len(modelled - changing), 'fixed placements',
          len(casters), 'objects', flush=True)
    return casters, modelled


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--azimuth', type=float)
    parser.add_argument('--samples', type=int)
    parser.add_argument('--decoration-shadows', action=argparse.BooleanOptionalAction, default=None,
                        help='Bake static decoration shadows into the sun terms only: 3D decoration models '
                             '(engine/models/decorations.yml) as meshes, other decorations as sprite cards')
    parser.add_argument('--game-binary', type=Path, default=ROOT / 'build/game/openyamm',
                        help='OpenYAMM build that exports the 3D decoration placements')
    parser.add_argument('--preview-only', action='store_true')
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev',
                        help='Runtime asset tree holding the map (default assets_dev; a staged world: its stage)')
    parser.add_argument('--sources', type=Path, action='append', default=[],
                        help='Extra source art root beside the sibling assets_source (a stage\'s gathered sources)')
    migration = parser.add_mutually_exclusive_group()
    migration.add_argument('--model-probes-only', type=Path,
                        help='Extend an installed v3 bake with model lighting; retain every surface and sprite sample')
    migration.add_argument('--sun-direct-only', type=Path,
                           help='Extend an installed v4 bake with direct-only surface pages for moving mesh shadows')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    assets = args.assets.resolve()
    extra_sources = [path.resolve() for path in args.sources]
    profile = json.loads(args.profile.read_text())
    retained = None
    retained_path = args.model_probes_only or args.sun_direct_only
    if retained_path:
        installed_recipe = json.loads(retained_path.with_suffix('.bake.json').read_text())
        if profile != installed_recipe['profile']:
            raise ValueError('Probe migration must use the exact installed bake profile')
        retained = retained_path.read_bytes()
        expected_version = 4 if args.sun_direct_only else 3
        if retained[:8] != b'OYMLIT1\0' or struct.unpack_from('<I', retained, 8)[0] != expected_version:
            raise ValueError(f'Lighting migration expects a version-{expected_version} bake')
        if any(value is not None for value in (args.azimuth, args.samples, args.decoration_shadows)):
            raise ValueError('Lighting migration cannot override an installed profile')
    if args.azimuth is not None:
        profile['azimuth'] = args.azimuth
    if args.samples is not None:
        profile['samples'] = args.samples
    if args.decoration_shadows is not None:
        profile['decoration_shadows'] = args.decoration_shadows
    if not isinstance(profile.get('decoration_shadows', False), bool):
        raise ValueError('decoration_shadows must be a boolean')
    if 'event_hidden_land_shadows' in profile:
        raise ValueError('event_hidden_land_shadows is retired (D-241): the faces an event hides cast at load and '
                         'their groups bake land-shade states; remove the key from the profile')
    world, map_name = profile['world'], profile['map']
    source = assets / 'worlds' / world / 'maps' / map_name
    native = parse_odm_file(source)['payload']
    # Read the same scene metadata as runtime; Blender does not bundle PyYAML.
    metadata = json.loads(subprocess.check_output([
        PYTHON3, '-c',
        'import json,sys,yaml; print(json.dumps(yaml.safe_load(open(sys.argv[1]))))',
        str(source.with_suffix('.scene.yml'))], text=True))
    if metadata.get('mechanisms') or metadata.get('scene_profile', 'classic_odm') != 'classic_odm':
        raise ValueError('This producer supports static ClassicOdm scenes; exclude moving mechanisms explicitly first')
    if metadata.get('terrain', {}).get('attribute_overrides'):
        raise ValueError('Terrain attribute overrides require an explicit bake export implementation')
    native['tile_set_lookup_indices'] = metadata['environment']['tile_set_lookup_indices']
    for override in metadata.get('bmodel_faces', {}).get('interactive_faces', []):
        native['bmodels'][override['bmodel_index']]['faces'][override['face_index']]['attributes'] = override['legacy_attributes']
    # Kore W-9: the scene's outdoor destructibles. One that is not thin is a run of its own for the land-shade groups
    # below (its shade leaves with it); a thin one's faces are lit but cast no shadow (thin_faces).
    destructible_runs, thin_faces = land_shade.destructible_runs(native['bmodels'], metadata.get('destructibles') or [])
    for key in ['building_page_size', 'terrain_size']:
        if not 64 <= profile[key] <= 4096 or profile[key] & (profile[key]-1):
            raise ValueError(key+' must be a power of two between 64 and 4096')
    if profile['samples'] < 1 or profile['units_per_texel'] <= 0:
        raise ValueError('Samples and texel spacing must be positive')
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    deps = {}
    def dependency(path):
        # Recorded relative to the runtime tree; source art in assets_source keeps the same relative path.
        rel = dependency_name(assets, path, extra_sources)
        deps[rel] = fnv(path.read_bytes())
    dependency(source)
    dependency(source.with_suffix('.scene.yml'))
    recipe = source.with_suffix('.bake.json')
    recipe_data = {'profile': profile, 'backend': bpy.app.version_string,
                   'producer_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   'geometry_helper_sha256': hashlib.sha256(
                       Path(__file__).with_name('bake_geometry.py').read_bytes()).hexdigest(),
                   'asset_helper_sha256': hashlib.sha256(
                       Path(__file__).with_name('bake_assets.py').read_bytes()).hexdigest()}
    if profile.get('decoration_shadows', False):
        recipe_data['decoration_helper_sha256'] = hashlib.sha256(
            Path(__file__).with_name('bake_decorations.py').read_bytes()).hexdigest()
    # D-241, land-shade states: every face that stands at load casts in the base pages, as before RQ-4. The cogs one run
    # of the map's script hides together (land_shade.hide_groups) bake the terrain page and the probes again without
    # them; what changes goes into <map>.landshade, which the game lays over the base while their faces are hidden.
    # The recipe records the groups (tools/xeen/check_faces.py reads them for staged.shade).
    standing_cogs = {face['cog_number'] for model in native['bmodels'] for face in model['faces']
                     if face['cog_number'] and not face['attributes'] & 0x2000}
    hide_groups = [] if retained_path else land_shade.hide_groups(
        land_shade.script_hide_runs(assets, world, map_name) + destructible_runs, standing_cogs)
    if hide_groups:
        recipe_data['land_shade_groups'] = [list(cogs) for cogs in hide_groups]
    if retained is not None:
        recipe_data = dict(installed_recipe)
        stage = 'sun_direct' if args.sun_direct_only else 'model_probe'
        recipe_data[stage+'_producer_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        recipe_data[stage+'_backend'] = bpy.app.version_string
    (out / recipe.name).write_text(json.dumps(recipe_data, sort_keys=True, indent=2)+'\n')
    deps[recipe.relative_to(assets).as_posix()] = fnv((out / recipe.name).read_bytes())
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = profile['samples']
    scene.cycles.seed = 17
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 16
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes['Background']
    sky.inputs[0].default_value = (1, 1, 1, 1)
    sun_data = bpy.data.lights.new('baked sun', 'SUN')
    sun_data.angle = math.radians(2)
    sun = bpy.data.objects.new('baked sun', sun_data)
    scene.collection.objects.link(sun)
    a, e = math.radians(profile['azimuth']), math.radians(profile['elevation'])
    toward_sun = Vector((math.cos(e)*math.cos(a), math.cos(e)*math.sin(a), math.sin(e)))
    sun.rotation_euler = (-toward_sun).to_track_quat('-Z', 'Y').to_euler()
    materials = {}
    # Face texture name -> mean colour of its opaque texels: black_faces leaves out faces too dark to show light.
    texture_darkness = {}
    texture_paths, terrain_paths = bake_texture_paths(assets, world, extra_sources)
    # A face liquid with no picture of its own (engine/liquids/liquids.yml, e.g. Xeen's mirror xmirror) bakes as its
    # liquids.yml colour, as in bake_indoor.py.
    liquid_colours, liquids_path = liquid_face_colours(assets, world)
    def material(name, terrain=False):
        key = name.lower() + ('_terrain' if terrain else '')
        if key in materials:
            return materials[key]
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Roughness'].default_value = 1
        bsdf.inputs['Specular IOR Level'].default_value = 0
        path = (terrain_paths if terrain else texture_paths).get(name.lower())
        if path is None and not terrain and name.lower() in liquid_colours:
            dependency(liquids_path[name.lower()])
            bsdf.inputs['Base Color'].default_value = (*liquid_colours[name.lower()], 1)
            materials[key] = (mat, (128, 128))
            return materials[key]
        if path is None:
            raise ValueError('Missing authoritative bake material: '+key)
        dependency(path)
        original = bpy.data.images.load(str(path), check_existing=True)
        image = original.copy()
        pixels = np.array(image.pixels[:], dtype=np.float32).reshape(-1,4)
        # Native non-sprite magenta color key, as in ImageAssetLoader. Terrain shore cutouts
        # expose animated water at runtime; use a low-reflectance static water color for bounce.
        transparent = (pixels[:,0] >= 248/255) & (pixels[:,1] <= 8/255) & (pixels[:,2] >= 248/255)
        if terrain:
            pixels[transparent] = (.035,.07,.1,1)
            if name.lower().startswith('wtr'):
                pixels[:] = (.035,.07,.1,1)
        else:
            pixels[transparent,3] = 0
        image.pixels.foreach_set(pixels.ravel())
        image.update()
        if not terrain:
            texture_darkness[name.lower()] = black_faces.texture_darkness(pixels)
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = image
        tex.interpolation = 'Closest'
        tex.extension = 'REPEAT'
        uv = mat.node_tree.nodes.new('ShaderNodeUVMap')
        uv.uv_map = 'material'
        mat.node_tree.links.new(uv.outputs['UV'], tex.inputs['Vector'])
        mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        mat.node_tree.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        scale = texture_logical_scale(path)
        materials[key] = (mat, (image.size[0] // scale, image.size[1] // scale))
        return materials[key]

    page_size = profile['building_page_size']
    pages = []
    direct_pages = []
    records = []
    charts = []
    groups = {}
    # Kore W-9: the entries of thin destructibles' faces, by page; they bake into the page but cast nothing.
    thin_groups = {}
    page_cogs = {}
    # A face that exactly repeats another (the same texture on the same corners, as Harmondale's two coincident bell
    # towers, OY-231) is charted once: both copies would shade each other black. The copy shares the chart.
    charted_faces = {}
    duplicate_faces = []
    # A face wholly inside a larger face of its plane and facing (MM8's boat trims) would bake black under it: it is
    # left out of the bake and reads the larger face's chart (covering_faces).
    candidates = [(bi, fi) for bi, model in enumerate(native['bmodels']) for fi, face in enumerate(model['faces'])
                  if len(face['vertex_indices']) >= 3 and not face['attributes'] & 0x2000 and face['texture_name']
                  and (bi, fi) not in thin_faces]
    covers = covering_faces([[tuple(native['bmodels'][bi]['vertices'][i][k] for k in 'xyz')
                              for i in native['bmodels'][bi]['faces'][fi]['vertex_indices']]
                             for bi, fi in candidates])
    covered_faces = {candidates[index]: candidates[other] for index, other in covers.items()}
    covered_records = []
    chart_of_face = {}
    for bi, model in enumerate(native['bmodels']):
        for fi, face in enumerate(model['faces']):
            points = [Vector(tuple(model['vertices'][i][k] for k in 'xyz'))
                      for i in face['vertex_indices']]
            record = {'model': bi, 'face': fi, 'page': 65535, 'uvs': [(0,0)]*len(points)}
            records.append(record)
            if len(points) < 3 or face['attributes'] & 0x2000 or not face['texture_name']:
                continue
            if (bi, fi) in covered_faces:
                covered_records.append((record, points, covered_faces[(bi, fi)]))
                continue
            corners = tuple(tuple(round(p[k]) for k in range(3)) for p in points)
            face_key = (face['texture_name'].lower(), tuple(sorted(corners)))
            if face_key in charted_faces:
                duplicate_faces.append((record, corners, charted_faces[face_key]))
                continue
            charted_faces[face_key] = (record, corners)
            # The chart lies along the face's smallest bounding rectangle (chart_basis): a thin strip lies along it.
            basis = chart_basis(points)
            if basis is None:
                continue
            axis_u, axis_v = (Vector(axis) for axis in basis)
            coords = [(p.dot(axis_u), p.dot(axis_v)) for p in points]
            lo = np.min(coords, axis=0)
            hi = np.max(coords, axis=0)
            span = np.maximum(hi-lo, 1)
            # UV bounds lie on texel centers, leaving size-1 raster intervals. Tiny
            # oblique faces need interior samples: a 2x2 chart can miss every sample
            # and bake completely black even when the face is exposed to the sky.
            # chart_size grows a chart until a texel centre lies inside the face (pin 100).
            # A profile may give named models a finer texel spacing (detail geometry with small reliefs).
            spacing = profile.get('model_units_per_texel', {}).get(model['name'], profile['units_per_texel'])
            w, h = chart_size(coords, spacing)
            mat, (tw, th) = material(face['texture_name'])
            tex_uv = [((u+face['texture_delta_u'])/tw, 1-(v+face['texture_delta_v'])/th)
                      for u,v in zip(face['texture_us'],face['texture_vs'])]
            charts.append({'record': record, 'points': points, 'coords': coords, 'lo': lo, 'span': span,
                           'size': (w, h), 'material_uvs': tex_uv, 'material': mat, 'cog': face['cog_number'],
                           'thin': (bi, fi) in thin_faces, 'texture': face['texture_name'], 'axes': (axis_u, axis_v)})
            chart_of_face[(bi, fi)] = charts[-1]

    placements, building_dimensions = pack_lightmap_charts(
        [chart['size'] for chart in charts], page_size)
    for chart, (pi, x, y, w, h) in zip(charts, placements):
        page_width, page_height = building_dimensions[pi]
        light_uv = [((x+.5+(u-chart['lo'][0])/chart['span'][0]*(w-1))/page_width,
                     (y+.5+(v-chart['lo'][1])/chart['span'][1]*(h-1))/page_height)
                    for u,v in chart['coords']]
        chart['record'].update(page=2+pi*2, uvs=light_uv)
        chart['placement'] = (x, y, w, h, page_width, page_height)
        entry = (chart['points'], chart['material_uvs'], light_uv, chart['material'])
        if chart['thin']:
            thin_groups.setdefault(pi, []).append(entry)
            continue
        groups.setdefault(pi, []).append(entry)
        page_cogs.setdefault(pi, []).append(chart['cog'])
    for record, corners, (charted, charted_corners) in duplicate_faces:
        # The charted face's lightmap coordinates at each of the copy's corners, whatever order it lists them in.
        uv_at = dict(zip(charted_corners, charted['uvs']))
        record.update(page=charted['page'], uvs=[uv_at[corner] for corner in corners])
    if duplicate_faces:
        print('DUPLICATE FACES SHARING A CHART', len(duplicate_faces), flush=True)
    for record, points, cover in covered_records:
        # The covering face's chart, read at the covered face's corners (they lie inside it, in its plane).
        chart = chart_of_face.get(cover)
        if chart is None:
            print('WARNING COVERED FACE WITHOUT A CHART', record['model'], record['face'], 'under', cover, flush=True)
            continue
        x, y, w, h, page_width, page_height = chart['placement']
        axis_u, axis_v = chart['axes']
        record.update(page=chart['record']['page'], uvs=[
            ((x+.5+(p.dot(axis_u)-chart['lo'][0])/chart['span'][0]*(w-1))/page_width,
             (y+.5+(p.dot(axis_v)-chart['lo'][1])/chart['span'][1]*(h-1))/page_height) for p in points])
    if covered_records:
        print('COVERED FACES READING THEIR COVER\'S CHART', len(covered_records), flush=True)

    # Each page is a mesh with split face vertices, retaining native triangle fans.
    def make_mesh(name, entries, dimensions):
        verts, triangles, uvs, light_uvs, mats = [], [], [], [], []
        for points, texcoords, lighting, mat in entries:
            offset = len(verts)
            verts.extend([tuple(p/128) for p in points])
            uvs.extend(texcoords)
            light_uvs.extend(lighting)
            for i in range(1,len(points)-1):
                triangles.append((offset,offset+i,offset+i+1))
                mats.append(mat)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], triangles)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        uv = mesh.uv_layers.new(name='material')
        lm = mesh.uv_layers.new(name='lighting')
        slots = {}
        for poly, mat in zip(mesh.polygons,mats):
            if mat.name not in slots:
                slots[mat.name] = len(mesh.materials)
                mesh.materials.append(mat)
            poly.material_index = slots[mat.name]
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                uv.data[li].uv = uvs[vi]
                lm.data[li].uv = light_uvs[vi]
        mesh.uv_layers.active = lm
        lm.active_render = True
        return obj, dimensions

    # Exact native diagonal and world coordinates. One world-space terrain atlas in the first proof.
    table = assets / 'engine/data_tables' / terrain_tile_table_name(assets, world)
    dependency(table)
    descriptors = list(csv.DictReader(table.open(), delimiter='\t'))
    entries = []
    heights = native['height_map']
    # The terrain's samples per side: 128, or an ODM v2 map's side (tools/mm_export/map_export.py).
    terrain_side = native.get('terrain_side', 128)
    terrain_half = terrain_side // 2
    terrain_last = terrain_side - 1
    terrain_size = profile['terrain_size']
    # Flat terrain triangles lying in the plane of a charted building floor go into their own object that bakes
    # into the terrain page but is invisible to other surfaces' rays: coinciding with the floor, they would shade
    # it black (Ravenshore's crystal plaza). Found again from the geometry on every bake.
    floors = [(chart['points'][0].z, [(p.x, p.y) for p in chart['points']]) for chart in charts
              if all(p.z == chart['points'][0].z for p in chart['points'])]
    on_floors = set(terrain_triangles_on_floors(heights, floors))
    floor_entries = []
    for gy in range(terrain_last):
        for gx in range(terrain_last):
            corners = [(gx,gy),(gx,gy+1),(gx+1,gy),(gx+1,gy+1)]
            points = [Vector(((x-terrain_half)*512,(terrain_half-y)*512,heights[y*terrain_side+x]*32)) for x,y in corners]
            raw = native['tile_map'][gy*terrain_side+gx]
            ti = raw if raw < 90 else native['tile_set_lookup_indices'][(raw-90)//36]+(raw-90)%36
            mat, _ = material(descriptors[ti]['texture_name'], terrain=True)
            texcoords = [(0,1),(0,0),(1,1),(1,0)]
            light = [((x/terrain_last*(terrain_size-1)+.5)/terrain_size,
                      (y/terrain_last*(terrain_size-1)+.5)/terrain_size) for x,y in corners]
            for triangle, indices in enumerate(TERRAIN_CELL_TRIANGLES):
                (floor_entries if (gx, gy, triangle) in on_floors else entries).append(
                    ([points[i] for i in indices], [texcoords[i] for i in indices], [light[i] for i in indices], mat))
    objects = [make_mesh('terrain', entries, (terrain_size, terrain_size))]
    # Objects baked together with an atlas object, into its page.
    companions = {'terrain': []}
    if floor_entries:
        floor_terrain, _ = make_mesh('terrain_on_floors', floor_entries, (terrain_size, terrain_size))
        floor_terrain.visible_shadow = False
        floor_terrain.visible_diffuse = False
        floor_terrain.visible_glossy = False
        floor_terrain.visible_transmission = False
        companions['terrain'].append(floor_terrain)
    print('TERRAIN TRIANGLES ON FLOORS', len(floor_entries), flush=True)
    def cast_nothing(obj):
        # Seen by no other surface's rays: it neither shades nor bounces light, but still bakes its own light.
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_glossy = False
        obj.visible_transmission = False

    page_objects = []
    for pi in range(len(building_dimensions)):
        if pi not in thin_groups:
            page_objects.append(make_mesh('buildings_'+str(pi), groups[pi], building_dimensions[pi]))
            continue
        # A page with thin destructibles' faces (Kore W-9): they bake with it, from an object that casts nothing.
        if pi not in groups:
            page_objects.append(make_mesh('buildings_'+str(pi), thin_groups[pi], building_dimensions[pi]))
            cast_nothing(page_objects[-1][0])
            continue
        page_objects.append(make_mesh('buildings_'+str(pi), groups[pi], building_dimensions[pi]))
        thin_object, _ = make_mesh('buildings_'+str(pi)+'_thin', thin_groups[pi], building_dimensions[pi])
        cast_nothing(thin_object)
        companions[page_objects[-1][0].name] = [thin_object]
    if thin_groups:
        print('THIN DESTRUCTIBLE FACES', sum(len(entries) for entries in thin_groups.values()), flush=True)
    objects.extend(page_objects)
    decoration_objects = []
    model_casters = []
    decoration_report = None
    if profile.get('decoration_shadows', False):
        effective_profile = out / 'effective_profile.json'
        effective_profile.write_text(json.dumps(profile, indent=2) + '\n')
        decoration_report = json.loads(subprocess.check_output([
            PYTHON3, str(Path(__file__).with_name('bake_decorations.py')),
            '--profile', str(effective_profile), '--output', str(out / 'decoration_masks'), '--assets', str(assets)],
            text=True))
        for path in decoration_report['dependencies']:
            dependency(assets / path)
        # Decorations the game draws as 3D models cast with their meshes, placed exactly as the game places them.
        changing = set(decoration_report['changing_models'])
        model_casters, modelled = decoration_model_casters(args.game_binary, profile, out, dependency, assets,
                                                           extra_sources, changing)
        decoration_report['cards'] = [card for card in decoration_report['cards'] if card['index'] not in modelled]
        decoration_report['model_casters'] = {'decorations': len(modelled - changing), 'objects': len(model_casters),
                                              'changing': len(modelled & changing)}
        card_materials = {}
        right = Vector((-math.sin(a), math.cos(a), 0))
        for card in decoration_report['cards']:
            if card['mask'] not in card_materials:
                mat = bpy.data.materials.new('decoration_' + Path(card['mask']).stem)
                mat.use_nodes = True
                nodes, links = mat.node_tree.nodes, mat.node_tree.links
                nodes.clear()
                output_node = nodes.new('ShaderNodeOutputMaterial')
                transparent = nodes.new('ShaderNodeBsdfTransparent')
                opaque = nodes.new('ShaderNodeBsdfDiffuse')
                opaque.inputs['Color'].default_value = (0, 0, 0, 1)
                mix = nodes.new('ShaderNodeMixShader')
                mask = nodes.new('ShaderNodeTexImage')
                mask.image = bpy.data.images.load(card['mask'], check_existing=True)
                mask.image.colorspace_settings.name = 'Non-Color'
                mask.extension = 'CLIP'
                mask.interpolation = 'Linear'
                uv = nodes.new('ShaderNodeUVMap')
                uv.uv_map = 'material'
                links.new(uv.outputs['UV'], mask.inputs['Vector'])
                links.new(mask.outputs['Color'], mix.inputs[0])
                links.new(transparent.outputs[0], mix.inputs[1])
                links.new(opaque.outputs[0], mix.inputs[2])
                links.new(mix.outputs[0], output_node.inputs['Surface'])
                card_materials[card['mask']] = mat
            base = Vector(tuple(card['position'][k] for k in 'xyz'))
            half = right * (card['width'] / 2)
            up = Vector((0, 0, card['height']))
            points = [base - half, base + half, base + half + up, base - half + up]
            u0, u1 = (1, 0) if card['mirrored'] else (0, 1)
            uv = [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]
            obj, _ = make_mesh('decoration_' + str(card['index']),
                               [(points, uv, uv, card_materials[card['mask']])], (0, 0))
            obj.visible_camera = False
            obj.visible_diffuse = False
            obj.visible_glossy = False
            obj.visible_transmission = False
            decoration_objects.append(obj)
        # Dense foliage can require many transparent intersections along a sun ray.
        scene.cycles.transparent_max_bounces = max(64, scene.cycles.transparent_max_bounces)
        print('DECORATION SHADOWS', decoration_report['counts'], decoration_report['skip_reasons'], flush=True)
    if args.preview_only:
        camera_data = bpy.data.cameras.new('review camera')
        camera = bpy.data.objects.new('review camera',camera_data)
        scene.collection.objects.link(camera)
        scene.camera = camera
        camera.location = Vector(profile['preview_position'])/128
        target = Vector(profile['preview_target'])/128
        camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
        camera_data.clip_end = 10000
        camera_data.lens = 32
        scene.render.resolution_x, scene.render.resolution_y = 800,600
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.view_settings.view_transform = 'Standard'
        scene.cycles.samples = 8
        sun_data.energy = profile['sun_energy']
        sky.inputs[1].default_value = profile['sky_energy']
        for angle in [45,135,225,315]:
            azimuth = math.radians(angle)
            direction = Vector((math.cos(e)*math.cos(azimuth),math.cos(e)*math.sin(azimuth),math.sin(e)))
            sun.rotation_euler = (-direction).to_track_quat('-Z','Y').to_euler()
            # Rotate the bake-only cards around their own ground anchors for each preview sun.
            for obj, card in zip(decoration_objects, decoration_report['cards'] if decoration_report else []):
                base = Vector(tuple(card['position'][k] for k in 'xyz')) / 128
                rotation = Matrix.Rotation(azimuth - a, 4, 'Z')
                obj.matrix_world = Matrix.Translation(base) @ rotation @ Matrix.Translation(-base)
            scene.render.filepath = str(out / ('sun_'+str(angle)+'.png'))
            bpy.ops.render.render(write_still=True)
        return
    # Probe receivers do not cast shadows or contribute bounce. They sample diffuse light facing upward,
    # matching the native billboard's ground-facing illumination convention.
    locations = set()
    for gy in range(1,terrain_last):
        for gx in range(1,terrain_last):
            locations.add(((gx-terrain_half)*512, (terrain_half-gy)*512))
    for model in native['bmodels']:
        if not model['vertices']:
            continue
        for x in range(math.floor(min(v['x'] for v in model['vertices'])/128)*128-128,
                       math.ceil(max(v['x'] for v in model['vertices'])/128)*128+129,128):
            for y in range(math.floor(min(v['y'] for v in model['vertices'])/128)*128-128,
                           math.ceil(max(v['y'] for v in model['vertices'])/128)*128+129,128):
                if -terrain_half*512+512 <= x <= terrain_half*512-1024 and -terrain_half*512+1024 <= y <= terrain_half*512-512:
                    locations.add((x,y))
    probe_positions = []
    for x,y in sorted(locations):
        gx, gy = x/512+terrain_half, terrain_half-y/512
        ix, iy = int(gx),int(gy)
        fx, fy = gx-ix,gy-iy
        tl,tr,bl,br = [heights[j*terrain_side+i]*32 for i,j in [(ix,iy),(ix+1,iy),(ix,iy+1),(ix+1,iy+1)]]
        z = tl+(tr-tl)*fx+(bl-tl)*fy if fx+fy <= 1 else br+(bl-br)*(1-fx)+(tr-br)*(1-fy)
        for dz in [96,384,1152]:
            probe_positions.append((x,y,z+dz))
    probe_size = 2**math.ceil(math.log2(math.ceil(math.sqrt(len(probe_positions)))*3))
    columns = probe_size//3
    probe_mat = bpy.data.materials.new('probe receiver')
    probe_mat.use_nodes = True
    probe_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1,1,1,1)
    probe_entries = []
    probe_texels = []
    for index,(x,y,z) in enumerate(probe_positions):
        px,py = (index%columns)*3, (index//columns)*3
        coords = [((px+.25)/probe_size,(py+.25)/probe_size),
                  ((px+2.75)/probe_size,(py+.25)/probe_size),
                  ((px+2.75)/probe_size,(py+2.75)/probe_size),
                  ((px+.25)/probe_size,(py+2.75)/probe_size)]
        points = [Vector((x+dx,y+dy,z)) for dx,dy in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
        probe_entries.append((points,[(0,0)]*4,coords,probe_mat))
        probe_texels.append((py+1,px+1))
    probe_object = make_mesh('probes',probe_entries,(probe_size,probe_size))
    probe_object[0].visible_shadow = False
    probe_object[0].visible_diffuse = False
    probe_object[0].visible_glossy = False
    objects.append(probe_object)
    probe_values = {}
    # Sun plus sky light of each building page, for the check of the floors on flat terrain below.
    building_light = {}
    stats = {'profile': profile, 'blender': bpy.app.version_string, 'device': scene.cycles.device,
             'sun_direction': list(toward_sun), 'bakes': [], 'dependencies': deps,
             'probe_count': len(probe_positions), 'atlas_pages': 2*(len(objects)-1),
             'atlas_bytes': sum(width*height*8 for obj,(width,height) in objects[:-1])}
    stats['terrain_triangles_on_floors'] = sorted(on_floors)
    if decoration_report is not None:
        stats['decoration_shadows'] = decoration_report
    def bake_terms(obj, width, height, terms, receive, keep_raw=True):
        """Bakes the object with its companions into a float image once per term; receive(term, pixels, seconds).
        keep_raw: the raw pages go into the output as <object>_<term>.npy, for tracing."""
        target = bpy.data.images.new(obj.name, width=width, height=height, float_buffer=True)
        baked = [obj] + companions.get(obj.name, [])
        for mat in {mat for member in baked for mat in member.data.materials}:
            node = mat.node_tree.nodes.get('BakeTarget') or mat.node_tree.nodes.new('ShaderNodeTexImage')
            node.name = 'BakeTarget'
            node.image = target
            mat.node_tree.nodes.active = node
        bpy.ops.object.select_all(action='DESELECT')
        for member in baked:
            member.select_set(True)
        bpy.context.view_layer.objects.active = obj
        scene.render.bake.use_pass_color = False
        scene.render.bake.use_pass_direct = True
        scene.render.bake.use_pass_indirect = True
        scene.render.bake.margin = 0 if obj.name == 'probes' else 3
        for term in terms:
            for caster in decoration_objects + model_casters:
                caster.hide_render = not term.startswith('sun')
            scene.render.bake.use_pass_direct = term != 'sun_indirect'
            scene.render.bake.use_pass_indirect = term != 'sun_direct'
            sun_data.energy = profile['sun_energy'] if term.startswith('sun') else 0
            sky.inputs[1].default_value = profile['sky_energy'] if term == 'sky' else 0
            start = time.monotonic()
            bpy.ops.object.bake(type='DIFFUSE')
            pixels = np.array(target.pixels[:], dtype=np.float32).reshape(height,width,4)
            if keep_raw:
                np.save(out / (obj.name+'_'+term+'.npy'), pixels)
            if profile.get('clamp_rgbm'):
                # Opt-in for review bakes: clamp outliers instead of failing; the raw .npy keeps them for tracing,
                # and the count goes into the stats.
                over = int((pixels[:, :, :3] > 4).any(axis=2).sum())
                if over:
                    stats.setdefault('clamped', []).append({'object': obj.name, 'term': term, 'texels': over})
                    pixels[:, :, :3] = np.minimum(pixels[:, :, :3], 4)
            receive(term, pixels, time.monotonic()-start)
        bpy.data.images.remove(target)

    def bake_land_shade_states():
        """D-241: the terrain page and the probes baked again without each hide group (and every combination of the
        groups whose patches overlap); the patches of land_shade.py, ready for <map>.landshade."""
        grid = land_shade.TerrainGrid(terrain_side, terrain_size)
        terrain_object, probe_receiver = objects[0][0], probe_object[0]
        response = profile['sun_energy'] / math.pi * toward_sun.z
        base_pages = base_terrain

        def probe_table(values):
            visibility = np.clip(values['sun_direct'].mean(axis=1) / response, 0, 1)
            return np.concatenate([values['sun'], values['sky'], values['sun_indirect'], visibility[:, None]], axis=1)
        base_table = probe_table(base_probes)

        def bake_state(cogs):
            # The pages holding the group's faces give way to copies without them while the terrain and probes bake.
            swapped = []
            for pi, (page, _) in enumerate(page_objects):
                if not cogs & set(page_cogs.get(pi, [])):
                    continue
                kept = [entry for entry, cog in zip(groups[pi], page_cogs[pi]) if cog not in cogs]
                swapped.append((page, make_mesh(page.name + '_state', kept, building_dimensions[pi])[0] if kept else None))
                page.hide_render = True
            terrain, probes = {}, {}
            started = time.monotonic()
            bake_terms(terrain_object, terrain_size, terrain_size, ['sun', 'sky', 'sun_direct'],
                       lambda term, pixels, seconds: terrain.__setitem__(term, pixels), keep_raw=False)
            bake_terms(probe_receiver, probe_size, probe_size, ['sun', 'sky', 'sun_direct', 'sun_indirect'],
                       lambda term, pixels, seconds: probes.__setitem__(
                           term, np.array([pixels[y, x, :3] for y, x in probe_texels])), keep_raw=False)
            for page, copy in swapped:
                page.hide_render = False
                if copy is not None:
                    mesh = copy.data
                    bpy.data.objects.remove(copy, do_unlink=True)
                    bpy.data.meshes.remove(mesh)
            return terrain, probe_table(probes), time.monotonic() - started

        def state(members, terrain, table, rect):
            entry = {'groups': members, 'rect': rect}
            for term, key in (('sun', 'sun'), ('sky', 'sky'), ('sun_direct', 'direct')):
                entry[key] = land_shade.patch(rgbm(terrain[term]), terrain_size, rect)
            moved = np.abs(table - base_table).max(axis=1) > land_shade.PROBE_THRESHOLD
            entry['probes'] = [(int(index), [float(value) for value in table[index]]) for index in np.nonzero(moved)[0]
                               if grid.contains(rect, *probe_positions[index][:2])]
            return entry

        faces, windows = [], []
        for cogs in hide_groups:
            ids, xs, ys, flat = [], [], [], 0
            for model in native['bmodels']:
                for face in model['faces']:
                    if face['cog_number'] in cogs and not face['attributes'] & 0x2000:
                        ids.append(flat)
                        xs += [model['vertices'][i]['x'] for i in face['vertex_indices']]
                        ys += [model['vertices'][i]['y'] for i in face['vertex_indices']]
                    flat += 1
            faces.append(ids)
            windows.append(grid.window((min(xs), min(ys), max(xs), max(ys))) if xs else None)
        states, singles, report = [], [], {'threshold': land_shade.THRESHOLD, 'reach': land_shade.REACH,
                                           'groups': [], 'states': []}
        for index, cogs in enumerate(hide_groups):
            rect = None
            if windows[index] is not None:
                terrain, table, seconds = bake_state(set(cogs))
                rect = land_shade.changed_rect(base_pages, terrain, windows[index])
                if rect is not None:
                    states.append(state([index], terrain, table, rect))
            singles.append(rect)
            report['groups'].append({'cogs': list(cogs), 'faces': len(faces[index]), 'rect': rect})
            print('LAND SHADE GROUP', list(cogs), len(faces[index]), 'faces, patch', rect, flush=True)
        clusters = land_shade.clusters(singles)
        for cluster in clusters:
            # Another cluster's patches (and every group's own) stay clear of this one's combined states.
            others = [rect for index, rect in enumerate(singles) if rect is not None and index not in cluster]
            others += [entry['rect'] for entry in states if len(entry['groups']) > 1]
            inner = land_shade.union_rect(singles[i] for i in cluster)
            others += [land_shade.union_rect(singles[i] for i in other) for other in clusters if other != cluster]
            for members in land_shade.combined_states(cluster, hide_groups):
                terrain, table, seconds = bake_state(set().union(*(hide_groups[i] for i in members)))
                window = tuple(f(windows[i][axis] for i in members) for axis, f in enumerate((min, min, max, max)))
                rect = land_shade.union_rect([land_shade.changed_rect(base_pages, terrain, window)]
                                             + [singles[i] for i in members])
                rect = land_shade.keep_clear(rect, inner, others)
                states.append(state(members, terrain, table, rect))
                print('LAND SHADE GROUPS', [list(hide_groups[i]) for i in members], 'patch', rect, flush=True)
        land_shade.check_states(states, hide_groups)
        report['states'] = [{'groups': entry['groups'], 'rect': entry['rect'], 'probes': len(entry['probes'])}
                            for entry in states]
        stats['land_shade'] = report
        stats['land_shade_groups'] = [(list(cogs), ids) for cogs, ids in zip(hide_groups, faces)]
        return states

    # The base pages and probes, kept for the land-shade states.
    base_terrain = {}
    base_probes = {}
    for obj, (width, height) in objects:
        if args.model_probes_only and obj.name != 'probes':
            continue
        if args.sun_direct_only and obj.name == 'probes':
            continue
        terms = ['sun', 'sky'] if retained is None else []
        if obj.name == 'probes':
            terms += ['sun_direct', 'sun_indirect']
        elif not args.model_probes_only:
            terms += ['sun_direct']
        def receive(term, pixels, seconds):
            if obj.name.startswith('buildings_') and term in ('sun', 'sky'):
                building_light[obj.name] = building_light.get(obj.name, 0) + pixels[:, :, :3].sum(axis=2)
            payload = rgbm(pixels)
            if obj.name == 'probes':
                probe_values[term] = np.array([pixels[y,x,:3] for y,x in probe_texels])
                base_probes[term] = probe_values[term]
            elif term == 'sun_direct':
                direct_pages.append((width,height,rle_bgra(payload)))
            else:
                pages.append((width,height,rle_bgra(payload)))
            if obj.name == 'terrain':
                base_terrain[term] = pixels
            stats['bakes'].append({'object':obj.name,'term':term,'seconds':seconds,
                                   'max':float(pixels[:,:,:3].max())})
            print('BAKED', stats['bakes'][-1], flush=True)
        bake_terms(obj, width, height, terms, receive)
    land_states = []
    if hide_groups and retained is None:
        land_states = bake_land_shade_states()
    # Floors over a flat terrain triangle must not bake black there. A few dark texels can be real (a floor under
    # a roof); most of a floor black is the coinciding-terrain fault coming back.
    if building_light:
        triangle_boxes = []
        for gx, gy, triangle in on_floors:
            corners = [(gx, gy), (gx, gy + 1), (gx + 1, gy), (gx + 1, gy + 1)]
            xs = [(corners[i][0] - terrain_half) * 512 for i in TERRAIN_CELL_TRIANGLES[triangle]]
            ys = [(terrain_half - corners[i][1]) * 512 for i in TERRAIN_CELL_TRIANGLES[triangle]]
            z = heights[corners[TERRAIN_CELL_TRIANGLES[triangle][0]][1] * terrain_side
                        + corners[TERRAIN_CELL_TRIANGLES[triangle][0]][0]] * 32
            triangle_boxes.append((z, min(xs), min(ys), max(xs), max(ys)))
        checked = []
        for chart in charts:
            points = chart['points']
            if any(p.z != points[0].z for p in points) or not any(
                    z == points[0].z and min(p.x for p in points) < x1 and max(p.x for p in points) > x0
                    and min(p.y for p in points) < y1 and max(p.y for p in points) > y0
                    for z, x0, y0, x1, y1 in triangle_boxes):
                continue
            record = chart['record']
            light = building_light.get('buildings_' + str((record['page'] - 2) // 2))
            if light is None:
                continue
            height, width = light.shape
            texels = [(u * width, v * height) for u, v in record['uvs']]
            dark = total = 0
            for row in range(int(min(v for _, v in texels)), int(math.ceil(max(v for _, v in texels)))):
                for column in range(int(min(u for u, _ in texels)), int(math.ceil(max(u for u, _ in texels)))):
                    if point_in_polygon(texels, column + .5, row + .5):
                        total += 1
                        dark += bool(light[row, column] < 1e-3)
            checked.append({'model': record['model'], 'face': record['face'],
                            'black_fraction': round(dark / total, 3) if total else 0})
        black = [entry for entry in checked if entry['black_fraction'] > 0.05]
        stats['floors_on_terrain'] = {'checked': len(checked), 'over_5_percent_black': black}
        print('FLOORS ON FLAT TERRAIN', len(checked), 'checked,', len(black), 'over 5% black', black, flush=True)
    # Faces open to the sky must not bake mostly black (pin 100: a thin plinth strip whose chart no texel centre fell
    # inside). black_faces.py checks installed bakes with the same rule.
    if building_light:
        lights = {2 + 2 * int(name.split('_')[1]): light for name, light in building_light.items()}
        checked_faces = [(chart['record']['model'], chart['record']['face'], [tuple(p) for p in chart['points']],
                          chart['record']['uvs'], chart['record']['page'], chart['texture'])
                         for chart in charts if not chart['thin']]
        dark = {name for name, value in texture_darkness.items() if value < black_faces.DARK_TEXTURE}
        occluders = black_faces.Occluders(black_faces.standing_triangles(native['bmodels'], thin_faces), heights)
        black_open = black_faces.black_open_faces(checked_faces, lights, occluders, dark)
        for entry in black_open:
            entry['name'] = native['bmodels'][entry['model']]['name']
        stats['black_open_faces'] = black_open
        if black_open:
            print('WARNING BLACK OPEN FACES', len(black_open), black_open[:20], flush=True)
        else:
            print('BLACK OPEN FACES 0', flush=True)
    if retained is not None:
        page_count = struct.unpack_from('<I', retained, 32)[0]
        page_offset = struct.unpack_from('<I', retained, 48)[0]
        offset, length = struct.unpack_from('<II', retained, page_offset + (page_count-1)*16 + 8)
        retained_end = offset + length
        metadata_bytes = 24 if args.sun_direct_only else 0
        stride = 13 if args.sun_direct_only else 9
        count, dependency_count = struct.unpack_from('<II', retained, retained_end+metadata_bytes)
        cursor = retained_end + metadata_bytes + 8
        old_probes = np.frombuffer(retained, dtype='<f4', count=count*stride, offset=cursor).reshape(count, stride)
        if count != len(probe_positions) or not np.allclose(old_probes[:, :3], probe_positions, atol=.01):
            raise ValueError('Probe migration changed receiver positions')
        probe_values['sun'] = old_probes[:, 3:6]
        probe_values['sky'] = old_probes[:, 6:9]
        if args.sun_direct_only:
            probe_values['sun_indirect'] = old_probes[:, 9:12]
        cursor += count * stride * 4
        old_dependencies = {}
        for _ in range(dependency_count):
            length, digest = struct.unpack_from('<IQ', retained, cursor)
            cursor += 12
            name = retained[cursor:cursor+length].decode()
            cursor += length
            if name.startswith('worlds/') and '/events/maps/' in name and name.endswith('.lua'):
                continue
            path = dependency_file(assets, name, extra_sources)
            if fnv(path.read_bytes()) != digest:
                raise ValueError('Stale installed bake dependency: ' + name)
            old_dependencies[name] = digest
        if cursor != len(retained):
            raise ValueError('Invalid installed extension length')
        # The atlas bake keeps its provenance. Only the recipe hash and model probes change.
        old_dependencies[recipe.relative_to(assets).as_posix()] = deps[recipe.relative_to(assets).as_posix()]
        deps = old_dependencies
    faces = b''.join(struct.pack('<QIIHHI', (r['model']<<32)|r['face'], r['model'],r['face'],r['page'],
                                int(r['page'] != 65535), sum(len(q['uvs']) for q in records[:i]))
                     for i,r in enumerate(records))
    vertices = b''.join(struct.pack('<ffI',u,v,0xffffffff) for r in records for u,v in r['uvs'])
    if args.sun_direct_only:
        old_face_offset, old_vertex_offset, old_light_offset = struct.unpack_from('<3I', retained, 52)
        if faces != retained[old_face_offset:old_vertex_offset] or vertices != retained[old_vertex_offset:old_light_offset]:
            raise ValueError('Direct-sun migration changed installed atlas placement; reproduce its geometry recipe')
        if len(direct_pages) * 2 != page_count:
            raise ValueError('Direct-sun migration changed installed atlas count')
        for index,(width,height,_) in enumerate(direct_pages):
            if (width,height) != struct.unpack_from('<II', retained, page_offset+index*2*16):
                raise ValueError('Direct-sun migration changed installed atlas dimensions')
    page_offset = 96
    face_offset = page_offset + len(pages)*16
    vertex_offset = face_offset + len(faces)
    light_offset = vertex_offset + len(vertices)
    pixel_offset = light_offset
    payloads, page_records = bytearray(), bytearray()
    for w,h,data in pages:
        page_records += struct.pack('<IIII',w,h,pixel_offset+len(payloads),len(data))
        payloads += data
    # Cycles DIFFUSE light-only is Lambertian outgoing radiance: a unit white receiver has E / pi.
    # Direct visibility is measured in a direct-only bake, never inferred from total sun+bounce RGB.
    direct_response = profile['sun_energy'] / math.pi
    horizontal_response = direct_response * toward_sun.z
    if horizontal_response <= 0:
        raise ValueError('Model sunlight probe bake requires positive sun elevation and energy')
    visibility = old_probes[:, 12] if args.sun_direct_only else np.clip(
        probe_values['sun_direct'].mean(axis=1) / horizontal_response, 0, 1)
    extension = bytearray(struct.pack('<6fII', *toward_sun, *([direct_response]*3), len(probe_positions), len(deps)))
    if args.sun_direct_only:
        extension[:24] = retained[retained_end:retained_end+24]
    for position,sun_value,sky_value,indirect,visible in zip(
            probe_positions, probe_values['sun'], probe_values['sky'], probe_values['sun_indirect'], visibility):
        extension += struct.pack('<13f', *position, *sun_value, *sky_value, *indirect, visible)
    for name, digest in sorted(deps.items()):
        encoded = name.encode()
        extension += struct.pack('<IQ',len(encoded),digest)+encoded
    if not args.model_probes_only:
        extension += struct.pack('<I',len(direct_pages))
        for width,height,data in direct_pages:
            extension += struct.pack('<III',width,height,len(data))+data
    total = pixel_offset + len(payloads) + len(extension)
    header = bytearray(96)
    header[:8] = b'OYMLIT1\0'
    struct.pack_into('<IIQ',header,8,3,96,fnv(source.read_bytes()))
    struct.pack_into('<12I',header,24,len(native['bmodels']),len(records),len(pages),len(records),
                     len(vertices)//12,0,page_offset,face_offset,vertex_offset,light_offset,pixel_offset,total)
    struct.pack_into('<II4f',header,72,0,1,-terrain_half*512,terrain_half*512,terrain_last*512,-terrain_last*512)
    output = out / (source.stem+'.lighting')
    if retained is not None:
        prefix = bytearray(retained[:retained_end])
        assert prefix[96:] == retained[96:retained_end]
        probe_bytes = stride * 4
        old_start = retained_end + metadata_bytes + 8
        old_probe_bytes = retained[old_start:old_start+count*probe_bytes]
        new_probe_bytes = b''.join(extension[32+i*52:32+i*52+probe_bytes] for i in range(count))
        assert old_probe_bytes == new_probe_bytes, 'Migration changed existing sprite samples'
        stats['retained_surface_sha256'] = hashlib.sha256(prefix[96:]).hexdigest()
        stats['retained_sprite_probe_sha256'] = hashlib.sha256(old_probe_bytes).hexdigest()
        struct.pack_into('<II', prefix, 8, 5 if args.sun_direct_only else 4, 96)
        struct.pack_into('<I', prefix, 68, len(prefix) + len(extension))
    else:
        struct.pack_into('<I', header, 8, 5)
        prefix = header+page_records+faces+vertices+payloads
    output.write_bytes(prefix+extension)
    # The land-shade states beside the bake, tied to its bytes (FORMAT.md, "Land-shade states").
    land_shade_path = out / (source.stem+'.landshade')
    land_shade_path.unlink(missing_ok=True)
    if land_states:
        land_shade_path.write_bytes(land_shade.land_shade_file(
            fnv(source.read_bytes()), fnv(output.read_bytes()), terrain_size, stats.pop('land_shade_groups'),
            land_states))
        stats['land_shade']['bytes'] = land_shade_path.stat().st_size
    stats.pop('land_shade_groups', None)
    stats['model_sun_direction'] = list(toward_sun)
    stats['model_direct_response'] = direct_response
    stats['model_visibility_range'] = [float(visibility.min()), float(visibility.max())]
    stats['retained_surface_and_sprite_lighting'] = retained is not None
    stats['direct_sun_pages'] = len(direct_pages)
    stats['direct_sun_compressed_bytes'] = sum(len(data) for _,_,data in direct_pages)
    stats['output_bytes'] = output.stat().st_size
    stats['output_sha256'] = hashlib.sha256(output.read_bytes()).hexdigest()
    (out / 'report.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('OUTPUT',output,flush=True)


if __name__ == '__main__':
    main()
