"""Thirty more scenes, so a place looks different each time. Every scene is written once and drawn twice: big, and as the small one.

Positions are for the big frame (60 x 75). The pen P moves and shrinks them for the small one, who has no background.
Writes web/sprites/<place>-<n>.png, mini-<place>-<n>.png and more.js. Run python art/places.py, or name the scenes to rebuild.
"""
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
import animate as A
import mini as M
from animate import BOOKS, CORAL, CYAN, GREEN, INK, N, NAVY, PINK, STEEL, WHITE, WOOD, WOOD2, YELLOW, Layer, bounce, wave

NOTE, ZED = ['.XX', '.X.', '.X.', 'XX.', 'XX.'], ['XXXX', '..X.', '.X..', 'XXXX']
SWEAT, SKY, GRASS = '#8fdcff', '#8fdcf5', '#3fa86a'


class P:
    def __init__(self, big):
        self.big = big
        A.W, A.H = (60, 75) if big else (46, 44)
        A.yy, A.xx = np.mgrid[:A.H, :A.W]
        M.yy, M.xx = A.yy, A.xx
        self.f = Layer()

    # Where things go. The small one has a larger head for his height, so above and below the chin shrink differently.
    def X(self, x):
        return x if self.big else 22 + (x - 29.5) * .58

    def Y(self, y):
        return y if self.big else 30 + (y - 45) * (.576 if y < 45 else .467)

    def back(self, x, y):
        return (x, y) if self.big else (29.5 + (x - 22) / .58, 45 + (y - 30) / (.576 if y < 30 else .467))

    def r(self, v):
        return v if self.big else v * .56

    def size(self, x, y, w, h, least=1):
        x0, y0 = round(self.X(x)), round(self.Y(y))
        return x0, y0, max(least, round(self.X(x + w)) - x0), max(least, round(self.Y(y + h)) - y0)

    def rect(self, x, y, w, h, c):
        self.f.rect(*self.size(x, y, w, h), c)
        return self

    def box(self, x, y, w, h, c, edge=INK):
        self.f.box(*self.size(x, y, w, h, 3), c, edge)
        return self

    def oval(self, x, y, rx, ry, c, edge=None):
        self.f.oval(self.X(x), self.Y(y), max(.6, self.r(rx)), max(.6, self.r(ry)), c, edge)
        return self

    def line(self, x0, y0, x1, y1, c, t=1.):
        self.f.line(self.X(x0), self.Y(y0), self.X(x1), self.Y(y1), c, t if self.big else max(1, t * .65))
        return self

    def rod(self, x0, y0, x1, y1, c, t=2.):
        """A line with an outline."""
        return self.line(x0, y0, x1, y1, INK, t + (2 if self.big else 3)).line(x0, y0, x1, y1, c, t)

    def art(self, x, y, rows, c):
        self.f.art(round(self.X(x)), round(self.Y(y)), rows, c)
        return self

    def heart(self, x, y, c=PINK, big=True):
        A.heart(self.f, round(self.X(x)), round(self.Y(y)), c, big and self.big)
        return self

    def spark(self, x, y, on, c=YELLOW):
        A.sparkle(self.f, round(self.X(x)), round(self.Y(y)), on, c)
        return self

    def wall(self, c, floor=None, y=60):
        if self.big:
            self.f.rect(0, 0, 60, 75, c)
            if floor:
                self.f.rect(0, y, 60, 75, floor).rect(0, y, 60, 1, INK)
        return self

    def table(self, c=WOOD, c2=WOOD2, y=62):
        if self.big:
            A.table(self.f, c, c2, y)
        else:
            M.desk(self.f, c)
        return self

    def bed(self, c, hi, lift=0):
        if self.big:
            self.f.rect(0, 64 - lift, 60, 20, c).rect(0, 63 - lift, 60, 2, hi).rect(0, 62 - lift, 60, 1, INK)
        else:
            M.bed(self.f, c, hi, lift)
        return self

    def him(self, L=None, R=None, look='', mouth='', dx=0., dy=0., tilt=0., legs=(0, 0), kick=0., lower=True, k=None, front=True):
        """front=False keeps his arms back, for p.arms() to lay over a prop. Returns where his hands are."""
        who, q = (A, 1) if self.big else (M, .5)
        if not self.big:
            mouth = {'yawn': 'open', 'smile': ''}.get(mouth, mouth)
        at = lambda h: h and (self.X(h[0]), self.Y(h[1]))
        self.over, hands = who.him(self.f, at(L), at(R), dx=round(dx * q), dy=round(dy * q), tilt=tilt * q, face=who.head(look, mouth), legs=tuple(round(v * q) for v in legs),
                                   kick=round(kick * q), lower=lower, arms=front, k=k)
        return {s: self.back(*h) for s, h in hands.items()}

    def arms(self):
        self.f.put(self.over)
        return self

    def zeds(self, x, y, i):
        for k in range(2):
            t = (i + k * 4) % N
            self.art(x + t, y - t * 3, ZED, WHITE)
        return self


def ball(p, x, y, r=5.6, turn=0):
    p.oval(x, y, r, r, '#f27a24', INK)
    x, y, r = p.X(x), p.Y(y), p.r(r) - 1
    p.f.fill((np.hypot(A.xx - x, A.yy - y) < r) & ((abs(A.yy - round(y)) < .6) if turn % 2 else (abs(A.xx - round(x)) < .6)), INK)


def pitch(p, y=48):
    p.wall(SKY, GRASS, y)
    if p.big:
        p.oval(49, 8, 6, 3, WHITE).oval(44, 10, 4, 2, WHITE)


