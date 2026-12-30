"""Make the film.

    python build.py                 everything
    python build.py assets          download the voice and the fonts
    python build.py voice           record and align the narration
    python build.py scenes [Name …] render scenes (all of them by default)
    python build.py film            mix the sound and join the scenes
    python build.py sheet           draw the one-page summary

Each step reuses what is already in build/, so after editing one scene run
`scenes ThatScene` and then `film`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tarfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from script import BEATS, CHAPTERS
from studio.paths import ASSETS, BUILD, ROOT, SOUND, TIMELINE

SCENES = {  # in running order
    "Hook": "opening", "KindOfGame": "opening", "Stakes": "opening", "Cards": "rules", "OneHand": "rules",
    "Luck": "odds", "Chance": "odds", "Price": "odds", "Bluff": "minds", "Balance": "minds", "Reading": "minds",
    "Better": "practice", "YourTurn": "practice", "Ending": "practice",
}
TITLE = "What is poker, really?"
FILM = BUILD / "what_is_poker.mp4"
SHEET = BUILD / "poker_on_one_page.png"
FPS = 30

NPM = "https://registry.npmjs.org"
VOICE_MODEL = (f"{NPM}/kokoro-q8-shards/-/kokoro-q8-shards-1.0.0.tgz",
               "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478")
VOICE_STYLES = f"{NPM}/kokoro-js/-/kokoro-js-1.2.1.tgz"
SERIF_FONT = f"{NPM}/computer-modern/-/computer-modern-0.1.3.tgz"
HAND_FONT = "https://fonts.googleapis.com/css2?family=Kalam:wght@400;700"


# --------------------------------------------------------------------------- #
def assets() -> None:
    import io

    import numpy as np

    def fetch(url: str) -> bytes:
        # an old browser string makes Google Fonts answer with .ttf files
        return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/4.0"})).read()

    def members(url: str) -> dict[str, bytes]:
        with tarfile.open(fileobj=io.BytesIO(fetch(url))) as tar:  # read in memory; nothing in it is run
            return {m.name: tar.extractfile(m).read() for m in tar if m.isfile()}

    (ASSETS / "fonts").mkdir(parents=True, exist_ok=True)
    if not any((ASSETS / "fonts").glob("*.ttf")):
        for url in re.findall(r"url\((https://[^)]+\.ttf)\)", fetch(HAND_FONT).decode()):
            (ASSETS / "fonts" / url.rsplit("/", 1)[1]).write_bytes(fetch(url))
        for name, data in members(SERIF_FONT).items():
            if re.search(r"/cmu-serif-[57]00-\w+\.ttf$", name):
                (ASSETS / "fonts" / Path(name).name).write_bytes(data)
    if not (ASSETS / "kokoro-q8.onnx").exists():
        url, sha = VOICE_MODEL
        files = members(url)
        model = b"".join(files[name] for name in sorted(files) if re.search(r"\.part\d\.bin$", name))
        if hashlib.sha256(model).hexdigest() != sha:
            raise SystemExit("The voice model does not match its published checksum.")
        (ASSETS / "kokoro-q8.onnx").write_bytes(model)
    if not (ASSETS / "voices.npz").exists():
        styles = {Path(name).stem: np.frombuffer(data, dtype=np.float32).reshape(-1, 1, 256)
                  for name, data in members(VOICE_STYLES).items() if re.search(r"/voices/[ab][fm]_\w+\.bin$", name)}
        np.savez(ASSETS / "voices.npz", **styles)


def voice() -> None:
    from studio.voice import record_all
    record_all(BEATS.values())


def clip(scene: str) -> Path:
    return BUILD / "scenes" / scene / "videos" / SCENES[scene] / f"1080p{FPS}" / f"{scene}.mp4"


def scenes(names: list[str], jobs: int) -> None:
    def render(name: str) -> tuple[str, int]:
        log = BUILD / "logs" / f"{name}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("w") as out:
            code = subprocess.run(
                [sys.executable, "-m", "manim", "render", "-v", "WARNING", "--progress_bar", "none", "--disable_caching",
                 "-r", "1920,1080", "--fps", str(FPS), "--media_dir", str(BUILD / "scenes" / name),
                 f"scenes/{SCENES[name]}.py", name],
                cwd=ROOT, env=os.environ | {"PYTHONPATH": str(ROOT)}, stdout=out, stderr=subprocess.STDOUT).returncode
        print(f"  {name}: {'done' if code == 0 else f'FAILED, see {log}'}", flush=True)
        return name, code

    with ThreadPoolExecutor(jobs) as pool:
        failed = [name for name, code in pool.map(render, names) if code]
    if failed:
        raise SystemExit(f"Failed: {', '.join(failed)}")


# --------------------------------------------------------------------------- #
def seconds(path: Path) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                          "stream=duration", "-of", "csv=p=0", str(path)]))


def loudness(path: Path) -> float:
    """Integrated loudness in LUFS."""
    report = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                            capture_output=True, text=True, check=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", report)[-1])


def _stamp(t: float) -> str:
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def subtitles(starts: list[tuple[str, float]]) -> str:
    """Sentence-sized captions, timed by each sentence's share of its recording."""
    from studio.voice import load
    cues = []
    for scene, offset in starts:
        for event in json.loads((TIMELINE / f"{scene}.json").read_text())["events"]:
            if event["kind"] != "voice":
                continue
            beat = BEATS[event["id"]]
            pieces = []
            for sentence in re.split(r"(?<=[.?!])\s+", beat.text):
                pieces += _halves(sentence)
            t, total = offset + event["t"], sum(map(len, pieces))
            for piece in pieces:
                length = load(beat).duration * len(piece) / total
                cues.append((t, t + length, piece))
                t += length
    return "\n".join(f"{i}\n{_stamp(a)} --> {_stamp(b - 0.03)}\n{text}\n" for i, (a, b, text) in enumerate(cues, 1))


