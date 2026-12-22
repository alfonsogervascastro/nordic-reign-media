"""The Norse Saga Ep. 15 (Baldr) in the CINE look; same voice as SHORTS["ep15"] in short.py; the mistletoe line and the closing changed on 22 Dec.
Usage: python3 cine_ep15.py <out.mp4> | python3 cine_ep15.py stills <out.jpg> [t ...]"""
import numpy as np
import cine as c
from cine import Shot, push, flutter, sea, rock, rain, specks, flash, firelight, arrows, ease, out

LINES = [
    ("The gods shot at Baldr|for fun.", "The gods shot at Bal-der for fun.", 0.30),
    ("This is episode 15.|Tomorrow, Loki pays for it.", None, 0.35),
    ("Baldr had dreamed of his own death.|So his mother, Frigg, asked the world for an oath.", "Bal-der had dreamed of his own death. So his mother, Frigg, asked the world for an oath.", 0.30),
    ("Fire, iron, stones, beasts and venom|swore not to harm him.", None, 0.40),
    ("Loki, dressed as a woman,|asked her if anything was left out.", None, 0.35),
    ("Only the mistletoe, she said.|The plant people kiss under at Christmas.", None, 0.45),
    ("Loki gave it to blind Höd|and aimed for him. Baldr fell dead.", "Loki gave it to blind Huth and aimed for him. Bal-der fell dead.", 1.00),
    ("Hermód rode nine nights to Hel|to ask for him back.", "Hair-mode rode nine nights to Hel to ask for him back.", 0.35),
    ("Hel agreed,|if everything in the world wept for him.", None, 0.50),
    ("One giantess refused, Thökk.|People say she was Loki.", "One giantess refused, Thuck. People say she was Loki.", 0.50),
    ("Who killed Baldr:|Loki or Höd?", "Who killed Bal-der: Loki or Huth?", 0.45),
    ("Tomorrow,|the gods hunt Loki down. Follow to see him caught.", None, 0.0),
]

def pictures():
    B = "smith_baldr_arrow_1902"
    return dict(sun=c.engraving(B, (30, 14, 8), (236, 184, 108), edge=34), cold=c.engraving(B, (8, 11, 20), (112, 134, 168), edge=34), cave=c.engraving(B, (6, 7, 8), (128, 116, 84), edge=34),
                frigg=c.engraving("dollman_frigg_1909", (8, 14, 30), (222, 228, 236)), fire=c.painting("doepler_ragnarok_1905"),
                iron=c.engraving("smith_third_gift_hammer_1902", (22, 8, 6), (244, 150, 66)), stone=c.engraving("rackham_mighty_swing_1901", (12, 14, 18), (176, 184, 188), edge=34),
                beast=c.border(c.painting("bauer_tyr_fenrir_1911")[:2235], 24), venom=c.painting("doepler_thor_serpent_1905"), ride=c.engraving("froelich_odin_ravens_1895", (8, 12, 26), (150, 178, 214)),
                hel=c.engraving("pogany_children_of_loki_1920", (6, 10, 12), (120, 158, 150), edge=34), sea=c.painting("rasmussen_greenland_1875"), loki=c.painting("winge_loki_sigyn_1863"))

