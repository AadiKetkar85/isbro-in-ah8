"""Thirty more skits for the start screen, drawn with the tools in duo.py.

Run python art/duo_more.py (or name skits to rebuild): it writes web/sprites/duo-<name>.png and the list of every skit, duo.js.
"""
import json
import math
import sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
import animate as A
import duo as D
import mini as M
import sling as S
from animate import CORAL, CYAN, GREEN, INK, PINK, STEEL, WHITE, WOOD, WOOD2, YELLOW, Layer, heart, sparkle
from duo import G, H, N, SILK, W, anger, big, door, ease, floor, lying, picture, pillow, samosa, small, step, sweat, text, web_line, zeds

BLUE, RAIN, LINE, ORANGE, RED = '#3860be', '#8fdcff', '#8fb8d8', '#ff9a3c', '#e8303a'
D.FONT.update({'B': 'XX.X.XXX.X.XXX.', 'C': 'XXXX..X..X..XXX', 'D': 'XX.X.XX.XX.XXX.', 'E': 'XXXX..XX.X..XXX', 'L': 'X..X..X..X..XXX', 'O': 'XXXX.XX.XX.XXXX', 'R': 'XX.X.XXX.X.XX.X', 'T': 'XXX.X..X..X..X.', 'Y': 'X.XX.X.X..X..X.', '5': 'XXXX..XXX..XXXX'})
MORE = {}


def skit(*hits):
    """Adds a skit. Each hit is (frame, x, y): when and where an impact lands."""
    def keep(draw):
        MORE[draw.__name__] = (draw, [list(h) for h in hits])
        return draw
    return keep


# ---- Shared props ------------------------------------------------------------------
def bed(f, i, dx=0, dy=0, look='shut', mouth=None, awake=False, **kw):
    """Him in bed, as in the wake skit. Returns his arms, to lay over the blanket."""
    breath = 0 if awake else i // 3 % 2
    f.box(6 + dx, 50 + dy, 66, 48, WOOD2)
    pillow(f, 14 + dx, 60 + dy, 50, 32)
    over, _ = big(f, 39 + dx, 26 + dy + breath, look=look, mouth=('open' if breath else '') if mouth is None else mouth, lower=False, arms=False, tilt=0 if awake else -2, **kw)
    f.box(4 + dx, 91 + dy, 70, 13, BLUE).rect(5 + dx, 92 + dy, 68, 2, '#9be4fa')
    return over


def clock(f, x, y, on=0, r=5):
    x += on
    f.oval(x - 3, y - r, 2, 2, YELLOW, INK).oval(x + 3, y - r, 2, 2, YELLOW, INK).oval(x, y, r, r, CORAL, INK).oval(x, y, r - 2, r - 2, WHITE)
    return f.rect(x, y - 2, 1, 3, INK).rect(x, y, 2, 1, INK)


