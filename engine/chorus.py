"""CHORUS CLIP, any song: real footage, two story cards, then the chorus word by word (times from lyrics/<slug>.json).
Generalised from chorus_born.py. One entry per song in SONGS; footage and full songs are never in the repo.

Usage: python3 chorus.py <chains|hall> <stock dir> <out.mp4> <song.wav> [stills]
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
import nr
from nr import Card, T, B, GOLD, LIGHT, MIST, W, H, FPS, window, ease

# segs: (file, source start, source dur, speed, crop centre x 0-1, clip start, stabilise). Steady shots only (Alfonso, 25 Nov).
SONGS = {
    "chains": dict(song="chains-beneath-the-mountain", t0=94.0, dur=29.6, chorus=98.0, title="Chains Beneath the Mountain",
                   # Gylfaginning 50
                   story=[(["They tied Loki down", "with his son's guts."], -1.0, 1.95), (["The guts turned", "to iron."], 2.1, 3.75)],
                   segs=[]),
    "hall": dict(song="hall-of-illusions", t0=105.0, dur=28.4, chorus=109.9, title="Hall of Illusions",
                 # Gylfaginning 46-47
                 story=[(["Thor lost a fight", "to an old woman."], -1.0, 2.3), (["Her name", "was Old Age."], 2.5, 4.6)],
                 segs=[
                     ("lofoten_4K_film_CCBY3.webm", 195.6, 5.4, 1.0, 0.45, 0.0, False),    # waves on dark boulders
                     ("lofoten_4K_film_CCBY3.webm", 128.8, 6.4, 1.0, 0.45, 4.7, False),    # "not what it seemed": mountains mirrored in the water
                     ("misty_river_CC0.webm", 4.0, 7.8, 1.0, 0.83, 10.3, False),           # "every dream": mist
                     ("lofoten_4K_film_CCBY3.webm", 184.0, 6.2, 1.0, 0.56, 17.2, False),   # "time remains": dusk beach
                     ("bonfire_sevenans_CCBY4.webm", 150.0, 7.8, 1.0, 0.50, 22.4, False),  # "Fire"
                 ]),
}
S = SONGS[sys.argv[1]]
SONG, T0, DUR, SEGS = S["song"], S["t0"], S["dur"], S["segs"]
CHORUS = S["chorus"] - T0
END = DUR - 2.4            # closing card
BG_END = DUR + 1.0
XF = 0.4

def prep(stock, seg, out):
    """One segment as a 1080x1920 clip; handheld ones stabilised with a slow, smooth drift."""
    f, ss, sd, sp, cx, _, stab = seg
    pre = (f"setpts=PTS/{sp},fps={FPS},scale=-2:{H},"
           f"crop='min(iw,{int(W * 1.3)})':{H}:'min(max(iw*{cx}-{int(W * 1.3)}/2,0),iw-min(iw,{int(W * 1.3)}))':0")
    post = f"crop={W}:{H},setsar=1,format=yuv420p"
    src = ["-ss", str(ss), "-t", str(sd), "-i", os.path.join(stock, f)]
    if stab:
        trf = out + ".trf"
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error"] + src +
                       ["-vf", pre + f",vidstabdetect=shakiness=8:accuracy=15:result={trf}", "-f", "null", "-"], check=True)
        pre += f",vidstabtransform=input={trf}:smoothing=60:optzoom=1:zoomspeed=0.1:interpol=bicubic"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error"] + src + ["-vf", pre + "," + post, "-an",
                    "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", out], check=True)
    return sd / sp

def build_bg(stock, out):
    """One background video from the segments, crossfaded."""
    files, durs = [], []
    for i, seg in enumerate(SEGS):
        p = f"{out}.seg{i}.mp4"
        durs.append(prep(stock, seg, p)); files.append(p)
    ins = sum((["-i", p] for p in files), [])
    fc, last = [], "[0:v]"
    for i in range(1, len(SEGS)):
        off = SEGS[i][5]
        assert SEGS[i - 1][5] + durs[i - 1] >= off + XF, (i, SEGS[i - 1][5] + durs[i - 1], off + XF)
        fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={XF}:offset={off}[x{i}]")
        last = f"[x{i}]"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error"] + ins + ["-filter_complex", ";".join(fc), "-map", last,
                    "-an", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", out], check=True)
    for p in files:
        os.remove(p)
        if os.path.exists(p + ".trf"):
            os.remove(p + ".trf")

class BG:
    """Reads the background video frame by frame (frames are asked for in order)."""
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.i, self.last = -1, None
    def get(self, idx):
        while self.i < idx:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                return None if self.last is None else self.last
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            self.i += 1
        return self.last

def grade(a):
    """Half brand grade (shadow blue / candle gold) so the footage sits with the paintings."""
    f = a.astype(np.float32) / 255
    lum = (0.3 * f[..., 0] + 0.59 * f[..., 1] + 0.11 * f[..., 2])[..., None]
    lum = np.clip(lum, 0, 1) ** 1.05
    shadow = np.array([16, 22, 32], np.float32) / 255
    light = np.array([240, 214, 170], np.float32) / 255
    out = ((shadow * (1 - lum) + light * lum) * 0.5 + f * 0.5) * 0.60   # snow is bright: darker so the text reads
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

# darker band in the middle so the text always reads
_y = np.arange(H)[:, None].astype(np.float32)
_band = np.exp(-((_y - 1060) / 460) ** 2) * 165
SHADE = np.zeros((H, W, 4), np.uint8); SHADE[..., 3] = np.repeat(_band, W, axis=1).astype(np.uint8)
SHADE = Image.fromarray(SHADE, "RGBA")

def fit(words, size=66, maxw=960):
    """One line if it fits, else two balanced lines."""
    d = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    wd = lambda ws: nr.line_size(d, T(" ".join(ws), size, LIGHT))[0]
    if wd(words) <= maxw:
        return [T(" ".join(words), size, LIGHT)]
    i = min(range(1, len(words)), key=lambda i: max(wd(words[:i]), wd(words[i:])))
    return [T(" ".join(words[:i]), size, LIGHT), T(" ".join(words[i:]), size, LIGHT)]

def lyric_cards():
    d = json.load(open(f"lyrics/{SONG}.json"))
    rows = []
    for row in d["words"].replace("¶", "").split("\n"):
        ws = [(w.rsplit("@", 1)[0], float(w.rsplit("@", 1)[1]) - T0) for w in row.split() if "@" in w]
        if ws and CHORUS - 0.2 <= ws[0][1] <= END:
            rows.append(ws)
    cards = []
    for k, ws in enumerate(rows):
        a = ws[0][1] - 0.35
        b = rows[k + 1][0][1] - 0.15 if k + 1 < len(rows) else END + 0.3
        words = [w for w, _ in ws if w not in ("—", "-")]
        c = Card(a, b, 1180, fit(words))
        c.reveal = [t for w, t in ws if w not in ("—", "-")]
        cards.append(c)
    return cards

STORY = [Card(a, z, 900, [T(ls[0], 82), T(ls[1], 82, GOLD)]) for ls, a, z in S["story"]]
OUTRO = [Card(END, DUR, 860, [T(S["title"], 54 if len(S["title"]) > 20 else 66, GOLD), B("Nordic Reign · Before the End Begins", 44, LIGHT),
                              B("Full song: link in bio", 40, MIST)])]
LABEL = nr.Label("NORDIC REIGN", "SONG STORY")

def make_frame(bg):
    cards = STORY + lyric_cards() + OUTRO
    def frame(img, t):
        a = bg.get(int(round(t * FPS)))
        vis = window(t, -1.0, BG_END, 0.6)
        if a is not None and vis > 0:
            lay = Image.fromarray(grade(a)).convert("RGBA")
            if vis < 1:
                lay = Image.blend(img, lay, vis)
            img.paste(lay)
            img.alpha_composite(SHADE)
        if t >= 2.0:
            LABEL.draw(img, t - 2.0, DUR - 2.0)
        for c in cards:
            c.draw(img, t)
    return frame

if __name__ == "__main__":
    stock, out, song = sys.argv[2:5]
    bgv = os.path.splitext(out)[0] + ".bg.mp4"
    if not os.path.exists(bgv):
        build_bg(stock, bgv)
    if len(sys.argv) > 5:
        for s in [0.0, 3.0, CHORUS + 1.5, CHORUS + 7, CHORUS + 13, CHORUS + 19, DUR - 1]:
            nr.still(f"{os.path.splitext(out)[0]}_{s:04.1f}.png", s, make_frame(BG(bgv)))
    else:
        nr.render(out, DUR, make_frame(BG(bgv)), seed=17, music=song, music_start=T0)
