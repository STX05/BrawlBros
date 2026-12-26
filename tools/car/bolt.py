"""Models Sami's Chevy Bolt, looking along +X, wheels on z = 0:
blender --background --factory-startup --python tools/car/bolt.py
Writes body.glb, wheel.glb and hood.glb (the loose one of Hood Slide) to assets/3d/bolt.
Add `-- look=<folder>` to get pictures of it as well (views=side,front for some only), and
`only` to leave the files alone.

The body is a formula, not a mesh: `body()` says how far a point is from the paint. That
keeps every curve smooth and gives exact normals. `skin()` lays a mesh over it, and windows,
gaps between the doors and lamps are cut out of that mesh along drawn outlines (`Shell.cut`).
Vertex colours are baked shade; the materials are the .tres files next to the .glb files."""
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

OUT = Path(__file__).resolve().parents[2] / "assets/3d/bolt"
MATERIALS = ["paint", "glass", "trim", "chrome", "lamp", "tail", "badge", "rubber", "alloy"]
PAINT, GLASS, TRIM, CHROME, LAMP, TAIL, BADGE, RUBBER, ALLOY = range(9)
AXLE, RADIUS, TRACK = 1.1, .31, .645      # where the wheels are, and their size
HANDLES = (-.095, -.915)
ARCH, WELL = .352, .40                    # radius of a wheel arch, and how deep it goes in


# --- drawing -------------------------------------------------------------------------

def curve(points, rounds=4):
    """A closed outline with soft corners (Chaikin): the points pull it, it does not touch them."""
    p = np.array(points, float)
    for _ in range(rounds):
        q = np.roll(p, -1, 0)
        p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p


def rounded(points, radius, steps=6):
    """A closed outline with straight sides, and corners of about this radius."""
    p, out = np.array(points, float), []
    for i, at in enumerate(p):
        to = [p[i - 1] - at, p[(i + 1) % len(p)] - at]
        a, b = (at + d * min(radius / np.linalg.norm(d), .48) for d in to)
        out += [a * (1 - t) ** 2 + 2 * at * t * (1 - t) + b * t * t for t in np.linspace(0, 1, steps)]
    return np.array(out)


def mirrored(points):
    """Closes an outline given for y >= 0 (second number) on the other side."""
    return points + [(x, -y) for x, y in reversed(points) if y > 0]


def inside(outline, a, b):
    """Signed distance of the points (a, b) to a closed outline, negative inside."""
    a, b = np.broadcast_arrays(a, b)
    shape, pts = a.shape, np.stack([a.ravel(), b.ravel()], 1)
    p, q = outline, np.roll(outline, -1, 0)
    d = q - p
    long = np.maximum((d * d).sum(1), 1e-12)
    out = np.empty(len(pts))
    for i in range(0, len(pts), 1500):
        w = pts[i:i + 1500, None] - p[None]
        t = np.clip((w * d).sum(2) / long, 0, 1)
        far = np.sqrt(((w - d * t[..., None]) ** 2).sum(2).min(1))
        y = pts[i:i + 1500, 1, None]
        up = (p[None, :, 1] <= y) != (q[None, :, 1] <= y)
        side = p[None, :, 0] + (y - p[None, :, 1]) / np.where(d[:, 1] == 0, 1e-12, d[:, 1]) * d[None, :, 0]
        odd = (up & (pts[i:i + 1500, 0, None] < side)).sum(1) % 2
        out[i:i + 1500] = np.where(odd, -far, far)
    return out.reshape(shape)


class Table:
    """The distance to an outline, looked up in a fine grid: quick, and smooth across the corners."""

    def __init__(self, outline, low, high, cell=.026):
        self.low, self.cell = np.array(low), cell
        a, b = (np.arange(l, h + cell, cell) for l, h in zip(low, high))
        self.grid = inside(outline, a[:, None], b[None, :])

    def __call__(self, a, b):
        out, place = 0, []
        for v, l, m in zip(np.broadcast_arrays(a, b), self.low, self.grid.shape):
            t = np.clip((v - l) / self.cell, 1, m - 2.001)
            i = t.astype(int)
            t = t - i
            place.append((i, ((1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t * t + 4) / 6, (-3 * t ** 3 + 3 * t * t + 3 * t + 1) / 6, t ** 3 / 6)))
        (i, u), (j, w) = place
        for x in range(4):
            for y in range(4):
                out = out + self.grid[i + x - 1, j + y - 1] * u[x] * w[y]
        return out


def both(a, b, soft):       # what is in both shapes, with a rounded edge
    h = np.maximum(soft - np.abs(a - b), 0) / soft
    return np.maximum(a, b) + h * h * soft * .25


def either(a, b, soft):     # both shapes together, with a rounded corner
    return -both(-a, -b, soft)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- the body ------------------------------------------------------------------------

# From the side (x, z): the lower half with hood and bumpers, and the cabin.
LOWER = curve([(-1.62, .19), (-1.75, .27), (-1.785, .42), (-1.775, .60), (-1.755, .80), (-1.69, .965), (-1.35, 1.0), (-.4, .985),
               (.5, .955), (1.0, .925), (1.36, .865), (1.60, .785), (1.735, .675), (1.79, .53), (1.785, .35), (1.72, .225), (1.52, .19), (0, .185)], 6)
CABIN = curve([(-1.60, .72), (-1.715, .92), (-1.60, 1.12), (-1.50, 1.285), (-1.28, 1.345), (-.75, 1.392), (-.2, 1.402), (.14, 1.372),
               (.42, 1.245), (.92, .985), (1.12, .87), (1.0, .72)], 6)
# From above (x, y).
LOWER_PLAN = curve(mirrored([(1.83, .22), (1.75, .56), (1.52, .715), (1.1, .742), (0, .75), (-1.1, .745), (-1.52, .72), (-1.74, .60), (-1.83, .26)]), 6)
CABIN_PLAN = curve(mirrored([(1.18, .25), (1.05, .56), (.62, .672), (-.3, .69), (-1.1, .665), (-1.52, .59), (-1.74, .42), (-1.78, .2)]), 6)

LOWER, CABIN = (Table(o, (-2.1, -.1), (2.2, 1.75)) for o in (LOWER, CABIN))
LOWER_PLAN, CABIN_PLAN = (Table(o, (-2.1, -.1), (2.1, 1.3)) for o in (LOWER_PLAN, CABIN_PLAN))


def from_wheel(x, z):
    return np.hypot(np.abs(x) - AXLE, z - RADIUS)


