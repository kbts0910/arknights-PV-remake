"""Produce the brush, streamer and weather tracks for inserts.py."""
from stone import *
def build(tag='layers'):
 p=Sheet(tag)
 lift(p)
 for n,v in grab(POSES):
  base=p.render(n,render(n))
  knot(p,n,v,base)
  air(p,n,v,base);rising(p,n,v,base)
  if n in (321,343,346,349):
   {321:fan,343:hawk,346:fall,349:rim}[n](p,n,v,base)
  print('pose',n,DUR[n],len(p.stack.layers),flush=True)
 assert len(REMOVE)==10
 assert set(p.byframe)==set(FRAMES)
 p.finish()
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'layers')
