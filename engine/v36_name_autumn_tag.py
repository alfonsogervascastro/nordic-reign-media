"""YOUR NAME IN RUNES — AUTUMN (11 dic, pedido por una seguidora en un DM). The N is silent, so it gets no rune."""
import sys
from PIL import Image, ImageDraw
import nr
from nr import Card, T, B, GOLD, LIGHT, MIST, W, ease, window

DUR = 19.5
import os
NAME = "Autumn"
GLYPHS = nr.transliterate("Autum")  # silent final N: runes spell sounds

SLAB_X, SLAB_Y, SLAB_W, SLAB_H = 70, 560, W - 140, 520
STEP = 148
BOX_W, BOX_H = 104, 250
START = 0.9
EACH = 0.75

cards = [
    Card(-0.8, 3.8, 300, [T("Autumn asked for", 72), T("her name in runes", 72)]),
    Card(4.0, 19.5, 300, [[B("This is ", 58, LIGHT), T(NAME.upper(), 62, GOLD)]]),
    Card(4.5, 19.5, 400, [B("in the oldest runic alphabet", 46)]),
    Card(8.6, 12.4, 1180, [B('In Old Norse, autumn was "haust",', 46, GOLD), B('the same root as English "harvest".', 44)]),
    Card(12.6, 15.8, 1180, [B("Runes spell sounds, not letters:", 44), B("the N in Autumn is silent.", 44)]),
    Card(16.0, 19.5, 1180, [T("Comment your name.", 64)]),
    Card(16.5, 19.5, 1290, [B("The next one could be yours.", 50, GOLD)]),
    Card(17.0, 19.5, 1380, [B("Requested by @gdottequeenhall", 40, MIST)]),
    Card(17.3, 19.5, 1440, [B(nr.HANDLE, 36)]),
]

LABEL = nr.Label("YOUR NAME IN RUNES")

def frame(img, t):
    LABEL.draw(img, t, DUR)
    nr.draw_slab(img, SLAB_X, SLAB_Y, SLAB_W, SLAB_H, window(t, -1.0, 19.5, 0.6))
    n = len(GLYPHS)
    x0 = W / 2 - (n - 1) * STEP / 2
    for i, (letter, rune) in enumerate(GLYPHS):
        p = ease((t - (START + i * EACH)) / 0.75)
        cx = x0 + i * STEP
        nr.draw_rune(img, rune, cx - BOX_W / 2, SLAB_Y + 90, BOX_W, BOX_H, p, width=16)
        op = window(t, START + i * EACH + 0.5, 19.5)
        if op > 0:
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            f = nr.font("body", 46)
            bb = d.textbbox((0, 0), letter, font=f)
            d.text((cx - (bb[2] - bb[0]) / 2, SLAB_Y + 395), letter, font=f, fill=MIST + (int(255 * op),))
            img.alpha_composite(lay)
    for c in cards:
        c.draw(img, t)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        for s in [2.6, 7.0, 13.0, 18.5]:
            nr.still(f"stills/v36t_{s}.png", s, frame, seed=8)
    else:
        nr.render("out/v36_name_autumn_tag.mp4", DUR, frame, seed=8, music="../audio/before-the-end-begins.mp3", music_start=2.0)
