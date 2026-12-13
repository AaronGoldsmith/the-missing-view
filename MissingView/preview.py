"""Rebuild the README animation from the two exact camera models.

Compile stroke.so as described in README.md before running. Set PREVIEW_FONT
to a bold sans-serif TrueType file if DejaVu Sans is unavailable.
"""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from render import curves, draw, project
from worlds import hidden_matrix, index, target, trees

WIDTH, HEIGHT, TOP = 512, 454, 68
BG = (5, 8, 15)
MINT, GOLD, IVORY = (95, 243, 224), (255, 185, 89), (249, 245, 234)
FONT = os.environ.get("PREVIEW_FONT", "DejaVuSans-Bold.ttf")
LABEL = ImageFont.truetype(FONT, 22)
TAG = ImageFont.truetype(FONT, 19)
ANCHORS = ["", "L", "R", "LRL", "RLR"]
POINTS = trees(3)
BOTH = [target(POINTS, bit) - hidden_matrix()[5] for bit in (False, True)]


def marks(canvas, column, scale, center):
    """Highlight exactly five common observations and the sixth query."""
    pen = ImageDraw.Draw(canvas)

    def xy(world, word):
        x, y = BOTH[world][index(word)]
        return (round((column + .5) * WIDTH + scale*x),
                round(TOP + HEIGHT/2 - (y-center)*scale))

    def dot(pt, color):
        x, y = pt
        pen.ellipse((x-8, y-8, x+8, y+8), fill=color, outline=BG, width=2)
        pen.ellipse((x-2, y-2, x+2, y+2), fill=IVORY)

    for word in ANCHORS:
        dot(xy(column, word), MINT)
    x, y = xy(column, "LL")
    if column:
        _, y0 = xy(0, "LL")
        for v in range(y0+8, y-5, 8):
            pen.line((x, v, x, v+3), fill=GOLD, width=2)
        pen.ellipse((x-6, y0-6, x+6, y0+6), outline=GOLD, width=2)
        pen.text((x-9, (y+y0)/2), "−0.32", font=TAG, fill=GOLD, anchor="rm",
                 stroke_width=3, stroke_fill=BG)
    dot((x, y), GOLD)
    pen.text((x-14, y), "LL", font=TAG, fill=GOLD, anchor="rm",
             stroke_width=3, stroke_fill=BG)


def render_frame(strokes, level):
    # The two panels share a scale. At depth three their origins also align.
    xy = target(trees(level), True) - hidden_matrix()[5]
    y = xy[:, 1]
    span = max(1.41, 2.18*abs(xy[:, 0]).max(), 1.105*np.ptp(y)*WIDTH/HEIGHT)
    centers = (.14 + .06*min(1., (level-3)/3), (y.max()+y.min())/2)
    sheet = Image.new("RGB", (WIDTH*2, HEIGHT+TOP+8), BG)
    pen = ImageDraw.Draw(sheet)
    for k, (label, shift) in enumerate([("Four coordinates", 0.), ("Five coordinates", -.32)]):
        center = .14 if level == 3 else centers[k]
        panel = draw(strokes, shift, WIDTH, HEIGHT, center=(0., center),
                     span=span, amp=1.92, glow=.27, ls=1.16)
        sheet.paste(panel, (WIDTH*k, TOP))
        pen.text((WIDTH*(k+.5), 37), label, fill=IVORY, font=LABEL, anchor="mm")
        if level == 3:
            marks(sheet, k, WIDTH/span, center)
    pen.line((WIDTH, 24, WIDTH, HEIGHT+TOP-18), fill=(33, 47, 65))
    return sheet


def main():
    arcs = curves(17)
    levels = arcs[:, -1]
    strokes = project(arcs, hidden_matrix())
    # The hidden feature contributes along the vertical screen axis.
    strokes[:, [2, 3]] = strokes[:, [3, 2]]
    strokes[:, [6, 7]] = strokes[:, [7, 6]]
    frames = []
    for d in range(17, 2, -1):
        stop = np.searchsorted(levels, d, "right")
        frames.append(render_frame(strokes[:stop], d))
    # One shared palette avoids temporal flicker in the faint branches.
    swatch = Image.new("RGB", (512, 265*len(frames)))
    for i, im in enumerate(frames):
        swatch.paste(im.resize((512, 265)), (0, i*265))
    palette = swatch.quantize(256, method=Image.Quantize.MEDIANCUT)
    frames = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    seq = frames + frames[-2:0:-1]
    durations = [2650] + [90]*13 + [2100] + [110]*13
    out = Path(__file__).resolve().parents[1] / "media" / "two-worlds.gif"
    seq[0].save(out, save_all=True, append_images=seq[1:], loop=0,
                duration=durations, optimize=False, disposal=1)


if __name__ == "__main__":
    main()
