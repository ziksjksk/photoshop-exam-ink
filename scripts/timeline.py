"""Validate an exam plan before encoding. All coordinates are source pixels."""
import json
import math
import re
from pathlib import Path

from PIL import Image, ImageColor


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def plan(root):
    root = Path(root)
    data = load(root / "exam.json")
    check(1 <= data.get("dpi",200) <= 1200, "Invalid resolution")
    pages = {}
    for name, role in data["pages"].items():
        check(re.fullmatch(r"[A-Za-z0-9_-]+", name) and role in ("paper", "card"), name)
        folder = root / name
        with Image.open(folder / "sheet.png") as image:
            size = image.size
        ink = load(folder / "ink.json")
        pen = load(folder / "pen.json") if (folder / "pen.json").exists() else {}
        diameter = float(pen.get("diameter", 3))
        color = pen.get("color", "143973")
        check(0.1 <= diameter <= 500 and re.fullmatch("[0-9a-fA-F]{6}", color), "Invalid pen")
        for layer, points in ink:
            check(isinstance(layer, str) and layer and len(points) >= 2, name)
            check(all(0 <= x < size[0] and 0 <= y < size[1] for x, y in points), name + ": off sheet")
        pages[name] = dict(size=size, role=role, ink=ink, diameter=diameter,
                           rgb=ImageColor.getrgb("#" + color), color=color)
    check({p["role"] for p in pages.values()} == {"paper", "card"}, "Need both paper and card")
    cursors = dict.fromkeys(pages, 0)
    read = set()
    for shot in data["shots"]:
        name = shot["page"]
        p = pages[name]
        start = cursors[name]
        end = shot.get("end", start)
        check(isinstance(end, int) and start <= end <= len(p["ink"]), "Bad stroke range: " + name)
        w, h = p["size"]
        x, y, width, height = shot.get("box", [0, 0, w, h])
        check(0 <= x < x+width <= w and 0 <= y < y+height <= h, "Bad box: " + name)
        for _, points in p["ink"][start:end]:
            check(all(x <= u <= x+width and y <= v <= y+height for u, v in points),
                  name + ": writing outside camera box")
        q = str(shot.get("question", "")).strip()
        pause = float(shot.get("pause", 1.8 if p["role"] == "paper" else .6))
        check(0 <= pause <= 120, "Invalid pause")
        if p["role"] == "paper" and q and pause > 0:
            read.add(q)
        if end > start and not shot.get("signature"):
            check(q and q in read, "Read question before writing: " + q)
        if shot.get("signature"):
            check(not read and all(k == "姓名" for k, _ in p["ink"][start:end]), "Invalid signature")
        shot.update(start=start, end=end, pause=pause, box=(x,y,width,height))
        cursors[name] = end
    check(all(cursors[n] == len(p["ink"]) for n,p in pages.items()), "Unscheduled strokes")
    check(data["shots"] and data["shots"][-1]["end"] > data["shots"][-1]["start"]
          and pages[data["shots"][-1]["page"]]["role"] == "card" and read,
          "End on the last answer stroke")
    return pages, data["shots"]


def samples(points, scale, fps, speed):
    lengths = [math.dist(a,b) for a,b in zip(points,points[1:])]
    total = sum(lengths)
    duration = (.055 + (total*scale)**.79 / 215) / speed
    count = max(2, round(duration*fps))
    i = 0
    completed = 0
    for frame in range(1, count+1):
        t = frame/count
        distance = total*(.6*t+.2*(1-math.cos(math.pi*t)))
        while i < len(lengths)-1 and completed+lengths[i] < distance:
            completed += lengths[i]
            i += 1
        a,b = points[i:i+2]
        ratio = (distance-completed)/lengths[i] if lengths[i] else 1
        yield points[:i+1] + [[u+(v-u)*ratio for u,v in zip(a,b)]] if frame < count else points
