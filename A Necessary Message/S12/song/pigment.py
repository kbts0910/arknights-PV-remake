"""Two-colour typesetting tools. No RGB from the plate is copied to ink."""
from art import *
from entry import density
sys.path.insert(0,str(PROJECT))
from Studio.layers import Scene
def scene(names):
 return Scene([D/(x+'.json') if isinstance(x,str) else x for x in names],0,H,0)
def wh(rect):
 l,t,r,b=rect
 return r-l,b-t
def band(x,l,r,f=5.):return fade(x,l-f,l)*fade(x,r+f,r)
def window(rect,a,b,c,d,f=5.):
 x,y=rectmap(rect)
 return band(x,a,c,f)*band(y,b,d,f)
def mark(plan,name,n,z,rect,col,alpha,role='type',hold=HOLD):
 m=n+1 if n+1 in hold else n
 if alpha.max()<.012:return
 x,y=rect[:2]
 l,t,r,b=crop(alpha,5,.006)
 a=alpha[t:b,l:r]
 v=col[t:b,l:r] if np.ndim(col)==3 else col
 tag=name+'.'+str(n)
 plan.expose(tag,save(tag,paint(v,a),auto=False),z,n,m,x+l,y+t,role=role,block=name)
def palette(chip,matte,prior,cell,lower,upper):
 w,h=chip.shape[1],chip.shape[0]
 dense=blur(area(U(matte),cell),.82)
 pigment=blur(area(U(chip)*U(matte)[:,:,None],cell),.82)
 sparse=(pigment+U(prior)*.008)/(dense+.008)[:,:,None]
 sparse=np.minimum(np.maximum(sparse,U(lower)),U(upper))
 return up(sparse,(w,h))
def shifted(z,shift,back=False):
 return warp(z,move(*shift),z.shape[1::-1],back,cv.INTER_LINEAR)
def tone(base,value,light=False):
 # Strongly contrasted material gives the most reliable stencil.
 a,d=density(base,value,U([248.,248.,253.] if light else [34.,29.,24.]))
 weight=fade(d,15.,59.)
 a*=fade(a,.13,.45)
 t=U(gray(value))
 if light:a*=fade(t,135.,222.)
 else:a*=fade(t,129.,60.)
 return a,weight
def pools(records,shape):
 total=np.zeros(shape,U);cnt=np.zeros(shape,U);peak=np.zeros(shape,U)
 for shift,a,w in records:
  b=shifted(a*w,shift,True)
  peak=np.maximum(peak,b)
  total+=b;cnt+=shifted(w,shift,True)
 guide=total/(cnt+.065)
 guide=clip((guide*.84+peak*.20)*fade(guide,.027,.17))
 return guide
def contour(img,n=5,r=.66):
 return fade(blur(cv.dilate(img,None,iterations=n),r),.027,.24)
def print_ink(under,source,guide,support,light=False,palette0=None,pre=.105,fringe=.025):
 if light:
  col=U([248.,248.,252.]) if palette0 is None else palette0
  w0,w1=6.,51.
 else:
  col=U([35.,28.,23.]) if palette0 is None else palette0
  w0,w1=8.,38.
 a,d=density(under,source,col)
 # Keep the fine fibres on the press. At poor contrast the moving
 # stencil carries the full-width serif across the paper.
 strength=fade(d,w0,w1)
 dev=U(gray(source))-U(gray(under))
 if not light:dev=-dev
 different=fade(dev,.8,7.)
 regular=fade(a,fringe,pre)
 alpha=a*regular
 alpha*=.13+.87*np.maximum(fade(guide,.012,.26),different)
 candidates=alpha*strength+(1.-strength)*guide
 return clip(candidates*support)
def silhouettes(defs,rect,feather=2.):
 return np.maximum.reduce([shape(*paths,where=rect[:2],size=wh(rect),feather=feather,stroke=width) for width,paths in defs])
