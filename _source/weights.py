"""Finishing pass on a character GLB: the cloth next to an armour plate shares the jump between the rigid plate and the bending sleeve.
Only JOINTS_0 / WEIGHTS_0 of the light and heavy armour are rewritten; plates stay rigid, geometry and textures are not touched.
    python weights.py in.glb [out.glb]"""
import sys, os, json, struct
import numpy as np
CT = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def relax(co, W, E, n=12, rings=6):
    _, u = np.unique(np.round(co*2e4).astype('i8'), axis=0, return_inverse=True); u = u.ravel(); m = u.max()+1      # UV seams: one point, one set of weights
    A = np.zeros((m, W.shape[1])); np.add.at(A, u, W); A /= np.bincount(u, minlength=m)[:, None]
    e = u[E]; e = np.unique(np.sort(e[e[:, 0] != e[:, 1]], 1), axis=0); g = np.bincount(e.ravel(), minlength=m)
    f = A.max(1) > .985; same = np.abs(A[e[:, 0]]-A[e[:, 1]]).max(1) < 1e-4; q = e[same]; L = np.arange(m)      # rigid: on one bone, or a big patch with identical weights
    while True:
        k = np.minimum(L[q[:, 0]], L[q[:, 1]]); M = L.copy(); np.minimum.at(M, q[:, 0], k); np.minimum.at(M, q[:, 1], k); M = M[M]
        if (M == L).all(): break
        L = M
    f |= np.bincount(L, minlength=m)[L] > 30; near = f.copy()
    for _ in range(rings): k = near[e[:, 0]] | near[e[:, 1]]; near[e[k].ravel()] = True
    mv = near & ~f & (g > 0)
    for _ in range(n): B = np.zeros_like(A); np.add.at(B, e[:, 0], A[e[:, 1]]); np.add.at(B, e[:, 1], A[e[:, 0]]); A[mv] = (.35*A+.65*B/np.maximum(g, 1)[:, None])[mv]
    R = W.copy(); s = mv[u]; R[s] = A[u][s]; return R, s
def patch(src, dst=None):
    b = open(src, 'rb').read(); assert b[:4] == b'glTF'; n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20+n]); o = 20+n; nb = struct.unpack_from('<I', b, o)[0]; B = bytearray(b[o+8:o+8+nb])
    ex = j['asset'].setdefault('extras', {}); names = [x for x in j['meshes'] if x['name'].endswith(('light_armor', 'heavy_armor'))]
    if ex.get('cloth_weights') or not names: return 0
    def view(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; assert not v.get('byteStride') or v['byteStride'] == t.itemsize*c; return np.frombuffer(B, t, a['count']*c, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, c), a
    tot = 0
    for x in names:
        for p in x['primitives']:
            at = p['attributes']; co = view(at['POSITION'])[0]; Jn, _ = view(at['JOINTS_0']); We, wa = view(at['WEIGHTS_0']); F = view(p['indices'])[0].reshape(-1, 3).astype(int); E = np.concatenate([F[:, :2], F[:, 1:], F[:, ::2]]); mx = 1. if We.dtype.kind == 'f' else np.iinfo(We.dtype).max
            W = np.zeros((len(co), int(Jn.max())+1)); np.add.at(W, (np.arange(len(co))[:, None], Jn), We/mx); W /= W.sum(1, keepdims=True); R, s = relax(co, W, E); i = np.argsort(-R[s], 1)[:, :4]; w = np.take_along_axis(R[s], i, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True); i[w == 0] = 0
            if mx > 1: w = np.round(w*mx); w[:, 0] += mx-w.sum(1)
            Jn[s] = i; We[s] = w; tot += int(s.sum())
    ex['cloth_weights'] = 1; h = json.dumps(j, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); out = b'glTF'+struct.pack('<III', 2, 12+8+len(h)+8+len(B), len(h))+b'JSON'+h+struct.pack('<I', len(B))+b'BIN\0'+bytes(B)
    dst = dst or src; open(dst+'.tmp', 'wb').write(out); os.replace(dst+'.tmp', dst); return tot
if __name__ == '__main__': print(os.path.basename(sys.argv[1]), patch(*sys.argv[1:3]), 'vertices eased')
