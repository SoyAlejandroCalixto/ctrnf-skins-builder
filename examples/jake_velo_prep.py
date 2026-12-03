"""Jake (sculpt: one 341k-vertex mesh, no skeleton, arms sculpted in relief on the belly, fused
into it): drop the toon outline shell, reduce, press the relief arms back into the body (onto an
ellipse fitted to its cross-section at each height), add tube arms with round fists straight out
from the shoulders, and rig it with weights by zone (the egg body one rigid bone, legs and arms by
position). Measurements (PATH, HAND, joints) are this model's: faces -Y, Z up, 0.375 tall.
Usage: blender -b --factory-startup --python jake_velo_prep.py -- in.fbx texture.png out.glb verts"""
import bpy, bmesh, sys, math
from mathutils import Matrix, Vector, kdtree

a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[0])
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
o = next(m for m in meshes if m.name == 'PM3D_Cylinder3D4')
for m in meshes:
    if m is not o:
        bpy.data.objects.remove(m)          # Cylinder3D5: the black outline shell around it
for img in bpy.data.images:
    img.filepath = a[1]
    img.reload()
o.animation_data_clear()                    # the FBX keys its transform: it would come back
o.data.transform(o.matrix_world)
o.parent = None
o.matrix_world = Matrix.Identity(4)
for x in [x for x in bpy.data.objects if x.type not in ('MESH', 'ARMATURE')]:
    bpy.data.objects.remove(x)
bpy.context.view_layer.objects.active = o
o.select_set(True)
mod = o.modifiers.new('reduce', 'DECIMATE')
mod.ratio = float(a[3]) / len(o.data.vertices)
bpy.ops.object.modifier_apply(modifier=mod.name)

# --- relief arms: a strip around their path, seen from the side (y, z), on each flank
PATH = [(-0.094, -0.033), (-0.085, -0.04), (-0.02, -0.11), (0.02, -0.035)]   # shoulder, elbow, hand end
R = 0.015
HAND = [(-0.035, -0.118), (0.005, -0.115), (0.008, -0.06)]   # hand and fingers, a bit wider


def strip_dist(y, z):
    return min(path_dist(PATH, y, z), path_dist(HAND, y, z) - 0.004)


def path_dist(path, y, z):
    best = 9
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        dy, dz = y1 - y0, z1 - z0
        t = max(0, min(1, ((y - y0) * dy + (z - z0) * dz) / (dy * dy + dz * dz)))
        best = min(best, math.hypot(y - (y0 + t * dy), z - (z0 + t * dz)))
    return best


bm = bmesh.new()
bm.from_mesh(o.data)
uv = bm.loops.layers.uv.active
ring = [v for v in bm.verts if abs(v.co.x) > 0.06 and R <= strip_dist(v.co.y, v.co.z) < R + 0.008]
ring_uv = [v.link_loops[0][uv].uv.copy() if v.link_loops else None for v in ring]
ring_co = [v.co.copy() for v in ring]
kd = kdtree.KDTree(len(ring))
for i, v in enumerate(ring):
    kd.insert(ring_co[i], i)
kd.balance()
# put the relief back onto the body: at each height the body's cross-section is fitted with an
# ellipse (A x^2 + B y^2 + C y = 1, from the skin away from the arms and the tail), and each strip
# vertex moves along its direction from the axis onto it (fully inside the strip, blending out at
# its edge). The arm's free-standing stretches land on the skin under them: faces folded over to
# face inwards (unseen, back faces are culled) are deleted, so they do not spoil the normals.
skin = [v.co.copy() for v in bm.verts if v.co.y < 0.095 and -0.15 < v.co.z < 0.0
        and not (abs(v.co.x) > 0.03 and strip_dist(v.co.y, v.co.z) < R + 0.015)]
FITS = {}
for k in range(-38, 1):
    z = k * 0.004
    pts = [p for p in skin if abs(p.z - z) < 0.004]
    # least squares for (A, B, C): normal equations, 3x3
    M = [[0.0] * 3 for _ in range(3)]
    rhs = [0.0] * 3
    for p in pts:
        row = (p.x * p.x, p.y * p.y, p.y)
        for i in range(3):
            rhs[i] += row[i]
            for j in range(3):
                M[i][j] += row[i] * row[j]
    FITS[k] = Matrix(M).inverted() @ Vector(rhs)


