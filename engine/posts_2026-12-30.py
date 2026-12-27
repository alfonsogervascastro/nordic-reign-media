"""Metricool `info` for The Norse Saga Ep. 17 (Instagram only, Wed 30 Dec 2026, 18:00). Approved by Alfonso on 23 Dec."""
import json, re, sys
RAW = f"https://raw.githubusercontent.com/alfonsogervascastro/nordic-reign-media/{sys.argv[1] if len(sys.argv) > 1 else 'main'}/2026-12/"
TEXT = """One day, the wolf catches the sun. But first comes Fimbulwinter: snow from every side, hard frost, sharp winds, and three winters in a row with no summer between them. The whole world is at war. Brothers kill each other for greed, and no father spares his son. Then one wolf swallows the sun and the other takes the moon. The stars vanish. Mountains fall. Every chain breaks, and Fenrir runs free.

The Norse Saga, episode 17. Start from the prologue on the profile. Episode 18 on Saturday: the giants march.

Who do you want by your fire?

Source: Prose Edda, Gylfaginning 51 (trans. A. G. Brodeur, 1916). Art: Willy Pogány (1920) and John Bauer (1911), sun and moon added; Georg von Rosen (1886); Mårten Eskil Winge (1863, 1872); Carl Rasmussen (1875); Christian Krohg (1893); Peter Nicolai Arbo (1880); Arthur Rackham (1901); Emil Doepler (c. 1905). Soundtrack: Before the End Begins by Nordic Reign.

#norsemythology #thenorsesaga #fenrir #ragnarok #vikings"""
assert len(re.findall(r"#\w+", TEXT)) == 5 and len(TEXT) <= 2200 and not re.search(r"\b(we|our|us)\b|—", TEXT, re.I)
print(json.dumps(dict(autoPublish=True, draft=False, shortener=False, publicationDate=dict(dateTime="2026-12-30T18:00:00", timezone="Europe/Madrid"), providers=[dict(network="instagram")], text=TEXT,
    media=[RAW + "2026-12-30_saga_ep17_fimbulwinter_ig_cine.mp4"], videoThumbnailUrl=RAW + "covers/2026-12-30_cover.jpg", instagramData=dict(type="REEL", showReelOnFeed=True, isAiGenerated=True),
    firstCommentText="Lose the sun or lose the moon? Pick one. Episode 18 drops on Saturday, and the whole saga is on the profile."), ensure_ascii=False))
