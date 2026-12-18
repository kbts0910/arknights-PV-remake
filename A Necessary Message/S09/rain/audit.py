"""Offsets on the bright edges, independent of the keyframes in the layer stack."""
from validate import *
def investigate(scene,ns):
 rects={'back':(845,147,1108,278),'palm':(850,581,975,726),'thumb':(991,649,1102,756),'right':(1050,372,1275,529),'left':(579,614,704,786),'cuff':(1351,664,1560,797)}
 from brush import attached
 print('  n  '+' '.join('%16s'%label for label in rects))
 for n,v in grab(ns):
  q=scene.render(n);row=[]
  for label,(l,t,r,b) in rects.items():
   points=corners(l,t,r,b)
   p=transform(points,attached('B',label)(n)).round().astype(int)
   xx,yy=p.min(axis=0);rr,bb=p.max(axis=0)
   xx=max(24,xx);yy=max(134,yy)
   a=v[yy:bb,xx:rr]
   s=q[yy-22:bb+22,xx-22:rr+22]
   phase=shift(gray(a),gray(s))
   row.append('%5.1f %5.1f %.2f'%(phase[0]-22.,phase[1]-22.,phase[2]))
  print(n,' '.join(row),flush=True)
def review():
 scene=make_scene(FIRST+SECOND+FRONT)
 nums=[3328,3330,3332,3333,3338,3343,3348,3353,3356,3362,3366,3374,3379,3383,3386,3390,3392,3396,3399]
 investigate(scene,nums)
if __name__=='__main__':review()
