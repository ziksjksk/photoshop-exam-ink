"""Original two-question fixture. The answers are planned strokes, not OCR."""
import json
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont


def example(root):
    root.mkdir(parents=True,exist_ok=False)
    pages = {"p1":"paper","c1":"card","c2":"card"}
    shots = []
    for page,role in pages.items():
        folder = root/page
        folder.mkdir()
        sheet = Image.new("RGB",(1200,1300),"white")
        d = ImageDraw.Draw(sheet)
        ink = []
        def text(x,y,value,size=34,color="#212e42"):
            d.text((x,y),value,fill=color,font=ImageFont.load_default(size=size))
        def line(layer,*pts):
            ink.append([layer,pts])
        def shot(box,question="",pause=1.6,signature=False):
            shots.append(dict(page=page,box=box,question=question,pause=pause,
                              signature=signature,end=len(ink)))
        d.rectangle((55,55,1145,1245),outline="#a6b5c5" if role=="paper" else "#b96262",width=2)
        text(100,98,"MATH     /     PRACTICE  01" if role=="paper" else "ANSWER SHEET     /     "+page[-1],34)
        d.line((100,165,1100,165),fill="#b96262",width=2)
        if page=="p1":
            text(100,247,"1    If  2x + 3 = 11,  what is x?",42)
            text(150,475,"A.   3                    B.   4                    C.   5")
            text(100,738,"2    Sketch the graph of y = |x|.",42)
            line("审题",(214,306),(295,308),(424,305))
            line("草稿",(575,360),(590,349),(607,350),(610,362),(578,395),(611,394))
            line("草稿",(623,361),(648,393))
            line("草稿",(650,360),(623,393))
            line("草稿",(664,369),(697,369))
            line("草稿",(665,385),(695,384))
            line("草稿",(730,370),(712,357),(718,348),(738,347),(745,355),(739,366),
                 (714,381),(717,392),(733,396),(745,388),(741,377),(730,370))
            line("选择",(287,497),(297,507),(326,472))
            shot([55,120,1090,560],"1",2.2)
            line("审题",(533,798),(669,798))
            shot([55,535,1090,680],"2",2)
        if page=="c1":
            text(100,234,"Name",32)
            d.line((227,290,790,290),fill="#b96262",width=2)
            text(100,520,"1",40)
            for i,label in enumerate("ABC"):
                x=245+190*i
                text(x,520,label,36)
                d.rectangle((x+48,527,x+105,562),outline="#b96262",width=2)
            for points in [[(240,265),(249,238),(256,230),(263,265)],[(245,252),(261,251)],
                           [(275,239),(304,238)],[(291,238),(286,268)],[(270,268),(299,268)]]:
                line("姓名",*points)
            shot([70,104,840,415],pause=.55,signature=True)
            line("填涂",*[(487+48*(i%2),531+i*3) for i in range(10)])
            shot([68,343,950,465],"1",.5)
        if page=="c2":
            text(100,245,"2    Graph",40)
            line("坐标轴",(212,845),(975,845))
            line("坐标轴",(955,834),(975,845),(953,856))
            line("坐标轴",(580,991),(580,357))
            line("坐标轴",(569,378),(580,357),(591,378))
            line("标注",(987,832),(1010,861))
            line("标注",(1012,832),(986,861))
            line("标注",(607,347),(619,371),(637,346))
            line("标注",(637,346),(615,388),(603,390))
            line("标注",(556,865),(543,861),(531,868),(529,886),(541,893),(553,889),(557,873),(556,865))
            line("函数图像",(242,507),(580,845),(918,507))
            shot([56,185,1088,895],"2",.8)
        sheet.save(folder/"sheet.png")
        (folder/"ink.json").write_text(json.dumps(ink,ensure_ascii=False),encoding="utf8")
        (folder/"pen.json").write_text(json.dumps(dict(color="143973",diameter=4)),encoding="utf8")
    data = dict(pages=pages,shots=[shots[i] for i in (2,0,3,1,4)])
    (root/"exam.json").write_text(json.dumps(data,indent=2),encoding="utf8")


if __name__=="__main__":
    example(Path(sys.argv[1]))
