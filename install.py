"""Install the skill without overwriting an existing installation."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
NAME = "photoshop-exam-ink"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("client", choices=["codex", "claude", "both"])
    parser.add_argument("--project", type=Path, help="Install only for this project")
    parser.add_argument("--use-current", action="store_true", help="Check existing dependencies; skip pip")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error("Python 3.10+ required")
    base = (args.project or Path.home()).resolve()
    roots = {"codex": ".agents", "claude": ".claude"}
    targets = [base / folder / "skills" / NAME for key, folder in roots.items()
               if args.client in (key, "both")]
    for dest in targets:
        if dest.exists() or dest.is_symlink():
            parser.error(f"Already exists, no overwrite: {dest}")
    python = Path(sys.executable)
    if not args.use_current:
        env = ROOT / ".venv"
        python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        if not python.exists():
            venv.create(env, with_pip=True)
        subprocess.run([python, "-m", "pip", "install", "-r", ROOT / "requirements.txt"], check=True)
    subprocess.run([python, ROOT / "scripts/doctor.py"], check=True)
    for dest in targets:
        dest.mkdir(parents=True)
        for name in ("SKILL.md", "LICENSE", "requirements.txt"):
            shutil.copy2(ROOT / name, dest / name)
        for name in ("scripts", "agents", "assets"):
            shutil.copytree(ROOT / name, dest / name, ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "*.gif", "*.mp4", "preview.png"))
        (dest / "python-path.txt").write_text(str(python.resolve() if sys.platform == "win32" else python), encoding="utf8")
        print("Installed:", dest)


if __name__ == "__main__":
    main()
