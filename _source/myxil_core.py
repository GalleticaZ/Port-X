"""The Myxil without a host: a tiny, weak, slow lump of living mycelium that drags itself on root-like limbs. No face."""
import characters as C, myxil as M, numpy as np
from pmcore import *
NL = 7; STEP = .045      # half the travel of a planted tip: crawl speed = 2*STEP/(.6*1.6 s) = 0.094 m/s
class Core: pass
def limbs(r):
    out = []
    for i in range(NL):
        a = 2*math.pi*(i+.5)/NL+r.uniform(-.14, .14); L = r.uniform(.20, .27); d = np.array((math.sin(a), -math.cos(a), 0)); sd = np.array((-d[1], d[0], 0))*r.uniform(-.05, .05)
        out.append([d*.050+(0, 0, .070), d*(.050+L*.33)+(0, 0, .098)+sd*.4, d*(.050+L*.70)+(0, 0, .034)+sd, d*(.050+L)+(0, 0, .007)+sd*.3])
    return out
def build(draft=False):
    t0 = time.time(); reset(); r = np.random.default_rng(4); s = Core(); s.sp, s.name, s.S, s.T = 'myxil', 'myxil', 1., 1.; Ls = limbs(r); h = .0022 if draft else .0012; F = C.Field((-.40, -.42, -.01), (.40, .42, .34), h); F.d[:] = .5
    F.ell((0, .01, .092), (.082, .100, .058), .02, mir=False); F.ell((.012, -.045, .128), (.050, .052, .046), .03, mir=False); F.ell((-.022, .055, .122), (.056, .060, .044), .03, mir=False); F.ell((.040, .035, .118), (.040, .045, .034), .02, mir=False)
    for L in Ls:
        p = C.V(*L[0]); q = [np.array(x, float) for x in L]; cr = [np.array(v) for v in catmull([Vector(x) for x in q], 6)]; n = len(cr)-1; rr = lambda t: .0185*(1-t)**.7+.0042
        for i, (a, b) in enumerate(zip(cr, cr[1:])): F.cap(tuple(a), tuple(b), rr(i/n)*(1+.24*math.sin(i*2.3)), rr((i+1)/n)*(1+.24*math.sin(i*2.3+2.3)), .010, mir=False)
        for k in range(3): e = cr[-3]+r.normal(0, .004, 3); d = M.unit(cr[-1]-cr[-3]+r.normal(0, .035, 3)*(1, 1, 0)); F.cap(tuple(e), tuple(np.maximum(e+d*r.uniform(.035, .06), (-9, -9, .004))), .0062, .0022, .006, mir=False)
        for i in range(3, n-2, 2):      # rootlets all along the limb, drooping to the ground
            b = cr[i]; o = np.cross(M.unit(cr[i+1]-cr[i-1]), (0, 0, 1))*r.choice((-1, 1)); m = b+o*r.uniform(.018, .034)+(0, 0, -.004); e = m+o*r.uniform(.012, .030)+(0, 0, -min(m[2]-.004, r.uniform(.02, .06))); F.cap(tuple(b), tuple(m), .0072, .0046, .006, mir=False); F.cap(tuple(m), tuple(e), .0046, .0018, .004, mir=False)
    X, Y, Z = F.grid(); i = np.argwhere(np.abs(F.d) < .02); P = F.lo+i.astype('f')*h; v = F.d[i[:, 0], i[:, 1], i[:, 2]]; top = np.clip((P[:, 2]-.06)/.05, 0, 1)*np.clip((.14-np.linalg.norm(P[:, :2], axis=1))/.04, 0, 1)
    fold = 1-np.abs(M.nz(P, 34, 2)); v = v-.0060*top*np.clip((fold-.55)/.45, 0, 1)-.0022*M.nz(P, 75); v = np.maximum(v, -P[:, 2]); F.d[i[:, 0], i[:, 1], i[:, 2]] = v
    def paint(P, N):
        n = len(P); a = M.nz(P, 26, 3)[:, None]; hi = np.clip((P[:, 2:3]-.02)/.07, 0, 1); f = np.clip((1-np.abs(M.nz(P, 34, 2))[:, None]-.5)*2, 0, 1); felt = M.PALE*(.80+.30*a+.16*M.nz(P, 130, 7)[:, None]); fb = (.5+.5*np.sin((P[:, 0]*.6+P[:, 1]*.8+P[:, 2]*.3)*420+4*M.nz(P, 30, 17)))[:, None]; dark = np.array((.10, .010, .012))*(1-fb)+M.FLESH*1.35*fb; b2 = np.clip(M.nz(P, 15, 31)*2.8+.75, 0, 1)[:, None]; col = felt*(1-.80*b2*hi)+dark*.80*b2*hi; col = col*(1-.55*f*hi)+M.PALE*.95*.55*f*hi; R_ = np.linalg.norm(P[:, :2], axis=1)[:, None]; t = np.clip((R_-.16)/.13, 0, 1); col = col*(1-t)+M.PALE*.9*t
        ve = np.clip((1-np.abs(M.nz(P, 48, 9))-.90)/.07, 0, 1)[:, None]; em = M.GLOW*(.22*ve*(.35+.65*hi)*(1-t)); return np.clip(col, 0, 1), np.full(n, .42)+.12*a[:, 0], np.zeros(n), em, np.zeros(n)
    hi = F.mesh('myxil_body_hi'); C.mod(hi, 'SMOOTH', factor=.5, iterations=2); P = C.verts(hi); C.setattrs(hi, *paint(P, C.normals(hi))); mt = C.cmat('myxil_body', 'fungus'); mt['emit'] = [1, 1, 1]; mt['emit_s'] = 3.; hi.data.materials.append(mt)
    lo = bpy.data.objects.new('myxil_body', hi.data.copy()); lo.data.name = lo.name; bpy.context.scene.collection.objects.link(lo); C.mod(lo, 'DECIMATE', ratio=min(1, 14000/tris(lo))); C.crumbs(lo); obs = {}
    s.bl = [('root', None, (0, .04, .06), (0, .04, .10), .05), ('body', 'root', (0, .02, .08), (0, .02, .13), .085), ('lobe', 'body', (.012, -.03, .11), (.012, -.05, .165), .050), ('crown', 'body', (-.01, .04, .125), (-.01, .05, .25), .050)]
    for k, L in enumerate(Ls): s.bl += [(f'limb{k+1}_{j+1}', 'body' if j == 0 else f'limb{k+1}_{j}', tuple(L[j]), tuple(L[j+1]), (.030, .022, .014)[j]) for j in range(3)]
    arm = C.rig(s)
    if not draft:
        for a in ('col', 'orm', 'emi'): lo.data.attributes.remove(lo.data.attributes[a])
        for p in lo.data.polygons: p.use_smooth = True
        unwrap(lo, .003, 72); bake(lo, 2048, os.path.join(OUT, 'characters', 'textures', 'myxil'), high=hi, ext=.003, samples=(8, 16, 8)); bpy.data.objects.remove(hi); C.skin(s, lo, arm)
    else: bpy.data.objects.remove(lo); lo = hi
    obs['body'] = lo; g = M.Bloom([lo], .55, 9); up = (0, .1, 1)
    g.patch((-.012, .050, .17), .060, 5, 3, 3, 5, up=up, size=.95, veins=12); g.patch((.040, -.030, .16), .040, 2, 1, 2, 5, up=(.4, -.2, 1), size=.72, veins=10); g.patch((-.055, -.010, .14), .036, 1, 2, 2, 3, tiers=((3, .040),), up=(-.6, 0, .8), size=.70, veins=8); g.patch((.058, .050, .14), .034, 0, 2, 2, 2, tiers=((3, .040),), up=(.6, .3, .7), size=.70, veins=8)      # the same fruit it raises on its hosts
    for L in Ls:
        for i in range(2): g.rope((L[0], L[1], L[2], np.array(L[3])*.9+np.array(L[2])*.1), i*2.1+r.uniform(0, 1), r.uniform(-.5, .5), r.uniform(.0040, .0068), .11)
    for x, y, rr in ((-.012, -.088, .0095), (.018, -.095, .0125), (.040, -.080, .008), (.008, -.082, .006), (.030, -.100, .0055)): q, n = g.on((x, y, .135)); g.bead(q-n*rr*.5, n, rr, 1.)      # light-sensing blisters, the closest thing to a front
    for L in Ls:
        for j in (0, 1): a, b = np.array(L[j]), np.array(L[j+1]); [g.hypha(a+(0, 0, .02)+r.normal(0, .010, 3), b-a, .13, .0022, 2, .3) for _ in range(3)]
        for t in (.2, .5, .8): g.drip(np.array(L[1])*(1-t)+np.array(L[2])*t-(0, 0, .02), r.uniform(.012, .026), .0010)
        q, n = g.on(np.array(L[1])+(0, 0, .02)); g.bead(q-n*.003, n, .006, .8)
    for i in range(20): a = r.uniform(0, 2*math.pi); q = np.array((math.sin(a)*.07, math.cos(a)*.08, r.uniform(.09, .18))); g.hypha(q, (q[0]*.6, q[1]*.6, r.uniform(-.09, .05)), r.uniform(.07, .15), r.uniform(.0014, .0028), 2, .2)
    for i in range(26): a = r.uniform(0, 2*math.pi); g.drip((math.sin(a)*.078, .01+math.cos(a)*.092, .075), r.uniform(.02, .055), .0013)
    for i in range(12): a = r.uniform(0, 2*math.pi); q, n = g.on((math.sin(a)*.06, .01+math.cos(a)*.075, .16)); g.bulb(q, n+np.array((0, 0, .5)), r.uniform(.022, .045), r.uniform(.0030, .0050))
    obs['fungus'] = f = C.fungus(s, obs, draft, g); None if draft else C.skin(s, f, arm); print('  myxil', {k: tris(o) for k, o in obs.items()}, f'{time.time()-t0:.0f}s', flush=True)
    dd = os.environ.get('PM_DRAFT', OUT) if draft else os.path.join(OUT, '_previews', 'characters')
    if not draft: animate(arm); export_glb([arm]+list(obs.values()), os.path.join(OUT, 'characters', 'myxil.glb')); d = C.verts(lo); json.dump(dict(name='myxil', category='characters', tris={k: tris(o) for k, o in obs.items()}, texture='2048', size_m=[round(float(x), 3) for x in d.max(0)-d.min(0)], bones=len(arm.data.bones), parts=list(obs), clips=['idle', 'crawl']), open(os.path.join(SRC, 'info', 'myxil.json'), 'w')); arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
    for k, az, el in (('host', -28, 22), ('back', 150, 26), ('face', -20, 6)): studio(list(obs.values()), os.path.join(dd, f'myxil_{k}.jpg'), res=640 if draft else 1000, az=az, el=el, samples=20 if draft else 64, lens=85)
    print(f'[char] myxil {time.time()-t0:.0f}s', flush=True)
