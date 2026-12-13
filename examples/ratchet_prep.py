"""Prepares a dense subdivided FBX (Ratchet2.fbx) for blender_fit, as ratchet_prep.glb:

- un-subdivided (Decimate UNSUBDIV): collapsing 160 000 vertices to a driver's limit opens holes;
- faces wound against their own corner normals turned round;
- opaque colour images (copies in <tex dir>) and an opaque eye material: the eye ball was a
  see-through lens over an iris disc, and the game draws everything opaque;
- eyes on a bone of their own, "Eyes" (fit.json "lod_keep"), every eye face facing away from its
  ball, the iris disc 3 % above the ball's surface and subdivided past 50 triangles (reduced
  levels of detail only take colour from UV islands that big);
- the torso's small open loops filled (the shirt was open under harness straps);
- the right hand's bones (Bone.045...) named like the left ones (Hand_Right, MiddleFinger_Right_1...)
  for curl.py's {S}.

    blender -b --factory-startup --python ratchet_prep.py -- <Ratchet2.fbx> <tex dir> <ratchet_prep.glb> 3
    blender -b --factory-startup --python tools/blender/curl.py -- ratchet_prep.glb ratchet_curled.glb 30 \
        "Forefinger_{S}_2" "MiddleFinger_{S}_2" "Annular_{S}_2" "LittleFinger_{S}_2" "--thumb=Thumb_{S}_2:40"

then blender_fit with ratchet_on_pinstripe.json (its "model" is ratchet_curled.glb).
"""
import sys

import bpy

fbx, tex, out, iterations = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'):
        bpy.data.objects.remove(o)
for o in bpy.data.objects:
    o.animation_data_clear()
    if o.type != 'MESH':
        continue
    print('before', o.name, len(o.data.vertices))
    # Faces wound against their own (authored) corner normals: the source draws both sides,
    # the game only the front one, so these showed as holes (the chest).
    import bmesh
    me = o.data
    cn = me.corner_normals
    flip = {p.index for p in me.polygons
            if sum((cn[i].vector for i in p.loop_indices), p.normal * 0).dot(p.normal) < 0}
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in flip])
    bm.to_mesh(me)
    bm.free()
    print('faces turned to their normals', len(flip))
    bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new('unsub', 'DECIMATE')
    mod.decimate_type, mod.iterations = 'UNSUBDIV', int(iterations)
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    print('after', o.name, len(o.data.vertices))
# The cornea: faces whose colour image is transparent there (the game draws opaque, so it
# would cover the iris behind it).
import bmesh  # noqa: E402
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    alpha = {}
    for i, m in enumerate(o.data.materials):
        img = next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image
                    and n.image.filepath.endswith('_c.png')), None)
        if img:
            alpha[i] = (img.size[0], img.size[1], img.pixels[3::4])
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    gone = []
    for f in bm.faces:
        if f.material_index not in alpha:
            continue
        w, h, a = alpha[f.material_index]
        c = sum((l[uv].uv for l in f.loops), f.loops[0][uv].uv * 0) / len(f.loops)
        x, y = int(c.x % 1 * w) % w, int(c.y % 1 * h) % h
        if a[y * w + x] < 0.5:
            gone.append(f)
    print('transparent faces', len(gone))
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()
for img in bpy.data.images:
    name = bpy.path.basename(img.filepath)
    if name.endswith('_c.png'):
        img.filepath = f'{tex}/{name}'
        img.reload()
# The eye lens draws see-through (material alpha, alpha from the image): one opaque image only.
for m in bpy.data.materials:
    nt = m.node_tree
    if not nt or not any(n.type == 'TEX_IMAGE' and n.image and 'Eye_c' in n.image.name for n in nt.nodes):
        continue
    img = bpy.data.images.load(f'{tex}/Eye_c.png', check_existing=True)
    nt.nodes.clear()
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    out_node = nt.nodes.new('ShaderNodeOutputMaterial')
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img
    nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(bsdf.outputs['BSDF'], out_node.inputs['Surface'])
    m.blend_method = 'OPAQUE'
    print('opaque eye', m.name)
