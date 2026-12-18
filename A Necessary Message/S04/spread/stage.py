"""Cut and animate the procession on an editable camera table."""
from .join import *
import math
from Studio.layers import Scene
from collections import OrderedDict
plates=OrderedDict(
 Left_escort=[(-120,425),(-75,375),(45,309),(97,265),(83,235),(69,210),(81,163),(126,147),(151,160),(157,205),(175,204),(159,183),(180,187),(212,218),(181,258),(203,324),(249,392),(259,478),(229,473),(206,500),(200,589),(267,681),(224,833),(296,963),(-145,1030)],
 Smoke_crown=[(141,904),(198,739),(186,666),(151,615),(145,536),(174,455),(221,395),(311,357),(238,379),(258,353),(295,336),(245,334),(209,301),(226,265),(268,315),(305,316),(270,272),(286,244),(288,266),(316,286),(341,300),(375,282),(365,253),(325,266),(322,246),(369,246),(341,197),(363,208),(418,251),(476,260),(506,302),(469,348),(457,379),(440,439),(510,451),(496,510),(478,520),(476,590),(556,680),(506,822),(412,933),(311,968),(245,976)],
 Right_watch=[(1335,653),(1365,557),(1390,505),(1537,404),(1610,328),(1628,275),(1649,293),(1707,251),(1778,196),(1790,210),(1854,205),(1886,160),(1885,231),(1929,297),(1878,334),(1929,407),(1884,430),(1948,642),(1986,793),(1810,890),(1663,793),(1513,851),(1393,788)],
 Reeds=[(901,43),(1599,42),(1571,132),(1512,179),(1454,196),(1415,233),(1316,271),(1272,333),(1192,359),(1081,328),(1251,350),(1295,276),(1071,324),(1248,246),(1354,203),(1164,188),(1087,155),(990,132)],
 Mantle=[(633,687),(715,588),(764,566),(844,504),(873,482),(841,418),(824,402),(820,342),(876,320),(909,321),(1027,313),(1052,323),(1082,375),(1060,460),(1098,539),(1122,602),(1092,672),(1121,811),(1078,708),(1067,827),(1043,798),(1031,848),(992,842),(1004,933),(988,983),(956,994),(920,961),(918,864),(884,778),(818,851),(841,790),(773,862),(779,740),(761,779),(679,803),(621,786),(570,750),(531,726),(494,740),(531,712),(578,717),(661,778),(704,770),(737,717),(712,732),(727,675),(690,702),(717,653)],
 Face=[(763,383),(803,356),(860,368),(891,335),(866,331),(841,301),(797,333),(804,278),(852,238),(865,218),(844,164),(884,198),(930,183),(961,190),(995,207),(1047,157),(1036,233),(1081,251),(1068,259),(1111,271),(1099,321),(1074,300),(1056,315),(1019,327),(993,358),(977,383),(923,379),(897,346),(862,381),(791,376),(823,419),(798,466),(758,444),(796,439),(785,415),(748,410)],
 Hands=[(925,434),(944,406),(961,392),(977,397),(999,421),(998,470),(1017,491),(989,515),(947,496),(931,452)],
 Scarlet=[(275,921),(318,854),(408,833),(485,786),(572,784),(639,810),(725,859),(779,889),(939,936),(1023,965),(1052,903),(1107,812),(1180,733),(1253,703),(1377,676),(1448,641),(1494,604),(1460,496),(1381,438),(1273,360),(1219,333),(1166,358),(1122,387),(1107,446),(1012,500),(1027,469),(1103,400),(1114,368),(1187,309),(1258,296),(1335,344),(1459,464),(1510,565),(1517,620),(1472,660),(1422,712),(1300,728),(1212,752),(1176,787),(1143,834),(1067,996),(979,1024),(869,975),(752,926),(672,896),(529,865),(420,861),(332,889),(288,975)]
)
sequence={'west':(1477,1530),'east':(1530,1584),'wide':(1584,1716)}
def mask(name,k,shape):
 M,size=spec(k)
 a=np.zeros(shape[:2],np.uint8)
 p=np.array(plates[name],np.float32)
 xy=np.rint((p@M[:,:2].T+M[:,2])*16).astype(np.int32)
 c.fillPoly(a,[xy],255,c.LINE_AA,shift=4)
 # Adjacent planes overlap slightly to allow retiming without exposed holes.
 return c.GaussianBlur(a,(0,0),2.7 if name in ('Mantle','Hands','Face') else 3.65)
