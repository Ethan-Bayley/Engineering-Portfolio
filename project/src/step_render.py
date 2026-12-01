"""Line-drawing renders of a STEP assembly, in the portfolio's look: black outlines on white, chosen parts filled yellow.

    python project/src/step_render.py <file.step> <out_dir> <views.json>

Needs: pip install cadquery-ocp numba numpy pillow (the PC has no OpenGL, so this is a small software z-buffer).
Lines are drawn where the part changes, where the depth jumps and where the surface folds by more than CREASE degrees.
Next to each PNG it writes <name>.json: for every highlighted or tagged part group, where it shows in the picture as
fractions of width and height (a point inside the group's visible pixels), so callouts can point at it.

views.json: {"name": {"az": deg, "el": deg, "highlight": {"group": [name substrings]}, "tags": {...},
              "hide": [name substrings], "explode": {"group": [dx, dy, dz]}, "px": 2400}}
"""
import json
import math
import sys
from pathlib import Path

import numba
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from step_parts import load  # noqa: E402

YELLOW = (245, 230, 96)          # #F5E660, the portfolio's one yellow
INK = (23, 22, 22)
CREASE = 35                      # degrees
SS = 3                           # supersampling


@numba.njit(cache=True)
def _raster(v, ids, w, h, zbuf, ibuf, nbuf, nrm):
    for t in range(v.shape[0]):
        x0, y0, z0 = v[t, 0]
        x1, y1, z1 = v[t, 1]
        x2, y2, z2 = v[t, 2]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        minx = max(int(math.floor(min(x0, x1, x2))), 0)
        maxx = min(int(math.ceil(max(x0, x1, x2))), w - 1)
        miny = max(int(math.floor(min(y0, y1, y2))), 0)
        maxy = min(int(math.ceil(max(y0, y1, y2))), h - 1)
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                cx = px + 0.5
                cy = py + 0.5
                w0 = ((x1 - cx) * (y2 - cy) - (x2 - cx) * (y1 - cy)) / area
                w1 = ((x2 - cx) * (y0 - cy) - (x0 - cx) * (y2 - cy)) / area
                w2 = 1.0 - w0 - w1
                if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6:
                    continue
                z = w0 * z0 + w1 * z1 + w2 * z2
                if z < zbuf[py, px]:
                    zbuf[py, px] = z
                    ibuf[py, px] = ids[t]
                    nbuf[py, px, 0] = nrm[t, 0]
                    nbuf[py, px, 1] = nrm[t, 1]
                    nbuf[py, px, 2] = nrm[t, 2]


def _rot(az, el):
    a, e = math.radians(az), math.radians(el)
    rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, math.cos(e), -math.sin(e)], [0, math.sin(e), math.cos(e)]])
    # camera looks along +y after rotation; screen x = world x', screen y = -z'
    return rx @ rz


