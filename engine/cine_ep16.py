"""The Norse Saga Ep. 16 (Loki bound) in the CINE look; same voice as SHORTS["ep16"] in short.py; the question and the closing changed on 22 Dec.
Loki is naked in Winge's picture: every camera stays off his hips (Instagram). Usage as cine_ep15.py."""
import numpy as np, cv2
import cine as c
from cine import Shot, push, flutter, sea, rain, specks, flash, firelight, spray, drops, falling_water, glint, ease, out

LINES = [
    ("The gods tied Loki down|with his own son's guts.", None, 0.30),
    ("This is episode 16.|On Wednesday, the great winter comes.", None, 0.40),
    ("After Baldr's death, Loki hid on a mountain,|in a house with four doors.", "After Bal-der's death, Loki hid on a mountain, in a house with four doors.", 0.30),
    ("He often turned into a salmon|and hid in a waterfall.", None, 0.35),
    ("He burned the net he was making.|The gods read its pattern in the ashes.", None, 0.40),
    ("They made their own. The salmon jumped,|and Thor caught him by the tail.", None, 0.45),
    ("They turned one of his sons into a wolf.|It tore the other apart.", None, 0.50),
    ("With the entrails they bound Loki|over three stones. They became iron.", None, 0.45),
    ("Skadi hung a snake above him.|Its venom drips on his face.", "Skah-dee hung a snake above him. Its venom drips on his face.", 0.50),
    ("His wife Sigyn catches it in a bowl.|When she empties it, he shakes, and so does the earth.", None, 0.60),
    ("He lies there until Ragnarök.|Who would hold the bowl for you?", "He lies there until Ragnarok. Who would hold the bowl for you?", 0.45),
    ("On Wednesday,|the last winter. Follow to see the world end.", None, 0.0),
]

