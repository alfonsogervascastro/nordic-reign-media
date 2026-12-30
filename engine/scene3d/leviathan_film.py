"""Finishes leviathan.py: missing frames by optical flow, glow, mist, grain, end card and a soundtrack made from noise and oscillators.
python3 leviathan_film.py <frames dir> <out.mp4> [--thor | --photo]     --photo: for sight.py, the soft grade of photo_grade.py. --thor: for thor.py, no horn (there is no other ship) and the line creaks. Frames 22-311 (thor.py: 0-344), every second one. Needs numpy, scipy, opencv, Pillow, ffmpeg."""
import sys, os, subprocess, numpy as np, cv2, scipy.io.wavfile as wavfile
from functools import lru_cache
from scipy.signal import butter, sosfilt, fftconvolve
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1080, 1920, 24, 44100; LEAD = 34 if "--thor" in sys.argv else 0; F0, F1 = (0, 343) if LEAD else (22, 310); T0 = (F0 - LEAD) / FPS; CUT = (F1 - F0 + 1) / FPS; CARD = 1.7; TOTAL = CUT + CARD
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.environ.get("FONT", os.path.join(HERE, "../fonts/Cinzel.ttf")); THOR = "--thor" in sys.argv; PHOTO = "--photo" in sys.argv; sys.argv = [a for a in sys.argv if a not in ("--thor", "--photo")]; d_ = sys.argv[1]; rng = np.random.default_rng(1)
NAME = "JÖRMUNGANDR"
smooth = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))

@lru_cache(8)
def shot(f): return cv2.imread(os.path.join(d_, f"{f:04d}.png"))
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def between(f):
    im = shot(f)
    if im is not None: return im
    a, b = shot(f - 1), shot(f + 1); ga, gb = (cv2.createCLAHE(3, (6, 6)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)) for x in (a, b)); h, w = ga.shape; fw, bw = _dis.calc(ga, gb, None), _dis.calc(gb, ga, None); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.addWeighted(cv2.remap(a, X - fw[..., 0] / 2, Y - fw[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), .5, cv2.remap(b, X - bw[..., 0] / 2, Y - bw[..., 1] / 2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), .5, 0)
GRAIN = [np.clip(cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * 15 + 128, 0, 255).astype(np.uint8) for _ in range(6)]
yy, xx = np.mgrid[0:H // 4, 0:W // 4]; VIG = cv2.resize((1 - .42 * smooth(.55, 1.25, np.hypot((xx / (W / 4) - .5) * 1.25, (yy / (H / 4) - .5) * 1.55))).astype(np.float32), (W, H))
def lut(t):
    """thor.py opens inside a dark boat: its shadows start lifted and reach the common grade when he looks up."""
    k = 1 - smooth(3.6, 7.0, t) if THOR else 0; x = np.clip((np.arange(256) / 255 - .035 + .020 * k) / (.80 - .06 * k), 0, 1) ** (1.3 - .32 * k); return np.clip(255 * (.75 * x + .25 * smooth(0, 1, x)), 0, 255).astype(np.uint8)
def picture(f):
    if PHOTO: from photo_grade import grade; return grade(between(f), f)
    t = (f - LEAD) / FPS; im = cv2.resize(between(f), (W, H), interpolation=cv2.INTER_CUBIC); im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 2.0), -.45, 0); im = cv2.LUT(im, lut(t))
    q = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.int16); warm = np.clip(q[..., 2] - q[..., 0] - 45, 0, 255).astype(np.uint8); hot = cv2.bitwise_and(q.astype(np.uint8), cv2.merge([np.where(warm > 20, 255, 0).astype(np.uint8)] * 3)); g = cv2.addWeighted(cv2.GaussianBlur(hot, (0, 0), 5), .9, cv2.GaussianBlur(hot, (0, 0), 22), 1.3, 0); im = cv2.add(im, cv2.resize(g, (W, H)))
    mask = cv2.resize(cv2.GaussianBlur(np.where(warm > 20, 255, 0).astype(np.uint8), (0, 0), 1.2), (W, H)); im = cv2.subtract(im, cv2.merge([cv2.convertScaleAbs(mask, alpha=k) for k in (.55, .27, 0)]))      # flames and eyes stay amber instead of clipping to white
    im = cv2.multiply(im, cv2.merge([VIG] * 3), dtype=cv2.CV_8U); n = GRAIN[f % 6]; n = np.roll(n, (f * 97 % H, f * 53 % W), (0, 1)); im = cv2.addWeighted(im, 1, cv2.merge([n] * 3), .55, -70.4)
    return im
