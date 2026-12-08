"""CHORUS CLIP — Born in the Dark (10 Dec 2026). Same build as chorus_lie.py.
Cards: Gylfaginning 34 (Fenrir raised among the gods; only Týr dared to feed him).
Footage: "Wolf b-roll footage", Yellowstone National Park (NPS), public domain, Wikimedia Commons (static trail cameras and tripod).
The old notes below are from chorus_lie.py.

The song is Loki's mind from the inside, not one myth: the cards quote Snorri's portrait of Loki (Prose Edda,
Gylfaginning 33): fair to look at, evil in temperament, very changeable in behaviour, cunning, a trick for everything.
Song: the FULL song (C:\\Nordic Reign\\mp3\\inside-the-lie.mp3, staged; never in the repo), chorus at 0:50.68.
Word times: lyrics/inside-the-lie.json (Suno aligned lyrics, full-song seconds).

Footage (Wikimedia Commons, C:\\Nordic Reign\\stock\\, not in the repo):
  - "Foggy day of hyrcanian forest of iran" (CC BY 3.0): slow gimbal shots, no cuts inside the parts used.
Credit it in the post text.

Usage: python3 chorus_lie.py <stock dir> <out.mp4> <song.mp3> [stills]
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
import nr
from nr import Card, T, B, GOLD, LIGHT, MIST, W, H, FPS, window, ease

SONG = "born-in-the-dark"
T0 = 146.0                 # clip starts here (full-song seconds)
DUR = 23.0
CHORUS = 152.88 - T0       # 6.9 s

# background footage: (file, source start, source dur, speed, crop centre x 0-1, clip start, stabilise)
# Only steady shots (tripod, slider or timelapse): Alfonso, 25 Nov, found the handheld Black Sea clip dizzying and soft.
# stabilise=True is still there for a handheld clip with no alternative.
SEGS = [
    ("wolf_broll_nps.webm", 24.8, 5.4, 1.0, 0.32, 0.0, False),          # trail camera: a wolf right in front of the lens
    ("wolf_broll_nps.webm", 94.3, 11.5, 1.0, 0.68, 5.4 - 0.4, False),   # a wolf in the dark pines, fixed camera
    ("wolf_broll_nps.webm", 62.0, 7.9, 1.0, 0.50, 5.4 + 11.5 - 0.8, False),  # wolves crossing a slope, tripod
]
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
        if ws and CHORUS - 0.2 <= ws[0][1] <= DUR:
            rows.append(ws)
    cards = []
    for k, ws in enumerate(rows):
        a = ws[0][1] - 0.35
        b = rows[k + 1][0][1] - 0.15 if k + 1 < len(rows) else 21.4
        words = [w for w, _ in ws if w not in ("—", "-")]
        c = Card(a, b, 1180, fit(words))
        c.reveal = [t for w, t in ws if w not in ("—", "-")]
        cards.append(c)
    return cards

# Alfonso, 1 Dec: the song is not one story, it is what it would be like inside Loki's mind. So the cards give
# Snorri's own portrait of Loki (Gylfaginning 33: "fríðr ok fagr sýnum, illr í skaplyndi, mjök fjölbreytinn at
# háttum ... vélar til allra hluta").
STORY = [
    Card(-1.0, 2.2, 900, [T("Loki's son grew up", 82), T("among the gods.", 82, GOLD)]),
    Card(2.4, 4.6, 930, [T("He grew bigger", 84), T("every day.", 84, GOLD)]),
    Card(4.8, CHORUS - 0.1, 930, [T("Only Týr dared", 84), T("to feed him.", 84, GOLD)]),
]
OUTRO = [
    Card(21.0, DUR, 860, [T("Born in the Dark", 66, GOLD), B("Nordic Reign · Before the End Begins", 44, LIGHT),
                          B("Full song: link in bio", 40, MIST)]),
]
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
    stock, out, song = sys.argv[1], sys.argv[2], sys.argv[3]
    bgv = os.path.splitext(out)[0] + ".bg.mp4"
    if not os.path.exists(bgv):
        build_bg(stock, bgv)
    if len(sys.argv) > 4 and sys.argv[4] == "stills":
        for s in [0.0, 3.5, 6.5, 9.5, 14.0, 17.0, 18.5, 22.0]:
            bg = BG(bgv)
            nr.still(f"stills/chorus_born_{s}.png", s, make_frame(bg))
    else:
        nr.render(out, DUR, make_frame(BG(bgv)), seed=17, music=song, music_start=T0)
