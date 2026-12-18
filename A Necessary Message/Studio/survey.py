"""Bidirectional camera tracking for the picture spreads."""
from .solve import *
import json
def coverage(raw,tag,a,origin,h,where=None):
 gray=raw[:,:,1]
 return gray
def camera(a,b,name=None,rect=(0,-256,1920,1080)):
 if name is None:name='movie_%d'%a
 frames=footage(a,b,rect)
 logs=[];list_points={}
 for n in range(a,b):
  im=frames[n-a]
  light=c.cvtColor(im,c.COLOR_BGR2GRAY)
  values=[]
  if n>a:
   p=tracks(old,light,step=14)
   list_points[str(n)]=p
   decompose=modes(p,maxmode=6,tol=1.6)
   for mat,count,mid,extent in decompose:
    u=simplify(mat,(960,rect[3]/2))
    values.append([*map(float,u),count,*map(float,mid),*map(float,extent)])
   if n%12==0 or len(p)<9:print(n,' '.join(' '.join('%4.3f'%v for v in item[:4])+f' ({item[4]} @ {int(item[5])}/{int(item[6])})' for item in values[:3]),flush=True)
  old=light
  logs.append([n,values])
 np.savez_compressed(ROOT/'Session08'/(name+'.npz'),**list_points)
 (ROOT/'Session08'/(name+'.json')).write_text(json.dumps(logs),encoding='utf8')
def sheet(tags,name='detail',w=411,cols=3):
 from Session08.sheet import frames
 frames(tags,w,cols,name,0,1080)
if __name__=='__main__':
 a,b=map(int,sys.argv[1:3])
 name='movie_%d'%a
 sheet(list(range(a,b,max((b-a)//19,1))),name)
 camera(a,b,name)
