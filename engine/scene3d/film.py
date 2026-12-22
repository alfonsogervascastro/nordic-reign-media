"""Finishes fimbulvetr.py: fills the frames that were not rendered, adds falling snow, glow, captions, voice, wind and music.

    python3 film.py <frames dir> <out.mp4>                 whole film
    python3 film.py <frames dir> stills <out.jpg> 1.2 5 9  a few seconds, to check

Needs numpy, scipy, opencv, Pillow, ffmpeg and the narrator's model (see ../narrate.py).
"""
import os, sys, json, subprocess
from functools import lru_cache
import numpy as np, cv2
import scipy.io.wavfile as wavfile
from scipy.signal import butter, sosfilt
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import nr, narrate

W, H, FPS, SR = 1080, 1920, 24, 44100
BITE, DARK, OUT = 10.05, 11.6, 15.3
LINES = [  # start, spoken text, captions
    (0.35, "Three winters came. No summer between them.", ["Three winters came.", "No summer", "between them."]),
    (4.45, "Snow drove in from every side.", ["Snow drove in", "from every side."]),
    (8.00, "And then, the wolf swallowed the sun.", ["And then,", "the wolf", "swallowed the sun."]),
    (11.95, "The Norse called it Fimbul-winter. The last winter before Ragnarok.", ["The Norse called it", "#FIMBULWINTER", "The last winter", "before Ragnarök."])]
SUN = np.array([-.0512, .9768, .2079])

def smooth(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)

# ---------------- frames
@lru_cache(6)
def shot(d, f):
    im = cv2.imread(os.path.join(d, f"{f:04d}.png")); return im
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def picture(d, f):
    im = shot(d, f)
    if im is None:                                       # halfway between its two neighbours, moved along the optical flow
        a, b = shot(d, f - 1), shot(d, f + 1); ga, gb = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); h, w = ga.shape
        fw, bw = _dis.calc(ga, gb, None), _dis.calc(gb, ga, None); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        im = cv2.addWeighted(cv2.remap(a, X - fw[..., 0] / 2, Y - fw[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), .5,
                             cv2.remap(b, X - bw[..., 0] / 2, Y - bw[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), .5, 0)
    big = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); return cv2.addWeighted(big, 1.35, cv2.GaussianBlur(big, (0, 0), 1.6), -.35, 0)

# ---------------- snow: real positions in the scene, seen with the camera of the render
_r = np.random.default_rng(1); N = 9000
FP, FS, FK, FF = _r.random((N, 3)), _r.uniform(.003, .0085, N), _r.uniform(.8, 1.25, N), _r.random((N, 2)) * 6.28
def snow(fr, cams, f, t=None):
    i = min(int(f), len(cams) - 1); c = cams[i]; t = f / FPS if t is None else t; box = np.array([20, 24, 22.]); pos, fwd, wind = (np.array(c[k]) for k in ("pos", "fwd", "wind"))
    if f > i and i + 1 < len(cams) and cams[i + 1]["fov"] == c["fov"]:                       # between two frames of the same shot
        n = cams[i + 1]; u = f - i; pos, fwd = pos * (1 - u) + np.array(n["pos"]) * u, fwd * (1 - u) + np.array(n["fwd"]) * u; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, (0, 0, 1)); right /= np.linalg.norm(right); up = np.cross(right, fwd); fpx = H / 2 / np.tan(np.radians(c["fov"]) / 2)
    gust = 1 + .25 * np.sin(t * .9 + 1)
    turb = np.stack([np.sin(t * 1.7 + FF[:, 0]), np.cos(t * 1.3 + FF[:, 1]), .6 * np.sin(t * 2.1 + FF[:, 1])], -1) * .35
    ctr = pos + fwd * box[1] * .5; q = (FP * box + wind * t * FK[:, None] + turb - ctr + box / 2) % box - box / 2 + ctr
    v = wind * FK[:, None] * gust * .32 / FPS; day = 1 - smooth(BITE - .1, BITE + .55, t)
    def proj(p): r = p - pos; z = r @ fwd; z1 = np.maximum(z, .05); return W / 2 + r @ right / z1 * fpx, H / 2 - r @ up / z1 * fpx, z
    x0, y0, z = proj(q - v / 2); x1, y1, _ = proj(q + v / 2)
    ok = (z > .9) & (z < 22) & (np.maximum(x0, x1) > -60) & (np.minimum(x0, x1) < W + 60) & (np.maximum(y0, y1) > -60) & (np.minimum(y0, y1) < H + 60) & (q[:, 2] > .5)
    fl = .012 / np.tan(np.radians(c["fov"]) / 2); coc = fl / c["fstop"] * fl * np.abs(z - c["focus"]) / (np.maximum(z, .1) * (c["focus"] - fl)) / .024 * H * .4
    size = FS * fpx / np.maximum(z, .1); R = np.hypot(size, coc); a = np.clip((size / R) ** 1.25, 0, 1) * np.clip(size / .8, .25, 1) * np.clip(z - .9, 0, 1) * np.clip((22 - z) / 6, 0, 1)
    lay = np.zeros((H, W), np.uint8); I = np.nonzero(ok)[0]; I = I[np.argsort(a[I])]
    for i in I: cv2.line(lay, (int(x0[i] * 16), int(y0[i] * 16)), (int(x1[i] * 16), int(y1[i] * 16)), int(255 * a[i]), max(1, int(round(2 * R[i]))), cv2.LINE_AA, 4)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.1); al = lay.astype(np.float32)[..., None] / 255 * (.30 + .55 * day)
    s = SUN; sz = s @ fwd; sx, sy = W / 2 + s @ right / sz * fpx, H / 2 - s @ up / sz * fpx; yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    g = cv2.resize(np.exp(-(((xx - sx) / 520) ** 2 + ((yy - sy) / 520) ** 2)), (W, H))[..., None] * day
    col = np.array([250, 232, 214], np.float32) * (1 - g) + np.array([170, 222, 255], np.float32) * g; col = col * (.45 + .55 * day)
    return (fr * (1 - al) + col * al).astype(np.uint8)

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (np.clip(1 - .30 * (((_xx - W / 2) / (W * .62)) ** 2 + ((_yy - H * .47) / (H * .66)) ** 2), .5, 1) * 255).astype(np.uint8); VIG = cv2.merge([VIG] * 3)
_v = np.arange(256) / 255; CURVE = (255 * np.clip(_v + .16 * (_v - .42) * 4 * _v * (1 - _v), 0, 1)).astype(np.uint8)       # a little more contrast
GRAIN = [np.random.default_rng(i).normal(0, 2.6, (H, W)).astype(np.int8) for i in range(6)]
def finish(fr, f, vig=True):
    s = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA); hot = cv2.multiply(cv2.subtract(s, (150, 165, 185, 0)), (1.0, 1.15, 1.3, 0))
    glow = cv2.addWeighted(cv2.GaussianBlur(hot, (0, 0), 7), .40, cv2.GaussianBlur(hot, (0, 0), 34), .45, 0); fr = cv2.add(fr, cv2.resize(glow, (W, H)))
    fr = cv2.LUT(cv2.multiply(fr, VIG, scale=1 / 255) if vig else fr, CURVE); g = GRAIN[f % 6]; return cv2.add(fr, cv2.merge([g, g, g]).astype(np.int16), dtype=cv2.CV_8U)