def net(rope, ground, glow):
    """A fishing net lying flat: as embers in the ashes, or as wet rope. Colours in RGB."""
    r = np.random.default_rng(8); h, w = 2400, 1600
    n = cv2.resize(r.random((h // 6, w // 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * .6 + r.random((h, w)).astype(np.float32) * .4
    im = np.array(ground[::-1], np.float32) * (0.55 + 0.9 * n[..., None])
    m = np.zeros((h, w), np.uint8); st = 170
    def P(i, j): return (int(i * st + (j % 2) * st / 2 + 16 * np.sin(i * 2.1 + j)), int(j * st * 0.62 + 16 * np.cos(i + j * 1.7)))
    for j in range(-1, 25):
        for i in range(-1, 11):
            for ni in ((i, j + 1), (i + (1 if j % 2 else -1), j + 1)): cv2.line(m, P(i, j), P(*ni), 255, 9, cv2.LINE_AA)
            cv2.circle(m, P(i, j), 13, 255, -1, cv2.LINE_AA)
    k = (m / 255.0)[..., None].astype(np.float32) * (0.55 + 0.75 * n[..., None]); halo = cv2.GaussianBlur(m, (0, 0), 26)[..., None] / 255.0
    im = im * (1 - np.clip(k, 0, 1)) + np.array(rope[::-1], np.float32) * k + halo * np.array(glow[::-1], np.float32)
    return np.clip(im, 0, 255).astype(np.uint8)

def pictures():
    y = np.linspace(0, 1, 2400, dtype=np.float32)[:, None, None]; X = np.arange(1350, dtype=np.float32)[None, :, None]; Y = y * 2400
    ray = np.clip(np.sin((X + Y * .25) / 80) + np.sin((X + Y * .25) / 47 + 1), 0, 2) * (1 - y) ** 1.5
    water = np.clip(np.array([92, 78, 30], np.float32) * (1 - y * .8) + ray * np.array([34, 32, 16], np.float32), 0, 255).astype(np.uint8)
    lo = cv2.cvtColor(c.load("winge_loki_sigyn_1863"), cv2.COLOR_BGR2GRAY); x = (np.arange(256, dtype=np.float32) / 255)[:, None]
    lut = np.clip(np.array([20, 10, 6]) * (1 - x) + np.array([176, 212, 240]) * x ** 1.15 * 1.08, 0, 255).astype(np.uint8)
    return dict(loki=cv2.LUT(cv2.cvtColor(lo, cv2.COLOR_GRAY2BGR), lut[None]), rag=c.painting("doepler_ragnarok_1905"), wolf=c.border(c.painting("bauer_tyr_fenrir_1911")[:2235], 24),
                mount=c.engraving("rackham_mighty_swing_1901", (10, 16, 30), (182, 204, 230), edge=34), rocks=c.engraving("rackham_mighty_swing_1901", (6, 14, 18), (70, 116, 128), edge=34),
                bal=c.engraving("smith_baldr_arrow_1902", (8, 11, 20), (112, 134, 168), edge=34), water=water, sea=c.painting("rasmussen_greenland_1875"), thor=c.painting("winge_thor_giants_1872"),
                ash=net((255, 150, 50), (44, 40, 40), (120, 34, 6)), rope=net((176, 164, 132), (14, 26, 34), (4, 10, 14)),
                jaws=c.engraving("pogany_children_of_loki_1920", (18, 5, 5), (206, 92, 70), edge=34))

def build():
    S, E, w, disp, caps, voice, dur = c.timeline(LINES); L = []
    def add(*a, **k): L.append(Shot(*a, **k))
    snow = lambda n=160, v=260: specks(n, 7, (215, 208, 196), v, -70, 2.6, 0.9)
    hair = flutter(1480, 1030, 150, 190, 5, 80, 2.5); snake = flutter(1330, 190, 300, 240, 8, 170, 2.2); veil = flutter(420, 900, 200, 420, 7, 240, 1.8)
    breath = push(1180, 1180, 260, 200, 0, -10, lambda t: np.sin(t * 2.2)); fire = flutter(1300, 300, 1200, 550, 14, 260, 6)
    # 0
    x = w(0, 5); add(0, x, "loki", (1290, 1130, 640), (1310, 1090, 500), [hair, breath], [specks(50)], [(0, 24)], out)
    add(x, S[1], "loki", (560, 1690, 440), (500, 1720, 380), [], [specks(50)], [(0, 20)], out)
    # 1
    x = w(1, 4); add(S[1], x, "loki", (700, 560, 640), (900, 420, 560), [veil, snake], [specks(40)])
    add(x, S[2], "mount", (900, 1000, 1100), (930, 620, 800), [], [snow(260, 420), snow(120, 700)], curve=out)
    # 2
    x, y = w(2, 3), w(2, 8); add(S[2], x, "bal", (740, 700, 700), (740, 860, 640), [], [snow(40, 60)])
    add(x, y, "mount", (700, 1500, 800), (940, 560, 760), [], [snow(60)], curve=ease)
    add(y, S[3], "wolf", (1440, 1880, 560), (1462, 2000, 330), [], [snow(60, 120)], curve=out)
    # 3
    x = w(3, 6); add(S[3], x, "water", (675, 1000, 1000), (675, 1150, 900), [sea(-300, 12)], [specks(110, col=(210, 200, 150), vy=-240, vx=30), glint(w(3, 5) - S[3] - .1, (-100, 1000), (1180, 760), .6)])
    add(x, S[4], "rocks", (1250, 1500, 640), (1250, 1620, 560), [], [falling_water(), specks(120, col=(210, 205, 190), vy=-120)], [(0, 14)])
    # 4
    x = w(4, 7); add(S[4], x, "rag", (1500, 560, 900), (1560, 460, 700), [fire], [specks(170, vy=-240)])
    add(x, S[5], "ash", (800, 1000, 760), (820, 1200, 1150), [], [specks(80, vy=-60), firelight(540, 960, 800)], curve=out)
    # 5
    x, y = w(5, 4), w(5, 8); add(S[5], x, "rope", (800, 1300, 1000), (780, 1200, 800), [flutter(800, 1200, 1500, 1500, 16, 520, 2.5)], [specks(50, col=(190, 180, 130), vy=-100)])
    j = w(5, 6) - x; add(x, y, "sea", (1900, 1000, 760), (1960, 960, 620), [sea(900, 12)], [rain(80), glint(j, (150, 1150), (960, 1000), .55), spray(1800, 1130, -1.3, j - .05, 120, col=(235, 230, 215), spread=.5)], [(j, 18)], out)
    add(y, S[6], "thor", (640, 520, 760), (640, 420, 460), [], [specks(), flash(w(5, 9) - y, peak=.6)], [(w(5, 9) - y, 40)], out)
    # 6
    x, y = w(6, 8), w(6, 10); add(S[6], w(6, 7), "wolf", (700, 1650, 1000), (1250, 1640, 760), [], [snow(60, 90)])
    add(w(6, 7), y, "wolf", (1480, 1620, 520), (1540, 1610, 380), [], [snow(60, 90)], [(0, 20)], out)
    add(y, S[7], "jaws", (420, 480, 620), (360, 400, 380), [], [flash(0, (20, 20, 170), .8, .5, False)], [(0, 60), (.25, 30)], out)
    # 7
    x, y = w(7, 4), w(7, 9); add(S[7], x, "loki", (330, 1800, 340), (560, 1660, 380), [], [specks(40)])
    add(x, y, "loki", (1210, 640, 420), (1290, 1010, 600), [hair, breath], [specks(40)])
    add(y, S[8], "loki", (1480, 1640, 420), (1500, 1660, 300), [], [flash(w(7, 11) - y, peak=.6), specks(40)], [(w(7, 11) - y, 36)], out)
    # 8
    x = w(8, 6); add(S[8], x, "loki", (1100, 460, 560), (1290, 260, 480), [snake], [specks(30)])
    add(x, S[9], "loki", (1270, 460, 500), (1270, 1000, 500), [snake, hair, breath], [drops(1270, 150, 1010, [0.15, 1.0, 1.7, 2.4])], [(1.0, 8), (1.7, 10)], lambda k: ease(k * 1.5))
    # 9
    x, y, z, q = w(9, 3), w(9, 8), w(9, 12), w(9, 14); add(S[9], x, "loki", (760, 600, 700), (780, 470, 460), [veil], [specks(30)])
    add(x, y, "loki", (1130, 420, 480), (1180, 360, 400), [snake], [drops(1262, 120, 270, [.1, .7, 1.3, 1.9])])
    add(y, z, "loki", (1150, 330, 420), (900, 420, 560), [snake, veil], [], curve=ease)
    add(z, q, "loki", (1310, 1090, 520), (1310, 1070, 460), [hair], [flash(0, (120, 200, 140), .4, .3)], [(i * .18, 46) for i in range(9)], out)
    add(q, S[10], "mount", (940, 760, 900), (940, 700, 800), [], [specks(90, col=(150, 160, 170), vy=420)], [(i * .16, 60) for i in range(16)])
    # 10
    x = w(10, 5); add(S[10], x, "rag", (1300, 700, 620), (1180, 947, 1060), [fire], [specks(170, vy=-240)], curve=out)
    add(x, S[11], "loki", (900, 520, 620), (780, 470, 460), [veil, snake], [specks(40)])
    # 11
    add(S[11], 999, "mount", (930, 560, 760), (900, 800, 1000), [], [snow(260, 420), snow(120, 700)], curve=lambda k: ease(k * 330))
    film = c.Film("THE NORSE SAGA", "EP. 16", pictures(), L, caps, (S[1], disp[0], 5), (S[11], [("On Wednesday,", False), ("the last winter.", False), ("Follow to see", True), ("the world end.", True)]), dur)
    fx = [(0, "boom", .8), (w(0, 5), "clang", .5), (w(1, 4), "whoosh", .7), (w(2, 3), "whoosh", .4), (S[3], "deep", .7), (w(3, 6), "splash", .8), (S[4], "whoosh", .6), (w(4, 7), "boom", .5), (S[5], "splash", .4),
          (w(5, 6) - .05, "splash", .9), (w(5, 9), "boom", .9), (w(5, 9), "thunder", .6), (w(6, 7), "boom", .6), (w(6, 10), "crack", .9), (w(6, 10), "boom", 1), (S[7], "clang", .3), (w(7, 11), "clang", .8), (w(7, 11), "boom", .7), (S[8], "hiss", .6)]
    a = w(8, 6); fx += [(a + t, "drip", .5) for t in (.75, 1.6, 2.3)] + [(w(9, 3) + t, "drip", .4) for t in (.35, .95, 1.55)]
    fx += [(w(9, 12), "boom", .9), (w(9, 14), "rumble", 1), (S[10], "thunder", .7), (w(10, 5), "boom", .5), (S[11], "whoosh", .5)]
    env = [(0, .03), (w(1, 4), .04), (w(1, 5), .35), (S[2], .25), (S[3] - .2, .1), (S[3] + .2, .05), (w(3, 6), .5), (S[4], .4), (S[4] + .3, .05), (w(5, 4), .3), (w(5, 8), .1), (S[6], .03), (S[11], .05), (S[11] + .3, .35), (dur, .3)]
    return film, voice, fx, env, "chains-beneath-the-mountain_inst.mp3", 0.0

if __name__ == "__main__": c.main(build)