def body_r(t, z):
    k = z / 0.004
    k0 = max(-38, min(-1, math.floor(k)))
    f = max(0.0, min(1.0, k - k0))
    A, B, C = FITS[k0].lerp(FITS[k0 + 1], f)
    c, s = math.cos(t), math.sin(t)
    q = A * c * c + B * s * s
    return (-C * s + math.sqrt(C * C * s * s + 4 * q)) / (2 * q)


EDGE = 0.008                                 # past the strip: only bumps pressed back in
cut = [v for v in bm.verts if abs(v.co.x) > 0.03 and strip_dist(v.co.y, v.co.z) < R + EDGE]
for v in cut:
    t = math.atan2(v.co.y, abs(v.co.x))
    r0, rb = math.hypot(v.co.x, v.co.y), body_r(t, v.co.z)
    d = strip_dist(v.co.y, v.co.z)
    r = rb if d < R else r0 - max(0.0, r0 - rb) * (R + EDGE - d) / EDGE
    v.co.x, v.co.y = math.copysign(r * math.cos(t), v.co.x), r * math.sin(t)
for _ in range(6):                           # even out what the projection left uneven
    bmesh.ops.smooth_vert(bm, verts=cut, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
for v in cut:
    if strip_dist(v.co.y, v.co.z) < R:
        t = math.atan2(v.co.y, abs(v.co.x))
        r = body_r(t, v.co.z)
        v.co.x, v.co.y = math.copysign(r * math.cos(t), v.co.x), r * math.sin(t)
region = {f for v in cut for f in v.link_faces}
bad = []
for f in region:
    f.normal_update()
    c = f.calc_center_median()
    radial = Vector((c.x, c.y, 0)).normalized()
    if f.calc_area() < 1e-9 or f.normal.dot(radial) < 0.2:
        bad.append(f)
bmesh.ops.delete(bm, geom=bad, context='FACES_ONLY')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
print('FOLDED FACES DELETED', len(bad))
print('ARM RELIEF', len(cut))

# --- tube arms and fists, straight out from the shoulders (the fit stretches them anyway)
skin_uv = ring_uv[kd.find(Vector((0.09, -0.03, -0.07)))[1]]
J = {}
for s, sg in (('L', 1), ('R', -1)):
    sh = Vector((sg * 0.088, -0.07, -0.05))
    J['shoulder_' + s] = sh
    J['elbow_' + s] = sh + Vector((sg * 0.045, 0, 0))
    J['wrist_' + s] = sh + Vector((sg * 0.09, 0, 0))
    J['handtip_' + s] = sh + Vector((sg * 0.118, 0, 0))
    J['handtip2_' + s] = sh + Vector((sg * 0.128, 0, 0))
J.update({'pelvis': Vector((0, -0.005, -0.165)), 'top': Vector((0, 0, 0.1))})
for s, sg, xc in (('L', 1, 0.062), ('R', -1, -0.064)):
    J['hip_' + s] = Vector((xc, -0.01, -0.16))     # inside the egg: the leg bends hidden
    J['knee_' + s] = Vector((xc, -0.01, -0.222))
    J['ankle_' + s] = Vector((xc, -0.011, -0.26))
    J['toe_' + s] = Vector((xc, -0.03, -0.27))
    J['toe2_' + s] = J['toe_' + s] + Vector((0, -0.01, 0))

N, RAD = 12, 0.0075
arm_verts = {}
for s, sg in (('L', 1), ('R', -1)):
    a0 = J['shoulder_' + s] - Vector((sg * 0.012, 0, 0))   # starts inside the body
    a1 = J['wrist_' + s]
    rings = []
    steps = 14
    for k in range(steps + 1):
        c = a0.lerp(a1, k / steps)
        rings.append([bm.verts.new(c + Vector((0, RAD * math.cos(2 * math.pi * j / N), RAD * math.sin(2 * math.pi * j / N))))
                      for j in range(N)])
    faces = []
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(N):
            faces.append(bm.faces.new((r0[j], r1[j], r1[(j + 1) % N], r0[(j + 1) % N]) if sg > 0 else
                                      (r0[j], r0[(j + 1) % N], r1[(j + 1) % N], r1[j])))
    cap = bm.faces.new(rings[0][::-1] if sg > 0 else rings[0])
    faces.append(cap)
    # fist: an ellipsoid over the wrist end
    c = J['wrist_' + s] + Vector((sg * 0.013, 0, 0))
    fist = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)['verts']
    for v in fist:
        v.co = c + Vector((v.co.x * 0.016, v.co.y * 0.013, v.co.z * 0.014))
    ffaces = {f for v in fist for f in v.link_faces}
    for f in faces + list(ffaces):
        f.smooth = True
        f.material_index = 0
        for loop in f.loops:
            loop[uv].uv = skin_uv
    arm_verts[s] = ({v for r in rings for v in r}, set(fist))
