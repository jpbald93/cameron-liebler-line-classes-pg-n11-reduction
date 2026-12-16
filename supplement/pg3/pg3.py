# PG(3,q), q prime: points, lines, incidence, line-meeting matrix, group actions.
import itertools, numpy as np
class PG3:
    def __init__(self, q):
        self.q = q
        pts = []
        for v in itertools.product(range(q), repeat=4):
            if any(v):
                i = next(k for k in range(4) if v[k]); inv = pow(v[i], q - 2, q)
                w = tuple((c * inv) % q for c in v)
                if w == v: pts.append(v)
        self.pts = pts; self.pidx = {p: k for k, p in enumerate(pts)}; self.P = len(pts)
        lines = {}; 
        for a in range(self.P):
            for b in range(a + 1, self.P):
                key = self.rref([pts[a], pts[b]])
                if key not in lines: lines[key] = None
        self.lines = list(lines.keys()); self.lidx = {l: k for k, l in enumerate(self.lines)}; self.L = len(self.lines)
        # points on each line
        self.lpts = np.zeros((self.L, q + 1), dtype=np.int64)
        for k, (u, v) in enumerate(self.lines):
            ps = set()
            for s, t in itertools.product(range(q), repeat=2):
                if s or t: ps.add(self.norm(tuple((s * u[i] + t * v[i]) % q for i in range(4))))
            self.lpts[k] = sorted(self.pidx[p] for p in ps)
        A = np.zeros((self.P, self.L), dtype=np.int8)
        for k in range(self.L): A[self.lpts[k], k] = 1
        self.A = A
    def norm(self, v):
        q = self.q; i = next(k for k in range(4) if v[k]); inv = pow(v[i], q - 2, q)
        return tuple((c * inv) % q for c in v)
    def rref(self, rows):
        q = self.q; M = [list(r) for r in rows]; r = 0
        for c in range(4):
            piv = next((i for i in range(r, len(M)) if M[i][c] % q), None)
            if piv is None: continue
            M[r], M[piv] = M[piv], M[r]; inv = pow(M[r][c], q - 2, q)
            M[r] = [(x * inv) % q for x in M[r]]
            for i in range(len(M)):
                if i != r and M[i][c] % q:
                    f = M[i][c]; M[i] = [(M[i][k] - f * M[r][k]) % q for k in range(4)]
            r += 1
        return tuple(tuple(x) for x in M[:r])
    def meet(self):
        A = self.A.astype(np.int32); Mt = (A.T @ A) > 0; np.fill_diagonal(Mt, False); return Mt
    def point_perm(self, g):
        q = self.q; G = np.array(g) % q; Pm = np.array(self.pts)
        img = (Pm @ G) % q
        return np.array([self.pidx[self.norm(tuple(int(c) for c in r))] for r in img])
    def line_perm(self, g):
        pp = self.point_perm(g); key = {tuple(self.lpts[k]): k for k in range(self.L)}
        return np.array([key[tuple(sorted(pp[self.lpts[k]]))] for k in range(self.L)])
def is_CL(G, chi):
    """chi: 0/1 vector on lines. Returns parameter x if chi is a CL line class, else None (two independent tests)."""
    q = G.q; n = int(chi.sum()); 
    if n % (q * q + q + 1): return None
    x = n // (q * q + q + 1); M = G.meet().astype(np.int32)
    ok1 = np.array_equal(M @ chi, (q + 1) * x + (q * q - 1) * chi)
    A = G.A.astype(float); w, *_ = np.linalg.lstsq(A.T, chi.astype(float), rcond=None)
    ok2 = np.allclose(A.T @ w, chi, atol=1e-8)
    assert ok1 == ok2, "tests disagree"
    return x if ok1 else None
def plane_perm(G, g, hs):
    """action on planes (dual coordinates h, plane = {p: h.p = 0}); p -> p g  maps h -> h (g^-1)^T."""
    q = G.q; Minv = inv_mod(np.array(g, dtype=np.int64) % q, q)
    Hinv_T = Minv.T % q
    hidx = {hh: i for i, hh in enumerate(hs)}
    out = []
    for hh in hs:
        v = (Minv @ np.array(hh)) % q
        out.append(hidx[G.norm(tuple(int(c) for c in v))])
    return np.array(out)

def inv_mod(M, q):
    n = len(M); A = np.concatenate([M % q, np.eye(n, dtype=np.int64)], axis=1)
    for c in range(n):
        piv = next(i for i in range(c, n) if A[i, c] % q)
        A[[c, piv]] = A[[piv, c]]; A[c] = (A[c] * pow(int(A[c, c]), q - 2, q)) % q
        for i in range(n):
            if i != c and A[i, c]: A[i] = (A[i] - A[i, c] * A[c]) % q
    return A[:, n:]