def card():
    im = Image.new("RGB", (W, H), (4, 5, 6)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 104); s = NAME; w = sum(d.textlength(c, font=f) + 5 for c in s); f = ImageFont.truetype(FONT, int(104 * min(1, 900 / w))); w = sum(d.textlength(c, font=f) + 5 for c in s); x = (W - w) / 2
    for c in s: d.text((x, H * .46), c, font=f, fill=(208, 214, 212)); x += d.textlength(c, font=f) + 5
    return np.array(im)[..., ::-1].copy()

# ---------------- sound
N = int(TOTAL * SR); T = np.arange(N) / SR + T0                                 # T: time in the scene
bp = lambda x, lo, hi, o=2: sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x); lp = lambda x, f, o=2: sosfilt(butter(o, f, "low", fs=SR, output="sos"), x); ns = lambda: rng.normal(0, 1, N); norm = lambda x: x / (np.abs(x).max() + 1e-9)
def slow(rate, seed): r = np.random.default_rng(seed); k = int(TOTAL * rate) + 4; return np.interp(np.arange(N) / SR * rate, np.arange(k), r.random(k))
def sound():
    st = lambda a, b: np.stack([a, b], 1); out = np.zeros((N, 2)); wind = [norm(bp(ns(), 180, 700) * (.35 + slow(1.3, s)) + .5 * bp(ns(), 700, 1500, 1) * slow(2, s + 9) ** 2) for s in (1, 2)]; out += .10 * st(*wind)
    swell = .45 + .55 * np.clip(np.sin(T * 1.35 + np.array([[0], [.9]])), 0, 1) ** 1.5; sea = [norm(lp(ns(), 900) * sw * (.6 + .6 * slow(5, 20 + i))) for i, sw in enumerate(swell)]; out += .17 * st(*sea)
    for c, a in ((1.7, .5), (3.6, .8), (6.4, .7), (8.8, .6)):                         # the planks complain
        u = T - c; ph = np.cumsum(60 + 45 * smooth(0, .5, u) + 12 * slow(14, int(c * 10))) / SR; puls = ((ph % 1) < .06).astype(float); out += .11 * a * (norm(bp(puls, 260, 1500) + .5 * bp(puls, 420, 520)) * smooth(0, .08, u) * (1 - smooth(.35, .75, u)))[:, None]
    for c, a in (((2.2, .9), (3.5, 1.0)) if THOR else ((1.0, .55), (2.2, .8), (3.6, 1.0))): u = T - c; out += .30 * a * (np.sin(2 * np.pi * np.cumsum(38 + 26 * np.exp(-np.clip(u, 0, 9) * 5)) / SR) * (u > 0) * np.exp(-np.clip(u, 0, 9) * 2.6) * smooth(0, .02, u))[:, None]                     # something heavy under the hull
    if THOR:                                                                       # the line tightens: a rope groaning over the gunwale at every pull
        for c, a in ((2.2, .8), (3.5, 1.0), (4.6, .8)): u = T - c; ph = np.cumsum(np.clip(34 + 95 * smooth(0, .35, u) - 40 * smooth(.35, .8, u) + 22 * slow(18, int(c * 10) + 1), 5, None)) / SR; out += .15 * a * (norm(bp(((ph % 1) < .08).astype(float), 480, 2600) + .10 * bp(ns(), 900, 3200)) * smooth(0, .03, u) * (1 - smooth(.30, .85, u)))[:, None]
    if THOR:                                                                       # the ox head goes in: a slap, a gulp and the drops falling back
        u = T - .55; v = np.clip(u, 0, 9); out += .50 * st(*[norm(bp(ns(), 260, 5200, 1) * (smooth(0, .012, u) * np.exp(-v * 9) + .35 * smooth(.05, .25, u) * np.exp(-v * 3.2) * slow(26, 80 + i) ** 2)) for i in (0, 1)]); out += .34 * (np.sin(2 * np.pi * np.cumsum(75 + 130 * np.exp(-v * 14)) / SR) * smooth(0, .01, u) * np.exp(-v * 9))[:, None]
        u = T + .32; out += .06 * norm(bp(ns(), 500, 2600) * smooth(0, .18, u) * (1 - smooth(.25, .6, u)))[:, None]                     # the swing
    rise = smooth(2.4, 6.5, T) * (1 - .45 * smooth(8.6, 10, T)); rum = norm(lp(ns(), 75, 3)) * (.6 + .4 * slow(6, 50)); out += .42 * (rum * rise)[:, None]; out += .16 * (np.sin(2 * np.pi * 34 * T) * rise + .6 * np.sin(2 * np.pi * 51.3 * T + .4 * np.sin(T * 9)) * rise)[:, None]
    fall = smooth(3.0, 5.5, T) * (1 - (.93 * smooth(6.3, 8.9, T) if PHOTO else .72 * smooth(8.4, 10.6, T))); out += .26 * st(*[norm(bp(ns(), 350, 5200, 1) * (.6 + .7 * slow(9, 60 + i))) * fall for i in (0, 1)])
    ph = np.cumsum(98 * (1 + .012 * smooth(4.3, 5.2, T) - .05 * smooth(6.0, 6.5, T)) + .5 * np.sin(T * 27)) / SR; horn = sum(np.sin(2 * np.pi * ph * k) / k ** 1.15 for k in range(1, 9)); horn = lp(horn, 620) * smooth(4.2, 4.7, T) * (1 - smooth(6.0, 6.6, T)) * (0 if THOR else 1); out += .060 * (norm(horn))[:, None]                              # the other ship sounds its horn
    u = T - 9.3; env = smooth(0, .7, u) * (1 - .15 * smooth(2.0, 2.8, u)); f = 47 + 26 * smooth(0, .8, u) - 20 * smooth(1.0, 3.2, u) + 5 * (slow(17, 70) - .5); ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1; sub = 2 * ((ph * .5) % 1) - 1; br = ns(); v = saw * (.5 + .5 * slow(38, 71)) + .8 * sub + .9 * br * (.35 + .65 * (((ph * .5) % 1) < .45)); roar = 1.0 * bp(v, 60, 190) + .9 * bp(v, 280, 520) + .5 * bp(v, 820, 1300) + .16 * bp(br, 1800, 4200); roar = np.tanh(2.6 * norm(roar)) * env * (u > 0)
    groan_u = T - 6.7; gph = np.cumsum(31 + 13 * np.sin(np.clip(groan_u, 0, 2) * 1.57)) / SR; gr = np.tanh(2 * norm(bp(2 * (gph % 1) - 1 + .4 * ns(), 45, 420))) * smooth(0, .5, groan_u) * (1 - smooth(1.2, 1.9, groan_u)); out += .20 * gr[:, None]
    live = out + .52 * roar[:, None]; ir = rng.normal(0, 1, (int(2.6 * SR), 2)) * np.exp(-np.arange(int(2.6 * SR)) / SR * 2.4)[:, None]; ir = np.stack([lp(ir[:, i], 2200) for i in (0, 1)], 1); src = (roar * .8 + gr * .6 + horn / (np.abs(horn).max() + 1e-9) * .35) * (np.arange(N) / SR < CUT); wet = np.stack([norm(fftconvolve(src, ir[:, i])[:N]) for i in (0, 1)], 1)
    s = np.arange(N) / SR; gate = 1 - smooth(CUT - .01, CUT + .03, s); live = live * gate[:, None] + wet * .20; k = s - CUT; boom = np.sin(2 * np.pi * np.cumsum(30 + 50 * np.exp(-np.clip(k, 0, 9) * 9)) / SR) * (k > 0) * np.exp(-np.clip(k, 0, 9) * 2.4); live += .55 * boom[:, None]; live *= (smooth(0, .15, s) * (1 - smooth(TOTAL - .5, TOTAL, s)))[:, None]
    if THOR: live *= (1 + 1.2 * (1 - smooth(-.4, .5, T)) + .35 * smooth(.6, 1.6, T) * (1 - smooth(3.6, 5.5, T)))[:, None]             # a phone would not carry the quiet opening
    live = np.tanh(live * 1.5); return live / np.abs(live).max() * .89

if __name__ == "__main__":
    out = sys.argv[2]
    if out.endswith(".wav"): wavfile.write(out, SR, (sound() * 32767).astype(np.int16)); sys.exit()
    if out.endswith(".jpg"): cv2.imwrite(out, np.hstack([cv2.resize(picture(int(f)), (540, 960), interpolation=cv2.INTER_AREA) for f in sys.argv[3:]])); sys.exit()
    wav = out + ".wav"; wavfile.write(wav, SR, (sound() * 32767).astype(np.int16)); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-af", "volume=-2.5dB", "-ar", "44100", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "14M", "-bufsize", "20M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
    for f in range(F0, F1 + 1): p.stdin.write(picture(f).tobytes())
    c = card(); n = int(CARD * FPS)
    for i in range(n): a = smooth(4, 14, i) * (1 - smooth(n - 8, n - 1, i)); p.stdin.write((c * a).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
