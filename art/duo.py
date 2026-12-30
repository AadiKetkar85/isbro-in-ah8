"""Builds web/sprites/duo-*.png: short skits with both bros for the start screen. Big one is lazy, small one is the hero.

32 frames, 112 x 104 pixels each. Run python art/duo.py, or name the skits to rebuild. The list of skits, duo.js, comes from duo_more.py.
"""
import math
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
import animate as A
import mini as M
import sling as S
from animate import CORAL, CYAN, GREEN, INK, PINK, STEEL, WHITE, WOOD, WOOD2, YELLOW, Layer, heart, sparkle

W, H, N, G = S.W, S.H, 32, 98          # G is the ground
SILK, FUR = '#ffffff', '#f7b26a'
FONT = {
    'A': 'XXXX.XXXXX.XX.X', 'H': 'X.XX.XXXXX.XX.X', '8': 'XXXX.XXXXX.XXXX', '?': 'XX...X.X.....X.', '!': '.X..X..X.....X.',
    'M': 'X.XXXXXXXX.XX.X', 'I': 'XXX.X..X..X.XXX', 'S': 'XXXX..XXX..XXXX', 'N': 'XX.X.XX.XX.XX.X', 'G': 'XXXX..X.XX.XXXX', 'Z': 'XXX..X.X.X..XXX',
}


def text(f, x, y, s, c, k=1):
    under = f.a.copy()
    for n, ch in enumerate(s):
        for j, on in enumerate(FONT[ch]):
            if on == 'X':
                px, py = x + (n * 4 + j % 3) * k, y + j // 3 * k
                f.rect(px, py, k, k, c)
                if ch == '8' and k > 1 and j in (0, 2, 6, 8, 12, 14):      # rounded, or it looks like a B
                    f.a[py if j < 3 else py + k - 1 if j > 11 else slice(py, py + k), px if j % 3 == 0 else px + k - 1] = under[py if j < 3 else py + k - 1 if j > 11 else slice(py, py + k), px if j % 3 == 0 else px + k - 1]
    return f


def person(who, f, x, y=0, L=None, R=None, look='', mouth='', **kw):
    """x is his middle, y lifts (minus) or sinks him. L and R are where the hands go, measured from his middle and the ground."""
    x, y, big = round(x), round(y), who is A
    at = lambda p: p and (x + p[0], G + y + p[1])
    kw.setdefault('k', 0)
    return who.him(f, at(L), at(R), dx=x - (30 if big else 22), dy=y + (24 if big else 54), face=who.head(look, mouth), **kw)


def big(f, x, y=0, **kw):
    return person(A, f, x, y, **kw)


def small(f, x, y=0, **kw):
    return person(M, f, x, y, **kw)


def picture(draw, *a, **kw):
    """Him alone, cropped, so he can be laid down or turned over."""
    f = Layer()
    draw(f, 56, 0, **kw)
    ys, xs = np.nonzero(f.a[..., 3])
    return f.a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def lying(draw, **kw):
    return np.rot90(picture(draw, **kw))                  # head to the left


def step(i, n=3):
    """Feet for walking."""
    return [(n, 0), (0, 0), (0, n), (0, 0)][i % 4]


def ease(i, a, b, x0, x1):
    t = max(0, min(1, (i - a) / (b - a)))
    return x0 + (x1 - x0) * t * t * (3 - 2 * t)


def floor(f, c='#4d6a86'):
    return f.rect(0, G, W, 1, c)