def _halves(sentence: str, limit: int = 84) -> list[str]:
    if len(sentence) <= limit:
        return [sentence]
    gaps = [m.end() for m in re.finditer(r", ", sentence)] or [m.end() for m in re.finditer(r" ", sentence)]
    cut = min(gaps, key=lambda i: abs(i - len(sentence) / 2))
    return _halves(sentence[:cut].strip()) + _halves(sentence[cut:].strip())


def film() -> None:
    from studio.sound import mix
    starts, t = [], 0.0
    for scene in SCENES:
        starts.append((scene, t))
        t += seconds(clip(scene))
    SOUND.mkdir(parents=True, exist_ok=True)
    mix(starts, t, SOUND / "mix.wav")

    (BUILD / "clips.txt").write_text("".join(f"file '{clip(s)}'\n" for s in SCENES))
    FILM.with_suffix(".srt").write_text(subtitles(starts))
    ends = [s for _, s in starts[1:]] + [t]
    titles = {c.scene: c.title for c in CHAPTERS}
    (BUILD / "chapters.txt").write_text(f";FFMETADATA1\ntitle={TITLE}\n" + "".join(
        f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a * 1000)}\nEND={round(b * 1000)}\ntitle={titles[scene]}\n"
        for (scene, a), b in zip(starts, ends)))
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(BUILD / "clips.txt"),
        "-i", str(SOUND / "mix.wav"), "-i", str(FILM.with_suffix(".srt")), "-i", str(BUILD / "chapters.txt"),
        "-map", "0:v", "-map", "1:a", "-map", "2:s", "-map_metadata", "3", "-map_chapters", "3",
        "-c:v", "copy",  # Manim's scenes are already H.264
        "-af", f"volume={-16 - loudness(SOUND / 'mix.wav'):.2f}dB,alimiter=limit=0.84:level=false",
        "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-disposition:s:0", "0",
        "-movflags", "+faststart", str(FILM)], check=True)
    print(f"  {FILM.relative_to(ROOT)}  {t / 60:.1f} min, {FILM.stat().st_size / 1e6:.0f} MB")


def sheet() -> None:
    subprocess.run([sys.executable, "-m", "manim", "render", "-s", "-v", "WARNING", "--progress_bar", "none", "-r", "3840,2160",
                    "--media_dir", str(BUILD / "sheet"), "scenes/cheat_sheet.py", "CheatSheet"],
                   cwd=ROOT, env=os.environ | {"PYTHONPATH": str(ROOT)}, check=True)
    newest = max((BUILD / "sheet" / "images").rglob("*.png"), key=lambda p: p.stat().st_mtime)
    SHEET.write_bytes(newest.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", nargs="?", default="all", choices=["all", "assets", "voice", "scenes", "film", "sheet"])
    parser.add_argument("names", nargs="*", help="scenes to render")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2, help="scenes rendered at once")
    args = parser.parse_args()
    unknown = set(args.names) - set(SCENES)
    if unknown:
        parser.error(f"unknown scenes: {', '.join(sorted(unknown))}")
    if args.step in ("all", "assets"):
        assets()
    if args.step in ("all", "voice"):
        voice()
    if args.step in ("all", "scenes"):
        scenes(args.names or list(SCENES), args.jobs)
    if args.step in ("all", "film"):
        film()
    if args.step in ("all", "sheet"):
        sheet()
