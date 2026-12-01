"""HOLLOW KIN props, set 2: street and basement clutter (own models; 2026-11-29).
Run:  /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/props_set2.py
Same conventions as props_set1.py (metres, FBX_SCALE_NONE; front = -Y in Unreal; floor pivot, or wall pivot for wall
props). Material slots (mapped by unreal_mcp/import_props.py): MetalGreen, Metal, Plastic, PlasticBlack, Rust, Wood,
Cardboard, Cable, Neon (emissive red), NeonFrame.
  Dumpster, TrashBags (cluster of three), WallPipes (4 m run, brackets, elbow, valve), NeonSign ('PHARMACY',
  vertical, wall-mounted), CableSag (overhead bundle, 6 m span, hangs from z=0), Pallet, CardboardPile, Puddle."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
exec(open(os.path.join(os.path.dirname(__file__), 'props_set1.py')).read().split('# ------------------------------------------------------------------------------------------------------------------')[0])
def dumpster():
    reset()
    bm = bmesh.new()   # tapered bin body
    pts = [(-0.95, -0.55, 0.12), (0.95, -0.55, 0.12), (0.95, 0.5, 0.12), (-0.95, 0.5, 0.12), (-1.0, -0.65, 1.15), (1.0, -0.65, 1.15), (1.0, 0.55, 1.15), (-1.0, 0.55, 1.15)]
    v = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj_from_bm(bm, 'Body', 'MetalGreen')
    md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.03
    box('Rim', 'MetalGreen', 2.06, 1.26, 0.06, (0, -0.05, 1.15), bevel=0.01)
    for sx in (-0.5, 0.5):                                    # two lids, one propped open
        lid = box('Lid', 'PlasticBlack', 0.98, 1.22, 0.05, (sx, -0.05, 1.2), bevel=0.02)
        if sx > 0: lid.location = (0, 0.55, 0.0); lid.rotation_euler = (math.radians(-70), 0, 0); lid.location = (0, 0.12, 0.62)
    for sx in (-0.75, 0.75):
        for sy in (-0.45, 0.4): cyl('Wheel', 'PlasticBlack', 0.07, 0.05, (sx, sy, 0.07), rot=Matrix.Rotation(math.radians(90), 3, 'Y'))
    box('Bar', 'Rust', 0.06, 0.06, 1.0, (-1.04, -0.05, 0.62)); box('Bar2', 'Rust', 0.06, 0.06, 1.0, (1.04, -0.05, 0.62))
    join_export('Dumpster')
def trash_bags():
    reset(); rnd = random.Random(4)
    for i, (x, y, s) in enumerate(((0, 0, 1.0), (0.45, 0.15, 0.85), (-0.35, 0.3, 0.75))):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.32 * s)
        for vv in bm.verts:
            n = vv.co.normalized(); vv.co += n * rnd.uniform(-0.035, 0.035) * s
            vv.co.z *= 0.8; vv.co.z = max(vv.co.z, -0.2 * s)
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((x, y, 0.2 * s)))
        obj_from_bm(bm, 'Bag%d' % i, 'PlasticBlack')
        cyl('Knot%d' % i, 'PlasticBlack', 0.05 * s, 0.12 * s, (x, y, 0.2 * s + 0.32 * s * 0.8 + 0.04), r2=0.015)
    join_export('TrashBags')
def wall_pipes():
    reset()   # back at y=0 (wall), pipes stand off the wall toward -Y in Unreal (Blender +Y)
    for k, (z, r, slot) in enumerate(((2.4, 0.07, 'Rust'), (2.2, 0.045, 'Metal'), (2.05, 0.03, 'Metal'))):
        cyl('Pipe%d' % k, slot, r, 4.0, (0, 0.14 + k * 0.02, z), rot=Matrix.Rotation(math.radians(90), 3, 'Y'))
        for x in (-1.6, 0.0, 1.6):
            box('Bracket', 'Metal', 0.04, 0.16 + k * 0.02, 0.03, (x, 0.08 + k * 0.01, z - r - 0.015))
    tube('Elbow', 'Rust', [Vector((1.95, 0.14, 2.4)), Vector((2.0, 0.14, 2.38)), Vector((2.0, 0.14, 0.2))], r=0.07)
    cyl('Valve', 'Rust', 0.12, 0.03, (2.0, 0.24, 1.2), rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    cyl('ValveStem', 'Metal', 0.02, 0.1, (2.0, 0.19, 1.2), rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    join_export('WallPipes')
def neon_sign():
    reset()   # vertical blade sign sticking out of the wall (+Y in Blender = away from the wall)
    box('Arm', 'NeonFrame', 0.05, 0.6, 0.05, (0, 0.3, 2.6)); box('Arm2', 'NeonFrame', 0.05, 0.6, 0.05, (0, 0.3, 0.9))
    box('Box', 'NeonFrame', 0.14, 0.5, 1.85, (0, 0.62, 1.75), bevel=0.01)
    for side in (-1, 1):
        for i, ch in enumerate('PHARMACY'):
            cu = bpy.data.curves.new('t', 'FONT'); cu.body = ch; cu.size = 0.2; cu.align_x = 'CENTER'
            cu.bevel_depth = 0.008; cu.fill_mode = 'NONE' if hasattr(cu, 'fill_mode') else cu.fill_mode
            o = bpy.data.objects.new('T', cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat('Neon'))
            o.location = (side * 0.075, 0.62, 2.55 - i * 0.215); o.rotation_euler = (math.radians(90), 0, math.radians(90 if side > 0 else -90))
            bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    join_export('NeonSign')
def cable_sag():
    reset()   # six-metre bundle along X, hanging from z=0 at both ends, sagging 0.9 m
    for k, (dy, sag) in enumerate(((0, 0.9), (0.06, 0.75), (-0.05, 1.05), (0.1, 0.6))):
        pts = [Vector((-3 + 6 * t, dy, -sag * 4 * t * (1 - t))) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        tube('Cable%d' % k, 'Cable', pts, r=0.012 if k else 0.02)
    box('ClampL', 'Metal', 0.08, 0.2, 0.08, (-3, 0.03, 0)); box('ClampR', 'Metal', 0.08, 0.2, 0.08, (3, 0.03, 0))
    join_export('CableSag')
def pallet():
    reset()
    for x in (-0.55, 0.0, 0.55): box('Block', 'Wood', 0.1, 1.0, 0.09, (x, 0, 0.045))
    for k in range(7): box('Board', 'Wood', 1.2, 0.1, 0.022, (0, -0.45 + k * 0.15, 0.1))
    for x in (-0.55, 0.0, 0.55): box('Stringer', 'Wood', 0.1, 1.0, 0.022, (x, 0, 0.0)) if False else None
    join_export('Pallet')
def cardboard_pile():
    reset(); rnd = random.Random(7)
    spec = [(0, 0, 0, 0.6, 0.45, 0.4, 5), (0.05, 0.02, 0.4, 0.5, 0.4, 0.32, -8), (0.62, -0.05, 0, 0.45, 0.4, 0.3, 14), (-0.55, 0.1, 0, 0.5, 0.5, 0.18, -20)]
    for i, (x, y, z, sx, sy, sz, rz) in enumerate(spec):
        b = box('Box%d' % i, 'Cardboard', sx, sy, sz, (0, 0, 0), bevel=0.01); b.location = (x, y, z + sz / 2); b.rotation_euler = (0, 0, math.radians(rz))
        box('Tape%d' % i, 'Plastic', sx * 0.98, 0.06, 0.004, (0, 0, 0)).location = (x, y, z + sz + 0.002)
    flat = box('Flat', 'Cardboard', 0.9, 0.6, 0.008, (0, 0, 0)); flat.location = (0.2, 0.55, 0.004); flat.rotation_euler = (0, 0, math.radians(30))
    join_export('CardboardPile')
def puddle():
    reset(); rnd = random.Random(11); bm = bmesh.new(); c = bm.verts.new((0, 0, 0.003)); ring = []
    for k in range(40):
        a = 2 * math.pi * k / 40; r = 0.9 + 0.35 * math.sin(a * 3 + 1) + 0.2 * math.sin(a * 5) + rnd.uniform(-0.05, 0.05)
        ring.append(bm.verts.new((r * math.cos(a) * 1.3, r * math.sin(a), 0.003)))
    for k in range(40): bm.faces.new((c, ring[k], ring[(k + 1) % 40]))
    obj_from_bm(bm, 'Water', 'Water')
    join_export('Puddle')
for fn in (dumpster, trash_bags, wall_pipes, neon_sign, cable_sag, pallet, cardboard_pile, puddle):
    try: fn()
    except Exception as e:
        import traceback; traceback.print_exc(); print('FAILED', fn.__name__, e)
print('done ->', OUT)
