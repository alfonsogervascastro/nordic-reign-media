"""SHORT: the second daily video for TikTok + YouTube Shorts (rebuilt 27 Nov 2026).

The first version cut 13-20 s out of the saga episodes (teaser.py). Alfonso rejected it: the image did not show what the
voice was saying (the eagle over the roots), and there was text on screen that the voice never finished reading.
So each short is now written and built on its own, with three rules:
  1. Every word on screen is spoken, and every spoken sentence is on screen (word-by-word captions).
  2. Every line has its own image, chosen to show what that line says.
  3. It ends on complete sentences, then "Full episode on the profile." (spoken too).
Credits (art, source) go in the post text, not on screen.

Scenes: (display, say, image, box, mode)
  display  text on screen; "|" splits it, the part after "|" is gold
  say      what the narrator says (phonetic spelling of Old Norse names), or None = display
  image    file name in images/ (no extension)
  box      x0, y0, x1, y1 in the pixels of images/<image>.jpg
  mode     "full" = fills the screen (box widened to 9:16); "fit" = the box framed over a blurred copy of itself
The first scene is the hook: full screen, big type, already moving on frame 0, and spoken.

Usage: python3 short.py <name> <out.mp4> [stills]
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import nr, narrate, hook
from nr import Card, T, B, GOLD, LIGHT, W, H, FPS, ease, window

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "images")
XF = 0.35                      # crossfade between shots
FW, FH, FCY = 1000, 1160, 1190  # framed image box
TEXT_Y = 300
END = ("Full episode on the profile.", None)

SHORTS = {
    # ---- week 9-15 Dec (produced 8 Dec) ----
    # 10 Dec main — WORDS FROM THE NORTH
    "thursday": dict(series="WORDS FROM THE NORTH", label="THURSDAY", seed=110, bpm=66, music=("../audio/thunder-of-the-gods.mp3", 0.0),
        end_text=("Which weekday name", "surprised you most?"), scenes=[
        ("Thursday is|Thor's day.", None, "winge_thor_giants_1872_tall", (350, 262, 1050, 1506), "full"),
        ("In Old English it was Þunresdæg:|Thunor's day.", "In Old English it was Thoonres-dag: Thunor's day.", "winge_thor_giants_1872", (250, 0, 1100, 950), "fit"),
        ("In Old Norse, Þórsdagr.|Thunor and Thor are the same thunder god.", "In Old Norse, Thors-dahgur. Thunor and Thor are the same thunder god.", "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
        ("The Romans named the day|after Jupiter: dies Iovis.", "The Romans named the day after Jupiter: dee-ays Yo-vis.", "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("Germanic speakers swapped in|their own thunder god.", None, "winge_thor_giants_1872", (100, 300, 1200, 1500), "fit"),
        ("The swap survives: German Donnerstag,|Danish torsdag, English Thursday.", "The swap survives: German Donnerstag, Danish torsdag, English Thursday.", "winge_thor_giants_1872", (250, 0, 1100, 950), "fit"),
    ], end=("winge_thor_giants_1872", (0, 0, 1280, 1851))),
    # 11 Dec main — REAL VIKINGS (Grænlendinga saga; Kuitems et al., Nature 2021)
    "leif": dict(series="REAL VIKINGS", label="LEIF ERIKSSON", seed=111, bpm=62, music=("../audio/hall-of-illusions_inst.mp3", 0.0),
        end_text=("Would you have sailed", "with Leif?"), scenes=[
        ("Vikings cut wood in America|in the year 1021.", None, "krohg_leiv_1893_tall", (2450, 660, 3550, 2616), "full"),
        ("The Greenland saga says Leif Eriksson|sailed west around the year 1000.", None, "krohg_leiv_1893", (2200, 0, 3840, 2552), "fit"),
        ("He called the new land|Vinland.", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit"),
        ("For centuries,|it was only a story.", None, "krohg_leiv_1893", (0, 700, 1900, 2552), "fit"),
        ("In 1960, Norse buildings were found|at L'Anse aux Meadows, Newfoundland.", "In nineteen sixty, Norse buildings were found at Lance-oh-Meadows, Newfoundland.", "krohg_leiv_1893", (0, 0, 2300, 1500), "fit"),
        ("Their wood was cut with metal tools.|Tree rings date the cutting to 1021.", "Their wood was cut with metal tools. Tree rings date the cutting to ten twenty-one.", "krohg_leiv_1893", (800, 900, 2700, 2552), "fit"),
    ], end=("krohg_leiv_1893", (0, 0, 3840, 2552))),
    # 12 Dec main — Ep. 11 (Gylfaginning 34)
    "ep11": dict(label="EP. 11", seed=112, bpm=60, music=("../audio/born-in-the-dark_inst.mp3", 30.0),
        end_text=("Was it fair", "to bind the wolf?"), scenes=[
        ("The gods put a sword|in the wolf's mouth.", None, "bauer_tyr_fenrir_1911", (1150, 850, 1950, 2150), "full"),
        ("Fenrir grew every day,|and the gods feared him.", None, "pogany_children_of_loki_1920", (150, 200, 1100, 800), "fit"),
        ("They made a chain called Leyding.|He broke it.", "They made a chain called Lay-thing. He broke it.", "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("A second chain, twice as strong:|Dromi. He broke that too.", "A second chain, twice as strong: Dro-mee. He broke that too.", "bauer_tyr_fenrir_1911", (300, 1300, 1300, 2000), "fit"),
        ("Then the dwarves made Gleipnir,|soft as a silk ribbon.", "Then the dwarves made Gleipneer, soft as a silk ribbon.", "bauer_tyr_fenrir_1911", (50, 1650, 1000, 2150), "fit"),
        ("Týr put his hand in the wolf's mouth|as a pledge. He lost it.", "Teer put his hand in the wolf's mouth as a pledge. He lost it.", "bauer_tyr_fenrir_1911", (1250, 1350, 1800, 1850), "fit"),
        ("They tied Fenrir to a rock|and wedged a sword between his jaws.", None, "bauer_tyr_fenrir_1911", (0, 1100, 2058, 2250), "fit"),
        ("His drool became a river, Ván.|He waits there for Ragnarök.", "His drool became a river, Vahn. He waits there for Ragnarok.", "pogany_children_of_loki_1920", (150, 200, 1100, 800), "fit"),
    ], end=("bauer_tyr_fenrir_1911", (0, 1100, 2058, 2250))),
    # 13 Dec main — HÁVAMÁL 44 (trans. Bellows 1923)
    "havamal44": dict(series="HÁVAMÁL", label="44", seed=113, bpm=58, music=("../audio/odins-sacrifice.mp3", 10.0),
        end_text=("Who is that friend", "for you?"), scenes=[
        ("Odin's rule|for keeping a friend.", None, "rosen_odin_wanderer_1886", (250, 450, 1350, 1500), "full"),
        ("If a friend thou hast|whom fully thou trustest,", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("and good from him|wouldst get,", None, "froelich_odin_ravens_1895", (0, 0, 1328, 1152), "fit"),
        ("thy thoughts with his mingle,|and gifts shalt make,", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("and fare to find him|oft.", None, "bagge_yggdrasil_1847", (100, 0, 2050, 2400), "fit"),
        ("Share what you think, give gifts,|and visit often.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # 14 Dec main — RUNE 6/24 Kaunan (rune poems, trans. Dickins 1915)
    "kaunan": dict(series="RUNE  6 / 24", label="KAUNAN", seed=114, bpm=60, music=("../audio/forge-of-svartalfheim.mp3", 0.0),
        end_text=("Ulcer or torch:", "which would you wear?"), scenes=[
        ("This rune means|a torch. Or an ulcer.", None, "pogany_children_of_loki_1920", (1750, 0, 2400, 1326), "full", "runes"),
        ("Rune 6 of 24: Kaunan,|the sound K.", "Rune six of twenty-four: Kow-nan, the sound K.", "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit", "runes"),
        ("Norwegian poem: Ulcer is fatal to children.|Death makes a corpse pale.", None, "pogany_children_of_loki_1920", (1750, 0, 2400, 1326), "fit"),
        ("Icelandic poem: disease fatal to children,|and abode of mortification.", None, "pogany_children_of_loki_1920", (1850, 0, 2350, 600), "fit"),
        ("Old English poem: the torch,|known to every living man by its bright flame.", None, "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("It always burns|where princes sit within.", None, "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # 15 Dec main — SHOW vs SAGAS 2 (Gylfaginning 20, 35, 49)
    "freya": dict(series="SHOW vs SAGAS", label="GOD OF WAR", seed=115, bpm=64, music=("../audio/the-bride-in-thunder.mp3", 40.0),
        end_text=("Show or saga:", "which Freya wins?"), scenes=[
        ("God of War married Freya|to Odin.", None, "blommer_freja_1852_tall", (640, 430, 1050, 1159), "full"),
        ("In the game she is Odin's former wife|and Baldur's mother.", None, "blommer_freja_1852", (600, 0, 1450, 1000), "fit"),
        ("In the sources, Odin's wife is Frigg,|and Baldr is her son.", None, "dollman_frigg_1909", (700, 0, 1500, 1000), "fit"),
        ("Freyja is a goddess of the Vanir.|Her husband is called Óðr.", "Freya is a goddess of the Vanir. Her husband is called Oh-thur.", "blommer_freja_1852", (0, 0, 1920, 1287), "fit"),
        ("Óðr went away on long journeys.|Freyja weeps tears of red gold for him.", "Oh-thur went away on long journeys. Freya weeps tears of red gold for him.", "blommer_freja_1852", (700, 50, 1350, 800), "fit"),
        ("Some scholars think Frigg and Freyja|were once the same goddess.", "Some scholars think Frigg and Freya were once the same goddess.", "dollman_frigg_1909", (0, 0, 2751, 1868), "fit"),
    ], end=("blommer_freja_1852", (0, 0, 1920, 1287))),
    # ---- 21:00 shorts ----
    "bride": dict(series="NORSE MYTHS", label="THOR", seed=121, bpm=62, music=("../audio/the-bride-in-thunder.mp3", 0.0),
        end_text=("Who had the worst day:", "Thor, Loki or Thrym?"), scenes=[
        ("Thor once dressed up|as a bride.", None, "smith_thor_bride_1902", (350, 0, 1050, 1244), "full"),
        ("The giant Thrym stole his hammer|and asked for Freyja as his wife.", "The giant Thrim stole his hammer and asked for Freya as his wife.", "smith_thor_bride_1902", (200, 300, 1100, 1500), "fit"),
        ("Freyja refused.|So Thor put on the veil.", "Freya refused. So Thor put on the veil.", "smith_thor_bride_1902", (450, 250, 950, 900), "fit"),
        ("At the feast, the bride ate an ox|and eight salmon.", None, "smith_thor_bride_1902", (100, 200, 1200, 2000), "fit"),
        ("Then they laid the hammer|in the bride's lap.", None, "smith_thor_bride_1902", (350, 800, 1000, 1700), "fit"),
        ("Thor took it back,|and killed the giant.", None, "smith_thor_bride_1902", (0, 0, 1280, 2084), "fit"),
    ], end=("smith_thor_bride_1902", (0, 0, 1280, 2084))),
    "elli": dict(series="NORSE MYTHS", label="THOR", seed=122, bpm=60, music=("../audio/thunder-of-the-gods_inst.mp3", 20.0),
        end_text=("Who could beat", "old age?"), scenes=[
        ("Thor lost a wrestling match|to an old woman.", None, "froelich_thor_elli_tall", (845, 200, 1495, 1356), "full"),
        ("In the hall of Utgarda-Loki,|the giants set him a test.", "In the hall of Oot-garda Loki, the giants set him a test.", "froelich_thor_elli", (0, 0, 2400, 1048), "fit"),
        ("His opponent: Elli,|the king's old nurse.", None, "froelich_thor_elli", (700, 0, 1700, 1048), "fit"),
        ("The harder Thor pulled,|the firmer she stood.", None, "froelich_thor_elli", (500, 0, 1900, 1048), "fit"),
        ("She brought him down|to one knee.", None, "froelich_thor_elli", (800, 300, 1600, 1048), "fit"),
        ("Later the king told him the truth:|Elli was old age.", None, "froelich_thor_elli", (0, 0, 2400, 1048), "fit"),
    ], end=("froelich_thor_elli", (0, 0, 2400, 1048))),
    "glove": dict(series="NORSE MYTHS", label="THOR", seed=123, bpm=60, music=("../audio/chains-beneath-the-mountain_inst.mp3", 0.0),
        end_text=("Would you have slept", "in that hall?"), scenes=[
        ("Thor spent a night|inside a giant's glove.", None, "smith_skrymir_1902", (250, 830, 950, 2075), "full"),
        ("On the road to Utgard, Thor and his friends|slept in a strange empty hall.", "On the road to Oot-gard, Thor and his friends slept in a strange empty hall.", "smith_skrymir_1902", (100, 800, 1200, 2080), "fit"),
        ("In the night,|the ground shook.", None, "smith_skrymir_1902", (200, 0, 1100, 700), "fit"),
        ("At dawn they saw a giant,|Skrymir, snoring nearby.", "At dawn they saw a giant, Skreemir, snoring nearby.", "smith_skrymir_1902", (200, 0, 1100, 700), "fit"),
        ("The hall was his glove.|They had slept in the thumb.", None, "smith_skrymir_1902", (0, 0, 1280, 2080), "fit"),
    ], end=("smith_skrymir_1902", (0, 0, 1280, 2080))),
    "horn": dict(series="NORSE MYTHS", label="THOR", seed=124, bpm=60, music=("../audio/chains-beneath-the-mountain.mp3", 20.0),
        end_text=("Who would you trust:", "Thor or the giant king?"), scenes=[
        ("Thor tried to drink the sea.|He nearly managed it.", None, "smith_skrymir_1902_tall", (300, 290, 1000, 1534), "full"),
        ("In Utgard, the giant king handed Thor|a long drinking horn.", "In Oot-gard, the giant king handed Thor a long drinking horn.", "smith_skrymir_1902", (200, 0, 1100, 700), "fit"),
        ("Three huge gulps.|The horn was barely lower.", None, "smith_skrymir_1902", (100, 800, 1200, 2080), "fit"),
        ("Later the king confessed:|the horn's end lay in the sea.", None, "doepler_thor_serpent_1905", (0, 0, 2400, 1272), "fit"),
        ("Thor had drunk so much|that the sea began to ebb.", None, "smith_skrymir_1902", (0, 0, 1280, 2080), "fit"),
    ], end=("smith_skrymir_1902", (0, 0, 1280, 2080))),
    "fly": dict(series="NORSE MYTHS", label="LOKI", seed=125, bpm=62, music=("../audio/forge-of-svartalfheim_inst.mp3", 0.0),
        end_text=("Who won the bet:", "Loki or the dwarves?"), scenes=[
        ("Thor's hammer has a short handle.|Blame Loki.", None, "rackham_buzzing_fly_1901", (300, 1100, 1300, 2202), "full"),
        ("Loki bet his head that a dwarf smith|could not beat the gods' best treasures.", None, "smith_third_gift_hammer_1902", (0, 0, 1462, 2400), "fit"),
        ("While they forged, he turned into a fly|and bit the dwarf at the bellows.", None, "rackham_buzzing_fly_1901", (0, 0, 1600, 2202), "fit"),
        ("Bitten on the eyelid, he could not see.|The bellows stopped for a moment.", None, "rackham_buzzing_fly_1901", (300, 1100, 1300, 2202), "fit"),
        ("So the hammer came out|with a short handle.", None, "smith_third_gift_hammer_1902", (300, 1400, 1200, 2300), "fit"),
        ("Loki still lost the bet.|The dwarf sewed his lips shut.", None, "smith_third_gift_hammer_1902", (0, 0, 1462, 2400), "fit"),
    ], end=("smith_third_gift_hammer_1902", (0, 0, 1462, 2400))),
    "fishing": dict(series="NORSE MYTHS", label="THOR", seed=126, bpm=60, music=("../audio/born-in-the-dark.mp3", 0.0),
        end_text=("Should the giant", "have cut the line?"), scenes=[
        ("Thor went fishing|for the World Serpent.", None, "doepler_thor_serpent_1905_tall", (1500, 220, 2400, 1820), "full"),
        ("He rowed out to sea with the giant Hymir|and used an ox head as bait.", "He rowed out to sea with the giant Hee-mir and used an ox head as bait.", "doepler_thor_serpent_1905", (1100, 0, 2400, 1272), "fit"),
        ("The serpent bit.|Thor pulled so hard his feet broke through the boat.", None, "doepler_thor_serpent_1905", (0, 0, 2400, 1272), "fit"),
        ("Serpent and god|stared at each other.", None, "doepler_thor_serpent_1905", (500, 0, 2100, 1272), "fit"),
        ("Then the terrified giant|cut the line.", None, "doepler_thor_serpent_1905", (1100, 0, 2400, 1272), "fit"),
    ], end=("doepler_thor_serpent_1905", (0, 0, 2400, 1272))),
    "goats": dict(series="NORSE MYTHS", label="THOR", seed=127, bpm=62, music=("../audio/thunder-of-the-gods.mp3", 30.0),
        end_text=("Would you have", "eaten the goats?"), scenes=[
        ("Thor ate his goats|and brought them back to life.", None, "winge_thor_giants_1872_tall", (0, 1450, 900, 2451), "full"),
        ("Two goats pulled his chariot.|One night, he cooked them for dinner.", None, "winge_thor_giants_1872", (0, 1100, 1280, 1851), "fit"),
        ("He told everyone to throw the bones|onto the goatskins.", None, "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
        ("At dawn he raised his hammer,|and the goats stood up.", None, "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("But one was lame. A boy had split|a thigh bone for the marrow.", None, "winge_thor_giants_1872", (0, 1100, 1280, 1851), "fit"),
    ], end=("winge_thor_giants_1872", (0, 0, 1280, 1851))),
    # 9 Dec — The Norse Saga Ep. 10 (Gylfaginning 34, trans. Brodeur 1916). Opening B (Hugin): the serpent on frame 0.
    "ep10": dict(label="EP. 10", seed=101, bpm=60, music=("../audio/born-in-the-dark_inst.mp3", 0.0),
        end_text=("Wolf, serpent or Hel:", "which one would you fear?"), scenes=[
        ("Odin threw Loki's son|into the sea.", None, "doepler_thor_serpent_1905_tall", (550, 200, 1650, 1972), "full"),
        ("Loki had three children|with the giantess Angrboda:", "Loki had three children with the giantess Angr-botha:", "pogany_children_of_loki_1920", (0, 0, 2400, 1326), "fit"),
        ("a wolf, a serpent,|and a daughter called Hel.", None, "pogany_children_of_loki_1920", (150, 0, 1250, 900), "fit"),
        ("A prophecy warned the gods:|these three would bring disaster.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("Odin threw the serpent into the deep sea.|It grew until it circled all the land,", None, "doepler_thor_serpent_1905", (0, 0, 1500, 1272), "fit"),
        ("biting its own tail.", None, "pogany_children_of_loki_1920", (100, 700, 1500, 1326), "fit"),
        ("Hel he cast into Niflheim,|to rule those who die of sickness or old age.", "Hel he cast into Nifl-hame, to rule those who die of sickness or old age.", "pogany_children_of_loki_1920", (1750, 0, 2400, 1326), "fit"),
        ("She is half blue-black,|half the colour of flesh.", None, "pogany_children_of_loki_1920", (1850, 0, 2350, 600), "fit"),
        ("The wolf, Fenrir, stayed with the gods.|Only Týr dared to feed him.", "The wolf, Fenrir, stayed with the gods. Only Teer dared to feed him.", "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
    ], end=("pogany_children_of_loki_1920", (0, 0, 2400, 1326))),
    # 8 Dec — SHOW vs SAGAS 1 (Saxo, Gesta Danorum 9, trans. Elton 1894)
    "lagertha": dict(series="SHOW vs SAGAS", label="VIKINGS", seed=81, bpm=64, music=("../audio/the-bride-in-thunder_inst.mp3", 0.0),
        end_text=("Show or saga:", "which Lagertha wins?"), scenes=[
        ("Vikings got Lagertha|from one book.", None, "arbo_valkyrie_1869", (650, 250, 1350, 1000), "full"),
        ("In the show: Ragnar's first wife,|a shieldmaiden.", None, "arbo_valkyrie_1869", (300, 100, 1600, 1500), "fit"),
        ("Saxo's History of the Danes,|around 1200.", "Saxo's History of the Danes, around twelve hundred.", "arbo_hervor_1880", (0, 200, 1000, 1050), "fit"),
        ("He calls her Ladgerda. She fought in front,|her hair loose over her shoulders.", None, "arbo_valkyrie_1869", (620, 260, 1380, 1050), "fit"),
        ("Ragnar left her|for another woman.", None, "arbo_hervor_1880", (0, 0, 2400, 1511), "fit"),
        ("She still came to save him,|with 120 ships.", "She still came to save him, with a hundred and twenty ships.", "arbo_hervor_1880", (1600, 100, 2300, 1150), "fit"),
        ("Back home, she killed her husband|with a spearhead hidden in her gown.", None, "arbo_valkyrie_1869", (350, 20, 1050, 700), "fit"),
    ], end=("arbo_valkyrie_1869", (0, 0, 1704, 2088))),
    # 30 Nov — Ep. 3 (Gylfaginning 16)
    "squirrel": dict(label="EP. 3", seed=23, bpm=60, music=None, scenes=[
        ("A squirrel carries insults|up the world tree.", None, "bagge_yggdrasil_1847", (850, 1300, 1250, 2050), "full"),
        ("At the top of Yggdrasil|sits an eagle.", "At the top of Igdrasil sits an eagle.", "bagge_yggdrasil_1847", (550, 0, 1550, 600), "fit"),
        ("At the roots,|a dragon gnaws.", None, "bagge_yggdrasil_1847", (650, 1880, 1500, 2350), "fit"),
        ("Between them runs a squirrel,|Ratatoskr,", "Between them runs a squirrel, Rata-tosker,", "bagge_yggdrasil_1847", (850, 1250, 1250, 2000), "full"),
        ("carrying their insults|up and down the trunk.", None, "bagge_yggdrasil_1847", (100, 0, 2050, 2400), "fit"),
    ], end=("bagge_yggdrasil_1847", (100, 0, 2050, 2400))),
    # 1 Dec — Ep. 7 (Gylfaginning 15; Völuspá 28)
    "eye": dict(label="EP. 7", seed=73, bpm=60, music=("../audio/odins-sacrifice.mp3", 0.0), scenes=[
        ("Odin gave an eye|for one drink.", None, "engels_odin_mimir_well_1903", (350, 1000, 950, 1750), "full"),
        ("Under one root of the world tree|lies Mímir's well.", "Under one root of the world tree lies Meemir's well.", "bagge_yggdrasil_1847", (650, 1880, 1500, 2350), "fit"),
        ("Wisdom itself|is hidden in its water.", None, "engels_odin_mimir_well_1903", (30, 1180, 760, 1620), "fit"),
        ("Its keeper, Mímir,|asked a price.", "Its keeper, Meemir, asked a price.", "engels_odin_mimir_well_1903", (150, 0, 700, 600), "fit"),
        ("Odin paid with his eye,|and drank.", None, "engels_odin_mimir_well_1903", (250, 1000, 1100, 1750), "fit"),
        ("The eye is still down there,|in the well.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
    ], end=("engels_odin_mimir_well_1903", (250, 1000, 1100, 1750))),
    # 2 Dec — Ep. 6 (Hávamál 138-139)
    "hanged": dict(label="EP. 6", seed=61, bpm=60, music=("../audio/nine-days-below.mp3", 2.0), scenes=[
        ("Odin hanged himself.|On purpose.", None, "rosen_odin_wanderer_1886", (250, 450, 1350, 1500), "full"),
        ("Nine nights|on a windy tree,", None, "bagge_yggdrasil_1847", (550, 0, 1550, 600), "fit"),
        ("wounded with a spear,|given to Odin, himself to himself.", None, "rosen_odin_wanderer_1886", (0, 0, 1100, 1500), "fit"),
        ("No bread.|No drink.", None, "bagge_yggdrasil_1847", (850, 1300, 1250, 2000), "full"),
        ("He looked down,|and took up the runes, screaming.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit", "runes"),
        ("Then he fell.", None, "bagge_yggdrasil_1847", (100, 0, 2050, 2400), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # 3 Dec — Ep. 7 (Gylfaginning 38; Grímnismál 20)
    "ravens": dict(label="EP. 7", seed=74, bpm=60, music=("../audio/odins-sacrifice.mp3", 40.0), scenes=[
        ("Odin's two spies|are ravens.", None, "froelich_odin_ravens_1895", (60, 0, 560, 890), "full"),
        ("Two ravens sit|on his shoulders.", None, "froelich_odin_ravens_1895", (420, 60, 1150, 620), "fit"),
        ("Huginn, “Thought”,|and Muninn, “Memory”.", "Hugin, thought. And Munin, memory.", "froelich_odin_ravens_1895", (100, 90, 700, 420), "fit"),
        ("At dawn he sends them|over the whole world.", None, "froelich_odin_ravens_1895", (0, 0, 1328, 1152), "fit"),
        ("By breakfast they are back,|telling him all they saw and heard.", None, "froelich_odin_ravens_1895", (300, 40, 1150, 700), "fit"),
        ("Odin fears for Thought,|but he fears more for Memory.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
    ], end=("froelich_odin_ravens_1895", (0, 0, 1328, 1152))),
    # 4 Dec — Prologue (Gylfaginning 34)
    "gleipnir": dict(label="PROLOGUE", seed=11, bpm=66, music=None, scenes=[
        ("This chain is made of|six impossible things.", None, "bauer_tyr_fenrir_1911", (1150, 850, 1950, 2150), "full"),
        ("The gods bound the wolf Fenrir|with a ribbon called Gleipnir.", "The gods bound the wolf Fenrir with a ribbon called Gleipneer.", "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("Dwarves made it from|the sound of a cat's footsteps,", None, "bauer_tyr_fenrir_1911", (50, 1650, 1000, 2150), "fit"),
        ("a woman's beard,|the roots of a mountain,", None, "bauer_tyr_fenrir_1911", (300, 1300, 1300, 2000), "fit"),
        ("the sinews of a bear, the breath of a fish|and the spit of a bird.", None, "bauer_tyr_fenrir_1911", (780, 520, 1260, 920), "fit"),
        ("Týr put his hand in the wolf's mouth|as a pledge. He lost it.", "Teer put his hand in the wolf's mouth as a pledge. He lost it.", "bauer_tyr_fenrir_1911", (1250, 1350, 1800, 1850), "fit"),
    ], end=("bauer_tyr_fenrir_1911", (0, 1100, 2058, 2250))),
    # 5 Dec — Ep. 5 (Ynglinga saga 4)
    "mimir": dict(label="EP. 5", seed=43, bpm=60, music=None, scenes=[
        ("Odin kept a head|that still talks.", None, "rosen_odin_wanderer_1886", (250, 450, 1350, 1500), "full"),
        ("After the war, the gods sent wise Mímir|to the Vanir as a hostage.", "After the war, the gods sent wise Meemir to the Vahnir as a hostage.", "engels_odin_mimir_well_1903", (100, 0, 800, 760), "fit"),
        ("The Vanir felt cheated.|They cut off his head and sent it back.", "The Vahnir felt cheated. They cut off his head and sent it back.", "engels_odin_mimir_well_1903", (150, 40, 650, 560), "fit"),
        ("Odin smeared it with herbs|so it would not rot,", None, "rosen_odin_wanderer_1886", (0, 300, 700, 1300), "fit"),
        ("and sang spells over it|until it could speak.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("From then on, it told him|many secrets.", None, "engels_odin_mimir_well_1903", (100, 0, 1700, 1500), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # 6 Dec — Ep. 9 (Gylfaginning 42)
    "sleipnir": dict(label="EP. 9", seed=97, bpm=60, music=("../audio/inside-the-lie.mp3", 0.0), scenes=[
        ("Odin's horse has eight legs.|Its mother was Loki.", None, "froelich_odin_ravens_1895", (150, 80, 750, 1146), "full"),
        ("A giant offered to build|a wall around Asgard.", "A giant offered to build a wall around Ahsgard.", "bagge_yggdrasil_1847", (150, 650, 2000, 1300), "fit"),
        ("His price: the goddess Freyja,|the sun and the moon.", "His price: the goddess Fraya, the sun and the moon.", "bagge_yggdrasil_1847", (600, 250, 1450, 750), "fit"),
        ("His stallion hauled the stones.|He was nearly done.", None, "froelich_odin_ravens_1895", (100, 150, 800, 800), "fit"),
        ("So Loki turned into a mare|and lured the stallion away.", None, "froelich_odin_ravens_1895", (230, 170, 620, 500), "fit"),
        ("The giant lost his bet,|and Thor killed him.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
        ("Later, Loki gave birth to a foal|with eight legs: Sleipnir.", "Later, Loki gave birth to a foal with eight legs: Slayp-neer.", "froelich_odin_ravens_1895", (50, 450, 1100, 1050), "fit"),
    ], end=("froelich_odin_ravens_1895", (0, 0, 1328, 1152))),
    # ===== Semana 16–22 dic (producida el 11 dic) =====
    # 16 Dec main — Ep. 12 (Skáldskaparmál 35)
    "ep12": dict(label="EP. 12", seed=131, bpm=62, music=("../audio/forge-of-svartalfheim_inst.mp3", 0.0),
        end_text=("Which treasure", "would you take?"), scenes=[
        ("Thor's hammer was made|because Loki cut a woman's hair.", None, "smith_third_gift_hammer_1902", (650, 460, 1450, 1882), "full"),
        ("Loki cut off the golden hair of Sif,|Thor's wife.", None, "smith_third_gift_hammer_1902", (950, 0, 1462, 800), "fit"),
        ("To save his skin, he had dwarves|make her new hair of real gold.", None, "smith_third_gift_hammer_1902", (0, 0, 1100, 1100), "fit"),
        ("The same smiths made a ship that folds like cloth,|and Odin's spear, Gungnir.", "The same smiths made a ship that folds like cloth, and Odin's spear, Goong-neer.", "smith_third_gift_hammer_1902", (500, 1750, 1462, 2400), "fit"),
        ("Then Loki bet his head|that no one could do better.", None, "rackham_buzzing_fly_1901", (0, 1100, 1100, 2150), "fit"),
        ("The dwarf Sindri forged a golden boar,|the ring Draupnir, and a hammer.", "The dwarf Sin-dree forged a golden boar, the ring Drowp-neer, and a hammer.", "smith_third_gift_hammer_1902", (0, 1550, 900, 2050), "fit"),
        ("Loki, as a fly, stung his brother at the bellows.|The hammer's handle came out short.", None, "rackham_buzzing_fly_1901", (0, 0, 1600, 1300), "fit"),
        ("The gods still chose the hammer, Mjölnir.|Loki lost his bet.", "The gods still chose the hammer, Myol-neer. Loki lost his bet.", "smith_third_gift_hammer_1902", (750, 1000, 1462, 1550), "fit"),
        ("The dwarf could have his head, but not his neck.|So he sewed Loki's lips shut.", None, "rackham_buzzing_fly_1901", (0, 1100, 1100, 2150), "fit"),
    ], end=("smith_third_gift_hammer_1902", (0, 0, 1462, 2400))),
    # 17 Dec main — WORDS: Yule (Heimskringla, Hákonar saga góða 15)
    "yule": dict(series="WORDS FROM THE NORTH", label="YULE", seed=132, bpm=60, music=("../audio/before-the-end-begins.mp3", 0.0),
        end_text=("What do you call", "Christmas at home?"), scenes=[
        ("Yule is older|than Christmas in the North.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("In Old Norse, the midwinter feast|was called jól.", "In Old Norse, the midwinter feast was called yole.", "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("Snorri says it began on midwinter night|and lasted three days.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("Then King Hákon the Good made a law:|Yule would be held with Christmas.", "Then King How-kon the Good made a law: Yule would be held with Christmas.", "froelich_thyre_1855", (950, 0, 1957, 1106), "fit"),
        ("The name stayed. Christmas is still jul|in Danish, Swedish and Norwegian.", "The name stayed. Christmas is still yool in Danish, Swedish and Norwegian.", "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("In Icelandic it is jól.|And English kept its own word: Yule.", "In Icelandic it is yole. And English kept its own word: Yule.", "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # 18 Dec main — MYTH vs HISTORY: valkyries (Njáls saga 157, Darraðarljóð)
    "valk": dict(series="MYTH vs HISTORY", label="VALKYRIES", seed=133, bpm=62, music=("../audio/hall-of-illusions_inst.mp3", 0.0),
        end_text=("Comment which myth", "I should check next."), scenes=[
        ("Valkyries weren't angels.|They wove with human guts.", None, "arbo_valkyrie_1869_tall", (60, 445, 904, 1945), "full"),
        ("Painters and opera made them|beautiful maidens riding to battle.", None, "arbo_valkyrie_1869_tall", (0, 700, 1704, 2788), "fit"),
        ("But valkyrie means|chooser of the slain.", None, "arbo_valkyrie_1869_tall", (200, 900, 1400, 2000), "fit"),
        ("In Njál's saga, on the day of a great battle,|a man looks into a hut and sees women at a loom.", "In Nyowl's saga, on the day of a great battle, a man looks into a hut and sees women at a loom.", "arbo_valkyrie_1869_tall", (700, 1900, 1704, 2600), "fit", "stamp:CLONTARF · 1014"),
        ("The weights were men's heads.|The threads, men's guts.", None, "arbo_valkyrie_1869_tall", (800, 2000, 1704, 2550), "fit"),
        ("A sword was the shuttle,|and arrows were the reels.", None, "arbo_valkyrie_1869_tall", (250, 800, 1300, 1700), "fit"),
    ], end=("arbo_valkyrie_1869_tall", (0, 700, 1704, 2788))),
    # 19 Dec main — Ep. 13 (Þrymskviða)
    "ep13": dict(label="EP. 13", seed=134, bpm=62, music=("../audio/the-bride-in-thunder_inst.mp3", 0.0),
        end_text=("Who played it best:", "Thor or Loki?"), scenes=[
        ("The giant wanted a bride.|He got Thor.", None, "smith_thor_bride_1902", (350, 0, 1050, 1244), "full"),
        ("Thor woke up,|and his hammer was gone.", None, "winge_thor_giants_1872", (250, 0, 1050, 800), "fit"),
        ("The giant Thrym had hidden it|eight miles under the earth.", "The giant Thrim had hidden it eight miles under the earth.", "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("His price: the goddess Freyja|as his wife.", "His price: the goddess Freya as his wife.", "blommer_freja_1852", (690, 50, 1010, 440), "fit"),
        ("Freyja raged so hard|her necklace burst.", "Freya raged so hard her necklace burst.", "blommer_freja_1852", (690, 50, 1010, 440), "fit"),
        ("Heimdall had an idea:|dress Thor as the bride.", "Hame-dahl had an idea: dress Thor as the bride.", "smith_thor_bride_1902", (200, 300, 1100, 1500), "fit"),
        ("Loki went with him|as the bridesmaid.", None, "smith_thor_bride_1902", (0, 300, 700, 1700), "fit"),
        ("At the feast, the bride ate an ox, eight salmon,|and drank three casks of mead.", None, "smith_thor_bride_1902", (100, 200, 1200, 2000), "fit"),
        ("Loki explained: she had fasted eight nights,|longing to be here.", None, "smith_thor_bride_1902", (0, 300, 700, 1700), "fit"),
        ("Then they laid the hammer|in the bride's lap.", None, "smith_thor_bride_1902", (350, 800, 1000, 1700), "fit"),
        ("Thor laughed, took it,|and killed Thrym and all his kin.", "Thor laughed, took it, and killed Thrim and all his kin.", "winge_thor_giants_1872", (250, 0, 1050, 800), "fit"),
    ], end=("smith_thor_bride_1902", (0, 0, 1280, 2084))),
    # 20 Dec main — HÁVAMÁL 21 (Bellows 1923)
    "havamal21": dict(series="HÁVAMÁL", label="21", seed=135, bpm=58, music=("../audio/odins-sacrifice.mp3", 30.0),
        end_text=("Who needs to hear this", "before Christmas?"), scenes=[
        ("Odin's rule|for the feast.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("The herds know well|when home they shall fare,", None, "hamiltonsmith_aurochs_1827", (0, 0, 2400, 1432), "fit"),
        ("and then from the grass|they go;", None, "hamiltonsmith_aurochs_1827", (300, 0, 1500, 900), "fit"),
        ("but the foolish man|his belly's measure", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("shall never know|aright.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("Even cattle know when to stop eating.|Fools don't.", None, "hamiltonsmith_aurochs_1827", (0, 0, 2400, 1432), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # 21 Dec main — REAL VIKINGS: Harald Bluetooth (Jelling stone DR 42; Bluetooth SIG)
    "bluetooth": dict(series="REAL VIKINGS", label="HARALD BLUETOOTH", seed=136, bpm=62, music=("../audio/thunder-of-the-gods_inst.mp3", 0.0),
        end_text=("Comment which Viking", "comes next."), scenes=[
        ("Your phone's Bluetooth|is named after a Viking king.", None, "rantzau_jelling_1591", (500, 60, 900, 771), "full"),
        ("Harald Bluetooth ruled Denmark|in the 900s.", "Harald Bluetooth ruled Denmark in the nine hundreds.", "rantzau_jelling_1591", (0, 0, 1348, 520), "fit", "stamp:JELLING · c. 965"),
        ("At Jelling he raised a stone|for his parents, Gorm and Thyra.", "At Yelling he raised a stone for his parents, Gorm and Teera.", "froelich_thyre_1855", (300, 0, 1000, 1106), "fit"),
        ("Its runes say he won all of Denmark and Norway,|and made the Danes Christian.", None, "rantzau_jelling_1591", (520, 150, 900, 480), "fit"),
        ("In 1996, an Intel engineer|made his name a code name.", "In nineteen ninety-six, an Intel engineer made his name a code name.", "rantzau_jelling_1591", (0, 0, 1348, 805), "fit"),
        ("The logo is two runes joined:|H and B, his initials.", None, "rantzau_jelling_1591", (0, 520, 1348, 805), "fit"),
    ], end=("rantzau_jelling_1591", (0, 0, 1348, 805))),
    # 22 Dec main — SHOW vs SAGAS 3: Marvel's Loki (Gylfaginning 33; Lokasenna 9)
    "marvel": dict(series="SHOW vs SAGAS", label="MARVEL", seed=137, bpm=64, music=("../audio/inside-the-lie.mp3", 0.0),
        end_text=("Show or saga:", "which Loki wins?"), scenes=[
        ("Marvel turned Loki's mother|into his father.", None, "winge_loki_sigyn_1863_tall", (390, 435, 1010, 1535), "full"),
        ("In the films, Laufey is a frost giant king|and Loki's father.", "In the films, Low-fay is a frost giant king and Loki's father.", "pogany_children_of_loki_1920", (0, 0, 2400, 1326), "fit"),
        ("In Snorri's Edda, Laufey is his mother.|His father is the giant Fárbauti.", "In Snorri's Edda, Low-fay is his mother. His father is the giant Far-bow-tee.", "winge_loki_sigyn_1863_tall", (300, 650, 1300, 1500), "fit"),
        ("The films make him|Thor's adopted brother.", None, "pogany_children_of_loki_1920", (150, 200, 1100, 800), "fit"),
        ("In the poems he is Odin's blood brother:|he reminds Odin they once mixed their blood.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
    ], end=("pogany_children_of_loki_1920", (0, 0, 2400, 1326))),
    # ---- shorts de las 21:00 ----
    "naglfar": dict(open_b=("doepler_ragnarok_1905_tall", (1350, 300, 2350, 1700), "full"), series="NORSE MYTHS", label="RAGNARÖK", seed=141, bpm=60, music=("../audio/before-the-end-begins.mp3", 20.0),
        end_text=("Will you trim yours", "tonight?"), scenes=[
        ("Trim your nails.|The end of the world depends on it.", None, "doepler_ragnarok_1905_tall", (400, 200, 1466, 2095), "full"),
        ("At Ragnarök, a ship called Naglfar|brings the giants to battle.", "At Ragnarok, a ship called Nagl-far brings the giants to battle.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
        ("Snorri says it is made|of dead men's nails.", None, "doepler_ragnarok_1905", (400, 0, 1700, 1000), "fit"),
        ("Everyone who dies with untrimmed nails|adds to the ship.", None, "doepler_ragnarok_1905", (0, 700, 2400, 1895), "fit"),
        ("So people were warned|to keep their nails short.", None, "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    "cats": dict(series="NORSE MYTHS", label="FREYJA", seed=142, bpm=62, music=("../audio/the-bride-in-thunder_inst.mp3", 30.0),
        end_text=("Cats or goats:", "what would pull yours?"), scenes=[
        ("Freyja's chariot|is pulled by cats.", "Freya's chariot is pulled by cats.", "blommer_freja_1852", (690, 50, 1010, 440), "fit"),
        ("Freyja is the goddess of love,|and Snorri says it plainly:", "Freya is the goddess of love, and Snorri says it plainly:", "blommer_freja_1852", (690, 50, 1010, 440), "fit"),
        ("she drives her cats|and sits in a chariot.", None, "blommer_freja_1852", (1100, 850, 1920, 1287), "fit"),
        ("Thor's chariot is pulled by goats.|Hers, by cats.", None, "blommer_freja_1852", (690, 50, 1010, 440), "fit"),
    ], end=("blommer_freja_1852", (1100, 850, 1920, 1287))),
    "hervor": dict(open_b=("arbo_hervor_1880", (1100, 850, 1800, 1200), "full"), series="NORSE MYTHS", label="HERVOR", seed=143, bpm=60, music=("../audio/chains-beneath-the-mountain_inst.mp3", 20.0),
        end_text=("Would you have", "taken the sword?"), scenes=[
        ("She woke her dead father|to take his sword.", None, "arbo_hervor_1880", (200, 0, 1000, 1400), "full"),
        ("Hervor sailed alone to Samsey,|where her father lay in his grave mound.", "Her-vor sailed alone to Sahm-say, where her father lay in his grave mound.", "arbo_hervor_1880", (0, 0, 2400, 1511), "fit"),
        ("At night, among the grave fires,|she called him by name.", None, "arbo_hervor_1880", (200, 0, 1100, 750), "fit"),
        ("She demanded Tyrfing,|a sword made by dwarves.", "She demanded Teer-fing, a sword made by dwarves.", "arbo_hervor_1880", (1100, 600, 1700, 1100), "fit"),
        ("He warned her: it would destroy|all her kin. She took it.", None, "arbo_hervor_1880", (500, 700, 1500, 1300), "fit"),
    ], end=("arbo_hervor_1880", (0, 0, 2400, 1511))),
    "mistletoe": dict(series="NORSE MYTHS", label="BALDR", seed=144, bpm=58, music=("../audio/nine-days-below.mp3", 0.0),
        end_text=("Still want a kiss", "under the mistletoe?"), scenes=[
        ("Only one plant|could kill a god.", None, "dollman_frigg_1909_tall", (600, 108, 1556, 1808), "full"),
        ("Baldr's mother Frigg made everything swear|never to harm him.", "Bal-der's mother Frigg made everything swear never to harm him.", "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("Fire and water, iron and stone,|trees, beasts and sickness.", None, "dollman_frigg_1909", (0, 0, 2751, 1868), "fit"),
        ("She skipped one small plant, mistletoe.|She thought it too young to ask.", None, "dollman_frigg_1909", (900, 100, 1700, 900), "fit"),
        ("Loki found it, gave it to blind Höd,|and Baldr fell dead.", "Loki found it, gave it to blind Huth, and Bal-der fell dead.", "dollman_frigg_1909", (0, 0, 2751, 1868), "fit"),
    ], end=("dollman_frigg_1909", (0, 0, 2751, 1868))),
    "sigyn": dict(open_b=("winge_loki_sigyn_1863_tall", (950, 113, 1550, 1180), "full"), series="NORSE MYTHS", label="LOKI", seed=145, bpm=58, music=("../audio/chains-beneath-the-mountain_inst.mp3", 0.0),
        end_text=("Would you hold the bowl", "for Loki?"), scenes=[
        ("Earthquakes are Loki|trying to break free.", None, "winge_loki_sigyn_1863_tall", (390, 435, 1010, 1535), "full"),
        ("The gods bound him in a cave|and hung a snake above his face.", None, "winge_loki_sigyn_1863_tall", (0, 600, 1600, 2684), "fit"),
        ("His wife Sigyn holds a bowl|to catch the venom.", None, "winge_loki_sigyn_1863_tall", (300, 650, 1300, 1600), "fit"),
        ("When it fills, she goes to empty it,|and the venom drips on him.", None, "winge_loki_sigyn_1863_tall", (600, 1400, 1600, 2684), "fit"),
        ("He writhes so hard the earth shakes.|Snorri says: that is an earthquake.", None, "winge_loki_sigyn_1863_tall", (0, 600, 1600, 2684), "fit"),
    ], end=("winge_loki_sigyn_1863_tall", (0, 600, 1600, 2684))),
    "gebo": dict(series="RUNE  7 / 24", label="GEBO", seed=146, bpm=60, music=("../audio/hall-of-illusions_inst.mp3", 20.0),
        end_text=("Who would you give", "this rune to?"), scenes=[
        ("This rune|means a gift.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("Rune 7 of 24: Gebo,|the sound G.", "Rune seven of twenty-four: Geh-bo, the sound G.", "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit", "rune:gebo"),
        ("Only the Old English poem keeps it:|generosity brings credit and honour.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("It is help for broken men|who have nothing else.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("The Norse poems skip it:|their alphabet had no G rune.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit", "rune:gebo"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    "vidarr": dict(series="NORSE MYTHS", label="RAGNARÖK", seed=147, bpm=60, music=("../audio/born-in-the-dark_inst.mp3", 0.0),
        end_text=("Will you throw", "your scraps away?"), scenes=[
        ("Throw away your shoe scraps.|A god needs them.", None, "bauer_tyr_fenrir_1911", (1150, 850, 1950, 2150), "full"),
        ("At Ragnarök, the wolf Fenrir|swallows Odin.", "At Ragnarok, the wolf Fenrir swallows Odin.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
        ("His son Vídar steps on the wolf's lower jaw|and tears it apart.", "His son Vee-dar steps on the wolf's lower jaw and tears it apart.", "bauer_tyr_fenrir_1911", (0, 1100, 2058, 2250), "fit"),
        ("His shoe is made from the scraps|people cut from their shoes.", None, "bauer_tyr_fenrir_1911", (300, 1300, 1300, 2000), "fit"),
        ("So whoever wants to help the gods|should throw those scraps away.", None, "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    # ===== Semana 23-29 dic (producida el 20 dic) =====
    # Desde el 23 dic la saga anuncia el episodio siguiente antes del segundo 10 y cierra con la fecha.
    # 23 Dec IG only - Ep. 14 (Gylfaginning 48)
    "ep14": dict(label="EP. 14", seed=151, bpm=62, music=("../audio/thunder-of-the-gods_inst.mp3", 0.0),
        end_text=("Follow the saga.", "Episode 15, Saturday."), scenes=[
        ("Thor used an ox's head|as fishing bait.", None, "doepler_thor_serpent_1905_tall", (1500, 220, 2400, 1820), "full"),
        ("This is episode 14.|On Saturday, a god dies.", None, "doepler_thor_serpent_1905", (0, 0, 2400, 1272), "fit"),
        ("Thor, disguised as a boy,|spent the night with the giant Hymir.", "Thor, disguised as a boy, spent the night with the giant Hee-mir.", "huard_skrymir_thor", (150, 200, 1500, 2300), "fit"),
        ("Hymir went fishing. Get your own bait, he said.|So Thor tore the head off his biggest ox.", "Hee-mir went fishing. Get your own bait, he said. So Thor tore the head off his biggest ox.", "hamiltonsmith_aurochs_1827", (0, 0, 1300, 1100), "fit"),
        ("They rowed so far out|that the giant got scared.", None, "rasmussen_greenland_1875", (0, 900, 2735, 1721), "fit"),
        ("The World Serpent bit.|Thor pulled until his feet went through the boat.", None, "doepler_thor_serpent_1905", (1100, 0, 2400, 1272), "fit"),
        ("He dragged its head up to the edge.|It stared at him and spat venom.", None, "doepler_thor_serpent_1905", (500, 0, 1500, 900), "fit"),
        ("Hymir turned pale,|and cut the line.", "Hee-mir turned pale, and cut the line.", "huard_skrymir_thor", (250, 350, 1300, 1300), "fit"),
        ("Thor threw his hammer after it.|Some say it took the serpent's head off.", None, "winge_thor_giants_1872", (250, 0, 1050, 800), "fit"),
        ("Snorri does not believe them.|He says the serpent still lives in the sea.", None, "doepler_thor_serpent_1905", (0, 0, 1500, 1272), "fit"),
        ("Should Hymir|have cut the line?", "Should Hee-mir have cut the line?", "doepler_thor_serpent_1905", (1100, 0, 2400, 1272), "fit"),
    ], end=("doepler_thor_serpent_1905", (0, 0, 2400, 1272))),
    # 26 Dec IG only - Ep. 15 (Gylfaginning 49)
    "ep15": dict(label="EP. 15", seed=152, bpm=58, music=("../audio/inside-the-lie.mp3", 20.0),
        end_text=("Follow the saga.", "Episode 16, tomorrow."), scenes=[
        ("The gods shot at Baldr|for fun.", "The gods shot at Bal-der for fun.", "smith_baldr_arrow_1902_tall", (330, 560, 1130, 1982), "full"),
        ("This is episode 15.|Tomorrow, Loki pays for it.", None, "smith_baldr_arrow_1902", (0, 0, 1473, 2400), "fit"),
        ("Baldr had dreamed of his own death.|So his mother, Frigg, asked the world for an oath.", "Bal-der had dreamed of his own death. So his mother, Frigg, asked the world for an oath.", "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("Fire, iron, stones, beasts and venom|swore not to harm him.", None, "dollman_frigg_1909", (0, 0, 2751, 1868), "fit"),
        ("Loki, dressed as a woman,|asked her if anything was left out.", None, "smith_baldr_arrow_1902", (780, 950, 1473, 2000), "fit"),
        ("Only the mistletoe, she said.|It seemed too young.", None, "dollman_frigg_1909", (900, 100, 1700, 900), "fit"),
        ("Loki gave it to blind Höd|and aimed for him. Baldr fell dead.", "Loki gave it to blind Huth and aimed for him. Bal-der fell dead.", "smith_baldr_arrow_1902", (700, 700, 1473, 1900), "fit"),
        ("Hermód rode nine nights to Hel|to ask for him back.", "Hair-mode rode nine nights to Hel to ask for him back.", "froelich_odin_ravens_1895", (0, 0, 1328, 1152), "fit"),
        ("Hel agreed,|if everything in the world wept for him.", None, "pogany_children_of_loki_1920", (1750, 0, 2400, 1326), "fit"),
        ("One giantess refused, Thökk.|People say she was Loki.", "One giantess refused, Thuck. People say she was Loki.", "smith_baldr_arrow_1902", (860, 980, 1320, 1600), "fit"),
        ("Who killed Baldr:|Loki or Höd?", "Who killed Bal-der: Loki or Huth?", "smith_baldr_arrow_1902", (700, 700, 1473, 1900), "fit"),
    ], end=("smith_baldr_arrow_1902", (0, 0, 1473, 2400))),
    # 27 Dec IG only - Ep. 16 (Gylfaginning 50)
    "ep16": dict(label="EP. 16", seed=153, bpm=58, music=("../audio/chains-beneath-the-mountain_inst.mp3", 0.0),
        end_text=("Follow the saga.", "Episode 17, Wednesday."), scenes=[
        ("The gods tied Loki down|with his own son's guts.", None, "winge_loki_sigyn_1863_tall", (600, 906, 1600, 2684), "full"),
        ("This is episode 16.|On Wednesday, the great winter comes.", None, "winge_loki_sigyn_1863_tall", (0, 600, 1600, 2684), "fit"),
        ("After Baldr's death, Loki hid on a mountain,|in a house with four doors.", "After Bal-der's death, Loki hid on a mountain, in a house with four doors.", "rackham_mighty_swing_1901", (0, 0, 1600, 1150), "fit"),
        ("He often turned into a salmon|and hid in a waterfall.", None, "rackham_mighty_swing_1901", (700, 1150, 1600, 2157), "fit"),
        ("He burned the net he was making.|The gods read its pattern in the ashes.", None, "smith_third_gift_hammer_1902", (350, 0, 1250, 1000), "fit"),
        ("They made their own. The salmon jumped,|and Thor caught him by the tail.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
        ("They turned one of his sons into a wolf.|It tore the other apart.", None, "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("With the entrails they bound Loki|over three stones. They became iron.", None, "winge_loki_sigyn_1863_tall", (300, 1300, 1600, 2684), "fit"),
        ("Skadi hung a snake above him.|Its venom drips on his face.", "Skah-dee hung a snake above him. Its venom drips on his face.", "winge_loki_sigyn_1863_tall", (700, 600, 1600, 1500), "fit"),
        ("His wife Sigyn catches it in a bowl.|When she empties it, he shakes, and so does the earth.", None, "winge_loki_sigyn_1863_tall", (300, 650, 1300, 1600), "fit"),
        ("He lies there until Ragnarök.|Would you untie him?", "He lies there until Ragnarok. Would you untie him?", "winge_loki_sigyn_1863_tall", (600, 1400, 1600, 2684), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    # 23 Dec YouTube + TikTok - WORDS: husband
    "husband": dict(series="WORDS FROM THE NORTH", label="HUSBAND", seed=154, bpm=62, music=("../audio/the-bride-in-thunder_inst.mp3", 15.0),
        end_text=("Which word is better:", "husband or wer?"), end_say="Which word is better: husband, or wair?", scenes=[
        ("Husband is a Viking word.|It had nothing to do with marriage.", None, "froelich_thyre_1855_tall", (640, 560, 1140, 1449), "full"),
        ("In Old Norse, húsbóndi|means master of the house.", "In Old Norse, hoos-bone-dee means master of the house.", "froelich_thyre_1855", (300, 0, 1000, 1106), "fit"),
        ("Hús is house. Bóndi is a man|who holds land and runs a farm.", "Hoos is house. Bone-dee is a man who holds land and runs a farm.", "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("Married or not,|he was the one in charge.", None, "froelich_thyre_1855", (950, 0, 1957, 1106), "fit"),
        ("The old English word|for a married man was wer.", "The old English word for a married man was wair.", "smith_thor_bride_1902", (200, 300, 1100, 1500), "fit"),
        ("Husband pushed it out in the 1200s.|Wer survives in werewolf: man-wolf.", "Husband pushed it out in the twelve hundreds. Wair survives in werewolf: man-wolf.", "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
    ], end=("froelich_thyre_1855", (0, 0, 1957, 1106))),
    # 24 Dec main - WORDS: Christmas dinner
    "xmaswords": dict(series="WORDS FROM THE NORTH", label="CHRISTMAS", seed=155, bpm=66, music=("../audio/the-bride-in-thunder.mp3", 40.0),
        end_text=("What is on your table", "tonight?"), scenes=[
        ("Your Christmas dinner|speaks Old Norse.", None, "smith_thor_bride_1902", (350, 0, 1050, 1244), "full"),
        ("Cake comes from|Old Norse kaka.", "Cake comes from Old Norse kah-kah.", "smith_thor_bride_1902", (100, 1250, 1200, 2084), "fit"),
        ("Egg is Norse too.|Many English people used to say ey.", "Egg is Norse too. Many English people used to say ay.", "froelich_thyre_1855", (950, 0, 1957, 1106), "fit"),
        ("Steak is steik,|roasted meat.", "Steak is stayk, roasted meat.", "hamiltonsmith_aurochs_1827", (0, 0, 2400, 1432), "fit"),
        ("You cut it with a knife,|from Old Norse knífr.", "You cut it with a knife, from Old Norse k'neever.", "smith_third_gift_hammer_1902", (0, 1300, 1462, 2400), "fit"),
        ("And happy comes from happ,|Old Norse for good luck.", "And happy comes from hap, Old Norse for good luck.", "smith_thor_bride_1902", (0, 0, 1280, 2084), "fit"),
    ], end=("smith_thor_bride_1902", (200, 300, 1100, 1500))),
    # 25 Dec main - REAL VIKINGS: Gudrid (Graenlendinga saga)
    "gudrid": dict(series="REAL VIKINGS", label="GUDRID", seed=156, bpm=62, music=("../audio/nine-days-below.mp3", 10.0),
        end_text=("Comment which Viking", "comes next."), scenes=[
        ("She gave birth in America|a thousand years ago.", None, "rasmussen_greenland_1875_tall", (560, 500, 1560, 2277), "full"),
        ("Gudrid sailed to Vinland|with her husband, Karlsefni.", "Good-rid sailed to Vinland with her husband, Karl-sev-nee.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("There she had a boy, Snorri.|The saga gives his name.", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit", "stamp:VINLAND · c. 1010"),
        ("When Snorri grew up and married,|she made a pilgrimage south.", None, "rasmussen_greenland_1875", (500, 200, 1600, 1350), "fit"),
        ("The saga names no city.|Most readers think it was Rome.", None, "krohg_leiv_1893", (800, 900, 2700, 2552), "fit"),
        ("She came home to Iceland|and died a nun.", None, "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
    ], end=("krohg_leiv_1893", (0, 0, 3840, 2552))),
    # 26 Dec YouTube + TikTok - Thor's gloves (Gylfaginning 21)
    "gloves": dict(series="NORSE MYTHS", label="THOR", seed=157, bpm=64, music=("../audio/thunder-of-the-gods.mp3", 10.0),
        end_text=("Belt, gloves or hammer:", "what do you take?"), scenes=[
        ("Thor needed gloves|to hold his hammer.", None, "winge_thor_giants_1872_tall", (350, 262, 1050, 1506), "full"),
        ("Snorri says Thor|has three treasures.", None, "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
        ("First, the hammer Mjölnir.|The giants know it when he lifts it.", "First, the hammer Myol-neer. The giants know it when he lifts it.", "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("Then a belt of might.|When he puts it on, his strength grows.", None, "winge_thor_giants_1872", (300, 250, 950, 950), "fit"),
        ("And iron gloves. He cannot do without them|when he grips the hammer.", None, "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("A normal grip was not enough,|even for a god.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
    ], end=("winge_thor_giants_1872", (0, 0, 1280, 1851))),
    # 27 Dec YouTube + TikTok - REAL VIKINGS: Egil (Egils saga 62-64, Green)
    "egil": dict(series="REAL VIKINGS", label="EGIL", seed=158, bpm=62, music=("../audio/odins-sacrifice.mp3", 0.0),
        end_text=("Comment which Viking", "comes next."), scenes=[
        ("This Viking saved his head|with a poem.", None, "egil_manuscript_17c_tall", (150, 200, 850, 1444), "full"),
        ("Egil Skallagrimsson came to York,|where his worst enemy was king.", "Ay-gil Skalla-grimsson came to York, where his worst enemy was king.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit", "stamp:YORK · c. 948"),
        ("Eric Bloodaxe wanted him dead.|Egil had killed his son.", "Eric Bloodaxe wanted him dead. Ay-gil had killed his son.", "egil_manuscript_17c", (80, 60, 980, 1000), "fit"),
        ("A friend told him:|write twenty stanzas in praise of the king. Tonight.", None, "egil_manuscript_17c", (700, 60, 1220, 900), "fit"),
        ("In the morning he recited it.|It is called Head-Ransom.", None, "egil_manuscript_17c", (0, 0, 1220, 1684), "fit"),
        ("Eric let him go alive,|and told him never to come back.", None, "rasmussen_greenland_1875", (500, 200, 1600, 1350), "fit"),
    ], end=("egil_manuscript_17c", (0, 0, 1220, 1684))),
    # 28 Dec main - MYTH vs HISTORY: skull cups (Worm 1636; Krakumal 25)
    "skulls": dict(series="MYTH vs HISTORY", label="SKULL CUPS", seed=159, bpm=62, music=("../audio/born-in-the-dark_inst.mp3", 15.0),
        end_text=("Comment which myth", "I should check next."), scenes=[
        ("Vikings drinking from skulls?|A translation mistake.", None, "hamiltonsmith_aurochs_1827_tall", (60, 1000, 760, 2244), "full"),
        ("In 1636 the Danish scholar Ole Worm|printed an old Norse poem in Latin.", "In sixteen thirty-six the Danish scholar Oh-leh Vorm printed an old Norse poem in Latin.", "egil_manuscript_17c", (700, 60, 1220, 900), "fit", "stamp:COPENHAGEN · 1636"),
        ("In it, a dying hero looks forward|to drinking in Odin's hall", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("from the curved branches|of skulls.", None, "hamiltonsmith_aurochs_1827", (0, 0, 2400, 1432), "fit"),
        ("A poet's riddle: what curves|out of a skull? A horn.", None, "hamiltonsmith_aurochs_1827", (0, 0, 1100, 800), "fit"),
        ("Worm missed it. He wrote:|the skulls of the men they killed.", "Vorm missed it. He wrote: the skulls of the men they killed.", "stolpe_birka_bj581_1889", (200, 250, 800, 1000), "fit"),
    ], end=("hamiltonsmith_aurochs_1827", (0, 0, 2400, 1432))),
    # 29 Dec main - SHOW vs SAGAS 4: Heimdall (Gylfaginning 27)
    "heimdall": dict(series="SHOW vs SAGAS", label="GOD OF WAR", seed=160, bpm=64, music=("../audio/forge-of-svartalfheim.mp3", 20.0),
        end_text=("Game or saga:", "which Heimdall wins?"), end_say="Game or saga: which Hame-dahl wins?", scenes=[
        ("This god reads minds in God of War.|In the sources, he hears grass grow.", None, "doepler_heimdall_1905_tall", (250, 950, 1250, 2727), "full"),
        ("In the game he knows your next move|before you make it.", None, "doepler_heimdall_1905", (350, 150, 1150, 950), "fit"),
        ("In Snorri's Edda he is the watchman|at Bifröst, the rainbow bridge.", "In Snorri's Edda he is the watchman at Bee-frost, the rainbow bridge.", "doepler_heimdall_1905", (0, 0, 2400, 2183), "fit"),
        ("He needs less sleep than a bird,|and sees a hundred leagues.", None, "doepler_heimdall_1905", (350, 150, 1150, 950), "fit"),
        ("He hears the grass growing,|and the wool on the sheep.", None, "doepler_heimdall_1905", (0, 100, 1400, 1500), "fit"),
        ("His teeth are gold,|and his horn is heard in every world.", None, "doepler_heimdall_1905", (800, 0, 2400, 1100), "fit"),
    ], end=("doepler_heimdall_1905", (0, 0, 2400, 2183))),
    # ---- shorts de las 21:00 ----
    "sunwolf": dict(series="NORSE MYTHS", label="THE SUN", seed=161, bpm=62, music=("../audio/born-in-the-dark_inst.mp3", 40.0),
        end_text=("Who would you bet on:", "the sun or the wolf?"), scenes=[
        ("The sun is running|from a wolf.", None, "bauer_tyr_fenrir_1911", (1000, 850, 1800, 2150), "full"),
        ("Snorri says she crosses the sky fast,|because he is right behind her.", None, "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("His name is Sköll,|and the sun is afraid of him.", "His name is Skull, and the sun is afraid of him.", "pogany_children_of_loki_1920", (150, 200, 1100, 800), "fit"),
        ("A second wolf, Hati, runs ahead.|He wants the moon.", "A second wolf, Hah-tee, runs ahead. He wants the moon.", "bauer_tyr_fenrir_1911", (780, 1300, 1800, 2200), "fit"),
        ("At Ragnarök they win.|Both lights are swallowed.", "At Ragnarok they win. Both lights are swallowed.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
    ], end=("bauer_tyr_fenrir_1911", (0, 1100, 2058, 2250))),
    "yuleboar": dict(series="NORSE MYTHS", label="YULE EVE", seed=162, bpm=60, music=("../audio/before-the-end-begins.mp3", 10.0),
        end_text=("What would you swear", "tonight?"), scenes=[
        ("On Yule Eve, men swore oaths|on a boar.", None, "smith_third_gift_hammer_1902", (120, 1090, 857, 2400), "full"),
        ("The boar was led into the hall,|and they laid their hands on its bristles.", None, "smith_third_gift_hammer_1902", (180, 1720, 830, 2160), "fit"),
        ("Then came the king's toast,|and each man made his vow.", None, "smith_thor_bride_1902", (0, 0, 1280, 2084), "fit"),
        ("One Yule Eve, a man called Hedin|swore to take his own brother's bride.", "One Yule Eve, a man called Hay-thin swore to take his own brother's bride.", "smith_thor_bride_1902", (350, 250, 1000, 1100), "fit"),
        ("Then he had to go|and tell him.", None, "froelich_thyre_1855", (950, 0, 1957, 1106), "fit"),
    ], end=("smith_third_gift_hammer_1902", (180, 1720, 830, 2160))),
    "litr": dict(series="NORSE MYTHS", label="THOR", seed=163, bpm=62, music=("../audio/forge-of-svartalfheim_inst.mp3", 20.0),
        end_text=("Accident", "or temper?"), end_say="Accident, or temper?", scenes=[
        ("Thor kicked a dwarf|into a funeral fire.", None, "doepler_thor_litr_1905_tall", (900, 1000, 1700, 2422), "full"),
        ("It was Baldr's funeral, on his ship,|the greatest of all ships.", "It was Bal-der's funeral, on his ship, the greatest of all ships.", "doepler_thor_litr_1905", (0, 0, 2400, 1756), "fit"),
        ("The gods could not launch it.|A giantess did it with one push.", None, "doepler_thor_litr_1905", (100, 750, 2000, 1450), "fit"),
        ("Thor raised his hammer|to bless the fire.", None, "doepler_thor_litr_1905", (1100, 180, 1850, 1000), "fit"),
        ("A dwarf called Litr ran in front of his feet.|Thor kicked him in, and he burned.", "A dwarf called Litter ran in front of his feet. Thor kicked him in, and he burned.", "doepler_thor_litr_1905", (600, 650, 1500, 1300), "fit"),
    ], end=("doepler_thor_litr_1905", (0, 0, 2400, 1756))),
    "thokk": dict(series="NORSE MYTHS", label="BALDR", seed=164, bpm=58, music=("../audio/inside-the-lie.mp3", 35.0),
        end_text=("Would you have", "cried for Baldr?"), end_say="Would you have cried for Bal-der?", scenes=[
        ("One old woman refused to cry,|and a god stayed dead.", None, "smith_baldr_arrow_1902_tall", (760, 1180, 1460, 2424), "full"),
        ("When Baldr died, Hel made an offer:|if everything wept, he could go home.", "When Bal-der died, Hel made an offer: if everything wept, he could go home.", "pogany_children_of_loki_1920", (1750, 0, 2400, 1326), "fit"),
        ("People wept, and beasts,|and trees, and stones, and metals.", None, "bagge_yggdrasil_1847", (100, 0, 2050, 2400), "fit"),
        ("But in a cave sat a giantess, Thökk.|Let Hel hold to that she hath, she said.", "But in a cave sat a giantess, Thuck. Let Hel hold to that she hath, she said.", "smith_baldr_arrow_1902", (860, 980, 1320, 1600), "fit"),
        ("Snorri adds that people think|she was Loki.", None, "smith_baldr_arrow_1902", (780, 950, 1473, 2000), "fit"),
    ], end=("smith_baldr_arrow_1902", (0, 0, 1473, 2400))),
    "havamal36": dict(series="HÁVAMÁL", label="36", seed=165, bpm=58, music=("../audio/odins-sacrifice.mp3", 30.0),
        end_text=("What makes a place", "feel like home?"), scenes=[
        ("Odin's rule|about your own home.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("Better a house,|though a hut it be,", None, "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("a man is master|at home.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("It can be small and poor.|What counts is that it is yours.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    "wunjo": dict(series="RUNE  8 / 24", label="WUNJO", seed=166, bpm=60, music=("../audio/hall-of-illusions_inst.mp3", 40.0),
        end_text=("What would be", "good enough for you?"), scenes=[
        ("This rune|means joy.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full", None),
        ("Rune 8 of 24: Wunjo,|the sound W.", "Rune eight of twenty-four: Woon-yo, the sound W.", "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit", "rune:wunjo"),
        ("Old English poem: Bliss he enjoys who knows not|suffering, sorrow nor anxiety,", None, "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("and has prosperity and happiness|and a good enough house.", None, "froelich_thyre_1855", (950, 0, 1957, 1106), "fit"),
        ("Joy, for that poet,|included a good enough house.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit", "rune:wunjo"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    "pocketship": dict(series="NORSE MYTHS", label="FREYR", seed=167, bpm=62, music=("../audio/thunder-of-the-gods_inst.mp3", 35.0),
        end_text=("Where would you", "sail it first?"), scenes=[
        ("This ship|fits in a pocket.", None, "rasmussen_greenland_1875_tall", (560, 500, 1560, 2277), "full"),
        ("Dwarves built Skidbladnir|for the god Freyr.", "Dwarves built Skeeth-blahth-neer for the god Frayr.", "smith_third_gift_hammer_1902", (700, 1650, 1462, 2400), "fit"),
        ("It holds all the gods,|with their weapons.", None, "rasmussen_greenland_1875", (500, 200, 1600, 1350), "fit"),
        ("Raise the sail,|and the wind is always good.", None, "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("Back on land, he folds it like a cloth|and puts it in his pouch.", None, "smith_third_gift_hammer_1902", (700, 1650, 1462, 2400), "fit"),
    ], end=("rasmussen_greenland_1875", (0, 0, 2735, 1721))),
    # ===== Semana 30 dic-5 ene (producida el 27 dic) =====
    # 30 Dec YouTube + TikTok - Ep. 17 (Gylfaginning 51). Instagram lleva la version cine (cine_ep17.py)
    "ep17": dict(label="EP. 17", seed=171, bpm=58, music=("../audio/before-the-end-begins.mp3", 0.0),
        end_text=("Follow the saga.", "Episode 18, Saturday."), scenes=[
        ("One day, the wolf|catches the sun.", None, "pogany_wolf_sun_cover_tall", (0, 0, 940, 1671), "full"),
        ("This is episode 17.|On Saturday, the giants march.", None, "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
        ("First comes Fimbulwinter.|Three winters, and no summer between them.", "First comes Fimbul-winter. Three winters, and no summer between them.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("Snow drives in|from every side.", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit"),
        ("Brothers kill each other for greed.|No father spares his son.", None, "arbo_hervor_1880", (0, 0, 2400, 1511), "fit"),
        ("Then one wolf swallows the sun,|and the other takes the moon.", None, "pogany_children_of_loki_1920", (0, 0, 1400, 1326), "fit"),
        ("The stars vanish.|The mountains fall.", None, "rackham_mighty_swing_1901", (0, 0, 1600, 1150), "fit"),
        ("Every chain breaks,|and Fenrir runs free.", "Every chain breaks, and Fenreer runs free.", "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("The last winter is coming.|Who do you want by your fire?", None, "smith_third_gift_hammer_1902", (0, 0, 1462, 1700), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    # 31 Dec main - WORDS: scale < skal (Online Etymology Dictionary, scale n.2)
    "scale": dict(series="WORDS FROM THE NORTH", label="SCALE", seed=172, bpm=64, music=("../audio/the-bride-in-thunder.mp3", 20.0),
        end_text=("What will you", "toast to tonight?"), scenes=[
        ("Your bathroom scale|was once a drinking bowl.", None, "engels_odin_bowl_1903_tall", (0, 0, 1250, 2222), "full"),
        ("In Old Norse, a bowl was a skál.|English took the word around 1200.", "In Old Norse, a bowl was a skowl. English took the word around twelve hundred.", "engels_odin_mimir_well_1903", (0, 950, 1250, 2300), "fit"),
        ("At first, a scale was a cup|to drink from.", None, "engels_odin_mimir_well_1903", (0, 1150, 700, 1750), "fit"),
        ("Then it was the pan of a balance.|Two small bowls, one on each side.", None, "smith_thor_bride_1902", (0, 0, 1280, 2084), "fit"),
        ("By the 1400s, it meant|the whole machine.", "By the fourteen hundreds, it meant the whole machine.", "smith_third_gift_hammer_1902", (0, 1000, 1462, 2400), "fit"),
        ("Scandinavians still say skål|when they raise a glass.", "Scandinavians still say skohl when they raise a glass.", "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
    ], end=("engels_odin_mimir_well_1903", (0, 950, 1250, 2300))),
    # 1 Jan main - MYTH vs HISTORY: "viking" was an activity (DR 334; Jesch, The Conversation, 2017)
    "vikingjob": dict(series="MYTH vs HISTORY", label="VIKING", seed=173, bpm=62, music=("../audio/thunder-of-the-gods_inst.mp3", 10.0),
        end_text=("Comment which myth", "I should check next."), scenes=[
        ("Viking was not a people.|It was something you did.", None, "krohg_leiv_1893_tall", (2100, 500, 3500, 2989), "full"),
        ("In Old Norse, a víkingr left home by sea|with a crew, often to raid.", "In Old Norse, a veekinger left home by sea with a crew, often to raid.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("One rune stone remembers a man|who died in the north on a viking raid.", None, "arbo_hervor_1880", (0, 0, 2400, 1511), "fit", "stamp:VÄSTRA STRÖ · c. 1000"),
        ("If you stayed home on the farm,|you were not a viking.", None, "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("Calling them all Vikings|is a modern habit.", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit"),
    ], end=("krohg_leiv_1893", (0, 0, 3840, 2552))),
    # 2 Jan main - Ep. 18 (Gylfaginning 51)
    "ep18": dict(label="EP. 18", seed=174, bpm=60, music=("../audio/before-the-end-begins.mp3", 15.0),
        end_text=("Follow the saga.", "Episode 19, tomorrow."), scenes=[
        ("Today, a wolf|swallows Odin.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("This is episode 18.|Tomorrow, the world burns.", None, "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
        ("The sea floods the land. On it floats Naglfar,|a ship made of dead men's nails.", "The sea floods the land. On it floats Nagl-far, a ship made of dead men's nails.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("Fenrir runs with his mouth open.|One jaw on the earth, the other against the sky.", "Fenreer runs with his mouth open. One jaw on the earth, the other against the sky.", "pogany_children_of_loki_1920", (0, 0, 1400, 1326), "fit"),
        ("The fire giant Surtr rides in front.|The rainbow bridge breaks under them.", "The fire giant Soorter rides in front. The rainbow bridge breaks under them.", "doepler_ragnarok_1905", (400, 0, 2400, 1300), "fit"),
        ("Heimdall blows his horn|and wakes the gods.", "Hame-dahl blows his horn and wakes the gods.", "doepler_heimdall_1905", (0, 0, 2400, 2183), "fit"),
        ("Odin puts on a gold helmet, takes his spear,|and rides straight at the wolf.", None, "froelich_odin_ravens_1895", (0, 0, 1328, 1152), "fit"),
        ("Thor cannot help him.|He is fighting the World Serpent.", None, "doepler_thor_serpent_1905", (0, 0, 2400, 1272), "fit"),
        ("The wolf swallows Odin.|That is his end.", None, "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("Would you walk into a fight|you knew you would lose?", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    # 3 Jan main - Ep. 19 (Gylfaginning 51)
    "ep19": dict(label="EP. 19", seed=175, bpm=60, music=("../audio/thunder-of-the-gods.mp3", 20.0),
        end_text=("Follow the saga.", "Episode 20, Wednesday."), scenes=[
        ("Thor kills the World Serpent.|Nine steps later, he is dead.", None, "doepler_thor_serpent_1905_tall", (1500, 220, 2400, 1820), "full"),
        ("This is episode 19.|On Wednesday, the world comes back.", None, "doepler_thor_serpent_1905", (0, 0, 2400, 1272), "fit"),
        ("The serpent had blown its venom on him.|Nine steps was as far as he got.", None, "doepler_thor_serpent_1905", (500, 0, 1900, 1100), "fit"),
        ("Odin's son Vídar puts a foot in Fenrir's mouth|and tears his jaws apart.", "Odin's son Vee-dar puts a foot in Fenreer's mouth and tears his jaws apart.", "bauer_tyr_fenrir_1911", (0, 1250, 2058, 2200), "fit"),
        ("Týr fights the hound Garm.|They kill each other.", "Teer fights the hound Garm. They kill each other.", "bauer_tyr_fenrir_1911", (1150, 1200, 2058, 2200), "fit"),
        ("Loki fights Heimdall.|They kill each other too.", "Loki fights Hame-dahl. They kill each other too.", "doepler_heimdall_1905", (0, 0, 2400, 2183), "fit"),
        ("Freyr falls to Surtr.|He had given his sword away.", "Frayr falls to Soorter. He had given his sword away.", "arbo_hervor_1880", (0, 0, 2400, 1511), "fit"),
        ("Then Surtr throws fire over the earth,|and burns the whole world.", "Then Soorter throws fire over the earth, and burns the whole world.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
        ("Whose death|hits you the hardest?", None, "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    # 4 Jan main - REAL VIKINGS: Oseberg (834)
    "oseberg": dict(series="REAL VIKINGS", label="OSEBERG", seed=176, bpm=60, music=("../audio/nine-days-below.mp3", 25.0),
        end_text=("Comment which Viking", "comes next."), scenes=[
        ("Two women were buried in a ship.|Nobody knows who they were.", None, "rasmussen_greenland_1875_tall", (560, 500, 1560, 2277), "full"),
        ("They were laid in one bed on board,|in the year 834, in Norway.", "They were laid in one bed on board, in the year eight thirty-four, in Norway.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit", "stamp:OSEBERG · 834"),
        ("One was maybe eighty.|The other was about fifty.", None, "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("They got four sledges,|a carved wagon and fourteen horses.", None, "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("Robbers opened the grave long ago.|No gold or silver was left.", None, "rantzau_jelling_1591", (0, 0, 1348, 805), "fit"),
        ("A queen? A priestess?|The grave does not say.", None, "dollman_frigg_1909", (0, 0, 2751, 1868), "fit"),
    ], end=("rasmussen_greenland_1875", (0, 0, 2735, 1721))),
    # 5 Jan main - SHOW vs SAGAS 5: worthy (Journey into Mystery 83, 1962; Thrymskvida; Gylfaginning 53)
    "worthy": dict(series="SHOW vs SAGAS", label="MARVEL", seed=177, bpm=64, music=("../audio/thunder-of-the-gods.mp3", 0.0),
        end_text=("Marvel or myth:", "which hammer wins?"), scenes=[
        ("Only the worthy can lift Thor's hammer?|In the myth, a giant stole it.", None, "winge_thor_giants_1872_tall", (350, 262, 1050, 1506), "full"),
        ("In his first Marvel comic, from 1962,|the rule is written on the hammer.", "In his first Marvel comic, from nineteen sixty-two, the rule is written on the hammer.", "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("In the old poem, Thor wakes up|and his hammer is gone.", None, "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
        ("The giant Thrym has buried it|eight miles under the earth.", "The giant Thrim has buried it eight miles under the earth.", "huard_skrymir_thor", (150, 200, 1500, 2300), "fit"),
        ("Thor gets it back|dressed as a bride.", None, "smith_thor_bride_1902", (0, 0, 1280, 2084), "fit"),
        ("Nobody in the poem asks|who is worthy.", None, "smith_third_gift_hammer_1902", (180, 1000, 1300, 1800), "fit"),
    ], end=("winge_thor_giants_1872", (0, 0, 1280, 1851))),
    # ---- shorts de las 21:00 ----
    "logi": dict(series="NORSE MYTHS", label="LOKI", seed=178, bpm=62, music=("../audio/hall-of-illusions.mp3", 10.0),
        end_text=("Fair contest", "or cheating?"), end_say="Fair contest, or cheating?", scenes=[
        ("Loki lost an eating contest|to fire.", None, "smith_third_gift_hammer_1902", (380, 250, 1180, 1672), "full"),
        ("In a giant's hall, they filled|a long trough with meat.", None, "huard_skrymir_thor", (150, 200, 1500, 2300), "fit"),
        ("Loki started at one end,|a man called Logi at the other.", "Loki started at one end, a man called Loyi at the other.", "smith_skrymir_1902", (0, 0, 1280, 2080), "fit"),
        ("They met in the middle. Loki had eaten all the meat.|Logi ate the meat, the bones and the trough.", "They met in the middle. Loki had eaten all the meat. Loyi ate the meat, the bones and the trough.", "smith_third_gift_hammer_1902", (0, 0, 1462, 2400), "fit"),
        ("Later the giant told them the trick.|Logi was wildfire.", "Later the giant told them the trick. Loyi was wildfire.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
    ], end=("doepler_ragnarok_1905", (0, 0, 2400, 1895))),
    "einherjar": dict(series="NORSE MYTHS", label="VALHALLA", seed=179, bpm=62, music=("../audio/odins-sacrifice.mp3", 20.0),
        end_text=("Heaven", "or hell?"), end_say="Heaven, or hell?", scenes=[
        ("In Valhalla, you fight|to the death every day.", None, "arbo_valkyrie_1869_tall", (290, 145, 1415, 2145), "full"),
        ("Odin's chosen dead put on their armor,|go out and cut each other down.", None, "arbo_hervor_1880", (0, 0, 2400, 1511), "fit"),
        ("It is not a punishment.|Snorri calls it their sport.", None, "arbo_hervor_1880", (900, 200, 2400, 1300), "fit"),
        ("Then they ride home|and sit down to drink together.", None, "arbo_valkyrie_1869", (0, 0, 1704, 2088), "fit"),
        ("Dinner is the same boar every day.|By evening it is whole again.", None, "smith_third_gift_hammer_1902", (180, 1720, 830, 2160), "fit"),
    ], end=("arbo_valkyrie_1869", (0, 0, 1704, 2088))),
    "idunn": dict(series="NORSE MYTHS", label="IÐUNN", seed=180, bpm=60, music=("../audio/the-bride-in-thunder_inst.mp3", 20.0),
        end_text=("What age would you", "stay forever?"), scenes=[
        ("The Norse gods|grow old.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("What makes them young again|is a box of apples.", None, "dollman_frigg_1909", (0, 0, 2751, 1868), "fit"),
        ("The goddess Idunn keeps it.|When they feel old, they take a bite.", "The goddess Ee-thoon keeps it. When they feel old, they take a bite.", "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("So every god, even Odin,|depends on one woman and her box.", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("It will work|until Ragnarök.", "It will work until Ragnarok.", "doepler_ragnarok_1905", (0, 0, 2400, 1895), "fit"),
    ], end=("dollman_frigg_1909", (0, 0, 2751, 1868))),
    "whetstone": dict(series="NORSE MYTHS", label="THOR", seed=181, bpm=62, music=("../audio/thunder-of-the-gods_inst.mp3", 20.0),
        end_text=("What news would make", "you forget everything?"), scenes=[
        ("Thor has a stone|stuck in his head.", None, "winge_thor_giants_1872_tall", (350, 262, 1050, 1506), "full"),
        ("He fought the giant Hrungnir.|Hammer and whetstone hit each other in the air.", "He fought the giant Hroong-neer. Hammer and whetstone hit each other in the air.", "winge_thor_giants_1872", (0, 0, 1280, 1851), "fit"),
        ("The whetstone broke,|and one piece went into Thor's head.", None, "winge_thor_giants_1872", (400, 0, 1000, 600), "fit"),
        ("A woman called Gróa was singing it loose.|Thor told her that her husband was coming home.", "A woman called Groh-ah was singing it loose. Thor told her that her husband was coming home.", "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("She was so happy that she forgot the spell.|The stone is still there.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
    ], end=("winge_thor_giants_1872", (0, 0, 1280, 1851))),
    "havamal68": dict(series="HÁVAMÁL", label="68", seed=182, bpm=58, music=("../audio/odins-sacrifice.mp3", 10.0),
        end_text=("What would be", "on your list?"), scenes=[
        ("Odin's list of the best things|you can have.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full"),
        ("Fire for men|is the fairest gift,", None, "smith_third_gift_hammer_1902", (350, 0, 1250, 1300), "fit"),
        ("and power|to see the sun;", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit"),
        ("health as well,|if a man may have it,", None, "rosen_odin_wanderer_1886", (0, 0, 1637, 2400), "fit"),
        ("and a life|not stained with sin.", None, "froelich_thyre_1855", (0, 0, 1957, 1106), "fit"),
        ("No gold on it.|No weapons either.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    "hagalaz": dict(series="RUNE  9 / 24", label="HAGALAZ", seed=183, bpm=60, music=("../audio/hall-of-illusions_inst.mp3", 10.0),
        end_text=("Grain or sickness:", "which one fits?"), scenes=[
        ("This rune|means hail.", None, "rosen_odin_wanderer_1886_tall", (650, 640, 1550, 2240), "full", None),
        ("Rune 9 of 24: Hagalaz,|the sound H.", "Rune nine of twenty-four: Hah-gah-lahz, the sound H.", "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit", "rune:hagalaz"),
        ("Old English poem: Hail|is the whitest of grain.", None, "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("It is whirled from the vault of heaven,|and then it melts into water.", None, "krohg_leiv_1893", (0, 0, 3840, 2552), "fit"),
        ("The Icelandic poem calls it|the sickness of serpents.", None, "doepler_thor_serpent_1905", (0, 0, 1500, 1272), "fit", "rune:hagalaz"),
    ], end=("rosen_odin_wanderer_1886", (0, 0, 1637, 2400))),
    # Collab with @Nick_Wonder_Worker (Saint Nicholas) - MYTH vs HISTORY. Hay in the shoe: Tuinman, 1720s; dowries: Vita per Michaelem (9th c.); sleigh: The Children's Friend III (1821).
    "santa": dict(series="MYTH vs HISTORY", label="SANTA CLAUS", seed=190, bpm=62, music=("../audio/nine-days-below.mp3", 0.0),
        end_text=("Team Odin", "or team Nicholas?"), scenes=[
        ("Is Santa really Odin?|The old sources say no.", None, "nast_santa_1881_tall", (330, 480, 1650, 2826), "full"),
        ("The internet says children left hay|for Odin's horse and got gifts.", None, "rosen_odin_wanderer_1886", (300, 450, 1300, 1350), "fit"),
        ("No medieval Norse text|says that.", None, "froelich_odin_ravens_1895", (0, 0, 1328, 1152), "fit"),
        ("Hay in the shoe is Dutch, from the 1700s,|for Saint Nicholas's horse.", "Hay in the shoe is Dutch, from the seventeen hundreds, for Saint Nicholas's horse.", "steen_nicholas_1665", (450, 850, 2100, 2500), "fit"),
        ("Nicholas was a bishop in Myra,|in today's Turkey.", "Nicholas was a bishop in My-ra, in today's Turkey.", "gentile_nicholas_dowry_1425", (0, 130, 900, 1030), "fit", "stamp:MYRA · 4TH CENTURY"),
        ("Legend says he threw gold through a window|for three poor sisters.", None, "gentile_nicholas_dowry_1425", (0, 100, 2024, 2035), "fit"),
        ("In New York, the Dutch Sinterklaas|became Santa Claus.", "In New York, the Dutch Sinter-klahss became Santa Claus.", "santeclaus_1821", (0, 550, 1500, 1500), "fit", "stamp:NEW YORK · 1821"),
    ], end=("nast_santa_1881", (0, 0, 1860, 2560))),
    # 1 Jan main - MYTH vs HISTORY: Volund (Volundarkvida 17, 24-26, 31, 40; Bellows 1923). A follower brought it up under "skulls". No picture here shows Volund.
    "volund": dict(series="MYTH vs HISTORY", label="SKULL CUPS", seed=186, bpm=62, music=("../audio/forge-of-svartalfheim_inst.mp3", 20.0),
        end_text=("Justice,", "or monster?"), end_say="Justice, or monster?", scenes=[
        ("This smith made cups|from the skulls of two princes.", None, "rackham_buzzing_fly_1901", (230, 640, 1030, 2062), "full"),
        ("His name was Völund. A king took him captive|and had his hamstrings cut.", "His name was Vur-lund. A king took him captive, and had his hamstrings cut.", "rackham_buzzing_fly_1901", (0, 1000, 1600, 2202), "fit"),
        ("He was left on an island,|to make treasure for the king.", None, "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("The king's two sons came to see the gold.|They never went home.", None, "smith_third_gift_hammer_1902", (0, 850, 1462, 2000), "fit"),
        ("He set their skulls in silver|and sent them to their father.", None, "engels_odin_mimir_well_1903", (0, 900, 1250, 2200), "fit"),
        ("Their eyes became gems for the queen.|Their teeth, a brooch for the princess.", None, "dollman_frigg_1909", (600, 0, 2000, 1000), "fit"),
        ("Then Völund rose into the air, laughing,|and told the king what he had done.", "Then Vur-lund rose into the air, laughing, and told the king what he had done.", "froelich_odin_ravens_1895", (0, 0, 1328, 1152), "fit"),
    ], end=("rackham_buzzing_fly_1901", (0, 0, 1600, 2202))),
    "toe": dict(series="NORSE MYTHS", label="THOR", seed=184, bpm=60, music=("../audio/nine-days-below.mp3", 0.0),
        end_text=("Which star", "would you pick?"), scenes=[
        ("One of the stars|is a frozen toe.", None, "dollman_frigg_1909_tall", (550, 15, 1506, 1715), "full"),
        ("Thor waded through icy rivers|with a man called Aurvandil in a basket on his back.", "Thor waded through icy rivers with a man called Owr-vandil in a basket on his back.", "rasmussen_greenland_1875", (0, 0, 2735, 1721), "fit"),
        ("One toe stuck out,|and it froze.", None, "krohg_leiv_1893", (800, 900, 2700, 2552), "fit"),
        ("Thor broke it off|and threw it into the sky.", None, "winge_thor_giants_1872", (250, 0, 1050, 1000), "fit"),
        ("It became a star, Aurvandil's Toe.|Nobody knows which one it is.", "It became a star, Owr-vandil's Toe. Nobody knows which one it is.", "bagge_yggdrasil_1847", (100, 0, 2050, 2400), "fit"),
    ], end=("dollman_frigg_1909", (0, 0, 2751, 1868))),
}

# ---------------- pictures ----------------
_cache = {}
def _src(name):
    if name not in _cache:
        _cache[name] = Image.open(os.path.join(IMG, name + ".jpg")).convert("RGB")
    return _cache[name]

def _grade(im):
    return Image.fromarray(hook.grade(np.asarray(im, np.float32) / 255.0))

def _cover(im, w, h):
    """Scale and centre-crop im to exactly w x h."""
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * s + 0.5)), max(h, int(im.height * s + 0.5))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def _box916(src, box):
    """Widen/heighten box to 9:16 around its centre, staying inside the picture."""
    x0, y0, x1, y1 = box
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h > W / H:
        h = w * H / W
    else:
        w = h * W / H
    k = min(1.0, src.width / w, src.height / h)
    w, h = w * k, h * k
    cx = min(max(cx, w / 2), src.width - w / 2)
    cy = min(max(cy, h / 2), src.height - h / 2)
    return (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))

Z = 1.07   # slow push-in over each shot
OPEN_CUT = 0.7   # opening test B: first shot length (s)

class Shot:
    def __init__(self, image, box, mode, z=None):
        src = _src(image)
        self.mode = mode
        Z = z or globals()["Z"]
        self.Z = Z
        if mode == "full":
            self.big = _grade(_cover(src.crop(_box916(src, box)), int(W * Z), int(H * Z)))
        else:
            crop = src.crop(box)
            bg = _cover(crop, int(W * Z), int(H * Z)).filter(ImageFilter.GaussianBlur(40))
            bg = Image.eval(_grade(bg), lambda v: int(v * 0.42))
            s = min(FW / crop.width, FH / crop.height)
            fw, fh = int(crop.width * s), int(crop.height * s)
            fg = _grade(crop.resize((int(fw * Z), int(fh * Z)), Image.LANCZOS))
            yy, xx = np.mgrid[0:fg.height, 0:fg.width].astype(np.float32)
            e = np.minimum(np.minimum(xx, fg.width - 1 - xx) / (fg.width * 0.07),
                           np.minimum(yy, fg.height - 1 - yy) / (fg.height * 0.07))
            mask = Image.fromarray((np.clip(e, 0, 1) ** 1.5 * 255).astype(np.uint8))
            self.bg, self.fg, self.mask, self.fsize = bg, fg, mask, (fw, fh)

    def frame(self, k):
        """k = 0..1 progress through the shot."""
        Z = self.Z
        z = 1 + (Z - 1) * k                                                       # pushes in
        if self.mode == "full":
            cw, ch = self.big.width / (Z / z), self.big.height / (Z / z)
            x, y = (self.big.width - cw) / 2, (self.big.height - ch) / 2
            return self.big.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
        bw, bh = self.bg.width / (Z / z), self.bg.height / (Z / z)
        x, y = (self.bg.width - bw) / 2, (self.bg.height - bh) / 2
        img = self.bg.crop((int(x), int(y), int(x + bw), int(y + bh))).resize((W, H), Image.BILINEAR).convert("RGBA")
        fw, fh = self.fsize
        cw, ch = self.fg.width / (Z / z), self.fg.height / (Z / z)
        x, y = (self.fg.width - cw) / 2, (self.fg.height - ch) / 2
        box = (int(x), int(y), int(x + cw), int(y + ch))
        fg = self.fg.crop(box).resize((fw, fh), Image.BILINEAR).convert("RGBA")
        fg.putalpha(self.mask.resize((fw, fh), Image.BILINEAR))
        img.alpha_composite(fg, (int(W / 2 - fw / 2), int(FCY - fh / 2)))
        return img

# dark band behind the text at the top
_ys = np.arange(H)[:, None].astype(np.float32)
def _band(peak, flat, fade):
    """Dark band behind the text: full strength down to y=flat, then fading out by y=fade."""
    a = np.zeros((H, W, 4), np.uint8)
    k = np.clip((fade - _ys) / (fade - flat), 0, 1) ** 1.3
    a[..., 3] = np.repeat(k * peak, W, axis=1).astype(np.uint8)
    return Image.fromarray(a, "RGBA")
BAND = _band(215, 380, 760)
HOOK_BAND = _band(235, 580, 980)   # line engravings are light: the hook needs a solid dark top

def runes_overlay(img, k):
    """The runes he took up: five staves carved one after another along the bottom of the picture."""
    names = ["fehu", "uruz", "thurisaz", "ansuz", "raidho"]
    for i, r in enumerate(names):
        nr.draw_rune(img, r, 150 + i * 165, 1560, 120, 190, (k * 1.6 - i * 0.12) * 1.4)

def stamp_overlay(img, text, k):
    """Place/date stamp (REAL VIKINGS, MYTH vs HISTORY), e.g. "JELLING · c. 965": small caps in gold low on the picture."""
    op = max(0.0, min(1.0, (k - 0.05) / 0.12))
    if op <= 0:
        return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = nr.font("title", 46)
    bb = d.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - w) / 2, 1640
    d.rectangle([x - 34, y - 22, x + w + 34, y + h + 30], fill=(10, 10, 14, int(170 * op)), outline=GOLD + (int(200 * op),), width=2)
    d.text((x - bb[0], y - bb[1]), text, font=f, fill=GOLD + (int(255 * op),))
    img.alpha_composite(lay)

def rune_overlay(img, rune, k):
    """One big rune carved in over the lower picture (RUNE n/24 shorts)."""
    nr.draw_rune(img, rune, W / 2 - 110, 1330, 220, 380, min(1.0, k * 2.2), width=22)

def wrap(text, col):
    """One line if it fits at 70-58 px; otherwise two balanced lines at 64 px."""
    d = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    wd = lambda t, sz: nr.line_size(d, B(t, sz, col))[0]
    for size in (70, 66, 62, 58):
        if wd(text, size) <= 980:
            return [B(text, size, col)]
    ws = text.split()
    i = min(range(1, len(ws)), key=lambda i: max(wd(" ".join(ws[:i]), 64), wd(" ".join(ws[i:]), 64)))
    return [B(" ".join(ws[:i]), 64, col), B(" ".join(ws[i:]), 64, col)]

def lines_for(display):
    parts = display.split("|")
    return wrap(parts[0], LIGHT) + sum((wrap(p, GOLD) for p in parts[1:]), [])

def hook_lines(display):
    d = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    parts = display.split("|")
    return hook.fit(parts[0], LIGHT, d) + sum((hook.fit(p, GOLD, d) for p in parts[1:]), [])

def build(name):
    cfg = SHORTS[name]
    scenes = [dict(display=s[0], say=s[1] or s[0].replace("|", " "), image=s[2], box=s[3], mode=s[4],
                   extra=s[5] if len(s) > 5 else None) for s in cfg["scenes"]]
    end_img, end_box = cfg["end"]
    end_lines = cfg.get("end_text", ("Full episode", "on the profile."))
    end_say = " ".join(end_lines)
    scenes.append(dict(display=end_say, say=cfg.get("end_say", end_say), image=end_img, box=end_box, mode="fit", extra=None))
    # timeline = the narration itself (lead/tail kept short: a short has no room for pauses)
    lead, tail = 0.15, 0.30
    t, segs = 0.0, []
    for s in scenes:
        n = len(narrate.speak(s["say"])) / narrate.SR
        s["a"], s["b"] = t, t + lead + n + tail
        segs.append((s["a"], s["b"], s["say"]))
        t = s["b"]
    dur = t + 0.6
    for s in scenes:
        s["shot"] = Shot(s["image"], s["box"], s["mode"])
    cards = []
    for s in scenes[1:]:
        c = Card(s["a"] + 0.02, s["b"] + 0.25, TEXT_Y, lines_for(s["display"]), gap=12)
        if s is scenes[-1]:
            c = Card(s["a"] + 0.02, dur, TEXT_Y, [T(end_lines[0], 76, LIGHT), T(end_lines[1], 76, GOLD)], gap=10)
        cards.append(c)
    hk = hook_lines(scenes[0]["display"])
    # TikTok opening test (13 Dec): version B opens on a tight crop of the action with a fast push-in,
    # then hard-cuts to the normal hook shot at OPEN_CUT. Text, voice, length and the rest stay identical.
    ob = cfg.get("open_b") if os.environ.get("NR_OPEN_B") else None
    ob_shot = Shot(*ob, z=1.22) if ob else None
    label = nr.Label(cfg.get("series", "THE NORSE SAGA"), cfg["label"])
    h_end = scenes[0]["b"]

    def frame(img, t):
        i = max(j for j, s in enumerate(scenes) if s["a"] <= t or j == 0)
        s = scenes[i]
        span = (s["b"] - s["a"]) if i < len(scenes) - 1 else (dur - s["a"])
        cur = s["shot"].frame(min(1.0, (t - s["a"]) / (span + XF)))
        if i == 0 and ob_shot is not None and t < OPEN_CUT:
            cur = ob_shot.frame(max(0.0, 1.0 - t / OPEN_CUT))   # fast push-in toward the action
        if i > 0 and t < s["a"] + XF:
            p = scenes[i - 1]
            prev = p["shot"].frame(1.0)
            cur = Image.blend(prev, cur, ease((t - s["a"]) / XF))
        img.paste(cur)
        if i == 0:
            img.alpha_composite(HOOK_BAND)
            nr.draw_lines(img, hk, 250 - 18 * (1 - min(1.0, t / 0.12)), 1.0, gap=10)
        else:
            k = ease((t - s["a"]) / XF) if i == 1 else 1.0
            img.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), BAND, k) if k < 1 else BAND)
            label.draw(img, t - h_end, dur - h_end)
            kk = (t - s["a"]) / (s["b"] - s["a"])
            if s["extra"] == "runes":
                runes_overlay(img, kk)
            elif s["extra"] and s["extra"].startswith("stamp:"):
                stamp_overlay(img, s["extra"][6:], kk)
            elif s["extra"] and s["extra"].startswith("rune:"):
                rune_overlay(img, s["extra"][5:], kk)
        for c in cards:
            c.draw(img, t)
    return cfg, segs, dur, frame, cards

def render(name, out):
    cfg, segs, dur, frame, cards = build(name)
    new_dur, warp, track = narrate.plan(segs, dur, lead=0.15, tail=0.30)
    narrate.attach_captions(cards)
    silent = os.path.splitext(out)[0] + ".music.mp4"
    music, start = cfg["music"] or (None, 0.0)
    nr.render(silent, new_dur, lambda img, t: frame(img, warp(t)), seed=cfg["seed"], bpm=cfg["bpm"],
              music=music, music_start=start)
    narrate.mix_voice(silent, track, out)
    os.remove(silent)
    return new_dur

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    if len(sys.argv) > 3 and sys.argv[3] == "stills":
        cfg, segs, dur, frame, cards = build(name)
        os.makedirs(out, exist_ok=True)
        for k, (a, b, _) in enumerate(segs):
            nr.still(os.path.join(out, f"{name}_{k}.png"), (a + b) / 2, frame, seed=cfg["seed"])
        print(round(dur, 2))
    else:
        print(out, round(render(name, out), 2))
