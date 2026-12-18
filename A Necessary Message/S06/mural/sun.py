"""The warm moving glint crossing the raised arm. Its axis and tail have different widths."""
from art import *
def course(n):
 d=tick(n)-tick(2178)
 x=888.5+40.7*d-.118*d*d
 y=632.4+21.32*d+.051*d*d
 return x,y
def spark(p):
 x,y=np.meshgrid(np.arange(-72,87,dtype=U),np.arange(-63,78,dtype=U))
 s=.88*x+.475*y;t=-.475*x+.88*y
 def beam(dx,dy,w,h):return np.exp(-.5*(((s-dx)/w)**2+((t-dy)/h)**2))
 head=.99*beam(-1.,-.2,10.8,3.5)
 flare=.54*beam(2.4,.5,19.,8.7)
 glow=.33*beam(15.,5.3,11.,15.)+.075*beam(21.,-.9,28.,25.)
 a=clip(1.-(1.-head)*(1.-flare)*(1.-glow))
 rgb=U([174.,216.,247.])+fade(a,.13,.87)[:,:,None]*U([63.,31.,6.])
 ref=save('Amber_wisp',paint(rgb,a))
 keys=[]
 for n in range(2154,2198):
  x,y=course(n)
  keys.append(key(n,x-72,y-63,1.,.967))
 p.place('Amber_wisp',ref,10.4,keys,plane='emission')
