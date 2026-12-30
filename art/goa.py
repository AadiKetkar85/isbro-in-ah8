"""Draws the row of Mangalore roof tiles along the top of the screen."""
from pathlib import Path
from PIL import Image
ROWS = ['oooooooo', 'rhhrrrrd', 'rhrrrrrd', 'rhrrrrrd', 'rrrrrrdd', 'okrrrddo', 'rhokkohr', 'rrrdorrr', 'rrddorrr', 'kddo.okr', '.oo...oo']
C = {'o': '#5a1f26', 'r': '#d8572f', 'h': '#f58a55', 'd': '#a83a29', 'k': '#7f2a28'}
im = Image.new('RGBA', (8, len(ROWS)))
for y, row in enumerate(ROWS):
    for x, c in enumerate(row):
        if c != '.': im.putpixel((x, y), tuple(bytes.fromhex(C[c][1:])) + (255,))
im.save(Path(__file__).parent.parent / 'web/sprites/eave.png', optimize=True)