def build():
    S, E, w, disp, caps, voice, dur = c.timeline(LINES); L = []
    def add(*a, **k): L.append(Shot(*a, **k))
    snow = lambda n=90, v=170: specks(n, 7, (190, 180, 165), v, -30, 2.0, 0.8)
    cape = flutter(520, 640, 230, 240, 8, 200, 3.4); hair = flutter(740, 430, 120, 110, 5, 90, 4)
    clouds = [flutter(1100, 1250, 1500, 700, 16, 420, 1.6)]
    # 0 hook: arrows already in the air
    x = w(0, 5); add(0, x, "sun", (740, 700, 700), (740, 680, 600), [cape, hair], [arrows([0.0, 0.45, 0.95], (610, 640)), specks()], [(0.16, 14), (0.61, 14), (1.11, 14)], out)
    add(x, S[1], "sun", (430, 1010, 640), (560, 900, 760), [cape], [specks()], curve=out)
    # 1
    x = w(1, 4); add(S[1], x, "sun", (740, 900, 1200), (740, 800, 1000), [cape, hair], [specks()])
    add(x, S[2], "loki", (1250, 1100, 700), (1290, 1080, 520), [], [flash(0), specks(40)], [(0, 24)], out)
    # 2
    x, y = w(2, 7), w(2, 12); add(S[2], x, "cold", (740, 760, 820), (740, 560, 420), [hair], [snow(60, 60)])
    add(x, y, "frigg", (1150, 700, 900), (1080, 520, 620), clouds, [snow(40, -30)])
    add(y, S[3], "frigg", (1250, 900, 700), (1500, 934, 1050), clouds, [snow(40, -30)], curve=out)
    # 3 one picture per word
    T = [w(3, 0), w(3, 1), w(3, 2), w(3, 3), w(3, 5), w(3, 6)]
    add(S[3], T[1], "fire", (1500, 500, 800), (1500, 450, 650), [flutter(1300, 300, 1100, 500, 14, 260, 6)], [specks(120)], curve=out)
    add(T[1], T[2], "iron", (830, 1500, 700), (830, 1480, 520), [], [specks(120)], [(0, 30)], out)
    add(T[2], T[3], "stone", (900, 520, 640), (930, 420, 460), [], [], [(0, 26)], out)
    add(T[3], T[4], "beast", (1300, 1650, 480), (1480, 1700, 380), [], [snow(40)], [(0, 26)], out)
    add(T[4], T[5], "venom", (1220, 330, 560), (1250, 280, 400), [push(1230, 170, 330, 260, 50, 16, lambda t: out(t / 0.2))], [], [(0, 30)], out)
    add(T[5], S[4], "sun", (740, 700, 560), (740, 760, 900), [cape, hair], [specks()], curve=out)
    # 4
    x = w(4, 5); add(S[4], x, "cave", (1080, 1500, 640), (1110, 1230, 460), [], [firelight(200, 1500), specks(30)])
    add(x, S[5], "frigg", (1080, 700, 760), (1040, 420, 440), clouds, [snow(30, -30)])
    # 5 the twig in Loki's hands
    x = w(5, 3); add(S[5], x, "cave", (1060, 1560, 640), (1060, 1500, 400), [], [firelight(540, 700)], curve=out)
    add(x, S[6], "frigg", (1040, 460, 460), (1080, 520, 620), clouds, [snow(30, -30)])
    # 6
    x, y, z = w(6, 4), w(6, 6), w(6, 10); fall = w(6, 11) - z
    add(S[6], x, "cave", (1100, 1300, 520), (1120, 1250, 460), [], [firelight(200, 1500)])
    add(x, y, "cave", (1260, 1050, 520), (1280, 1000, 440), [], [firelight(200, 1500)], [(0, 14)], out)
    add(y, z, "sun", (1280, 1060, 560), (740, 720, 620), [cape, hair], [specks()], curve=lambda k: ease(k) ** 1.6)
    add(z, S[7], "cold", (740, 640, 560), (720, 1420, 640), [hair], [arrows([0.0], (700, 640)), flash(0.16, (40, 40, 190), 0.75, 0.5, False), snow(60, 90)], [(0.16, 60), (0.5, 24)], lambda k: ease((k - 0.28) / 0.6))
    # 7
    x = w(7, 7); gallop = rock(560, 560, 480, 420, 3.2, 22, 0.62)
    add(S[7], x, "ride", (760, 576, 648), (560, 576, 600), [gallop, flutter(960, 420, 200, 200, 12, 130, 8)], [snow(200, 260), flash(0.9, peak=0.3)])
    add(x, S[8], "hel", (2000, 663, 746), (1990, 560, 600), [flutter(1950, 330, 120, 260, 5, 90, 2)], [snow(50, 40)])
    # 8
    x, y = w(8, 2), w(8, 7); add(S[8], x, "hel", (1970, 420, 460), (1960, 380, 380), [flutter(1950, 330, 120, 260, 5, 90, 2)], [snow(50, 40)])
    add(x, y, "sea", (1900, 900, 960), (1500, 900, 960), [sea(1010)], [rain(200)])
    add(y, S[9], "stone", (900, 1000, 1150), (930, 800, 900), [], [rain(260, 9, 90)])
    # 9
    x = w(9, 4); add(S[9], x, "cave", (1120, 1330, 620), (1120, 1220, 440), [], [snow(30, 30)])
    add(x, S[10], "cave", (1120, 1200, 380), (1120, 1160, 270), [], [firelight(300, 1300), flash(w(9, 8) - x, peak=0.5)], [(w(9, 8) - x, 26)], out)
    # 10
    x, y = w(10, 3), w(10, 4); add(S[10], x, "cold", (740, 700, 820), (740, 640, 640), [hair], [snow()])
    add(x, y, "cave", (1120, 1220, 440), (1120, 1200, 400), [], [firelight(200, 1500)], [(0, 24)], out)
    add(y, S[11], "sun", (1290, 1000, 420), (1290, 960, 360), [], [], [(0, 24)], out)
    # 11
    add(S[11], 999, "loki", (1290, 1080, 560), (1100, 760, 820), [], [specks(60)], curve=lambda k: ease(k * 330))
    film = c.Film("THE NORSE SAGA", "EP. 15", pictures(), L, caps, (S[1], disp[0], 5), (S[11], [("Tomorrow,", False), ("the gods hunt Loki down.", False), ("Follow to see him caught.", True)]), dur)
    fx = [(0, "arrow", .6), (.41, "arrow", .6), (.91, "arrow", .6), (w(1, 4), "thunder", .6), (w(2, 7), "whoosh", .4), (T[0], "whoosh", .6), (T[1], "clang", .5), (T[2], "boom", .8), (T[3], "boom", .6), (T[4], "hiss", .7),
          (T[5], "whoosh", .4), (S[6], "whoosh", .3), (w(6, 6), "tension", .7), (z - .04, "arrow", 1), (z + .16, "boom", 1), (S[7], "whoosh", .5), (S[7] + .9, "thunder", .5), (S[8], "deep", .8),
          (w(8, 7), "thunder", .4), (w(9, 8), "boom", .8), (w(10, 3), "boom", .6), (w(10, 4), "boom", .6), (S[11], "boom", .6)]
    env = [(0, .03), (S[7], .03), (S[7] + .2, .3), (w(7, 7), .1), (w(8, 2), .12), (w(8, 3), .4), (S[9], .3), (S[9] + .3, .04), (dur, .03)]
    return film, voice, fx, env, "inside-the-lie.mp3", 20.0

if __name__ == "__main__": c.main(build)
