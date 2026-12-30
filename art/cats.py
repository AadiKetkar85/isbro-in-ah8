"""Draws the campus cats as small pixel sprites, 16 frames each. Coats follow https://sumedh-bits.github.io/cat-alogue/"""
import math
from pathlib import Path
from PIL import Image

# h head, H forehead, a back, s stripes, w chest and chin, t tail, i ear, n nose, c collar, e and E eyes, T the tip that flicks
SIT = ['.kk....kk.....', 'khik..kihk....', 'khhkkkkhhk.kk.', 'khhsHHshhkkTTk', 'khehHHhEhk.kTk', 'khehwwhEhk.ktk', 'khhwnnwhhk.ktk', '.kwwwwwwkk.ktk',
       '.kkccccaakkttk', '.kawwwaasakttk', '.kawwwasaaktk.', '.kawwwaasakk..', '.kwkwwkaaak...', '.kwwkwwksak...', '..kkkkkkkk....']
LOAF = ['.kk....kk.......', 'khik..kihk......', 'khhkkkkhhkkkkk..', 'khhsHHshhkaasak.', 'khehHHhEhkasaask', 'khehwwhEhkaaaaak', 'khhwnnwhhkaasaak',
        '.kwwwwwwkasaaatk', '.kkccccaaaasattk', '.kwwaaaaTTttttk.', '..kkkkkkkkkkkk..']
STAND = ['..............kk.', '.kk....kk....kTTk', 'khik..kihk...kTTk', 'khhkkkkhhk..kttk.', 'khhsHHshhkkkkttk.', 'khehHHhEhkaasatk.', 'khehwwhEhkaaaatk.', 'khhwnnwhhkasaaak.',
         '.kwwwwwwkaaasaak.', '.kkccccaaasaasak.', '..kwwwaaaaaaaaak.', '..kwwkaakkkkaaak.', '..kwk.kwk..kakwk.', '..kkk.kkk..kkkkk.']
KIT = ['.k....k....', 'kikkkkik...', 'khsHHshk.kk', 'kheHHEhkkTk', 'khhnnhhkktk', '.kwwwwkkttk', '.kccccaktk.', '.kwwwaaak..', '.kwkwkwk...', '..kkkkk....']
W, INK, PINK = '#fffaf0', '#3a2430', '#f2a3a0'
ORANGE = dict(h='#f0a04b', s='#c9702a', w='#ffe3b8')
TABBY = dict(h='#8d7460', s='#4b3a30', w=W)
CATS = [   # the order of CATS in web/cats.js
    ('chonks', LOAF, dict(h='#93765f', s='#93765f', H='#5d483b', a=W, w=W, t='#93765f')),
    ('pablo', SIT, dict(TABBY, h='#6b594b', H=W, t='#4b3a30')),
    ('maria', SIT, dict(h='#b8ab9a', s='#5a5048', w='#d6ccbd')),
    ('kelu', SIT, dict(h='#eebb85', s='#cf8c50', w='#fbe3c2')),
    ('alice', LOAF, dict(h=W, H='#a9855f', s=W, w=W, t='#dd9a58')),
    ('megaknight', SIT, dict(h='#eb9a4e', H=W, s='#eb9a4e', a=W, w=W, t='#eb9a4e')),
    ('kaali', LOAF, dict(h='#b39470', s='#5f4a36', w='#dcc7a6')),
    ('mia', STAND, dict(ORANGE, w=W, c='#23202e')),
    ('coco', STAND, dict(h=W, H='#8a8078', s=W, w=W, t='#5a5350')),
    ('mimi', KIT, dict(h=W, s=W, w=W, c='#c8952f')),
    ('pattice', LOAF, dict(h='#eab06c', s='#c98a48', w='#f6d3a0', eyes='shut')),
    ('mogu', STAND, dict(h='#75624f', H=W, s='#3b3431', a='#665c54', w=W, t='#3b3431', E='#4f4238')),
    ('mites', LOAF, dict(h='#7d6857', H=W, s='#5a4a3f', a='#a2968b', w=W, t='#4a403a', eyes='shut')),
    ('batman', LOAF, dict(h='#eda055', s='#eda055', w='#f9cd93')),
    ('licky-licky', STAND, dict(h='#e2c08a', s='#a97f4a', w='#f4dfb6', c='#3aa05a')),
    ('marx', SIT, dict(h='#a8a49c', s='#4a4846', w='#cfcbc2')),
    ('curie', SIT, dict(h=W, H='#e79a4a', s='#e79a4a', a=W, w=W, t='#e79a4a')),
    ('diana', STAND, dict(h='#dd9a58', H='#6b594b', s='#6b594b', a=W, w=W, t='#6b594b')),
    ('cheeto', LOAF, dict(h='#e98f35', s='#b8611f', w='#f7b768', c='#1f9b8f', eyes='shut')),
]
CW, CH, N = 30, 26, 16