def place(mat,layer,x,y):
 A=mat@np.linalg.inv(hom(layer))
 t=A@np.r_[float(x),float(y),1.]
 angle=math.degrees(math.atan2(A[0,1],A[0,0]))
 sc=np.linalg.norm(A[0,:2])
 return *t,sc,angle
def lay(s,k,im):
 a,b=sequence[k]
 mat,size=spec(k)
 y,x=np.mgrid[:im.shape[0],:im.shape[1]].astype(np.float32)
 masks={}
 tag={'west':'I','east':'II','wide':'III'}[k]
 def track(i,label,art,x0=0,y0=0):
  keys=[]
  for n in range(a,b):
   X,Y,m,r=place(motion()[n],mat,x0,y0)
   keys.append([n,X,Y,m,1.,r])
  s.track('P_'+tag+'_'+label,art,1.+i,keys)
 stack=np.zeros(im.shape[:2],np.uint8)
 foreground=[]
 for j,name in enumerate(plates):
  if k=='west' and name not in ('Left_escort','Smoke_crown','Face','Mantle'):continue
  if k=='east' and name not in ('Right_watch','Reeds','Scarlet'):continue
  alpha=mask(name,k,im.shape)
  if alpha.max()==0:continue
  stack=np.maximum(stack,alpha)
  x0,y0,w,h=c.boundingRect(alpha)
  r=np.s_[y0:y0+h,x0:x0+w]
  foreground.append((j+1,name,np.dstack((im[r],alpha[r])),x0,y0))
 # Underpaint the occluded parts of the field, retaining only the seam overlap.
 hidden=c.erode((stack>251).astype(np.uint8),np.ones((13,13),'uint8'))
 # Remove deep underpaint traces of figures from the support by pushing the outside tone inward.
 base=repair(im,(1-hidden)*255)
 track(0,'Sky',base)
 for rec in foreground:track(*rec)
def cards():
 s=Stack(D,1477,1715,0,(1920,1080))
 for k in sequence:
  q=read(R/f'artist_{k}.png')
  lay(s,k,q)
  print(k,len(s.layers),flush=True)
 s.dump('paintings.json')
def interval(s,name,asset,z,p,q,f,l,amt=1.):
 path=[[i,0,0,1.,amt*float(np.interp(i,[max(f,p-13),p,min(l,q+13)],[0.,1.,0.])),0.] for i in range(f,l+1)]
 s.track(name,asset,z,path)
def matte():
 s=Stack(D,1477,1715,0,(1920,1080))
 for k,(a,b) in sequence.items():
  tags=sorted(set([a,a+4,(a+b)//2,b-1]+([1598,1641,1692] if a==1584 else [])))
  for j,n in enumerate(tags):
   lo=tags[j-1] if j else a;hi=tags[j+1] if j<len(tags)-1 else b-1
   idx=np.array([lo,n,hi])
   for y,label in [(0,'Upper'),(948,'Lower')]:
    source=sample(n)[y:y+132]
    # Broad halation, sampled only from the black matte. No scene detail in the band.
    tile=c.resize(c.resize(source,(76,44),interpolation=c.INTER_AREA),(1920,132),interpolation=c.INTER_CUBIC)
    rows=[[lo,0,y,1.,1 if not j else 0,0.],[n,0,y,1.,1.,0.],[hi,0,y,1.,1.,0.]]
    rows=list({r[0]:r for r in rows}.values())
    s.track(f'P_{label}_{n}',tile,210+j*.01,rows)
 s.dump('aperture.json')
def preview(tags,extras=False):
 files=['paintings','aperture']
 if extras:files.extend([name for name in ('symbols','print','flakes','light') if (D/(name+'.json')).exists()])
 scene=Scene([D/(q+'.json') for q in files],origin=0,h=1080)
 rows=[]
 for n in tags:
  frame=scene.render(n)
  ref=sample(n);delta=c.absdiff(frame,ref)
  err=round(float(delta[132:948].mean()),2)
  print(n,err,flush=True)
  save(R/f'proof_{n}.jpg',frame)
  im=fit(np.hstack((ref,frame)),.26)
  c.putText(im,f'{n}  {err}',(5,21),0,.50,(221,228,246),1,c.LINE_AA)
  rows.append(im)
  if len(rows)==4 or n==tags[-1]:
   save(R/f'stage_{n}.jpg',np.vstack(rows));rows=[]
if __name__=='__main__':
 if 'test' not in sys.argv:cards();matte()
 preview([1477,1498,1529,1530,1556,1583,1584,1585,1593,1614,1648,1663,1681,1692,1708,1715],'test' in sys.argv)
