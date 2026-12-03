"""Character select portraits from the user's images (PNG/WebP/JPG with a transparent background).

    blender -b --factory-startup --python tools/blender/portrait.py -- <crop.json> <out dir> [<reference.png> ...]

crop.json: {"<name>": {"src": "<image, relative to crop.json>", "center": [x, y], "size": s,
"flip": false, "free_above": 40}} with x, y, s in pixels of the image (y down): the square of side
s around the face. Writes <out dir>/<name>.png (148x148 RGBA, upside down: ui_mod.py portrait
takes it as it is), <name>_preview.png (upright) and sheet.jpg (every portrait and the references
over a dark background, four per row, then all again with the window drawn).

The character select draws each icon in a window (a light box with a blue border): the game's
icons are cut along its sides and bottom, and only the head goes out of it at the top. WINDOW is
that box in the 148x148 icon, measured on the 56 icons of the game (most common left, right and
bottom edge of their opaque pixels); above free_above (y, default 40) nothing is cut. When the
square cuts the picture at the top (a sword, raised arms, the image's own edge), "cut_top": true
cuts it along the top of the box instead, so the cut is the frame's: keep the head below it.
"""
import json
import os
import sys

import bpy
import numpy as np

SIZE = 148
# (x, y) of the window's edges, y down: left side, right side, bottom.
LEFT = ((16.0, 70.0), (20.5, 125.0))
RIGHT = ((131.5, 82.0), (128.5, 125.0))
BOTTOM = ((20.0, 127.5), (128.0, 125.5))
# Top of the box (inner side of its border), measured on a screenshot of the character select.
TOP = ((16.0, 19.5), (132.0, 19.0))


def load(path):
    im = bpy.data.images.load(os.path.abspath(path))
    w, h = im.size
    return np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # y down


def save(a, path, fmt='PNG'):
    h, w = a.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    im.pixels[:] = np.ascontiguousarray(a[::-1]).ravel()
    im.filepath_raw = os.path.abspath(path)
    im.file_format = fmt
    im.save()


def crop(a, cx, cy, s):
    """The square of side s around (cx, cy), resampled to SIZE x SIZE by area (premultiplied)."""
    h, w = a.shape[:2]
    pre = a.copy()
    pre[..., :3] *= pre[..., 3:]
    out = np.zeros((SIZE, SIZE, 4), np.float32)
    x0, y0 = cx - s / 2, cy - s / 2
    k = s / SIZE
    sub = 4  # supersampling per output pixel
    offs = (np.arange(sub) + 0.5) / sub
    for dy in offs:
        for dx in offs:
            xs = np.floor(x0 + (np.arange(SIZE) + dx) * k).astype(int)
            ys = np.floor(y0 + (np.arange(SIZE) + dy) * k).astype(int)
            valid = (xs[None, :] >= 0) & (xs[None, :] < w) & (ys[:, None] >= 0) & (ys[:, None] < h)
            px = pre[np.clip(ys, 0, h - 1)[:, None], np.clip(xs, 0, w - 1)[None, :]]
            out += px * valid[..., None]
    out /= sub * sub
    rgb = np.where(out[..., 3:] > 1e-4, out[..., :3] / np.maximum(out[..., 3:], 1e-4), 0)
    return np.concatenate([rgb, out[..., 3:]], axis=2)


def line_x(edge, y):
    (xa, ya), (xb, yb) = edge
    return xa + (xb - xa) * (y - ya) / (yb - ya)


def line_y(edge, x):
    (xa, ya), (xb, yb) = edge
    return ya + (yb - ya) * (x - xa) / (xb - xa)


def window(free_above, cut_top=False):
    """Coverage (0-1) of the window, open above y = free_above (closed along TOP with cut_top)."""
    sub = 4
    offs = (np.arange(sub) + 0.5) / sub
    m = np.zeros((SIZE, SIZE), np.float32)
    for dy in offs:
        for dx in offs:
            y = (np.arange(SIZE) + dy)[:, None]
            x = (np.arange(SIZE) + dx)[None, :]
            inside = (x >= line_x(LEFT, y)) & (x <= line_x(RIGHT, y))
            if cut_top:
                inside &= y >= line_y(TOP, x)
            else:
                inside |= y < free_above
            inside &= y <= line_y(BOTTOM, x)
            m += inside
    return m / (sub * sub)


def draw_window(rgb):
    """The window's outline in blue on a preview."""
    out = rgb.copy()
    for t in np.linspace(0, 1, 400):
        for edge in (LEFT, RIGHT, BOTTOM):
            (xa, ya), (xb, yb) = edge
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            if 0 <= int(y) < SIZE and 0 <= int(x) < SIZE:
                out[int(y), int(x)] = (0.2, 0.5, 1.0)
    return out


def over(a, color):
    return a[..., :3] * a[..., 3:] + np.array(color, np.float32) * (1 - a[..., 3:])


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    spec_path, out_dir, refs = args[0], args[1], args[2:]
    spec = json.load(open(spec_path, encoding='utf-8'))
    base = os.path.dirname(os.path.abspath(spec_path))
    os.makedirs(out_dir, exist_ok=True)
    tiles = []
    for name, s in spec.items():
        a = load(os.path.join(base, s['src']))
        if s.get('flip'):
            a = a[:, ::-1]
        p = crop(a, s['center'][0], s['center'][1], s['size'])
        p[..., 3] *= window(s.get('free_above', 40), s.get('cut_top', False))
        save(p, os.path.join(out_dir, name + '_preview.png'))
        save(p[::-1], os.path.join(out_dir, name + '.png'))
        tiles.append(p)
        print('portrait', name)
    tiles += [load(r) for r in refs]
    bg = (0.12, 0.14, 0.2)
    pad = lambda t: np.pad(t, ((6, 6), (6, 6), (0, 0)), constant_values=0.05)  # noqa: E731
    cells = [pad(over(t, bg)) for t in tiles] + [pad(draw_window(over(t, bg))) for t in tiles]
    cells += [np.full_like(cells[0], 0.05)] * (-len(cells) % 4)
    sheet = np.concatenate([np.concatenate(cells[i:i + 4], axis=1) for i in range(0, len(cells), 4)], axis=0)
    save(np.concatenate([sheet, np.ones(sheet.shape[:2] + (1,), np.float32)], axis=2),
         os.path.join(out_dir, 'sheet.jpg'), 'JPEG')


main()
