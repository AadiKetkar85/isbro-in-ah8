"""Draws the poses for the scenes in web/stage.js: Curie in web/sprites/act-curie.png and Lil Bro in web/sprites/act-small.png."""
import json
import numpy as np
from PIL import Image
import cats as C
import fun as F
import mini as M
from animate import CYAN, Layer

def back():
    """From behind: all bottom."""
    im = C.sit(1); C.shape(im, [C.oval(18, 9, 7.4, 5.6), C.oval(18, 19, 15.6, 9.4)], C.W, (C.oval(30, 15, 7, 7), C.O), (C.oval(10, 8, 6, 5), C.O))
    C.shape(im, [C.rope([(18, 24), (22, 27), (30, 27), (34, 24)], 2)], C.O); return im
def ball(turn):
    """Rolled up. She is the right shape for it."""
    im = Image.new('RGBA', (42, 30)); C.shape(im, [C.oval(20.5, 15.5, 13.4, 13.4)], C.W, (C.oval(29, 10, 7, 6), C.O), (C.oval(12, 23, 5, 4), C.O))
    C.face(im, 17, 15, True); return im.rotate(-90 * turn, center=(20.5, 15.5))
def boxed(up):
    """In a box that is too small for her."""
    im = Image.new('RGBA', (42, 30))
    if up: C.shape(im, [C.oval(20, 17, 14, 8)], C.W, (C.oval(30, 14, 5, 5), C.O)); C.face(im, 20, 10)
    C.shape(im, [lambda x, y: 7 <= x <= 34 and 17 <= y <= 29], '#c98a52', (lambda x, y: y < 20, '#e0a86c'), (lambda x, y: 19 <= x <= 22, '#a86c3a')); return im
def leap():
    im = Image.new('RGBA', (42, 30))
    C.shape(im, [C.rope([(33, 14), (39, 9)], 1.9)], C.O)
    for a, b in (((13, 18), (4, 22)), ((30, 18), (38, 23))): C.shape(im, [C.rope([a, b], 1.9)], C.W)
    C.shape(im, [C.oval(22, 14, 14.6, 7.6)], C.W, (C.oval(32, 11, 6, 5), C.O)); C.face(im, 9, 11, mood='happy'); return im
def flip(im):
    out = Image.new('RGBA', im.size); up = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM); out.paste(up, (0, im.height - up.getbbox()[3])); return out
CURIE = dict(
    sit=[C.sit(), C.sit(tail=1)], blink=[C.sit(shut=True)], lick=[C.sit(lick=0), C.sit(lick=1)], walk=[C.walk(k) for k in range(4)], stalk=[C.walk(k, 'angry') for k in range(4)],
    lie=[C.lie(0, 0, False), C.lie(0, 1, False)], sleep=[C.lie(0), C.lie(1), C.lie(1, 1), C.lie(0, 1)], open=[C.sit(mood='open')], chew=[C.sit(mood='chew'), C.sit(1, mood='chew')],
    full=[C.sit(2, mood='happy'), C.sit(3, tail=1, mood='happy')], bulge=[C.sit(2, mood='shock', bump=(4, 14)), C.sit(2, mood='shock', bump=(32, 13)), C.sit(3, mood='shock', bump=(6, 21)), C.sit(2, mood='shock', bump=(29, 10))],
    burp=[C.sit(1, mood='burp')], angry=[C.sit(mood='angry'), C.sit(tail=1, mood='angry')], shock=[C.sit(mood='shock')], crouch=[C.lie(-1, 0, mood='angry'), C.lie(-2, 1, mood='angry')],
    roll=[ball(k) for k in range(4)], leap=[leap()], back=[back()], love=[C.sit(mood='love'), C.sit(tail=1, mood='love')], happy=[C.sit(mood='happy'), C.sit(1, tail=1, mood='happy')],
    flop=[flip(C.lie(0, 0, False)), flip(C.lie(1, 1, False))], box=[boxed(True)], shutbox=[boxed(False)],
)

UP, DOWN, OUT = F.UP, F.DOWN, F.OUTW
def him(*a, **k): f = Layer(); f.keep = F.him(f, *a, **k); return f
def step(i): s = [0, 1, 0, -1][i]; return him(((14 + s, 38), (30 + s, 38)), legs=(2 * (s > 0), 2 * (s < 0)), dy=-(s != 0))
def legs(i): f = Layer(); M.him(f, legs=(i * 3, 3 - i * 3), arms=False, face=np.zeros_like(M.HEAD)); f.a[:37] = 0; return F.turned(f, 2, dy=6)
def squash():
    a = him(OUT, 'wide').a; out = Layer(); ys = np.nonzero(a[..., 3].any(1))[0]
    for k in range(9): out.a[35 + k] = a[ys[int(k * (len(ys) - 1) / 8)]]
    return out
def phone(i): f = him(((20, 34), (24, 34)), 'down'); f.box(19, 30, 7, 8, '#0b0f33').rect(20, 31, 5, 6, [CYAN, '#8ff3ff'][i]); return f
SMALL = dict(
    stand=[him(DOWN)], blink=[him(DOWN, 'shut')], walk=[step(k) for k in range(4)], scared=[him(UP, 'wide', 'open', dy=-1), him(((8, 29), (36, 29)), 'wide', 'open')], joy=[him(UP, 'joy', dy=-1), him(OUT, 'joy')],
    shut=[him(DOWN, 'shut'), him(DOWN, 'shut', k=1)], sit=[him(((15, 38), (29, 38)), dy=4, lower=False)], point=[him(((15, 38), (37, 31)), 'right')], hold=[him(((33, 33), (35, 35)), 'right')],
    push=[him(((34, 32), (35, 36)), 'right', tilt=2, legs=(0, 2)), him(((34, 32), (35, 36)), 'shut', tilt=2, legs=(2, 0))], think=[him(((15, 38), (24, 31)), 'left')], flat=[F.turned(him(OUT, 'shut'), 1, dy=5)],
    upside=[F.turned(him(OUT, 'wide', 'open'), 2)], legs=[legs(0), legs(1)], phone=[phone(0), phone(1)], squash=[squash()], dance=[him(((11, 27), (35, 35)), 'joy', dx=-1), him(((9, 35), (33, 27)), 'joy', dx=1)],
    cross=[him(((26, 35), (18, 35)), 'left')], head=[him((None, None), 'wide', 'open', dy=10, lower=False, arms=False)],
)
def sheet(poses, name, as_image):
    frames = [as_image(p) for group in poses.values() for p in group]; w, h = frames[0].size
    im = Image.new('RGBA', (w * len(frames), h)); index, n = {}, 0
    for i, f in enumerate(frames): im.paste(f, (i * w, 0))
    for k, group in poses.items(): index[k] = [n, len(group)]; n += len(group)
    im.save(C.WEB / f'act-{name}.png', optimize=True); return index
if __name__ == '__main__':
    acts = {'c': sheet(CURIE, 'curie', lambda i: i), 's': sheet(SMALL, 'small', lambda l: Image.fromarray(l.a.astype('uint8'), 'RGBA'))}
    (C.WEB / 'acts.js').write_text('// Made by art/stage.py: each pose, its first frame and how many it has.\nconst POSES = ' + json.dumps(acts) + '\n', encoding='utf8', newline='\n')
