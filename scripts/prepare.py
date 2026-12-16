"""Rasterize local, blank PDFs to a reusable plan workspace. No OCR or solutions."""
import argparse
import json
from pathlib import Path
import pypdfium2 as pdfium


def prepare(paper, card, dest, dpi=200):
    if not 72 <= dpi <= 400:
        raise ValueError("Choose 72 to 400 dpi")
    dest.mkdir(parents=True, exist_ok=False)
    pages = {}
    for role, path in (("paper",paper),("card",card)):
        with pdfium.PdfDocument(str(path)) as doc:
            for i in range(len(doc)):
                name = role[0]+str(i+1)
                pages[name] = role
                folder = dest/name
                folder.mkdir()
                page = doc[i]
                try:
                    bitmap = page.render(scale=dpi/72)
                    try:
                        bitmap.to_pil().convert("RGB").save(folder/"sheet.png")
                    finally:
                        bitmap.close()
                finally:
                    page.close()
                (folder/"ink.json").write_text("[]",encoding="utf8")
                (folder/"pen.json").write_text(json.dumps({
                    "color":"143973","diameter":round(dpi/60,2)}),encoding="utf8")
    data = dict(pages=pages,shots=[],dpi=dpi)
    (dest/"exam.json").write_text(json.dumps(data,indent=2),encoding="utf8")
    print("Pages prepared:", len(pages), "Plan ink.json and exam.json before rendering.")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper",type=Path)
    parser.add_argument("card",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--dpi",type=int,default=200)
    args=parser.parse_args()
    prepare(args.paper,args.card,args.output,args.dpi)