def body(p):
    x, y, z = p[..., 0], np.abs(p[..., 1]), p[..., 2]
    # The sides: widest at the wheels, a crease from lamp to lamp, hollow above the sill.
    crease = .775 - .022 * x
    under = crease - z
    along = step(-1.62, -1.25, x) * step(1.5, 1.05, x)
    pulled = .055 * np.clip((.50 - z) / .3, 0, 1.4) ** 2 + .05 * np.clip((z - .80) / .2, 0, 1.6) ** 2
    pulled += along * .019 * step(-.022, .034, under) * np.exp(-np.maximum(under, 0) / .13)
    pulled += .016 * np.exp(-((z - .37) / .065) ** 2) * step(-.72, -.45, x) * step(.72, .45, x)
    pulled -= .018 * np.exp(-(np.maximum(from_wheel(x, z) - .375, 0) / .045) ** 2)
    round_ends = x * (1 + .07 * y * y)
    ridge = .011 * np.exp(-((y - .47 + .13 * (x - 1.0)) / .055) ** 2) * step(.95, 1.15, x) * step(1.72, 1.5, x)
    low = both(LOWER(round_ends, z + .085 * y * y - ridge), LOWER_PLAN(x, y + pulled), .085)
    rise = np.maximum(z - .95, 0)
    top = both(CABIN(x * (1 + .13 * y * y), z + .15 * y * y), CABIN_PLAN(x, y + .27 * rise + .25 * rise * rise), .075)
    return either(low, top, .035)


# --- meshes --------------------------------------------------------------------------

def slope(field, p, h=1.5e-3):
    g = np.stack([field(p + np.eye(3)[i] * h) - field(p - np.eye(3)[i] * h) for i in range(3)], -1)
    return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)


def settle(field, p, times=3):
    """Moves points onto the surface."""
    for _ in range(times):
        p = p - slope(field, p) * field(p)[..., None]
    return p


def skin(field, low, high, cell):
    """A mesh of quads over the surface of a formula (surface nets)."""
    axes = [np.arange(a, b + cell, cell) for a, b in zip(low, high)]
    at = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    v = field(at)
    n = np.array(v.shape) - 1
    corner = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cut = lambda c: tuple(slice(c[i], n[i] + c[i]) for i in range(3))
    total, count = np.zeros((*n, 3)), np.zeros(n)
    for a in corner:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(1 if i == axis else a[i] for i in range(3))
            va, vb = v[cut(a)], v[cut(b)]
            hit = (va < 0) != (vb < 0)
            t = np.where(hit, va / np.where(hit, va - vb, 1), 0)[..., None]
            total += np.where(hit[..., None], at[cut(a)] * (1 - t) + at[cut(b)] * t, 0)
            count += hit
    used = count > 0
    index = np.full(n, -1)
    index[used] = np.arange(used.sum())
    points = total[used] / count[used][:, None]
    quads = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        a, b = [slice(1, m) for m in n], [slice(1, m) for m in n]
        a[axis], b[axis] = slice(0, n[axis]), slice(1, n[axis] + 1)
        va, vb = v[tuple(a)], v[tuple(b)]
        ids = np.argwhere((va < 0) != (vb < 0)) + 1
        ids[:, axis] -= 1
        out = (va < 0)[(va < 0) != (vb < 0)]
        eu, ew = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]
        q = np.stack([index[tuple((ids - s).T)] for s in (eu + ew, ew, 0 * eu, eu)], 1)
        quads.append(np.where(out[:, None], q, q[:, ::-1]))
    return settle(field, points), np.concatenate(quads)


def halves(quads):
    return np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])


def thin(points, quads, ratio):
    """Fewer triangles where the surface is flat."""
    me = bpy.data.meshes.new("raw")
    me.from_pydata(points.tolist(), [], quads.tolist())
    ob = bpy.data.objects.new("raw", me)
    bpy.context.collection.objects.link(ob)
    mod = ob.modifiers.new("thin", "DECIMATE")
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    done.calc_loop_triangles()
    pts = np.array([v.co for v in done.vertices])
    tris = np.array([t.vertices for t in done.loop_triangles])
    bpy.data.objects.remove(ob)
    return pts, tris


