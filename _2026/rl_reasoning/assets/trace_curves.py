"""Reads DeepSeek's published figures back into numbers, so the redrawn curves in act 5 are theirs, not invented.

Writes assets/r1_curves.json: {accuracy: [[step, share]], length: [[step, tokens]], wait: [[step, count]]}.
Accuracy: arXiv:2501.12948v1, figure 2 (pass@1). Length: v1, figure 3. Wait: v2, figure 9(b).
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
M = json.loads((HERE / "manifest.json").read_text())


def crop(key, name):
    x0, y0, x1, y1 = (int(v) for v in M[key]["highlights"][name][0])
    p = Path(M[key]["path"]); p = p if p.exists() else HERE.parent / p
    im = Image.open(p).convert("RGB"); k = im.width / M[key]["size"][0]                     # pixels per page unit
    return np.asarray(im.crop(tuple(round(v * k) for v in (x0, y0, x1, y1))).resize((3 * (x1 - x0), 3 * (y1 - y0)), 1)).astype(int)


def lines(im, axis):
    """Centres of the plot's grey gridlines along one axis."""
    g = im.sum(2) / 3; sat = im.max(2) - im.min(2); dark = im.max(2) < 120; H, Wd = dark.shape
    ys, xs = np.where(dark.sum(1) > .6 * Wd)[0], np.where(dark.sum(0) > .55 * H)[0]; x0, x1, y0, y1 = xs.min() + 12, xs.max() - 12, ys.min() + 12, ys.max() - 12
    m = ((g < 225) & (sat < 14))[y0:y1, x0:x1].mean(axis); hit = np.where(m > .3)[0]; runs = np.split(hit, np.where(np.diff(hit) > 6)[0] + 1)
    return [float(r.mean()) + (x0 if axis == 0 else y0) for r in runs]


def scale(px, first, step):
    """Least-squares map from pixels to values, from evenly spaced gridlines."""
    a, b = np.polyfit(px, first + step * np.arange(len(px)), 1); return lambda p: a * p + b, lambda v: (v - b) / a


def markers(im, X, Y, steps, r):
    """Height of the round blue marker at each training step, if there is one."""
    b = (im[..., 2] > 170) & (im[..., 0] < 90) & (im[..., 1] < 90); out = []; yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; disc = xx ** 2 + yy ** 2 <= r * r
    for s in steps:
        x = int(round(X[1](s))); best = (0, 0)
        for y in range(r, im.shape[0] - r):
            if x + r >= im.shape[1]: break
            v = b[y - r:y + r + 1, x - r:x + r + 1][disc].mean()
            if v > best[0] + 1e-9: best = (v, y)
        if best[0] > .9:
            col = [y for y in range(best[1] - r, best[1] + r + 1) if b[y - r:y + r + 1, x - r:x + r + 1].shape == disc.shape and b[y - r:y + r + 1, x - r:x + r + 1][disc].mean() > best[0] - .02]; out.append((int(s), float(Y[0](np.mean(col)))))
    return out


def main():
    im = crop("r1_curves", "figure2"); X = scale(lines(im, 0), 0, 2000); Y = scale(lines(im, 1), .8, -.1); im = im.copy(); im[int(1300):, 2150:] = 255          # hide the legend
    acc = [(s, round(v, 3)) for s, v in markers(im, X, Y, range(200, 8600, 200), 11)]
    im = crop("r1_length", "figure3"); X = scale(lines(im, 0), 0, 2000); Y = scale(lines(im, 1), 12000, -2000); b = (im[..., 2] > 200) & (im[..., 0] < 60) & (im[..., 1] < 60); length = []
    for s in np.arange(0, 8401, 40):
        x = int(round(X[1](s))); ys = np.where(b[:, x - 1:x + 2].any(1))[0]
        if len(ys): length.append((int(s), int(round(Y[0](ys.mean())))))
    im = crop("r1_wait", "figure_wait"); X = scale(lines(im, 0), 0, 2000); Y = scale(lines(im, 1), 1400, -200)
    wait = [(s, max(0, int(round(v)))) for s, v in markers(im, X, Y, range(200, 10600, 200), 8)]
    (HERE / "r1_curves.json").write_text(json.dumps({"accuracy": acc, "length": length, "wait": wait}, indent=None)); print("accuracy", acc); print("length", len(length), length[::20]); print("wait", wait)


if __name__ == "__main__":
    main()
