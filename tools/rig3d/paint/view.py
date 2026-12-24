"""The camera the artist's front view was "taken" with, and a z-buffer."""
import struct
import zlib

import numpy as np
from scipy import ndimage
from scipy.optimize import minimize


def save_png(path, image):
    image = np.asarray(image)[..., :3].astype(np.uint8)
    h, w = image.shape[:2]
    raw = np.concatenate([np.zeros((h, 1), np.uint8), image.reshape(h, -1)], 1).tobytes()
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def project(cam, p):
    """Model points to picture points (x to the right, y down) and depth."""
    f, far, high, cx, cy = cam
    d = far - p[..., 2]
    return np.stack([cx + f * p[..., 0] / d, cy - f * (p[..., 1] - high) / d], -1), d


def cover(uv, size, step=.5):
    """Pixels of triangles given in pixel units: (triangle, x, y, weights), for
    every pixel centre inside, big triangles one by one and small ones in bulk."""
    w, h = size
    lo = np.clip(np.floor(uv.min(1) - .5), 0, [w - 1, h - 1]).astype(int)
    hi = np.clip(np.ceil(uv.max(1) - .5), 0, [w - 1, h - 1]).astype(int)
    span = hi - lo + 1
    count = span[:, 0] * span[:, 1]
    out = []
    order = np.argsort(count)
    start = 0
    while start < len(order):
        total = np.cumsum(count[order[start:start + 200000]])
        n = max(int(np.searchsorted(total, 6_000_000)), 1)
        t = order[start:start + n]
        start += n
        tri = np.repeat(t, count[t])
        k = np.arange(len(tri)) - np.repeat(np.concatenate([[0], np.cumsum(count[t])[:-1]]), count[t])
        x, y = lo[tri, 0] + k % span[tri, 0], lo[tri, 1] + k // span[tri, 0]
        p = np.stack([x + .5, y + .5], -1)
        a, b, c = uv[tri, 0], uv[tri, 1], uv[tri, 2]
        area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        area = np.where(np.abs(area) < 1e-12, 1e-12, area)
        wb = ((p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / area
        wc = ((b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[:, 0] - a[:, 0])) / area
        weight = np.stack([1 - wb - wc, wb, wc], -1)
        inside = (weight > -1e-4).all(1)
        out.append((tri[inside], x[inside], y[inside], weight[inside]))
    return [np.concatenate(part) for part in zip(*out)]


def z_buffer(cam, tris, size):
    """Per pixel of the picture: nearest triangle (or -1), its weights and depth."""
    uv, d = project(cam, tris)
    t, x, y, w = cover(uv, size)
    depth = (w * d[t]).sum(1)
    order = np.argsort(-depth)                                # the nearest is written last
    t, x, y, w, depth = t[order], x[order], y[order], w[order], depth[order]
    who = np.full((size[1], size[0]), -1)
    near = np.full((size[1], size[0]), np.inf)
    share = np.zeros((size[1], size[0], 3), np.float32)
    who[y, x], near[y, x], share[y, x] = t, depth, w
    return who, share, near


def fit_camera(tris, solid):
    """Finds the camera whose outline of the model covers the drawn figure best."""
    h, w = solid.shape
    small = 6
    target = ndimage.zoom(solid[:h // small * small, :w // small * small].reshape(h // small, small, w // small, small).mean((1, 3)), 1) > .5
    rng = np.random.default_rng(1)
    area = np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    pick = rng.choice(len(tris), 250000, p=area / area.sum())
    r = rng.random((len(pick), 2))
    r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r)
    points = tris[pick, 0] + (tris[pick, 1] - tris[pick, 0]) * r[:, :1] + (tris[pick, 2] - tris[pick, 0]) * r[:, 1:]
    distance = ndimage.distance_transform_edt(~target) + ndimage.distance_transform_edt(target)
    ys, xs = np.where(solid)
    tall = ys.max() - ys.min()

    def loss(q):
        cam = unpack(q)
        uv, _ = project(cam, points)
        i = np.floor(uv / small).astype(int)
        ok = (i >= 0).all(1) & (i[:, 0] < target.shape[1]) & (i[:, 1] < target.shape[0])
        mask = np.zeros(target.shape, bool)
        mask[i[ok, 1], i[ok, 0]] = True
        mask = ndimage.binary_closing(mask)
        return (distance * (mask != target)).sum() / target.sum() + (~ok).mean()

    def unpack(q):
        far = 1 / max(q[1], 1e-3)
        return (tall * far * q[0], far, q[2], w / 2 + q[3] * 100, ys.min() + tall * (1 - q[2]) + q[4] * 100)

    best = None
    for near in (.12, .3, .5):
        q = minimize(loss, [1, near, .55, 0, 0], method="Nelder-Mead", options=dict(maxiter=500, xatol=1e-4, fatol=1e-6,
                     initial_simplex=np.array([1, near, .55, 0, 0]) + np.vstack([np.zeros(5), np.diag([.03, .12, .15, .1, .1])])))
        if best is None or q.fun < best.fun:
            best = q
    return unpack(best.x), best.fun
