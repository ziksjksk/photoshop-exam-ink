"""Create optional name strokes from a caller-supplied display name."""
import argparse
import json
import math
from pathlib import Path

COLOR = "143973"


def signature(x, y, width, height, name=None):
    """Fit one name inside a box, preserving baseline and aspect ratio."""
    if not name or not name.strip():
        return []
    if not all(map(math.isfinite, (x, y, width, height))) or min(width, height) <= 0:
        raise ValueError("Invalid name box")
    import numpy as np
    if __package__:
        from .regular import glyph, ink_font
    else:
        from regular import glyph, ink_font

    font = ink_font()
    paths = []
    cursor = 0
    for ch in name.strip():
        if ch.isspace():
            cursor += font.getlength(" ")
            continue
        if not ch.isprintable() or bytes(font.getmask(ch)) == bytes(font.getmask(chr(0x10ffff))):
            raise ValueError(f"Unsupported character {ch!r}, check EXAM_INK_FONT")
        left, top, right, bottom = font.getbbox(ch)
        mask = font.getmask(ch).getbbox()
        if not mask:
            raise ValueError(f"No glyph for {ch!r}")
        offset = np.array([cursor + left + (mask[0]+mask[2])/2, top + (mask[1]+mask[3])/2])
        if ch in ".·":
            paths.append(np.array([[-2., 0.], [2., 0.]]) + offset)
        else:
            paths.extend((p - .5)*110 + offset for p in glyph(ch))
        cursor += font.getlength(ch) + 4
    points = np.vstack(paths)
    low = points.min(axis=0)
    span = np.ptp(points, axis=0)
    scale = min(np.array([width, height]) / np.maximum(span, 1))
    origin = [x, y + (height - span[1]*scale)/2]
    return [["姓名", np.round((p-low)*scale + origin, 3).tolist()] for p in paths]


def profile(root, scale, box=None, name=None):
    root = Path(root)
    diameter = round(1.33 * scale, 2)
    if not .1 <= diameter <= 500:
        raise ValueError("Invalid scale")
    if box is not None:
        if not name or not name.strip():
            raise ValueError("Provide --name or omit the box for pen-only mode")
        path = root / "ink.json"
        data = json.loads(path.read_text(encoding="utf8")) if path.exists() else []
        data = signature(*box, name=name) + [s for s in data if s[0] != "姓名"]
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")
    elif name is not None:
        raise ValueError("Provide x y width height for the signature")
    (root / "pen.json").write_text(json.dumps(dict(color=COLOR, diameter=diameter)), encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder")
    parser.add_argument("scale", type=float)
    parser.add_argument("box", type=float, nargs="*", help="x y width height")
    parser.add_argument("--name", help="Confirmed model name or chosen alias")
    args = parser.parse_args()
    if len(args.box) not in (0, 4):
        parser.error("Expected x y width height")
    try:
        profile(args.folder, args.scale, args.box or None, args.name)
    except ValueError as exc:
        parser.error(str(exc))
