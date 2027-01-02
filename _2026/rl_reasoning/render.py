#!/usr/bin/env python3
"""
render.py still <shot>[@seconds|@word] [...] [--scale .5]   -> render/still_<shot>.png (several = one strip)
render.py sheet <shot|act> [--n 8]                          -> render/sheet_<id>.png, n frames across the shot (an act: one row per shot)
render.py clip <shot>                                       -> render/clip_<shot>.mp4 (half size)
render.py film [--jobs 4] [--scale 1]                       -> render/film_silent.mp4 (incremental: one cached segment per shot)
render.py mux                                           -> render/stamped_in.mp4 (picture + sound/build/mix.wav, refuses if lengths differ)
render.py times                                             -> table of shot timings
"""
import argparse, hashlib, inspect, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("NUMBA_NUM_THREADS", "1")
import numpy as np
import skia

from film import FILM, FPS, HERE, compose, load_shots, timeline

OUT = HERE / "render"; OUT.mkdir(exist_ok=True)


def find(sid):
    return next(s for s in timeline().shots if s.shot.id == sid)


def grab(t, S):
    f = compose(t, S); f.surface.flushAndSubmit(); return f.buf[..., :3].copy()


def save(arr, path):
    a = np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)]); skia.Image.fromarray(np.ascontiguousarray(a)).save(str(path), skia.kPNG); print(path)


def when(spec):
    sid, _, w = spec.partition("@"); s = find(sid)
    if not w: return (s.start + s.end) / 2
    if w.endswith('%'): return s.start + s.duration * float(w[:-1]) / 100
    try: return s.start + float(w)
    except ValueError: return s.start + s.cue(w) + .35


def segment(args):
    i, S, path = args; TL = timeline(); s = TL.shots[i]
    f0, f1 = round(s.start * FPS), round(s.end * FPS)
    tmp = str(path) + ".tmp.mp4"; w, h = int(1080 * S), int(1920 * S)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-threads", "1", "-g", "60", "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", tmp], stdin=subprocess.PIPE)
    t0 = time.time()
    for n in range(f0, f1):
        f = compose((n + .001) / FPS, S); f.surface.flushAndSubmit(); pr.stdin.write(f.buf.tobytes())
    pr.stdin.close(); assert pr.wait() == 0, s.shot.id
    os.replace(tmp, path); return s.shot.id, f1 - f0, time.time() - t0


def key(i, S):
    """Changes when anything the segment depends on changes: engine, its module, its neighbours, its timing."""
    TL = timeline(); h = hashlib.md5(str(S).encode()); reg = load_shots()
    for f in ("engine/core.py", "film.py", "assets/r1_curves.json", "shots/cast.py"):
        p = HERE / f; h.update(p.read_bytes() if p.exists() else b"")
    near = "".join(inspect.getsource(sys.modules[reg[TL.shots[k].shot.id].__module__]) for k in (i - 1, i, i + 1) if 0 <= k < len(TL.shots) and TL.shots[k].shot.id in reg)
    pages = json.loads((HERE / "assets/manifest.json").read_text()); h.update(json.dumps({k: v for k, v in pages.items() if k in near}, sort_keys=True).encode())   # only the scans these shots name
    if "mathkit" in near: h.update((HERE / "shots/mathkit.py").read_bytes() + (HERE / "maths.py").read_bytes())
    for k in (i - 1, i, i + 1):
        if 0 <= k < len(TL.shots):
            s = TL.shots[k]; fn = reg.get(s.shot.id); h.update(repr((s.shot, [(b.start - TL.shots[i].start, b.words) for b in s.beats], s.duration, round(s.start * FPS))).encode())
            if fn: h.update(inspect.getsource(sys.modules[fn.__module__]).encode() if k == i else inspect.getsource(fn).encode())
    return h.hexdigest()[:12]


def seconds(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout)


def mux(video, audio, out, want):
    """Join picture and sound for delivery. Refuses if either has drifted from the timeline, because then nothing would be in sync."""
    v, a = seconds(video), seconds(audio)
    if abs(v - want) > .1 or abs(a - want) > .1: raise SystemExit(f"lengths differ: timeline {want:.2f}, picture {v:.2f}, sound {a:.2f}. Render and mix again.")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-metadata", "title=Stamped In", str(out)], check=True)
    print(out, f"{seconds(out):.2f} s, {out.stat().st_size / 1e6:.0f} MB")


def main():
    p = argparse.ArgumentParser(); p.add_argument("cmd"); p.add_argument("what", nargs="*"); p.add_argument("--scale", type=float); p.add_argument("--n", type=int, default=8); p.add_argument("--jobs", type=int, default=4)
    o = p.parse_args(); TL = timeline()
    if o.cmd == "times":
        for s in TL.shots: print(f"{int(s.start // 60)}:{s.start % 60:05.2f}  {s.duration:6.2f}s  {s.shot.id:14s} {'' if s.shot.id in load_shots() else '(not built)'}")
        print(f"total {TL.duration / 60:.2f} min", *FILM.validate(), *TL.validate(), sep="\n"); return
    if o.cmd == "still":
        S = o.scale or .5; save(np.concatenate([grab(when(w), S) for w in o.what], 1), OUT / f"still_{o.what[0].replace('@', '_')}.png")
    elif o.cmd == "sheet":
        S = o.scale or .25
        for w in o.what:
            ss = [s for s in TL.shots if s.shot.id == w or s.shot.id.startswith(w + "_")]
            rows = [np.concatenate([grab(s.start + (k + .5) / o.n * s.duration, S) for k in range(o.n)], 1) for s in ss]; save(np.concatenate(rows, 0), OUT / f"sheet_{w}.png")
    elif o.cmd == "clip":
        for w in o.what:
            i = TL.shots.index(find(w)); segment((i, o.scale or .5, OUT / f"clip_{w}.mp4")); print(OUT / f"clip_{w}.mp4")
    elif o.cmd == "film":
        S = o.scale or 1.0; seg = OUT / f"seg_{S}"; seg.mkdir(exist_ok=True); paths = [seg / f"{i:02d}_{s.shot.id}_{key(i, S)}.mp4" for i, s in enumerate(TL.shots)]
        todo = sorted([(i, S, q) for i, q in enumerate(paths) if not q.exists()], key=lambda a: -TL.shots[a[0]].duration); print(f"{len(todo)} of {len(paths)} segments to render", flush=True)
        with ProcessPoolExecutor(o.jobs) as ex:
            for sid, n, dt in ex.map(segment, todo): print(f"{sid} {n}f {dt:.0f}s ({dt / n:.2f}s/f)", flush=True)
        (seg / "list.txt").write_text("".join(f"file '{q.name}'\n" for q in paths))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(seg / "list.txt"), "-c", "copy", str(OUT / f"film_silent_{S}.mp4")], check=True); print("done", OUT / f"film_silent_{S}.mp4")

    elif o.cmd == "mux":
        S = o.scale or 1.0; mux(OUT / f"film_silent_{S}.mp4", HERE / "sound/build/mix.wav", OUT / "stamped_in.mp4", TL.duration)

if __name__ == "__main__":
    main()