def animate(arm):
    """two looping clips at 30 fps: breathing, and a slow wave-like crawl towards -Y (Godot +Z)"""
    from mathutils import Quaternion, Matrix
    sc = bpy.context.scene; sc.render.fps = 30; ad = arm.animation_data_create()
    def clip(name, n, fn):
        ad.action = bpy.data.actions.new(name)
        for f in range(0, n+1, 3):
            t = f/n*2*math.pi
            for b, (ax, ang, off, sc_) in fn(t).items():
                pb = arm.pose.bones[b]; B = pb.bone.matrix_local.to_3x3(); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (B.inverted() @ (ax if ang is None else Quaternion(Vector(ax).normalized(), ang)).to_matrix() @ B).to_quaternion(); pb.location = B.inverted() @ Vector(off); pb.scale = (sc_,)*3
                pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('scale', frame=f)
        a = ad.action; ad.action = None; tr = ad.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, a); tr.mute = True
        for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    def limb(k): b = arm.data.bones[f'limb{k+1}_1']; d = b.tail_local-b.head_local; return Vector((d.x, d.y, 0)).normalized()
    Z = Vector((0, 0, 1))
    def idle(t):
        o = dict(body=((1, 0, 0), .02*math.sin(t), (0, 0, .003*math.sin(t)), 1+.022*math.sin(t)), lobe=((1, .4, 0), .07*math.sin(t+1), (0, 0, 0), 1+.03*math.sin(t+.8)), crown=((.3, 1, 0), .06*math.sin(t+2), (0, 0, 0), 1.))
        for k in range(NL): d = limb(k); o[f'limb{k+1}_3'] = (d.cross(Z), .08*max(0, math.sin(t+k*2.4)), (0, 0, 0), 1.)
        return o
    def crawl(t):
        o = dict(body=((0, 1, 0), .045*math.sin(t), (.004*math.sin(t), -.012*math.sin(2*t), .006*math.sin(2*t+.6)), 1+.03*math.sin(2*t)), lobe=((1, 0, 0), .10*math.sin(2*t+1), (0, 0, 0), 1.), crown=((1, .3, 0), .12*math.sin(2*t+2.2), (0, 0, 0), 1.))
        ax, ang, off, k_ = o['body']; H = arm.data.bones['body'].head_local; M_ = Matrix.Translation(H+Vector(off)) @ Quaternion(Vector(ax).normalized(), ang).to_matrix().to_4x4() @ Matrix.Scale(k_, 4) @ Matrix.Translation(-H); Mi = M_.inverted()
        for k in range(NL):       # tips move back at constant speed while planted (60 % of the cycle), then swing forward
            A, B_, C_ = (arm.data.bones[f'limb{k+1}_{j}'].head_local.copy() for j in (1, 2, 3)); u = (t/(2*math.pi)+k*3/NL) % 1.; w = (u-.6)/.4; e = w*w*(3-2*w) if w > 0 else 0
            y = -STEP+2*STEP*u/.6 if u < .6 else STEP-2*STEP*e; g_ = Mi @ (C_+Vector((0, y, .035*math.sin(math.pi*w) if w > 0 else 0))); l1, l2 = (B_-A).length, (C_-B_).length; v = g_-A; D = min(max(v.length, abs(l1-l2)+.002), (l1+l2)*.998); v.normalize(); g_ = A+v*D
            pole = (Z-v*Z.dot(v)).normalized(); ca = (l1*l1+D*D-l2*l2)/(2*l1*D); K = A+(v*ca+pole*math.sqrt(max(0, 1-ca*ca)))*l1; r1 = (B_-A).rotation_difference(K-A); r2 = (C_-B_).rotation_difference(g_-K)
            o[f'limb{k+1}_1'] = (r1, None, (0, 0, 0), 1.); o[f'limb{k+1}_2'] = (r1.inverted() @ r2, None, (0, 0, 0), 1.); o[f'limb{k+1}_3'] = (r2.inverted(), None, (0, 0, 0), 1.)
        return o
    clip('idle', 120, idle); clip('crawl', 48, crawl)
