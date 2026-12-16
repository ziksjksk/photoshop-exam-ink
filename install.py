"""Install the skill without overwriting an existing installation."""
import argparse
from importlib import metadata
import re
from pathlib import Path
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
NAME = "photoshop-exam-ink"


OPENCV = ("opencv-python-headless", "opencv-python", "opencv-contrib-python",
          "opencv-contrib-python-headless")


def pending():
    """Check the numeric lower bounds in requirements.txt without invoking pip."""
    needs = []
    for line in (ROOT / "requirements.txt").read_text(encoding="utf8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        package, minimum = line.strip().split(">=")
        choices = OPENCV if package == OPENCV[0] else (package,)
        installed = []
        for candidate in choices:
            try:
                version = metadata.version(candidate)
            except metadata.PackageNotFoundError:
                continue
            installed.append(candidate)
            release = re.match(r"[0-9]+(?:[.][0-9]+)*", version)
            if release and tuple(map(int, release[0].split("."))) >= tuple(map(int, minimum.split("."))):
                break
        else:
            needs.append((installed or [package])[0] + ">=" + minimum)
    return needs


def prepare(check_only=False):
    needs = pending()
    if not needs:
        print("Using installed packages:", sys.executable)
        return
    if check_only:
        raise SystemExit("Missing or outdated: " + ", ".join(needs))
    print("Installing:", ", ".join(needs), flush=True)
    subprocess.run([sys.executable, "-m", "pip", "install", *needs], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("client", nargs="?", choices=["codex", "claude", "both"])
    parser.add_argument("--project", type=Path, help="Install only for this project")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--venv", action="store_true", help="Create or reuse .venv in this repository")
    mode.add_argument("--check", action="store_true", help="Inspect current Python without installing")
    mode.add_argument("--repair", action="store_true", help="Fill dependency gaps without copying the skill")
    mode.add_argument("--use-current", action="store_true", help="Check existing dependencies; skip pip")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error("Python 3.10+ required")
    if args.check or args.repair:
        if args.client or args.project:
            parser.error("Use --check or --repair without a client or project")
        prepare(check_only=args.check)
        subprocess.run([sys.executable, ROOT / "scripts/doctor.py"], check=True)
        return
    if not args.client:
        parser.error("Choose codex, claude or both")
    base = (args.project or Path.home()).resolve()
    roots = {"codex": ".agents", "claude": ".claude"}
    targets = [base / folder / "skills" / NAME for key, folder in roots.items()
               if args.client in (key, "both")]
    for dest in targets:
        if dest.exists() or dest.is_symlink():
            parser.error(f"Already exists, no overwrite: {dest}")
    python = Path(sys.executable)
    if args.venv:
        env = ROOT / ".venv"
        python = env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        if not python.exists():
            venv.create(env, with_pip=True)
        subprocess.run([python, ROOT / "install.py", "--repair"], check=True)
    else:
        try:
            prepare(check_only=args.use_current)
        except subprocess.CalledProcessError:
            parser.error("pip failed. Check permissions or retry with --venv.")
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
