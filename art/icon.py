"""Draws the app icon, Lil Bro hanging upside down: python art/icon.py writes the Android and website icons.
Add a file name to get a sheet of the versions next to each other instead.

Android shows about the middle two thirds of the picture and cuts that to a circle or a rounded square,
so he stays inside the middle circle, while his thread and the background run to the edges.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import animate as A
import mini as M
from animate import CORAL, INK, WHITE, Layer

C = 64                                                   # cells drawn, before cropping
MID = C // 2
A.W = A.H = C
A.yy, A.xx = np.mgrid[:C, :C]
M.yy, M.xx = A.yy, A.xx
ROOT = Path(__file__).parent.parent
BLUE, NAVY, ROYAL, SUN, ROSE, SILK = ('#1c4f9c', '#2562b5'), ('#101a55', '#18256e'), ('#1b3a8a', '#234aa3'), ('#ffd23a', '#ffe15f'), '#ff8f86', '#dfe9ff'


def face(mouth):
    """His happy face, with larger cheeks than on the map, so they still show at the size of an icon."""
    h = M.head('joy')

    def r(x, y, w, n, c): h[y:y + n, x:x + w] = (*A.rgb(c), 255)
    r(6, 15, 2, 1, ROSE), r(15, 15, 2, 1, ROSE), r(8, 15, 7, 3, M.SKIN)
    if mouth == 'open':
        r(9, 15, 5, 2, INK), r(10, 16, 3, 1, CORAL), r(10, 17, 3, 1, INK)
    else:
        r(9, 15, 1, 1, INK), r(13, 15, 1, 1, INK), r(10, 16, 3, 1, INK)
    return h


def edged(f, c=WHITE):
    """A one-cell outline, like the stickers."""
    p = np.pad(f.a[..., 3] > 0, 1)
    return Layer().fill(p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | p[1:-1, 1:-1], c).put(f)


def hanging(cells, down, colours=BLUE, mouth='smile', drop=()):
    """`cells` is the width of the finished picture, `down` the row of the top of his hair, from the middle. `drop` leaves out rows of his legs and jacket."""
    him = Layer()
    M.him(him, (MID - 4, 42), (MID + 4, 42), dx=MID - 22, dy=6, face=face(mouth), k=0)
    him = him.a[::-1]
    him = him[him[..., 3].any(1)]
    him = np.delete(him, drop, 0)
    y = MID + down - len(him) + 1
    f = Layer().rect(MID - 1, 0, 3, y + 2, INK).rect(MID, 0, 1, y + 2, SILK).put(him, 0, y)
    turn = np.arctan2(A.yy - MID + .5, A.xx - MID + .5) / np.pi * 8
    back = Layer().rect(0, 0, C, C, colours[0]).fill(np.floor(turn + .5) % 2 == 0, colours[1])
    e = (C - cells) // 2
    return back.a[e:C - e, e:C - e], edged(f).a[e:C - e, e:C - e]


VERSIONS = {name: lambda c=c: hanging(54, 14, c, drop=(3, 9)) for name, c in (('blue', BLUE), ('royal', ROYAL), ('navy', NAVY), ('sun', SUN))}
CHOSEN = 'navy'


def scaled(a, size): return Image.fromarray(a).resize((size, size), Image.NEAREST)


def shown(version):
    """What a phone shows: the middle two thirds."""
    back, front = version()
    a, e = np.where(front[..., 3:] > 0, front, back), len(back) // 6
    return a[e:len(a) - e, e:len(a) - e]


def opening(cells):
    """For the screen a phone shows while the app opens: him alone, his thread fading out above him. The screen behind has the same navy."""
    a = hanging(cells, 14, NAVY, drop=(3, 9))[1].copy()
    feet, mid = int(np.argmax((a[..., 3] > 0).sum(1) > 7)), cells // 2
    a[:feet] = 0
    for up in (1, 2, 3, 5, 7):
        if feet >= up: a[feet - up, mid] = (*A.rgb(SILK), 255)
    return a


def sheet(path):
    icons = [scaled(shown(v), 576) for v in VERSIONS.values()]
    out = Image.new('RGB', (len(icons) * 220 + 20, 560), '#f2f2f4')
    ImageDraw.Draw(out).rectangle((0, 280, out.width, 560), fill='#15171c')
    for n, icon in enumerate(icons):
        for y, circle in ((20, True), (300, False)):
            mask = Image.new('L', (768, 768))
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, 767, 767), 384 if circle else 170, fill=255)
            x = 20 + n * 220
            for size, at in ((168, (x, y)), (72, (x, y + 176)), (48, (x + 90, y + 188))):
                out.paste(icon.resize((size, size), Image.LANCZOS), at, mask.resize((size, size), Image.LANCZOS))
    out.save(path)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        sheet(sys.argv[1])
        sys.exit()
    res = ROOT / 'android/res/mipmap-xxxhdpi'
    for name, layer in zip(('icon_back', 'icon_front'), VERSIONS[CHOSEN]()):
        scaled(layer, 432).save(res / f'{name}.png', optimize=True)
    full = scaled(shown(VERSIONS[CHOSEN]), 576)
    full.resize((192, 192), Image.BOX).save(res / 'icon.png', optimize=True)
    full.resize((180, 180), Image.LANCZOS).convert('RGB').save(ROOT / 'web/icon.png', optimize=True)
    scaled(opening(54), 540).save(ROOT / 'android/res/drawable-nodpi/opening.png', optimize=True)
    for name, cells in (('icon-opening', 42), ('icon-round', 54)):     # the second one may be cut to a circle
        flat = Image.new('RGBA', (cells * 12, cells * 12), NAVY[0])
        flat.alpha_composite(scaled(opening(cells), cells * 12))
        flat.convert('RGB').resize((512, 512), Image.LANCZOS).save(ROOT / f'web/{name}.png', optimize=True)
