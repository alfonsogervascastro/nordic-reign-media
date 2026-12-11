#!/usr/bin/env python3
"""Control de calidad de vídeos antes de programarlos (aviso, no bloqueo).

Uso:  python3 engine/qc.py <vídeo.mp4> [<vídeo2.mp4> ...] [--out <carpeta>] [--max <segundos>]

Para cada vídeo comprueba con ffprobe/ffmpeg:
  - pistas de vídeo y audio, 1080x1920, ~30 fps
  - duración (aviso si pasa de --max; por defecto 30 s, 60 s si el nombre lleva "saga")
  - sonoridad integrada (objetivo -14 LUFS, aviso fuera de -17..-11) y pico verdadero
  - tramos negros (>= 0,5 s), imagen congelada (>= 4 s) y silencios (>= 1,5 s a -45 dB)
y guarda una hoja con los fotogramas de 0, 0,8 y 2 s y del último segundo
(<out>/<nombre>_qc.jpg) para mirarla antes de programar: gancho legible,
cara no tapada por el texto, nada de desnudos, primer fotograma no vacío.

Un plano oscuro o una pausa intencionados son válidos: el informe solo avisa.
"""
import json
import os
import re
import subprocess
import sys

from PIL import Image


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(r.stdout or "{}")


def detect(path):
    """Una pasada de ffmpeg con blackdetect, freezedetect, silencedetect y ebur128."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
             "-filter_complex",
             "[0:v]blackdetect=d=0.5:pix_th=0.06,freezedetect=n=0.002:d=4[v];"
             "[0:a]silencedetect=noise=-45dB:d=1.5,ebur128=peak=true[a]",
             "-map", "[v]", "-map", "[a]", "-f", "null", "-"])
    log = r.stderr
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    freeze = re.findall(r"freeze_start: ([\d.]+)", log)
    silence = re.findall(r"silence_start: ([\d.]+)", log)
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
    return {
        "black": [(float(a), float(b)) for a, b in black],
        "freeze": [float(x) for x in freeze],
        "silence": [float(x) for x in silence],
        "lufs": float(lufs[-1]) if lufs else None,
        "peak": float(peak[-1]) if peak else None,
    }


def sheet(path, dur, out_jpg):
    times = [0.0, 0.8, 2.0, max(0.0, dur - 1.0)]
    tiles = []
    for i, t in enumerate(times):
        f = f"{out_jpg}.{i}.png"
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", path,
             "-frames:v", "1", "-vf", "scale=360:-1", f])
        if os.path.exists(f):
            tiles.append(Image.open(f).convert("RGB"))
            os.remove(f)
    if not tiles:
        return False
    w = sum(t.width for t in tiles) + 10 * (len(tiles) - 1)
    h = max(t.height for t in tiles)
    img = Image.new("RGB", (w, h), (40, 40, 40))
    x = 0
    for t in tiles:
        img.paste(t, (x, 0))
        x += t.width + 10
    img.save(out_jpg, quality=88)
    return True


def check(path, out_dir, max_dur=None):
    name = os.path.splitext(os.path.basename(path))[0]
    warn, ok = [], []
    info = probe(path)
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    if max_dur is None:
        max_dur = 60.0 if "saga" in name else 30.0

    if not v:
        warn.append("sin pista de vídeo")
    else:
        w, h = v.get("width"), v.get("height")
        num, den = (v.get("r_frame_rate", "0/1").split("/") + ["1"])[:2]
        fps = float(num) / float(den or 1)
        (ok if (w, h) == (1080, 1920) else warn).append(f"{w}x{h}")
        (ok if abs(fps - 30) < 0.5 else warn).append(f"{fps:.2f} fps")
    if not a:
        warn.append("sin pista de audio")
    (ok if 0 < dur <= max_dur + 0.5 else warn).append(f"{dur:.1f} s (máx. {max_dur:.0f})")

    if not (v and a):
        warn.append("negros, imagen quieta, silencios y sonoridad NO medidos (falta una pista)")
    if v and a:
        d = detect(path)
        if d["lufs"] is None:
            warn.append("sonoridad NO medida (ffmpeg no devolvió LUFS)")
        else:
            (ok if -17 <= d["lufs"] <= -11 else warn).append(f"{d['lufs']:.1f} LUFS")
        if d["peak"] is None:
            warn.append("pico NO medido")
        elif d["peak"] > -0.5:
            warn.append(f"pico {d['peak']:.1f} dBFS (riesgo de saturación)")
        for s, e in d["black"]:
            warn.append(f"negro {s:.1f}–{e:.1f} s")
        for s in d["freeze"]:
            warn.append(f"imagen quieta ≥4 s desde {s:.1f} s")
        for s in d["silence"]:
            warn.append(f"silencio desde {s:.1f} s")

    os.makedirs(out_dir, exist_ok=True)
    jpg = os.path.join(out_dir, f"{name}_qc.jpg")
    if not sheet(path, dur, jpg):
        warn.append("no se pudo sacar la hoja de fotogramas")
        jpg = None
    return {"file": path, "ok": ok, "warn": warn, "sheet": jpg}


def main(argv):
    out_dir = "/tmp/nr-qc"
    max_dur = None
    files = []
    it = iter(argv)
    for x in it:
        if x == "--out":
            out_dir = next(it)
        elif x == "--max":
            max_dur = float(next(it))
        else:
            files.append(x)
    if not files:
        print(__doc__)
        return 2
    n_warn = 0
    for f in files:
        r = check(f, out_dir, max_dur)
        n_warn += len(r["warn"])
        flag = "AVISO" if r["warn"] else "OK"
        print(f"[{flag}] {os.path.basename(f)}")
        print("   bien:  " + ", ".join(r["ok"]))
        for w in r["warn"]:
            print("   aviso: " + w)
        if r["sheet"]:
            print("   hoja:  " + r["sheet"])
    print(f"\n{len(files)} vídeo(s), {n_warn} aviso(s). Mira las hojas antes de programar.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
