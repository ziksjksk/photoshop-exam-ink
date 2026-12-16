"""Build a small practice sheet without exam papers or third-party assets."""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

folder = Path("demo")
folder.mkdir(exist_ok=False)
page = Image.new("RGB", (960, 540), "white")
draw = ImageDraw.Draw(page)
draw.rectangle((48, 48, 912, 492), outline="#ccd5df", width=2)
draw.text((88, 82), "01    Sketch the graph of y = |x|", fill="#26394f", font_size=32)
page.save(folder / "sheet.png")

axes = [
    [(180, 380), (780, 380)], [(764, 372), (780, 380), (764, 388)],
    [(480, 442), (480, 152)], [(472, 168), (480, 152), (488, 168)],
]
ink = [["坐标轴", line] for line in axes]
ink.append(["函数图像", [(290, 190), (480, 380), (670, 190)]])
(folder / "ink.json").write_text(json.dumps(ink, ensure_ascii=False), encoding="utf8")
subprocess.run([sys.executable, str(Path(__file__).with_name("build.py")), str(folder)], check=True)
print("Ready: demo/replay.jsx")