def render(parts, out, az=35, el=25, highlight=None, tags=None, hide=(), explode=None, px=2400, up="z", pad=0.03,
           xray=None):
    """xray: {group: [names]} drawn yellow on top of everything, as if seen through the parts in front (user,
    2026-11-29: the GT2 belt between the counter rollers should show through the rollers)."""
    highlight, tags, explode, xray = highlight or {}, tags or {}, explode or {}, xray or {}

    def match(p, keys):
        """A key is a name substring, optionally with a centroid test: "Part 88|x<100" (mm, assembly frame)."""
        full = " / ".join(p.path).lower()
        c = p.tris.reshape(-1, 3).mean(0)
        for k in keys:
            name, _, cond = k.partition("|")
            if name.startswith("="):                      # "=Part 1": exact part name, not "Part 10"
                if p.name.lower() != name[1:].lower():
                    continue
            elif name.lower() not in full:
                continue
            if cond:
                ax, op, val = cond[0], cond[1], float(cond[2:])
                v = c["xyz".index(ax)]
                if (op == "<" and v >= val) or (op == ">" and v <= val):
                    continue
            return True
        return False

    keep = [p for p in parts if not match(p, hide)] if hide else list(parts)
    groups = {g: i + 1 for i, g in enumerate(highlight)}
    group_of = np.zeros(len(keep) + 1, np.int32)
    members = {g: [] for g in list(highlight) + list(tags) + list(xray)}
    xray_ids = []
    tris, ids = [], []
    for k, p in enumerate(keep, start=1):
        t = p.tris.copy()
        for g, d in explode.items():
            if match(p, [g] if isinstance(g, str) else g):
                t += np.array(d, float)
        for g, keys in highlight.items():
            if match(p, keys):
                group_of[k] = groups[g]
                break
        for g, keys in list(highlight.items()) + list(tags.items()) + list(xray.items()):
            if match(p, keys):
                members[g].append(k)
        if any(match(p, keys) for keys in xray.values()):
            xray_ids.append(k)
        tris.append(t)
        ids.append(np.full(len(t), k, np.int32))
    tris = np.concatenate(tris)
    ids = np.concatenate(ids)
    if up == "y":
        tris = tris[..., [0, 2, 1]] * np.array([1, -1, 1])
    r = _rot(az, el)
    v = tris @ r.T                                    # x right, y into screen, z up
    nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    pts = v.reshape(-1, 3)
    lo, hi = pts.min(0), pts.max(0)
    span = max(hi[0] - lo[0], hi[2] - lo[2])
    W = px * SS
    s = W * (1 - 2 * pad) / span
    Wd = int(round((hi[0] - lo[0]) * s + 2 * pad * W))
    Hd = int(round((hi[2] - lo[2]) * s + 2 * pad * W))
    scr = np.empty_like(v)
    scr[..., 0] = (v[..., 0] - lo[0]) * s + pad * W
    scr[..., 1] = (hi[2] - v[..., 2]) * s + pad * W
    scr[..., 2] = v[..., 1]
    zbuf = np.full((Hd, Wd), np.inf)
    ibuf = np.zeros((Hd, Wd), np.int32)
    nbuf = np.zeros((Hd, Wd, 3))
    _raster(scr.astype(np.float64), ids, Wd, Hd, zbuf, ibuf, nbuf, nrm.astype(np.float64))

    jump = 0.012 * span
    cos_c = math.cos(math.radians(CREASE))

    def edges(zbuf, ibuf, nbuf):
        """Lines where the part changes, the depth jumps or the surface folds."""
        edge = np.zeros((Hd, Wd), bool)
        zf = np.where(np.isfinite(zbuf), zbuf, 1e9)
        for dy, dx in ((0, 1), (1, 0)):
            a, b = (slice(None, Hd - dy), slice(None, Wd - dx)), (slice(dy, None), slice(dx, None))
            e = (ibuf[a] != ibuf[b]) | (np.abs(zf[a] - zf[b]) > jump) | \
                ((ibuf[a] > 0) & ((nbuf[a] * nbuf[b]).sum(-1) < cos_c))
            edge[a] |= e
        return np.array(Image.fromarray(edge.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0

    edge = edges(zbuf, ibuf, nbuf)

    img = np.full((Hd, Wd, 3), 255, np.uint8)
    grp = group_of[ibuf]  # noqa
    for g in highlight:
        m = grp == groups[g]
        shade = 0.82 + 0.18 * np.abs(nbuf[..., 1])           # faces towards us a little brighter
        for c in range(3):
            img[..., c][m] = np.clip(YELLOW[c] * shade[m] + (255 - YELLOW[c]) * 0.0, 0, 255).astype(np.uint8)
    img[edge] = INK
    if xray_ids:                                      # second pass: the x-ray parts alone, painted on top
        sel = np.isin(ids, xray_ids)
        zb2 = np.full((Hd, Wd), np.inf)
        ib2 = np.zeros((Hd, Wd), np.int32)
        nb2 = np.zeros((Hd, Wd, 3))
        _raster(scr[sel].astype(np.float64), ids[sel], Wd, Hd, zb2, ib2, nb2, nrm[sel].astype(np.float64))
        m2 = ib2 > 0
        shade = 0.82 + 0.18 * np.abs(nb2[..., 1])
        for c in range(3):
            img[..., c][m2] = np.clip(YELLOW[c] * shade[m2], 0, 255).astype(np.uint8)
        img[edges(zb2, ib2, nb2)] = INK
        ibuf = np.where(m2, ib2, ibuf)
    # crop to the drawing plus a small margin, so the picture fills its place on the page
    ys_, xs_ = np.nonzero((img < 250).any(-1))
    m = int(0.012 * max(Wd, Hd))
    x0, x1 = max(xs_.min() - m, 0), min(xs_.max() + m, Wd)
    y0, y1 = max(ys_.min() - m, 0), min(ys_.max() + m, Hd)
    x0, y0 = x0 - x0 % SS, y0 - y0 % SS
    img, ibuf, grp = img[y0:y1, x0:x1], ibuf[y0:y1, x0:x1], grp[y0:y1, x0:x1]
    Hd, Wd = img.shape[:2]
    im = Image.fromarray(img).resize((Wd // SS, Hd // SS), Image.LANCZOS)
    out = Path(out)
    im.save(out)

    # where each group shows: the visible pixel nearest the group's visible centroid, as fractions
    anchors = {}
    for g, ks in members.items():
        ys, xs = np.nonzero(np.isin(ibuf, ks))
        if len(xs):
            cx, cy = xs.mean(), ys.mean()
            k = np.argmin((xs - cx) ** 2 + (ys - cy) ** 2)
            anchors[g] = [round(float(xs[k]) / Wd, 3), round(float(ys[k]) / Hd, 3)]
    out.with_suffix(".json").write_text(json.dumps(anchors, indent=1))
    return im.size, anchors


if __name__ == "__main__":
    step, out_dir, views = sys.argv[1], Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text())
    out_dir.mkdir(parents=True, exist_ok=True)
    parts = load(step)
    only = sys.argv[4:]
    for name, cfg in views.items():
        if only and name not in only:
            continue
        print(name, *render(parts, out_dir / f"{name}.png", **cfg))
