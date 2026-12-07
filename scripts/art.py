"""Draws the app icons and the link-preview card with the LL mark (icons/ll-mark.svg).

Run by .github/workflows/art.yml, which downloads the site's fonts first.
Locally:  FONT_DIR=/path/to/ttfs python3 scripts/art.py  (falls back to DejaVu so the layout can be checked).
Writes icons/*.png and og.png at the repo root.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.environ.get('FONT_DIR', '/tmp/fonts')
GRAPHITE, INK, ORANGE, TEAL, MUTED, TICK = '#111214', '#FAFAFA', '#EC4D25', '#2BCFCE', '#CDCDCF', '#8E9198'
SS = 4   # drawn at 4x and scaled down so the slanted edges come out smooth


def font(name, size, fallback, axes=None):
    for path in (os.path.join(FONTS, name), fallback):
        if path and os.path.exists(path):
            f = ImageFont.truetype(path, size)
            if axes and path != fallback:
                f.set_variation_by_axes(axes)
            return f
    sys.exit(f'missing font {name}')


DJV = '/usr/share/fonts/truetype/dejavu/'
# Archivo italic, wght 900, wdth 125 (axis order in the font: wght, wdth)
DISPLAY = lambda s: font('Archivo-Italic.ttf', s, DJV + 'DejaVuSans-BoldOblique.ttf', [900, 125])
BODY = lambda s: font('BarlowSemiCondensed-Regular.ttf', s, DJV + 'DejaVuSansCondensed.ttf')
LABEL = lambda s: font('BarlowSemiCondensed-Bold.ttf', s, DJV + 'DejaVuSansCondensed-Bold.ttf')

# LL mark geometry, in font units (1000 per em) with y up: two Archivo Italic Ls (wght 900, wdth 125)
# on one baseline, read as a rising bar chart. Same shapes as icons/ll-mark.svg and the site header.
# The short teal L's foot runs under the tall orange L, so the orange foot is the shared axis.
TEAL_L = [(0, 0), (95, 540), (342, 540), (280.2, 189), (667.2, 189), (634, 0)]
ORANGE_L = [(387, 0), (545.3, 900), (792.3, 900), (667.2, 189), (1113.2, 189), (1080, 0)]
# y-axis scale: five ticks up the left side, slanted like the letters
TICKS = [[(-230, 0), (-80, 0), (-69.8, 58), (-219.8, 58)],
         [(-195.5, 196), (-45.5, 196), (-35.3, 254), (-185.3, 254)],
         [(-156, 421), (-6, 421), (4.2, 479), (-145.8, 479)],
         [(-116.4, 646), (33.6, 646), (43.8, 704), (-106.2, 704)],
         [(-81.9, 842), (68.1, 842), (78.3, 900), (-71.7, 900)]]
MARK_H = 900
LEFT = {True: -230, False: 0}          # left edge with and without the scale
WIDTH = {True: 1343.2, False: 1113.2}


def mark(im, x, y, h, scale=True):
    """The LL mark with its top-left corner at (x, y) and its tall stem h px high.
    scale=False drops the ticks (for sizes where they would blur)."""
    d = ImageDraw.Draw(im)
    k = h / MARK_H
    P = lambda pts: [(x + (u - LEFT[scale]) * k, y + (MARK_H - v) * k) for u, v in pts]
    if scale:
        for t in TICKS:
            d.polygon(P(t), fill=TICK)
    d.polygon(P(TEAL_L), fill=TEAL)
    d.polygon(P(ORANGE_L), fill=ORANGE)


def mark_h(width, scale=True):
    """The stem height that makes the mark `width` px wide."""
    return width * MARK_H / WIDTH[scale]


def icon(out, fill=0.70, scale=True):
    """Full-bleed square icon (iOS and Android round the corners). fill is the mark's share of the width;
    the maskable icon uses less so the mark stays inside the safe zone."""
    size = out * SS
    im = Image.new('RGB', (size, size), GRAPHITE)
    w = size * fill
    h = mark_h(w, scale)
    mark(im, (size - w) / 2, (size - h) / 2, h, scale)
    return im.resize((out, out), Image.LANCZOS)


def spaced(d, xy, text, f, fill, track):
    """Text with letter-spacing (track px after each character)."""
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + track


def og():
    k = SS
    W, H = 1200 * k, 630 * k
    im = Image.new('RGB', (W, H), GRAPHITE)
    d = ImageDraw.Draw(im)
    stripe = round(H * 0.07)
    d.rectangle([0, H - stripe, W, H], fill=ORANGE)
    d.rectangle([0, H - stripe - 3 * k, W, H - stripe], fill=TEAL)
    # the mark, then the wordmark beside it with its baseline on the mark's shared axis
    x, top, h = 84 * k, 70 * k, 150 * k
    mark(im, x, top, h)
    wx = x + WIDTH[True] * h / MARK_H + 40 * k
    size, word = 92 * k, 'ACE LINEUP LAB'
    while DISPLAY(size).getlength(word) > W - wx - 70 * k:
        size -= k
    d.text((wx, top + h), word, font=DISPLAY(size), fill=INK, anchor='ls')
    body = BODY(54 * k)
    d.text((x, 300 * k), 'Weekly fantasy football projections,', font=body, fill=MUTED)
    d.text((x, 366 * k), 'start/sit calls and waiver pickups.', font=body, fill=MUTED)
    spaced(d, (x, 466 * k), 'PPR · HALF-PPR · STANDARD', LABEL(34 * k), TEAL, 4 * k)
    return im.resize((1200, 630), Image.LANCZOS)


def main():
    out = os.path.join(ROOT, 'icons')
    os.makedirs(out, exist_ok=True)
    icon(512).save(os.path.join(out, 'icon-512.png'), optimize=True)
    icon(192).save(os.path.join(out, 'icon-192.png'), optimize=True)
    icon(512, fill=0.56).save(os.path.join(out, 'maskable-512.png'), optimize=True)
    icon(180).save(os.path.join(out, 'apple-touch-icon.png'), optimize=True)
    icon(64, fill=0.80, scale=False).save(os.path.join(out, 'favicon-64.png'), optimize=True)   # ticks blur at tab size
    og().save(os.path.join(ROOT, 'og.png'), optimize=True)
    print('wrote icons/ and og.png')


if __name__ == '__main__':
    main()
