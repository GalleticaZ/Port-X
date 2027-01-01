"""Reads the CC0 MakeHuman bodies that the game already ships (assets/cc0/people.bin) as plain arrays, Z up, front -Y."""
import json, os, numpy as np
GD = os.environ.get('PM_GODOT', os.path.expanduser('~') + r'\OneDrive\Desktop\Port Meridian\portMeridian\godot'); C0 = os.path.join(GD, 'assets', 'cc0')
D = json.load(open(os.path.join(C0, 'people.json'))); B = open(os.path.join(C0, 'people.bin'), 'rb').read()
arr = lambda at, n, t: np.frombuffer(B, t, n, at)
ax = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)          # game (Y up, front +Z) -> Blender
def part(name, body):
    q = D['parts'][name]; n = q['nv']; a = q['at'][body]
    return dict(P=ax(arr(a[0], n*3, '<f4').reshape(-1, 3)).astype('f'), N=ax(arr(a[1], n*3, '<f4').reshape(-1, 3)).astype('f'), uv=arr(q['uv'], n*2, '<f4').reshape(-1, 2).copy(), T=arr(q['tri'], q['ni'], '<i4').reshape(-1, 3).copy(), b=arr(q['b'], n*4, '<i4').reshape(-1, 4).copy(), w=arr(q['w'], n*4, '<f4').reshape(-1, 4).copy(), pic=q.get('pic'))

# ------------------------------------------------------------------ heads: anatomy -> signed distance field
import openvdb, bmesh, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
BODY = {('human', 'male'): 'Humans0', ('human', 'female'): 'Humans1', ('orrun', 'male'): 'Orrun0', ('orrun', 'female'): 'Orrun0'}
def g(P, c, r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))[:, None]
def phong(P, N, uv, T, k=2):
    """Rounds the thinned mesh back with its own full-detail normals (Phong tessellation)."""
    for _ in range(k):
        A = P[T]; NN = N[T]; new = []; nn = []; uu = []; n = len(P)
        E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(3, -1)
        a, b = P[u[:, 0]], P[u[:, 1]]; na, nb = N[u[:, 0]], N[u[:, 1]]; m = (a+b)/2; pa = m-((m-a)*na).sum(1, keepdims=True)*na; pb = m-((m-b)*nb).sum(1, keepdims=True)*nb
        M = m*.4+(pa+pb)/2*.6; q = na+nb; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
        P = np.concatenate([P, M]); N = np.concatenate([N, q]); uv = np.concatenate([uv, (uv[u[:, 0]]+uv[u[:, 1]])/2]); x, y, z = n+inv[0], n+inv[1], n+inv[2]; T = np.concatenate([np.c_[T[:, 0], x, z], np.c_[x, T[:, 1], y], np.c_[z, y, T[:, 2]], np.c_[x, y, z]])
    return P, N, uv, T
def warp(s, P):
    """Species and sex: moves the real anatomy, in head units with the eyes at (+-.030, 0, 0)."""
    if s.sp == 'human' and not s.f and s.race != 'aelun':
        P = P+g(P*[0, 1, 1], (0, -.004, .016), (1, .03, .010))*[0, -.0030, -.0014]; P = P+np.sign(P[:, :1])*g(np.abs(P)*[1, 0, 0]+P*[0, 1, 1], (.050, .030, -.070), (.022, .04, .028))*[.0050, 0, -.002]; P = P+g(P, (0, -.005, -.105), (.022, .03, .016))*[0, -.004, -.002]
    if s.sp == 'human' and s.f: P = P+np.sign(P[:, :1])*g(np.abs(P)*[1, 0, 0]+P*[0, 1, 1], (.045, .0, -.018), (.02, .03, .014))*[.0025, -.001, .001]
    if s.race != s.sp: import races; P = races.face(s, P)
    if s.sp == 'orrun':
        k = 1. if not s.f else .62; Q = np.abs(P)*[1, 0, 0]+P*[0, 1, 1]; sx = np.sign(P[:, :1])
        P = P+g(P*[0, 1, 1], (0, -.004, .025), (1, .035, .0105))*[0, -.0165*k, -.0015*k]+g(P*[0, 1, 1], (0, -.004, .0075), (1, .03, .0045))*[0, 0, .0030]-g(P*[0, 1, 1], (0, -.004, -.0065), (1, .03, .0040))*[0, 0, .0012]                                # one heavy brow
        P = P+sx*g(Q, (.012, -.030, -.040), (.014, .030, .014))*[.0140*k, 0, 0]+g(P, (0, -.034, -.036), (.018, .022, .018))*[0, .0095*k, .0050*k]   # broad, short, upturned nose
        P = P+g(P*[0, 1, 1], (0, -.010, -.088), (1, .06, .026))*[0, -.0215*k, 0]                                          # the lower jaw comes forward
        P = P+sx*g(Q, (.048, .02, -.085), (.03, .05, .035))*[.0225*k, 0, -.004]; P = P+sx*g(Q, (.050, .0, -.030), (.022, .035, .016))*[.0060*k, -.0035*k, 0]
        P = P+g(P, (0, .03, .075), (.09, .09, .04))*[0, .010*k, -.010*k]
    return P