def draw(rows, coat, shut=False, flick=False, breath=False):
    """One cat in one pose, in a cell as big as the rows need, with a pixel to spare for the tail and the breath."""
    c = {'k': INK, 'i': PINK, 'n': '#d9686a', 'e': INK, 'E': INK, **coat}
    c.setdefault('H', c['h']); c.setdefault('a', c['h']); c.setdefault('t', c['a']); c.setdefault('c', c['w']); c['T'] = c['t']
    shut = shut or coat.get('eyes') == 'shut'
    if shut: c['e'] = c['E'] = coat['h']
    im = Image.new('RGBA', (len(rows[0]) + 1, len(rows) + 1)); fold = len(rows) - 4      # breathing in makes the belly one row taller
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.': continue
            col = '#6b4436' if shut and ch in 'eE' and rows[y + 1][x] not in 'eE' else c[ch]          # a closed eye is one line
            rgba = tuple(bytes.fromhex(col[1:])) + (255,)
            tail = flick and (ch == 'T' or ch == 'k' and rows[y][x - 1:x] == 'T')                     # the tail tip moves one pixel
            for dy in {0 if breath and y < fold else 1} | ({0, 1} if breath and y == fold else set()):
                im.putpixel((x, y + dy), rgba)
                if tail: im.putpixel((x + 1, y + dy), rgba)
    return im

