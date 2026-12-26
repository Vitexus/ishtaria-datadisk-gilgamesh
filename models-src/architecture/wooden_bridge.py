"""The wooden bridge of 0 A.D. (Wildfire Games, CC BY-SA 3.0), made into a bridge a character can cross.

0 A.D. ships one side of it only (`bridge_edge_wooden`: skirt and trestle legs; the deck is a decal painted on its ground)
with ramps down at both ends. Here the ramps are cut off, two sides stand mirrored with their legs outwards and down, and
planks are laid between them. The cross-section is scaled by the same factor up and sideways or less sideways, never more,
so the legs do not lie on their side.

    blender --background --python models-src/architecture/wooden_bridge.py

Headless only: the factory reset would wipe the add-ons of a GUI session. Writes
media/models/architecture/zeroad/village_bridge.glb (44 m, deck top at the origin, for a `deck` structure) and
bridge_wooden.glb (13 m, standing on y = 0, the bridges of the Uruk trails).
"""
import os

import bmesh
import bpy
from mathutils import Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EDGE = os.path.join(ROOT, "..", "ishtaria-client", "assets", "zeroad", "bridges", "bridge_edge_wooden.glb")
OUT = os.path.join(ROOT, "media", "models", "architecture", "zeroad")
FLAT_HALF = 33.0        # model units: the level middle part; beyond it the ramps go down
DECK_TOP = 13.76        # model units above the feet of the legs
STRIP_Y = -5.0          # model units: the middle of the plank strip of the edge; the legs reach out to +y


def side():
    bpy.ops.import_scene.gltf(filepath=EDGE)
    obj = next(o for o in bpy.context.selected_objects if o.type == "MESH")
    obj.data.transform(obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for x, normal in ((-FLAT_HALF, (-1, 0, 0)), (FLAT_HALF, (1, 0, 0))):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0),
                               plane_no=normal, clear_outer=True)
    # the black ground decal under the ramps and the deck
    image = next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE")
    width, height = image.size
    pixels = list(image.pixels)
    uv = bm.loops.layers.uv.active

    def dark(face):
        u = sum(loop[uv].uv.x for loop in face.loops) / len(face.loops)
        v = sum(loop[uv].uv.y for loop in face.loops) / len(face.loops)
        at = (int(v % 1.0 * height) * width + int(u % 1.0 * width)) * 4
        return sum(pixels[at:at + 3]) < 0.06

    bmesh.ops.delete(bm, geom=[f for f in bm.faces if dark(f)], context="FACES")
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def planks(length, width, top, step, material):
    count = round(length / step)
    step = length / count
    for k in range(count):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-length / 2 + (k + 0.5) * step, 0.0, top - 0.06 - 0.008 * (k % 3)))
        plank = bpy.context.object
        plank.scale = (step * 0.94, width, 0.12)
        plank.data.materials.append(material)


def wood():
    material = bpy.data.materials.new("plank")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (0.09, 0.055, 0.03, 1.0)
    shader.inputs["Roughness"].default_value = 0.95
    return material


def bridge(name, length, deck_width, up, across, deck_at):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    along = length / (2 * FLAT_HALF)
    first = side()
    second = first.copy()
    second.data = first.data.copy()
    bpy.context.collection.objects.link(second)
    for obj, turn in ((first, 1.0), (second, -1.0)):
        half = deck_width / 2 - STRIP_Y * across
        obj.data.transform(Matrix.Translation((0.0, half, deck_at - DECK_TOP * up)) @ Matrix.Diagonal((along, across, up, 1.0)))
        if turn < 0:        # half a turn about the vertical: the other side, its legs outwards too
            obj.data.transform(Matrix.Diagonal((-1.0, -1.0, 1.0, 1.0)))
    planks(length, deck_width, deck_at, 0.45 * length / 44.0 if length < 20 else 0.45, wood())
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB")


bridge("village_bridge", 44.0, 4.0, up=0.45, across=0.3, deck_at=0.0)
# the Uruk trails' bridge keeps its length and its height above the bed of the canal
bridge("bridge_wooden", 14.0, 3.0, up=0.16, across=0.13, deck_at=0.0)