# The eyes (a white ball and an iris disc a hair above it) go to a bone of their own, "Eyes"
# (a child of Head), so fit.json's "lod_keep" can spare just them: collapsed, the disc sinks
# into the ball and the eye shows white.
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
head = arm.data.edit_bones['Head']
eb = arm.data.edit_bones.new('Eyes')
eb.head, eb.tail, eb.parent = head.head, head.tail, head
bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    eye = {i for i, m in enumerate(o.data.materials)
           if any(n.type == 'TEX_IMAGE' and n.image and 'Eye_c' in n.image.name for n in m.node_tree.nodes)}
    verts = {v for p in o.data.polygons if p.material_index in eye for v in p.vertices}
    for g in o.vertex_groups:
        g.remove(list(verts))
    o.vertex_groups.new(name='Eyes').add(list(verts), 1.0, 'REPLACE')
    print('eye vertices', len(verts))
    # Reduced faces take their UVs from the nearest original triangle: lift each iris disc
    # (the iris corner of the image, v > 0.4) a little off its ball so that is the disc.
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    disc = [f for f in bm.faces if f.material_index in eye and min(l[uv].uv.y for l in f.loops) > 0.4]
    ball = [f for f in bm.faces if f.material_index in eye and f not in disc]
    border = [e for e in bm.edges if len({f in disc for f in e.link_faces if f.material_index in eye}) == 2]
    bmesh.ops.split_edges(bm, edges=border)
    disc = [f for f in bm.faces if f.material_index in eye and min(l[uv].uv.y for l in f.loops) > 0.4]
    ball = {v for f in bm.faces if f.material_index in eye and f not in disc for v in f.verts}
    centres, left = [], set(ball)
    while left:
        stack, piece = [left.pop()], []
        while stack:
            v = stack.pop()
            piece.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in left:
                    left.discard(w)
                    stack.append(w)
        if len(piece) > 20:
            centres.append(sum((v.co for v in piece), piece[0].co * 0) / len(piece))
    # The disc sits inside the ball (the ball was a see-through lens): push it out onto the
    # ball's surface, a little above it, or the white ball covers the iris in the game.
    from mathutils.bvhtree import BVHTree
    ball_faces = [f for f in bm.faces if f.material_index in eye and f not in disc]
    tree = BVHTree.FromPolygons([v.co for v in bm.verts], [[v.index for v in f.verts] for f in ball_faces])
    bm.verts.index_update()
    tree = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in ball_faces])
    pushed = []
    for v in {v for f in disc for v in f.verts}:
        c = min(centres, key=lambda k: (k - v.co).length)
        d = (v.co - c).normalized()
        hit = tree.ray_cast(c, d)
        if hit[0] is not None:
            surface = (hit[0] - c).length
            pushed.append((v.co - c).length / surface)
            v.co = c + d * surface * 1.03
    print('iris disc vertices at', round(min(pushed), 3), '-', round(max(pushed), 3),
          'of the ball surface; now 1.03')
    # ...and delete the ball under each disc (hidden by it), so nothing else is that near.
    gone = []
    for c in centres:
        dv = [v for f in disc for v in f.verts if min(centres, key=lambda k: (k - v.co).length) is c]
        if not dv:
            continue
        n = (sum((v.co for v in dv), c * 0) / len(dv) - c).normalized()
        cone = min((v.co - c).normalized().dot(n) for v in dv)
        for f in bm.faces:
            if f.material_index in eye and f not in disc and \
                    min(centres, key=lambda k: (k - f.calc_center_median()).length) is c and \
                    (f.calc_center_median() - c).normalized().dot(n) > cone:
                gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(o.data)
    bm.free()
    print('ball faces under the discs removed', len(gone))
    # every eye face (ball and disc) facing away from its ball's centre
    bm = bmesh.new()
    bm.from_mesh(o.data)
    wrong = [f for f in bm.faces if f.material_index in eye and
             f.normal.dot(f.calc_center_median() - min(centres, key=lambda k: (k - f.calc_center_median()).length)) < 0]
    bmesh.ops.reverse_faces(bm, faces=wrong)
    bm.to_mesh(o.data)
    bm.free()
    print('eye faces turned outward', len(wrong))
    # Reduced faces take their colour only from UV islands of 50 triangles or more (blender_fit
    # skips slivers): each iris disc is ~48, so its faces took the white of the ball. Subdivide
    # the discs once (one island of ~190 triangles each).
    bm = bmesh.new()
    bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    disc = [f for f in bm.faces if f.material_index in eye and min(l[uv].uv.y for l in f.loops) > 0.4]
    edges = list({e for f in disc for e in f.edges})
    bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
    bm.to_mesh(o.data)
    bm.free()
    print('iris discs subdivided', len(disc), 'faces')
# The shirt is open under the harness straps (the source counts on them to cover it); the
# reduced levels of detail pull the straps off the gaps, which then show as holes. Fill the
# torso's open loops, coloured like the faces around them.
TORSO = ('Bone', 'Bone.001', 'Bone.002', 'Bone.003', 'Shoulder_Left', 'Bone.042', 'Neck')
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    torso = {g.index for g in o.vertex_groups if g.name in TORSO}
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.active
    uv = bm.loops.layers.uv.active
    edges = [e for e in bm.edges if e.is_boundary and
             all(sum(w for g, w in v[dl].items() if g in torso) > 0.5 for v in e.verts)]
    new_faces = bmesh.ops.holes_fill(bm, edges=edges, sides=60)['faces']
    for f in new_faces:
        near = next((l for v in f.verts for l in v.link_loops if l.face not in new_faces), None)
        if near:
            for l in f.loops:
                l[uv].uv = near[uv].uv
            f.material_index = near.face.material_index
    bmesh.ops.triangulate(bm, faces=new_faces)
    bm.to_mesh(o.data)
    bm.free()
    print('torso holes filled', len(new_faces), 'from', len(edges), 'open edges')
# Right-hand bones named like the left ones (MiddleFinger_Right_1...), for curl.py's {S}.
RIGHT = {'Bone.045': 'Hand_Right'}
for left, right in (('MiddleFinger', ('047', '048', '049')), ('Forefinger', ('050', '051', '052')),
                    ('Thumb', ('053', '054', '055')), ('Annular', ('056', '057', '058')),
                    ('LittleFinger', ('059', '060', '061'))):
    for i, n in enumerate(right, 1):
        RIGHT[f'Bone.{n}'] = f'{left}_Right_{i}'
    RIGHT[f'Bone.{right[-1]}_end'] = f'{left}_Right_3_end'
for old_name, new_name in RIGHT.items():
    if old_name in arm.data.bones:
        arm.data.bones[old_name].name = new_name   # renames the vertex groups too
bpy.ops.export_scene.gltf(filepath=out, export_animations=False, export_yup=True)
