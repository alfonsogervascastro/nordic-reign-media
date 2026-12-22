"""Finishes tyr.py: missing frames, snow, glow, captions, voice, sound and music.   python3 tyr_film.py <frames dir> <out.mp4> | <frames dir> stills <out.jpg> 1 5 9"""
import json, os, sys
import numpy as np, cv2
import film
from film import FPS, SR, W, H, bp, smooth
BITE, PULL, RUNE = 13.45, 7.3, 14.0
film.BITE = film.DARK = 99.0                                 # film.py dims the snow after its own bite; here it stays lit
LIFT = {g: (255 * (np.arange(256) / 255) ** g).astype(np.uint8) for g in (.76, .90)}
film.LINES = [
    (0.08, "Teer put his hand in the wolf's mouth.", ["Týr put his hand", "in the wolf's mouth."]),
    (3.15, "It was a promise: the gods would set the wolf free.", ["It was a promise:", "the gods would", "set the wolf free."]),
    (6.70, "But the harder Fenreer pulled, the tighter the ribbon held.", ["But the harder", "Fenrir pulled,", "the tighter", "the ribbon held."]),
    (10.75, "And the gods laughed. All except Teer.", ["And the gods laughed.", "All except Týr."]),
    (14.45, "He lost his hand.", ["He lost his hand."])]

def bed(dur):
    r = np.random.default_rng(12); n = int(dur * SR); t = np.arange(n) / SR; nz = lambda d: r.standard_normal(int(d * SR)); tt = lambda d: np.arange(int(d * SR)) / SR
    w = bp(r.standard_normal(n), 160, 800); w /= np.abs(w).max(); x = w * .34 * (.6 + .4 * np.sin(2 * np.pi * .21 * t + 1)) * np.interp(t, [0, 13.3, BITE, BITE + .1, 15.4, dur], [1, .8, .8, .15, 1.1, .8])
    def add(at, y, g): y = y / np.abs(y).max() * g; i = int(at * SR); y = y[:n - i]; x[i:i + len(y)] += y
    def growl(at, d, g, f=30): q = tt(d); ph = 2 * np.pi * np.cumsum(f + 6 * np.sin(2 * np.pi * .7 * q)) / SR; add(at, bp((np.maximum(0, np.sin(ph)) ** 6) * r.standard_normal(len(q)), 60, 750) * np.sin(np.pi * q / d) ** 1.1, g)
    growl(.3, 2.4, .34, 26); growl(PULL - .1, 3.2, .50, 32); growl(11.3, 2.1, .55, 36)
    for a in np.arange(PULL, 10.4, .43): q = tt(.5); add(a + r.uniform(0, .15), bp(nz(.5), 240, 900) * np.sin(np.pi * q / .5) ** 2 * (np.sin(2 * np.pi * 47 * q) > .3), r.uniform(.10, .22))      # the ribbon creaks
    q = tt(3.2); add(PULL, sum(np.sin(2 * np.pi * f * q) for f in (523, 784, 1047)) * np.sin(np.pi * q / 3.2) ** 2, .06)
    q = tt(.10); add(BITE - .02, bp(nz(.10), 900, 6500) * np.exp(-q * 60), .8)
    q = tt(2.4); add(BITE, np.sin(2 * np.pi * np.cumsum(36 + 66 * np.exp(-q * 13)) / SR) * np.exp(-q * 2.3) + bp(nz(2.4), 60, 900) * np.exp(-q * 14), .95)
    q = tt(2.6); add(RUNE, sum(np.sin(2 * np.pi * f * q) / k for k, f in enumerate((196, 294, 392, 587), 1)) * np.minimum(1, q / .5) * np.exp(-q * 1.1), .13); return x

def sound(path, clips, dur):
    film.wavfile.write(path + ".fx.wav", SR, (np.clip(bed(dur), -1, 1) * 32767).astype(np.int16)); v = np.zeros(int(dur * film.narrate.SR), np.float32)
    for (s, *_), c in zip(film.LINES, clips): i = int(s * film.narrate.SR); v[i:i + len(c)] += c[:len(v) - i]
    film.wavfile.write(path + ".v.wav", film.narrate.SR, (v / np.abs(v).max() * .9 * 32767).astype(np.int16)); film.mix(path, dur, "born-in-the-dark_inst.mp3", .34)

def main():
    d = sys.argv[1]; cams = json.load(open(os.path.join(d, "camera.json"))); n = len(cams); dur = n / FPS; clips = film.speak(); caps = film.timeline(clips, dur)
    def frame(f):
        t = f / FPS; fr = film.captions(film.finish(film.snow(cv2.LUT(film.picture(d, f), LIFT[.76 if 6.5 <= t < 10.6 else .90]), cams, f), f), t, caps); return cv2.convertScaleAbs(fr, alpha=float(1 - smooth(dur - .5, dur - .04, t)))
    if sys.argv[2] == "stills": cv2.imwrite(sys.argv[3], np.hstack([cv2.resize(frame(int(float(s) * FPS)), (405, 720), interpolation=cv2.INTER_AREA) for s in sys.argv[4:]])); return
    print([(round(s, 2), round(s + len(c) / film.narrate.SR, 2)) for (s, *_), c in zip(film.LINES, clips)]); sound(sys.argv[2] + ".wav", clips, dur); film.encode(sys.argv[2], frame, n)

if __name__ == "__main__": main()
