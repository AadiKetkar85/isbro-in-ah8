"""Turns art/bro-source.png and art/mini-source.png into their true pixels, on a transparent background."""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image
here = Path(__file__).parent


def extract(name, P, OX, OY, W, H):
    """P is the size of one drawn pixel, OX and OY where the figure starts, W and H its size in drawn pixels."""
    a = np.asarray(Image.open(here / f'{name}-source.png').convert('RGB')).astype(int)
    x0, y0 = OX - P, OY - P                  # one spare cell all round
    out = np.zeros((H + 2, W + 2, 3), int)
    for y in range(H + 2):
        for x in range(W + 2):
            cell = a[round(y0 + y * P + 4):round(y0 + (y + 1) * P - 4), round(x0 + x * P + 4):round(x0 + (x + 1) * P - 4)]
            out[y, x] = np.median(cell.reshape(-1, 3), axis=0)
    paper = (out.min(2) > 165) & (out.max(2) - out.min(2) < 45)
    bg = np.zeros(paper.shape, bool)
    q = deque([(0, 0)]); bg[0, 0] = True
    while q:
        y, x = q.popleft()
        for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
            if 0 <= ny < H + 2 and 0 <= nx < W + 2 and paper[ny, nx] and not bg[ny, nx]:
                bg[ny, nx] = True; q.append((ny, nx))
    # Photo noise makes thousands of near-identical colours. Merge each into the first one close to it.
    palette, rgb = [], out.copy()
    for y, x in np.ndindex(bg.shape):
        if bg[y, x]:
            continue
        near = next((c for c in palette if np.abs(c - out[y, x]).sum() < 36), None)
        if near is None:
            palette.append(near := out[y, x].copy())
        rgb[y, x] = near
    img = np.dstack([rgb.astype('uint8'), np.where(bg, 0, 255).astype('uint8')])[1:-1, 1:-1]
    Image.fromarray(img, 'RGBA').save(here / f'{name}.png')
    print(name, 'size', img.shape[1], 'x', img.shape[0], 'colours', len(palette))


extract('bro', 14.41, 143.6, 144.1, 40, 62)
extract('mini', 18, 225, 288, 23, 33)