class Shell:
    """Triangles over a formula that can be cut along outlines and painted."""

    def __init__(self, field, points, tris):
        self.field, self.v, self.f = field, settle(field, points), tris
        self.n = slope(field, self.v)
        self.mat = np.zeros(len(tris), int)
        self.bent = {}                    # (vertex, material) -> normal at a cut edge
        self.on = np.zeros((len(self.v), 2), np.uint64)        # which cuts a vertex lies on, a bit each
        self.cuts, self.kept = 0, np.zeros(2, np.uint64)       # `kept`: cuts that matter though both sides look alike

    def cut(self, g, keep=False):
        """Splits every triangle along g(points) = 0."""
        val = g(self.v)
        val[np.abs(val) < 2e-4] = 0
        bit = np.zeros(2, np.uint64)
        bit[self.cuts // 64] = np.uint64(1) << np.uint64(self.cuts % 64)
        self.cuts += 1
        if keep:
            self.kept |= bit
        self.on[val == 0] |= bit
        s = np.sign(val)
        edges = np.sort(np.concatenate([self.f[:, [0, 1]], self.f[:, [1, 2]], self.f[:, [2, 0]]]), 1)
        edges = np.unique(edges[s[edges[:, 0]] * s[edges[:, 1]] < 0], axis=0)
        if len(edges) == 0:
            return
        a, b = self.v[edges[:, 0]].copy(), self.v[edges[:, 1]].copy()
        sa = s[edges[:, 0]]
        for _ in range(14):
            m = (a + b) / 2
            left = np.sign(g(m)) == sa
            a, b = np.where(left[:, None], m, a), np.where(left[:, None], b, m)
        new = settle(self.field, (a + b) / 2, 1)
        base = len(self.v)
        self.on = np.concatenate([self.on, (self.on[edges[:, 0]] & self.on[edges[:, 1]]) | bit])
        self.v = np.concatenate([self.v, new])
        self.n = np.concatenate([self.n, slope(self.field, new)])
        s = np.concatenate([s, np.zeros(len(new))])
        where = {(i, j): base + k for k, (i, j) in enumerate(edges.tolist())}
        mixed = (s[self.f].min(1) < 0) & (s[self.f].max(1) > 0)
        tris, mats = [], []
        for tri, mat in zip(self.f[mixed].tolist(), self.mat[mixed].tolist()):
            loop = []
            for i in range(3):
                p, q = tri[i], tri[(i + 1) % 3]
                loop.append(p)
                mid = where.get((min(p, q), max(p, q)))
                if mid is not None:
                    loop.append(mid)
            for sign in (-1, 1):
                part = [i for i in loop if s[i] * sign >= 0]
                for i in range(1, len(part) - 1):
                    tris.append((part[0], part[i], part[i + 1]))
                    mats.append(mat)
        self.f = np.concatenate([self.f[~mixed], np.array(tris)])
        self.mat = np.concatenate([self.mat[~mixed], np.array(mats)])

    def finer(self, near, size):
        """Halves the edges longer than `size` where near(points) < 0."""
        while True:
            e = np.sort(np.concatenate([self.f[:, [0, 1]], self.f[:, [1, 2]], self.f[:, [2, 0]]]), 1)
            e = np.unique(e, axis=0)
            a, b = self.v[e[:, 0]], self.v[e[:, 1]]
            e = e[(np.linalg.norm(a - b, axis=1) > size) & (near((a + b) / 2) < 0)]
            if len(e) == 0:
                return
            new, base = settle(self.field, (self.v[e[:, 0]] + self.v[e[:, 1]]) / 2, 2), len(self.v)
            self.on = np.concatenate([self.on, self.on[e[:, 0]] & self.on[e[:, 1]]])
            self.v = np.concatenate([self.v, new])
            self.n = np.concatenate([self.n, slope(self.field, new)])
            where = {(i, j): base + k for k, (i, j) in enumerate(e.tolist())}
            tris, mats = [], []
            for tri, mat in zip(self.f.tolist(), self.mat.tolist()):
                m = [where.get((min(tri[i], tri[i - 2]), max(tri[i], tri[i - 2]))) for i in range(3)]     # on the edge i, i + 1
                cuts = sum(x is not None for x in m)
                if cuts == 0:
                    made = [tri]
                elif cuts == 3:
                    made = [(tri[0], m[0], m[2]), (m[0], tri[1], m[1]), (m[2], m[1], tri[2]), tuple(m)]
                else:
                    k = next(i for i in range(3) if m[i] is not None and (cuts == 1 or m[i - 1] is None))
                    a, b, c = tri[k], tri[k - 2], tri[k - 1]
                    made = [(a, m[k], c), (m[k], b, c)] if cuts == 1 else [(m[k], b, m[k - 2]), (a, m[k], m[k - 2]), (a, m[k - 2], c)]
                tris += made
                mats += [mat] * len(made)
            self.f, self.mat = np.array(tris), np.array(mats)

    def middle(self):
        return self.v[self.f].mean(1)

    def fill(self, g, mat, only=None, edge=.006):
        """Paints what is inside g and rolls the edge of what surrounds it inwards."""
        if edge:
            self.cut(lambda p: g(p) - edge, keep=True)
        self.cut(g)
        d = g(self.middle())
        pick = d < 0
        if only is not None:
            pick &= np.isin(self.mat, only)
        self.mat[pick] = mat
        if edge:
            self.roll(g, 0, 1, None if only is None else only)

    def roll(self, g, level, side, mats=None, much=.5):
        """Bends the normals of the faces on one side of g = level over the edge."""
        around = (g(self.middle()) - level) * side > 0
        if mats is not None:
            around &= np.isin(self.mat, mats)
        near = np.abs(g(self.v) - level) < 1.5e-3
        spots = np.unique(self.f[around][near[self.f[around]]])
        if len(spots) == 0:
            return
        h = 1e-3
        p = self.v[spots]
        out = np.stack([g(p + np.eye(3)[i] * h) - g(p - np.eye(3)[i] * h) for i in range(3)], -1)
        out -= (out * self.n[spots]).sum(1, keepdims=True) * self.n[spots]
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)
        bent = self.n[spots] - out * side * much
        bent /= np.linalg.norm(bent, axis=1, keepdims=True)
        for m in ([PAINT] if mats is None else mats):
            for i, b in zip(spots.tolist(), bent):
                self.bent[(i, m)] = b

    def gap(self, g, wide=.0045, edge=.006):
        """A gap between two panels: the outline of g, on paint only."""
        for level in (-wide - edge, -wide, wide, wide + edge):
            self.cut(lambda p: g(p) - level, keep=True)
        d = g(self.middle())
        self.roll(g, wide, 1, [PAINT])
        self.roll(g, -wide, -1, [PAINT])
        self.mat[(np.abs(d) < wide) & (self.mat == PAINT)] = TRIM

    def tidy(self, sag, bend=.065, longest=.16, rounds=120):
        """Merges short edges until the surface would be off by about `sag`; outlines stay where they are.
        Every round moves many vertices onto a neighbour at once, none of them close to another."""
        bent = np.zeros(len(self.v), bool)
        bent[[i for i, _ in self.bent]] = True
        banned = np.empty(0, int)
        for _ in range(rounds):
            f, count = self.f, len(self.v)
            e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
            m = np.concatenate([self.mat] * 3)
            key = np.minimum(e[:, 0], e[:, 1]) * count + np.maximum(e[:, 0], e[:, 1])
            order = np.argsort(key, kind="stable")
            key, m = key[order], m[order]
            uniq, first, times = np.unique(key, return_index=True, return_counts=True)
            a, b = uniq // count, uniq % count
            shared = self.on[a] & self.on[b]
            line = (times == 1) | (m[first] != m[np.minimum(first + 1, len(m) - 1)]) | ((shared & self.kept) != 0).any(1)
            lines = np.bincount(a[line], minlength=count) + np.bincount(b[line], minlength=count)
            u, v, along = np.concatenate([a, b]), np.concatenate([b, a]), np.concatenate([line, line])
            pairs = np.sort(u * count + v)
            gap = self.v[u] - self.v[v]
            size = np.linalg.norm(gap, axis=1)
            turn = np.linalg.norm(self.n[u] - self.n[v], axis=1)
            may = ((lines[u] == 0) | ((lines[u] == 2) & along)) & (size * turn < 8 * sag) & (size < longest) & (turn < bend)
            may &= ~np.isin(u * count + v, banned)
            u, v, size = u[may], v[may], size[may]
            if len(u) == 0:
                break
            order = np.lexsort((size, u))
            u, v, size = u[order], v[order], size[order]
            u, first = np.unique(u, return_index=True)
            to, rank = np.full(count, -1), np.full(count, np.inf)
            to[u], rank[u] = v[first], size[first] + u * 1e-9
            # Would the triangles around it still lie on the surface, and face the same way?
            face, corner = np.nonzero(to[f] >= 0)
            who = f[face, corner]
            x, y, t = f[face, (corner + 1) % 3], f[face, (corner + 2) % 3], to[f[face, corner]]
            dies = (x == t) | (y == t)
            normal = np.cross(self.v[x] - self.v[t], self.v[y] - self.v[t])
            big = np.linalg.norm(normal, axis=1)
            sides = [np.linalg.norm(self.v[p] - self.v[t], axis=1) for p in (x, y)]
            bad = (normal * self.n[t]).sum(1) < .75 * big
            bad |= (normal * self.n[x]).sum(1) < .75 * big
            for p, d in zip((x, y), sides):
                turn = np.linalg.norm(self.n[p] - self.n[t], axis=1)
                bad |= (d * turn > 8 * sag) | (d > longest) | (turn > np.maximum(bend, 1.02 * np.linalg.norm(self.n[p] - self.n[who], axis=1)))
            bad |= big < .06 * np.maximum(*sides) ** 2
            wrong = np.zeros(count, bool)
            wrong[who[bad & ~dies]] = True
            # Two vertices may only have the neighbours of their common triangles in common.
            p, q = np.divmod(pairs, count)
            has = to[p] >= 0
            p, q = p[has], q[has]
            look = to[p] * count + q
            found = pairs[np.minimum(np.searchsorted(pairs, look), len(pairs) - 1)] == look
            wrong |= (np.bincount(p[found], minlength=count) != np.bincount(who[dies], minlength=count)) & (to >= 0)
            # An outline may not cut its corners.
            ends = np.zeros((count, 3))
            for p, q in ((a[line], b[line]), (b[line], a[line])):
                np.add.at(ends, p, self.v[q])
            curve = np.flatnonzero((to >= 0) & (lines == 2))
            here, there = self.v[curve], self.v[to[curve]]
            other = ends[curve] - there
            way = there - other
            way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
            off = here - other
            wrong[curve] |= np.linalg.norm(off - (off * way).sum(1, keepdims=True) * way, axis=1) > sag * .6
            wrong[curve] |= bent[curve] & ~bent[to[curve]]
            u = np.flatnonzero((to >= 0) & wrong)
            banned = np.concatenate([banned, u * count + to[u]])
            rank[wrong] = np.inf
            near = rank.copy()
            for _ in range(2):
                wide = near.copy()
                np.minimum.at(wide, a, near[b])
                np.minimum.at(wide, b, near[a])
                near = wide
            go = np.flatnonzero(np.isfinite(rank) & (rank == near))
            if len(go) == 0:
                continue
            new = np.arange(count)
            new[go] = to[go]
            f = new[f]
            ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])
            self.f, self.mat = f[ok], self.mat[ok]
            # What was tried around a vertex that changed may work now.
            fresh = np.zeros(count, bool)
            fresh[go] = fresh[to[go]] = True
            fresh[a[fresh[b]]] = True
            fresh[b[fresh[a]]] = True
            banned = banned[~fresh[banned // count]]

    def corners(self):
        """The normal of every corner of every triangle."""
        n = self.n[self.f]
        if self.bent:
            keys = np.array([i * 16 + m for i, m in self.bent])
            order = np.argsort(keys)
            keys, vals = keys[order], np.array(list(self.bent.values()))[order]
            mine = self.f * 16 + self.mat[:, None]
            at = np.clip(np.searchsorted(keys, mine), 0, len(keys) - 1)
            hit = keys[at] == mine
            n = np.where(hit[..., None], vals[at], n)
        return n


def to_object(name, parts):
    """parts: (points, triangles, materials, corner normals)"""
    v, f, m, n, base = [], [], [], [], 0
    for pv, pf, pm, pn in parts:
        v.append(pv)
        f.append(np.asarray(pf) + base)
        m.append(np.broadcast_to(pm, len(pf)))
        n.append(np.zeros((len(pf), 3, 3)) if pn is None else pn)
        auto = pn is None
        base += len(pv)
    v, f, m, n = np.concatenate(v), np.concatenate(f), np.concatenate(m), np.concatenate(n)
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    ok = area > 1e-10
    f, m, n = f[ok], m[ok], n[ok]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    used = sorted(set(m.tolist()))
    for i in used:
        me.materials.append(bpy.data.materials.get(MATERIALS[i]) or bpy.data.materials.new(MATERIALS[i]))
    me.polygons.foreach_set("material_index", np.searchsorted(used, m))
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    if not auto:
        me.normals_split_custom_set(n.reshape(-1, 3).tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def plain(field, low, high, cell, mat, ratio=1.0):
    """A small part of its own; `mat` may be a function of the points."""
    p, q = skin(field, low, high, cell)
    p, t = thin(p, q, ratio)
    p = settle(field, p, 2)
    mats = mat(p[t].mean(1)) if callable(mat) else mat
    return p, t, mats, slope(field, p)[t]


def fine(field, low, high, cell, cuts):
    """Like `plain`, with materials that end at clean lines: `cuts` are (g, material)."""
    p, q = skin(field, low, high, cell)
    s = Shell(field, p, halves(q))
    s.mat[:] = PAINT
    for g, mat in cuts:
        s.fill(g, mat, edge=0)
    s.tidy(.0006, .3)
    return s.v, s.f, s.mat, s.corners()


def flipped(part):
    p, t, m, n = part
    return p * [1, -1, 1], np.asarray(t)[:, ::-1], m, np.asarray(n)[:, ::-1] * [1, -1, 1]


# --- outlines on the body ------------------------------------------------------------

def region(outline, how, gate):
    """Inside the outline as seen through `how`, and only where gate(p) < 0."""
    low, high = outline.min(0), outline.max(0)

    def far(p):
        a, b = how(p)
        # Points well away from the outline only need to know that they are.
        out = np.maximum(np.maximum(np.maximum(low[0] - a, a - high[0]), np.maximum(low[1] - b, b - high[1])), gate(p))
        near = out < .05
        out[near] = np.maximum(inside(outline, a[near], b[near]), gate(p)[near])
        return out
    return far


side = lambda p: (p[..., 0], p[..., 2])
above = lambda p: (p[..., 0], p[..., 1])
nose = lambda p: (np.abs(p[..., 1]) + 1.78 - p[..., 0], p[..., 2])       # round the front corner
stern = lambda p: (np.abs(p[..., 1]) + 1.78 + p[..., 0], p[..., 2])      # round the rear corner
on_side = lambda p: .42 - np.abs(p[..., 1])
in_front = lambda p: 1.0 - p[..., 0]
behind = lambda p: p[..., 0] + 1.12
high = lambda p: .70 - p[..., 2]
on_cabin = lambda p: .93 - p[..., 2]

WINDOWS = curve([(.80, .992), (.1, 1.003), (-.75, 1.018), (-1.22, 1.055), (-1.52, 1.135), (-1.46, 1.185), (-1.22, 1.238), (-.75, 1.288), (-.15, 1.300),
                 (.12, 1.285), (.42, 1.150), (.76, .998)], 3)
PANES = [rounded(o, .035) for o in (
    [(.715, 1.004), (-.168, 1.019), (-.184, 1.15), (-.172, 1.283), (-.05, 1.284), (.115, 1.264), (.385, 1.140)],
    [(-.230, 1.021), (-.70, 1.030), (-.978, 1.044), (-.985, 1.14), (-.965, 1.250), (-.70, 1.275), (-.238, 1.284), (-.246, 1.15)],
    [(-1.022, 1.047), (-1.20, 1.066), (-1.400, 1.122), (-1.385, 1.165), (-1.20, 1.218), (-1.010, 1.246), (-1.03, 1.15)])]
SCREEN = curve(mirrored([(1.015, .22), (.96, .46), (.86, .585), (.70, .580), (.40, .525), (.185, .475), (.165, .25)]), 3)
SCREEN_PANE = curve(mirrored([(.975, .22), (.92, .44), (.83, .555), (.68, .553), (.40, .500), (.215, .452), (.195, .25)]), 3)
SKYLIGHT = curve(mirrored([(.03, .20), (.0, .40), (-.10, .42), (-.95, .41), (-1.05, .39), (-1.07, .2)]), 3)
REAR = curve(mirrored([(.985, .2), (1.0, .50), (1.04, .535), (1.20, .48), (1.245, .44), (1.25, .2)]), 3)
REAR_PANE = curve(mirrored([(1.005, .2), (1.02, .475), (1.05, .505), (1.19, .455), (1.225, .42), (1.23, .2)]), 3)
HOOD = curve(mirrored([(1.695, .15), (1.665, .38), (1.56, .545), (1.36, .625), (1.05, .655), (.99, .63), (1.01, .45), (1.045, .2)]), 3)
HATCH = rounded([(-.6, .47), (.60, .47), (.655, .70), (.80, .86), (.80, 1.4), (-.6, 1.4)], .07)
FRONT_DOOR = rounded([(.665, .285), (.70, .46), (.685, .78), (.60, .95), (.60, 1.2), (-.2, 1.2), (-.2, .285)], .045)
REAR_DOOR = rounded([(-.2, .285), (-.2, 1.2), (-1.03, 1.2), (-1.03, .81), (-.905, .73), (-.78, .62), (-.695, .47), (-.655, .285)], .045)
HEADLAMP = curve([(.42, .598), (.44, .632), (.70, .690), (.98, .760), (1.26, .838), (1.30, .826), (1.17, .750), (.98, .675), (.74, .614)], 3)
LENSES = [curve(o, 3) for o in ([(.545, .628), (.555, .650), (.70, .680), (.735, .672), (.725, .640), (.70, .628)],
                                [(.775, .648), (.775, .690), (.93, .730), (.985, .728), (.955, .690), (.885, .660)])]
GLOW_LINE = curve([(.475, .602), (.470, .616), (.72, .625), (.97, .688), (1.16, .764), (1.24, .812), (1.235, .802), (1.16, .752), (.97, .676), (.73, .613)], 3)
GRILLE = curve([(-.5, .545), (.40, .553), (.44, .575), (.40, .612), (-.5, .628)], 3)
MOUTH = curve([(-.6, .285), (.50, .285), (.58, .305), (.52, .440), (.46, .458), (-.6, .458)], 3)
VENT = curve([(.66, .30), (.86, .315), (.92, .36), (.90, .47), (.86, .49), (.66, .425)], 3)
FOG = curve([(.76, .352), (.835, .366), (.835, .398), (.76, .384)], 2)
TAILLAMP = curve([(.40, .742), (.41, .775), (.62, .815), (.76, .905), (.93, .972), (1.02, .975), (.985, .900), (.86, .795), (.68, .740)], 3)
TAIL_LINE = curve([(.47, .750), (.47, .762), (.66, .775), (.82, .862), (.955, .945), (.975, .940), (.94, .895), (.83, .802), (.68, .752)], 3)
DIFFUSER = curve([(-.6, .15), (1.05, .15), (.92, .30), (.66, .375), (-.6, .375)], 3)
PLATE = rounded([(-.5, .555), (.225, .555), (.205, .68), (-.5, .68)], .022)
REFLECTOR = rounded([(.70, .400), (.93, .414), (.94, .438), (.71, .424)], .008)
FLAP = rounded([(.80, .72), (.80, .865), (.955, .855), (.955, .715)], .028)


def make_body():
    points, quads = skin(body, (-1.86, -.84, .12), (1.86, .84, 1.46), .025)
    s = Shell(body, points, halves(quads))

    for outline, how, gate in ((HEADLAMP, nose, in_front), (TAILLAMP, stern, behind), (GRILLE, nose, in_front), (FOG, nose, in_front), (VENT, nose, in_front),
                               (REFLECTOR, stern, behind), (PLATE, stern, behind)):
        near = region(outline, how, gate)
        s.finer(lambda p: near(p) - .02, .012 if outline is not VENT and outline is not PLATE else .016)
    s.finer(lambda p: region(MOUTH, nose, in_front)(p) - .008, .014)
    for x in HANDLES:
        s.finer(lambda p: np.maximum(np.hypot(p[..., 0] - x, p[..., 2] - .845) - .07, on_side(p)), .014)

    # Glass, in its black frames.
    s.fill(region(WINDOWS, side, on_side), TRIM)
    for pane in PANES:
        s.fill(region(pane, side, on_side), GLASS, edge=0)
    s.fill(region(SCREEN, above, on_cabin), TRIM)
    s.fill(region(SCREEN_PANE, above, on_cabin), GLASS, edge=0)
    s.fill(region(SKYLIGHT, above, lambda p: 1.2 - p[..., 2]), GLASS)
    across = lambda p: (p[..., 2], p[..., 1])
    s.fill(region(REAR, across, behind), TRIM)
    s.fill(region(REAR_PANE, across, behind), GLASS, edge=0)
    # A chrome line under the windows.
    frame = region(WINDOWS, side, on_side)
    top = lambda p: np.maximum(p[..., 2] - 1.02 - .15 * np.maximum(-.75 - p[..., 0], 0), on_side(p))
    s.cut(top)
    s.cut(lambda p: frame(p) - .011)
    s.mat[(frame(s.middle()) < .011) & (top(s.middle()) < 0) & (s.mat == PAINT)] = CHROME

    # The face.
    s.fill(region(HEADLAMP, nose, in_front), GLASS)
    s.fill(region(GLOW_LINE, nose, in_front), LAMP, edge=0)
    for lens in LENSES:
        s.fill(region(lens, nose, in_front), LAMP, edge=0)
    s.fill(region(GRILLE, nose, in_front), TRIM)
    s.fill(region(MOUTH, nose, in_front), TRIM)
    for height in (.335, .375, .415):
        s.fill(lambda p: np.maximum(np.abs(p[..., 2] - height) - .006, region(MOUTH, nose, in_front)(p) + .02), GLASS, edge=0)
    s.fill(region(VENT, nose, in_front), TRIM)
    s.fill(region(FOG, nose, in_front), LAMP, edge=0)

    # The back.
    s.fill(region(TAILLAMP, stern, behind), GLASS)
    s.fill(region(TAIL_LINE, stern, behind), TAIL, edge=0)
    s.fill(region(DIFFUSER, stern, behind), TRIM)
    s.fill(region(REFLECTOR, stern, behind), TAIL, edge=0)
    s.fill(region(PLATE, stern, behind), TRIM)

    # Sills, wheel arches and the gaps between the panels.
    s.fill(lambda p: p[..., 2] - .252, TRIM)
    round_arch = lambda p: np.maximum(from_wheel(p[..., 0], p[..., 2]) - ARCH, WELL - np.abs(p[..., 1]))
    s.cut(lambda p: np.maximum(from_wheel(p[..., 0], p[..., 2]) - ARCH - .009, WELL - np.abs(p[..., 1])), keep=True)
    s.cut(round_arch)
    s.roll(round_arch, 0, 1, [PAINT, TRIM], 1.2)
    for door in (FRONT_DOOR, REAR_DOOR):
        s.gap(region(door, side, lambda p: np.maximum(top(p), -frame(p))))        # up to the window
    s.gap(region(HOOD, above, high))
    s.gap(region(HATCH, stern, lambda p: p[..., 0] + 1.36))
    s.gap(region(FLAP, side, lambda p: np.maximum(on_side(p), -p[..., 1])), .003, .004)
    for x in HANDLES:                     # hollows behind the door handles
        s.fill(lambda p: np.maximum(np.hypot((p[..., 0] - x) / 2.1, p[..., 2] - .845) - .026, on_side(p)), TRIM, edge=.005)

    gone = round_arch(s.middle()) < 0
    s.f, s.mat = s.f[~gone], s.mat[~gone]
    before = len(s.f)
    s.tidy(.0006)
    print("tidied", before, "->", len(s.f))
    loose = hood_from(s)
    parts = [(s.v, s.f, s.mat, s.corners()), *wells(s)]
    parts += handles() + mirrors() + spoiler() + badges() + fin()
    return to_object("Body", parts), loose


def wells(s):
    """The insides of the wheel arches: from the cut edge inwards, and a wall."""
    e = np.concatenate([s.f[:, [0, 1]], s.f[:, [1, 2]], s.f[:, [2, 0]]])
    key = np.sort(e, 1)
    _, first, count = np.unique(key, axis=0, return_index=True, return_counts=True)
    e = e[first[count == 1]]
    r = from_wheel(s.v[:, 0], s.v[:, 2])
    e = e[(np.abs(r[e] - ARCH) < 3e-3).all(1)]
    v, f, n = [], [], []
    for a, b in s.v[e]:
        if math.hypot(a[0] - b[0], a[2] - b[2]) < 1e-5:
            continue
        flat = lambda p: np.array([p[0], math.copysign(WELL, p[1]), p[2]])
        hub = np.array([math.copysign(AXLE, a[0]), math.copysign(WELL, a[1]), .19])
        out = np.array([0, math.copysign(1, a[1]), 0])
        inward = lambda p: np.array([hub[0] - p[0], 0, RADIUS - p[2]]) / ARCH
        i = len(v)
        v += [a, b, flat(b), flat(a), flat(a), flat(b), hub]
        f += [(i + 1, i, i + 3), (i + 1, i + 3, i + 2), (i + 5, i + 4, i + 6)]
        n += [[inward(b), inward(a), inward(a)], [inward(b), inward(a), inward(b)], [out] * 3]
    v, f, n = np.array(v), np.array(f), np.array(n)
    facing = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    turn = (facing * n.mean(1)).sum(1) < 0
    f[turn], n[turn] = f[turn][:, ::-1], n[turn][:, ::-1]
    return [(v, f, TRIM, n)]


def box(p, at, half, soft, turn=0.0):
    """Distance to a box with round edges, tilted about y."""
    q = p - np.array(at)
    c, k = math.cos(turn), math.sin(turn)
    q = np.stack([q[..., 0] * c + q[..., 2] * k, q[..., 1], q[..., 2] * c - q[..., 0] * k], -1)
    d = np.abs(q) - (np.array(half) - soft)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - soft


def on_paint(x, z):
    """How far out the side of the body is."""
    y = np.linspace(.3, .85, 1101)
    f = body(np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1))
    return float(y[np.argmax(f > 0)])


def handles():
    made = []
    for x in HANDLES:
        y = on_paint(x, .845)
        shape = lambda p: either(box(p, (x, y + .016, .845), (.062, .0075, .0125), .007),
                                 box(p, (x + .045, y + .004, .845), (.012, .014, .009), .005), .008)
        part = plain(shape, (x - .08, y - .02, .82), (x + .08, y + .035, .87), .0052, CHROME, .45)
        made += [part, flipped(part)]
    return made


def mirrors():
    def shape(p):
        q = (p - np.array((.665, .832, 1.045))) / np.array((.062, .098, .060))
        fat = (np.abs(q) ** 2.7).sum(-1) ** (1 / 2.7)
        shell = both((fat - 1) * .062, -(p[..., 0] - .628 + .10 * (p[..., 1] - .83)), .016)       # flat toward the driver
        arm = box(p, (.675, .715, 1.0), (.034, .085, .014), .012)
        return either(shell, arm, .03)

    glass = lambda p: np.maximum(np.hypot((p[..., 1] - .832) / .080, (p[..., 2] - 1.047) / .044) * .05 - .05, p[..., 0] - .645 + .10 * (p[..., 1] - .83))
    part = fine(shape, (.58, .62, .96), (.75, .95, 1.13), .0082, [(lambda p: p[..., 2] - 1.018, TRIM), (glass, CHROME)])
    return [part, flipped(part)]


def spoiler():
    def shape(p):
        y = np.abs(p[..., 1])
        q = np.stack([p[..., 0] - .10 * y * y, p[..., 1], p[..., 2] + .16 * y * y + .55 * np.maximum(y - .30, 0) ** 2], -1)
        return box(q, (-1.475, 0, 1.309), (.125, .50, .020), .017, .20)

    lamp = lambda p: np.maximum(np.abs(p[..., 1]) - .17, np.maximum(p[..., 0] + 1.588 - .10 * p[..., 1] ** 2, np.abs(p[..., 2] + .16 * p[..., 1] ** 2 - 1.282) - .009))
    return [fine(shape, (-1.68, -.56, 1.14), (-1.32, .56, 1.38), .0125, [(lamp, TAIL)])]


def fin():
    swept = lambda p: p + np.stack([.75 * (p[..., 2] - 1.335), 0 * p[..., 0], 0 * p[..., 0]], -1)
    shape = lambda p: both(np.linalg.norm((swept(p) - np.array((-1.15, 0, 1.335))) / np.array((.080, .016, .080)), axis=-1) * .02 - .02,
                           -(p[..., 0] + 1.212 + .25 * (p[..., 2] - 1.335)), .006)
    return [plain(shape, (-1.27, -.03, 1.31), (-1.06, .03, 1.43), .0062, PAINT, .6)]


def badges():
    """The gold bow tie, front and back."""
    out = np.array([(-.082, -.0155), (-.029, -.0155), (-.024, -.034), (.036, -.034), (.031, -.0155), (.092, -.0155),
                    (.082, .0155), (.029, .0155), (.024, .034), (-.036, .034), (-.031, .0155), (-.092, .0155)])
    made = []
    for end, z in ((1, .587), (-1, .862)):
        x = np.linspace(1.2, 1.9, 2801) * end
        f = body(np.stack([x, 0 * x, np.full_like(x, z)], -1))
        spot = np.array([x[np.argmax(f > 0)], 0, z])
        front = slope(body, spot[None])[0]
        across = np.array([0, end, 0.])
        up = np.cross(front, across)
        at = lambda ring, lift: spot + front * lift + ring[:, :1] * across + ring[:, 1:] * up
        inner = out * [.93, .80]
        v = np.concatenate([at(out, -.01), at(out, .006), at(inner, .012), [spot + front * .012]])
        k = len(out)
        f = []
        for i in range(k):
            j = (i + 1) % k
            for a in (0, k):
                f += [(a + i, a + j, a + k + j), (a + i, a + k + j, a + k + i)]
            f.append((2 * k + i, 2 * k + j, 3 * k))
        f = np.array(f)
        n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        made.append((v, f, BADGE, np.repeat(n[:, None], 3, 1)))
    return made


def hood_from(s):
    """The hood on its own, a little thicker, lying flat around the middle."""
    g = region(HOOD, above, high)
    pick = (g(s.middle()) < -.0045) & (s.mat == PAINT)
    f, n = s.f[pick], s.corners()[pick]
    used, small = np.unique(f, return_inverse=True)
    f = small.reshape(-1, 3)
    v, k = s.v[used], len(used)
    below = v - s.n[used] * .016
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    _, first, count = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True)
    rim = e[first[count == 1]]
    wall = np.concatenate([np.stack([rim[:, 1], rim[:, 0], rim[:, 0] + k], 1), np.stack([rim[:, 1], rim[:, 0] + k, rim[:, 1] + k], 1)])
    both_v = np.concatenate([v, below])
    wall_n = np.cross(both_v[wall[:, 1]] - both_v[wall[:, 0]], both_v[wall[:, 2]] - both_v[wall[:, 0]])
    wall_n /= np.maximum(np.linalg.norm(wall_n, axis=1, keepdims=True), 1e-12)
    middle = (v.max(0) + v.min(0)) / 2
    lean = math.atan2(.23, .66)
    turn = np.array([[math.cos(lean), 0, -math.sin(lean)], [0, 1, 0], [math.sin(lean), 0, math.cos(lean)]])
    place = lambda p: (p - middle) @ turn.T
    return to_object("Hood", [(place(v), f, PAINT, n @ turn.T),
                              (place(both_v), wall, PAINT, np.repeat(wall_n[:, None], 3, 1) @ turn.T),
                              (place(both_v), f[:, ::-1] + k, TRIM, -s.n[used][f[:, ::-1]] @ turn.T)])


# --- the wheel -----------------------------------------------------------------------

def lathe(profile, mat, around=56):
    """Turns (radius, y) points about the y axis; the outside of the car is +y."""
    p = np.array(profile, float)
    a = np.arange(around) * 2 * math.pi / around
    v = np.stack([np.outer(np.cos(a), p[:, 0]), np.broadcast_to(p[:, 1], (around, len(p))), np.outer(np.sin(a), p[:, 0])], -1).reshape(-1, 3)
    f = []
    for i in range(around):
        for j in range(len(p) - 1):
            q = [i * len(p) + j, i * len(p) + j + 1, (i + 1) % around * len(p) + j + 1, (i + 1) % around * len(p) + j]
            f += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    return v, np.array(f), mat


def spoke(turn, lean):
    """One bar from the hub to the rim, hollow toward the middle, with bevelled edges."""
    rows = []
    for t in np.linspace(0, 1, 9):
        r = .040 + .170 * t
        half = .0165 - .0055 * math.sin(math.pi * min(t * 1.1, 1))
        face = .062 + .020 * t ** 2 - .010 * math.sin(math.pi * t)
        shift = lean * (.010 + .020 * t)
        deep = .034 - .010 * t
        ring = [(-half, face - deep), (-half, face - .006), (-half + .005, face), (half - .005, face), (half, face - .006), (half, face - deep)]
        rows.append([(r, y, a + shift) for a, y in ring])
    v = np.array(rows).reshape(-1, 3)
    c, k = math.cos(turn), math.sin(turn)
    v = np.stack([v[:, 0] * c - v[:, 2] * k, v[:, 1], v[:, 0] * k + v[:, 2] * c], -1)
    f = []
    for i in range(8):
        for j in range(5):
            a = i * 6 + j
            f += [(a, a + 6, a + 7), (a, a + 7, a + 1)]
    return v, np.array(f), ALLOY


def make_wheel():
    w = .092
    tyre = [(.206, w - .016), (.214, w - .006), (.228, w), (.250, w + .003), (.272, w + .001), (.290, w - .007), (.302, w - .018), (.308, w - .030)]
    for y in (.040, 0, -.040):
        tyre += [(.310, y + .0045), (.303, y + .003), (.303, y - .003), (.310, y - .0045)]
    tyre += [(.308, -w + .030), (.302, -w + .018), (.290, -w + .007), (.25, -w), (.206, -w + .016)]
    rim = [(.196, .030), (.198, w - .020), (.203, w - .010), (.210, w - .006), (.216, w - .008), (.217, w - .016), (.214, w - .024)]
    disc = [(0.02, .012), (.148, .012), (.152, .009), (.152, -.004)]
    pit = [(.0, -.012), (.196, -.012), (.1965, .031)]
    hub = [(.0, .073), (.020, .073), (.026, .070), (.029, .062), (.046, .058), (.054, .050), (.056, .02)]
    parts = [lathe(tyre, RUBBER, 52), lathe(rim, ALLOY, 52), lathe(disc, CHROME, 32), lathe(pit, TRIM, 32), lathe(hub, ALLOY, 30)]
    for i in range(5):
        a = i * 2 * math.pi / 5 + math.pi / 2
        parts += [spoke(a - .13, -1), spoke(a + .13, 1)]
        v, f, _ = lathe([(0, .066), (.0052, .066), (.0068, .063), (.0068, .05)], CHROME, 8)
        parts.append((v + [.038 * math.cos(a + math.pi / 5), 0, .038 * math.sin(a + math.pi / 5)], f, CHROME))
    v, f, _ = lathe([(0, .0755), (.016, .0755), (.0175, .073)], BADGE, 24)
    parts.append((v, f, BADGE))
    done = []
    for v, f, m in parts:
        n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        out = v[f].mean(1) * [1, 0, 1] if m == RUBBER else np.array([0, 1, 0])
        done.append((v, f[:, ::-1] if (n * out).sum() < 0 else f, m, None))
    ob = to_object("Wheel", done)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-6)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    ob.select_set(False)
    return ob


