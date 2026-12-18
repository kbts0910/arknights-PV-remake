from contact import *
RECTS=[(1270,116,1830,332),(2145,1210,2388,1553),(1276,1237,1554,1463)]
def snap(n,v,rect):
 m=chain(local('C',n),move(*rect[:2]))
 return warp(v,m,wh(rect),True,cv.INTER_CUBIC)
def pages():
 rows=[]
 for n,v in grab([4417,4421,4427,4433,4438,4443,4450,4454,4460,4467,4475,4483,4492,4497,4502,4508,4514,4518]):
  a,b,c=[snap(n,v,r) for r in RECTS]
  y=np.zeros((b.shape[0],a.shape[1],3),'uint8')
  y[:,:b.shape[1]]=b;y[:c.shape[0],b.shape[1]:b.shape[1]+c.shape[1]]=c
  cv.putText(y,str(n),(317,308),0,.86,(134,222,244),1,cv.LINE_AA)
  bw=gray(b);u,w=gust(n)
  x,y0=rectmap(RECTS[1])
  f=(bw>232)&(abs(x-2291.-u)<32)&(abs(y0-1271.-w)<32)
  l,idx,q,s=cv.connectedComponentsWithStats(f.astype('uint8'),8)
  print(n,[np.round([px+2145.-u,py+1210.-w,*box0[2:]],1).tolist() for box0,(px,py) in list(zip(q,s))[1:] if box0[-1]>32.])
  rows.append(np.vstack([a,y]))
  if len(rows)==6:
   dump('fold'+str(n),np.vstack([np.hstack(rows[j:j+3]) for j in [0,3]]));rows=[]
if __name__=='__main__':pages()
