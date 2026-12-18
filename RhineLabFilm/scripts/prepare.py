"""Prepare local fonts, graphic marks, and the local soundtrack. No video frames decoded."""
from pathlib import Path
import json,os,sys
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import shutil
import numpy as np,cv2

root=Path(__file__).resolve().parents[1]
os.chdir(root)
A=Path('assets')
class Trace(BasePen):
 def __init__(self,gs=None):
  super().__init__(gs);self.paths=[]
 def _moveTo(self,p): self.paths.append([p])
 def _lineTo(self,p): self.paths[-1].append(p)
 def _curveToOne(self,b,c,d):
  a=self.paths[-1][-1]
  for t in np.arange(1,13)/12:
   self._lineTo(tuple((1-t)**3*x+3*t*(1-t)**2*y+3*t*t*(1-t)*z+t**3*w for x,y,z,w in zip(a,b,c,d)))
 def _qCurveToOne(self,b,c):
  a=self.paths[-1][-1]
  for t in np.arange(1,9)/8:
   self._lineTo(tuple((1-t)**2*x+2*t*(1-t)*y+t*t*z for x,y,z in zip(a,b,c)))
 def _closePath(self):pass
def outline(path):
 p=Trace();parse_path(path,p);return p.paths
out={}
private=A/'private'
private.mkdir(exist_ok=True)
fontdir=Path(os.environ.get('NOVECENTO_DIR','assets/input-fonts'))
for weight in ('Normal','Medium','DemiBold','Bold'):
 name=f'Novecentosanswide-{weight}.otf'
 if not (private/name).exists():shutil.copyfile(fontdir/name,private/name)
# Blender does not expose OpenType feature selection for text curves.
# Map existing alternate glyphs to their normal keys in local packed faces.
sys.path.append(str(root/'cache/modules'))
def alternates(weight,variant,replacements,adjust=0):
 from fontTools.ttLib import TTFont
 face=TTFont(private/f'Novecentosanswide-{weight}.otf',recalcTimestamp=False)
 for table in face['cmap'].tables:
  if table.isUnicode():
   for char,name in replacements.items():
    assert name in face.getGlyphOrder()
    table.cmap[ord(char)]=name
 # Bake a small optical weight correction into the local font. Blender's
 # curve offset crosses itself at tight joins such as the centre of M.
 if adjust:
  import pathops
  from fontTools.pens.t2CharStringPen import T2CharStringPen
  cff=face['CFF '].cff
  chars=cff.topDictIndex[0].CharStrings
  glyphs=face.getGlyphSet()
  for key in sorted({face.getBestCmap()[ord(c)] for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:.-·'}):
   original=pathops.Path()
   glyphs[key].draw(original.getPen())
   stroke=pathops.Path(original)
   stroke.stroke(2*abs(adjust),pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,3)
   op=pathops.PathOp.UNION if adjust>0 else pathops.PathOp.DIFFERENCE
   fixed=pathops.op(original,stroke,op)
   width=face['hmtx'][key][0]
   private_dict=chars[key].private
   pen=T2CharStringPen(width-private_dict.nominalWidthX,None)
   fixed.draw(pen)
   chars[key]=pen.getCharString(private=private_dict,globalSubrs=cff.GlobalSubrs)
   face['hmtx'][key]=(width,round(fixed.bounds[0]))
 for i in (1,4,6):
  face['name'].setName('Visit-'+variant, i, 3, 1, 1033)
 face.save(private/f'Visit-{variant}.otf')
for weight,adjust in [('Normal',10),('Medium',7),('DemiBold',4),('Bold',4)]:
 chars={':':'colon.case','-':'hyphen.case','·':'periodcentered.case'}
 if weight=='Bold':chars.update({'0':'zero.lf','1':'one.lf'})
 alternates(weight,weight,chars,adjust)
alternates('DemiBold','Reverse',{},-6)
alternates('Bold','Corner',{},12)
alternates('DemiBold','Label',{'0':'zero.slsh.lf','1':'one.lf','N':'N.ss02'})
alternates('Medium','Index',{'I':'I.ss03'})

def caption_font():
 from fontTools.ttLib import TTFont
 from fontTools.varLib.instancer import instantiateVariableFont,OverlapMode
 dest=private/'NotoSansSC-Medium.ttf'
 if not dest.exists():
  source=os.environ.get('NOTO_SC_VF','C:/Windows/Fonts/NotoSansSC-VF.ttf')
  # Blender fills intersecting contours using even/odd winding. Resolve
  # overlaps in the static face and leave Blender's text offset at zero.
  face=TTFont(source,recalcTimestamp=False)
  instantiateVariableFont(face,{'wght':500},inplace=True,updateFontNames=True,
                          overlap=OverlapMode.REMOVE)
  face.save(dest)
 face=TTFont(dest,recalcTimestamp=False)
 # 商 has a self-touching vertex after overlap removal. Open a two-unit
 # bridge on its horizontal join (0.048 px at 24 px) to keep both strokes.
 g=face['glyf'][face.getBestCmap()[ord('商')]]
 contact=[i for i,p in enumerate(g.coordinates) if p==(606,449)]
 if len(contact)==2:
  for i,dx in zip(contact,[1,-1]):g.coordinates[i]=(606+dx,449)
  face.save(dest)
caption_font()
contour='M295 73C295 41 273 15 240 15C221 15 207 23 192 38C186 43 181 47 176 52C127 96 103 128 70 128C38 128 15 101 15 70C15 39 37 15 70 15C103 15 127 48 156 75C182 99 208 128 240 128C273 128 295 105 295 73Z'
p=np.array(outline(contour)[0]);ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
out['contour']=np.array([np.interp(np.linspace(0,ds[-1],601),ds,x) for x in p.T]).T.tolist()
json.dump(out,open(A/'vectors.json','w'))
captions=[(181,234,'需要访问许可'),(278,348,'身份信息确认：JOYCE MOORE'),(364,395,'接收访问需求'),(422,453,'开始读取权限'),(487,537,'读取完毕，核验通过'),(570,660,'欢迎访问莱茵生命内部资料档案'),(682,719,'选择存档文件'),(773,846,'编号：X-001'),(865,925,'保密性：一般商业用途'),(953,970,'载入中'),(990,1024,'载入成功')]
json.dump(captions,open(A/'captions.json','w'))
# A pair of translucent helixes drift independently against warm paper.
for n,(period,w) in enumerate([(277,93),(382,145)]):
 m=np.zeros((2200,450),np.uint8)
 for sign in (1,-1):
  y=np.arange(2200)
  x=225+sign*w*np.sin(np.pi*y/period)
  cv2.polylines(m,[np.int32(np.stack([x,y],1))],False,255,18,cv2.LINE_AA)
 for j in range(0,2100,period):
  for yy in [-48,0,48]:
   l=int(w*.5*(1 if not yy else .57))
   cv2.line(m,(225-l,j+period//2+yy),(225+l,j+period//2+yy),190,10)
 m=cv2.GaussianBlur(m,(0,0),6)
 cv2.imwrite(str(A/f'helix{n}.png'),m)
