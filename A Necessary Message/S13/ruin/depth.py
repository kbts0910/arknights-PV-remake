"""Recover displacements along the camera baseline, fitting each broken surface independently."""
from flight import *
# Positive depths move towards the lens. Outline knots are measured in the
# F4754 projection. None of these is an opaque rectangular frame.
PIECES={
 'Armature':(17,[742,-130,2184,-148,2180,977,1591,896,1238,678,980,448,781,347]),
 'Floor':(21,[-180,-139,829,-127,952,395,986,749,700,1020,10,1178,-201,1168]),
 'South':(24,[143,997,1220,507,2142,494,2107,1344,-156,1298]),
 'Cast':(26,[1083,404,1362,348,1503,393,1555,702,1770,876,1485,941,1378,882,1244,977,1178,1044,925,1094,816,1022,713,763,789,575]),
 'Rod':(46,[-179,1157,105,966,264,931,549,828,713,809,647,1043,346,1124,123,1297,-165,1350]),
 'Hammer':(57,[385,949,523,777,719,838,852,765,851,955,774,1079,569,1141,414,1072]),
 'Brace':(62,[781,764,839,704,1015,729,1090,787,1040,942,942,1061,776,1094]),
 'Fist':(81,[800,1044,892,883,976,856,1075,866,1136,933,1122,1125,1052,1247,837,1198]),
 'Forearm':(84,[960,943,1098,864,1161,758,1228,652,1306,621,1290,767,1244,926,1123,1011,1009,1039]),
 'Wing':(69,[1327,566,1493,562,1616,644,1739,789,1796,909,1530,871,1407,823]),
 'Spine':(66,[920,198,1133,237,1310,383,1414,461,1423,591,1331,646,1018,583,884,421]),
 'Buckle':(85,[1034,509,1154,435,1330,423,1454,400,1504,635,1468,691,1418,683,1366,516,1207,562]),
 'Leaf':(79,[802,464,1026,467,1138,522,1372,534,1440,633,1310,717,1137,751,994,697,847,590]),
 'UpperRib':(74,[676,157,823,143,950,190,1028,322,975,472,959,527,907,545,799,508,763,365]),
 'Crest':(87,[601,95,854,45,947,57,967,196,835,267,769,338,689,295]),
 'Bridge':(70,[806,533,959,571,1165,724,1058,845,915,835,782,793,727,717]),
 'Profile':(91,[435,558,489,511,518,414,613,436,681,481,676,629,749,735,582,771,437,731]),
 'Spall':(96,[632,456,700,415,727,500,760,532,799,535,805,598,727,633,695,578]),
}
def outline(name):return np.array(PIECES[name][1],dtype='float64').reshape(-1,2)
def raster():
 canvas=np.full((1080,1920),-1,'int32')
 for name in sorted(PIECES,key=lambda s:PIECES[s][0]):
  c.fillPoly(canvas,[outline(name).astype('int32')],list(PIECES).index(name))
 return canvas
def feature_space(p):
 p=np.float64(p).reshape(-1,2)
 return np.column_stack([(p[:,0]-960.)/1000.,(p[:,1]-540.)/1000.,np.ones(len(p))])
def optimize():
 grid=np.load(R/'trajectories.npz')
 tag=raster()
 rows=[]
 for n,e in takes(LO,HI):
  if n==ANCHOR:continue
  p=grid[str(n)]
  x,y=np.rint(p[:,:2]).astype('int32').T
  lab=tag[y,x]
  rows.append(np.column_stack([p,lab,np.full(len(lab),n)]))
 pack=np.vstack(rows)
 points=pack[:,:2];displacement=pack[:,2:4]-points
 design=feature_space(points)
 error=pack[:,4]
 slot=pack[:,5].astype('int32')
 ids=pack[:,6].astype('int32')
 phase=np.float64([age(n,ANCHOR) for n in range(LO,HI+1)])
 baseline=phase.copy()
 def fit(phase):
  scale=phase[ids-LO]
  velocity=displacement/np.where(np.abs(scale)>.1,scale,1.)[:,None]
  stable=(np.abs(scale)>5.)&(error<23.)&(velocity[:,0]>1.98)&(velocity[:,0]<3.82)&(np.abs(velocity[:,1]+1.6)<.39)
  output={}
  allp=np.zeros_like(velocity)
  for i,name in enumerate(PIECES):
   selected=(slot==i)&stable
   if np.sum(selected)<39:
    selected=stable&np.isin(slot,[1,2])
   P=design[selected];Y=velocity[selected]
   weight=np.minimum(1.,np.abs(scale[selected])/26.)*(1.-.5*error[selected]/23.)
   estimate=np.array([[.15,.1,2.77],[-.04,-.09,-1.60]])
   for k in range(7):
    residual=np.linalg.norm(Y-P@estimate.T,axis=1)
    w=weight/(1.+(residual/(.023+.2*(.5**k)))**2)
    A=P.T@(P*w[:,None])+np.diag([.005,.005,.0001])
    estimate=np.linalg.solve(A,P.T@(Y*w[:,None])).T
   output[name]=estimate
   allp[slot==i]=design[slot==i]@estimate.T
  den=np.sum(allp**2,axis=1)
  T=np.sum(displacement*allp,axis=1)/np.maximum(.01,den)
  for n in np.unique(ids):
   take=(n==ids)&(error<22.)&(slot>=0)
   delta=np.abs(T[take]-phase[n-LO])
   phase[n-LO]=np.median(T[take][delta<4.])
  phase*=float(phase@baseline)/float(phase@phase)
  return output,allp,phase
 for _ in range(4):models,speed,phase=fit(phase)
 distances=np.linalg.norm(displacement-speed*phase[ids-LO,None],axis=1)
 print('median errors',np.round(np.percentile(distances,[25,50,85,95]),3))
 for i,name in enumerate(PIECES):
  sel=(slot==i)&(error<23.)
  if np.any(sel):
   print(name,int(np.sum(sel)),np.round(models[name].flatten(),4),
       np.round(np.percentile(distances[sel],[25,50,85]),2),flush=True)
 info={'anchor':ANCHOR,'motion':{str(n):phase[hold(n)-LO] for n in range(LO,HI+1)},
       'planes':{k:m.tolist() for k,m in models.items()}}
 (D/'depth.json').write_text(json.dumps(info,indent=1),encoding='utf8')
 diag=[]
 for n in np.unique(ids):
  diag.append([n,phase[n-LO],*np.percentile(distances[ids==n],[25,50,85,95])])
 np.savetxt(R/'depth.csv',diag,delimiter=',',fmt='%.5f',header='n,phase,p25,p50,p85,p95',comments='')

@lru_cache(None)
def data():return json.loads((D/'depth.json').read_text())
def phase(n):return data()['motion'][str(n)]
def move(name,n):
 speed=np.float64(data()['planes'][name])@np.array([[.001,0.,-.960],[0.,.001,-.540],[0.,0.,1.]])
 return np.eye(3)[:2]+phase(n)*speed
def worldshape(name,n):return project(outline(name),move(name,n))
def focus(name,n,point):
 T=move(name,n)
 return project([point],T)[0]
if __name__=='__main__':optimize()