# --- shade, files and pictures -------------------------------------------------------

def shade(ob, samples=384, reach=.35, darkest=.25):
    """Bakes how much of the sky every point sees into the vertex colours."""
    scene = bpy.context.scene
    scene.render.engine, scene.cycles.samples = "CYCLES", samples
    scene.world = scene.world or bpy.data.worlds.new("World")
    scene.world.light_settings.distance = reach
    me = ob.data
    raw = me.color_attributes.new("raw", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = raw
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    scene.render.bake.target = "VERTEX_COLORS"
    bpy.ops.object.bake(type="AO")
    c = np.empty(len(me.loops) * 4)
    me.color_attributes["raw"].data.foreach_get("color", c)
    at = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", at)
    seen = np.bincount(at, c[::4], len(me.vertices)) / np.maximum(np.bincount(at, minlength=len(me.vertices)), 1)
    seen = darkest + (1 - darkest) * np.clip(seen, 0, 1)
    me.color_attributes.remove(me.color_attributes["raw"])
    col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    col.data.foreach_set("color", np.stack([seen, seen, seen, np.ones_like(seen)], 1).ravel())
    me.color_attributes.active_color = col
    me.color_attributes.render_color_index = 0


def write(ob, name):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / name), export_format="GLB", export_yup=True, use_selection=True, export_vertex_color="ACTIVE",
                              export_all_vertex_colors=False, export_materials="EXPORT", export_image_format="NONE", export_animations=False)
    print(name, "triangles", len(ob.data.polygons), "surfaces", len(ob.data.materials))