# ---------------- words
@lru_cache(20)
def words(text):
    title = text[0] == "#"; text = text.strip("#"); size = 124 if title else 88; f = nr.font("title", size); d = ImageDraw.Draw(Image.new("L", (8, 8)))
    while d.textlength(text, font=f) > 950: size -= 2; f = nr.font("title", size)
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); sh = Image.new("L", (W, 300), 0); x = (W - d.textlength(text, font=f)) / 2
    ImageDraw.Draw(sh).text((x, 90), text, font=f, fill=255, stroke_width=12, stroke_fill=255); im.putalpha(sh.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7)))
    t = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); ImageDraw.Draw(t).text((x, 90), text, font=f, fill=((255, 190, 84) if title else (246, 248, 250)) + (255,), stroke_width=0 if title else 3, stroke_fill=(8, 10, 14, 255))
    im.alpha_composite(t); a = np.asarray(im).astype(np.float32); return a[..., 2::-1].copy(), a[..., 3:] / 255
def captions(fr, t, caps):
    for a, b, text in caps:
        if not a <= t < b: continue
        title = text[0] == "#"; k = smooth(a, a + (.5 if title else .12), t) * (1 - smooth(b - .5, b, t) if title else 1); rgb, al = words(text); y = 470 if title else 1330
        roi = fr[y:y + 300]; al = al * k; roi[:] = (roi * (1 - al) + rgb * al).astype(np.uint8)
    return fr

def speak():
    clips = []
    for _, say, _ in LINES:
        c = narrate.speak(say); on = np.where(np.abs(c) > .01)[0]; clips.append(c[max(0, on[0] - 480): on[-1] + 1900])
    return clips
def timeline(clips, dur):
    caps = []
    for (s, say, groups), c in zip(LINES, clips):
        n = np.array([len(g) + (5 if g[-1] in ".," else 0) for g in groups], float); e = s + len(c) / narrate.SR; at = s + np.r_[0, np.cumsum(n)] / n.sum() * (e - s)
        for g, a, b in zip(groups, at, at[1:]): caps.append((a, dur if g[0] == "#" else b + (.35 if g == groups[-1] else 0), g))
    return caps

