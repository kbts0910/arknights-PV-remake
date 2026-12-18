"""Measure the shaft flare and both soles independently. Ignore ground reflections."""
from .study import *
def spans(line,w=5):
 a=np.flatnonzero(np.diff(np.r_[0,line>0,0]))
 return [(x,y) for x,y in zip(a[::2],a[1::2]) if y-x>=w]
def mask(n):
 im=sample(n)
 # Leather in the foot plane. Hairline rims have a small blue reflection.
 b,g,r=c.split(im.astype(np.int16))
 y,x=np.ogrid[:816,:1920]
 gate=(b-g>=6)&(g<94)&(r<93)&(b<126)&(x>586)&(x<1304)
 if n<2418:gate=(gate&(b-g>=11)&(g>13)) if n>=2406 else ((g<60)&(b>g+4)&(b>25)&(x>520)&(x<1240))
 m=c.morphologyEx(gate.astype(np.uint8),c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(9,13)))
 count,labels,stats,cs=c.connectedComponentsWithStats(m)
 keep=(stats[:,4]>135).astype('uint8');keep[0]=0
 return keep[labels].astype('uint8')
def rowtable():
 for n in [2404,2408,2411,2414,2417,2419,2422,2425,2428,2431,2434,2437,2440,2443,2446,2449,2452,2455,2458,2461,2464,2467,2470,2473,2476,2479,2481]:
  m=mask(n)
  print(n,' '.join(str(y)+'='+','.join('%i/%i'%((x+r)//2,r-x) for x,r in spans(m[y],17)) for y in [55,145,240,350,450,525,610,670,730] if m[y].sum()>10),flush=True)
def show(n):
 q=sample(n).copy()
 m=mask(n)
 q[m>0,2]=144
 return q
if __name__=='__main__':
 rowtable()
 contact('detect',list(range(2404,2482,4)),(535,0,730,816),.30,5,show)
