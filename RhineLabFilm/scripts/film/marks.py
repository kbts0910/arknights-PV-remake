"""Build real fonts with alternate metrics and engraved department ligatures.
All source letters are local Novecento DemiBold. The small engraved loop is
made from the same vector construction as the workstation ident.
"""
from timeline import ROOT
import os,json,sys
from pathlib import Path
sys.path.append(str(ROOT/'cache/modules'))
import pathops as op
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
os.chdir(ROOT)
base=Path('assets/private')
# Cap-height grid, box of every letter in the run, marked character and gate.
spec={
 'CMPT':(78,[(0,75),(75,151),(157,212),(207,270)],None),
 'CTRL':(78,[(0,75),(67,133),(130,188),(191,246)],('C',52,38,47,None)),
 'STRU':(104,[(0,80),(70,153),(153,232),(229,315)],('R',155,45,57,(151,29,187,65))),
 'NRG':(47,[(0,41),(45,80),(79,125)],('R',60,21,29,(45,14,80,29))),
 'DEF':(47,[(0,45),(45,78),(82,114)],('E',61,23,27,(43,15,78,31))),
 'BSN':(73,[(0,58),(52,108),(107,168)],('N',147,34,44,(120,23,178,47))),
 'HRI':(47,[(0,38),(43,79),(81,90)],('H',13,22,27,(-2,15,28,32))),
 'ENG':(60,[(0,42),(46,97),(99,158)],('N',80,30,36,(56,19,98,40))),
 'ORIG':(73,[(0,73),(74,133),(132,146),(146,215)],('R',121,33,42,(95,21,134,44))),
 'ECO':(47,[(0,33),(32,80),(77,123)],('C',60,23,30,None)),
 'SCIEN':(47,[(0,38),(36,79),(79,88),(92,124),(129,172)],('C',62,24,28,None))}
def boolean(a,b,subtract=False):
 return op.op(a,b,op.PathOp.DIFFERENCE if subtract else op.PathOp.UNION)
def rect(x,y,u,v):
 p=op.Path();p.moveTo(x,y);p.lineTo(u,y);p.lineTo(u,v);p.lineTo(x,v);p.close();return p
def symbol():
 loop=op.Path();p=json.loads(Path('assets/vectors.json').read_text())['contour']
 p=p[127:]+p[1:111]
 loop.moveTo(*p[0])
 for v in p[1::2]:loop.lineTo(*v)
 loop.stroke(27,op.LineCap.BUTT_CAP,op.LineJoin.ROUND_JOIN,4)
 loop.convertConicsToQuads(.2);loop.simplify()
 for t in [rect(45,64,95,79),rect(62.5,46,77.5,97),rect(215,64,265,79)]:loop=boolean(loop,t)
 return loop
def typeplate():
 # A white 14-pixel cap gains almost half a pixel in the coverage pass.
 # Adjust the outline in font units, keeping a real FONT object in Blender.
 face=TTFont(base/'Novecentosanswide-Normal.otf',recalcTimestamp=False)
 cff=face['CFF '].cff
 chars=cff.topDictIndex[0].CharStrings
 glyphs=face.getGlyphSet()
 for key in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
  original=op.Path()
  glyphs[key].draw(original.getPen())
  stroke=op.Path(original)
  stroke.stroke(31,op.LineCap.BUTT_CAP,op.LineJoin.MITER_JOIN,3)
  corrected=boolean(original,stroke,True)
  width=face['hmtx'][key][0]
  private=chars[key].private
  pen=T2CharStringPen(width-private.nominalWidthX,None)
  corrected.draw(pen)
  chars[key]=pen.getCharString(private=private,globalSubrs=cff.GlobalSubrs)
  face['hmtx'][key]=(width,round(corrected.bounds[0]))
 for i in (1,4,6):face['name'].setName('RL-Silver',i,3,1,1033)
 face.save(base/'Section-Silver.otf')
def generate():
 typeplate()
 sig=symbol()
 for name,(h,boxes,logo) in spec.items():
  f=TTFont(base/'Novecentosanswide-DemiBold.otf',recalcTimestamp=False)
  gs=f.getGlyphSet();cff=f['CFF '].cff;cs=cff.topDictIndex[0].CharStrings
  u=700/h
  for i,(letter,(x0,x1)) in enumerate(zip(name,boxes)):
   a=op.Path();gs[letter].draw(a.getPen())
   x,y,r,b=a.bounds
   extra=.023*h if letter in 'CGOSU' else 0
   sy=(700-2*extra*u)/(b-y)
   if extra:sy=700/(b-y)
   sx=u*(x1-x0)/(r-x)
   a=a.transform(sx,0,0,sy,-x*sx,(0 if extra else 12)-y*sy)
   if logo and (letter==logo[0] or (name=='ORIG' and letter=='I')):
    ch,cx,cy,w,gate=logo
    if gate:
     l,d,r,b=gate
     if letter=='I':l,d,r,b=131,21,148,44
     a=boolean(a,rect(u*(l-x0),u*d,u*(r-x0),u*b),True)
    if ch==letter:
     factor=u*w/310
     logo_path=sig.transform(factor,0,0,-factor,u*(cx-x0)-factor*155,cy*u+factor*71.5)
     a=boolean(a,logo_path)
   a.convertConicsToQuads(.2)
   adv=round(u*((boxes[i+1][0] if i+1<len(boxes) else x1)-x0))
   pen=T2CharStringPen(adv,gs);a.draw(pen)
   old=cs[letter];cs[letter]=pen.getCharString(private=old.private,globalSubrs=cff.GlobalSubrs)
   f['hmtx'][letter]=(adv,round(a.bounds[0]))
  for i in (1,4,6):f['name'].setName('RL-'+name,i,3,1,1033)
  f.save(base/('Section-'+name+'.otf'))
if __name__=='__main__':generate()