def zeds(f, x, y, i):
    for k in range(2):
        t = (i + k * 5) % 10
        text(f, x + t // 2, y - t * 2, 'Z', WHITE)


def sweat(f, x, y):
    return f.rect(x, y, 2, 3, '#8fdcff').rect(x, y - 1, 1, 1, '#8fdcff')


def anger(f, x, y):
    return f.art(x, y, ['.X.X.', 'XX.XX', '.....', 'XX.XX', '.X.X.'], CORAL)


def pillow(f, x, y, w=20, h=12):
    return f.box(x, y, w, h, WHITE, '#7c86a8').rect(x + 2, y + h - 3, w - 4, 1, '#c8cde0')


def door(f, x, sign, w=34, h=66, c='#8a4a2e', opened=False):
    f.box(x, G - h, w, h, '#12151c' if opened else c, WOOD)
    if not opened:
        f.box(x + 4, G - h + 5, w - 8, 22, '#a35a38', WOOD2).box(x + 4, G - h + 32, w - 8, 28, '#a35a38', WOOD2).oval(x + w - 5, G - h // 2, 1.5, 1.5, YELLOW)
    n = len(sign) * 8 + 3
    f.box(x + w // 2 - n // 2, G - h - 15, n, 14, WHITE)
    return text(f, x + w // 2 - n // 2 + 2, G - h - 13, sign, INK, 2)


def web_line(f, x0, y0, x1, y1, t=1.6):
    return f.line(x0, y0, x1, y1, SILK, t)


# ---- The skits. b is behind them, f is them, t is on top. ----------------------------
def wake(i, b, f, t):
    """Small one tries to wake him, and gives up."""
    pull = 0 if i > 9 else [0, 3, 6, 9, 11, 12, 11, 12, 11, 4][i]
    f.box(6, 50, 66, 48, WOOD2)
    pillow(f, 14, 60, 50, 32)
    big(f, 39, 26 + (i // 3 % 2), look='shut', mouth='open' if i // 3 % 2 else '', lower=False, arms=False, tilt=-2)
    f.box(4 + pull, 91, 70, 13, '#3860be').rect(5 + pull, 92, 68, 2, '#9be4fa')
    if i < 10:
        small(f, 88 + pull // 3, L=(-9, -9), R=(-6, -8), look='shut' if i % 4 > 1 else 'left', mouth='open' if i > 3 else 'chew', tilt=pull / 5, legs=step(i, 1))
        f.box(72 + pull // 3, 87, 8, 4, '#3860be')
        zeds(t, 62, 52, i)
    elif i < 21:
        hit = i % 2
        _, h = small(f, 88, L=(-7, -15 + hit), R=(2 - 3 * hit, -14), look='wide' if hit else 'left', mouth='open')
        f.oval(h['L'][0] - 3, h['L'][1] - 3, 5, 5, STEEL, INK).line(h['R'][0], h['R'][1], h['R'][0] - 5, h['R'][1] - 4, WOOD, 2)
        if hit:
            for k in range(3):
                a = math.pi + (k - 1) * .6
                t.line(76 + math.cos(a) * 8, 78 + math.sin(a) * 8, 76 + math.cos(a) * 13, 78 + math.sin(a) * 13, YELLOW, 1.4)
            text(t, 98, 52, '!', YELLOW, 2)
        zeds(t, 62, 52, i)
    elif i < 26:
        small(f, 88, look='shut' if i > 22 else 'down', mouth='chew', tilt=-1, k=1)
        sweat(t, 101, 68)
        zeds(t, 62, 52, i)
    else:
        f.put(lying(small, look='shut'), 22, 43 + (i // 2 % 2))
        zeds(t, 62, 46, i), zeds(t, 18, 44, i + 3)


def entrance(i, b, f, t):
    """Small one kicks the AH8 door in, big one strolls in with a pillow."""
    floor(b)
    if i < 6:
        door(f, 39 + (i > 2) * (i % 2 * 2 - 1), 'AH8')
        return
    door(f, 39, 'AH8', opened=True)
    if i < 16:                                            # the door itself, flying off
        n = i - 6
        w = [34, 30, 20, 8, 20, 28, 18, 6, 18, 26][n]
        f.box(20 - n * 9, 34 - n * 5 + n * n // 2, w, 40 - n * 2, '#a35a38', WOOD2)
    if i < 9:
        small(f, 56, -6, L=(-10, -15), R=(8, -8), look='wide', mouth='open', kick=9, legs=(0, 7))
    else:
        nod = i > 20 and i % 4 > 1
        small(f, ease(i, 9, 13, 54, 26), 0 if i > 12 else -4, L=(-4, -4) if i > 12 else (-9, -17), R=(4, -4) if i > 12 else (9, -17), look='joy' if i > 20 else 'right', mouth='' if i > 12 else 'open', k=int(nod))
        x = ease(i, 12, 24, 128, 84)
        big(f, x, -(i % 4 == 1) if i < 25 else 0, R=(-6 if i > 24 else 8, -16), L=(-14, -30 - (i % 2) * 2) if i > 24 else None, look='joy' if i > 24 else '', mouth='smile', legs=step(i) if i < 25 else (0, 0))
        pillow(f, round(x) + 2, 78, 20, 13)
        f.oval(round(x) + 9, 85, 2.6, 2.6, A.SKIN, INK)
    if 8 <= i < 12:
        r = 12 + (i - 8) * 12
        d = np.hypot(A.xx - 56, A.yy - 72)
        t.fill(abs(d - r) < 2.4 - (i - 8) * .4, SILK)


def getaway(i, b, f, t):
    """He sneaks out of AH8, and gets webbed by the shirt."""
    floor(b)
    door(b, 2, 'AH8', w=30, h=58, opened=True)
    x = ease(i, 0, 11, 34, 60) if i < 12 else ease(i, 12, 20, 60, 82) if i < 21 else 82 + (i - 20) ** 2 * 5
    run = i >= 12
    if x < 150:
        if 12 <= i < 21:                                  # the shirt stretches like elastic
            f.line(34, 76, x - 6, 76, INK, 9).line(33, 76, x - 6, 76, A.ORANGE, 7).line(33, 79, x - 6, 79, A.RUST, 1)
        big(f, x, -(i % 2) if i < 21 else -2, L=(-10, -30) if not run else (13, -26), R=(9, -30) if not run else (19, -24), look='left' if i < 12 else 'shut' if i < 21 else 'joy', mouth='chew' if i < 12 else 'open' if i < 21 else 'smile', tilt=2 if i < 12 else 5, legs=step(i, 4), kick=3 if run else 0)
        if not run:
            f.box(round(x) + 8, 66, 13, 14, '#8a6fe0').rect(round(x) + 12, 63, 5, 3, INK)
    if i >= 8:
        if i < 21:
            _, h = small(f, 14, 0 if i > 8 else -3, R=(8, -13), L=(6, -11) if i > 11 else None, look='right', mouth='open' if i > 11 else 'chew', tilt=-1.5 if i > 11 else 0, legs=(0, i % 2) if i > 11 else (0, 0))
            if i < 11:
                text(t, 12, 50, '!', CORAL, 2)
            if i >= 11:
                web_line(t, h['R'][0] + 1, h['R'][1], 34 if i > 11 else 28, 76, 2)
        elif i < 27:
            f.put(np.rot90(picture(small, look='wide' if i % 2 else 'shut', mouth='open'), 1), 2, 76 - [6, 9, 6, 1, 0, 0][i - 21])
            for k in range(3):
                a = i * .8 + k * 2.1
                sparkle(t, round(12 + 9 * math.cos(a)), round(68 + 3 * math.sin(a)), k % 2)
        else:
            small(f, 14, L=(-9, -17 - i % 2 * 2), look='right', mouth='open' if i % 2 else 'chew')
            anger(t, 24, 58)
    if 21 <= i < 26:
        for k in range(6):
            t.rect(max(30, x - 60 + k * 5), 46 + k * 8, 24, 1, '#8fb8d8')


def facepalm(i, b, f, t):
    """He walks proudly into the wrong hostel. Small one takes him home."""
    floor(b)
    door(b, 74, 'AH?', w=32, h=60)
    x = ease(i, 0, 9, 18, 60) if i < 20 else ease(i, 20, 31, 60, -26)
    if i < 10:
        big(f, x, -(i % 2), look='joy', mouth='smile', legs=step(i), L=(-12, -20), R=(12, -20))
        return
    if i < 15:
        big(f, 60, L=(-9, -14), R=(9, -14), look='right', mouth='smile', k=-(i % 4 > 1))
        small(f, ease(i, 10, 12, 4, 20), R=(1, -19) if i > 11 else None, look='shut' if i > 11 else 'wide', mouth='chew', k=1 if i > 12 else 0, legs=step(i, 1) if i < 12 else (0, 0))
        if i > 11:
            sweat(t, 32, 66)
    elif i < 20:
        big(f, 60, look='wide', mouth='open')
        text(t, 58, 22 - i % 2, '?', YELLOW, 2)
        small(f, ease(i, 15, 18, 20, 90), [-10, -26, -30, -12, 0][i - 15], L=(-8, -16), R=(8, -16), look='left', mouth='open')
    else:
        big(f, x, 0, L=(-12, -21), R=(6, -18), look='right' if i % 8 > 3 else 'wide', mouth='chew', tilt=3, legs=step(i, 3))
        small(f, x + 25, 0, L=(-10, -13), R=(-7, -10), look='shut' if i % 4 > 1 else 'left', mouth='chew', tilt=-2, legs=step(i, 2))
        if i % 4 < 2:
            f.oval(x + 36, G - 2, 2.4, 1.6, '#8fa3b8')


def samosa(f, x, y):
    x, y = round(x), round(y)
    for k in range(7):
        f.rect(x - k, y + k, k * 2 + 1, 1, INK if k == 6 else '#e0a040')
    return f.rect(x - 1, y + 3, 2, 1, '#b8752a')


def theft(i, b, f, t):
    """He looks away for one second."""
    look = 'joy' if i < 6 else 'left' if i < 16 else 'down' if i < 21 else 'wide' if i < 26 else ''
    over, _ = big(f, 36, 12, L=(-10, -24), R=(10, -24), look=look, mouth='smile' if i < 16 else 'chew' if i < 21 or i > 25 else 'open', lower=False, arms=False, k=int(i < 6 and i % 2))
    f.box(4, 87, 64, 6, WOOD).rect(8, 93, 4, 6, WOOD2).rect(60, 93, 4, 6, WOOD2).put(over)
    f.oval(36, 86, 12, 2.6, STEEL, INK)
    eat = i >= 16
    peek = ease(i, 5, 8, 128, 92)
    _, h = small(f, peek, L=(-9, -13) if 8 <= i < 16 else (-2, -15 + i % 2) if eat else None, R=(2, -15 + i % 2) if eat else None, look='joy' if eat else 'left', mouth='chew' if eat and i % 2 else '')
    if i < 11:
        samosa(f, 36, 78)
    elif i < 16:
        samosa(f, ease(i, 10, 15, 36, 84), 78 - 26 * math.sin((i - 10) / 5 * math.pi))
    elif i < 24:
        samosa(f, round(peek), 76)
    if 9 <= i < 16:
        sx, sy = (36, 80) if i < 11 else (ease(i, 10, 15, 36, 84), 80 - 26 * math.sin((i - 10) / 5 * math.pi))
        web_line(t, h['L'][0], h['L'][1], sx, sy)
    if 16 <= i < 21:
        text(t, 34, 14, '?', YELLOW, 2)
    if i > 25:
        t.rect(28, 76 - 8 + min(6, i - 26), 2, 3, '#8fdcff')          # one single tear
        heart(t, 100, 54 - (i - 26) * 2, PINK, i % 2)


def missing(i, b, f, t):
    """Small one searches everywhere. Big one is right there."""
    floor(b)
    b.box(3, 4, 35, 40, '#e9d9b0', WOOD2)
    text(b, 7, 7, 'MISSING', CORAL)
    b.put(M.head(), 9, 16)
    x = ease(i, 0, 7, 44, 20) if i < 8 else 20 if i < 12 else ease(i, 12, 20, 20, 62) if i < 26 else ease(i, 25, 31, 62, 38)
    left = i < 12 or i > 25
    chew = i % 4 < 2
    offer = 20 <= i < 26
    big(f, 86, L=(-13, -24) if offer else (-3, -34 if chew else -20), R=(8, -16), look='left' if offer else 'joy' if chew else '', mouth='chew' if chew else 'open')
    f.box(88, 74, 13, 16, YELLOW).rect(91, 78, 7, 4, CORAL)
    if offer:
        f.box(71, 70, 4, 4, '#ffd98a')
    torch = (-8, -12) if left else (8, -12)
    _, h = small(f, x, L=torch if left else None, R=((8, -17) if offer else torch) if not left else None, look='joy' if 22 <= i < 26 else 'left' if left else 'right', mouth='chew' if 22 <= i < 26 and chew else '', legs=step(i, 2) if not offer and not 8 <= i < 12 else (0, 0))
    if not offer:
        hx, hy = h['L' if left else 'R']
        s = -1 if left else 1
        f.box(hx + s * 2 - 2, hy - 1, 5, 4, STEEL)
        along = (A.xx - hx) * s - 4
        cone = (along > 0) & (along < 34) & (abs(A.yy - hy - along * .25) < 2 + along * .34) & (A.yy < G)
        t.fill(cone & ((A.xx + A.yy) % 2 == 0) & (f.a[..., 3] == 0), YELLOW)
    if i % 10 < 5 and not offer:
        text(t, round(x) - 3, 48, '?', YELLOW, 2)


def fusion(i, b, f, t):
    """Matching pose, AH8 slams down, and he gets a crown."""
    floor(b)
    a = ease(i, 2, 13, 0, 1)
    bx, sx = 26 + a * 14, 88 - a * 18
    if i < 14:
        out = i > 6
        big(f, bx, L=(-14, -30) if out else (-11, -16), R=(4, -34) if out else (11, -16), look='shut', tilt=-3 * a, legs=step(i, 2))
        small(f, sx, L=(-3, -18) if out else (-7, -8), R=(8, -14) if out else (7, -8), look='shut', tilt=2 * a, legs=step(i, 1))
    else:
        jump = {24: -20, 25: -38, 26: -44, 27: -38, 28: -16}.get(i, 0)
        crowned = i > 26
        big(f, 40, L=(-12, -30) if not crowned else (-9, -14), R=(19, -20) if i < 23 else None, look='wide' if i < 16 else 'joy', mouth='open' if i < 18 else 'smile', kick=0, tilt=3 if i < 23 else 0)
        small(f, 70 - (8 if jump < -30 else 0), jump, L=(-10, -17) if i < 23 or jump else None, R=(8, -17) if i < 23 else None, look='joy', mouth='open' if i < 18 else '', tilt=-2 if i < 23 else 0)
        if i >= 23:
            cx, cy = (40, G - 70) if crowned else (60 if i > 24 else 74, G - 34 + jump - 6)
            f.art(round(cx) - 7, round(cy), ['X.....X.....X', 'XX...XXX...XX', 'XXX.XXXXX.XXX', 'XXXXXXXXXXXXX', 'XXXXXXXXXXXXX'], YELLOW).rect(round(cx) - 7, round(cy) + 5, 13, 1, '#c98a1a').rect(round(cx) - 1, round(cy) + 3, 1, 1, CORAL)
        if i >= 18:
            y = {18: -14, 19: -2}.get(i, 6 + (i in (20, 22)))
            for dx, dy, c in ((2, 2, '#ff07e8'), (-2, -1, CYAN), (0, 0, WHITE)):
                text(t if i < 24 else b, 72 + dx - 4 if i > 23 else 34 + dx, y + dy, 'AH8', c, 3 if i > 23 else 4)
        if i > 26:
            sparkle(t, 24, 26, i % 2), sparkle(t, 58, 34, i % 2 == 0)


def carry(i, b, f, t):
    """Too tired to walk, so he gets carried like a giant crumb."""
    floor(b)
    off = 0 if i < 13 else (i - 13) * 3
    for k in range(-1, 6):
        b.rect((k * 28 - off) % 140 - 14, 101, 12, 1, '#4d6a86')
    if i < 7:
        big(f, 34 + i * 3, i // 3, look='shut' if i % 4 > 1 else 'down', mouth='open' if i % 2 else 'chew', tilt=2 + i / 3, legs=step(i, 1))
        sweat(t, 60 + i * 3, 46)
        small(f, 10 + i * 2, look='right', legs=step(i, 2))
        return
    if i < 13:
        f.put(lying(big, look='shut', mouth='open'), 34, G - 40 - (4 if i == 7 else 0))
        small(f, 20, -4 if i == 9 else 0, R=(1, -19) if i > 10 else None, look='wide' if i < 11 else 'shut', mouth='open' if i < 11 else 'chew')
        if 8 <= i < 11:
            text(t, 18, 50, '!', CORAL, 2)
        return
    j = i % 2
    small(f, 56 + j, L=(-6, -18), R=(6, -18), look='shut' if i % 6 > 2 else 'wide', mouth='chew', legs=step(i, 2), k=j)
    f.put(lying(big, look='shut', mouth='open' if i % 6 > 2 else ''), 26 + j, 29 + j)
    sweat(t, 74, 72 + i % 3 * 2), sweat(t, 36, 75 + (i + 1) % 3 * 2)
    zeds(t, 14, 40, i)


def puppet(i, b, f, t):
    """Asleep in class, while the hero writes his notes for him."""
    caught = 20 <= i < 27
    b.box(24, 2, 44, 26, '#1f5b45', WOOD2)
    for k in range(4):
        b.rect(28, 7 + k * 5, [30, 22, 34, 12 + min(i, 20)][k], 1, '#cfe8dc')
    b.oval(12, 10, 5, 5, A.SKIN if caught else '#c4ced8', INK).box(6, 15, 13, 17, '#7a4a8a')
    if caught:
        b.rect(8, 9, 3, 2, INK).rect(13, 9, 3, 2, INK).rect(10, 13, 4, 1, INK).rect(7, 5, 10, 2, '#c4ced8')
        text(t, 20, 2, '!', CORAL, 2)
    else:
        b.line(18, 20, 27, 14 + i % 3, A.SKIN, 2)
    w = 0 if caught else [0, 3, 6, 3][i % 4]
    over, h = big(f, 40, 14, L=(-10, -22), R=(12 + w * .6, -28 + (i % 2 and not caught) * 3), look='shut', mouth='open' if i // 4 % 2 else '', lower=False, arms=False, tilt=-2, k=int(i // 4 % 2))
    f.box(6, 89, 72, 6, WOOD).rect(10, 95, 4, 6, WOOD2).rect(70, 95, 4, 6, WOOD2).box(30, 85, 26, 6, WHITE)
    for k in range(min(5, 1 + i // 4)):
        f.rect(33 + k * 4, 87, 3, 1, '#3860be')
    f.put(over)
    hx, hy = h['R']
    f.line(hx - 2, hy + 4, hx + 3, hy - 6, YELLOW, 2)
    up = picture(small, L=(-8, -14 - w * .5), R=(7, -16 + w * .5), look='wide' if caught else 'joy' if i > 27 else 'down', mouth='open' if caught else '')[::-1]
    f.put(up, 96 - up.shape[1] // 2 - 4, 20)
    web_line(t, 92, 0, 92, 21, 2)
    web_line(t, 84, 40, hx + 1, hy - 1, 1), web_line(t, 97, 38, hx + 2, hy, 1)
    if caught:
        sweat(t, 104, 40 + i % 2)
    else:
        zeds(t, 16, 48, i)


def sheet(i, b, f, t):
    """How Ghost mode really works."""
    floor(b)
    small_x = ease(i, 0, 7, 104, 78)
    if i < 12:
        big(f, 40, look='right' if i > 3 else '', mouth='smile' if i < 8 else 'open')
        n = max(0, i - 7) / 4
        _, h = small(f, small_x, -round(6 * math.sin(n * math.pi)), L=(-8, -15), R=(4, -17) if i > 6 else None, look='left', mouth='open' if i > 7 else '', legs=step(i, 2) if i < 7 else (0, 0))
        x, y = small_x - 16 - n * 26, 80 - 52 * math.sin(n * math.pi / 2)
        f.oval(x, y + 6, 10 + n * 14, 8 + n * 8, WHITE, INK).rect(x - 4, y + 4, 2, 5, '#c8cde0').rect(x + 4, y + 2, 2, 6, '#c8cde0')
        return
    s = round(math.sin(i * .8))
    tap = i // 2 % 2                                     # the shoe that gives it away
    f.box(5, 90 - tap, 20, 8, '#3d3a48').rect(6, 95 - tap, 18, 2, WHITE).rect(12, 91 - tap, 4, 1, WHITE)
    xx, yy = A.xx - s, A.yy
    body = ((xx - 42) / 22) ** 2 + ((yy - 54) / 22) ** 2 <= 1
    body |= (abs(xx - 42) <= 21) & (yy >= 54) & (yy < 93 + ((A.xx + i // 2) // 4 % 2) * 3)
    edge = body.copy()
    for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
        edge |= np.roll(body, d, ax)
    f.fill(edge, INK).fill(body, WHITE).rect(28 + s, 66, 1, 22, '#c8cde0').rect(55 + s, 62, 1, 26, '#c8cde0')
    for x in (26, 44):
        f.box(x + s, 48, 15, 11, '#dff7ff')
        if i % 9 == 8:
            f.rect(x + 4 + s, 53, 7, 1, INK)
        else:
            f.rect(x + (8 if i > 21 else 5) + s, 51, 4, 6, INK).rect(x + (9 if i > 21 else 6) + s, 52, 1, 2, WHITE)
    f.rect(40 + s, 52, 5, 1, INK).oval(42 + s, 66, 2.6, 2 + i // 3 % 2, INK)
    small(f, 82, L=(-4, -5), R=(4, -5), look=['left', '', 'right', ''][i // 3 % 4], mouth='chew', k=i // 2 % 2)
    for k in range(2):
        n = (i + k * 5) % 10
        t.art(94 + n // 3, 66 - n * 3, ['.XX', '.X.', '.X.', 'XX.', 'XX.'], (YELLOW, CYAN)[k])


def ball(f, x, y, r=5):
    x, y = round(x), round(y)
    return f.oval(x, y, r, r, '#f27a24', INK).rect(x - r + 1, y, r * 2 - 1, 1, INK).rect(x, y - r + 1, 1, r * 2 - 1, INK)


def dunk(i, b, f, t):
    """He holds the ball too high. Mistake."""
    floor(b)
    shake = (i % 2 * 2 - 1) if 19 <= i < 25 else 0
    b.rect(107, 20, 3, G - 20, STEEL).box(102 + shake, 4, 6, 30, WHITE).rect(86 + shake, 30, 17, 2, CORAL)
    for k in range(4):
        b.line(87 + k * 5 + shake, 32, 89 + k * 3.4 + shake, 42, '#dbe6ff')
    if i < 12:
        jump = [0, -5, -8, -5, 0, -6, -10, -6, 0, 0, 0, 0][i]
        _, h = big(f, 28, R=(13, -36), look='joy' if i < 9 else 'right', mouth='smile')
        ball(f, h['R'][0] + 3, h['R'][1] - 6)
        _, g = small(f, 58, jump, L=(-7, -18) if i < 9 else None, R=(8, -17) if i > 8 else None, look='left' if i < 9 else 'right', mouth='open' if jump else 'chew')
        if i >= 10:
            web_line(t, g['R'][0], g['R'][1], 94 if i > 10 else 82, 30 if i > 10 else 56)
        return
    if i < 19:
        x, y = [(48, -26), (40, -44), (44, -58), (56, -66), (68, -66), (78, -58), (84, -48)][i - 12]
        big(f, 28, look='wide', mouth='open', R=(12, -34) if i < 14 else None)
        _, h = small(f, x, y, L=(-5, -18), R=(7, -17), look='right', mouth='open', kick=3, tilt=1)
        ball(f, h['L'][0], h['L'][1] - 5)
        web_line(t, h['R'][0], h['R'][1], 94, 30)
        for k in range(3):
            t.rect(x - 26 - k * 3, G + y - 24 + k * 8, 12, 1, '#8fb8d8')
        return
    big(f, 28, look='wide' if i < 26 else 'shut', mouth='open' if i < 26 else 'chew')
    if i < 26:
        small(f, 82, -48 + (i % 2), L=(3, -18), R=(8, -18), look='wide' if i < 21 else 'joy', mouth='open', legs=(i % 2 * 2, 2 - i % 2 * 2))
        ball(f, 94, [31, 36, 48, 66, 84, 92, 82][i - 19])
    else:
        small(f, 74, [-20, -4, 0, 0, 0, 0][i - 26], L=(-8, -16), R=(8, -16) if i % 2 else (7, -14), look='joy', mouth='open' if i % 2 else '')
        ball(f, 94, 92)
        sweat(t, 52, 48)


def ski(i, b, f, t):
    """Left behind, for about one second."""
    floor(b)
    for k in range(6):
        b.rect((k * 24 - i * 9) % 144 - 16, 101, 12, 1, '#4d6a86')
    for k in range(2):
        x = (k * 72 - i * 9) % 144 - 16
        b.rect(x, 58, 2, 40, '#2f4a5a').oval(x + 1, 52, 8, 9, '#24604a')
    j = i % 2
    big(f, 84, -6 - j, R=(13, -24), L=(6, -24), look='joy' if i % 8 > 4 else '', mouth='smile', lower=False, tilt=-2)
    f.box(78, 75 - j, 14, 6, WHITE).box(87, 79 - j, 5, 8, A.SKIN).box(86, 86 - j, 9, 4, '#3d3a48')
    f.box(66, 84 - j, 30, 9, '#00b8d4').box(66, 80 - j, 22, 5, INK).line(96, 90 - j, 100, 70 - j, INK, 3).line(95, 71 - j, 102, 69 - j, INK, 2).box(98, 80 - j, 5, 5, '#fff6c0')
    for x in (72, 98):
        f.oval(x, 93, 5, 5, INK).oval(x, 93, 2, 2, STEEL)
    t.oval(61 - i % 3 * 2, 90, 2 + i % 3, 2 + i % 3 * .6, '#6f8296')
    if i < 10:
        y = [0, 5, 2, 0, 7, 3, 0, 6, 2, 0][i]
        f.put(np.rot90(picture(small, L=(-5, -18), R=(5, -18), look='wide', mouth='open'), 3), 4, G - 24 - y)
        web_line(t, 38, G - 13 - y, 66, 87)
        for k in range(3):
            t.oval(6 + k * 7, G - 1 - (i + k) % 3 * 2, 2, 1.6, '#8fa3b8')
        text(t, 8, 52, '!', CORAL, 2)
        return
    hop = {10: -8, 11: -14, 12: -12, 13: -5, 22: -8, 23: -13, 24: -12, 25: -6}.get(i, -(i % 2))
    _, h = small(f, 26, hop - 3, L=(5, -13), R=(8, -13), look='wide' if i < 13 else 'joy', mouth='open' if i % 4 < 2 else '', tilt=-3, legs=(0, 1))
    f.box(14, G - 3 + hop, 25, 4, CORAL)
    web_line(t, h['R'][0], h['R'][1], 66, 87)
    if hop > -3:
        for k in range(4):
            t.rect(12 - k * 3, G - 3 - (i + k) % 4 * 3, 2, 2, ('#8fdcff', SILK)[k % 2])


def big_web(f, r, drop=0):
    """A web across the screen, grown to radius r."""
    d, cy = np.hypot(A.xx - 56, A.yy - 50 - drop), 50 + drop
    layer = Layer()
    spokes = [k * math.pi / 5 + .2 for k in range(10)]
    for a in spokes:
        layer.line(56, cy, 56 + math.cos(a) * 90, cy + math.sin(a) * 90, SILK, 1.2)
    for ring in range(12, 90, 18):
        for a, c in zip(spokes, spokes[1:] + spokes[:1]):
            m = a + math.pi / 10
            p, q, z = ((56 + math.cos(v) * n, cy + math.sin(v) * n) for v, n in ((a, ring), (m, ring * .84), (c, ring)))
            layer.line(*p, *q, SILK, 1.2).line(*q, *z, SILK, 1.2)
    layer.a[d > r] = 0
    return f.put(layer)


def poke(i, b, f, t):
    """Do not poke him five times."""
    floor(b)
    touch = i < 10 and i % 2 == 1
    n = min(5, (i + 1) // 2)
    fed_up = i >= 6
    big(f, 40 - (2 if touch else 0), look=['', 'right', 'right', 'shut', 'shut', 'shut'][n] if i < 10 else 'joy' if i > 14 else 'shut', mouth='chew' if i < 14 else 'smile', tilt=-2 if touch else 0, k=int(touch))
    if i < 12:
        x = 63 if touch else 74
        f.box(x, 50, 16, 7, WHITE).box(x + 13, 48, 13, 17, WHITE).rect(x + 14, 51, 3, 5, WHITE).box(x + 25, 50, 14, 13, '#3860be')      # a finger
        for k in range(n):
            t.rect(28 + k * 5, 20, 3, 3, CORAL)
        if fed_up:
            anger(t, 56, 30)
    if 12 <= i < 25:
        big_web(t, [22, 48, 90][min(2, i - 12)])
    elif i >= 25:
        big_web(t, 90, (i - 24) ** 2 * 3)
    if i >= 9:
        y = ease(i, 9, 12, -80, 0)
        wag = [0, 3, 6, 3][i % 4]
        _, h = small(t, 76, y, R=(5 + wag, -18) if 15 <= i < 25 else (8, -15) if i > 11 else None, L=(-4, -4) if i > 14 else (-8, -15), look='' if i > 14 else 'wide', mouth='chew' if 15 <= i < 25 and i % 4 < 2 else 'open' if i < 25 else '')
        if i < 12:
            web_line(t, 76, 0, 76, G - 33 + y, 2)
        if 15 <= i < 25:
            t.rect(h['R'][0], h['R'][1] - 5, 2, 4, M.RED)


# ---- Their entrances for the introduction. The last eight frames loop. -----------------
def meetbig(i, b, f, t):
    """Yawns his way in, and falls asleep before he gets there."""
    floor(b)
    if i < 9:
        x = ease(i, 0, 8, -24, 40)
        _, h = big(f, x, -(i % 2), R=(-2, -34) if i > 3 else None, L=(-12, -18), look='shut' if i > 3 else 'down', mouth='open' if i > 3 else '', tilt=i / 3, legs=step(i))
        pillow(f, round(x) - 24, 78, 20, 13)
    elif i < 12:                                          # timber
        n = i - 9
        p = Image.fromarray(picture(big, look='shut', mouth='open'), 'RGBA').rotate(-[25, 50, 75][n], expand=True, resample=0)
        f.put(np.asarray(p), 56 - p.width // 2 + n * 2, [16, 22, 34][n])
        pillow(f, 82, [60, 74, 86][n], 24, 12)
    else:
        breath = i // 4 % 2
        pillow(f, 78, 82, 32, 16)
        lay = np.rot90(picture(big, look='shut', mouth='open' if breath else ''), 3)      # head to the right
        f.put(lay, 100 - lay.shape[1] + 6, G - lay.shape[0] + 1 + (0 if i > 14 else (i % 2)))
        if i > 17:
            zeds(t, 84, 44, i)
        if i < 17:
            for s in (-1, 1):                             # dust
                for k in range(3):
                    n = i - 12
                    t.oval(60 + s * (30 + n * 5 + k * 4), G - 2 - k * 2 - n, max(1, 4 - n * .7), max(1, 3 - n * .6), '#8fa3b8')


def meetsmall(i, b, f, t):
    """Drops in on a web, lands like a hero, strikes a pose."""
    floor(b)
    if i < 8:
        y = [-90, -78, -64, -54, -60, -54, -44, -20][i]
        spin = i in (0, 1, 2)
        _, h = small(f, 56, y, L=(-3, -20), R=(3, -20) if i < 6 else (9, -17), look='down' if i > 3 else 'wide', mouth='open' if i < 3 or i > 5 else '', kick=3 if i > 5 else 0, legs=(i % 2, 1 - i % 2))
        if i < 7:
            web_line(b, 56, 0, 56, G + y - 30, 2)
        return
    if i < 15:                                            # one fist on the ground
        small(f, 56, 5 if i < 10 else 4, L=(-8, -3), R=(10, -17), look='down' if i < 13 else '', mouth='chew', tilt=-1, k=1, legs=(0, 0))
        f.rect(0, G + 1, W, 6, '#20252a')
        f.a[G + 1:] = 0
        for s in (-1, 1):                                 # the ground cracks
            for k, (dx, dy) in enumerate(((10, 2), (18, 4), (28, 3))):
                b.line(56 + s * (dx - 9), G + 1 + k, 56 + s * dx, G + dy, '#8fb8d8', 1)
        return
    if i < 24:
        n = i - 15
        side = -1 if n < 4 else 1
        hop = -[0, 6, 8, 3][n % 4] if n < 8 else 0
        _, h = small(f, 56, hop, L=(-10, -14) if side < 0 else (-6, -8), R=(10, -14) if side > 0 else (6, -8), look='left' if side < 0 else 'right', mouth='open')
        if n % 4 in (1, 2):
            p = h['L' if side < 0 else 'R']
            web_line(t, p[0], p[1], 56 + side * 60, 40, 2)
            for k in range(3):
                t.line(56 + side * 50, 38 + k * 4, 56 + side * 56, 30 + k * 10, SILK, 1)
        return
    small(f, 56, 0, L=(-6, -8), R=(6, -8), look='joy' if i % 8 < 5 else '', mouth='smile', k=i // 4 % 2)
    sparkle(t, 38, 60, i // 2 % 2), sparkle(t, 74, 56, i // 2 % 2 == 0)


# name: (skit, its impact frames as [frame, x, y])
SKITS = dict(wake=(wake, []), entrance=(entrance, [[6, 56, 70]]), getaway=(getaway, []), facepalm=(facepalm, []), theft=(theft, []),
             missing=(missing, []), fusion=(fusion, [[14, 59, 78]]), carry=(carry, []), puppet=(puppet, []), sheet=(sheet, []),
             dunk=(dunk, [[19, 92, 32]]), ski=(ski, []), poke=(poke, []),
             meetbig=(meetbig, [[12, 56, 84]]), meetsmall=(meetsmall, [[8, 56, 84]]))


def frame(name, i):
    draw, hits = SKITS[name]
    b, f, t = Layer(), Layer(), Layer()
    draw(i, b, f, t)
    solid = f.a[..., 3] > 0
    rim = np.zeros_like(solid)
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        rim |= np.roll(solid, s, ax)
    rim[0] = rim[-1] = rim[:, 0] = rim[:, -1] = False
    f.fill(rim & ~solid, '#5f8fb4')
    out = b.put(f)
    for at, x, y in hits:
        n = i - at
        if n in (0, 1):                                  # impact frames: ink only, with the star behind the hit
            star = S.burst(S.burst(Layer(), 26, ('#000000', '#ffffff')[n], cx=x, cy=y), 21, ('#ffffff', '#000000')[n], cx=x, cy=y)
            return star.put(S.two_tone(f.a, n == 1)).put(S.two_tone(t.a, n == 1)).a
        if 2 <= n < 5:
            split = Layer()
            for dx, c in ((n - 5, CYAN), (5 - n, '#ff07e8')):
                moved = np.roll(solid, dx, 1)
                moved[:, :6] = moved[:, -6:] = False     # nothing comes round the edge
                split.fill(moved, c)
            out = split.put(out)
            d = np.hypot(A.xx - x, A.yy - y)
            t.fill(abs(d - 14 - (n - 2) * 13) < 2.6 - (n - 2) * .6, SILK)
    return out.put(t).a


def build(name):
    strip = np.concatenate([frame(name, i) for i in range(N)], axis=1)
    Image.fromarray(strip, 'RGBA').save(DEST / f'duo-{name}.png', optimize=True)
    return name


DEST = Path(__file__).parent.parent / 'web' / 'sprites'
if __name__ == '__main__':
    with Pool(6) as pool:
        pool.map(build, sys.argv[1:] or list(SKITS), chunksize=1)
