"""St. Brigid's west staircase (own model; 2026-11-29): a wooden dogleg stair that fills the clinic's StairW core.
Run:  /Applications/Blender.app/Contents/MacOS/Blender -b -P tools/blender/clinic_stair.py
Writes HollowKin/SourceArt/Props/SM_HK_ClinicStair.fbx. Pivot = the core's door-side west corner (Unreal x 850,
y -225, floor z 0); everything is modelled in Unreal-local centimetres (x 0..325 east, y 0..-700 away from the door,
z up) and converted to Blender metres with Y flipped, so it imports the right way round.
  Flight A (west, x 0..155): 10 steps up from the door end (y -80) to the half landing (y -480), z 0 -> 235.
  Half landing: y -480..-700, full width, z 235.
  Flight B (east, x 170..325): 10 steps from the half landing back toward the door, z 235 -> 470 (F1).
  F1 landing: y -80..0, full width, z 470, with a balustrade along its edge over flight A.
Details: nosed oak treads, painted risers, red carpet runner, closed stringers, turned balusters, a continuous
handrail, square newel posts with caps, panelled soffit under flight B. Material slots: Wood, WoodDark, Paint,
Fabric (runner), Brass (stair rods)."""
import bpy, bmesh, math, os
from mathutils import Vector
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'HollowKin', 'SourceArt', 'Props'))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
U = lambda x, y, z: Vector((x / 100.0, -y / 100.0, z / 100.0))      # Unreal-local cm -> Blender m (Y flipped)
MATS = {}
def mat(n):
    if n not in MATS: MATS[n] = bpy.data.materials.new(n)
    return MATS[n]
def add_obj(bm, slot):
    me = bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat(slot)); return o
