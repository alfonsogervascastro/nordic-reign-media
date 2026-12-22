"""Finishes serpent.py: missing frames, glow, captions, voice, sound and music.   python3 serpent_film.py <frames dir> <out.mp4> | <frames dir> stills <out.jpg> 1 5 9"""
import os, sys, subprocess
import numpy as np, cv2
import film
from film import FPS, SR, W, H, bp, smooth
DUR, WAKE, STRIKE, BACK = 14.4, 1.85, 9.0, 9.25
film.LINES = [
    (0.08, "Don't look at Thor.", ["Don't look at Thor."]),
    (1.50, "Look at the serpent.", ["Look at the serpent."]),
    (3.70, "It grew until it circled the whole world.", ["It grew", "until it circled", "the whole world."]),
    (6.75, "And at Ragnarok, it comes ashore.", ["And at Ragnarök,", "it comes ashore."]),
    (9.85, "Thor kills it. Then he takes nine steps, and falls.", ["Thor kills it.", "Then he takes", "nine steps,", "and falls."])]

def bed(dur):
    r = np.random.default_rng(8); n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n); nz = lambda d: r.standard_normal(int(d * SR)); tt = lambda d: np.arange(int(d * SR)) / SR
    def add(at, y, g): y = y / np.abs(y).max() * g; i = int(at * SR); y = y[:n - i]; x[i:i + len(y)] += y
    room = bp(r.standard_normal(n), 50, 240); x += room / np.abs(room).max() * .16
    for a in r.uniform(0, dur, 46): add(a, bp(nz(.05), 1500, 7000) * np.exp(-tt(.05) * 120), r.uniform(.02, .07))                       # candles
    d = tt(.5); add(1.08, bp(nz(.5), 300, 2600) * np.sin(np.pi * d / .5) ** 3, .35)                                                   # the camera turns
    for a, g in ((1.60, .5), (1.95, .45), (2.2, .35), (2.5, .5), (2.9, .3), (3.3, .35)): d = tt(.5); add(a, bp(nz(.5), 500, 5200) * np.exp(-d * 34) * 2 + bp(nz(.5), 120, 900) * np.exp(-d * 14), g)   # canvas tears
    d = tt(4.4); add(WAKE, bp(nz(4.4), 70, 420) * np.sin(np.pi * d / 4.4) * (.6 + .4 * np.sin(2 * np.pi * 1.4 * d)), .45)                 # weight dragging
    for a, l, g in ((5.9, 1.0, .30), (8.25, .95, .55)): d = tt(l); add(a, bp(nz(l), 2600, 8500) * np.sin(np.pi * d / l) ** .8 * (.75 + .25 * np.sin(2 * np.pi * 31 * d)), g)   # hiss
    d = tt(.36); add(STRIKE - .36, bp(nz(.36), 120, 1800) * (d / .36) ** 3, .7)
    d = tt(2.6); add(BACK - .06, np.sin(2 * np.pi * np.cumsum(34 + 70 * np.exp(-d * 14)) / SR) * np.exp(-d * 2.4) + bp(nz(2.6), 60, 1200) * np.exp(-d * 16), .95)
    for i in range(9): d = tt(.4); add(11.2 + i * .30, bp(nz(.4), 60, 420) * np.exp(-d * 22), .26 - .012 * i)                              # nine steps
    d = tt(1.2); add(13.95, bp(nz(.45), 40, 300) * np.exp(-tt(.45) * 9), .6); return x

def sound(path, clips, dur):
    film.wavfile.write(path + ".fx.wav", SR, (np.clip(bed(dur), -1, 1) * 32767).astype(np.int16)); v = np.zeros(int(dur * film.narrate.SR), np.float32)
    for (s, *_), c in zip(film.LINES, clips): i = int(s * film.narrate.SR); v[i:i + len(c)] += c[:len(v) - i]
    film.wavfile.write(path + ".v.wav", film.narrate.SR, (v / np.abs(v).max() * .9 * 32767).astype(np.int16)); film.mix(path, dur, "thunder-of-the-gods_inst.mp3", .34)

def main():
    d, clips = sys.argv[1], film.speak(); caps = film.timeline(clips, DUR); n = int(DUR * FPS); cut = int(np.ceil(BACK * FPS))
    def frame(f):
        t = f / FPS; fr = film.finish(cv2.convertScaleAbs(film.picture(d, f), alpha=1.02 + .23 * float(smooth(2.2, 4.5, f / FPS))), f)
        if f >= cut: fr = cv2.convertScaleAbs(fr, alpha=float(smooth(BACK + .02, BACK + .75, t)))                          # black after the bite, then the empty canvas
        return cv2.convertScaleAbs(film.captions(fr, t, caps), alpha=float(1 - smooth(DUR - .35, DUR - .02, t)))
    if sys.argv[2] == "stills": cv2.imwrite(sys.argv[3], np.hstack([cv2.resize(frame(int(float(s) * FPS)), (405, 720), interpolation=cv2.INTER_AREA) for s in sys.argv[4:]])); return
    sound(sys.argv[2] + ".wav", clips, DUR); film.encode(sys.argv[2], frame, n)

if __name__ == "__main__": main()
