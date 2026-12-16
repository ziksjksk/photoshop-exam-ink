"""Create optional name strokes from a caller-supplied display name."""
import argparse
import json
import math
import os
from pathlib import Path

COLOR = "143973"


def smooth(pts,amount=.19):
 import numpy as np
 a=np.array(pts,float)
 if len(a)>2:
  for _ in range(2):
   a=np.vstack([a[0],np.stack([a[:-1]*(1-amount)+a[1:]*amount,a[:-1]*amount+a[1:]*(1-amount)],1).reshape(-1,2),a[-1]])
 return a
def _original_signature(x,y,width,height):
 import numpy as np
 paths=[
 [(116,72),(87,58),(43,87),(40,111),(51,143),(90,157),(107,154),(116,101),(57,115)],
 [(160,59),(141,161)],[(147,56),(190,57),(205,74),(202,95),(187,107),(154,105)],
 [(241,72),(317,60)],[(289,65),(268,168)],[(344,121),(397,118)],
 [(498,59),(456,73),(428,99),(428,119),(468,163),(486,164),(500,115),(491,99),(470,94),(454,106),(432,139)],
 [(533,156),(533,166)],[(572,81),(593,67),(629,66),(619,84),(591,111),(619,113),(628,155),(616,164),(574,166),(562,145)],
 [(719,162),(751,92),(770,62),(789,131),(797,161)],[(733,116),(790,117)],
 [(885,101),(841,104),(829,120),(842,138),(870,148),(873,167),(862,174),(843,171),(825,158)],
 [(938,63),(916,135),(916,158),(931,169),(949,156)],[(899,111),(960,104)],
 [(988,98),(971,168)],[(978,136),(1017,96),(1031,95)],
 [(1109,100),(1074,99),(1050,111),(1056,152),(1066,166),(1084,164),(1104,116),(1102,162)]]
 return [['姓名',np.round((smooth(p)-[40,56])*[width/1070,height/117]+[x,y],2).tolist()] for p in paths]


def signature(x, y, width, height, name=None):
    """Fit one name inside a box, preserving baseline and aspect ratio."""
    if not name or not name.strip():
        return []
    if not all(map(math.isfinite, (x, y, width, height))) or min(width, height) <= 0:
        raise ValueError("Invalid name box")
    import numpy as np
    if name.strip() == "GPT-6.3 Astra":
        return _original_signature(x, y, width, height)
    if __package__:
        from .regular import glyph
    else:
        from regular import glyph

    from PIL import ImageFont
    font_path = os.getenv("EXAM_INK_FONT") or os.path.join(
        os.getenv("WINDIR", "C:/Windows"), "Fonts", "simkai.ttf"
    )
    font = ImageFont.truetype(font_path, 128)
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
