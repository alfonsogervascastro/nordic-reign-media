"""PAPER CUT: a myth told with sheets of cut paper drawn by code (canvas 2D in headless Chromium). No pictures, no 3D.

Usage: python3 paper/render.py toe out.mp4 [1,2.5,8]     with times: only a contact sheet out.jpg
"""
import base64, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.dirname(HERE)); sys.path[:0] = [".", HERE]
FPS, JOBS = 30, 4

def timing(story):
    import cine
    s, e, w, voice = cine.narration(story.LINES, lead=0.12); dur = e[-1] + 0.95; caps = []
    for i, l in enumerate(story.LINES):
        words = l[0].replace("|", " ").split(); end = (s[i + 1] - 0.02) if i + 1 < len(s) else dur
        for a, b, ws, ts in (cine.groups(words, [max(s[i], x) for x in w[i]], end, 99 if i in (0, len(story.LINES) - 1) else 17)):
            q = [[x, t, (ts + [b])[k + 1]] for k, (x, t) in enumerate(zip(ws, ts))]
            n = len(l[0].split("|")[0].split()); rows = [q[:n], q[n:]] if i == 0 else [q]
            caps.append(dict(a=0 if i == 0 else a - 0.03, b=b - 0.03 if b != end else end, big=i == 0, rows=rows))
    f = lambda o: o.tolist() if hasattr(o, "tolist") else float(o)
    return json.loads(json.dumps(dict(S=s, E=e, W=w, dur=dur, caps=caps), default=f)), voice

def page_html(name, tm):
    js = "".join(open(f"{HERE}/{f}.js").read() + "\n" for f in ("kit", name, "film")); font = base64.b64encode(open("fonts/Cinzel.ttf", "rb").read()).decode()
    return f"<style>@font-face{{font-family:Cz;src:url(data:font/ttf;base64,{font});font-weight:400 900}}</style><canvas width=1080 height=1920></canvas><script>const TM={json.dumps(tm)};{js}</script>"

NODE = """const {chromium}=require('playwright'),fs=require('fs');(async()=>{const [h,l]=process.argv.slice(1);const b=await chromium.launch(),p=await b.newPage();
p.on('pageerror',e=>{console.error(String(e));process.exit(1)});await p.setContent(fs.readFileSync(h,'utf8'));await p.evaluate(()=>document.fonts.load('800 80px Cz'));
for(const t of JSON.parse(l)){const d=await p.evaluate(t=>{frame(t);return cv.toDataURL('image/jpeg',.95)},t);const q=Buffer.from(d.slice(23),'base64');if(!process.stdout.write(q))await new Promise(r=>process.stdout.once('drain',r))}
await b.close()})()"""

def part(a):
    html, times, out = a
    n = subprocess.Popen(["node", "-e", NODE, html, json.dumps(times)], stdout=subprocess.PIPE)
    enc = ["-c:v", "libx264", "-preset", "medium", "-threads", "1", "-crf", "19", "-pix_fmt", "yuv420p", out] if out.endswith("mp4") else ["-q:v", "2", out]
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-"] + enc, stdin=n.stdout, check=True)
    if n.wait(): raise RuntimeError("chromium failed")
    return out

if __name__ == "__main__":
    name, out = sys.argv[1], os.path.abspath(sys.argv[2]); story = __import__(name); t0 = time.time(); tm, voice = timing(story)
    base = os.path.splitext(out)[0]; html = base + ".html"; open(html, "w").write(page_html(name, tm))
    if len(sys.argv) > 3:
        ts = [float(x) for x in sys.argv[3].split(",")]; part((html, ts, base + ".%02d.jpg")); print(tm["S"], tm["dur"]); sys.exit()
    import cine
    n = int(tm["dur"] * FPS); step = n // (JOBS * 2) + 1; jobs = [(html, [i / FPS for i in range(a, min(n, a + step))], f"{base}.p{a:04d}.mp4") for a in range(0, n, step)]
    with ProcessPoolExecutor(JOBS) as ex: files = list(ex.map(part, jobs))
    cine.soundtrack(base + ".wav", tm["dur"], voice, story.fx(tm), *story.MUSIC)
    open(base + ".txt", "w").write("".join(f"file '{f}'\n" for f in files))
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", base + ".txt", "-i", base + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for f in files + [html, base + ".txt", base + ".wav"]: os.remove(f)
    print(out, round(tm["dur"], 2), "s,", round(time.time() - t0), "s of computing")