# ---- AH8 -------------------------------------------------------------------------
def ah8_2(p, i):
    """Gaming in bed, very seriously."""
    p.wall('#2b2f6e')
    if p.big:
        p.box(2, 3, 18, 12, [CYAN, '#8a6fe0', PINK, '#8a6fe0'][i // 2]).box(1, 24, 58, 51, WOOD2)
    p.box(6, 16, 48, 40, WHITE, '#aab2c8')
    win = i > 5
    p.him((23, 58), (36, 58), look='joy' if win else 'wide' if i in (2, 3) else 'down', mouth='open' if win else 'chew', tilt=[0, -2, -2, 0, 2, 2, 0, 0][i], lower=False, front=False)
    p.rect(9, 26, 3, 9, '#ff07e8').rect(47, 26, 3, 9, '#ff07e8')                       # headphones
    p.line(12, 15, 47, 15, INK, 3)
    p.bed('#3860be', '#9be4fa').arms().box(20, 54, 19, 9, WHITE).rect(23, 57, 4, 2, INK).rect(33 + i % 2, 57, 3, 3, CORAL)
    if win:
        p.spark(6, 22, i % 2).spark(54, 18, i % 2 == 0)


def ah8_3(p, i):
    """Midnight noodles from the kettle."""
    p.wall('#7fb6e6').table()
    if p.big:
        p.box(40, 3, 16, 14, NAVY, WHITE).oval(48, 10, 3, 3, YELLOW)
    eat = i in (3, 4, 5)
    y = [58, 55, 48, 45, 44, 45, 50, 57][i]
    p.him((21, 60), (38, y), look='joy' if i > 5 else 'shut' if eat else 'down', mouth='open' if eat else 'chew' if i > 5 else 'smile', lower=False, front=False)
    p.table().box(1, 48, 10, 14, CORAL).rect(3, 50, 2, 8, '#ffb0a0').line(11, 51, 13, 57, INK, 1.4)
    p.oval(28, 63, 10, 5, YELLOW, INK).oval(28, 60, 8, 2, '#ffdf8a')
    p.arms().line(38, y, 30, y - 4, WOOD2, 1.4)
    if 2 <= i < 6:
        for x in (27, 29, 31):
            p.line(x, y - 4, x, 60, '#ffb95a', 1)
    p.rect(4 + i % 2, 42 - i % 4, 1, 3, WHITE).rect(8 - i % 2, 44 - i % 4, 1, 2, WHITE)


def ah8_4(p, i):
    """Nobody is watching, so he dances."""
    p.wall('#ffc4d8', '#b07042', 63)
    if p.big:
        p.box(3, 4, 13, 15, NAVY, WHITE).oval(10, 10, 3, 3, YELLOW).box(44, 6, 12, 16, YELLOW).art(47, 11, NOTE, INK)
    s = wave(i)
    p.him((10, 46 if s > 0 else 58), (49, 58 if s > 0 else 46), look='joy' if i % 4 < 3 else 'shut', mouth='smile', dx=round(3 * s), dy=-2 * (i % 2), tilt=4 * s, legs=(4 if s > .3 else 0, 4 if s < -.3 else 0))
    for k in range(2):
        t = (i + k * 4) % N
        p.art((2, 54)[k], 40 - t * 4, NOTE, ('#8a6fe0', CORAL)[k])


# ---- Home ------------------------------------------------------------------------
def home_2(p, i):
    """A film, a sofa and all the popcorn."""
    flick = ['#2b3580', '#33409a', '#2b3580', '#3a4ab0'][i % 4]
    p.wall(flick, '#1c2458', 64)
    p.box(1, 34, 58, 40, '#8a4a78')
    gasp = i in (4, 5)
    p.him((22, 60), (37, [60, 54, 46, 58, 58, 58, 60, 60][i]), look='wide' if gasp else 'joy' if i > 5 else '', mouth='open' if gasp or i == 2 else 'chew', dy=3, lower=False, front=False)
    p.box(0, 48, 9, 27, '#a35a8e').box(51, 48, 9, 27, '#a35a8e').box(20, 60, 20, 14, WHITE)
    for k in range(3):
        p.rect(23 + k * 6, 62, 2, 11, CORAL)
    for k in range(5):
        p.oval(22 + k * 4, 59 - k % 2, 2, 2, '#fff2b8', '#d9b04a')
    p.arms()
    if gasp:
        for k in range(3):
            p.oval(10 + k * 20, 40 - (i - 4) * 8 - k % 2 * 5, 1.6, 1.6, '#fff2b8')


def home_3(p, i):
    """The cat has chosen him. He cannot move now."""
    p.wall('#ffd9b0', '#b07042', 62)
    if p.big:
        p.box(5, 5, 14, 11, SKY, WHITE).box(1, 34, 58, 40, '#52a08c')
    pet = round(3 * wave(i))
    p.him((22, 58), (37 + pet, 55), look='joy' if i % 8 < 6 else 'down', mouth='smile', dy=2, lower=False, front=False)
    if p.big:
        p.rect(0, 67, 60, 8, '#3f8574').rect(0, 66, 60, 1, INK)
    purr = i // 2 % 2
    p.rod(44, 68, 50, 60 + purr * 2, '#8f9bb3', 2).oval(32, 66 - purr * .5, 13, 6 + purr * .5, '#8f9bb3', INK)        # a grey cat
    for x in (15, 22):
        p.rect(x, 56, 4, 5, INK).rect(x + 1, 57, 2, 4, '#8f9bb3')
    p.oval(20, 64, 7, 5.6, '#8f9bb3', INK).rect(16, 64, 3, 1, INK).rect(21, 64, 3, 1, INK).rect(19, 66, 2, 1, PINK)
    p.arms()
    t = i % N
    if t < 6:
        p.heart(48, 40 - t * 4, PINK, t > 1)
    p.heart(6, 34 - (t + 4) % 8 * 3, CORAL, t % 2)


def home_4(p, i):
    """The alarm rings. The alarm loses."""
    p.wall('#ffdf9e')
    if p.big:
        p.box(4, 3, 15, 14, SKY, WHITE).oval(11, 10, 3, 3, YELLOW).box(1, 27, 58, 48, WOOD2)
    p.box(5, 19, 50, 32, WHITE, '#969ebe')
    ring, hit = i < 4, i == 4
    p.him(None, (48, [58, 58, 56, 46, 57, 57, 58, 58][i]), look='shut' if i != 3 else 'left', mouth='yawn' if i > 5 else 'chew', dy=5, tilt=-2, lower=False, front=False)
    p.bed('#3860be', '#9be4fa')
    j = (i % 2 * 2 - 1) if ring else 0
    if ring:
        p.oval(47 + j, 54, 3, 3, YELLOW, INK).oval(55 + j, 54, 3, 3, YELLOW, INK).oval(51 + j, 60, 6, 6, CORAL, INK).oval(51 + j, 60, 3.6, 3.6, WHITE).line(51 + j, 60, 51 + j, 57, INK)
        p.line(41, 48, 43, 51, INK).line(58, 46, 57, 49, INK)
    else:
        p.oval(51, 65, 8, 3, CORAL, INK).rect(47, 64, 8, 1, WHITE)
    p.arms()
    if hit:
        for a in range(6):
            x, y = math.cos(a * 1.05), math.sin(a * 1.05)
            p.line(51 + x * 9, 58 + y * 9, 51 + x * 13, 58 + y * 13, YELLOW, 1.6)
    if i > 4:
        p.zeds(42, 26, i)


# ---- B Dome and NAB ----------------------------------------------------------------
def bdome_2(p, i):
    """Studying so hard that he fell asleep on the books."""
    p.wall('#e9d9b0')
    if p.big:
        p.box(2, 2, 56, 24, '#1f5b45', WOOD2)
        for k in range(4):
            p.rect(6 + k % 2 * 26, 7 + k // 2 * 8, 18 - k * 2, 1, '#cfe8dc')
    b = int(i in (2, 3, 4, 5))
    p.him((17, 63), (42, 63), look='shut', mouth='open' if b else 'chew', dy=9 + b, tilt=-3, lower=False, front=False, k=b)
    p.table(y=66)
    for k in range(3):
        p.box(12 + k % 2 * 2, 63 - k * 4 + 5, 34, 5, BOOKS[k + 1])
    p.arms().rect(30, 60 + b, 1, 2 + i // 3, SWEAT).zeds(44, 26, i)


def bdome_3(p, i):
    """The notes make a very good aeroplane."""
    p.wall('#e9d9b0')
    if p.big:
        p.box(2, 2, 56, 30, '#1f5b45', WOOD2)
    hand = [(38, 60), (44, 50), (47, 43), (49, 46), (48, 52), (40, 60), (38, 60), (38, 60)][i]
    p.him((21, 62), hand, look='down' if i == 0 else 'right' if i < 4 else 'left' if i < 6 else 'joy', mouth='open' if i == 3 else 'smile', lower=False, front=False)
    p.table().box(17, 60, 16, 6, WHITE).arms()
    x, y = [(36, 52), (44, 42), (50, 36), (56, 24), (42, 9), (22, 6), (6, 14), (-6, 26)][i]
    d = -1 if i > 3 else 1
    for dy, n in ((-2, 5), (-1, 8), (0, 10), (1, 6), (2, 3)):
        p.rect(x - (n if d > 0 else 0), y + dy, n, 1, WHITE if dy else '#9ab0d8')
    if i > 2:
        for k in range(3):
            p.rect(x - d * (13 + k * 4), y + k % 2, 2, 1, '#9ab0d8')


def nab_2(p, i):
    """Phone under the desk. Very subtle."""
    p.wall('#4a55c4')
    look = i in (4, 5)
    if p.big:
        p.f.rect(0, 0, 60, 18, '#39409e').box(21, 0, 38, 17, WHITE)
        A.slide(p.f, 22, 1, 36, 15, i // 4)
        p.oval(10, 6, 4, 4, A.SKIN if look else '#c4ced8', INK).box(5, 10, 11, 9, '#7a4a8a')
        if look:
            p.rect(9, 6, 1, 1, INK).rect(12, 6, 1, 1, INK).rect(9, 2, 4, 1, '#c4ced8')
    p.him((24, 66), (35, 66), look='wide' if look else 'joy' if i in (2, 3) else 'down', mouth='chew' if look else 'smile', dy=4, lower=False)
    if not look:
        p.oval(30.5, 59, 6, 2.4, '#8fe8ff')                                               # the glow
    p.table(y=66).box(12, 63, 14, 5, WHITE).box(27, 60, 7, 6, INK)
    if not look:
        p.rect(28, 61, 5, 3, CYAN)
    else:
        p.rect(50, 24 + i % 2 * 2, 2, 3, SWEAT)


def nab_3(p, i):
    """Eyes painted on, fast asleep."""
    p.wall('#4a55c4')
    if p.big:
        p.f.rect(0, 0, 60, 18, '#39409e').box(21, 0, 38, 17, WHITE)
        A.slide(p.f, 22, 1, 36, 15, 1)
        p.oval(10, 5, 3, 3, A.SKIN, INK).box(6, 9, 9, 10, '#7a4a8a').line(14, 11, 24 + i % 2 * 2, 6, WOOD)
    nod = [0, 1, 2, 4, 6, 1, 0, 0][i]
    p.him((20, 65), (39, 65), look='wide' if i == 5 else 'shut', mouth='open' if i in (3, 4, 5) else 'chew', dy=5 + nod, tilt=-nod / 2, lower=False, k=0)
    if i != 5:                                            # paper eyes stuck on his glasses
        for x in (20, 32):
            y = 32 + nod
            p.oval(x + 3.5, y + 5, 4, 3.4, WHITE, INK).rect(x + 2, y + 3, 3, 4, INK)
    p.table(y=67).box(21, 64, 18, 7, WHITE)
    if i < 5:
        p.zeds(46, 34, i)
    else:
        p.rect(4, 28, 2, 6, CORAL).rect(4, 36, 2, 2, CORAL)


# ---- D Spine and the library ---------------------------------------------------------
def dspine_2(p, i):
    """He built a robot. It waves back."""
    p.wall('#bfe6e4')
    if p.big:
        p.rect(1, 14, 58, 2, WOOD2)
        for k in range(5):
            p.box(4 + k * 11, 6, 8, 9, BOOKS[k])
    up = i % 4 < 2
    p.him((12, 46 if up else 50), (36, 62), look='joy' if i > 3 else 'right', mouth='smile', dx=-5, lower=False, front=False)
    p.table(WHITE, '#96aab4').arms()
    y = 47 - (i % 2)
    p.line(50, y - 5, 50, y - 2, INK).oval(50, y - 6, 1.4, 1.4, CORAL if i % 2 else YELLOW)
    p.box(43, y - 3, 15, 10, STEEL).rect(46, y, 3, 3, CYAN).rect(52, y, 3, 3, CYAN).rect(47, y + 4, 7, 1, INK)
    p.box(45, y + 7, 11, 8, '#8fa3b8').rod(57, y + 9, 59, y + (3 if up else 11), STEEL, 1.4)
    if i > 3:
        p.heart(38, 30 - (i - 4) * 3, PINK, i % 2)


def dspine_3(p, i):
    """The experiment worked. Mostly."""
    boom = i in (4, 5)
    p.wall('#ffe9a8' if boom else '#bfe6e4')
    if p.big:
        p.rect(1, 14, 58, 2, WOOD2)
    p.him((14, 60), (45, 60), look='wide' if boom else 'shut' if i > 5 else 'down', mouth='open' if i > 3 else 'chew', dy=-2 if boom else 0, tilt=-4 if boom else 0, lower=False, front=False, k=-1 if boom else None)
    if i > 5:                                             # soot
        for x, y in ((17, 38), (20, 40), (40, 37), (37, 40), (28, 24), (33, 26)):
            p.rect(x, y, 3, 2, '#4a3f48')
    p.table(WHITE, '#96aab4').arms()
    c = [GREEN, YELLOW, '#ffb95a', CORAL, CORAL, CORAL, '#4a3f48', '#4a3f48'][i]
    p.box(27, 50, 6, 6, '#dff7ff').oval(29.5, 60, 7, 5, '#dff7ff', INK).oval(29.5, 61, 5, 3, c)
    if i < 4:
        for k in range(i + 1):
            p.oval(28 + k % 2 * 3, 48 - k * 4, 1.6, 1.6, c)
    else:
        n = i - 4
        for x, y, r in ((29, 42, 9), (18, 38, 6), (41, 38, 6), (30, 28, 7)):
            if n < 2:
                p.oval(x, y - n * 6, r - 1 + n, r - 1 + n, ('#ffb95a', WHITE)[n], INK)
            elif r > 6:
                p.oval(x, y - 14 - n * 6, r - n, r - n, '#9696a0', INK)


def library_2(p, i):
    """One trip. He is doing it in one trip."""
    p.wall('#8a5a3c', '#5a3826', 62)
    if p.big:
        for k in range(5):
            A.shelf(p.f, 1, k * 12 + 1, 58, k * 2)
    s = wave(i)
    p.him((22, 58), (37, 58), look='left' if s > .3 else 'right' if s < -.3 else 'wide', mouth='chew', dx=round(2 * s), tilt=2 * s, legs=(round(3 * max(0, s)), round(3 * max(0, -s))), front=False)
    for k in range(4):                                    # hugging the pile
        p.box(17 + round(2 * s + s * k), 66 - k * 5, 25 - k % 2 * 4, 5, BOOKS[(k * 2) % 6])
    p.arms()
    for k in range(3):                                    # and the ones on his head
        p.box(18 + round(s * (3 + k * 2)), 9 - k * 4, 23 - k * 3, 5, BOOKS[k + 1])
    p.rect(53, 24 + i % 4 * 2, 2, 3, SWEAT)


def library_3(p, i):
    """Shhh. He is the loud one."""
    p.wall('#8a5a3c', '#5a3826', 62)
    if p.big:
        for k in range(5):
            A.shelf(p.f, 1, k * 12 + 1, 58, k * 2 + 1)
    loud = i < 4
    p.him((20, 57) if loud else (17, 60), (39, 57) if loud else (32, 45), look='joy' if loud else ['left', 'right', 'left', 'shut'][i - 4], mouth='open' if loud and i % 2 == 0 else 'smile' if loud else 'chew', tilt=2 * wave(i, 2) if loud else 0, k=i % 2 if loud else 0)
    if loud:
        for k in range(3):
            p.art([0, 52, 0][k], [14, 10, 32][k] - i % 2, ['X.X.XXX', 'XXX.X.X', 'X.X.XXX', 'X.X.X.X'], YELLOW)
    else:
        p.rect(32, 39, 2, 6, A.SKIN if p.big else M.RED)
        for x in (1, 48):
            p.box(x, 12, 10, 9, WHITE).art(x + 2, 14, ['.XX', '.X.', 'XX.'], INK)


# ---- Food --------------------------------------------------------------------------
def mess_2(p, i):
    """How many rotis? Yes."""
    p.wall('#ffd98a')
    if p.big:
        for x in range(0, 60, 10):
            p.rect(x, 30, 5, 5, '#ffb95a').rect(x + 5, 35, 5, 5, '#ffb95a')
    n = 8 - i
    grab = i % 2
    p.him((16, 60), (38, 45) if grab else (45, 58), look='shut' if grab else 'joy', mouth='open' if grab else 'chew', lower=False, front=False)
    p.table()
    for k in range(n):
        p.oval(47 + k % 2, 62 - k * 3, 8, 2.6, '#e8c07a', '#9a6a3a')
    p.oval(15, 64, 9, 3, STEEL, INK).oval(15, 63, 6, 2, '#ffb95a').arms()
    if grab:
        p.oval(34, 43, 6, 3, '#e8c07a', '#9a6a3a')
    p.heart(5, 38 - i * 3, PINK, i % 2)


def mess_3(p, i):
    """It was not supposed to be that spicy."""
    hot = i > 2
    p.wall('#ffb38a' if hot else '#ffd98a')
    y = [58, 50, 45, 56, 56, 56, 56, 56][i]
    p.him((12, 47 + i % 2 * 3) if hot else (20, 61), (47, 47 + i % 2 * 3) if hot else (38, y), look='wide' if i in (3, 4) else 'shut' if hot else 'joy', mouth='open' if i > 1 else 'smile', dy=-(i % 2) * 2 if hot else 0, tilt=(i % 2 * 4 - 2) if hot else 0, lower=False, front=False)
    if hot:                                               # going red
        for x in (16, 38):
            p.rect(x, 36, 6, 3, '#ff5a4a')
    p.table().oval(29, 64, 13, 4, STEEL, INK).oval(29, 63, 9, 2, '#d9342b').arms()
    if i > 3:                                             # fire
        n = [3, 7, 9, 5][i - 4]
        p.oval(29.5, 40 + n * .5, n * .7, n * .7, '#ff6a2a').oval(29.5, 40 + n * .4, n * .4, n * .4, YELLOW)
        for x in (3, 54):
            p.oval(x, 26 - i * 2, 3, 3, WHITE)


def mess_4(p, i):
    """Plate in hand, waiting for seconds."""
    p.wall('#ffd98a', '#c98a4a', 64)
    if p.big:
        p.box(1, 2, 58, 13, STEEL)
        for k in range(4):
            p.oval(9 + k * 14, 9, 5, 3, ['#d9342b', '#ffb95a', GREEN, WHITE][k], INK)
    s = wave(i, 2)
    full = i > 4
    p.him((21, 57), (38, 57), look='joy' if full else 'wide' if i == 4 else '', mouth='smile' if full else 'open' if i == 4 else 'chew', tilt=1.5 * s if not full else 0, legs=(0, 0 if full else i % 2 * 3), front=False)
    p.oval(29.5, 60, 14, 4, STEEL, INK)
    if full:
        p.oval(25, 57, 5, 3, WHITE, INK).oval(33, 57, 5, 3, '#ffb95a', INK).heart(50, 34 - (i - 5) * 5).heart(5, 30 - (i - 5) * 4, CORAL, False)
    elif i == 4:
        p.oval(29.5, 53, 6, 4, WHITE, INK)
    p.arms()


def shops_2(p, i):
    """An ice cream tragedy."""
    p.wall('#7fd6c4', '#5a8f86', 62)
    if p.big:
        for k in range(8):
            p.f.rect(k * 8 - 2, 0, 8, 10, CORAL if k % 2 else WHITE).oval(k * 8 + 1.5, 10, 3.9, 3, CORAL if k % 2 else WHITE)
    fell = i > 3
    h = p.him(None, (46, 48), look=['joy', 'shut', 'joy', 'wide', 'wide', 'down', 'down', 'shut'][i], mouth='open' if i in (1, 3, 4) else 'chew' if fell else 'smile')['R']
    x, y = h
    p.line(x - 2, y - 5, x, y + 3, INK, 4).line(x + 2, y - 5, x, y + 3, INK, 4).line(x - 1, y - 5, x, y + 2, '#e8a03a', 2).line(x + 1, y - 5, x, y + 2, '#e8a03a', 2)
    drop = [0, 0, 0, 0, 10, 22, 26, 26][i]
    p.oval(x + (3 if fell else i % 2), min(y - 10 + drop, 72), 5 if i < 5 else 6, 5 if i < 5 else 2.6, PINK, INK)
    if i > 5:
        p.rect(16, 38 + (i - 6) * 3, 2, 3, SWEAT).rect(41, 37 + (i - 6) * 3, 2, 3, SWEAT)


def shops_3(p, i):
    """Went for one thing."""
    p.wall('#7fd6c4', '#5a8f86', 62)
    if p.big:
        p.box(2, 14, 56, 34, '#3a6f8f')
        for k in range(8):
            p.f.rect(k * 8 - 2, 0, 8, 10, YELLOW if k % 2 else WHITE).oval(k * 8 + 1.5, 10, 3.9, 3, YELLOW if k % 2 else WHITE)
    s = wave(i)
    p.him((13, 58), (46, 58), look='joy' if i % 8 > 3 else 'shut', mouth='smile', dy=-(i % 2), tilt=s, legs=(3 * (s > .3), 3 * (s < -.3)))
    for side, c in ((-1, CORAL), (1, '#8a6fe0')):
        x = 29.5 + side * 20 + s
        p.line(x - 3, 63, x, 58, INK).line(x + 3, 63, x, 58, INK).box(x - 7, 62, 14, 12, c).rect(x - 3, 66, 6, 3, WHITE)
        p.box(x - 5, 56 + (side > 0) * 2, 4, 6, [GREEN, YELLOW][side > 0])
    p.box(20, 4 + i % 2, 20, 9, YELLOW).rect(29, 5 + i % 2, 2, 7, CORAL)                 # and one on his head


# ---- SAC ---------------------------------------------------------------------------
def sac_2(p, i):
    """Drum solo."""
    p.wall('#3b2a6b', '#7a4a2e', 63)
    if p.big:
        for k in range(5):
            p.rect(6 + k * 12, 3, 3, 3, [YELLOW, CYAN, CORAL][(k + i) % 3])
    a, b = i % 2, 1 - i % 2
    h = p.him((14, 46 + 9 * a), (45, 46 + 9 * b), look='shut' if i % 4 > 1 else 'joy', mouth='open' if i > 4 else 'smile', dy=-(i % 2), tilt=2 * wave(i, 2), lower=False, front=False)
    p.box(18, 60, 24, 15, CORAL).rect(18, 63, 24, 2, WHITE).oval(8, 65, 8, 4, CYAN, INK).oval(52, 65, 8, 4, CYAN, INK).line(8, 69, 8, 75, INK, 1.4).line(52, 69, 52, 75, INK, 1.4)
    p.arms()
    for s, up in (('L', b), ('R', a)):
        x, y = h[s]
        d = -1 if s == 'L' else 1
        p.line(x, y, x + d * 6, y + (-7 if up else 5), '#e8c07a', 1.8)
    p.spark(8 if a else 52, 56, 1, WHITE)


def sac_3(p, i):
    """Saturday night at SAC."""
    c = ['#ff07e8', CYAN, YELLOW, GREEN][i // 2]
    p.wall('#1c1440', '#2a1c58', 62)
    if p.big:
        for k in range(6):
            p.rect(k * 10, 63 + k % 2 * 6, 10, 6, [c, '#3b2a6b'][(k + i // 2) % 2])
    p.line(29, 0, 29, 4, WHITE).oval(29.5, 8, 6, 6, STEEL, INK).rect(26 + i % 3, 6, 2, 2, WHITE).rect(31 - i % 2, 9, 2, 2, c)
    if p.big:
        for x in (4, 54):
            p.line(29, 10, x, 40, c, 1)
    up = i % 4 < 2
    p.him((13, 58) if up else (20, 58), (49, 42) if up else (38, 60), look='joy' if up else 'shut', mouth='smile', dx=2 if up else -2, dy=2, tilt=3 if up else -3, kick=3 if up else 0, k=0 if up else 1)
    p.spark(6, 26, i % 2, c).spark(53, 24, i % 2 == 0, c)


# ---- Sport -------------------------------------------------------------------------
def basketball_2(p, i):
    """Spinning it on one finger, until he is not."""
    p.wall('#ffb95a', '#c97a3a', 63)
    lost = i > 5
    s = round(wave(i))
    x, y = p.him((13, 60), (48, 42 + s % 2), look='wide' if lost else 'right' if i % 4 else 'joy', mouth='open' if lost else 'smile', tilt=s)['R']
    if not lost:
        p.rect(x, y - 5, 1, 4, A.SKIN if p.big else M.RED)
    bx, by = (x + s, y - 11) if not lost else ((40, 12), (30, 7))[i - 6]
    ball(p, bx, by, 5.6, i)
    if not lost:
        p.line(bx - 8, by - 2, bx - 8, by + 2, WHITE).line(bx + 7, by - 2, bx + 7, by + 2, WHITE)
    if i == 7:
        p.spark(18, 8, 1).spark(44, 8, 1)


def basketball_3(p, i):
    """Nothing but net."""
    p.wall('#ffb95a', '#c97a3a', 63)
    p.box(43, 2, 16, 13, WHITE).box(47, 6, 8, 6, WHITE, CORAL).rect(44, 15, 13, 2, CORAL)
    for k in range(4):
        p.line(45 + k * 3.4, 17, 47 + k * 2.4, 24 + (i in (5, 6)), WHITE)
    jump = [0, 2, -4, -8, -5, 0, 0, 0][i]
    p.him((14, 58) if i < 2 else (12, 44 + jump), (40, 58) if i < 2 else (47, 42 + jump), look='right' if i < 5 else 'joy', mouth='smile' if i < 5 else 'open', dx=-7, dy=jump, k=1 if i == 1 else 0, legs=(0, 3 if 1 < i < 5 else 0))
    x, y = [(38, 55), (38, 56), (40, 30), (44, 12), (50, 5), (50.5, 16), (50.5, 32), (50.5, 62)][i]
    ball(p, x, y, 5, i)
    if i > 4:
        p.spark(38, 10, i % 2).spark(56, 28, i % 2 == 0)


def cricket_2(p, i):
    """Bowling, with a run-up nobody asked for."""
    pitch(p)
    r = i / 8 * 2 * math.pi
    gone = i > 5
    hand = (42 + 9 * math.sin(r), 50 - 10 * math.cos(r)) if not gone else (46, 58)
    s = wave(i, 2)
    x, y = p.him((14, 50 + 4 * s), hand, look='right' if i < 6 else 'joy', mouth='open' if i in (4, 5) else 'smile', dx=[-8, -6, -4, -2, -1, 0, 0, -3][i], dy=-3 * (i in (2, 3)), tilt=2 if i < 6 else 0, legs=(4 * (s > 0), 4 * (s < 0)) if i < 6 else (0, 0))['R']
    if not gone:
        p.oval(x + 1, y - 4, 3.6, 3.6, '#ff5a4a', INK)
    else:
        p.oval(52 + (i - 6) * 5, 58 + (i - 6) * 6, 2.6, 2.6, '#d9342b', INK)
        for k in range(3):
            p.rect(38 + k * 4, 56 + k * 2, 3, 1, WHITE)


def cricket_3(p, i):
    """Mine, mine, mine. Oh."""
    pitch(p)
    y = [-4, 6, 16, 28, 14, 30, 60, 70][i]
    x = [32, 31, 30, 29.5, 42, 52, 55, 56][i]
    bonk = i == 3
    p.him((12, 43) if i < 4 else (19, 46) if i < 6 else (15, 60), (47, 43) if i < 4 else (40, 46) if i < 6 else (44, 60), look='wide' if i < 3 else 'shut' if i < 6 else 'left', mouth='open' if i < 4 else 'chew', dx=[-3, 2, 0, 0, 0, 0, 0, 0][i], k=2 if bonk else 0, legs=(i % 2 * 3, 3 - i % 2 * 3) if i < 3 else (0, 0))
    p.oval(x, max(y, 4 if i == 0 else -9) - (16 if bonk else 0), 3, 3, '#d9342b', INK)
    if bonk:
        for k in range(5):
            a = math.pi + k * math.pi / 4
            p.line(29.5 + math.cos(a) * 9, 13 + math.sin(a) * 6, 29.5 + math.cos(a) * 14, 13 + math.sin(a) * 10, YELLOW, 1.6)
    if 3 < i < 7:
        for k in range(3):
            a = i * 1.1 + k * 2.1
            p.spark(29.5 + 16 * math.cos(a), 10 + 4 * math.sin(a), k % 2)


def football_2(p, i):
    """Goalkeeper of the year."""
    p.wall(SKY, GRASS, 58)
    if p.big:
        p.box(1, 12, 58, 47, '#a9e6f7', WHITE)
        for k in range(5, 58, 5):
            p.f.rect(k, 13, 1, 45, '#d8f5fc').rect(2, k + 10, 56, 1, '#d8f5fc') if k < 48 else p.f.rect(k, 13, 1, 45, '#d8f5fc')
    ready, save = i < 3, i in (3, 4, 5)
    dx = [-4, 0, 3, 5, 6, 5, 2, 0][i]
    p.him((12, 52) if ready else (17, 44), (47, 52) if ready else (50, 44), look='right' if not i > 5 else 'joy', mouth='chew' if ready else 'open', dx=dx, dy=-7 if i == 4 else -4 if save else 0, tilt=5 if save else 0, legs=(i % 2 * 2, 2 - i % 2 * 2) if ready else (0, 0), kick=-3 if save else 0, k=1 if ready else 0)
    for x, y, on in ((11 + dx, 53, ready), (47 + dx, 53, ready), (49 + dx, 39 - (i == 4) * 3, not ready)):
        if on:
            p.oval(x, y, 4, 4, GREEN, INK)
    if i > 1:
        r = [3, 5, 5, 5, 5, 5][i - 2]
        x, y = [(20, 24), (52, 34), (55, 31), (55, 35), (52, 38), (51, 38)][i - 2]
        p.oval(x, y, r, r, WHITE, INK).rect(x - 1, y - 1, 2, 2, INK)
    if save:
        p.spark(8, 20, i % 2).spark(40, 8, i % 2 == 0)


def football_3(p, i):
    """Keeping it up with his head."""
    pitch(p, 52)
    t = bounce(i)
    s = wave(i)
    p.him((10, 54 - 3 * t), (49, 54 - 3 * t), look='joy' if t > .8 else 'wide', mouth='smile', dy=6 + (0 if t > .3 else 1), dx=round(2 * s), tilt=s * 2, k=2 if t < .3 else 0, legs=(0, 0))
    x, y = 29.5 + 3 * s, 12 - 8 * t
    p.oval(x, y, 5, 5, WHITE, INK).rect(x - 1, y - 1, 3, 3, INK).rect(x - 4, y - 1 + i % 2, 1, 2, INK).rect(x + 4, y - 1 + i % 2, 1, 2, INK)
    if t < .3:
        p.line(17, 13, 12, 9, YELLOW, 1.6).line(42, 13, 47, 9, YELLOW, 1.6)


# ---- Around campus -------------------------------------------------------------------
def road(p, i, c=SKY):
    p.wall(c, '#5f8fb4', 58)
    if p.big:
        p.rect(0, 49, 60, 9, GRASS).rect(0, 49, 60, 1, INK)
        for k in range(-1, 3):
            x = round(k * 40 + 10 - i * 5)
            p.rect(x - 1, 36, 3, 14, WOOD2).oval(x, 28, 8, 10, '#2f9a5f', INK)
        for k in range(-1, 5):
            p.f.rect(k * 20 - i * 20 // N + 5, 70, 8, 1, WHITE)


def small_bike(p, i):
    """The small one's bike is drawn by hand: shrunk from the big one, it was only a blob. Positions are his own (46 x 44)."""
    f, b, free, a = p.f, i % 2, i > 3, i * math.pi / 4
    p.him(p.back(7, 22) if free else p.back(17, 27), p.back(37, 22) if free else p.back(30, 27), look='joy' if free else 'right', mouth='open' if free else 'smile', dy=-18 + 2 * b, lower=False, front=False)
    for x in (9, 35):
        f.oval(x, 37, 6, 6, INK).oval(x, 37, 4.2, 4.2, '#d8f5fc')
        f.line(x - 3 * math.cos(a), 37 - 3 * math.sin(a), x + 3 * math.cos(a), 37 + 3 * math.sin(a), STEEL, 1)
    for t, c in ((3.4, INK), (1.6, CORAL)):
        f.line(9, 37, 16, 31, c, t).line(16, 31, 31, 31, c, t).line(16, 31, 21, 38, c, t).line(21, 38, 31, 31, c, t).line(35, 37, 31, 28, c, t)
    f.rect(28, 27, 6, 2, INK).rect(16, 27 + b, 12, 3, M.BLUE)
    for turn in (math.pi, 0):
        x, y = 21 + 3 * math.cos(a + turn), 38 + 2.4 * math.sin(a + turn)
        f.line(20, 30, x, y, INK, 4).line(20, 30, x, y - 1, M.BLUE, 2).rect(round(x) - 1, round(y), 5, 2, '#e5253a')
    p.arms()


def walk_2(p, i):
    """Cycling, no hands."""
    if not p.big:
        return small_bike(p, i)
    road(p, i)
    b = i % 2
    free = i > 3
    p.him((9, 47 + b) if free else (20, 59), (50, 47 - b) if free else (40, 59), look='joy' if free else 'right', mouth='open' if free else 'smile', dy=-3 - b, tilt=1 if free else 2, lower=False, front=False)
    p.rect(22, 56 - b, 14, 5, WHITE)
    a = i * math.pi / 4
    for x in (15, 45):
        p.oval(x, 67, 7, 7, INK).oval(x, 67, 5.4, 5.4, '#30363b' if not p.big else '#5f8fb4').line(x - 5 * math.cos(a), 67 - 5 * math.sin(a), x + 5 * math.cos(a), 67 + 5 * math.sin(a), WHITE)
    p.line(15, 67, 26, 60, CORAL, 2.4).line(26, 60, 42, 58, CORAL, 2.4).line(28, 68, 42, 58, CORAL, 2.4).line(28, 68, 26, 60, CORAL, 2.4).line(45, 67, 42, 54, CORAL, 2.4).line(38, 54, 45, 54, INK, 2)
    for s in (0, math.pi):
        fx, fy = 28 + 4 * math.cos(a + s), 68 + 4 * math.sin(a + s)
        p.line(28, 60, fx, fy, A.SKIN if p.big else M.BLUE, 3).rect(fx - 2, fy, 5, 2, INK)
    p.arms()


def walk_3(p, i):
    """Rain, one umbrella, one very good puddle."""
    road(p, i, '#7f9fc4')
    for k in range(9 if p.big else 5):
        x, y = (k * 23 + 3 - i * 2) % 58, (k * 17 + i * 9) % 70
        p.line(x + 2, y, x, y + 4, '#d8ecff')
    jump = [0, 0, -5, -8, -5, 0, 0, 0][i]
    x, y = p.him((13, 56), (44, 50 + jump), look='joy' if 1 < i < 7 else '', mouth='open' if i in (3, 5) else 'smile', dy=4 + jump, legs=(3, 0) if i == 0 else (0, 3) if i == 1 else (2, 2) if jump else (0, 0))['R']
    p.line(x, y + 2, x, 14 + jump, INK, 1.6)
    top = 15 + jump
    X, Y = p.X(x - 9), p.Y(top)
    rx, ry = p.r(26), p.r(14)
    dome = (((A.xx - X) / rx) ** 2 + ((A.yy - Y) / ry) ** 2 <= 1) & (A.yy <= Y)
    inner = (((A.xx - X) / (rx - 1)) ** 2 + ((A.yy - Y) / (ry - 1)) ** 2 <= 1) & (A.yy <= Y - 1)
    p.f.fill(dome, INK).fill(inner, CORAL).fill(inner & (abs(A.xx - X) < rx * .3), WHITE)
    if p.big:
        p.oval(29, 74, 20, 2, '#a9d4f5')
    if i == 5:
        for k in (-1, 1):
            for n in range(3):
                p.line(29 + k * (12 + n * 5), 72, 29 + k * (15 + n * 6), 62 + n * 3, '#d8ecff', 2)


def confused_2(p, i):
    """The map is upside down."""
    p.wall(SKY, '#5f8fb4', 64)
    if p.big:
        p.box(3, 3, 54, 62, '#8a9ad9')
        for x in (6, 47):
            for y in (16, 30, 44):
                p.box(x, y, 7, 8, NAVY if (x + y) % 3 else YELLOW)
        p.box(20, 0, 21, 11, WHITE).art(23, 3, ['.X..X.X', 'X.X.X.X', 'XXX.XXX', 'X.X.X.X', 'X.X.X.X'], INK).art(33, 3, ['XX.', '..X', '.X.', '...', '.X.'], CORAL)
    turn = i in (3, 4)
    p.him((16, 57), (43, 57), look=['down', 'down', 'left', 'wide', 'wide', 'down', 'right', 'shut'][i], mouth='chew', tilt=[0, 2, 3, 0, 0, -2, -3, 0][i], front=False)
    y, h = (55, 9) if turn else (52, 17)
    p.box(15, y, 29, h, '#fff2c8')
    if not turn:
        p.rect(24, y + 1, 1, h - 2, '#d9c48a').rect(34, y + 1, 1, h - 2, '#d9c48a')
        p.line(18, y + 4, 28, y + 11, CORAL, 1.4).line(28, y + 11, 39, y + (4 if i < 3 else 12), CORAL, 1.4)
        q = ['XX.', '..X', '.X.', '...', '.X.']
        p.art(37, y + 4, q if i > 4 else q[::-1], INK)
    p.arms().art(3, 20 - i % 3, ['.XX.', 'X..X', '..X.', '....', '..X.'], YELLOW).art(53, 14 + i % 3, ['.XX.', 'X..X', '..X.', '....', '..X.'], WHITE)


SCENES = {n.replace('_', '-'): (f, r) for n, f, r in (
    ('ah8_2', ah8_2, 6), ('ah8_3', ah8_3, 4), ('ah8_4', ah8_4, 7), ('home_2', home_2, 3), ('home_3', home_3, 4), ('home_4', home_4, 4),
    ('bdome_2', bdome_2, 3), ('bdome_3', bdome_3, 5), ('nab_2', nab_2, 3), ('nab_3', nab_3, 4), ('dspine_2', dspine_2, 5), ('dspine_3', dspine_3, 4),
    ('library_2', library_2, 5), ('library_3', library_3, 4), ('mess_2', mess_2, 4), ('mess_3', mess_3, 5), ('mess_4', mess_4, 4), ('shops_2', shops_2, 3), ('shops_3', shops_3, 6),
    ('sac_2', sac_2, 9), ('sac_3', sac_3, 6), ('basketball_2', basketball_2, 6), ('basketball_3', basketball_3, 6), ('cricket_2', cricket_2, 7), ('cricket_3', cricket_3, 5),
    ('football_2', football_2, 6), ('football_3', football_3, 9), ('walk_2', walk_2, 8), ('walk_3', walk_3, 6), ('confused_2', confused_2, 3))}
DEST = Path(__file__).parent.parent / 'web' / 'sprites'


def build(name):
    for big, start in ((True, ''), (False, 'mini-')):
        shots = []
        for i in range(N):
            A.FRAME = i
            p = P(big)
            SCENES[name][0](p, i)
            shots.append(p.f.a)
        Image.fromarray(np.concatenate(shots, axis=1), 'RGBA').save(DEST / f'{start}{name}.png', optimize=True)


if __name__ == '__main__':
    with Pool(6) as pool:
        pool.map(build, sys.argv[1:] or list(SCENES))
    rates = json.dumps({n: r for n, (_, r) in SCENES.items()})
    (DEST / 'more.js').write_text(f'// Made by art/places.py: more scenes for the same places, and their frames per second.\nObject.assign(SPRITES, {rates})\n', encoding='utf8')
