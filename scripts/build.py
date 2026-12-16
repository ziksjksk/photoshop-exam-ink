import json,sys,math
from pathlib import Path
from PIL import Image
root=Path(sys.argv[1])
w,h=Image.open(root/'sheet.png').size
ink=json.loads((root/'ink.json').read_text(encoding='utf8'))
for name,path in ink:
 if not isinstance(name,str) or len(path)<2 or not all(0<=x<w and 0<=y<h for x,y in path):raise ValueError((name,path))
pen=root/'pen.json'
style=json.loads(pen.read_text(encoding='utf8')) if pen.exists() else {}
width=float(style.get('diameter',3))
color=style.get('color','143973')
if not 0.1<=width<=500 or len(color)!=6 or not all(c in '0123456789ABCDEFabcdef' for c in color):raise ValueError(style)
js="""#target photoshop
(function(){
var strokes=DATA, speedMs=35,units=app.preferences.rulerUnits,fg=app.foregroundColor,tool=app.currentTool;
try{
app.preferences.rulerUnits=Units.PIXELS;
var f=new File(File($.fileName).parent.fsName+'/sheet.png');
var source=app.open(f),doc=source.duplicate('Exam ink');
var color=new SolidColor();color.rgb.hexValue='PENCOLOR';app.foregroundColor=color;
app.currentTool='paintbrushTool';
var id=stringIDToTypeID,ref=new ActionReference(),d=new ActionDescriptor(),b=new ActionDescriptor();
ref.putEnumerated(id('brush'),id('ordinal'),id('targetEnum'));d.putReference(id('null'),ref);
b.putUnitDouble(id('diameter'),id('pixelsUnit'),PENWIDTH);b.putUnitDouble(id('hardness'),id('percentUnit'),100);d.putObject(id('to'),id('brush'),b);executeAction(id('set'),d,DialogModes.NO);
var layers={};
for(var i=0;i<strokes.length;i++){
 var s=strokes[i],key='layer_'+s[0],points=[];
 if(!layers[key]){layers[key]=doc.artLayers.add();layers[key].name=s[0];}
 doc.activeLayer=layers[key];
 for(var j=0;j<s[1].length;j++){
 var a=s[1][j],p=new PathPointInfo();p.kind=PointKind.CORNERPOINT;
 p.anchor=a;p.leftDirection=a;p.rightDirection=a;points.push(p);}
 var sub=new SubPathInfo();sub.closed=false;sub.operation=ShapeOperation.SHAPEADD;sub.entireSubPath=points;
 doc.pathItems.add('tempInk'+i,[sub]);var path=doc.pathItems.getByName('tempInk'+i);
 try{path.strokePath(ToolType.BRUSH,false);}finally{path.remove();}
 if(speedMs){app.refresh();$.sleep(speedMs);}
}
}finally{app.preferences.rulerUnits=units;app.foregroundColor=fg;app.currentTool=tool;}
})();
"""
(root/'replay.jsx').write_text(js.replace('PENWIDTH',str(width)).replace('PENCOLOR',color).replace('DATA',json.dumps(ink,allow_nan=False)),encoding='utf8')
print(len(ink),'strokes')

