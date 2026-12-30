from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"          # generated, git-ignored
ASSETS = BUILD / "assets"       # downloaded voice model and fonts
VOICE = BUILD / "voice"
SOUND = BUILD / "sound"
TIMELINE = BUILD / "timeline"