def cup(f, x, y, i):
    f.box(x + 5, y + 1, 4, 5, WHITE).box(x - 5, y - 1, 11, 9, WHITE).rect(x - 4, y, 9, 2, '#b5713a')
    for k in range(2):
        f.rect(x - 2 + k * 4 + i // 2 % 2, y - 5 - (i + k) % 3, 1, 2, WHITE)
    return f


def dashes(f, i, y=101, speed=8, c='#5f8fb4'):
    for k in range(5):
        f.rect((k * 28 - i * speed) % 140 - 14, y, 12, 1, c)


def rush(f, i, ys, x0=0, x1=W):
    for k, y in enumerate(ys):
        x = x0 + (k * 37 - i * 17) % max(1, x1 - x0)
        f.rect(x, y, 14, 1, LINE)


def stars(f, x, y, i, r=11):
    for k in range(3):
        a = i * .8 + k * 2.1
        sparkle(f, round(x + r * math.cos(a)), round(y + 3 * math.sin(a)), k % 2)


def puff(f, x, y, n, c=WHITE):
    """A cloud of smoke, n frames old."""
    for k in range(7):
        a = k * .9
        f.oval(x + math.cos(a) * (6 + n * 4), y + math.sin(a) * (5 + n * 3), max(.6, 7 - n * 1.6), max(.6, 6 - n * 1.5), c)


def sized(pic, k):
    return np.array(Image.fromarray(pic).resize((max(1, round(pic.shape[1] * k)), max(1, round(pic.shape[0] * k))), Image.Resampling.NEAREST))


# ---- Waking him up -------------------------------------------------------------------
@skit((16, 56, 60))
def alarms(i, b, f, t):
    """Ten alarms, one slap."""
    spots = [(12, 43), (28, 37), (45, 37), (62, 43), (79, 52), (100, 47), (88, 38), (72, 28), (52, 23), (33, 23)]
    after = i > 15
    over = bed(f, i, look='shut' if i < 10 or i > 19 else 'left' if i < 14 else 'shut', mouth='chew' if 9 < i < 20 else None, awake=9 < i < 20)
    if 13 <= i < 20:
        f.line(52, 76, 76, 62 if i < 15 else 80, INK, 9).line(52, 76, 76, 62 if i < 15 else 80, A.ORANGE, 6.4).oval(78, 60 if i < 15 else 82, 5, 5, A.SKIN, INK)
    if not after:
        for n, (x, y) in enumerate(spots):
            if i >= n:
                clock(f, x, y, (i + n) % 3 - 1)
                if (i + n) % 2:
                    t.line(x - 8, y - 6, x - 10, y - 8, YELLOW).line(x + 8, y - 6, x + 10, y - 8, YELLOW)
    elif i < 24:
        n = i - 16
        for k, (x, y) in enumerate(spots):
            a = math.atan2(y - 60, x - 56)
            f.rect(x + math.cos(a) * n * 9, y + math.sin(a) * n * 7 + n * n, 3, 3, (CORAL, YELLOW, WHITE)[k % 3])
    if after:
        zeds(t, 62, 48, i)
    small(f, 98, L=(-8, -17) if not after else None, R=(8, -17) if not after else None, look='shut' if i < 12 else 'joy' if i < 16 else 'wide' if i < 24 else 'shut', mouth='open' if 15 < i < 24 else 'chew', k=int(i > 27))
    if i > 25:
        sweat(t, 109, 68)


@skit()
def bucket(i, b, f, t):
    """The water comes back."""
    bed(f, i)
    opened = 10 <= i < 23
    if opened:
        f.line(52, 90, 52, 40, INK, 2)
        d = ((A.xx - 48) / 33) ** 2 + ((A.yy - 46) / 21) ** 2
        up = A.yy <= 46
        f.fill((d <= 1) & up, INK).fill(((A.xx - 48) / 32) ** 2 + ((A.yy - 45) / 19.5) ** 2 <= up, CORAL).fill((((A.xx - 48) / 32) ** 2 + ((A.yy - 45) / 19.5) ** 2 <= up) & (abs(A.xx - 48) < 10), WHITE)
        f.oval(52, 88, 3, 3, A.SKIN, INK)
    wet, throw = i >= 15, 7 <= i < 13
    _, h = small(f, 98, -2 if throw else 0, L=(-9, -17) if throw or i > 26 else (-6, -8), R=(-2, -16) if throw else (5, -8), look='shut' if wet and i < 24 else 'wide' if 12 < i < 15 else 'left', mouth='open' if throw else 'chew', tilt=-3 if throw else 0, k=int(i > 20 and i % 8 < 4))
    x, y = (84, 68) if throw else (90, 86)
    if i < 24:
        f.box(x - 6, y - 5, 13, 11, STEEL).rect(x - 5, y - 4, 11, 2, RAIN if i < 8 else '#5a6570')
    if 8 <= i < 18:
        n = i - 8
        for k in range(16):
            u = n / 4 - k * .05
            if 0 <= u < 1:                                # going
                t.rect(82 - u * 26, 64 - 34 * math.sin(u * 2.2) + k % 4 * 3, 3, 4, RAIN)
            elif 1 <= u < 2:                              # and coming back
                t.rect(58 + (u - 1) * 42, 36 - 16 * math.sin((u - 1) * 3) + (u - 1) * 40 + k % 4 * 3, 3, 4, RAIN)
    if wet:
        f.oval(98, G + 1, min(12, (i - 14) * 2), 2, RAIN)
        for k in range(4):
            t.rect(88 + k * 6, 72 + (i * 4 + k * 9) % 26, 1, 3, RAIN)
    zeds(t, 72 if opened else 62, 30 if opened else 50, i)


@skit()
def chai(i, b, f, t):
    """He floats after it without waking up."""
    floor(b)
    b.box(2, 62, 34, 36, WOOD2).box(1, 84, 42, 14, BLUE).rect(2, 85, 40, 2, '#9be4fa')
    pillow(b, 5, 68, 26, 14)
    got = i >= 23
    x = ease(i, 5, 22, 24, 58)
    y = ease(i, 3, 8, 16, -9) if not got else ease(i, 23, 25, -9, 0)
    wob = round(1.5 * math.sin(i)) if 5 < i < 23 else 0
    big(f, x, y + wob, L=(-13, -30 + wob) if not got else (-4, -24), R=(14, -30 - wob) if not got else (4, -24), look='shut' if i < 27 else 'joy', mouth='smile' if i > 3 else '', tilt=3 if 4 < i < 23 else 0, legs=(2, 5) if 5 < i < 23 else (0, 0))
    sx = ease(i, 5, 22, 76, 96)
    _, h = small(f, sx, L=(-7, -15), R=(3, -13), look='left', mouth='open' if i % 6 < 3 else '', legs=step(i, 2) if 5 < i < 22 else (0, 0), tilt=1)
    if not got:
        tip = x + 24, 36
        f.line(*h['L'], *tip, INK, 2.6).line(*h['L'], *tip, WOOD, 1)
        t.line(tip[0], tip[1], tip[0], 46, SILK)
        cup(t, round(tip[0]), 48, i)
    else:
        cup(f, round(x) + 1, 68, i)
        heart(t, round(x) + 20, 40 - (i - 23) * 2, PINK, i % 2)
    if i < 6:                                             # still tucked in
        f.box(1, 86, 42, 12, BLUE).rect(2, 87, 40, 2, '#9be4fa')
        f.a[G + 1:] = 0
        zeds(t, 44, 48, i)


@skit((17, 88, 74))
def rooster(i, b, f, t):
    """Cock-a-doodle-pillow."""
    bed(f, i, look='shut' if i < 12 or i > 17 else 'left', mouth='chew' if 11 < i < 18 else None, awake=11 < i < 18)
    crow = i < 16
    if i < 17:
        lift = -(i % 4 < 2) * 3 if crow else 0
        for k in range(3):                                # tail
            f.line(102, G - 8 + lift, 109 - k, G - 20 + k * 6 + lift, INK, 4.4).line(102, G - 8 + lift, 109 - k, G - 20 + k * 6 + lift, (GREEN, CYAN, YELLOW)[k], 2)
        small(f, 92, lift, L=(-10, -15 - lift), R=(9, -15 - lift), look='joy' if crow else 'wide', mouth='', tilt=-2 if crow else 0)
        y = 68 + lift
        f.art(86, y - 9, ['.X.X.X..', 'XXXXXXX.', 'XXXXXXXX'], RED)
        f.box(83, y + 12, 7, 4 + 2 * (i % 4 < 2), ORANGE).rect(87, y + 17, 3, 4, RED)
        if crow and i % 4 < 2:
            for k in range(3):
                t.line(80 - k * 3, y + 6 + k * 5, 75 - k * 3, y + 4 + k * 6, YELLOW, 1.6)
    if 13 <= i < 17:
        u = (i - 13) / 4
        pillow(f, round(44 + u * 34), round(58 - 14 * math.sin(u * 3)), 22, 14)
    if i >= 17:
        f.put(np.rot90(picture(small, look='shut', mouth='open'), 3), 74, 74)
        pillow(f, 90, 72, 20, 14)
        for k in range(8):
            u = i - 17
            t.rect(70 + (k * 11 + u) % 40, 40 + (k * 7 + u * 3) % 54, 3, 1 + k % 2, WHITE)
        stars(t, 84, 68, i, 8)
        zeds(t, 62, 50, i)


@skit()
def bedrace(i, b, f, t):
    """The bed is now a vehicle."""
    floor(b)
    dashes(b, i, 101, 11)
    rush(b, i, (14, 26, 38, 57))
    x = 110 - i * 9
    for k, sign in ((0, 'AH8'), (24, 'NAB')):
        sx = x + 40 + k * 9
        if 0 <= sx < 84:
            b.rect(sx + 12, 40, 2, 58, WOOD2).box(sx, 26, 28, 15, WHITE)
            text(b, sx + 3, 28, sign, INK, 2)
    j = -(i % 3 == 0) - (6 if i in (14, 15) else 3 if i in (13, 16) else 0)
    bed(f, i, 4, j - 6)
    f.a[99 + min(0, j):] = 0                              # nothing hangs out below
    for wx in (18, 66):
        f.oval(wx, 94 + (j < -2) * j // 2, 5, 5, INK).oval(wx, 94 + (j < -2) * j // 2, 2, 2, STEEL).rect(wx + 3 * math.cos(i), 94 + 3 * math.sin(i) + (j < -2) * j // 2, 1, 1, WHITE)
    _, h = small(f, 88, j - 5, L=(6, -14), R=(11, -13), look='joy' if i > 12 else 'right', mouth='open', tilt=-2)
    f.box(74, 90 + j, 30, 5, WOOD2).line(100, 90 + j, 102, 78 + j, INK, 2).oval(102, 77 + j, 2, 5, CORAL, INK)
    f.line(82, 74 + j, 70 - i % 2 * 3, 72 + j + i % 3, CYAN, 3)      # his scarf
    zeds(t, 40, 40 + j, i)


@skit()
def later(i, b, f, t):
    """Five more minutes."""
    season = min(3, i // 7)
    for k in range(12):
        x, y = (k * 23 + i * (2, 0, 3, 1)[season]) % W, (k * 31 + i * (3, 0, 4, 3)[season]) % 96
        if season == 1:
            continue
        b.rect(x, y, 2 + (season == 2), 2, (PINK, YELLOW, ORANGE, WHITE)[season])
    if season == 1:
        b.oval(16, 16, 8, 8, YELLOW)
        for k in range(8):
            a = k * math.pi / 4 + i * .2
            b.line(16 + 11 * math.cos(a), 16 + 11 * math.sin(a), 16 + 15 * math.cos(a), 16 + 15 * math.sin(a), YELLOW, 1.6)
    if i > 24:
        b.rect(0, G - 2, W, 3, WHITE)
    bed(f, i)
    f.oval(56, 24, 12, 12, WHITE, INK)
    a = i * 1.1
    f.line(56, 24, 56 + 8 * math.cos(a), 24 + 8 * math.sin(a), INK, 1.6).line(56, 24, 56 + 5 * math.cos(a / 5), 24 + 5 * math.sin(a / 5), CORAL, 1.6)
    small(f, 96, L=(-5, -14) if i < 8 else None, look='left' if i < 8 else 'shut' if i % 8 > 5 else 'down' if i > 20 else 'left', mouth='chew', k=int(i > 20))
    n = min(24, max(0, i - 5))
    if n > 1:                                             # the beard
        for r in range(n):
            wide = max(1, round(7 - r * .22))
            f.rect(96 - wide, 81 + r if 81 + r < G else G - 1, wide * 2, 1, WHITE if (r + i // 4) % 4 else STEEL)
        f.rect(93, 81, 6, 1, INK)
    if i > 24:
        f.rect(86, 63, 20, 2, WHITE).rect(89, 62, 13, 1, WHITE)
    zeds(t, 64, 50, i)


# ---- Finding him ----------------------------------------------------------------------
@skit()
def detective(i, b, f, t):
    """The footprints are his own."""
    big(f, 56, -14, look='shut' if i < 24 else 'joy', mouth='' if i < 24 else 'smile', R=(3, -36) if i > 23 and i % 4 < 2 else None)
    at = lambda n: (56 + 42 * math.cos(n * .27 + 2.6), 84 + 8 * math.sin(n * .27 + 2.6))
    for n in range(min(i, 23)):
        x, y = at(n)
        b.rect(x - 3, y + 7, 2, 3, LINE).rect(x + 2, y + 6, 2, 3, LINE)
    n = min(i, 23)
    x, y = at(n)
    right = math.sin(n * .27 + 2.6) < 0
    layer = Layer()
    lost = i > 23
    _, h = small(layer, x, round(y) - 91, L=(-8, -9) if not lost else (-8, -17), R=(8, -9) if not lost else (8, -17), look='down' if not lost else 'wide' if i < 28 else 'shut', mouth='chew', tilt=0 if lost else 1.5 if right else -1.5, legs=step(i, 1) if not lost else (0, 0))
    if not lost:
        s = 1 if right else -1
        hx, hy = h['R' if right else 'L']
        layer.line(hx, hy, hx + s * 3, hy + 2, WOOD, 2).oval(hx + s * 6, hy + 4, 4, 4, '#c8f0ff', INK)
        layer.rect(x - 11, round(y) - 26, 22, 2, INK).box(x - 7, round(y) - 32, 15, 7, '#b07042').rect(x - 6, round(y) - 27, 13, 1, INK)
    if y < 82 and not lost:                               # he passes behind him
        keep = f.a.copy()
        f.a[:] = 0
        f.put(layer)
        f.put(keep)
    else:
        f.put(layer)
    if lost:
        text(t, round(x) - 3, round(y) - 46 - i % 2, '?' if i < 28 else '!', YELLOW, 2)


@skit()
def radar(i, b, f, t):
    """Beep. Beep. Beepbeepbeep."""
    floor(b)
    found = i > 23
    x = ease(i, 0, 23, 34, 84)
    bx = ease(i, 2, 24, -20, 52)
    big(f, bx, -(i % 4 == 1) if not found else 0, L=(-11, -34) if not found else None, R=(11, -34 + i % 2 * 2) if found else (8, -36), look='right' if not found else 'joy', mouth='chew' if not found else 'smile', legs=step(i, 4) if not found else (0, 0))
    _, h = small(f, x, L=(4, -10) if not found else (-9, -17), R=(8, -10) if not found else (9, -17), look='down' if i < 18 else 'right' if not found else 'wide', mouth='chew' if not found else 'open', legs=step(i // 2, 1) if not found else (0, 0), tilt=1 if not found else 0)
    if not found:
        gx, gy = round(x) + 14, 84
        f.box(gx - 5, gy - 6, 12, 12, '#48645f').rect(gx - 3, gy - 4, 8, 8, '#0f5a3a').rect(gx - 3 + i % 8, gy - 4, 1, 8, GREEN).line(gx + 5, gy - 7, gx + 7, gy - 13, STEEL)
        every = 6 if i < 9 else 4 if i < 16 else 2
        n = i % every
        d = np.hypot(A.xx - gx - 7, A.yy - gy + 13)
        t.fill((abs(d - 3 - n * 4) < .8) & (A.yy < gy - 9), CORAL if every == 2 else GREEN)
        if every == 2:
            t.rect(gx - 2, gy - 3, 3, 3, CORAL)
    else:
        text(t, 82, 46 - i % 2, '!', CORAL, 2)


@skit()
def hide(i, b, f, t):
    """He is behind the pole, obviously."""
    floor(b)
    big(f, 70, look='shut' if i < 24 else 'joy', mouth='chew' if i < 24 else 'smile', L=(-6, -14), R=(6, -14), k=0)
    f.box(67, 2, 7, 97, STEEL).rect(68, 3, 1, 95, WHITE)
    if i < 9:
        small(f, 20, L=(-2, -17), R=(2, -17), look='shut', mouth='open' if i % 3 else 'chew')
        f.rect(12, 74, 17, 5, M.RED)
        for k in range(3 - i // 3):
            t.rect(14 + k * 6, 54, 3, 3, YELLOW)
    elif i < 25:
        x = ease(i, 9, 14, 20, 38) if i < 19 else ease(i, 19, 24, 38, 100)
        look = ['right', 'right', 'right', 'right', 'right', 'right', 'left', 'right', 'left', 'right'][min(9, i - 9)]
        small(f, x, L=(-7, -17) if 14 < i < 19 else None, look=look, mouth='chew', legs=step(i, 2) if i < 14 or i > 18 else (0, 0))
        if 14 < i < 19:
            text(t, 36, 46 - i % 2, '?', YELLOW, 2)
    else:
        small(f, 100, L=(-8, -14), R=(8, -14), look='' if i < 29 else 'shut', mouth='chew')
        text(t, 98, 46, '?', WHITE, 2)


@skit()
def doors(i, b, f, t):
    """Not this one. Not this one. Cow."""
    floor(b)
    n, k = min(2, i // 10), i - min(2, i // 10) * 10
    opened = k > 2
    door(f, 66, ('AH5', 'AH1', 'AH?')[n].replace('1', 'I'), w=42, h=64, opened=opened)
    if opened and n == 0:                                 # eyes in the dark
        for x, y in ((74, 50), (88, 60), (78, 76)):
            f.rect(x, y, 3, 1 if k == 6 else 3, YELLOW).rect(x + 7, y, 3, 1 if k == 6 else 3, YELLOW)
    elif opened and n == 1:                               # small one in the shower
        small(f, 87, L=(-4, -10), R=(4, -10), look='wide', mouth='open')
        f.oval(87, 66, 11, 6, PINK, INK).box(76, 82, 23, 16, WHITE).rect(80, 84, 2, 13, CYAN).rect(88, 84, 2, 13, CYAN).rect(95, 84, 2, 13, CYAN)
        for q in range(5):
            f.rect(70 + q * 8, 36 + (i * 5 + q * 7) % 26, 1, 3, RAIN)
    elif opened:
        x = 86 - min(6, k)
        f.oval(x + 8, 84, 16, 13, WHITE, INK).oval(x + 14, 80, 5, 5, INK)
        f.line(x - 9, 48, x - 13, 42, INK, 3.6).line(x + 9, 48, x + 13, 42, INK, 3.6).line(x - 9, 48, x - 13, 42, '#f0d9a0', 1.4).line(x + 9, 48, x + 13, 42, '#f0d9a0', 1.4)
        f.oval(x - 13, 54, 5, 2.6, WHITE, INK).oval(x + 13, 54, 5, 2.6, WHITE, INK)
        f.oval(x, 58, 11, 13, WHITE, INK).oval(x + 5, 53, 4.6, 5, INK).rect(x - 6, 53, 3, 4, INK).rect(x + 4, 53, 3, 4, WHITE).rect(x + 5, 54, 2, 3, INK)
        f.oval(x, 67, 9, 6, PINK, INK).rect(x - 4, 66, 2, 2, INK).rect(x + 3, 66, 2, 2, INK)
        if k > 5:                                         # a kiss
            f.oval(x - 13, 66 - i % 2 * 3, 7, 2.6, CORAL, INK)
    if n < 2 or k < 6:
        big(f, 34, R=(13, -30) if k in (2, 3) else None, look='right' if k < 4 else 'wide' if k < 8 else 'shut', mouth='smile' if k < 4 else 'open' if k < 8 else 'chew', legs=step(i, 2) if k < 2 else (0, 0))
    else:
        big(f, 40, look='shut', mouth='chew', tilt=-2 + i % 2, L=(-10, -14), R=(10, -14))
    if n == 2 and k > 6:
        heart(t, 60, 30 - (k - 7) * 3, PINK, True)


# ---- Food and more finding -------------------------------------------------------------
@skit()
def claw(i, b, f, t):
    """The prize is asleep."""
    floor(b)
    b.box(2, 4, 72, 94, '#7a2f8a', INK).rect(6, 18, 64, 62, '#1b2c4a').rect(4, 6, 68, 9, YELLOW)
    for k in range(6):
        b.oval(10 + k * 11, 10, 2, 2, (CORAL, CYAN)[(k + i // 2) % 2])
    b.box(8, 84, 22, 13, '#12151c')
    prize = sized(picture(big, look='shut' if i < 25 else 'joy', mouth='' if i < 25 else 'smile'), .6)
    ph, pw = prize.shape[:2]
    down = ease(i, 3, 9, 24, 40) if i < 11 else ease(i, 11, 16, 40, 24)
    cx = 48 if i < 16 else ease(i, 16, 21, 48, 20)
    py = 80 - ph if i < 11 else round(80 - ph - (40 - down)) if i < 22 else min(98 - ph, 64 - ph + (i - 21) ** 2 * 6)
    f.put(prize, round(cx) - pw // 2, round(py))
    for k, c in enumerate((CORAL, GREEN, YELLOW, CYAN, PINK, ORANGE, GREEN)):
        f.oval(33 + k * 6, 77 + k % 2 * 2, 4, 4, c, INK) if k * 6 + 37 < 71 else None
    cy = down - 6 if i < 11 else round(py) - 2
    if i < 22:
        t.line(cx, 18, cx, cy, STEEL, 2).rect(round(cx) - 5, round(cy), 11, 3, STEEL)
        g = 10 if i < 9 else 7
        for s in (-1, 1):
            t.line(cx + s * 4, cy + 2, cx + s * g, cy + 8, STEEL, 2).line(cx + s * g, cy + 8, cx + s * (g - 4), cy + 14, STEEL, 2)
    f.box(75, 80, 9, 5, STEEL).line(80, 80, 80 + (i % 4 - 1 if i < 22 else 0), 74, INK, 2).oval(80 + (i % 4 - 1 if i < 22 else 0), 73, 2, 2, RED)
    small(f, 98, L=(-10, -15) if i < 23 else (-9, -18 - i % 2 * 2), R=(9, -18 - i % 2 * 2) if i > 22 else None, look='left' if i < 23 else 'joy', mouth='chew' if i < 12 else 'open')
    if i > 23:
        heart(t, 42, 52 - (i - 24) * 3, PINK, i % 2)
    else:
        zeds(t, min(62, round(cx) + 14), max(26, round(py)), i)


@skit()
def poster(i, b, f, t):
    """He helps to put up his own poster."""
    floor(b)
    slope = 0 if i > 8 else i % 2
    b.box(20, 3 + slope, 46, 54, '#f2e6c4', WOOD2)
    text(b, 28, 6 + slope, 'LOST', CORAL, 2)
    b.put(A.head('joy', 'smile'), 23, 20 + slope)
    helps = i < 14
    big(f, 88, L=(-15, -34) if helps else (-4, -30) if i < 25 else None, R=(12, -34) if i > 27 else None, look='left' if i < 25 else 'joy', mouth='smile' if helps or i > 24 else 'chew')
    looks = 'left' if i < 14 else ['', 'right', '', 'right'][(i - 14) // 3] if i < 26 else 'wide'
    hit = helps and i % 4 < 2
    _, h = small(f, 42, L=(-6, -16) if i < 25 else (-9, -17), R=(8, -17 + 3 * hit) if helps else None if i < 25 else (9, -17), look=looks, mouth='chew' if i < 26 else 'open')
    if helps:
        x, y = h['R']
        f.line(x, y, x + 3, y - 6, WOOD, 2).box(round(x), round(y) - 9, 8, 4, STEEL)
        if hit:
            sparkle(t, 58, 60, True)
    elif i < 26:
        text(t, 40, 58 - i % 2, '?', YELLOW)
    else:
        text(t, 50, 58 - i % 2, '!', CORAL, 2)


def pigeon(f, x, y, i):
    x, y = round(x), round(y)
    f.oval(x, y, 7, 4.6, STEEL, INK).oval(x + 6, y - 5, 3.6, 3.6, '#7a86a8', INK).rect(x + 7, y - 6, 1, 1, ORANGE).rect(x + 9, y - 5, 3, 2, ORANGE)
    up = -9 if i % 2 else 5
    return f.line(x - 1, y - 1, x - 5, y + up, INK, 5).line(x - 1, y - 1, x - 5, y + up, WHITE, 3)


@skit()
def standoff(i, b, f, t):
    """One samosa, two friends, one pigeon."""
    floor(b)
    taken = i >= 19
    tight = 8 <= i < 17
    big(f, 24, L=(-13, -22) if not taken else None, R=(13, -22) if not taken else None, look='right' if not taken else 'wide' if i < 26 else 'shut', mouth='chew' if not taken else 'open' if i < 26 else 'chew', tilt=int(tight and i % 2))
    small(f, 92, L=(-9, -9) if not taken else (-8, -16), R=(9, -9) if not taken else (8, -16), look='left' if not taken else 'wide' if i < 26 else 'shut', mouth='chew' if not taken else 'open' if i < 26 else 'chew')
    f.box(44, 80, 26, 5, WOOD).rect(47, 85, 3, 13, WOOD2).rect(64, 85, 3, 13, WOOD2).oval(57, 79, 9, 2, WHITE, INK)
    if i < 14:                                            # tumbleweed
        x = 118 - i * 10
        b.oval(x, 92 - i % 3 * 3, 5, 5, WOOD, WOOD2).line(x - 3, 90 - i % 3 * 3, x + 3, 94 - i % 3 * 3, YELLOW)
    if tight:
        for x, y in ((40, 48), (78, 70)):
            sweat(t, x, y + i % 4)
    if 13 <= i < 26:
        u = i - 19
        x, y = 57 + u * 11, 66 - abs(u) * 8
        pigeon(t, x, y, i)
        if taken:
            samosa(t, x + 11, y - 3)
    if not taken:
        samosa(f, 57, 72)
    if i > 25:
        t.rect(56 + (i // 2) % 2, 68 + (i - 26) * 2, 4, 2, STEEL)
        sweat(t, 40, 54), sweat(t, 104, 72)


@skit((23, 68, 66))
def maggi(i, b, f, t):
    """One noodle. Neither lets go."""
    floor(b)
    near = ease(i, 14, 23, 0, 1)
    x = 94 - near * 26
    y = -near * 16 if i < 24 else -16 if i < 26 else 0
    joined = i < 23
    big(f, 28, L=(-6, -24), R=(12, -24) if not joined else (6, -24), look='right' if i < 23 else 'wide' if i < 27 else 'joy', mouth='chew', k=i % 2)
    if joined or i < 26:
        small(f, x, y, L=(-9, -16) if near else (-5, -12), R=(9, -16) if near else (5, -12), look='left' if i < 14 else 'wide', mouth='chew', legs=step(i, 3) if near else (0, 0), tilt=-near * 2)
    else:
        small(f, 80, look='shut' if i < 29 else 'joy', mouth='chew', L=(-3, -15), R=(3, -15))
        heart(t, 58, 52 - (i - 26) * 3, PINK, True)
    f.oval(60, 95, 11, 5, CORAL, INK).rect(50, 91, 21, 3, WHITE) if near < .4 else None
    if joined:
        x0, y0, x1, y1 = 32, 64, x - 4, 78 + y
        prev = None
        sag = 16 * (1 - near) * (1 if i < 5 else .6 + .4 * (i % 2))
        for k in range(13):
            u = k / 12
            p = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + math.sin(u * math.pi) * sag + math.sin(u * 14 + i * 2) * 1.6
            if prev:
                t.line(*prev, *p, YELLOW, 2.2)
            prev = p


@skit()
def queue(i, b, f, t):
    """One very tall, very normal student."""
    floor(b)
    b.box(72, 40, 37, 15, WHITE)
    text(b, 75, 42, 'MESS', INK, 2)
    f.box(82, 74, 34, 25, WOOD).rect(82, 74, 34, 4, STEEL)
    for k in range(2):
        f.oval(92 + k * 14, 71, 6, 4, (CORAL, YELLOW)[k], INK)
        t.rect(91 + k * 14 + i // 2 % 2, 60 - (i + k * 2) % 4, 1, 3, WHITE)
    x = round(ease(i, 0, 17, 22, 56))
    sway = round(1.6 * math.sin(i * .8)) if i < 22 else 0
    open_ = i >= 22
    bob = -(i % 4 < 2) if i < 18 else 0
    small(f, x + sway, -50 + bob, L=(-9, -9), R=(9, -9) if i < 18 else (12, -13), look='right' if not open_ else 'wide', mouth='chew' if not open_ else 'open')
    if not open_:                                         # the coat
        f.rect(x - 14, 90, 9, 8, WHITE).box(x - 15, 93, 11, 6, '#3d3a48').box(x + 4, 93, 11, 6, '#3d3a48')
        for r in range(46):
            w = round(10 + r * .16)
            f.rect(x - w - 1 + sway * (46 - r) // 46, 47 + r + bob, w * 2 + 2, 1, INK).rect(x - w + sway * (46 - r) // 46, 47 + r + bob, w * 2, 1, '#b07042')
        f.rect(x - 1, 48, 1, 44, WOOD2)
        for r in (52, 74, 84):
            f.rect(x + 2, r, 2, 2, YELLOW)
        f.rect(x - 8, 60 + bob, 16, 7, INK)               # he peeps out
        for s in (-6, 2):
            f.rect(x + s, 62 + bob, 4, 1 if i % 9 == 8 else 4, WHITE).rect(x + s + 2, 62 + bob, 2, 1 if i % 9 == 8 else 3, INK)
    else:
        big(f, x, L=(-13, -26), R=(13, -26), look='joy', mouth='smile')
        for s in (-1, 1):
            f.line(x + s * 15, 60, x + s * 20, 94, INK, 8).line(x + s * 15, 60, x + s * 20, 94, '#b07042', 6)
        text(t, x + 16, 16 - i % 2, '!', CORAL, 2)
        small(f, x, -50, L=(-9, -9), R=(9, -9), look='wide' if i < 28 else 'shut', mouth='open' if i < 28 else 'chew')


def flame(f, x0, y, x1, i):
    n = max(1, round((x1 - x0) / 5))
    for c, k in ((RED, 1.), (ORANGE, .72), (YELLOW, .42)):
        for q in range(n + 1):
            u = q / n
            f.oval(x0 + (x1 - x0) * u * (.7 + .3 * k), y + math.sin(q * 1.7 + i * 2) * 1.6 * u, 4, max(1, (2 + 9 * u) * k), c)


@skit((9, 40, 62))
def spicy(i, b, f, t):
    """Too spicy for him, just right for toast."""
    floor(b)
    fire = 9 <= i < 25
    big(f, 26, L=(-9, -24), R=(3, -34) if i < 6 else (11, -20), look='joy' if i < 5 else 'wide' if i < 9 or fire and i % 4 < 2 else 'shut', mouth='smile' if i < 3 else 'chew' if i < 9 else 'open', tilt=i % 2 if 5 <= i < 25 else 0)
    if 5 <= i < 27:                                       # his face goes red
        face = (f.a[..., 0] > 190) & (abs(f.a[..., 1].astype(int) - 165) < 45) & (A.yy < 70) & (A.yy > 42) & (f.a[..., 2] < 170) & (f.a[..., 3] > 0)
        f.fill(face, '#ff7a5c')
        t.rect(12, 28 - i % 4, 2, 4, WHITE).rect(38, 26 - (i + 2) % 4, 2, 4, WHITE)
    if i < 5:
        f.line(31, 62, 38, 57, INK, 4).line(31, 62, 38, 57, RED, 2.4).rect(38, 54, 2, 3, GREEN)
    done = i >= 25
    _, h = small(f, 98, L=(-9, -14) if not done else (-3, -15), R=(-4, -11) if not done else (3, -15), look='left' if not done else 'joy', mouth='open' if i < 9 else 'chew')
    toast = '#f2e6c4' if i < 13 else '#dba25a' if i < 19 else '#a35a38'
    if fire:
        flame(t, 33, 62, 66 + i % 3 * 3, i)
    if not done:
        f.line(*h['L'], 82, 70, STEEL, 1.6)
        t.box(74, 60, 11, 11, toast, INK)
    else:
        t.box(93, 82, 10, 9, toast, INK).rect(100, 82, 3, 3 + i % 2, INK)
        heart(t, 96, 52 - (i - 25) * 2, PINK, i % 2)
        puff(t, 44, 60 - (i - 25) * 2, i - 24, STEEL) if i < 29 else None


# ---- Lil Bro's webs ------------------------------------------------------------------
def hang(f, sag, i=99):
    prev = {}
    for k in range(17):
        u = k / 16
        if u * 10 > i:
            break
        for q in range(3):
            p = 9 + 94 * u, 50 + q * 4 * math.sin(u * math.pi) + math.sin(u * math.pi) * sag
            if q in prev:
                web_line(f, *prev[q], *p, 1.4)
            prev[q] = p
        if k % 2:
            web_line(f, 9 + 94 * u, 50 + math.sin(u * math.pi) * sag, 9 + 94 * u, 50 + math.sin(u * math.pi) * (sag + 8), 1)


@skit()
def hammock(i, b, f, t):
    """He made it for himself."""
    floor(b)
    b.box(3, 32, 6, 67, WOOD).box(103, 32, 6, 67, WOOD)
    stolen = i >= 13
    sag = 10 if not stolen else [30, 22, 28, 24][i - 13] if i < 17 else 25 + (i // 4 % 2)
    if stolen:
        f.put(lying(big, look='shut' if i > 15 else 'joy', mouth='smile'), 25, round(50 + sag) - 33)
        zeds(t, 34, 28, i)
    hang(f, sag, i * 1.2)
    if i < 9:
        x = ease(i, 0, 8, 20, 92)
        _, h = small(f, x, L=(-9, -14), R=(9, -17), look='right', mouth='chew', legs=step(i, 2))
        web_line(t, h['R'][0], h['R'][1], min(103, 12 + i * 12), 52 + 10 * math.sin(min(1, i / 8) * math.pi))
    elif not stolen:
        small(f, 56, L=(-9, -17), R=(9, -17), look='joy', mouth='smile')
    elif i < 24:
        small(f, 92, look='wide' if i < 18 else 'shut', mouth='open' if i < 18 else 'chew', L=(-8, -14) if i < 18 else None, R=(8, -14) if i < 18 else None)
        text(t, 94, 46, '!' if i < 18 else '?', CORAL, 2) if i < 18 else sweat(t, 105, 68)
    else:                                                 # there is room on top
        drop = [22, 8, 0][min(2, i - 24)]
        f.put(lying(small, look='shut', mouth='smile'), 50, round(50 + sag) - 40 - drop)
        zeds(t, 62, 24, i + 4) if i > 26 else None


@skit()
def yoyo(i, b, f, t):
    """Around the world, still asleep."""
    b.box(2, 58, 34, 46, '#6b7894').rect(3, 59, 32, 3, WHITE)
    for k in range(6):
        b.rect(7 + k % 2 * 14, 68 + k // 2 * 11, 7, 6, (YELLOW, '#38445c')[(k * 5 + 1) % 3 > 0])
    ball = sized(picture(big, look='shut', mouth='smile'), .72)
    if i < 22:
        u = (1 - math.cos(i / 22 * 4 * math.pi)) / 2
        cx, cy, turn = 72, 34 + u * 44, i
    else:                                                 # round the world
        a = -math.pi / 2 + (i - 22) / 10 * 2 * math.pi
        cx, cy, turn = 68 + 14 * math.cos(a), 56 + 22 * math.sin(a), i
    _, h = small(f, 19, -40, L=(-6, -8), R=(9, -14 - (3 if i % 11 < 5 else 0)), look='right', mouth='open' if i > 21 else '')
    web_line(f, h['R'][0], h['R'][1], cx, cy, 1.4)
    f.oval(cx, cy, 22, 22, A.RUST, INK).oval(cx, cy, 20, 20, YELLOW).oval(cx, cy, 17, 17, '#22282c')
    pic = np.rot90(ball, turn // 2 % 4)
    f.put(pic, round(cx - pic.shape[1] / 2), round(cy - pic.shape[0] / 2))
    zeds(t, 94, max(20, round(cy) - 12), i)


@skit((10, 44, 62), (23, 38, 80))
def slingshot(i, b, f, t):
    """To class! And back to bed."""
    floor(b)
    if i < 19:
        f.line(62, 98, 62, 74, INK, 8).line(62, 98, 62, 74, WOOD, 5)
        for s in (-1, 1):
            f.line(62, 76, 62 + s * 11, 52, INK, 7).line(62, 76, 62 + s * 11, 52, WOOD, 4)
        b.box(80, 6, 29, 15, WHITE)
        text(b, 83, 8, 'NAB', INK, 2)
        b.line(84, 27, 100, 27, YELLOW, 2).line(96, 23, 101, 27, YELLOW, 2).line(96, 31, 101, 27, YELLOW, 2)
        if i < 10:
            pull = ease(i, 0, 8, 0, 14)
            x = 40 - pull
            for s in (-1, 1):
                web_line(f, 62 + s * 11, 53, x + 4, 72, 2.4)
            big(f, x, -4, look='shut' if i < 8 else 'wide', mouth='' if i < 8 else 'open')
            small(f, 92, L=(-9, -17), R=(9, -17), look='left', mouth='open' if i % 2 else 'chew')
        else:
            n = i - 10
            for s in (-1, 1):
                web_line(f, 62 + s * 11, 53, 62 + (4 - n) * (1 if n % 2 else -1) if n < 5 else 62, 62, 2.4)
            if n < 5:
                f.put(np.rot90(picture(big, look='wide', mouth='open'), 3), 40 + n * 24, 40 - n * 14)
                rush(t, i, (44, 56, 68), 0, 60)
            small(f, 92, L=(-7, -18), R=(8, -9), look='right' if n < 5 else 'joy', mouth='open' if n < 5 else 'smile')
            if n > 5:
                sparkle(t, 106, 34, n % 2)
        return
    fall = i < 23
    if fall:
        f.box(6, 50, 66, 48, WOOD2)
        pillow(f, 14, 60, 50, 32)
        f.box(4, 91, 70, 13, BLUE).rect(5, 92, 68, 2, '#9be4fa')
        f.put(picture(big, look='wide', mouth='open')[::-1], 20, -62 + (i - 19) * 22)
    else:
        bed(f, i, dy=[0, 4, 2, 0][min(3, i - 23)])
        zeds(t, 62, 50, i)
        if i < 27:
            for s in (-1, 1):
                puff(t, 38 + s * 38, 94, i - 23, STEEL)
    small(f, 98, look='left' if fall else 'wide' if i < 28 else 'shut', mouth='open' if i < 28 else 'chew', L=None if i < 28 else (-2, -17))


@skit((13, 56, 68))
def sneeze(i, b, f, t):
    """Aah... aah... web."""
    floor(b)
    if i < 13:
        near = i >= 9
        big(f, 34, look='right' if i < 8 else 'wide', mouth='' if i < 8 else 'chew', L=None, R=(13, -30) if i > 7 else None)
        small(f, 82, -2 if near else 0, L=(-7, -15) if i % 6 > 2 or near else (-5, -8), R=(7, -15) if i % 6 > 2 or near else (5, -8), look='shut', mouth='open' if i % 6 > 2 or near else 'chew', tilt=3 if near else 1.5 if i % 6 > 2 else 0)
        if i % 6 > 2 or near:
            text(t, 70 if not near else 62, 44, 'AH' if not near else 'AAH', YELLOW, 2)
        return
    for k in range(9):                                    # the web on the wall
        a = k * 2 * math.pi / 9 + .2
        web_line(b, 56, 48, 56 + 66 * math.cos(a), 48 + 60 * math.sin(a), 1.2)
    for r in (18, 32, 46):
        for k in range(9):
            a, c = k * 2 * math.pi / 9 + .2, (k + 1) * 2 * math.pi / 9 + .2
            web_line(b, 56 + r * math.cos(a), 48 + r * math.sin(a), 56 + r * math.cos(c), 48 + r * math.sin(c), 1.2)
    slip = max(0, i - 27) // 2
    f.put(np.rot90(picture(big, look='wide' if i < 19 else 'shut' if i < 25 else 'right', mouth='open' if i < 19 else 'chew', L=(-14, -30), R=(14, -30)), 1), 6, 10 + slip)
    f.put(picture(small, look='wide' if i < 19 else 'left' if i < 25 else 'joy', mouth='open' if i < 19 else 'chew', L=(-9, -17), R=(9, -17))[::-1], 70, 46)
    for x0, y0, x1, y1 in ((42, 14, 52, 48), (52, 12, 44, 50), (68, 76, 100, 70), (70, 66, 98, 78)):
        web_line(t, x0, y0 + slip, x1, y1 + slip, 1.8)
    if 19 <= i < 25:
        anger(t, 28, 2)
    if i > 24:
        sweat(t, 104, 62)


# ---- Big versus small ----------------------------------------------------------------
@skit((8, 26, 84))
def seesaw(i, b, f, t):
    """Houston, we have a Lil Bro."""
    if 13 <= i < 24:                                      # space
        for k in range(22):
            b.rect((k * 37 + 5) % W, (k * 53 + 9) % 90, 1 + (k + i) % 5 // 4, 1 + (k + i) % 5 // 4, WHITE)
        b.oval(56, 128, 70, 40, '#2f7fd0', INK).oval(36, 100, 14, 6, GREEN).oval(74, 97, 12, 5, GREEN).oval(94, 18, 9, 9, '#e8e2c8', INK).oval(91, 16, 2, 2, STEEL)
        pic = np.rot90(picture(small, look='wide' if i < 19 else 'joy', mouth='open' if i < 19 else 'smile', L=(-9, -17), R=(9, -17)), (i - 13) // 3 % 4)
        x, y = 22 + (i - 13) * 6, 44 - round(8 * math.sin((i - 13) / 10 * math.pi))
        f.put(pic, x - pic.shape[1] // 2, y - pic.shape[0] // 2)
        d = np.hypot(A.xx - x, A.yy - y)
        t.fill(abs(d - 24) < .8, '#c8f0ff').line(x - 14, y - 12, x - 8, y - 17, WHITE, 1.6)
        return
    floor(b)
    hit = i >= 8
    ly, ry = (94, 76) if hit else (76, 94)
    f.line(14, ly, 98, ry, INK, 6).line(14, ly, 98, ry, CORAL, 4)
    f.fill((abs(A.xx - 56) <= (A.yy - 84) * .7) & (A.yy >= 84) & (A.yy < G), WOOD2)
    if i < 8:
        x, y = 26, -20 - [0, 4, 14, 22, 24, 16, 4, 0][i]
        big(f, x, max(y, -36) if i < 7 else -18, L=(-14, -30) if i > 1 else None, R=(14, -30) if i > 1 else None, look='joy', mouth='smile')
        small(f, 90, -7, look='left' if i < 5 else 'wide', mouth='chew')
    else:
        look = '' if i < 11 else 'wide' if i < 28 else 'joy'
        lands = i >= 28
        big(f, 26, -7, look=look, mouth='open' if i > 23 and not lands else 'smile', R=(8, -36) if 24 <= i < 28 else None)
        if i < 13:
            small(f, 90, -20 - (i - 8) * 19, L=(-9, -18), R=(9, -18), look='wide', mouth='open')
            rush_y = 80 - (i - 8) * 12
            for k in range(3):
                t.rect(82 + k * 8, rush_y, 1, 14, LINE)
        elif not lands:                                   # down again under a web parachute
            y = -66 + (i - 24) * 14
            x = 84
            _, h = small(f, x, y, L=(-8, -18), R=(8, -18), look='joy', mouth='smile')
            top = G + y - 44
            for s in (-1, 1):
                web_line(t, x + s * 7, G + y - 18, x + s * 15, top + 8, 1)
            t.fill((((A.xx - x) / 17) ** 2 + ((A.yy - top - 8) / 11) ** 2 <= 1) & (A.yy <= top + 8), WHITE)
            t.fill((((A.xx - x) / 17) ** 2 + ((A.yy - top - 8) / 11) ** 2 <= 1) & (A.yy <= top + 8) & (abs(A.xx - x) % 9 == 0), LINE)
        else:
            small(f, 90, -17, L=(-9, -17), R=(9, -17), look='joy', mouth='smile')
            sparkle(t, 104, 50, i % 2)


@skit()
def tug(i, b, f, t):
    """All his strength."""
    floor(b)
    yank = i >= 23
    slip = i % 4
    x = 88 - slip if not yank else ease(i, 23, 27, 86, 50)
    y = 0 if not yank else -[0, 20, 28, 16, 4, 0, 0, 0, 0][i - 23]
    over, hb = big(f, 26, L=(3, -34) if 8 <= i < 18 else None, R=(13, -20) if not yank else (12, -27) if i < 27 else (13, -14), look='shut' if 6 < i < 20 else 'joy' if i > 26 else 'right', mouth='yawn' if 8 <= i < 18 else 'smile' if i > 26 else '', k=0)
    if i < 27:
        _, hs = small(f, x, y, L=(-9, -11), R=(-6, -9), look='shut' if not yank else 'wide', mouth='open', tilt=3 if not yank else -2, legs=step(i, 3))
        a, c = hb['R'], hs['L']
        f.line(*a, *c, INK, 4).line(*a, *c, '#dba25a', 2)
        for k in range(1, 8):
            f.rect(a[0] + (c[0] - a[0]) * k / 8, a[1] + (c[1] - a[1]) * k / 8, 1, 2, WOOD2)
        f.line(a[0], a[1], a[0] - 2, a[1] + 12, '#dba25a', 2)
        if not yank:
            sweat(t, round(x) + 12, 62 + slip), sweat(t, round(x) - 14, 58 + (slip + 2) % 4)
            f.oval(x + 12, G - 2, 1 + slip, 1 + slip / 2, STEEL)
    else:
        small(f, 48, 0, L=(-8, -16), look='shut', mouth='chew', tilt=-2)
        heart(t, 56, 48 - (i - 27) * 3, PINK, True)


@skit((21, 62, 76))
def wrestle(i, b, f, t):
    """One finger."""
    floor(b)
    won = i >= 21
    if not won:
        strain = i > 3
        big(f, 32 + (i % 2 if strain else 0), L=(-8, -14), R=(14, -26), look='shut' if strain else 'joy', mouth='open' if strain and i % 4 < 2 else 'smile' if not strain else 'chew', tilt=2 if strain else 0)
        if strain:
            sweat(t, 8, 52 + i % 5), sweat(t, 54, 46 + (i + 2) % 5)
            anger(t, 48, 36) if i % 6 < 3 else None
    else:
        f.put(np.rot90(picture(big, look='wide' if i < 25 else 'shut', mouth='open'), 1), 0, 56 if i > 22 else 40)
        stars(t, 20, 54, i, 12)
    f.box(76, 86, 24, 13, WOOD)                           # a stool for him
    f.box(52, 80, 24, 5, '#8a6fe0').rect(62, 85, 4, 13, WOOD2) if not won else f.box(56, 80, 24, 5, '#8a6fe0').rect(66, 85, 4, 13, WOOD2)
    small(f, 88, -12, L=(-10, -14) if not won else (-10, -8), R=(3, -17) if 9 < i < 17 else (9, -18) if i > 24 else None, look='left' if i < 9 else 'shut' if i < 17 else 'left' if i < 25 else 'joy', mouth='yawn' if 9 < i < 17 else '' if i < 25 else 'smile')
    if not won:
        f.line(46, 72, 60, 72, INK, 6).line(46, 72, 60, 72, A.SKIN, 4).oval(62, 71, 5, 5, A.SKIN, INK)
        f.line(66, 71, 78, 72, INK, 4).line(66, 71, 78, 72, M.RED, 2.4)
    if won:
        text(t, 80, 40 - i % 2, '!', YELLOW, 2)


@skit((20, 56, 40))
def shadow(i, b, f, t):
    """What a hero."""
    lit = i >= 20
    b.box(2, 2, 108, 97, '#3a4a66' if lit else '#f4dfa0', INK).rect(3, 92, 106, 6, '#26344c' if lit else '#cda65a')
    pose = [((-14, -30), (14, -30)), ((-13, -14), (14, -32)), ((-14, -32), (13, -14))][i // 7 % 3]
    if not lit:
        dark = sized(picture(big, L=pose[0], R=pose[1]), 1.34)
        dark[dark[..., 3] > 0] = (52, 40, 78, 255)
        b.put(dark, 56 - dark.shape[1] // 2, 93 - dark.shape[0])
        b.rect(2, 2, 108, 1, INK)
        ps = [((-9, -17), (9, -17)), ((-8, -8), (9, -18)), ((-9, -18), (8, -8))][i // 7 % 3]
        small(f, 56, 0, L=ps[0], R=ps[1], look='joy' if i % 7 > 3 else '', mouth='smile')
        if i % 7 > 3:
            sparkle(t, 80, 74, i % 2, WHITE), sparkle(t, 32, 78, i % 2 == 0, WHITE)
    else:
        big(f, 60, -7, L=(-14, -30), R=(14, -30 - (i % 4 < 2) * 2) if i > 24 else (14, -30), look='joy', mouth='smile')
        small(f, 32 if i > 22 else 44, 0, look='wide' if i < 27 else 'shut', mouth='open' if i < 27 else 'chew', L=(-8, -14) if i < 27 else (-2, -17), R=(8, -14) if i < 27 else None)
        if i < 27:
            text(t, 28, 44 - i % 2, '!', CORAL, 2)


@skit()
def swap(i, b, f, t):
    """The potion works. Too well."""
    floor(b)
    changed = i >= 13
    if not changed:
        big(f, 28, L=(-8, -16), R=(4, -26) if i > 5 else (11, -24), look='shut' if i > 5 else 'joy', mouth='chew' if i % 2 else 'open')
        small(f, 84, L=(-3, -16) if i > 5 else (-9, -13), look='shut' if i > 5 else 'joy', mouth='chew' if i % 2 else 'open')
        for x, y, c in ((42 if i < 6 else 34, 72 if i < 6 else 64, GREEN), (74 if i < 6 else 81, 82 if i < 6 else 80, '#c77bff')):
            f.oval(x, y + 2, 4, 4, c, INK).box(x - 1, y - 6, 4, 5, WHITE)
            t.rect(x + i % 3 - 1, y - 9 - i % 4, 1, 1, c)
        if i > 10:
            puff(t, 28, 70, i - 11, GREEN), puff(t, 84, 82, i - 11, '#c77bff')
        return
    walk = i > 24
    tiny = sized(picture(big, look='wide' if i < 19 else 'shut' if walk else 'left', mouth='open' if i < 24 else 'chew', L=(-14, -30) if i % 4 < 2 else (-13, -14), R=(14, -30) if i % 4 < 2 else (13, -14)), .5)
    huge = sized(picture(small, look='down' if i < 19 else 'joy', mouth='smile', L=None if i < 19 else (-9, -12), R=None if i < 24 else (9, -17)), 2)
    f.put(huge, 78 - huge.shape[1] // 2, G + 1 - huge.shape[0])
    if not walk:
        hop = -(i % 4 < 2) * 3
        f.put(tiny, 18, G + 1 - tiny.shape[0] + hop)
        if i < 19:
            text(t, 26, 50, '?', YELLOW, 2)
        else:
            anger(t, 40, 62)
    else:                                                 # picked up and patted
        f.put(tiny, 26, G - 26 - tiny.shape[0] + 8)
        f.oval(37, 80, 8, 5, A.SKIN, INK).line(44, 79, 58, 74, INK, 9).line(44, 79, 58, 74, M.RED, 7)
        heart(t, 40, 34 - (i - 25) * 2, PINK, i % 2)
    if i < 17:
        puff(t, 28, 72, i - 13, GREEN), puff(t, 80, 60, i - 13, '#c77bff')


# ---- Best friends --------------------------------------------------------------------
@skit()
def dance(i, b, f, t):
    """They only know one step."""
    for k in range(4):
        for r in range(2):
            b.rect(k * 28 + (r * 14), 94 + r * 5, 14, 5, (CORAL, CYAN, YELLOW, '#c77bff')[(k + r + i // 4) % 4])
    b.line(56, 0, 56, 9, STEEL).oval(56, 15, 7, 7, STEEL, INK)
    for k in range(6):
        b.rect(51 + (k * 5 + i) % 10, 10 + k * 2, 2, 1, WHITE)
        a = k * 1.05 + i * .12
        b.rect(56 + 46 * math.cos(a), 34 + 26 * math.sin(a), 3, 3, (CORAL, CYAN, YELLOW)[k % 3])
    beat, same = i // 2, i >= 20
    up = -(i % 2) * 2
    s = 1 if beat % 2 else -1
    turn = i < 20 and i // 5 % 2 == 0                     # they take turns showing off
    bp = same or turn
    sp = same or not turn
    big(f, 32 + (s * 2 if bp else 0), -4 + (up if bp else 0), L=(-14, -32 if s < 0 else -14) if bp else (-8, -18), R=(14, -32 if s > 0 else -14) if bp else (8, -18), look='joy' if bp else 'right', mouth='smile' if bp else 'chew', tilt=s * 2 if bp else 0, legs=((3, 0) if s > 0 else (0, 3)) if bp else (0, 0))
    small(f, 84 + (s * 2 if sp else 0), -4 + (up if sp else 0), L=(-10, -18 if s < 0 else -8) if sp else (-6, -10), R=(10, -18 if s > 0 else -8) if sp else (6, -10), look='joy' if sp else 'left', mouth='open' if sp and not same else 'smile' if sp else 'chew', tilt=s * 2 if sp else 0, legs=((3, 0) if s > 0 else (0, 3)) if sp else (0, 0))
    if same:
        heart(t, 58, 52 - i % 6 * 2, PINK, i % 2)
        sparkle(t, 8, 40, i % 2), sparkle(t, 104, 46, i % 2 == 0)
    else:
        t.art(56 if turn else 62, 48 + i % 4, ['.XXX', '.X.X', 'XX.X', 'XXXX', '..XX'], CYAN)


@skit()
def scooter(i, b, f, t):
    """Hold on tight."""
    floor(b)
    dashes(b, i, 101, 12)
    rush(b, i, (12, 24, 36), 0)
    for k in range(2):                                    # palms going past
        x = (k * 80 + 200 - i * 10) % 160 - 24
        b.line(x, 98, x + 3, 58, WOOD2, 3)
        for a in (-2.8, -2.2, -1.2, -.4, .2):
            b.line(x + 3, 58, x + 3 + 13 * math.cos(a), 58 + 9 * math.sin(a), GREEN, 2.4)
    j = -(i % 3 == 0)
    flag = np.rot90(picture(small, look='wide' if i < 22 else 'joy', mouth='open', L=(-6, -18), R=(6, -18)), 3)
    fy, w = 54, flag.shape[1]
    for x in range(w):                                    # he flaps like a flag
        f.put(flag[:, x:x + 1], 8 + x, fy + round(3 * math.sin(i * 1.3 + x * .22) * (1 - x / w)))
    big(f, 68, -10 + j, R=(15, -20), L=(9, -18), look='joy' if i % 16 < 12 else 'shut', mouth='smile', lower=False, tilt=-1)
    f.line(8 + w - 5, 62, 54, 66, INK, 5).line(8 + w - 5, 62, 54, 66, M.RED, 3)
    f.box(44, 80 + j, 36, 7, '#3d3a48').box(46, 85 + j, 40, 8, CYAN).line(86, 91 + j, 92, 66 + j, INK, 7).line(86, 91 + j, 92, 66 + j, CYAN, 4.4)
    f.line(84, 66 + j, 95, 66 + j, INK, 3).oval(95, 72 + j, 3, 3, YELLOW, INK)
    f.line(68, 82 + j, 80, 82 + j, INK, 8).line(68, 82 + j, 80, 82 + j, WHITE, 6).line(80, 82 + j, 80, 90 + j, INK, 5).line(80, 82 + j, 80, 90 + j, A.SKIN, 3)
    for x in (52, 92):
        f.oval(x, 93, 6, 6, INK).oval(x, 93, 3, 3, STEEL).rect(x + 4 * math.cos(i), 93 + 4 * math.sin(i), 2, 2, WHITE)
    f.a[G + 2:] = 0
    for k in range(3):
        n = (i + k * 2) % 6
        t.oval(40 - n * 6, 90 - n, 1 + n * .6, 1 + n * .5, STEEL)


def brolly(f, x, y, r=33, tall=20, hand=44):
    f.line(x, y, x, y + hand, INK, 2)
    dome = lambda a, c: (((A.xx - x) / a) ** 2 + ((A.yy - y) / c) ** 2 <= 1) & (A.yy <= y)
    f.fill(dome(r, tall + 1), INK).fill(dome(r - 1, tall) & (A.yy < y), CORAL)
    return f.fill(dome(r - 1, tall) & (A.yy < y) & (abs(A.xx - x) < r * .3), WHITE)


@skit()
def monsoon(i, b, f, t):
    """Sharing is caring."""
    b.rect(0, G, W, 1, '#4d6a86').rect(58, G + 1, 54, 2, RAIN)
    kind = i >= 22
    ux = 32 if i < 18 else ease(i, 18, 22, 32, 50)
    for k in range(26):
        x, y = (k * 17 + 3) % W, (k * 29 + i * 9) % 98
        if not (abs(x - ux) < 33 and y > 24):
            b.rect(x, y, 1, 5, RAIN)
    brolly(f, round(ux), 27, 33, 19, 4)
    f.line(ux, 30, 45, 72, STEEL, 2)                      # the pole goes behind his head
    big(f, 30, R=(12, -26), look='joy' if i < 14 else 'right' if i < 22 else 'joy', mouth='smile' if i < 14 or kind else 'chew')
    f.oval(42, 71, 3, 3, A.SKIN, INK)
    small(f, 74, look='shut' if i % 8 < 5 or kind else 'left', mouth='chew', L=(-2, -14) if i > 6 else None, R=(2, -14) if i > 6 else None, k=int(i % 4 > 1))
    if not kind:                                          # the edge pours on him
        for k in range(5):
            t.rect(66 + k % 2 * 2, 30 + (i * 7 + k * 6) % 28, 2, 5, RAIN)
        for k in range(4):
            t.rect(62 + k * 8, 76 + (i * 4 + k * 7) % 22, 1, 3, RAIN)
    else:                                                 # moved over: now it pours exactly on him
        for k in range(12):
            t.rect(74 + (k * 5) % 14, 28 + (i * 8 + k * 5) % 32, 2, 6, RAIN)
        for s in (-1, 1):
            t.rect(76 + s * (6 + i % 3 * 3), 56 - i % 3 * 3, 2, 2, RAIN)
        anger(t, 94, 60)


def booth_pose(f, n, wob=0):
    if n == 0:
        big(f, 38, -2, L=(-8, -14), R=(13, -30), look='joy', mouth='smile'), small(f, 80, -2, L=(-9, -17), R=(9, -17), look='joy', mouth='smile')
    elif n == 1:
        big(f, 38, -2, L=(-13, -30), R=(6, -34), look='wide', mouth='open', tilt=3), small(f, 72, -30, L=(-9, -9), R=(9, -18), look='wide', mouth='open', tilt=-2)
    elif n == 2:
        big(f, 58, -2, look='shut', mouth='yawn', L=(-3, -34)), small(f, 32, -2, look='right', mouth='chew', L=(-7, -8), R=(7, -8))
    else:
        f.put(picture(small, look='shut', mouth='open')[::-1], 66, 40), big(f, 34, 14, look='wide', mouth='chew', L=(-14, -34), R=(14, -34), tilt=-4)


@skit()
def booth(i, b, f, t):
    """Four photos, each worse than the last."""
    if i < 24:
        b.box(8, 14, 96, 85, '#8c2f4a', INK)
        for k in range(12):
            b.rect(12 + k * 8, 15, 3, 83, '#a83c58')
        b.box(4, 2, 104, 13, YELLOW)
        for k in range(9):
            b.oval(12 + k * 11, 8, 2, 2, WHITE if (k + i) % 2 else CORAL)
        booth_pose(f, i // 6)
        if i % 6 >= 4:                                    # the flash is small, so that it does not flicker
            t.put(S.burst(Layer(), 12 if i % 6 == 4 else 7, WHITE, cx=94, cy=24))
        return
    rise = max(0, 27 - i) * 26
    f.box(24, 2 + rise, 64, 100, WHITE, INK)
    for n in range(4):                                    # the strip
        p = Layer()
        booth_pose(p, n)
        x, y = 27 + n % 2 * 30, 5 + n // 2 * 47 + rise
        f.box(x, y, 28, 44, ('#4a7fc0', '#8a6fe0', '#c0524a', '#3f9a6a')[n], INK)
        s = np.asarray(Image.fromarray(p.a[16:100]).crop((14, 0, 100, 84)).resize((26, 26), Image.Resampling.NEAREST))
        f.put(s, x + 1, y + 17)
    sparkle(t, 12, 30, i % 2), sparkle(t, 100, 60, i % 2 == 0), heart(t, 98, 24 + i % 2, PINK), heart(t, 8, 70 - i % 2, PINK)


@skit()
def sunset(i, b, f, t):
    """A quiet evening. A heavy friend."""
    for k, c in enumerate(('#35295c', '#5b3272', '#8f3d78', '#c94f6d', '#f27a55', '#ffab55')):
        b.rect(2, 2 + k * 10, 108, 10, c)
    y = 34 + i * .7
    b.oval(56, y, 15, 15, '#ffe27a')
    b.rect(2, 62, 108, 20, '#27507f')
    for k in range(7):
        b.rect(56 - 12 + k % 3 * 3 + (i // 3 + k) % 3, 64 + k * 2, 20 - k * 2, 1, '#ffe27a')
        b.rect(6 + (k * 31 + i) % 92, 66 + k * 2, 8, 1, '#5f9ad0')
    b.rect(2, 80, 108, 20, '#e0b878').rect(2, 80, 108, 1, WHITE)
    lean = ease(i, 11, 19, 0, 1)
    drop = ease(i, 17, 20, 0, 1)
    squash = i >= 19
    big(f, 40 + lean * 8, 13 + drop * 3, look='' if i < 6 else 'down' if i < 11 else 'shut', mouth='smile' if i < 6 else 'yawn' if 7 <= i < 11 else '', lower=False, tilt=lean * 12)
    for x in (32, 46):
        f.oval(x + lean * 6, 97, 5, 3, '#3d3a48', INK)
    small(f, 76 + lean * 6, 5 + (4 if squash else 0), L=(-9, -17) if squash else None, look='joy' if i < 12 else 'left' if i < 19 else 'wide' if i < 24 else 'joy', mouth='smile' if i < 12 else 'chew' if i < 25 else 'smile', lower=False, tilt=lean * 3)
    for x in (72, 80):
        f.oval(x + lean * 6, 98, 3, 2, M.RED, INK)
    f.a[100:] = 0
    if i > 12:
        zeds(t, 52, 34, i)
    if i > 25:
        heart(t, 96, 56 - (i - 26) * 3, PINK, True)


# ---- Building ---------------------------------------------------------------------------
D.SKITS.update(MORE)
OLD = [n for n in D.SKITS if n not in MORE]


def main(names=()):
    with Pool(6) as pool:
        pool.map(D.build, names or list(MORE), chunksize=1)
    info = {'sling': {'file': 'sling', 'n': S.FRAMES, 'hits': [[0, S.CX, S.CY]]}}
    info |= {k: {'file': f'duo-{k}', 'n': N, 'hits': v[1]} for k, v in D.SKITS.items()}
    (D.DEST / 'duo.js').write_text(f'// Made by art/duo_more.py: frames, and where and when each hit lands.\nconst DUO = {json.dumps(info)}\n', encoding='utf8')


if __name__ == '__main__':
    main(sys.argv[1:])
