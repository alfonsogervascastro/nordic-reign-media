"""Story data for the paper-cut test: voice lines, sound effects, music."""
LINES = [("One of the stars|is a frozen toe.", None, 0.18),
         ("Thor was wading through an icy river,|with a man in a basket on his back.", None, 0.18),
         ("One toe stuck out,|and it froze.", None, 0.22),
         ("So Thor snapped it off|and threw it at the sky.", None, 0.30),
         ("It's still up there.", None, 0.2)]
MUSIC = ("../audio/nine-days-below.mp3", 0.0)

def fx(tm):
    """(time, kind, gain) from the word times, so they follow the voice."""
    w = tm["W"]; snap, throw, hit = w[3][2] + .12, w[3][6] + .05, w[3][10] + .18
    return [(0.0, "hiss", .35), (0.05, "snap", .30), (2.2, "splash", .55), (3.9, "splash", .28), (5.4, "splash", .32), (6.6, "splash", .24), (7.4, "whoosh", .4),
            (w[2][4] - .3, "hiss", .55), (w[2][6], "crack", .35), (w[3][0], "whoosh", .3), (snap, "crack", 1.0), (snap, "boom", .45), (snap + .02, "snap", .5),
            (throw - .2, "whoosh", .9), (hit, "boom", .8), (hit, "snap", .6), (hit + .1, "hiss", .3)]