# ---------------- sound, all synthesised except the voice and the music
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def sound(path, clips, dur):
    r = np.random.default_rng(5); n = int(dur * SR); t = np.arange(n) / SR; nz = lambda: r.standard_normal(n)
    env = np.interp(t, [0, .3, 3.9, 4.2, 7, 7.4, 9.6, BITE, BITE + .1, 11.4, 12.5, 14.6, OUT, 16.2, dur], [.5, .8, .7, 1, 1, .7, .8, 1, .12, .3, .5, .6, 1.1, .7, .3])
    gust = .6 + .4 * np.sin(2 * np.pi * .23 * t + 2) * np.sin(2 * np.pi * .11 * t + .4); w = bp(nz(), 160, 900); w /= np.abs(w).max(); hi = bp(nz(), 1100, 1900) * (.5 + .5 * np.sin(2 * np.pi * .37 * t)) ** 2; hi /= np.abs(hi).max(); x = (w * .55 + hi * .16) * env * gust
    def add(at, y, g): y = y / np.abs(y).max() * g; i = int(at * SR); y = y[:n - i]; x[i:i + len(y)] += y
    d = np.arange(int(2.3 * SR)) / SR; rate = 27 + 7 * np.sin(2 * np.pi * .5 * d); ph = 2 * np.pi * np.cumsum(rate) / SR          # growl: rough low pulses
    add(7.9, bp((np.maximum(0, np.sin(ph)) ** 6) * r.standard_normal(len(d)), 60, 700) * np.sin(np.pi * d / 2.3) ** 1.2, .50)
    d = np.arange(int(3.2 * SR)) / SR
    add(BITE, np.sin(2 * np.pi * np.cumsum(33 + 65 * np.exp(-d * 13)) / SR) * np.exp(-d * 1.9) + bp(r.standard_normal(len(d)), 60, 900) * np.exp(-d * 13) * .8, .95)
    add(BITE + .02, bp(r.standard_normal(len(d)), 35, 260) * np.exp(-d * 1.1), .5)
    d = np.arange(int(1.1 * SR)) / SR; add(OUT - .1, bp(r.standard_normal(len(d)), 2200, 7000) * np.minimum(1, d / .1) * np.exp(-d * 3.5), .25)
    wavfile.write(path + ".fx.wav", SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
    v = np.zeros(int(dur * narrate.SR), np.float32)
    for (s, *_), c in zip(LINES, clips): i = int(s * narrate.SR); v[i:i + len(c)] += c[:len(v) - i]
    wavfile.write(path + ".v.wav", narrate.SR, (v / np.abs(v).max() * .9 * 32767).astype(np.int16))
    mix(path, dur, "before-the-end-begins.mp3", .30)

def mix(path, dur, music, fx):
    """voice + effects + music; the voice pushes the other two down."""
    fc = ("[0:a]aresample=44100,aformat=channel_layouts=stereo,equalizer=f=140:width_type=o:width=1.2:g=2,aecho=0.8:0.5:40:0.10,apad,asplit=3[v][k1][k2];"
          f"[1:a]aformat=channel_layouts=stereo,afade=t=in:d=0.5,afade=t=out:st={dur-1.6:.2f}:d=1.6,volume=0.22,equalizer=f=2500:width_type=o:width=1.5:g=-6[m];[m][k1]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=380[md];"
          f"[2:a]aformat=channel_layouts=stereo,volume={fx},equalizer=f=2500:width_type=o:width=1.5:g=-5[x];[x][k2]sidechaincompress=threshold=0.02:ratio=6:attack=8:release=260[xd];"
          f"[md][xd][v]amix=inputs=3:duration=first:normalize=0,atrim=0:{dur},loudnorm=I=-14:TP=-2:LRA=11,aresample=44100,alimiter=limit=0.8:level=0,afade=t=out:st={dur-0.6:.2f}:d=0.6[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", path + ".v.wav", "-t", str(dur), "-i", os.path.join(HERE, "../../audio", music), "-i", path + ".fx.wav", "-filter_complex", fc, "-map", "[a]", "-t", str(dur), path], check=True)
    for k in (".fx.wav", ".v.wav"): os.remove(path + k)

def main():
    d = sys.argv[1]; cams = json.load(open(os.path.join(d, "camera.json"))); n = len(cams); dur = n / FPS; clips = speak(); caps = timeline(clips, dur)
    def frame(f):
        t = f / FPS; fr = captions(finish(snow(picture(d, f), cams, f), f), t, caps)
        return cv2.convertScaleAbs(fr, alpha=float(min(1, (t + .12) / .3) * (1 - smooth(dur - .7, dur - .05, t))))
    if sys.argv[2] == "stills":
        cv2.imwrite(sys.argv[3], np.hstack([cv2.resize(frame(int(float(s) * FPS)), (540, 960), interpolation=cv2.INTER_AREA) for s in sys.argv[4:]])); return
    out = sys.argv[2]; sound(out + ".wav", clips, dur)
    encode(out, frame, n)

def encode(out, frame, n):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); os.remove(out + ".wav"); print(out, round(n / FPS, 1))

if __name__ == "__main__": main()