def box(slot, x0, x1, y0, y1, z0, z1):
    """axis-aligned box in Unreal-local cm"""
    bm = bmesh.new(); xs, ys, zs = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    v = [bm.verts.new(U(xs[i & 1], ys[(i >> 1) & 1], zs[(i >> 2) & 1])) for i in range(8)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add_obj(bm, slot)
def poly_prism(slot, pts_yz, x0, x1):
    """extrude a polygon given in (y, z) along x from x0 to x1 (stringers, soffits)"""
    bm = bmesh.new(); a = [bm.verts.new(U(x0, y, z)) for y, z in pts_yz]; b = [bm.verts.new(U(x1, y, z)) for y, z in pts_yz]
    bm.faces.new(a); bm.faces.new(list(reversed(b)))
    n = len(pts_yz)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add_obj(bm, slot)
def baluster(x, y, zb, h):
    """turned baluster: lathe profile scaled to height h"""
    prof = [(0.0, 0.0), (2.6, 0.0), (2.6, 6), (1.6, 8), (2.2, 14), (1.3, 22), (1.3, 0.55), (2.0, 0.62), (1.2, 0.70), (1.2, 0.92), (2.4, 0.95), (2.4, 1.0)]
    pts = []
    for r, z in prof: pts.append((r, z if z > 1.5 else z * h))
    bm = bmesh.new(); seg = 10; rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; rings.append([bm.verts.new(U(x + r * math.cos(a), y + r * math.sin(a), zb + z)) for r, z in pts])
    for i in range(seg):
        A, B = rings[i], rings[(i + 1) % seg]
        for k in range(len(pts) - 1): bm.faces.new((A[k], B[k], B[k + 1], A[k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add_obj(bm, 'WoodDark')
def rail(x, y0, z0, y1, z1, w=7, h=6):
    """handrail segment from (y0,z0) to (y1,z1) along x (rounded top via bevel later)"""
    d = Vector((0, y1 - y0, z1 - z0)); L = d.length; n = Vector((0, -d.z, d.y)).normalized() if L else Vector((0, 0, 1))
    bm = bmesh.new(); c = []
    for s in (0, 1):
        yy, zz = (y0, z0) if s == 0 else (y1, z1)
        for dx, dn in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)):
            c.append(bm.verts.new(U(x + dx, yy + n.y * dn, zz + n.z * dn)))
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([c[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = add_obj(bm, 'Wood')
    md = o.modifiers.new('b', 'BEVEL'); md.width = 0.012; md.segments = 3; return o
def newel(x, y, zb, h):
    box('WoodDark', x - 6, x + 6, y - 6, y + 6, zb, zb + h)
    box('WoodDark', x - 7.5, x + 7.5, y - 7.5, y + 7.5, zb + h, zb + h + 4)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.05)
    bmesh.ops.translate(bm, verts=bm.verts, vec=U(x, y, zb + h + 8.5)); add_obj(bm, 'WoodDark')
RISE, RUN, N = 23.5, 40.0, 10
A_X0, A_X1, B_X0, B_X1 = 0.0, 155.0, 170.0, 325.0
Y_DOOR, Y_LAND = -80.0, -480.0
def flight(x0, x1, y_start, direction, z_start):
    """direction -1: rising toward -y (flight A); +1: rising toward +y (flight B). Returns nosing line points."""
    nose = []
    for i in range(N):
        zt = z_start + RISE * (i + 1)
        ya = y_start + direction * RUN * i; yb = ya + direction * RUN
        lo, hi = sorted((ya, yb))
        box('Paint', x0, x1, ya, ya + direction * 2, zt - RISE, zt - 3)                      # riser
        tn0, tn1 = (lo - (3 if direction < 0 else 0), hi + (3 if direction > 0 else 0))     # nosing overhang toward the climber
        box('Wood', x0 - 1, x1 + 1, tn0 if direction > 0 else ya + 3 * direction * -1 - 3, tn1 if direction < 0 else ya, zt - 3, zt) if False else None
        box('Wood', x0 - 1, x1 + 1, min(ya - 3 * direction, yb), max(ya - 3 * direction, yb), zt - 3.5, zt)   # tread with 3 cm nosing
        cx = (x0 + x1) / 2
        box('Fabric', cx - 45, cx + 45, min(ya, yb), max(ya, yb), zt, zt + 0.8)                  # runner on the tread
        box('Fabric', cx - 45, cx + 45, ya - 0.8 * direction, ya, zt - RISE + 0.5, zt - 3.5)     # runner down the riser
        box('Brass', cx - 48, cx + 48, ya - 2.5 * direction, ya - 1.5 * direction, zt - 3.5 - 1.2, zt - 3.5)  # stair rod
        nose.append((ya, zt))
    return nose
# ---- flight A (solid underneath: it starts on the ground floor) ----
noseA = flight(A_X0, A_X1, Y_DOOR, -1, 0.0)
for i in range(N):
    ya = Y_DOOR - RUN * i
    box('Paint', A_X0, A_X1, ya - RUN, ya, 0, RISE * (i + 1) - 3.5)                               # solid fill under each tread
# ---- half landing ----
box('Wood', A_X0, B_X1, -700, Y_LAND, 235 - 4, 235)
box('Paint', A_X0, B_X1, -700, Y_LAND, 0, 235 - 4)                                              # solid under the landing
cx = 162.5; box('Fabric', cx - 120, cx + 120, -650, Y_LAND - 30, 235, 235.8)                     # landing rug
# ---- flight B (open underneath with a panelled soffit) ----
noseB = flight(B_X0, B_X1, Y_LAND, +1, 235.0)
poly_prism('WoodDark', [(Y_LAND, 235 - 4), (Y_DOOR, 470 - 4), (Y_DOOR, 470 - 40), (Y_LAND + 40, 235 - 40), (Y_LAND, 235 - 40)], B_X0, B_X1)
for k in range(1, 6):                                                                           # soffit panels
    t = k / 6.0; y = Y_LAND + (Y_DOOR - Y_LAND) * t; z = 235 - 40 + (470 - 235) * t
    box('Wood', B_X0 + 10, B_X1 - 10, y - 1.5, y + 1.5, z - 3, z - 1)
# ---- F1 landing ----
box('Wood', A_X0, B_X1, Y_DOOR, 0, 470 - 20, 470)
box('Fabric', B_X0 + 20, B_X1 - 20, Y_DOOR + 5, -5, 470, 470.8)
box('WoodDark', A_X0, A_X1 + 5, Y_DOOR - 6, Y_DOOR, 470 - 30, 470)                                  # landing edge beam over flight A
# ---- closed stringers on the inner (well) side ----
def stringer(x0, x1, noses, direction, z_foot):
    pts = [(noses[0][0] + RUN * direction * 0.0, z_foot)]
    top = [(y, z + 18) for y, z in noses]; bot = [(y, max(z - 32, z_foot)) for y, z in noses]   # never below the floor (furnish snaps the lowest point to it)
    poly = [(noses[0][0], z_foot), (noses[0][0], noses[0][1] + 18)] + top[1:] + [(noses[-1][0] + direction * RUN, noses[-1][1] + 18), (noses[-1][0] + direction * RUN, noses[-1][1] - 32)] + list(reversed(bot))
    poly_prism('WoodDark', poly, x0, x1)
stringer(A_X1, A_X1 + 6, noseA, -1, 0.0)
stringer(B_X0 - 6, B_X0, noseB, +1, 235.0 - 32)
# ---- balustrades: balusters, handrails, newels ----
HR = 90.0
def balustrade(x, noses, direction):
    for (y, z) in noses:
        for f in (0.25, 0.75):
            yy = y + direction * RUN * f; zz = z + 1
            baluster(x, yy, zz, HR - 4)
    y0, z0 = noses[0]; y1, z1 = noses[-1]
    rail(x, y0, z0 + HR, y1 + direction * RUN, z1 + HR + RISE * 0.0)
balustrade(A_X1 + 3, noseA, -1)
balustrade(B_X0 - 3, noseB, +1)
newel(A_X1 + 3, Y_DOOR + 4, 0, 112)                    # foot of flight A (ground floor, by the door)
newel(A_X1 + 3, Y_LAND - 4, 235, 105)                  # half landing, top of A
newel(B_X0 - 3, Y_LAND - 4, 235, 105)                  # half landing, foot of B
newel(B_X0 - 3, Y_DOOR - 4, 470, 100)                  # F1, top of B
rail(162.5, Y_LAND - 4, 235 + 98, Y_LAND - 4, 235 + 98) if False else None
box('Wood', A_X1 + 3 - 3.5, B_X0 - 3 + 3.5, Y_LAND - 7.5, Y_LAND - 0.5, 235 + 92, 235 + 98)      # rail across the well at the landing
# F1 balustrade along the landing edge over flight A
for k in range(12):
    x = A_X0 + 8 + k * 12.5; baluster(x, Y_DOOR - 3, 470, HR - 4)
box('Wood', A_X0, A_X1 + 9, Y_DOOR - 6.5, Y_DOOR + 0.5, 470 + HR - 4, 470 + HR + 2)
box('WoodDark', A_X0, A_X1 + 9, Y_DOOR - 6, Y_DOOR, 470, 470 + 4)
# ---- export ----
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in objs:
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
def _uv(objs):
    """box-project UVs (1 UV per metre) on every mesh that has none yet"""
    for o in objs:
        if o.data.uv_layers: continue
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0)
        bpy.ops.object.mode_set(mode='OBJECT')
_uv(objs)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
o = bpy.context.view_layer.objects.active; o.name = 'SM_HK_ClinicStair'
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'SM_HK_ClinicStair.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,   # Unreal converts the file's metres to cm
                         axis_forward='-Y', axis_up='Z', mesh_smooth_type='FACE', add_leaf_bones=False, bake_space_transform=True)
print('exported ClinicStair', len(o.data.vertices), 'verts', [m.name for m in o.data.materials])