def cell(*parts):
    """A frame. Each part is a picture, how far right of the middle it is and how high above the ground."""
    im = Image.new('RGBA', (CW, CH))
    for pic, dx, up in parts:
        im.alpha_composite(pic, (max(0, min(CW - pic.width, (CW - pic.width) // 2 + dx)), max(0, CH - 1 - pic.height - up)))
    return im

def bits(rows, **c):
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x, y), tuple(bytes.fromhex(c[ch][1:])) + (255,))
    return im

Z = bits(['wwww', '..w.', '.w..', 'wwww'], w=W)
def usual(rows, coat):
    """Breathes, blinks and flicks its tail. The sleepers snore."""
    out = []
    for f in range(N):
        me = draw(rows, coat, shut=f in (6, 13), flick=f in (2, 3, 8, 9, 10), breath=f % 8 >= 4)
        out.append(cell((me, 0, 0), *([(Z, -4 - f % 8 // 3, 11 + f % 8)] if coat.get('eyes') == 'shut' and f % 8 < 7 else [])))
    return out

def mimi(rows, coat):
    """Zoomies: a dash to the right, a skid, a dash back, then she sits and looks innocent."""
    puff, out = bits(['.w.', 'www'], w='#e8dcc0'), []
    for f in range(N):
        if f < 5: x, up, flip = -8 + f * 4, f % 2 * 2, True
        elif f == 5: x, up, flip = 9, 0, True
        elif f < 11: x, up, flip = 8 - (f - 6) * 4, f % 2 * 2, False
        else: x, up, flip = -8, 0, False
        me = draw(rows, coat, shut=f == 13, flick=f in (0, 2, 4, 7, 9, 12, 14))
        me = me.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if flip else me
        out.append(cell(*([(puff, x + (-8 if flip else 8), 0)] if up == 0 and f < 11 else []), (me, x, up)))
    return out

def diana(rows, coat):
    """Hunts a butterfly: wiggle, leap, miss, land, pretend nothing happened."""
    wide, thin = bits(['bb.bb', 'bbkbb', '.bkb.'], b='#ffd24a', k=INK), bits(['.b.', '.k.', '.b.'], b='#ffd24a', k=INK)
    path = [(6, 12), (7, 13), (6, 12), (7, 11), (6, 12), (7, 13), (8, 16), (9, 19), (10, 20), (8, 21), (5, 21), (1, 20), (-2, 18), (0, 16), (3, 14), (5, 13)]
    jump = {5: (-3, 0), 6: (0, 5), 7: (3, 9), 8: (5, 9), 9: (6, 5), 10: (6, 0)}
    out = []
    for f in range(N):
        x, up = jump.get(f, (-4 + f % 2, 0) if f < 5 else (6 - max(0, f - 11) * 2, 0))
        me = draw(rows, coat, shut=f in (10, 11), flick=f % 2 == 0, breath=f in (6, 7, 8)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        out.append(cell((me, x, up), ((wide, thin)[f % 2], *path[f])))
    return out

WEB = Path(__file__).parent.parent / 'web/sprites'
def rgba(c): return tuple(bytes.fromhex(c[1:])) + (255,)
def oval(cx, cy, rx, ry): return lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
def rope(points, r):
    """A thick line through the points, for tails and legs."""
    def inside(x, y):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            n = (bx - ax) ** 2 + (by - ay) ** 2 or 1; t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / n))
            if (x - ax - t * (bx - ax)) ** 2 + (y - ay - t * (by - ay)) ** 2 <= r * r: return True
        return False
    return inside
def shape(im, parts, fill, *patches, ink=INK):
    """Fills the parts as one shape with an ink outline. A patch is an oval of another colour on top."""
    inside = lambda x, y: any(p(x, y) for p in parts)
    for y in range(im.height):
        for x in range(im.width):
            if not inside(x, y): continue
            edge = not all(inside(*q) for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            im.putpixel((x, y), rgba(ink if edge else next((c for p, c in patches if p(x, y)), fill)))
def dots(im, color, *spots):
    for x, y in spots:
        if 0 <= x < im.width and 0 <= y < im.height: im.putpixel((round(x), round(y)), rgba(color))

O, SHADE = '#e79a4a', '#e8d5bd'
def face(im, x, y, shut=False, tongue=False, mood=''):
    """Curie's head: round cheeks, orange over both eyes, white down the middle."""
    ear = lambda side: lambda px, py: y - 9 <= py <= y - 2 and abs(px - (x + side * 5)) <= (py - y + 10) * .45
    big = mood == 'open'                                                                              # her jaw drops as wide as she is
    shape(im, [oval(x, y, 7.4 + (mood == 'chew') * 1.6, 5.6), ear(-1), ear(1), *([oval(x, y + 4, 8.4, 7.4)] if big else [])], W, (oval(x - 5, y - 4, 3.6, 4), O), (oval(x + 5, y - 4, 3.6, 4), O))
    dots(im, PINK, (x - 5, y - 6), (x + 5, y - 6), (x - 5, y - 5), (x + 5, y - 5))
    e = y - 2 if big else y
    if mood in ('happy', 'chew'): dots(im, INK, *((x + s * 3 + k, e - (k == 0)) for s in (-1, 1) for k in (-1, 0, 1)))
    elif mood == 'love': dots(im, '#f0408a', *((x + s * 3 + a, e + b) for s in (-1, 1) for a, b in ((-1, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (0, 1))))
    elif mood == 'shock':
        dots(im, INK, *((x + s * 3 + a, e + b) for s in (-1, 1) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)))
    elif shut: dots(im, INK, *((x + s * k, e) for s in (-1, 1) for k in (3, 4)))
    else: dots(im, INK, *((x + s * 3, e + k) for s in (-1, 1) for k in (-1, 0)))
    if mood == 'angry': dots(im, INK, *((x + s * k, e - 4 + (k < 4) + (k < 3)) for s in (-1, 1) for k in (2, 3, 4, 5)))
    if big:
        shape(im, [oval(x, y + 5, 6.6, 5.2)], '#7a1f2b', (oval(x, y + 9, 4, 2.6), '#f0709a'))
        dots(im, W, *((x + s * k, y + 1 + r) for s in (-1, 1) for k, r in ((3, 0), (3, 1), (4, 1)))); dots(im, '#d9686a', (x, y - 1)); return
    dots(im, '#d9686a', (x, y + 1), *([(x, y + 3), (x + 1, y + 3), (x, y + 4)] if tongue else []))
    dots(im, INK if mood in ('burp', 'shock') else '#c9a58d', *([(x, y + 3), (x - 1, y + 3), (x, y + 4), (x - 1, y + 4)] if mood in ('burp', 'shock') else [(x - 1, y + 2), (x + 1, y + 2)]))

def sit(fat=0, lean=0, tail=0, shut=False, lick=None, mood='', bump=None):
    """Sitting: narrow shoulders, a very wide bottom. fat is how far the belly has spread."""
    im = Image.new('RGBA', (42, 30)); x = 18 + lean
    shape(im, [rope([(31, 27), (37, 26), (38, 21 - tail), (36, 18 - tail)], 2)], O)
    shape(im, [oval(18, 19.4 + fat * .3, 15.6 + fat * .9, 9.4 - fat * .5), oval(x, 14, 9.5, 7), *([oval(*bump, 3.2, 3.2)] if bump else [])], W, (oval(30, 17, 6, 6), O), (oval(7, 24, 4, 3.4), O))
    dots(im, SHADE, *((18 + k, 21 + (abs(k) < 9) + (abs(k) < 7) + fat // 2) for k in range(-11, 12) if abs(k) > 5))      # where the belly rests
    legs = (-1, 1) if lick is None else (-1,)
    for side in legs:
        shape(im, [rope([(18 + side * 3 + lean / 2, 21), (18 + side * 3, 27)], 2)], W)
        for q in (-1, 0, 1): dots(im, W, (18 + side * 3 + q, 19), (18 + side * 3 + q, 20))
    if lick is None: face(im, x, 9, shut, mood=mood)
    else:
        face(im, x, 9 + lick, True, tongue=lick == 1)
        shape(im, [rope([(24, 20), (23, 15 - lick)], 2)], W)                                       # the paw goes to her mouth
    return im

def walk(step, mood=''):
    """A waddle to the left. The belly nearly touches the ground and swings behind the steps."""
    im = Image.new('RGBA', (42, 30)); up, swing = step % 2, (0, 1, 0, -1)[step % 4]
    shape(im, [rope([(33, 15), (37, 10), (36 + swing, 4)], 2)], O)
    for n, x in enumerate((12, 18, 27, 32)): shape(im, [rope([(x, 22), (x + (1 if (n + step) % 2 else -1), 27 - ((n + step) % 2 and up))], 1.9)], W)
    shape(im, [oval(22, 15.6 - up * .5, 14.6, 8.6), oval(22 + swing * 1.4, 19.6, 13, 6.4)], W, (oval(33, 12, 7, 6), O), (oval(19, 8, 5, 3), O))
    dots(im, SHADE, *((15 + k + swing, 21 + (k > 2) + (k > 12) * -1) for k in range(16)))
    face(im, 9, 13 - up, mood=mood)
    return im

def lie(fat=0, tail=0, shut=True, paw=0, mood=''):
    """On her side, belly out."""
    im = Image.new('RGBA', (42, 30))
    shape(im, [rope([(35, 26), (39, 24 - tail), (38, 20 - tail)], 1.8)], O)
    shape(im, [oval(23, 20 - fat * .4, 15 - fat * .5, 8.4 + fat * .7)], W, (oval(33, 16, 6, 5), O), (oval(21, 12, 5, 2.6), O))
    for x, r in ((16, paw), (28, 0)): shape(im, [rope([(x, 23), (x - 3, 26.6 - r)], 1.9)], W)
    dots(im, SHADE, *((18 + k, 21 + (k > 1) + (k > 7) * -1) for k in range(10)))
    face(im, 8, 21, shut, mood=mood)
    return im

def curie():
    """Sits and jiggles, licks a paw, waddles, flops over for a nap and gets up again. 64 frames."""
    f = [sit(0, 0, 0), sit(0, 0, 1), sit(0, 0, 1), sit(1, 0, 0), sit(1, 0, 0, True), sit(0, 0, 1), sit(0, 1, 1), sit(0, 1, 0)]
    f += [sit(0, 0, k % 2, lick=(0, 1, 1, 0)[k % 4]) for k in range(12)] + [sit(1), sit(0, 0, 1)]
    f += [walk(k) for k in range(16)]
    f += [sit(0, 0, 1), sit(1, -1), lie(-2, 1, False), lie(2, 0), lie(-2, 1), lie(1, 1), lie(-1), lie(0)]
    f += [lie(k // 2 % 2, k // 3 % 2, paw=k in (7, 8)) for k in range(12)]
    f += [lie(1, 1, False), sit(1, -1, 0), sit(-1, 0, 1), sit(1, 0, 1), sit(-1), sit(0)]
    assert len(f) == 64, len(f)
    sheet = Image.new('RGBA', (42 * 64, 30))
    for i, im in enumerate(f): sheet.paste(im, (i * 42, 0))
    sheet.save(WEB / 'curie.png', optimize=True)

RED = '#ff2a2a'
def fury(f, puff=1, jerk=0, paw=None, mouth=True, legs=0):
    """Diana with her fur on end, back arched and eyes red, in a 30 x 26 cell. paw is how high the striking paw is."""
    im = Image.new('RGBA', (30, 26)); x = 9 + jerk
    spike = lambda x0, y0, r: lambda px, py: (px - x0) ** 2 + (py - y0) ** 2 <= (r + (1.3 * puff if (px + py + f) % 3 == 0 else 0)) ** 2
    shape(im, [spike(23, 18 - k * 2, 1.3 + puff) for k in range(int(3 + 4 * puff))], '#6b594b')       # a bottle brush for a tail
    for k in (0, 1): shape(im, [rope([(13 + k * 8, 19), (13 + k * 8 + jerk + (legs if k else -legs), 23.4)], 1.5)], W)
    shape(im, [spike(13, 18 - puff, 4), spike(17, 16.5 - puff * 3, 4.2), spike(21, 18 - puff, 4)], W, (oval(18, 11, 4, 3), '#6b594b'))
    ear = lambda side: lambda px, py: 8 <= py <= 14 and abs(px - (x + side * 3.5)) <= (py - 7) * .4
    shape(im, [oval(x, 16, 5.6, 4.9), ear(-1), ear(1)], W, (oval(x - 3, 12, 3, 3), '#dd9a58'), (oval(x + 2, 12, 4, 3), '#6b594b'))
    if puff <= .5: dots(im, INK, (x - 2, 16), (x + 2, 16), (x - 2, 15), (x + 2, 15)); dots(im, '#d9686a', (x, 17)); return im
    dots(im, RED, (x - 3, 15), (x - 2, 16), (x - 3, 16), (x + 3, 15), (x + 2, 16), (x + 3, 16)); dots(im, INK, (x - 3, 14), (x - 2, 15), (x + 3, 14), (x + 2, 15), (x - 4, 13), (x + 4, 13))
    if mouth: dots(im, '#7a1f2b', *((x + k, 18 + r) for k in (-1, 0, 1) for r in (0, 1))); dots(im, W, (x - 1, 18), (x + 1, 18))
    if paw is not None: shape(im, [rope([(x + 1, 21), (5, paw)], 1.4)], W)
    return im
def rage():
    """Diana, tapped: six moves of 16 frames, a row each. Swipes, a tornado, laser eyes, stomping, breathing fire, a golden super form."""
    w, h = 48, 36; sheet = Image.new('RGBA', (w * N, h * 6)); bob = lambda f: f % 2 * 2 - 1
    mark = [(0, 1), (1, 1), (1, 0), (3, 0), (3, 1), (4, 1), (0, 3), (1, 3), (1, 4), (3, 4), (3, 3), (4, 3)]
    for f in range(N):
        puff = min(1, f / 3, (N - f) / 3); on = 2 < f < 14; jerk = bob(f) if on else 0
        def stage(cat, dx=9, up=0):
            im = Image.new('RGBA', (w, h)); im.alpha_composite(cat, (dx, 9 - up))
            if on: dots(im, RED, *((dx + 20 + a, 3 + b + f % 2) for a, b in mark))                    # the anger mark
            return im
        rows = []
        hit = f % 4; im = stage(fury(f, puff, jerk, (11, 15, 22, 21)[hit] if on else None))           # swipes
        if on and hit in (1, 2): dots(im, RED, *((9 + m // 2 + c * 3, 13 + m + c) for c in range(3) for m in range(7 if hit == 1 else 4)))
        rows.append(im)
        im = stage(fury(f, puff)) if not on else Image.new('RGBA', (w, h))                            # a tornado with eyes in it
        if on:
            for k in range(8):
                sway = round(2.4 * math.sin(f * 1.6 + k * .7)); r = 4 + k * 1.5
                shape(im, [oval(24 + sway, 32 - k * 3, r, 2)], (W, '#6b594b', W, '#dd9a58')[(k + f) % 4])
                dots(im, '#cfd8e6', (24 + sway - r - 2 - f % 2, 32 - k * 3), (24 + sway + r + 2 + f % 2, 31 - k * 3), (24 + sway + r + 3 + f % 2, 31 - k * 3))
            e = round(2.4 * math.sin(f * 1.6 + 4)); dots(im, RED, *((24 + e + side * 4 + a, 13 + b) for side in (-1, 1) for a in (0, 1) for b in (0, 1)))
            for k in range(3): dots(im, W, *((24 + round(16 * math.cos(f * 1.1 + k * 2.1)) + q, 16 + k * 5 + q) for q in (0, 1, 2)))
        rows.append(im)
        im = stage(fury(f, puff, jerk if f < 6 else 0), dx=18)                                        # laser eyes, sweeping the ground
        if 5 < f < 14:
            end = (0, 18 + (f - 6) * 2)
            for ey in (24, 25): shape(im, [rope([(24 if ey == 24 else 30, 25), (end[0], end[1])], .9)], '#ff6a4a', ink=RED)
            dots(im, '#ffe27a', *((q * 2 % 7, end[1] - 1 - (q * 5 + f * 3) % 6) for q in range(5)))
        rows.append(im)
        t = (f - 3) % 4; up = (0, 5, 8, 3)[t] if on else 0; im = stage(fury(f, puff, legs=2 if up else 0), up=up)     # stomping cracks into the ground
        if on and t == 0:
            for side in (-1, 1): dots(im, INK, *((24 + side * (9 + q), 34 - (q % 3 == 1)) for q in range(12))); dots(im, '#e8dcc0', *((24 + side * (12 + q * 2), 31 - (q * 7) % 5) for q in range(4)))
        rows.append(im)
        im = stage(fury(f, puff, -1 if 5 < f < 14 else 0), dx=18)                                     # breathing fire
        if 5 < f < 14:
            far = min(18, (f - 5) * 6)
            for q in range(far, 0, -2):
                wob = round(1.6 * math.sin(q * .9 + f * 2)); r = 1 + q * .26
                for c, m in (('#ff5a1f', 1), ('#ffae2b', .65), ('#fff1a8', .3)):
                    blob = oval(24 - q, 28 + wob - q * .15, 1.8 * m + .4, r * m)
                    for yy in range(h):
                        for xx in range(0, 25):
                            if blob(xx, yy) and (im.getpixel((xx, yy))[:3] != rgba('#fff1a8')[:3]): im.putpixel((xx, yy), rgba(c))
        rows.append(im)
        im = Image.new('RGBA', (w, h))                                                                # floating in a golden flame
        if on:
            for c, m in (('#ffb52b', 1), ('#ffe27a', .8), ('#fff6cf', .58)):
                for k in range(-4, 5):
                    tall = (24 - abs(k) * 3.4 + 4 * math.sin(f * 2.1 + k * 2.3)) * m
                    for yy in range(h):
                        for xx in range(w):
                            if 0 <= 33 - yy <= tall and abs(xx - 24 - k * 4 * m) <= 3.4 * (1 - (33 - yy) / (tall + 1)) + .6: im.putpixel((xx, yy), rgba(c))
            for side in (-1, 1):                                                                      # lightning, and stones lifting off the ground
                if (f + side) % 3: dots(im, '#4fd8ff', *((24 + side * (17 + (q // 3) % 2 * 2 - q % 3), 8 + q + f % 3 * 3) for q in range(9)))
                dots(im, '#8a5a3c', *((24 + side * (12 + q * 4) + a, 32 - (f * 2 + q * 5) % 22 + b) for q in range(2) for a in (0, 1) for b in (0, 1)))
        im.alpha_composite(stage(fury(f, puff, legs=1 if on else 0), up=(0, 0, 0, 1, 3, 4, 5, 5, 4, 5, 5, 4, 3, 1, 0, 0)[f])); rows.append(im)
        for r, im in enumerate(rows): sheet.paste(im, (f * w, r * h))
    sheet.save(WEB / 'diana-rage.png', optimize=True)
def burp():
    """Curie, tapped: her belly rumbles, her cheeks fill, and out comes the biggest burp in the hostel. Then a small one. 24 frames."""
    w, h = 56, 40; sheet = Image.new('RGBA', (w * 24, h)); G, g = '#7fae3a', '#b9d96a'
    word = bits(['kk..k.k.kk..kk.', 'k.k.k.k.k.k.k.k', 'kk..k.k.kk..kk.', 'k.k.k.k.k.k.k..', 'kk..kkk.k.k.k..'], k=INK)
    for f in range(24):
        im = Image.new('RGBA', (w, h)); shake = f % 2 if 9 <= f <= 15 else 0
        if f < 2: cat = sit(f, tail=f)
        elif f < 6: cat = sit(1 + f % 2, mood='shock', bump=((4, 21), (8, 12), (28, 11), (32, 18))[f - 2])      # something is moving in there
        elif f < 9: cat = sit(f - 4, mood='chew')                                                     # hold it in, hold it in
        elif f < 16: cat = sit((4, 0, 3, 0, 2, 0, 1)[f - 9], tail=f % 2 * 2, mood='open')
        elif f < 18: cat = sit(0, shut=True)
        elif f == 18: cat = sit(2, mood='shock')
        elif f == 19: cat = sit(0, mood='burp')
        else: cat = sit(f % 2, tail=f % 2, mood='happy')
        im.alpha_composite(cat, (14 - shake, 10))
        if 9 <= f < 20:                                                                               # the cloud rolls out of her mouth and thins
            t = f - 9; grow = min(1, (t + 1) / 4); cx, cy = 27 - 13 * grow, 24 - 12 * grow - max(0, t - 6)
            puffs = [(cx + a * grow, cy + b * grow, r * (.35 + .65 * grow) - max(0, t - 6) * .8) for a, b, r in ((-7, 1, 5), (0, -2, 6.5), (7, 1, 5.5), (1, 3, 6))]
            puffs = [p for p in puffs if p[2] > 1]
            if puffs: shape(im, [oval(x, y, r, r) for x, y, r in puffs], g, *((oval(x, y + r * .7, r, r * .6), G) for x, y, r in puffs), ink='#4d7a2a')
            if 3 <= t <= 7: im.alpha_composite(word, (round(cx) - 7, max(0, round(cy) - 3 - t % 2)))
        if 9 <= f < 15: dots(im, W, *((44 + q + (f % 3), 6 + k * 5 - q // 2) for k in range(3) for q in range(4)))          # the shock of it
        if f >= 19: shape(im, [oval(26 - (f - 19) * 2, 20 - (f - 19) * 3, 2.6, 2.2)], g, ink='#4d7a2a')     # one more, for luck
        sheet.paste(im, (f * w, 0))
    sheet.save(WEB / 'curie-burp.png', optimize=True)
def belly():
    """Marx, tapped: he sits, flops onto his back and gets the best belly rub of his life. 24 frames."""
    fr = []; coat = next(c for n, _, c in CATS if n == 'marx')
    hand = bits(['....bbb', '...sssb', '.sssss.', 'ssssss.', 's.s.s..'], s='#f0b98d', b='#2b56c4')
    heart = bits(['p.p', 'ppp', '.p.'], p='#f0509a')
    for f in range(24):
        if f < 2 or f > 21: fr.append(cell((draw(SIT, coat, shut=True), 0, 0))); continue
        im = Image.new('RGBA', (CW, CH)); kick = lambda k: round(math.sin(f * 1.7 + k * 1.9))
        shape(im, [rope([(23, 22), (27, 23 - (f // 2 % 2) * 3)], 1.5)], coat['h'], )
        squeeze = f % 4 < 2
        shape(im, [oval(16, 19.6 + squeeze * .4, 8.6 + squeeze * .6, 5 - squeeze * .4)], coat['h'], (oval(16, 18, 6, 3.6), W))
        for k, x in enumerate((11, 14, 19, 22)): shape(im, [rope([(x, 16), (x + kick(k), 13)], 1.3)], W)      # paws in the air
        shape(im, [oval(6, 19, 5.4, 4.6), lambda x, y: 21 <= y <= 25 and abs(x - 3) <= (26 - y) * .45, lambda x, y: 21 <= y <= 25 and abs(x - 9) <= (26 - y) * .45], coat['h'], (oval(6, 16, 3, 2), W))
        dots(im, INK, (3, 20), (4, 21), (5, 20), (7, 20), (8, 21), (9, 20)); dots(im, '#d9686a', (6, 18)); dots(im, '#f0709a', (6, 16), (6, 15), (7, 15))      # upside down and delighted
        if f > 3: im.alpha_composite(hand, (13 + (0, 1, 3, 4, 3, 1)[f % 6], 12))
        for k in range(2):
            t = (f + k * 5) % 10
            if f > 5: im.alpha_composite(heart, (3 + k * 19 + t % 2, max(0, 11 - t)))
        fr.append(im)
    sheet = Image.new('RGBA', (CW * 24, CH))
    for i, im in enumerate(fr): sheet.paste(im, (i * CW, 0))
    sheet.save(WEB / 'marx-belly.png', optimize=True)

def marx():
    """Marx has one thought at a time. He stares, wonders, chases his own tail, gets dizzy, falls over and forgets why. 48 frames."""
    coat = next(c for n, _, c in CATS if n == 'marx')
    ask = bits(['.ww.', 'w..w', '..w.', '....', '..w.'], w=W); star = bits(['.y.', 'yyy', '.y.'], y='#ffd24a')
    def derp(rows, look=0, tongue=True, **how):
        im = draw(rows, coat, **how); top = 5 if rows is SIT else 6                                  # crossed eyes, tongue out
        for side, x in enumerate((2, 6)):
            dots(im, W, *((x + a, top + b) for a in (0, 1) for b in (0, 1)))
            dots(im, INK, (x + ((1 - side) if look == 0 else side if look == 1 else 0), top + (side if look else 1)))
        if tongue: dots(im, '#f0709a', (5, top + 3), (5, top + 4))
        return im
    stars = lambda f: [(star, round(8 * [1, 0, -1, 0][(f + k * 2) % 4]), 19 + [0, 2, 0, -2][(f + k * 2) % 4]) for k in (0, 1)]
    flip = lambda im: im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    turn = lambda angle, **how: derp(SIT, 1, **how).rotate(angle, Image.Resampling.NEAREST, expand=True)
    fr = [cell((derp(SIT, f // 4 % 2, flick=f in (2, 3)), 0, 0), *([(ask, 1, 19 + f % 2)] if f > 5 else [])) for f in range(10)]
    for f in range(12): fr.append(cell((flip(derp(STAND, 1, flick=True)) if f % 2 else derp(STAND, 1, flick=True), (-3, 2, 3, -2)[f % 4], f % 3 == 1)))
    for f in range(6): fr.append(cell((derp(SIT, f % 2, flick=f % 2 == 0), (1, 0, -1, 0)[f % 4], 0), *stars(f)))
    fr += [cell((turn(a), a // 30, 0)) for a in (20, 50, 78, 90)]
    for f in range(9): fr.append(cell((turn(90, flick=f % 3 == 0), 3, 0), *([(ask, 3, 16 + f % 2)] if f > 3 else [])))
    fr += [cell((turn(a), a // 30, 0)) for a in (60, 25)] + [cell((derp(SIT, 0, tongue=f > 1), 0, 0)) for f in range(5)]
    assert len(fr) == 48, len(fr)
    sheet = Image.new('RGBA', (CW * 48, CH))
    for i, im in enumerate(fr): sheet.paste(im, (i * CW, 0))
    sheet.save(WEB / 'marx.png', optimize=True)

SPECIAL = {'mimi': mimi, 'diana': diana}
def main():
    sheet = Image.new('RGBA', (CW * N, CH * len(CATS)))
    for i, (name, rows, coat) in enumerate(CATS):
        for f, im in enumerate(SPECIAL.get(name, usual)(rows, coat)): sheet.paste(im, (f * CW, i * CH))
    sheet.save(WEB / 'cats.png', optimize=True)
    curie(); burp(); rage(); marx(); belly()                  # these three have pictures of their own

if __name__ == '__main__': main()
