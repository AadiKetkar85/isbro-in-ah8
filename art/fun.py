"""The widget's extras: 40 short Lil Bro animations, one for each tap, and the turning pixel gradients behind him.

Writes android/fun/<name>.png (8 frames of 46 x 44), android/fun/fun.json (captions and frames per second), and the
backgrounds in android/res. Run python art/fun.py, or name animations to redraw only those. art/preview-fun.png shows them all.
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import animate as A
import mini as M
from animate import CORAL, CYAN, GREEN, INK, N, NAVY, PINK, STEEL, WHITE, WOOD, WOOD2, YELLOW, Layer, bounce, heart, sparkle, wave

HERE = Path(__file__).parent
OUT, RES = HERE.parent / 'android' / 'fun', HERE.parent / 'android' / 'res'
TEAR, ORANGE, SILK, GREY, RED = '#6fd0ff', '#ffb95a', '#eaf1ff', '#8fa0b8', '#e8303a'
DOWN, OUTW, UP = ((15, 38), (29, 38)), ((9, 33), (35, 33)), ((11, 27), (33, 27))
FUN = {}


def fun(caption, speed):
    def keep(draw):
        FUN[draw.__name__] = (draw, caption, speed)
        return draw
    return keep


def him(f, hands=(None, None), look='', mouth='', dx=0, dy=0, **kw):
    """Draws him. Hand positions move with him. Returns his arms, to lay over a prop, and where his hands are."""
    kw.setdefault('k', 0)
    at = lambda h: h and (h[0] + dx, h[1] + dy)
    return M.him(f, at(hands[0]), at(hands[1]), dx=dx, dy=dy, face=M.head(look, mouth), **kw)


def turned(src, quarters, x=22, y=27, dx=0, dy=0):
    """The picture turned in quarter turns around a point, which keeps every pixel whole."""
    out = Layer()
    for r, c in zip(*np.nonzero(src.a[..., 3])):
        u, v = c - x, r - y
        for _ in range(quarters % 4):
            u, v = -v, u
        if 0 <= y + v + dy < A.H and 0 <= x + u + dx < A.W:
            out.a[y + v + dy, x + u + dx] = src.a[r, c]
    return out


def edge(f, x, y, rows, c):
    for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        f.art(x + a, y + b, rows, INK)
    return f.art(x, y, rows, c)


def rod(f, x0, y0, x1, y1, c, t=1.6):
    return f.line(x0, y0, x1, y1, INK, t + 2).line(x0, y0, x1, y1, c, t)


def shadow(f, x=22, r=9):
    return f.oval(x, 42.5, r, .8, '#0b0f33')


# ---- The forty -----------------------------------------------------------------
@fun('Walk the dog', 8)
def yoyo(i):
    f, d = Layer(), [2, 6, 10, 12, 12, 9, 5, 2][i]
    _, h = him(f, (DOWN[0], (34, 30)), 'joy' if i in (3, 4) else 'right')
    x, y = h['R']
    f.line(x, y, x + 3, y + d - 2, SILK).oval(x + 3, y + d, 2.6, 2.6, YELLOW, INK)
    return f.rect(x + 3 - i % 2, y + d - (i // 2) % 2, 1, 1, CORAL)


@fun('Backflip!', 9)
def backflip(i):
    f, b = Layer(), Layer()
    him(b, UP if 1 < i < 7 else DOWN, 'joy' if i else 'down', 'open' if 0 < i < 7 else '', legs=(2, 2) if 1 < i < 6 else (0, 0), k=1 if i in (0, 7) else 0)
    q, y = [0, 0, 3, 2, 2, 1, 0, 0][i], [2, -5, -4, -5, -5, -4, -4, 0][i]
    shadow(f, r=9 if i in (0, 7) else 5)
    f.put(turned(b, q, dy=y))
    return sparkle(sparkle(f, 5, 30, 1), 39, 30, 1) if i == 7 else f


@fun('Just hanging', 4)
def hanging(i):
    f, b, s = Layer(), Layer(), round(2 * wave(i))
    him(b, ((14, 27), (30, 27)), 'shut' if i == 5 else 'joy', legs=(0, 0))
    f.line(22, 0, 22 + s / 2, 9, SILK, 1.6)
    f.put(turned(b, 2, y=26, dx=s))
    return heart(f, 38, 18 - i, PINK, False) if i > 3 else f


@fun('Nobody move', 5)
def butterfly(i):
    f = Layer()
    x, y = [(40, 6), (35, 9), (30, 13), (24, 20), (22, 21), (22, 21), (27, 14), (34, 8)][i]
    him(f, DOWN, 'wide' if i < 6 else 'joy', 'chew' if i < 6 else '')
    w = 1 if i % 2 else 3
    f.rect(x - w - 1, y - 2, 2 * w + 3, 7, INK)
    for s in (-1, 1):
        f.rect(x + (1 if s > 0 else -w), y - 1, w, 3, PINK).rect(x + (1 if s > 0 else -max(1, w - 1)), y + 2, max(1, w - 1), 2, '#b06cff')
    return f


@fun('Totally under control', 8)
def juggle(i):
    f, u = Layer(), i % 2
    him(f, ((10, 30 - 2 * u), (34, 28 + 2 * u)), 'wide' if i % 4 else 'joy', 'chew')
    for k, c in enumerate((CORAL, YELLOW, GREEN)):
        a = (i / N + k / 3) % 1 * 2 * math.pi
        f.oval(22 + 16 * math.cos(a), 17 - 13 * math.sin(a) if math.sin(a) > 0 else 17 - 9 * math.sin(a), 2.6, 2.6, c, INK)
    return f


@fun('Grow, little guy', 4)
def plant(i):
    f, g = Layer(), min(i, 5)
    _, h = him(f, (DOWN[0], (31, 30)), 'joy' if i > 4 else 'right', dx=-9)
    x, y = 24, 28
    f.box(x - 2, y - 2, 8, 6, CYAN).rect(x + 6, y - 1, 2, 1, INK).rect(x + 7, y - 2, 2, 1, INK)
    if i < 5:
        for k in range(3):
            f.rect(34 + k * 2, 28 + (i * 2 + k * 3) % 7, 1, 2, TEAR)
    f.line(38, 37, 38, 36 - g * 2, GREEN, 1.4)
    if g > 1:
        f.rect(35, 35 - g, 3, 2, GREEN).rect(39, 34 - g, 3, 2, GREEN)
    if g > 3:
        y = 34 - g * 2
        for a, b in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            f.oval(38 + a, y + b, 1.6, 1.6, PINK, None)
        f.oval(38, y, 1.4, 1.4, YELLOW)
    return f.box(34, 37, 9, 2, CORAL).box(35, 38, 7, 6, CORAL)


@fun('Pop!', 5)
def gum(i):
    f = Layer()
    him(f, DOWN, ['', 'left', 'right', 'wide', 'wide', 'shut', 'shut', 'joy'][i], 'chew')
    if i < 5:
        r = 1.4 + i * 1.7
        return f.oval(22, 27 + r * .5, r, r, '#ff8fc0', INK).rect(20 - i // 3, 26, 1 + i // 3, 1, WHITE)
    if i < 7:
        f.oval(22, 27, 5, 3, '#ff8fc0')
        for k in range(8):
            a = k * math.pi / 4
            r = 9 + (i - 5) * 5
            f.rect(22 + 1.3 * r * math.cos(a), 26 + r * math.sin(a), 2, 2, '#ff8fc0')
    return f


@fun('Skate or sleep', 8)
def skate(i):
    f, up = Layer(), [0, 0, 0, 5, 8, 6, 0, 0][i]
    shadow(f, r=11)
    him(f, OUTW if up else ((11, 35 + i % 2), (33, 33 - i % 2)), 'joy' if up else 'right', 'open' if up else '', dy=-4 - up, tilt=0 if up else 2, legs=(2, 2) if up else (0, 0))
    y = 40 - [0, 0, 0, 3, 6, 4, 0, 0][i]
    f.box(9, y, 27, 3, YELLOW if i != 4 else CORAL)
    if i != 4:
        for x in (13, 31):
            f.oval(x, y + 3.4, 1.3, 1.3, WHITE, INK)
    for k in range(3):
        f.rect((4 + k * 9 - i * 5) % 46, 14 + k * 9, 5, 1, CYAN)
    return f


@fun('My children', 6)
def ducks(i):
    f, b = Layer(), i % 2
    him(f, DOWN, 'right' if i < 4 else 'joy', dx=-9, dy=-b, legs=(2 * b, 2 - 2 * b))
    for k, x in enumerate((26, 33, 40)):
        y = 39 - (i + k) % 2
        f.oval(x, y + 1, 3, 2.4, YELLOW, INK).oval(x - 1, y - 3, 2.2, 2.2, YELLOW, INK).rect(x - 1, y - 4, 1, 1, INK).rect(x - 4, y - 3, 2, 1, ORANGE)
    return f


@fun('Meow?', 4)
def cat(i):
    f, w = Layer(), round(3 * wave(i))
    f.line(30, 38, 37, 35, INK, 4).line(37, 35, 38 + w, 25, INK, 4).line(30, 38, 37, 35, '#3a2f3a', 1.6).line(37, 35, 38 + w, 25, '#6b5a6b', 1.6)
    paw = 25 + 3 * (i % 2) if i > 3 else 36
    him(f, ((13, 37), (32, paw)), 'joy' if i > 3 else 'wide', tilt=wave(i))
    d = round(wave(i))
    for x, s in ((12, 1), (28, -1)):
        edge(f, x + d, 9, ['..X..', '.XXX.', 'XXXXX', 'XXXXX'], '#3a2f3a').rect(x + 2 + d, 11, 1, 2, PINK)
    for x in (8, 32):
        f.rect(x, 24, 4, 1, WHITE).rect(x, 26, 4, 1, WHITE)
    return f


@fun('Higher! Higher!', 5)
def kite(i):
    f, s = Layer(), wave(i)
    _, h = him(f, (DOWN[0], (32, 28)), 'joy' if i % 4 else 'right', 'open' if i > 5 else '', dx=-8)
    x, y = 36 + 2 * s, 9 + 2 * wave(i + 2)
    f.line(*h['R'], x, y + 6, SILK)
    for r in range(7, 0, -1):
        m = abs(A.xx - round(x)) * 1.3 + abs(A.yy - round(y))
    f.fill(m <= 8, INK).fill(m <= 6.6, CORAL).fill((m <= 6.6) & (A.xx > round(x)), YELLOW).fill((m <= 6.6) & (A.yy > round(y)) & (A.xx <= round(x)), CYAN)
    for k in range(3):
        f.rect(x + 1 + round(1.5 * wave(i + k * 2)), y + 9 + k * 3, 3, 2, (PINK, GREEN, YELLOW)[k])
    return f


@fun('Cardio, once', 9)
def rope(i):
    f, a = Layer(), i / N * 4 * math.pi
    low = math.cos(a)                                     # 1 when the rope is under him
    y = 24 + 19 * low
    pts = [(9, 33), (11, y), (22, y + 1.5 * low), (33, y), (35, 33)]
    def cord():
        for p, q in zip(pts, pts[1:]):
            f.line(*p, *q, INK, 2.6)
        for p, q in zip(pts, pts[1:]):
            f.line(*p, *q, YELLOW, 1)
    if low < 0:
        cord()
    him(f, OUTW, 'joy' if i < 6 else 'shut', 'open' if low > .5 else 'chew', dy=-4 if low > .3 else 0, legs=(1, 1) if low > .3 else (0, 0))
    if low >= 0:
        cord()
    return f


@fun('Hula hero', 8)
def hula(i):
    f, s, c = Layer(), wave(i), math.cos(i / N * 2 * math.pi)
    d = np.hypot((A.xx - 22 - 3 * s) / 15, (A.yy - 36 - s * (A.xx - 22) * .12) / 4)
    ring = lambda m, t: f.fill((abs(d - 1) < t) & m, INK if t > .2 else PINK)
    ring(A.yy < 36, .3), ring(A.yy < 36, .13)
    him(f, UP, 'joy', dx=round(-1.4 * s), dy=0, tilt=1.5 * s)
    ring(A.yy >= 36, .3), ring(A.yy >= 36, .13)
    return sparkle(f, 6, 12, i % 2) if c > 0 else sparkle(f, 39, 10, i % 2)


@fun('Snow in Goa?!', 4)
def snow(i):
    f = Layer()
    him(f, ((13, 37), (33, 29)), 'wide' if i < 4 else 'joy', 'open' if i % 4 < 2 else '', dx=-9)
    f.oval(35, 38, 6, 5.4, WHITE, INK).oval(35, 29, 4.6, 4.4, WHITE, INK).rect(33, 28, 1, 1, INK).rect(37, 28, 1, 1, INK).rect(35, 30, 4, 1, ORANGE).rect(35, 36, 1, 1, INK).rect(35, 39, 1, 1, INK)
    f.box(31, 21, 9, 5, CORAL).rect(29, 25, 13, 2, INK)
    for k in range(9):
        f.rect((k * 17 + 3 + i % 2) % 46, (k * 11 + i * 5.5) % 44, 1 + k % 2, 1 + k % 2, WHITE)
    return f


@fun('Nobody is here', 4)
def box(i):
    f, up = Layer(), [0, 0, 5, 14, 14, 14, 6, 0][i]
    if up > 5:
        him(f, (None, None), ['', '', '', 'left', 'right', 'joy', '', ''][i], dy=17 - up, lower=False)
    elif up:
        him(f, (None, None), 'wide', dy=15 - up + 2, lower=False)
    j = i % 2 if up == 0 else 0
    f.box(7 + j, 30, 30, 14, '#c98a52').rect(8 + j, 31, 28, 2, '#e0a86c').rect(20 + j, 31, 4, 12, '#a86c3a')
    if up:
        f.box(2, 30, 7, 3, '#e0a86c').box(35, 30, 7, 3, '#e0a86c')
    else:
        f.box(5 + j, 27, 34, 5, '#e0a86c').rect(20 + j, 28, 4, 3, '#a86c3a')
        edge(f, 28 + j, 34, ['XX.', '..X', '.X.', '...', '.X.'], WHITE)
    return f


@fun('Say paneer!', 5)
def selfie(i):
    f, shot = Layer(), i == 4
    _, h = him(f, ((10, 28), (34, 26)), 'joy' if i in (3, 4, 5) else 'right', 'open' if i in (3, 4, 5) else '', tilt=2 if i > 1 else 0)
    x, y = h['R']
    f.box(x - 1, y - 11, 7, 11, INK).rect(x, y - 10, 5, 8, CYAN).rect(x + 1, y - 8, 3, 4, '#f4b892')
    if i > 1:
        edge(f, 5, 21, ['X.X', 'X.X', 'XXX'], RED)
    if shot:
        for k in range(8):
            a = k * math.pi / 4
            f.line(x + 2 + 5 * math.cos(a), y - 12 + 5 * math.sin(a), x + 2 + 10 * math.cos(a), y - 12 + 10 * math.sin(a), WHITE, 1.4)
        f.oval(x + 2, y - 12, 3, 3, WHITE)
    return heart(f, 3, 12 - i, PINK) if i > 5 else f


@fun('Ta-da!', 5)
def rabbit(i):
    f, up = Layer(), [0, 0, 0, 4, 9, 9, 9, 3][i]
    _, h = him(f, ((13, 37), (32, 28 + (i % 2 if i < 3 else 0))), 'joy' if up > 4 else 'right', 'open' if up > 4 else '', dx=-9)
    if up:
        y = 32 - up
        f.box(32, y - 6, 3, 8, WHITE).box(37, y - 6, 3, 8, WHITE).rect(33, y - 4, 1, 5, PINK).rect(38, y - 4, 1, 5, PINK)
        f.oval(36, y + 4, 4.4, 4, WHITE, INK).rect(34, y + 3, 1, 1, INK).rect(38, y + 3, 1, 1, INK).rect(36, y + 5, 1, 1, PINK)
    f.rect(28, 32, 17, 2, INK).box(30, 33, 13, 10, '#2b2a5c').rect(31, 35, 11, 2, CORAL)
    rod(f, *h['R'], h['R'][0] + 4, h['R'][1] - 6, WHITE, 1)
    return sparkle(f, 28, 14, i % 2) if i < 4 else sparkle(sparkle(f, 42, 12, i % 2, WHITE), 28, 8, i % 2 == 0)


@fun('Boing. Boing.', 9)
def trampoline(i):
    f, t = Layer(), math.sin(i / N * math.pi)
    dip = 2 if i == 0 else 1 if i in (1, 7) else 0
    him(f, UP if t > .5 else OUTW, 'joy' if t > .3 else 'wide', 'open' if t > .5 else 'chew', dy=round(-3 - 8 * t + dip), legs=(3, 3) if t > .8 else (0, 0), k=1 if dip else 0)
    for x in (6, 38):
        f.rect(x, 39, 2, 5, INK)
    return f.line(5, 39, 22, 39 + dip * 1.5, INK, 3.4).line(22, 39 + dip * 1.5, 39, 39, INK, 3.4).line(6, 39, 22, 39 + dip * 1.5, CYAN, 1.2).line(22, 39 + dip * 1.5, 38, 39, CYAN, 1.2)


@fun('Bye bye', 4)
def balloons(i):
    f, d = Layer(), round(2 * wave(i))
    _, h = him(f, ((10, 34 + i % 2 * 2), (31, 27)), 'joy' if i < 5 else 'wide', dx=-7, dy=-1 + d, legs=(1 + i % 2, 2 - i % 2), tilt=-1)
    x, y = h['R']
    for k, (a, b, c) in enumerate(((30, 11, CORAL), (39, 12, YELLOW), (35, 5, CYAN))):
        b += d
        f.line(x, y, a, b + 4, SILK)
        f.oval(a, b, 4, 4.8, c, INK).rect(a - 2, b - 2, 1, 2, WHITE)
    for k in range(2):
        f.rect((k * 26 + 4) % 46, (38 + i * 2 + k * 9) % 50 - 3, 7, 2, WHITE)
    return f


@fun('To the mess!', 9)
def rocket(i):
    f, b = Layer(), i % 2
    him(f, UP if i > 3 else ((14, 36), (31, 35)), 'joy' if i > 3 else 'right', 'open' if i > 3 else '', dx=-1, dy=-9 + b, lower=False, tilt=-2)
    y = 34 + b
    f.oval(23, y, 14, 5, WHITE, INK).rect(30, y - 4, 2, 9, CORAL).fill(((A.xx - 23) / 13) ** 2 + ((A.yy - y) / 4) ** 2 <= np.where(A.xx > 31, 1, 0), CORAL)
    f.oval(25, y, 2, 2, CYAN, INK).box(6, y - 7, 6, 5, CORAL).box(6, y + 3, 6, 5, CORAL)
    for k, c in enumerate((ORANGE, YELLOW)):
        f.oval(7 - b * 2 + k * 2, y, 4 - k + b, 2.4 - k, c)
    for k in range(4):
        f.rect((40 - i * 7 + k * 13) % 46, 4 + k * 8, 3, 1, WHITE)
    return f


@fun('Smooth.', 7)
def moonwalk(i):
    f, x = Layer(), 9 - [0, 2, 4, 7, 9, 12, 14, 17][i]
    him(f, ((13, 37), (27, 37)), 'shut' if i % 4 < 2 else 'joy', dx=x, tilt=1 if i % 2 else 0, legs=(2, 0) if i % 2 else (0, 2))
    f.rect(12 + x + (i % 2), 12, 20, 3, INK).box(15 + x + (i % 2), 6, 14, 7, NAVY).rect(16 + x + (i % 2), 10, 12, 1, WHITE)
    for k in range(3):
        f.rect(33 + x + k * 4, 43 - k % 2, 2, 1, WHITE)
    return sparkle(f, 24 + x, 40, i % 2, WHITE) if i % 3 == 0 else f


@fun('Very heavy', 4)
def weights(i):
    f, up = Layer(), [0, 0, 1, 2, 2, 2, 1, 0][i]
    y = [35, 28, 26][up] - (i == 4)
    him(f, ((13, y), (31, y)), ['shut', 'shut', 'joy'][up], ['chew', 'chew', 'open'][up], k=1 if up == 1 else 0, tilt=(i % 2) * (up == 1))
    y = [35, 27, 25][up] - (i == 4)
    rod(f, 7, y, 37, y, STEEL, 1)
    f.box(2, y - 4, 7, 9, PINK).box(36, y - 4, 7, 9, PINK).rect(4, y - 1, 3, 2, WHITE).rect(38, y - 1, 3, 2, WHITE)
    return f.rect(35, 15, 1, 3, TEAR).rect(8, 17, 1, 3, TEAR) if up == 1 else sparkle(f, 38, 12, i % 2) if up == 2 else f


@fun('My castle!', 4)
def castle(i):
    f, sea = Layer(), [46, 46, 46, 41, 33, 26, 36, 46][i]
    him(f, DOWN if i < 3 else UP, 'joy' if i < 3 else 'wide', '' if i < 3 else 'open', dx=-9)
    if i < 5 or i == 7:
        c = '#f0cf8a'
        f.box(27, 34, 15, 10, c)
        for x in (26, 32, 38):
            f.box(x, 30, 5, 6, c)
        f.box(33, 38, 3, 6, '#a87b3c').line(34, 30, 34, 23, INK).rect(35, 23, 4 - i % 2, 3, CORAL)
    else:
        f.oval(35, 43, 7, 2, '#f0cf8a')
    if sea < 46:
        top = 24 + np.clip(9 - (A.xx - sea), 0, 9) ** 2 * .22 + np.sin(A.xx / 2 + i)
        m = (A.xx > sea) & (A.yy > top)
        f.fill(m, '#2f8fe0').fill(m & (A.yy < top + 5), '#8fdcff').fill(m & (A.yy < top + 2.5), WHITE)
        for k in range(3):
            f.rect(sea - 2 - k * 2, 30 + (k * 7 + i) % 9, 2, 2, WHITE)
    return f


@fun('Big catch', 4)
def fishing(i):
    f, got = Layer(), i > 3
    _, h = him(f, ((13, 36), (31, 29 if got else 33)), 'joy' if got else 'shut' if i < 2 else 'wide', 'open' if got else '', dx=-9, tilt=-1 if got else 0)
    x, y = h['R']
    tip = (36, 12 if got else 20 + (i > 1) * 2)
    f.line(x, y, *tip, INK, 2.6).line(x, y, *tip, WOOD, 1)
    end = 26 if got else 38
    f.line(tip[0], tip[1], tip[0] + 1, end, SILK)
    f.rect(28, 39, 18, 5, '#2f8fe0')
    for k in range(4):
        f.rect(28 + k * 5 + i % 2, 39, 2, 1, WHITE)
    if got:                                              # an old slipper
        s = i % 2
        f.box(33 + s, 26, 7, 12, GREEN).rect(34 + s, 29, 5, 1, WHITE).rect(36 + s, 27, 1, 3, WHITE).rect(35, 39, 1, 2, TEAR)
    return f if got or i < 2 else f.rect(38, 28, 2, 5, CORAL).rect(38, 34, 2, 2, CORAL)


@fun('Wheeeee', 8)
def swing(i):
    f, s = Layer(), wave(i)
    x, y = round(9 * s), round(-2 - 3 * abs(s))
    _, h = him(f, (DOWN[0] if abs(s) < .5 else OUTW[0], (30, 26)), 'joy', 'open', dx=x, dy=y, tilt=-3 * s, legs=(1, 3), kick=2)
    f.line(24, -2, *h['R'], INK, 2.8).line(24, -2, *h['R'], SILK, 1)
    for k in range(3):
        f.rect(22 - 14 * s + k * 2, 14 + k * 8, 5, 1, CYAN)
    return f


@fun('Bonk.', 5)
def coconut(i):
    f, hit = Layer(), i > 2
    him(f, DOWN if not hit else OUTW, 'left' if i < 2 else 'wide' if i == 2 else 'shut', 'chew' if hit else '', k=1 if i == 3 else 0, tilt=0 if i < 4 else 2 * wave(i, 2))
    x, y = [(22, 0), (22, 3), (22, 7), (22, 9), (31, 5), (37, 15), (40, 32), (40, 39)][i]
    f.oval(x, y, 3.6, 3.4, WOOD2, INK).rect(x - 1, y - 1, 1, 1, INK).rect(x + 1, y - 1, 1, 1, INK)
    if hit:
        for k in range(3):
            a = i * .9 + k * 2.1
            sparkle(f, round(22 + 14 * math.cos(a)), round(9 + 3 * math.sin(a)), k % 2)
    return f


@fun('Crab dance', 7)
def crab(i):
    f, b = Layer(), i // 2 % 2
    him(f, UP if b else DOWN, 'joy', dx=-10 + (i % 4 > 1) * 2, dy=-(i % 2), legs=(2 * b, 2 - 2 * b), tilt=1 if b else -1)
    x, y = 35 + (i % 4 > 1) * 2, 37 - i % 2
    f.oval(x, y, 6, 4, CORAL, INK)
    for s in (-1, 1):
        f.line(x + s * 5, y - 1, x + s * 7, y - (6 if b else 3), INK, 2).oval(x + s * 7, y - (8 if b else 4), 2.2, 2.2, CORAL, INK).rect(x + s * 2, y - 6, 1, 3, INK).rect(x + s * 2 - (s < 0), y - 7, 2, 2, WHITE)
        for k in (2, 5):
            f.rect(x + s * k, y + 4, 1, 3, INK)
    return f.rect(x - 1, y, 3, 1, INK)


@fun('Modern art', 4)
def painter(i):
    f = Layer()
    f.line(34, 14, 28, 43, INK, 2).line(36, 14, 43, 43, INK, 2).box(26, 13, 19, 20, WHITE)
    if i > 0: f.oval(35, 23, 6, 6, '#f4b892')
    if i > 1: f.rect(29, 16, 13, 4, INK).rect(28, 18, 2, 8, INK).rect(41, 18, 2, 8, INK)
    if i > 2: f.rect(31, 22, 3, 2, NAVY).rect(37, 22, 3, 2, NAVY)
    if i > 3: f.rect(33, 27, 5, 1, CORAL)
    if i > 4: f.rect(30, 30, 11, 2, ORANGE)
    _, h = him(f, ((13, 37), (30, 27 + 3 * (i % 2))), 'joy' if i > 5 else 'right', dx=-10)
    x, y = h['R']
    rod(f, x, y, x + 4, y - 3, WOOD, 1)
    f.rect(x + 4, y - 5, 2, 3, CORAL)
    f.oval(11, 12, 9, 2.8, RED, INK).rect(11, 7, 2, 3, INK)
    return f


@fun('Drop the beat', 7)
def dj(i):
    f, b = Layer(), i % 2
    over, _ = him(f, ((13, 36), (33, 27 if b else 30)), 'shut' if i < 4 else 'joy', dy=-3 + b, lower=False, arms=False, tilt=1 - 2 * b)
    t = 1 - 2 * b
    f.rect(13 + t, 8 + b, 18, 2, INK).rect(10 + t, 9 + b, 3, 7, INK).rect(31 + t, 9 + b, 3, 7, INK).box(8, 15 + b, 4, 8, CYAN).box(32, 15 + b, 4, 8, CYAN)
    f.box(2, 35, 40, 9, '#2b2a5c').put(over)
    for x, c in ((10, PINK), (33, YELLOW)):
        a = i * math.pi / 4
        f.oval(x, 39, 5, 3, INK).oval(x, 39, 1.4, 1, c).rect(x + 3 * math.cos(a), 39 + 1.6 * math.sin(a), 1, 1, WHITE)
    for k in range(4):
        n = 1 + (i * 3 + k * 2) % 5
        f.rect(18 + k * 2, 42 - n, 1, n, (GREEN, YELLOW, CORAL, CYAN)[k])
    f.art(2, 14 - i, ['.XX', '.X.', 'XX.', 'XX.'], YELLOW)
    return f.art(40, 8 + i, ['.XX', '.X.', 'XX.', 'XX.'], CYAN)


@fun('Achoo!', 5)
def sneeze(i):
    f, go = Layer(), i in (4, 5)
    him(f, UP if go else ((14, 36), (24, 31)) if i in (2, 3) else DOWN, ['', 'left', 'shut', 'shut', 'shut', 'shut', 'wide', ''][i], 'open' if i in (2, 3, 4, 5) else 'chew', dx=6 if go else 0, dy=0, tilt=[0, 0, 1, 3, -4, -3, 0, 0][i])
    f.rect(21 + (6 if go else 0) + [0, 0, 1, 1, -1, -1, 0, 0][i], 23, 2, 2, '#ff8a80')
    if go:
        for k in range(7):
            f.oval(14 - (k % 4) * 3 - (i - 4) * 3, 24 + (k * 5) % 11, 1.3 - .1 * k, 1.3 - .1 * k, TEAR if k % 2 else WHITE)
    return f


@fun('Burrito mode', 5)
def burrito(i):
    f, b = Layer(), Layer()
    b.box(12, 26, 20, 18, '#f0cf8a')
    for k in range(3):
        b.line(13, 30 + k * 5, 30, 27 + k * 5, '#d9a860', 1)
    b.box(12, 38, 20, 6, STEEL).rect(14, 40, 5, 1, WHITE).rect(23, 41, 6, 1, WHITE)
    b.put(M.head('shut' if i % 4 == 3 else 'joy', ''), 11, 10)
    if i < 6:
        return heart(f.put(b, round(2 * wave(i, 2)), -2 * (i % 2)), 37, 14 - i, PINK, i % 2)
    return f.put(b, 0, 0, tilt=3 if i == 6 else -3)


@fun('My own cloud', 5)
def cloud(i):
    f, dry = Layer(), i > 5
    him(f, DOWN if not dry else UP, 'joy' if dry else ('shut' if i % 3 else 'left'), 'chew' if not dry else 'open')
    x = 22 + round(1.5 * wave(i))
    if not dry:
        for a, b, r in ((x - 7, 6, 4), (x, 4, 5), (x + 7, 6, 4)):
            f.oval(a, b, r, r, INK)
        for a, b, r in ((x - 7, 6, 3), (x, 4, 4), (x + 7, 6, 3)):
            f.oval(a, b, r, r, STEEL)
        f.rect(x - 8, 6, 17, 3, STEEL).rect(x - 8, 9, 17, 1, INK)
        for k in range(7):
            f.rect(8 + k * 5, 11 + (i * 6 + k * 13) % 32, 1, 3, TEAR)
        return f.oval(22, 43, 12, 1.2, TEAR) if i > 2 else f
    for k, c in enumerate((RED, ORANGE, YELLOW, GREEN, CYAN)):
        r = np.hypot(A.xx - 22, A.yy - 24)
        f.fill((r > 21 - k) & (r <= 22 - k) & (A.yy < 26) & (f.a[..., 3] == 0), c)
    return f


@fun('Sticky hands', 5)
def wall(i):
    f, b = Layer(), Layer()
    f.box(34, -1, 14, 47, '#b5654a')
    for r in range(8):
        f.rect(35, r * 6, 12, 1, '#7d3f2e').rect(39 + r % 2 * 3, r * 6, 1, 6, '#7d3f2e')
    y = [2, -1, -4, -7, -10, -4, 1, 2][i]
    slip = i > 4
    him(b, ((29, 29), (34, 26 + 3 * (i % 2))), 'wide' if slip else 'joy', 'open' if slip else '', legs=(0, 0) if slip else (2 * (i % 2), 2 - 2 * (i % 2)))
    f.put(b, 0, y)
    if slip:
        f.rect(33, 4, 2, 26 + y, SILK)
        for k in range(3):
            f.rect(10 + k * 9, 3 + k % 2 * 3, 1, 6, CYAN)
    return f


@fun('One more scoop', 4)
def icecream(i):
    f, n = Layer(), min(i + 1, 6)
    _, h = him(f, ((13, 37), (32, 31)), 'wide' if i == 6 else 'shut' if i == 7 else 'joy', 'open' if i > 5 else '', dx=-9)
    x, y = 32, 31
    f.fill((abs(A.xx - x) <= (43 - A.yy) * .45) & (A.yy >= y) & (A.yy < 43), INK).fill((abs(A.xx - x) <= (41 - A.yy) * .4) & (A.yy > y) & (A.yy < 41), '#e0a04c')
    for k in range(n):
        a, b = x + round((k * k * .22) * wave(i, 2)), y - 1 - k * 5
        if i == 7 and k > 1:
            a, b = 37 + (k % 3) * 3, 43 - k
        f.oval(a, b, 3.6, 3, (PINK, WHITE, '#9a5a3a', GREEN, YELLOW, CORAL)[k], INK)
    f.oval(h['R'][0], 34, 1.6, 1.6, RED, INK)
    return f


@fun('New friend', 4)
def pigeon(i):
    f, on = Layer(), 1 < i < 7
    him(f, DOWN, 'wide' if i == 2 else 'left' if on and i < 5 else 'joy' if on else '', k=1 if i == 2 else 0)
    x, y = [(6, 1), (14, 5), (22, 9), (22, 8), (22, 8), (22, 8), (22, 8), (33, 2)][i]
    y += i % 2 if on else 0
    f.oval(x, y + 1, 5, 3, '#9fb0c8', INK).oval(x + 4, y - 2, 2.6, 2.4, '#7a8fb0', INK).rect(x + 5, y - 3, 1, 1, ORANGE).rect(x + 7, y - 2, 2, 1, YELLOW)
    if on:
        f.rect(x - 3, y, 4, 2, '#7a8fb0')
        return heart(f, 36, 14 - i, PINK, True) if i > 3 else f
    return f.line(x - 1, y, x - 5, y - 4 if i % 2 else y + 4, INK, 3).line(x - 1, y, x - 5, y - 4 if i % 2 else y + 4, '#9fb0c8', 1.2)


@fun('Beep boop', 5)
def robot(i):
    f, p = Layer(), i // 2
    him(f, [((8, 32), (34, 38)), ((12, 26), (32, 38)), ((12, 38), (32, 26)), ((10, 38), (36, 32))][p], ['left', 'wide', 'wide', 'right'][p], 'chew', tilt=[-2, 0, 0, 2][p], dx=[-1, 0, 0, 1][p], legs=(p == 1, p == 2))
    t = [-2, 0, 0, 2][p]
    f.rect(21 + t, 6, 2, 8, INK).oval(22 + t, 5, 2, 2, CORAL if i % 2 else YELLOW, INK)
    f.box(8 + t // 2, 18, 4, 6, STEEL).box(32 + t // 2, 18, 4, 6, STEEL)
    f.box(17 + [-1, 0, 0, 1][p], 31, 11, 7, STEEL)
    for k in range(3):
        f.rect(19 + [-1, 0, 0, 1][p] + k * 3, 33, 2, 2, (GREEN, YELLOW, CORAL)[(k + i) % 3])
    return f


@fun('Nobody knows me', 4)
def disguise(i):
    f = Layer()
    d = [0, 0, -1, -1, 0, 1, 1, 0][i]
    him(f, DOWN, ['', '', 'left', 'left', '', 'right', 'right', 'joy'][i], tilt=d)
    x, w = 22 + round(d / 2), i % 2
    f.rect(x - 9, 12, 19, 2, INK).box(x - 6, 5, 13, 8, '#7a5a3c').rect(x - 5, 10, 11, 2, CORAL)
    f.oval(x, 24, 1.8, 2.2, '#ff9a88', INK)
    f.rect(x - 4, 26, 9, 2, INK).rect(x - 6, 25 - w, 2, 2, INK).rect(x + 5, 25 - w, 2, 2, INK)
    return edge(edge(f, 3, 12, ['XX.', '..X', '.X.', '...', '.X.'], YELLOW), 40, 9, ['XX.', '..X', '.X.', '...', '.X.'], WHITE) if i in (2, 3, 5, 6) else f


@fun('Caught a star', 5)
def star(i):
    f, got = Layer(), i > 3
    him(f, ((14, 37), (33, 26)) if not got else ((17, 36), (27, 36)), 'right' if i < 3 else 'joy', 'open' if i == 3 else '', dy=-5 if i == 3 else 0, legs=(2, 2) if i == 3 else (0, 0))
    x, y = [(6, 2), (17, 3), (28, 5), (34, 13), (22, 35), (22, 35), (22, 35), (22, 35)][i]
    big = ['....X....', '....X....', '...XXX...', 'XXXXXXXXX', '.XXXXXXX.', '..XXXXX..', '..XX.XX..', '.XX...XX.']
    if i < 3:
        f.line(x - 12, y - 1, x, y + 1, YELLOW, 1.4)
    edge(f, x - 4, y - 4, big, YELLOW if i % 2 else '#fff6a0')
    if got:
        for k in range(4):
            sparkle(f, (4, 40, 7, 38)[k], (12, 9, 28, 26)[k], (i + k) % 2, WHITE)
    return f


@fun('King of AH8', 4)
def king(i):
    f, b = Layer(), i % 2
    for s in range(6):                                   # the cape
        f.rect(12 - s, 31 + s * 2, 20 + 2 * s, 3, INK)
    for s in range(6):
        f.rect(13 - s, 31 + s * 2, 18 + 2 * s, 2, '#8a3fe0')
    f.rect(8, 42, 28, 2, WHITE)
    _, h = him(f, ((14, 36), (33, 30 - b)), 'shut' if i < 4 else 'joy', tilt=-1)
    x, y = h['R']
    rod(f, x, y + 9, x, y - 6, YELLOW, 1)
    f.oval(x, y - 8, 2.4, 2.4, CYAN, INK)
    edge(f, 15, 9 - (i == 4), ['X...X...X...X', 'XX.XXX.XXX.XX', 'XXXXXXXXXXXXX', 'XXXXXXXXXXXXX'], YELLOW).rect(21, 11 - (i == 4), 2, 2, CORAL)
    return sparkle(sparkle(f, 8, 8, b), 38, 6, not b, WHITE)


@fun('It came back', 6)
def plane(i):
    f = Layer()
    him(f, ((14, 37), (33, 30 if i else 26)), ['right', 'right', 'joy', 'joy', 'left', 'left', 'shut', 'wide'][i], 'chew' if i > 5 else '', tilt=[1, 0, 0, 0, 0, 0, 3, 2][i])
    x, y, s = [(36, 24, 1), (41, 17, 1), (38, 7, -1), (24, 4, -1), (8, 6, -1), (4, 15, 1), (10, 19, 1), (6, 34, 1)][i]
    rows = ['X......', 'XXX....', '.XXXXX.', '..XXXXX', '.XXX...', 'X......']
    edge(f, x - 3, y - 3, rows if s > 0 else [r[::-1] for r in rows], WHITE)
    if 0 < i < 6:
        for k in (1, 2):
            f.rect(x - s * (5 + 3 * k), y + k % 2, 2, 1, CYAN)
    return sparkle(f, 7, 14, True, CORAL) if i == 6 else f


# ---- The turning backgrounds ------------------------------------------------------
TURN, SIZE = 12, 44
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
SKIES = (                                                # the app's own colours, from dark to light
    ('#141a6b', '#2b3192', '#3a4fd0', '#3fa9e0', '#7fd8f6'),
    ('#1b1f74', '#5a2fb0', '#a838d8', '#f04fc8', '#ff9ad8'),
    ('#0c4a7a', '#0f7fa8', '#14b8c8', '#5ce0b8', '#c8f59a'),
    ('#5a2fb0', '#c23f9a', '#ff6f5e', '#ffa84f', '#ffe05a'),
)


def sky(palette, i):
    """Two arms of colour turning around the middle, in dithered steps. Half a turn looks the same, so it loops."""
    y, x = np.mgrid[:SIZE, :SIZE] - (SIZE - 1) / 2
    r, a = np.hypot(x, y), np.arctan2(y, x)
    v = (np.sin(2 * a + r * .09 - i / TURN * 2 * math.pi) * np.minimum(1, r / 14) + 1) / 2
    level = np.clip(np.floor(v * (len(palette) - 1.01) + BAYER[np.arange(SIZE)[:, None] % 4, np.arange(SIZE)[None] % 4]), 0, len(palette) - 1).astype(int)
    out = np.array([A.rgb(c) for c in palette], 'uint8')[level]
    return Image.fromarray(out, 'RGB')


def strip(name):
    shots = []
    for i in range(N):
        A.FRAME = i
        shots.append(FUN[name][0](i).a)
    a = np.concatenate(shots, axis=1)
    Image.fromarray(a, 'RGBA').save(OUT / f'{name}.png', optimize=True)


def card(head, sheet, i, p, say='', k=3):
    """The whole widget as a picture, to the same measures as res/layout/widget.xml."""
    n = 160 * k
    im = Image.new('RGBA', (n, n))
    d = ImageDraw.Draw(im)

    def notch(c, x0, y0, x1, y1, i, q):
        for a, b in ((i + q, i), (i, i + q)):
            d.rectangle([x0 + a * k, y0 + b * k, x1 - a * k - 1, y1 - b * k - 1], fill=c)

    def fit(pic, x0, y0, x1, y1):
        r = min((x1 - x0) / pic.width, (y1 - y0) / pic.height)
        pic = pic.resize((round(pic.width * r), round(pic.height * r)), 2)
        im.alpha_composite(pic, (round((x0 + x1 - pic.width) / 2), round((y0 + y1 - pic.height) / 2)))

    def words(text, font, *colors):
        f = ImageFont.truetype(str(HERE.parent / 'android' / 'fonts' / font), 56)
        w = f.getlength(text)
        pic = Image.new('RGBA', (int(max(300, w + 12)), 66))
        for j, c in enumerate(colors):
            ImageDraw.Draw(pic).text(((pic.width - w) / 2 + (0 if j == len(colors) - 1 else 4 - 8 * j), 52), text, font=f, fill=c, anchor='ls')
        return pic
    for c, a, q in (('#0b0f33', 0, 6), ('#3fa9e0', 3, 4), ('#0b0f33', 8, 2)):
        notch(c, 0, 0, n, n, a, q)
    lo, hi = 10 * k, n - 10 * k
    im.paste(sky(SKIES[p], i % TURN).resize((hi - lo, hi - lo), 0), (lo, lo))
    unit = (140 - 4 - (6 if say else 0)) * k / (5.5 if say else 4.6)
    y = round(lo + unit)
    notch(NAVY, lo, lo, hi, y, 0, 3)
    fit(words(head, 'zen-dots.ttf', '#ff07e8', '#00e1ff', '#fff'), lo + 6 * k, lo + 3 * k, hi - 6 * k, y - 3 * k)
    end = round(y + 4 * k + unit * 3.6)
    fit(Image.open(sheet).convert('RGBA').crop((46 * (i % N), 0, 46 * (i % N) + 46, 44)).resize((322, 308), 0), lo, y + 4 * k, hi, end)
    if say:
        a, b = end + 3 * k, hi - 3 * k
        notch('#d9493f', lo + 3 * k, a, hi - 3 * k, b, 0, 3)
        notch(CORAL, lo + 3 * k, a, hi - 3 * k, b - 3 * k, 0, 3)
        fit(words(say, 'bitcount.ttf', '#2b1e26'), lo + 9 * k, a + 3 * k, hi - 9 * k, b - 5 * k)
    return im


def preview():
    names, k = list(FUN), 3
    o = Image.new('RGB', (5 * (4 * 46 * k // 1 + 12), 8 * (44 * k + 26)), '#101440')
    d, font = ImageDraw.Draw(o), ImageFont.load_default(16)
    for n, name in enumerate(names):
        im = Image.open(OUT / f'{name}.png')
        x, y = n % 5 * (4 * 46 * k + 12), n // 5 * (44 * k + 26)
        for j, i in enumerate((0, 2, 4, 6)):
            b = sky(SKIES[n % 4], i).resize((46 * k, 44 * k), 0)
            s = im.crop((46 * i, 0, 46 * i + 46, 44)).resize((46 * k, 44 * k), 0)
            b.paste(s, (0, 0), s)
            o.paste(b, (x + j * 46 * k, y + 22))
        d.text((x + 4, y + 1), f'{n + 1}. {FUN[name][1]}', font=font, fill='white')
    o.save(HERE / 'preview-fun.png', optimize=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    (RES / 'drawable-nodpi').mkdir(exist_ok=True)
    with Pool(6) as pool:
        pool.map(strip, sys.argv[1:] or list(FUN))
    (OUT / 'fun.json').write_text(json.dumps({n: {'say': say, 'speed': s} for n, (_, say, s) in FUN.items()}, indent=1), encoding='utf8')
    for p, palette in enumerate(SKIES):
        for i in range(TURN):
            sky(palette, i).save(RES / 'drawable-nodpi' / f'sky_{p}_{i}_px.png', optimize=True)
            (RES / 'drawable' / f'sky_{p}_{i}.xml').write_text('<?xml version="1.0" encoding="utf-8"?>\n<bitmap xmlns:android="http://schemas.android.com/apk/res/android" '
                                                              f'android:src="@drawable/sky_{p}_{i}_px" android:filter="false" android:gravity="fill" />\n', encoding='utf8')
    preview()
    card('AT AH8', HERE.parent / 'web/sprites/mini-ah8-2.png', 6, 2).save(RES / 'drawable-nodpi' / 'widget_preview.png', optimize=True)
    print(len(FUN), 'animations')
