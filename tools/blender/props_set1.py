"""HOLLOW KIN props, set 1 (own models, built by script in Blender; 2026-11-29).
Run:  /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/props_set1.py
Writes HollowKin/SourceArt/Props/SM_HK_<Name>.fbx (1 Blender metre = 100 Unreal cm; pivot at the floor centre, or at
the wall for wall props, front facing +Y in Unreal after import). Material slots are names that
unreal_mcp/import_props.py maps to project / pack materials:
  Wood, WoodDark, Brass, Marble, Metal, MetalGreen, Plastic, Fabric, Glass, Bulb (emissive), Tape, Ceiling, Cable.
Props: ReceptionDesk (curved, panelled, brass trim, marble top), PendantLamp (bell shade), WallSconce, TapeBarricade,
WallSafe, CeilingCollapse (hanging tile + cables), IVStand, PrivacyCurtain."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'HollowKin', 'SourceArt', 'Props'))
os.makedirs(OUT, exist_ok=True)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    return m
def obj_from_bm(bm, name, slot):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat(slot)); return o
def box(name, slot, sx, sy, sz, loc=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz)) + Vector(loc)
    o = obj_from_bm(bm, name, slot)
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    return o
def cyl(name, slot, r, h, loc=(0, 0, 0), seg=24, r2=None, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    if rot: bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    return obj_from_bm(bm, name, slot)
def lathe(name, slot, prof, seg=32, loc=(0, 0, 0)):
    """prof: [(radius, z)] bottom->top; open surface of revolution (solidified)"""
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for i in range(seg):
        A, B = rings[i], rings[(i + 1) % seg]
        for k in range(len(prof) - 1): bm.faces.new((A[k], B[k], B[k + 1], A[k + 1]))
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(loc))
    o = obj_from_bm(bm, name, slot); md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.006; return o
def tube(name, slot, pts, r=0.012, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat(slot))
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    return bpy.context.view_layer.objects.active
def arc_slab(name, slot, r0, r1, z0, z1, a0, a1, seg=40):
    bm = bmesh.new(); vs = []
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg; c, s = math.cos(a), math.sin(a)
        vs.append([bm.verts.new((r * c, r * s, z)) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))])
    for i in range(seg):
        A, B = vs[i], vs[i + 1]
        for k in range(4): bm.faces.new((A[k], B[k], B[(k + 1) % 4], A[(k + 1) % 4]))
    bm.faces.new(list(reversed(vs[0]))); bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(bm, name, slot)
def ensure_uvs(objs):
    """box-project UVs (1 UV per metre) on every mesh that has none yet"""
    for o in objs:
        if o.data.uv_layers: continue
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0)
        bpy.ops.object.mode_set(mode='OBJECT')
def join_export(name):
    objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        for md in list(o.modifiers):
            bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
    ensure_uvs(objs)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = 'SM_HK_' + name
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(35))          # Blender 4.1+: smooth curved parts, keep hard edges
    except Exception:
        try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        except Exception: pass
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'SM_HK_%s.fbx' % name), use_selection=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,   # Unreal converts the file's metres to cm
                             axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', add_leaf_bones=False, bake_space_transform=True)
    print('exported', name, len(o.data.vertices), 'verts')
# ------------------------------------------------------------------------------------------------------------------
def reception_desk():
    reset(); a0, a1 = math.radians(20), math.radians(160)      # curved front facing +Y, 140 degrees
    arc_slab('Body', 'Wood', 1.55, 1.95, 0.10, 1.02, a0, a1)
    arc_slab('Plinth', 'WoodDark', 1.53, 1.97, 0.0, 0.10, a0, a1)
    arc_slab('Top', 'Marble', 1.45, 2.06, 1.02, 1.07, a0 - 0.02, a1 + 0.02)
    arc_slab('Trim', 'Brass', 2.05, 2.075, 1.0, 1.08, a0 - 0.02, a1 + 0.02)
    arc_slab('TrimLow', 'Brass', 1.965, 1.985, 0.10, 0.12, a0, a1)
    n = 7
    for i in range(n):                                            # raised panels with dark recess frames
        a = a0 + (a1 - a0) * (i + 0.5) / n; w = (a1 - a0) / n * 0.38
        arc_slab('Panel%d' % i, 'WoodDark', 1.95, 1.965, 0.22, 0.90, a - w, a + w, seg=6)
        arc_slab('PanelIn%d' % i, 'Wood', 1.965, 1.975, 0.27, 0.85, a - w * 0.8, a + w * 0.8, seg=6)
    arc_slab('Shelf', 'WoodDark', 1.30, 1.56, 0.70, 0.74, a0 + 0.05, a1 - 0.05)
    for o in bpy.context.scene.objects:            # centre the desk on the origin, front toward +Y
        o.location.y -= 1.75
    box('Lamp_Base', 'Brass', 0.12, 0.12, 0.03, (0.6, 0.15, 1.085)); cyl('Lamp_Pole', 'Brass', 0.012, 0.38, (0.6, 0.15, 1.27))
    lathe('Lamp_Shade', 'Glass', [(0.16, 1.40), (0.13, 1.47), (0.05, 1.50)], loc=(0.6, 0.15, 0)); cyl('Lamp_Bulb', 'Bulb', 0.035, 0.07, (0.6, 0.15, 1.43))
    box('Ledger', 'Fabric', 0.32, 0.24, 0.03, (-0.4, 0.05, 1.085)); box('Bell', 'Brass', 0.07, 0.07, 0.04, (-0.05, 0.12, 1.09))
    join_export('ReceptionDesk')
def pendant_lamp():
    reset()
    cyl('Canopy', 'Metal', 0.07, 0.04, (0, 0, -0.02)); cyl('Cord', 'Cable', 0.006, 1.0, (0, 0, -0.52))
    lathe('Shade', 'Glass', [(0.26, -1.34), (0.24, -1.24), (0.16, -1.12), (0.07, -1.06), (0.04, -1.03)])
    lathe('ShadeRim', 'Brass', [(0.265, -1.345), (0.265, -1.33)])
    cyl('Socket', 'Brass', 0.04, 0.08, (0, 0, -1.07)); cyl('Bulb', 'Bulb', 0.05, 0.11, (0, 0, -1.16), r2=0.03)
    join_export('PendantLamp')
def wall_sconce():
    reset()
    box('Plate', 'Brass', 0.12, 0.025, 0.2, (0, 0.0125, 0), bevel=0.006)
    tube('Arm', 'Brass', [Vector((0, 0.02, -0.02)), Vector((0, 0.14, 0.02)), Vector((0, 0.2, 0.12))], r=0.01)
    lathe('Shade', 'Glass', [(0.11, 0.10), (0.09, 0.20), (0.05, 0.27)], loc=(0, 0.2, 0)); cyl('Bulb', 'Bulb', 0.03, 0.08, (0, 0.2, 0.17))
    join_export('WallSconce')
def tape_barricade():
    reset()
    for i, (z0, z1) in enumerate(((0.55, 1.45), (1.45, 0.6), (1.05, 1.15))):
        bm = bmesh.new(); seg = 16; prev = None
        for k in range(seg + 1):
            t = k / seg; x = -1.0 + 2 * t; z = z0 + (z1 - z0) * t - 0.08 * math.sin(math.pi * t); y = 0.02 * i
            a, b = bm.verts.new((x, y, z - 0.04)), bm.verts.new((x, y, z + 0.04))
            if prev:
                f = bm.faces.new((prev[0], a, b, prev[1])); uvl = bm.loops.layers.uv.verify()
                u0, u1 = (k - 1) / seg * 2.5, k / seg * 2.5
                for lp, uv in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))): lp[uvl].uv = uv
            prev = (a, b)
        o = obj_from_bm(bm, 'Tape%d' % i, 'Tape'); md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.002
    box('PostL', 'Metal', 0.05, 0.05, 1.6, (-1.02, 0, 0.8)); box('PostR', 'Metal', 0.05, 0.05, 1.6, (1.02, 0, 0.8))
    join_export('TapeBarricade')
def wall_safe():
    reset()
    box('Body', 'MetalGreen', 0.8, 0.7, 0.85, (0, 0.35, 0.425), bevel=0.02)
    box('Door', 'MetalGreen', 0.62, 0.04, 0.66, (0, 0.715, 0.43), bevel=0.01)
    for (x, z, sx, sz) in ((0, 0.74, 0.56, 0.008), (0, 0.12, 0.56, 0.008), (-0.28, 0.43, 0.008, 0.62), (0.28, 0.43, 0.008, 0.62)):
        box('Line', 'Brass', sx, 0.006, sz, (x, 0.738, z))
    cyl('Dial', 'Metal', 0.06, 0.03, (0.12, 0.75, 0.5), rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    cyl('Hub', 'Brass', 0.02, 0.06, (-0.15, 0.75, 0.42), rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    box('Handle', 'Metal', 0.18, 0.03, 0.025, (-0.06, 0.78, 0.42), bevel=0.008)
    box('Badge', 'Brass', 0.08, 0.008, 0.05, (0, 0.74, 0.68))
    join_export('WallSafe')
def ceiling_collapse():
    reset()   # pivot at the ceiling plane; everything hangs below z=0
    t = box('Tile', 'Ceiling', 0.6, 0.6, 0.02, (0, 0, 0))
    t.rotation_euler = (math.radians(38), math.radians(8), 0); t.location = (0.1, 0.0, -0.32)
    box('Frame1', 'Metal', 1.2, 0.025, 0.04, (0, -0.3, -0.02)); box('Frame2', 'Metal', 0.025, 1.2, 0.04, (0.3, 0, -0.02))
    box('Bent', 'Metal', 0.025, 0.55, 0.04, (-0.3, 0.1, -0.2)).rotation_euler = (math.radians(-35), 0, 0)
    for i, (x, y, d) in enumerate(((-0.1, 0.05, 1.1), (0.15, -0.1, 0.8), (0.0, 0.2, 1.4))):
        tube('Cable%d' % i, 'Cable', [Vector((x, y, 0)), Vector((x + 0.08, y + 0.05, -d * 0.5)), Vector((x - 0.05, y + 0.1, -d))], r=0.008)
    join_export('CeilingCollapse')
def iv_stand():
    reset()
    cyl('Pole', 'Metal', 0.014, 1.9, (0, 0, 0.97))
    for k in range(5):
        a = k * 2 * math.pi / 5; e = Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.08))
        tube('Leg%d' % k, 'Metal', [Vector((0, 0, 0.12)), e * 0.55 + Vector((0, 0, 0.0)), e], r=0.012)
        cyl('Wheel%d' % k, 'Plastic', 0.035, 0.03, (e.x, e.y, 0.035), rot=Matrix.Rotation(math.radians(90), 3, 'X'))
    for k in range(2):
        a = k * math.pi; tube('Hook%d' % k, 'Metal', [Vector((0, 0, 1.88)), Vector((math.cos(a) * 0.1, math.sin(a) * 0.1, 1.92)), Vector((math.cos(a) * 0.14, math.sin(a) * 0.14, 1.86))], r=0.006)
    b = box('Bag', 'Glass', 0.14, 0.04, 0.22, (0.14, 0, 1.68), bevel=0.02)
    tube('Line', 'Plastic', [Vector((0.14, 0, 1.56)), Vector((0.2, 0.05, 1.1)), Vector((0.12, 0.1, 0.7))], r=0.003)
    join_export('IVStand')
def privacy_curtain():
    reset()
    cyl('Rail', 'Metal', 0.012, 2.6, (0, 0, 2.35), rot=Matrix.Rotation(math.radians(90), 3, 'Y'))
    bm = bmesh.new(); nx, nz = 60, 12; W, Hh = 2.3, 1.95; grid = []
    for i in range(nx + 1):
        x = -W / 2 + W * i / nx; col_ = []
        for j in range(nz + 1):
            z = 2.3 - Hh * j / nz; fold = 0.05 * math.sin(i * 0.9) * (0.6 + 0.4 * j / nz)
            col_.append(bm.verts.new((x, fold, z)))
        grid.append(col_)
    for i in range(nx):
        for j in range(nz): bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    o = obj_from_bm(bm, 'Cloth', 'Fabric'); md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = 0.004
    for k in range(12): cyl('Ring%d' % k, 'Metal', 0.018, 0.01, (-1.15 + k * 0.21, 0, 2.33))
    join_export('PrivacyCurtain')
for fn in (reception_desk, pendant_lamp, wall_sconce, tape_barricade, wall_safe, ceiling_collapse, iv_stand, privacy_curtain):
    try: fn()
    except Exception as e:
        import traceback; traceback.print_exc(); print('FAILED', fn.__name__, e)
print('done ->', OUT)
