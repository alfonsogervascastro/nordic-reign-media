"""Finishes lair_anim.py: the picture side of leviathan_film.py (optical flow, photo_grade.py, end card) and the sound of the forest, his steps and his growl.
python3 lair_film.py <frames dir> <out.mp4 | out.wav | out.jpg f1 f2 ...>"""
import sys, subprocess, os, numpy as np
sys.argv.append("--photo"); import leviathan_film as M
from leviathan_film import smooth, bp, lp, norm, fftconvolve, SR, wavfile
M.NAME = "FENRIR"; M.F0, M.F1 = 34, 312; T0 = M.F0 / M.FPS; CUT = 279 / M.FPS; CARD = 1.8; TOTAL = M.TOTAL = CUT + CARD; N = M.N = int(TOTAL * SR); R = np.arange(N) / SR; T = R + T0; slow = M.slow; ns = M.ns; rng = M.rng


def sound():
    st = lambda a, b: np.stack([a, b], 1); out = np.zeros((N, 2)); quiet = 1 - .45 * smooth(8.6, 10, T)
    out += .16 * st(*[norm(bp(ns(), 160, 620) * (.35 + slow(.9, s)) + .55 * bp(ns(), 1200, 4200, 1) * slow(1.1, s + 9) ** 2) * quiet for s in (1, 2)])                     # wind, and what it does in the needles
    for c, a, f0 in ((.9, .30, 74), (3.7, .8, 58), (4.6, 1.0, 50), (5.7, .8, 62), (7.0, .45, 70)):                                                                        # trunks groan as he pushes between them
        u = T - c; ph = np.cumsum(f0 + 40 * smooth(0, .6, u) + 14 * slow(13, int(c * 10))) / SR; out += .10 * a * (norm(bp(((ph % 1) < .06).astype(float), 240, 1500)) * smooth(0, .1, u) * (1 - smooth(.5, 1.0, u)))[:, None]
    for c, a in ((3.3, .7), (4.35, .9), (5.45, 1.0), (6.55, 1.0), (10.9, .55)):                                                                                          # his weight coming down
        u = T - c; v = np.clip(u, 0, 9); out += .46 * a * (np.sin(2 * np.pi * np.cumsum(36 + 34 * np.exp(-v * 7)) / SR) * smooth(0, .015, u) * np.exp(-v * 3.2) + .20 * norm(lp(ns(), 260)) * smooth(0, .03, u) * np.exp(-v * 4.5))[:, None]
    for c, a in ((3.9, .5), (4.9, .7), (6.0, .6)):                                                                                                                        # branches break
        u = T - c; v = np.clip(u, 0, 9); g = np.random.default_rng(int(c * 10)); cr = sum((np.abs(T - c - d) < .0015 + .002 * g.random()) * g.random() for d in g.random(9) * .35); out += .16 * a * norm(bp(cr * ns(), 700, 5200, 1) + 1e-6 * ns())[:, None]
    rise = smooth(2.6, 6.2, T) * (1 - .55 * smooth(7.6, 9.4, T)); out += .34 * (norm(lp(ns(), 80, 3)) * (.6 + .4 * slow(6, 50)) * rise)[:, None] + .13 * (np.sin(2 * np.pi * 36 * T) + .6 * np.sin(2 * np.pi * 54.3 * T + .4 * np.sin(T * 9)))[:, None] * rise[:, None]
    br = np.zeros(N)                                                                                                                                                       # breath: in through the nose, out through the teeth
    for c, a in ((1.2, .35), (7.7, .9)): u = T - c; br += a * (norm(bp(ns(), 350, 1500)) * smooth(0, .5, u) * (1 - smooth(.7, .95, u)) * .5 + norm(bp(ns(), 140, 900)) * smooth(1.0, 1.25, u) * (1 - smooth(1.4, 2.2, u)))
    # the growl: the voice of the roar he liked, held back, rattling at 22-30 beats a second, and let go at the end
    u = T - 9.2; env = (.30 * smooth(0, .8, u) + .30 * smooth(1.0, 2.0, u) + .55 * smooth(2.3, 3.0, u)) * (1 - .10 * slow(3, 72)); f = 44 + 8 * smooth(0, 1.5, u) + 20 * smooth(2.3, 2.9, u) - 9 * smooth(3.2, 3.9, u) + 5 * (slow(17, 70) - .5); ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1; sub = 2 * ((ph * .5) % 1) - 1; n_ = ns()
    rat = np.cumsum(25 + 6 * slow(4, 73)) / SR; rattle = .35 + .65 * np.clip(np.sin(2 * np.pi * rat), 0, 1) ** .7; v = saw * (.5 + .5 * slow(38, 71)) + .8 * sub + .9 * n_ * (.35 + .65 * (((ph * .5) % 1) < .45)); roar = 1.0 * bp(v, 60, 190) + .9 * bp(v, 280, 520) + .55 * bp(v, 820, 1300) + .18 * bp(n_, 1800, 4200); growl = np.tanh(2.4 * norm(roar)) * env * (rattle * (1 - .6 * smooth(2.3, 3.0, u)) + .6 * smooth(2.3, 3.0, u)) * (u > 0)
    live = out + (.30 * br + .60 * growl)[:, None]; k = int(2.4 * SR); ir = rng.normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / SR * 2.6)[:, None]; ir = np.stack([lp(ir[:, i], 2000) for i in (0, 1)], 1); src = (growl + .3 * br) * (R < CUT); wet = np.stack([norm(fftconvolve(src, ir[:, i])[:N]) for i in (0, 1)], 1)
    live = live * (1 - smooth(CUT - .01, CUT + .03, R))[:, None] + wet * .20; b = R - CUT; live += .55 * (np.sin(2 * np.pi * np.cumsum(30 + 50 * np.exp(-np.clip(b, 0, 9) * 9)) / SR) * (b > 0) * np.exp(-np.clip(b, 0, 9) * 2.4))[:, None]
    live *= (1 + .9 * (1 - smooth(2.0, 3.6, T)))[:, None] * (smooth(0, .15, R) * (1 - smooth(TOTAL - .5, TOTAL, R)))[:, None]; live = np.tanh(live * 1.5); return live / np.abs(live).max() * .89


if __name__ == "__main__":
    out = sys.argv[2]
    if out.endswith(".jpg"): M.cv2.imwrite(out, np.hstack([M.cv2.resize(M.picture(int(f)), (540, 960), interpolation=M.cv2.INTER_AREA) for f in sys.argv[3:] if f.isdigit()])); sys.exit()
    wav = out if out.endswith(".wav") else out + ".wav"; wavfile.write(wav, SR, (sound() * 32767).astype(np.int16))
    if out == wav: sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-", "-i", wav, "-af", "volume=-0.2dB", "-ar", "44100", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for f in range(M.F0, M.F1 + 1): p.stdin.write(M.picture(f).tobytes())
    c = M.card(); n = int(CARD * M.FPS)
    for i in range(n): p.stdin.write((c * (smooth(4, 14, i) * (1 - smooth(n - 8, n - 1, i)))).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
