"""Copy the static viewer and its local dependencies to a fresh directory."""
import argparse
from pathlib import Path
from shutil import copy2, copytree

ROOT = Path(__file__).resolve().parents[1]
FILES = ("index.html", "style.css", "app.js", "renderer.js", "diagram.html", "diagram.js")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    target = parser.parse_args().destination
    target.mkdir(parents=True, exist_ok=False)
    for name in FILES:
        copy2(ROOT / name, target / name)
    copytree(ROOT / "vendor", target / "vendor")
    (target / ".nojekyll").touch()
