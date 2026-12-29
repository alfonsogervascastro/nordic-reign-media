"""Changes approved on 29 Dec 2026 to the week of 30 Dec - 5 Jan: prints one line per post, "<day> <hour> <network> <json>".
    python3 posts_2026-12-29c.py [<commit>]      base: posts_2026-12-30b.py"""
import importlib.util, json, sys
sp = importlib.util.spec_from_file_location("base", "posts_2026-12-30b.py"); b = importlib.util.module_from_spec(sp)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): sp.loader.exec_module(b)
S = b.S
b.T.update({
"volund": ("This smith made cups from the skulls of two princes. On Monday the skull cups were a mistranslation. In this poem, they are real. King Nidud took the smith Völund captive, had his hamstrings cut and left him on an island to make treasure. The king's two sons came to see the gold, and Völund killed them. He set their skulls in silver for the king. Their eyes became gems for the queen, and their teeth a brooch for the princess. Then he rose into the air, laughing, and told the king everything.\n\nThanks to the follower who brought him up in the comments.\n\nJustice, or monster?\n\nSource: Völundarkviða, Poetic Edda (trans. H. A. Bellows, 1923). Art, none of it shows Völund: Arthur Rackham (1901); Carl Rasmussen (1875); Elmer Boyd Smith (1902); Robert Engels (1903); John Charles Dollman (1909); Lorenz Frølich (1895). Soundtrack: Forge of Svartalfheim"+S, "#norsemythology #volund #waylandthesmith #vikings #poeticedda", b.MY, "The Smith Who Made Cups From Skulls", "This Smith Made Cups From the Skulls of Two Princes #shorts", ["norse mythology","volund","wayland the smith","poetic edda","vikings"]),
"ragnarok": ("Ragnarök, seen from above, the way Snorri tells it. 540 doors in Odin's hall, 800 warriors out of each: 432,000. It is the only number he gives. Of the frost giants he says \"all\", and of Hel's people too. Six gods have a named fight, and only Vidar is alive at the end.\n\nWhich fight would you watch from the front row?\n\nSource: Prose Edda, Gylfaginning 40, 51 and 53 (trans. A. G. Brodeur, 1916). Map and figures drawn with code. Soundtrack: Thunder of the Gods"+S, "#norsemythology #ragnarok #odin #thor #vikings", b.MY, "Ragnarök From Above: 432,000 Dead Warriors", "", []),
"paris": ("In 885, 700 Viking ships came for Paris. The city was an island with two bridges, and it said no. The numbers come from Abbo, a monk who was inside: 700 ships, 40,000 Vikings, 200 men-at-arms. Historians think he exaggerates. It ended with 700 pounds of silver, and with the Vikings dragging their ships over land.\n\nWould you have opened the bridges?\n\nSource: Abbo of Saint-Germain, on the siege of Paris, 885-886. Map and figures drawn with code. Soundtrack: Chains Beneath the Mountain"+S, "#vikings #paris #vikinghistory #medievalhistory #history", "#fyp #historytok #learnontiktok #mapsoftiktok #vikingtok", "700 Viking Ships Against Paris, 885", "", []),
"hild": ("This battle starts again every day. Hedinn took Hild, King Hogni's daughter. Hogni caught up with him on the island of Hoy, in Orkney. Hedinn offered gold for peace, but Hogni had already drawn Dáinsleif, a sword that must kill every time it is bared. At night, the fallen turn to stone. Hild wakes them with magic, and at dawn they fight again. So until Ragnarök.\n\nIs she saving them or punishing them?\n\nSource: Prose Edda, Skáldskaparmál (trans. A. G. Brodeur, 1916). Map and figures drawn with code. Soundtrack: Nine Days Below"+S, "#norsemythology #hild #vikings #orkney #norsemyths", b.MY, "The Viking Battle That Never Ends", "", []),
})
b.FC.update({"volund": "Justice or monster? Pick one. Which story from the Eddas should come next?", "whetstone": "What news would make you forget everything? " + b.MUSIC})
V, W = "2027-01-01_myth_volund", "shorts/2027-01-02_short_whetstone"
def out(day, hm, net, *a, cov=None, **k):
    d = b.info(day, hm, net, *a, **k)
    if cov:
        if k.get("story"): d["media"] = [b.RAW + f"2027-01/covers/{cov}_story.jpg"]
        else: d["videoThumbnailUrl"] = b.RAW + f"2027-01/covers/{cov}_cover.jpg"
    print(day, hm, net + ("-story" if k.get("story") else ""), json.dumps(d, ensure_ascii=False))
POSTS = [("2026-12-31", "21:00", "tiktok", "ragnarok", "shorts/2026-12-31_map_ragnarok"), ("2027-01-01", "16:00", "youtube", "volund", V), ("2027-01-01", "18:00", "instagram", "volund", V), ("2027-01-01", "18:00", "tiktok", "volund", V),
         ("2027-01-02", "21:00", "tiktok", "paris", "shorts/2027-01-02_map_paris"), ("2027-01-03", "21:00", "tiktok", "hild", "shorts/2027-01-03_map_hild"), ("2027-01-04", "18:00", "instagram", "whetstone", W), ("2027-01-04", "21:00", "youtube", "vikingjob", "2027-01-01_myth_viking")]
if __name__ == "__main__":
    for p in POSTS: out(*p, cover=p[2] == "instagram" or p[3] == "volund", cov="2027-01-04_ig" if p[3] == "whetstone" else None)
    out("2027-01-01", "18:30", "instagram", story=True); out("2027-01-04", "18:30", "instagram", story=True, cov="2027-01-04_ig")
