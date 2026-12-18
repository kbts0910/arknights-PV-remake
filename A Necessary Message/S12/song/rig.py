"""Lens positions and printing-surface coordinates across the three shots."""
from rail import *
PAN_SIZE=(3136,1264)
CITY_SIZE=(3144,2112)
BOARDS={'A':chain(move(434.,84.),prior()[4338]),
        'B':sr(.90,-80.,340.),'C':sr(.90,-80.,340.)}
def dims(q):return PAN_SIZE if q=='A' else CITY_SIZE
def local(q,n):return chain(pose(q,n),inv(BOARDS[q]))
def screen_to(xy,q,n):return transform(U(xy),inv(local(q,n)))
def left(q,n):
 l,t=screen_to([0.,0.],q,n)
 r,b=screen_to([1920.,1080.],q,n)
 return np.array([l,t,r,b],float)
@lru_cache(None)
def rawposes(q):
 f=QA/('calibration_'+q+'.csv')
 rows=np.loadtxt(str(f),delimiter=',') if f.exists() else fetch('rail',q)
 return {int(n):sr(s,x,y) for n,s,x,y,*_ in rows}
def pose(q,n):return rawposes(q)[freeze(n)]
def registration(group):
 p=rawposes(group)
 print(group,'box limits',np.vstack([left(group,n) for n in p]).min(0),np.vstack([left(group,n) for n in p]).max(0))
def contact(q):
 keys={'A':[4328,4338,4351,4366,4375],'B':[4377,4388,4397,4410,4416],'C':[4417,4421,4443,4467,4478,4515,4520]}[q]
 views=[]
 w,h=dims(q);size=(int(w/4),int(h/4))
 for n,v in grab(keys):
  m=chain(local(q,n),sr(4.))
  im=warp(v,m,size,True)
  views.append(block(im,n,size[0]))
 dump('views'+q,np.vstack(views))
def stitch():
 rows=[]
 for q in 'ABC':
  registration(q)
  for n in STAGES[q]:
   rows.append([n,ord(q)-64,*parts(pose(q,n))[:3],*parts(local(q,n))[:3]])
 np.savetxt(str(D/'camera.csv'),rows,delimiter=',',fmt='%.9f',header='frame,shot,world_scale,world_x,world_y,board_scale,board_x,board_y')
if __name__=='__main__':
 if len(sys.argv)>1:
  q=sys.argv[1]
  registration(q)
  contact(q)
 else:stitch()