def head_mesh(s):
    """Closed mesh of head and upper neck, in the generator's own space, eyes where the generator wants them."""
    body = BODY[s.sp, s.sex]; q = part('b_head', body); P, N, uv, T = q['P'].astype('d'), q['N'].astype('d'), q['uv'].astype('d'), q['T'][:, ::-1]; e = D['bodies'][body]['eye']; eye = np.array([0, -e[2], e[1]])
    key = np.round(P, 5); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); Pw, Nw = P[f], N[f]; Tw = inv[T]
    k = s.hq*{'human': 1.0, 'orrun': 1.02}[s.sp]*{'Humans0': 1., 'Humans1': 1.0, 'Orrun0': .93}[body]/(1.0 if s.sp == 'human' else 1.0)
    if s.sp == 'human': k = s.S*(1.80/D['bodies'][body]['h'])
    if s.sp == 'orrun': k = s.S*(1.80/D['bodies'][body]['h'])*1.10
    s.ak, s.aeye, s.at = k, eye, np.array([0, -.0790*s.S, 1.6920*s.S])
    fw = lambda X: warp(s, (X-eye)/(1.80/1.80))*k+s.at
    s.fw = fw; A = phong(P, N, uv, T, 1); s.skin_src = (fw(A[0]), A[2], A[3])       # with UV, for the photograph
    Pw, Nw, _, Tw = phong(Pw, Nw, np.zeros((len(Pw), 2)), Tw, 2); Pw = fw(Pw); s.eyew = [fw(np.array([[x*e[0], -e[2], e[1]]]))[0] for x in (1, -1)]; zc = (1.545 if s.sp == 'human' else 1.575)*s.S
    me = bpy.data.meshes.new('ah'); me.from_pydata(Pw.tolist(), [], Tw.tolist()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1), clear_inner=True)
    bmesh.ops.holes_fill(bm, edges=[x for x in bm.edges if x.is_boundary], sides=0); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); p = np.array([v.co for v in bm.verts], 'f'); t = np.array([[v.index for v in x.verts] for x in bm.faces], 'i'); nb = sum(1 for x in bm.edges if x.is_boundary); bm.free(); bpy.data.meshes.remove(me)
    print('  head mesh', len(p), len(t), 'open edges', nb, flush=True); return p, t
def head_field(s, F):
    """Exact distance to the head, written into field F (same grid)."""
    if not hasattr(s, 'hm'): s.hm = head_mesh(s)
    p, t = s.hm; h = F.h; hw = float(max(6, round(.045/h))) if h > .0018 else 12.0; gr = openvdb.FloatGrid.createLevelSetFromPolygons(p-F.lo, triangles=t, transform=openvdb.createLinearTransform(h), halfWidth=hw); a = np.full(F.n, hw*h, 'f'); gr.copyToArray(a); a[a > (hw-.6)*h] = .5; return a
def eyeball(s):
    """Centre and radius of the real eyeballs; s.eye2 holds both sides."""
    q = part('eyes', BODY[s.sp, s.sex])['P'].astype('d'); q = s.fw(q); s.eye2 = []
    for x in (1, -1): e = q[q[:, 0]*x > 0]; lo, hi = e.min(0), e.max(0); r = float((hi-lo)[[0, 2]].max()/2); s.eye2.append(np.array([(lo[0]+hi[0])/2, lo[1]+r*1.0, (lo[2]+hi[2])/2]))
    return tuple(float(v) for v in s.eye2[0]), r
def brows(s, P):
    if s.sp != 'human': return np.zeros(len(P), 'f')
    b = part('brows', BODY[s.sp, s.sex]); keep = s.skin_src; s.skin_src = (s.fw(b['P'].astype('d')), b['uv'].astype('d'), b['T'][:, ::-1]); near = np.where((np.abs(P[:, 2]-s.eye[0][2]) < .035*s.S) & (P[:, 1] < s.eye[0][1]+.03*s.S))[0]; r = np.zeros(len(P), 'f'); c, d = photo(s, P[near], 'h_brows_a.png'); r[near] = c[:, 3]*(d < .006); s.skin_src = keep; return r
def photo(s, P, name):
    """Colour of the CC0 skin photograph under every point (linear), and how far that surface is."""
    im = bpy.data.images.load(os.path.join(C0, name)); w, hh = im.size; px = np.empty(w*hh*4, 'f'); im.pixels.foreach_get(px); px = px.reshape(hh, w, 4); V, uv, T = s.skin_src; bv = BVHTree.FromPolygons(V.tolist(), T.tolist()); out = np.zeros((len(P), 4), 'f'); ds = np.full(len(P), 9., 'f')
    for i, x in enumerate(P):
        c, _, k, d = bv.find_nearest(Vector(x), .03)
        if k is None: continue
        a, b, c_ = V[T[k]]; v0, v1, v2 = b-a, c_-a, np.array(c)-a; d00, d01, d11, d20, d21 = v0@v0, v0@v1, v1@v1, v2@v0, v2@v1; q = d00*d11-d01*d01
        y, z = ((d11*d20-d01*d21)/q, (d00*d21-d01*d20)/q) if abs(q) > 1e-16 else (0, 0); u = uv[T[k]]; u = u[0]*(1-y-z)+u[1]*y+u[2]*z; fx, fy = np.clip(u[0], 0, 1)*(w-1), np.clip(1-u[1], 0, 1)*(hh-1); ix, iy = int(min(fx, w-2)), int(min(fy, hh-2)); fx -= ix; fy -= iy
        out[i] = (px[iy, ix]*(1-fx)+px[iy, ix+1]*fx)*(1-fy)+(px[iy+1, ix]*(1-fx)+px[iy+1, ix+1]*fx)*fy; ds[i] = d
    c = out[:, :3]; out[:, :3] = np.where(c < .04045, c/12.92, ((c+.055)/1.055)**2.4); return out, ds