LOOK = {"paint": ((.42, .008, .012), .1, .22), "glass": ((.006, .008, .012), 0, .06), "trim": ((.018, .018, .02), 0, .6), "chrome": ((.75, .77, .8), 1, .15),
        "lamp": ((1, .97, .88), 0, .3), "tail": ((1, .03, .02), 0, .3), "badge": ((.9, .55, .1), 1, .25), "rubber": ((.02, .02, .022), 0, .85), "alloy": ((.5, .52, .55), .9, .3)}


def pictures(folder, views):
    for name, (colour, metal, rough) in LOOK.items():
        mat = bpy.data.materials.get(name)
        if not mat:
            continue
        mat.use_nodes = True
        mat.use_backface_culling = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        b = nodes["Principled BSDF"]
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rough
        col, mix = nodes.new("ShaderNodeVertexColor"), nodes.new("ShaderNodeMix")
        col.layer_name = "Col"
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        mix.inputs[6].default_value = (*colour, 1)
        links.new(col.outputs[0], mix.inputs[7])
        links.new(mix.outputs[2], b.inputs["Base Color"])
        if name in ("lamp", "tail"):
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*colour, 1), 1.6
    scene = bpy.context.scene
    world = scene.world
    world.use_nodes = True
    n, l = world.node_tree.nodes, world.node_tree.links
    geo, ramp, sep = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeSeparateXYZ")
    fit = n.new("ShaderNodeMapRange")
    fit.inputs[1].default_value = -1
    l.new(geo.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs[2], fit.inputs[0])
    l.new(fit.outputs[0], ramp.inputs[0])
    l.new(ramp.outputs[0], n["Background"].inputs[0])
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[0].position = (.10, .10, .11, 1), .49
    ramp.color_ramp.elements[1].color, ramp.color_ramp.elements[1].position = (.9, .95, 1.1, 1), .56
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 2.2, .15, (.7, .35, .4)
    bpy.context.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=60)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 24
    scene.eevee.use_raytracing = True
    scene.render.resolution_x, scene.render.resolution_y = 1100, 640
    scene.view_settings.view_transform = "Standard"
    for name, eye, aim, lens in (("side", (0, -9, .9), (0, 0, .66), 82), ("front", (5.2, -4.6, 1.7), (.1, 0, .6), 62), ("back", (-5.0, -4.6, 1.9), (-.1, 0, .62), 62),
                                 ("grille", (3.0, -.9, .95), (1.7, -.35, .6), 75), ("nose", (7, -.6, 1.0), (0, 0, .68), 90), ("face", (3.3, -2.3, 1.0), (1.4, -.35, .6), 60), ("wheel", (1.9, -2.6, .7), (.9, -.6, .55), 62),
                                 ("top", (2.2, -3.0, 4.6), (0, 0, .8), 50), ("tail", (-3.4, -2.2, 1.1), (-1.4, -.3, .78), 55)):
        if views and name not in views:
            continue
        cam.location, cam.data.lens = eye, lens
        cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = f"{folder}/{name}.png"
        bpy.ops.render.render(write_still=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    folder = next((a[5:] for a in args if a.startswith("look=")), "")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        prefs.refresh_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            break
    began = time.time()
    said = lambda what: print(f"{time.time() - began:6.1f}s {what}", flush=True)
    car, hood = make_body()
    said("body")
    print("lettering at", max(on_paint(x, z) for x in np.linspace(-.15, .55, 8) for z in (.40, .46, .52)))
    wheel = make_wheel()
    said("wheel")
    hood.hide_render = True
    shade(wheel)
    for x in (AXLE, -AXLE):
        for y in (TRACK, -TRACK):
            ob = bpy.data.objects.new("Turning", wheel.data)
            ob.matrix_world = Matrix.Translation((x, y, RADIUS)) @ Matrix.Rotation(0 if y > 0 else math.pi, 4, "Z")
            bpy.context.collection.objects.link(ob)
    wheel.hide_render = True
    shade(car)
    hood.hide_render = False
    car.hide_render = True
    shade(hood)
    said("shade")
    if "only" not in args:
        write(car, "body.glb")
        write(wheel, "wheel.glb")
        write(hood, "hood.glb")
    car.hide_render, hood.hide_render = False, True
    if folder:
        pictures(folder, next((a[6:].split(",") for a in args if a.startswith("views=")), []))


main()
