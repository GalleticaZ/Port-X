"""Re-import exported GLBs in a clean scene and check them. blender -b -P verify.py -- <k>/<n> [pose_dir]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from pmcore import *
import glob
a = sys.argv[sys.argv.index('--')+1:]; k, n = map(int, a[0].split('/')); fs = sorted(glob.glob(os.path.join(OUT, '*', '*.glb')))[k::n]; bad = 0
def img(im):
    p = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(p); return p.reshape(-1, 4)[:, :3]
for f in fs:
    reset(); nm = os.path.basename(f)[:-4]; er = []; bpy.ops.import_scene.gltf(filepath=f); ms = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data.materials]
    if not ms: er.append('no meshes')
    ch = 'characters' in f; nt = 0
    for o in ms:
        nt += tris(o); m = o.data.materials[0]; ims = {x.image.name: x.image for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image}
        if len(ims) < 3: er.append(f'{o.name}: {len(ims)} textures')
        if not o.data.uv_layers: er.append(o.name+': no uv')
        for q, im in ims.items():
            p = img(im)[::97]
            if 'Emissive' not in q and p.max() < .03: er.append(q+' black')
            if 'Normal' in q and not (.4 < np.median(p[:, 0]) < .6 or np.median(p[:, 2]) < .1): er.append(q+' normal off')
        c = np.empty(len(o.data.vertices)*3, 'f'); o.data.vertices.foreach_get('co', c)
        if not np.isfinite(c).all(): er.append(o.name+' nan')
        if ch:
            w = [sum(g.weight for g in v.groups) for v in o.data.vertices]
            if min(w) < .98 or max(w) > 1.02: er.append(f'{o.name} weights {min(w):.2f}-{max(w):.2f}')
            if not any(x.type == 'ARMATURE' for x in o.modifiers): er.append(o.name+' not skinned')
    if ch and len(a) > 1:
        arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]; bpy.context.view_layer.update()
        def rot(b, ax, deg):
            if b not in arm.pose.bones: return
            pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; M = pb.matrix.copy(); R_ = Matrix.Rotation(math.radians(deg), 4, ax); pb.matrix = Matrix.Translation(M.translation) @ R_ @ Matrix.Translation(-M.translation) @ M; bpy.context.view_layer.update()
        rot('thigh.L', 'X', -38); rot('shin.L', 'X', 55); rot('thigh.R', 'X', 22); rot('shin.R', 'X', 22); rot('upper_arm.L', 'Y', 38); rot('forearm.L', 'X', -75); rot('upper_arm.R', 'Y', -38); rot('forearm.R', 'X', -30); rot('upper_arm.R', 'X', 25); rot('head', 'Z', 18); rot('spine', 'Z', -8); rot('upper_arm2.L', 'X', -35); rot('tail2', 'Z', 18); rot('tail3', 'Z', 22)
        dg = bpy.context.evaluated_depsgraph_get()
        for tag, keep in (('worn', ('body', 'hair', 'worn_top', 'pants', 'boots', 'fungus')), ('heavy', ('body', 'pants', 'boots', 'heavy_armor', 'helmet', 'fungus'))):
            fz = []
            for o in ms:
                if any(o.name.endswith(nm+'_'+x) for x in keep): e = bpy.data.objects.new('z', bpy.data.meshes.new_from_object(o.evaluated_get(dg))); e.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(e); fz.append(e)
            bpy.context.view_layer.update(); studio(fz, os.path.join(a[1], f'pose_{nm}_{tag}.jpg'), res=640, az=-38, el=12, samples=20, lens=85); [bpy.data.objects.remove(e) for e in fz]
    bad += bool(er); print('[ok]' if not er else '[BAD]', nm, nt, len(ms), '; '.join(er), flush=True)
print(f'[sum] {len(fs)} files, {bad} bad', flush=True)
