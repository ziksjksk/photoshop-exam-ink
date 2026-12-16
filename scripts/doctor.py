"""Check local prerequisites without starting Photoshop or accessing the network."""
import importlib
import os
from pathlib import Path
import shutil
import sys


def photoshop():
    if sys.platform == "win32":
        import winreg
        try:
            key = winreg.HKEY_CLASSES_ROOT
            clsid = winreg.QueryValue(key, r"Photoshop.Application\CLSID")
            command = winreg.QueryValue(key, rf"CLSID\{clsid}\LocalServer32")
            exe = Path(command.split('"')[1] if '"' in command else command[:command.lower().index(".exe")+4])
            if exe.is_file():
                return exe
        except (OSError, ValueError, IndexError):
            pass
        base = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Adobe"
        return next(base.glob("Adobe Photoshop*/Photoshop.exe"), None)
    if sys.platform == "darwin":
        return next(Path("/Applications").glob("Adobe Photoshop*/Adobe Photoshop*.app"), None)
    return None


def main():
    ok = sys.version_info >= (3, 10)
    print("Python", sys.version.split()[0])
    for name in ("PIL", "numpy", "cv2", "skimage", "av", "psd_tools", "pypdf", "pypdfium2"):
        try:
            mod = importlib.import_module(name)
            print(name, getattr(mod,"__version__","OK"))
            if name=="av":
                mod.codec.Codec("libx264","w")
        except Exception as exc:
            print(name, exc)
            ok = False
    try:
        from regular import glyph
        print("Font OK, strokes:", len(glyph("解")))
    except Exception as exc:
        print("Optional: set EXAM_INK_FONT for text:", exc)
    print("Photoshop:", photoshop() or "not detected; check manually")
    for tool in ("claude", "codex", "ffmpeg"):
        print(tool, "found" if shutil.which(tool) else "optional / not detected")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