bmesh.ops.recalc_face_normals(bm, faces=list({f for s in arm_verts for v in arm_verts[s][1] for f in v.link_faces}))
bm.to_mesh(o.data)
o.data.update()

# --- rig
BONES = [('body', 'pelvis', 'top', None)]
for s in 'LR':
    BONES += [('upperarm_' + s, 'shoulder_' + s, 'elbow_' + s, 'body'),
              ('forearm_' + s, 'elbow_' + s, 'wrist_' + s, 'upperarm_' + s),
              ('hand_' + s, 'wrist_' + s, 'handtip_' + s, 'forearm_' + s),
              ('thigh_' + s, 'hip_' + s, 'knee_' + s, 'body'),
              ('calf_' + s, 'knee_' + s, 'ankle_' + s, 'thigh_' + s),
              ('foot_' + s, 'ankle_' + s, 'toe_' + s, 'calf_' + s),
              ('handtip_' + s, 'handtip_' + s, 'handtip2_' + s, 'hand_' + s),   # ends, for "align"
              ('toe_' + s, 'toe_' + s, 'toe2_' + s, 'foot_' + s)]
arm_data = bpy.data.armatures.new('jake_rig')
arm = bpy.data.objects.new('jake_rig', arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for name, h, t, p in BONES:
    b = arm_data.edit_bones.new(name)
    b.head, b.tail = J[h], J[t]
    if p:
        b.parent = arm_data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')


def ramp(x, lo, hi):
    return max(0.0, min(1.0, (x - lo) / (hi - lo)))


groups = {n: o.vertex_groups.new(name=n) for n, *_ in BONES}
# arm and fist vertices are the last ones added; find them again by position
for v in o.data.vertices:
    p = v.co
    s = 'L' if p.x > 0 else 'R'
    sg = 1 if s == 'L' else -1
    sh, el, wr = J['shoulder_' + s], J['elbow_' + s], J['wrist_' + s]
    on_arm = abs(p.y - sh.y) < RAD * 1.05 and abs(p.z - sh.z) < RAD * 1.05 and sg * p.x >= sg * sh.x - 0.0125
    on_fist = (Vector(((p.x - (wr.x + sg * 0.013)) / 0.016, (p.y - wr.y) / 0.013, (p.z - wr.z) / 0.014)).length < 1.01)
    if on_fist and sg * p.x > sg * wr.x - 0.004:
        w = {'hand_' + s: 1.0}
    elif on_arm and sg * p.x > sg * sh.x - 0.0125 and sg * p.x < sg * wr.x + 0.004:
        t = ramp(sg * (p.x - el.x), -0.02, 0.02)
        u = ramp(sg * (p.x - wr.x), -0.006, 0.0)
        w = {'upperarm_' + s: 1 - t, 'forearm_' + s: t * (1 - u), 'hand_' + s: t * u}
    elif p.z < -0.17 and abs(p.x) > 0.042:
        b = ramp(-0.17 - p.z, 0.004, 0.014)   # body to leg where the leg leaves the egg
        k = ramp(-p.z, 0.216, 0.228)
        f = ramp(-p.z, 0.254, 0.262)
        w = {'body': 1 - b, 'thigh_' + s: b * (1 - k), 'calf_' + s: b * k * (1 - f), 'foot_' + s: b * k * f}
    else:
        w = {'body': 1.0}
    for n, x in w.items():
        if x > 0:
            groups[n].add([v.index], x, 'REPLACE')
o.parent = arm
o.matrix_parent_inverse = Matrix.Identity(4)   # the FBX import leaves one
m = o.modifiers.new('arm', 'ARMATURE')
m.object = arm
print('VERTS', len(o.data.vertices))
bpy.ops.export_scene.gltf(filepath=a[2], export_format='GLB', export_animations=False)
print('PREP_DONE', a[2])
