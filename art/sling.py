"""Builds web/sprites/sling.png for the start screen: both bros swing upside down on webs and high five.

24 frames, 112 x 104 pixels each. Frames 0 and 1 are the impact, with web/sprites/impact.png behind them.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image
import animate as A
import mini as M

W, H, FRAMES = 112, 104, 24
CX, CY = 62, 50           # where the hands meet
A.W, A.H = W, H
A.yy, A.xx = np.mgrid[:H, :W]
M.yy, M.xx = A.yy, A.xx
SILK, SILK2 = '#ffffff', '#b9d4ea'


def limb(f, points, r, colours):
    """A bent leg. Outlined first, so that the joint has no line across it."""
    parts = [(A.near(*p, *q)[0], c) for p, q, c in zip(points, points[1:], colours)]
    for d, _ in parts:
        f.fill(d <= r + 1, A.INK)
    for d, c in parts:
        f.fill(d <= r, c)


def hanger(who, x, y, reach, look, mouth):
    """Drawn the right way up, sitting on air with knees out and feet together, then turned over."""
    f, big = A.Layer(), who is A
    mid = x + (29.5 if big else 22)
    hip, knee, foot, r = ((y + 58, y + 60, y + 71, 2.6) if big else (y + 36, y + 37, y + 44, 1.3))
    out_, feet = (15, 3.5) if big else (9, 2)
    f.line(mid, hip, mid, H, SILK2, 3 if big else 2.2).line(mid, hip, mid, H, SILK, 1.2)
    for k in range(int(foot) + 5, H, 6):                 # little cross threads
        f.rect(mid - 1.5, k, 4, 1, SILK)
    thigh, shin, shoe = (A.WHITE, A.SKIN, '#3d3a48') if big else (M.BLUE, M.BLUE, M.RED)
    for s in (-1, 1):
        limb(f, [(mid + s * 4, hip), (mid + s * out_, knee), (mid + s * feet, foot)], r, [thigh, shin])
        f.oval(mid + s * feet, foot + 1, r + 1.6, r + .8, shoe, A.INK)
        if big:
            f.rect(mid + s * feet - 2, foot + 3, 4, 1, A.WHITE)
    grip = (mid - 2, hip + 2), (mid + 2, hip + 2)
    free = 'R' if big else 'L'
    shoulder = (x + 39, y + 49.5) if big else (x + 17, y + 32.4)
    palm = (shoulder[0] + (11 if big else -7), shoulder[1] - 1)
    arms = {'L': grip[0], 'R': grip[1]}
    if reach:
        g = arms[free]
        arms[free] = tuple(a + (b - a) * reach for a, b in zip(g, palm))
    who.him(f, arms['L'], arms['R'], dx=x, dy=y, face=who.head(look, mouth), lower=False, k=0)
    f.fill(abs(A.xx - mid) + abs(A.yy - hip - 2) <= (2.2 if big else 1.4), SILK)      # the web in his fists
    return f.a[::-1]


def swing(i):
    """How far apart they are. The hands stay locked for the hit, then they fly off, hang, and rush back in."""
    if i < 4:
        return 0
    if i < 14:
        return 1 - (1 - (i - 3) / 11) ** 2.4
    if i < 17:
        return 1
    return 1 - ((i - 16) / 8) ** 2.2


def two_tone(a, flip):
    """Manga ink: every colour becomes black or white."""
    light = a[..., :3].astype(int).sum(2) > 330
    a[..., :3] = np.where((light ^ flip)[..., None], 255, 0)
    return a


def burst(f, r, c, spikes=11, turn=0., cx=CX, cy=CY):
    """A spiky comic star."""
    ang = np.arctan2(A.yy - cy, A.xx - cx) + turn
    edge = r * (.48 + .52 * np.abs(((ang * spikes / (2 * math.pi)) % 1) * 2 - 1) ** 1.3)
    return f.fill(np.hypot(A.xx - cx, A.yy - cy) <= edge, c)


def frame(i):
    apart, f = swing(i), A.Layer()
    reach = 1 if i < 4 else max(0, min(1, 1.35 - apart * 2.2))
    hit = i < 4 or i == FRAMES - 1
    for who, x, y, lean in ((A, 10, 4, -1), (M, 52, 21, 1)):
        look = 'joy' if 2 <= i < 7 else 'wide' if hit else 'shut' if i == 14 else 'right' if who is A else 'left'
        man = hanger(who, x, y, reach, look, 'open' if hit else 'smile' if who is A else '')
        for row in range(H):                             # swinging from the top: lower rows move further
            f.put(man[row:row + 1], round(lean * apart * .15 * row), row)
    solid = f.a[..., 3] > 0                              # a rim, so dark hair shows on the dark screen
    rim = np.zeros_like(solid)
    for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        rim |= np.roll(solid, s, ax)
    f.fill(rim & ~solid & (A.yy > 26) & (A.yy < H - 1), ('#ffffff', '#000000')[i] if i < 2 else '#5f8fb4')
    if i < 2:                                            # the two impact frames
        two_tone(f.a, i == 1)
        return burst(burst(f, 18, ('#000000', '#ffffff')[i]), 14, ('#ffffff', '#000000')[i]).a
    if i < 5:                                            # colour split, star and shockwave
        out, k = A.Layer(), 5 - i
        for dx, c in ((-k, A.CYAN), (k, '#ff07e8')):
            out.fill(np.roll(f.a[..., 3] > 0, dx, 1) & (A.yy > 20), c)
        out.put(f)
        if i < 4:
            burst(burst(burst(out, 24 - (i - 2) * 6, A.INK, turn=i), 21 - (i - 2) * 6, A.YELLOW, turn=i), 11 - (i - 2) * 4, '#ffffff', turn=i)
        f = out
    if i < 6:
        ring, d = 14 + (i - 2) * 11, np.hypot(A.xx - CX, A.yy - CY)
        f.fill((abs(d - ring) < (2.6 - (i - 2) * .5)) & ((A.xx + A.yy) % 2 == 0 if i > 4 else True), '#ffffff')
        for k in range(9):                               # sparks thrown out
            a, r = k * 2.4, 10 + (i - 1) * (6 + k % 3 * 2)
            f.rect(CX + math.cos(a) * r, CY + math.sin(a) * r, 2, 2, (A.YELLOW, '#ffffff', A.CYAN)[k % 3])
    if i > 20:                                           # rushing in
        for k in range(5):
            y, n = 38 + k * 9, (i - 19) * 4
            f.rect(max(0, 9 - k % 2 * 4 - n // 3), y, n, 1, '#8fb8d8').rect(94 + k % 2 * 4, y - 6, n, 1, '#8fb8d8')
    return f.a


def speed_lines(flip, n=320):
    """A full screen of ink lines racing to the point of impact."""
    y, x = np.mgrid[:n, :n] - (n - 1) / 2
    ang, d = np.arctan2(y, x), np.hypot(x, y)
    rng = np.random.default_rng(8)
    line = np.zeros((n, n), bool)
    for a, w, start in zip(np.sort(rng.uniform(-math.pi, math.pi, 90)), rng.uniform(.006, .034, 90), rng.uniform(18, 60, 90)):
        off = np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi)
        line |= (off < w * np.clip((d - start) / 50, 0, 1)) & (d > start)
    ink, paper = ((255, 255, 255), (8, 8, 16)) if not flip else ((8, 8, 16), (255, 237, 56))
    return np.where(line[..., None], ink, paper).astype('uint8')



if __name__ == '__main__':
    dest = Path(__file__).parent.parent / 'web' / 'sprites'
    Image.fromarray(np.concatenate([frame(i) for i in range(FRAMES)], axis=1), 'RGBA').save(dest / 'sling.png', optimize=True)
    Image.fromarray(np.concatenate([speed_lines(False), speed_lines(True)], axis=1), 'RGB').quantize(4).save(dest / 'impact.png', optimize=True)
