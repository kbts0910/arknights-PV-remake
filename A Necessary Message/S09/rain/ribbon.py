"""Animated bands parameterised in the common stage coordinates.

The leading braid turns over at the cusp. Its light face is ribbed, the
reverse face nearly black. A second braid and the crossing straps move on
separate curves. Their bends, lengths, exposure and weave can be adjusted here.
"""
from brush import *
# n, left reveal, turnover x, y at the top edge of the band at x=400,500,...800,
# turnover y, start of the striped reflection, end of the peach part
LEAD=[
 (3371,863,932,1227,1104,998,907,822,762,355,700),
 (3372,815,933,1212,1090,983,894,815,752,363,699),
 (3373,783,936,1202,1081,971,877,807,740,371,688),
 (3374,744,939,1190,1067,960,869,795,729,380,676),
 (3375,704,941,1176,1055,949,859,784,718,393,664),
 (3376,653,939,1161,1042,940,851,772,708,401,654),
 (3377,618,938,1147,1031,930,844,762,697,415,644),
 (3378,563,935,1133,1020,920,834,752,688,419,632),
 (3379,516,931,1121,1008,907,823,741,679,428,619),
 (3380,447,928,1108,995,900,815,731,670,434,606),
 (3382,335,914,1080,971,871,793,712,653,458,594),
 (3384,209,902,1058,954,852,775,693,647,490,581),
 (3386,150,896,1035,933,834,754,677,633,521,569),
 (3388,110,890,1016,913,819,737,661,622,542,555),
 (3390,77,885,994,896,802,716,646,608,554,542),
 (3392,67,881,975,877,781,699,632,599,569,535),
 (3393,65,875,961,868,769,690,625,592,572,529),
 (3395,54,868,948,839,750,669,608,583,584,520),
 (3396,50,864,936,829,737,661,601,577,587,516),
 (3397,40,856,920,817,728,653,594,573,591,513),
 (3398,32,849,905,807,718,643,587,566,602,507),
 (3399,28,844,892,797,705,632,580,562,610,505)]
def fade3(a,b,x):return U(a)+(U(b)-U(a))*x[:,:,None]
def smoothline(x,u,v):
 # Cubic Hermite spline with monotonic tangents.
 z=np.asarray(u,U);values=np.asarray(v,U)
 dx=np.diff(z);m=np.diff(values)/dx
 s=np.r_[m[0],np.where(m[:-1]*m[1:]<=0.,0.,.5*(m[:-1]+m[1:])),m[-1]]
 j=np.clip(np.searchsorted(z,x)-1,0,len(z)-2)
 t=clip((x-z[j])/dx[j])
 return ((1.+2.*t)*(1.-t)**2*values[j]+t*(1.-t)**2*s[j]*dx[j]+t*t*(3.-2.*t)*values[j+1]+t**2*(t-1.)*s[j+1]*dx[j])
def emit(p,name,n,z,rect,m,color,role='ribbon',opacity=1.):
 if np.max(m)<.007:return
 label=name+'_'+str(n);l,t,r,b=rect
 art=save(label,paint(color,m))
 pose=attached('B')
 p.place(label,art,z,[affinekey(j,chain(pose(j),move(l,t)),opacity) for j in span(n,stage(n))],role=role,element=name)
def face(p,n):
 front,x0,a,b,c,d,e,yy,cutoff,orange=tween(n,LEAD)
 rect=(max(165,int(front-90)),int(yy-9),int(x0+6),1145)
 x,y=rectmap(rect);col=x[0]
 top=smoothline(col,[125.,300.,400.,500.,600.,700.,800.,x0],[a+336.,a+114.,a,b,c,d,e,yy])
 top+=24.*fade(col,652.,416.)
 distance=x0-col
 height=clip(distance/249.)*49.
 height+=np.sin(np.pi*clip(distance/265.))*1.2
 height=np.maximum(0.,height)+26.*fade(col,666.,489.)
 height*=tween(n,[(3371,.27),(3372,.40),(3373,.52),(3374,.69),(3375,.90),(3377,1.)])
 progress=y-top
 matte=fade(progress,-.7,.8)*fade(progress-height,.91,-.8)
 matte*=fade(x-front-.65*progress,-1.2,1.8)
 # Slanted hatching follows the weft on the pale face. The line spacing evolves
 # with perspective and falls to near zero contrast at the turned tip.
 phase=(y+.138*x+.0004*(x-664.)**2+.33*(n-3370.))*(2.*np.pi/4.31)
 stripe=.5+.5*np.sin(phase)
 gr=clip(fade(x,orange-68.,x0-95.)*.62+fade(x,orange-58.,x0-22.)*.38)
 color=fade3([43.,37.,30.],[129.,171.,242.],gr)
 peach=fade(x,orange+39.,x0-46.)
 shade=fade(x,cutoff+95.,cutoff-20.)
 color=fade3(color,[53.,45.,39.],shade*.41)
 amp=(1.-peach)*(1.-shade*.4)
 color+=U([25.,30.,32.])*(amp*(stripe-.5)*1.69)[:,:,None]
 # The dark back travels diagonally across the woven surface.
 field=x-cutoff-.68*(progress-height*.41)
 color=fade3([11.,10.,11.],color,fade(field,-4.,6.))
 color+=U([11.,11.,17.])*np.power(1.-clip(progress/np.maximum(1.,height)),5.)[:,:,None]
 emit(p,'Ribbon.LightFace',n,11.9,rect,matte,color)
def turn(p,n):
 front,x0,a,b,c,d,e,yy,cutoff,orange=tween(n,LEAD)
 if n<=3369:
  px,py,op=(949,794,.54) if n==3368 else (924,781,.78)
  rect=(883,694,1296,907)
  m=boundary(rect,'M%d %d C1082 730 1170 757 1260 844 Q1090 791 1011 808 L1046 785Z'%(px,py),feather=.95)
  emit(p,'Ribbon.Reverse',n,11.87,rect,m,[11,10,12],opacity=op)
  return
 # Two cubic outlines share a moving turning point; apparent width increases
 # after the turn because the dark face tilts toward the lens.
 rect=(int(x0)-11,int(yy)-87,1584,1174)
 span=max(0.,x0-880.)
 tailx=float(np.interp(n,[3371,3375,3383,3390,3399],[1278,1377,1478,1493,1460]))
 path=('M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f '
       'Q%.1f %.1f %.1f %.1f '
       'C%.1f %.1f %.1f %.1f %.1f %.1fZ')%(x0,yy,x0+162.,yy-68.,tailx-166.,yy+14.,tailx,yy+393.,
       tailx+11.,yy+433.,tailx-48.,yy+438.,tailx-174.,yy+157.,x0+171.,yy-39.,x0,yy)
 m=boundary(rect,path,feather=.64)
 x,y=rectmap(rect)
 m*=fade(x,tailx+4.,tailx-64.)*fade(y,yy+175.,yy+75.)
 shade=fade(y,yy+36.,yy+295.)
 color=fade3([12.,11.,12.],[25.,21.,21.],shade)
 emit(p,'Ribbon.Reverse',n,11.87,rect,m,color)
def loop(p,n):
 # The independent warm loop crosses the sleeve before the large ribbon arrives.
 height=tween(n,[(3352,894),(3356,889),(3361,955),(3365,930),(3367,936),(3368,916),(3369,907),(3371,883),(3372,878),(3373,872),(3375,859),(3377,849),(3380,834),(3384,818),(3388,806),(3392,797),(3395,790),(3397,785),(3399,781)])
 x0=tween(n,[(3352,1360),(3357,1344),(3361,1327),(3365,1252),(3368,1241),(3371,1231),(3377,1224),(3386,1220),(3393,1214),(3399,1219)])
 if n<=3361:
  rect=(1144,805,1464,1041)
  path='M%.1f %.1f Q%.1f %.1f %.1f %.1f Q%.1f %.1f %.1f %.1fZ'%(x0,height,x0-52.,height+21.,x0-100.,height+28.,x0-49.,height+11.,x0,height)
  m=boundary(rect,path,feather=.86)
  emit(p,'Ribbon.Glance',n,9.08,rect,m,[110,154,225],opacity=tween(n,[(3352,.18),(3354,.67),(3359,.65),(3361,.93)]))
  return
 rect=(952,695,1465,1174)
 y0=height
 light=('M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f '
   'Q%.1f %.1f %.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1fZ')%(
   x0,y0,x0-104.,y0+22.,x0-144.,y0+39.,x0-171.,y0+277.,
   x0-181.,y0+342.,x0-100.,y0+345.,x0-113.,y0+135.,x0-79.,y0+38.,x0,y0)
 m=boundary(rect,light,feather=.62)
 x,y=rectmap(rect)
 dy=y-y0
 phase=2.*np.pi*(y-.123*x+.00091*(x-1103.)**2+.24*(n-3370.))/4.48
 color=fade3([139.,177.,244.],[48.,43.,40.],fade(dy,2.,173.))
 color+=U([-17.,-29.,16.])*fade(dy,3.,92.)[:,:,None]*fade(dy,184.,96.)[:,:,None]
 color+=U([25.,29.,30.])*(np.sin(phase)*fade(dy,22.,104.))[:,:,None]
 color=fade3(color,[14.,12.,13.],fade(dy+.19*(x-1119.),157.,171.))
 expose=tween(n,[(3362,.40),(3365,.94),(3367,.71),(3368,.46),(3369,.59),(3371,1.)])
 emit(p,'Ribbon.WarmLoop',n,12.35,rect,m,color,opacity=expose)
 # A deep arc lies behind the narrow lights.
 left=x0-3.
 path='M%d %d C%d %d %d %d %d %d L%d %d C%d %d %d %d %d %dZ'%(left,y0,left+124,y0-17,left+177,y0+120,left+199,y0+332,left+119,y0+318,left+115,y0+133,left+78,y0+23,left,y0)
 m=boundary(rect,path,feather=2.)
 emit(p,'Ribbon.WarmReturn',n,12.33,rect,m,[11,10,11],opacity=expose)
def band(p):
 rect=(210,657,868,1164)
 x,y=rectmap(rect)
 upper=883.+.376*(x-534.)-.00079*(x-534.)**2+.0029*np.maximum(x-616.,0.)**2
 lower=949.+.544*(x-534.)-.00032*(x-534.)**2+.00124*np.maximum(x-616.,0.)**2
 m=fade(y-upper,-.79,.79)*fade(y-lower,.81,-.81)*fade(x,276.,427.)*fade(x,747.,670.)
 color=fade3([12.,11.,12.],[20.,17.,18.],fade(x,465.,682.))
 for n in (3366,3367,3368,3369,3371):
  amt=tween(n,[(3366,456),(3367,503),(3368,545),(3369,573),(3371,764)])
  a=m*fade(x+.31*(y-914.),amt+1.,amt-1.)
  b=m*fade(x+.31*(y-914.),amt-2.,amt+1.)
  if n<3371:
   a=clip(a+b*fade(n,3366.,3372.))
   emit(p,'Ribbon.LeftCross',n,9.95,rect,a,color)
  else:
   ref=save('Ribbon.LeftCross',paint(color,m))
   pose=attached('B','left')
   p.place('Ribbon.LeftCross',ref,9.95,[affinekey(k,chain(pose(k),move(rect[0],rect[1]))) for k in range(n,3400)],role='black_band')
 # The second dark strap appears on the outer side of the long arm.
 rect=(1404,511,1817,1057)
 m=boundary(rect,'M1668 533 Q1624 722 1532 967 Q1554 980 1608 1003 C1636 884 1710 755 1752 547Z',feather=1.05)
 x,y=rectmap(rect);m*=fade(y,536.,652.)*fade(y,986.,899.)
 ref=save('Ribbon.RightCross',paint([11.,11.,11.],m))
 keys=[]
 for n in range(3373,3400):
  dx=tween(n,[(3373,13),(3375,9),(3377,3),(3381,-3),(3386,-4),(3390,1),(3395,17),(3399,29)])
  op=tween(n,[(3373,0.),(3374,.96),(3375,1.)])
  keys.append(affinekey(n,chain(attached('B')(n),move(rect[0]+dx,rect[1])),op))
 p.place('Ribbon.RightCross',ref,10.24,keys,role='black_band')
def seams(p):
 rect=(1010,606,1620,1181);x,y=rectmap(rect)
 # Silver selvedge and the two shorter loose stitches.
 m=shape('M1198 910 C1232 976 1229 1014 1267 1081',
         'M1174 916 C1186 944 1210 934 1228 970',
         'M1171 855 Q1181 870 1199 872','M1184 807 L1190 819',
         'M1216 807 L1220 816','M1237 836 L1245 858 1252 866',
         where=rect[:2],size=(rect[2]-rect[0],rect[3]-rect[1]),stroke=2,feather=.8)
 m=np.maximum(m,boundary(rect,'M1240 1010 Q1269 1056 1291 1109 L1262 1089 Q1242 1060 1240 1010Z',feather=.7))
 col=fade3([50.,49.,50.],[181.,189.,196.],fade(y,781.,1023.))
 sky=save('Ribbon.Threads',paint(col,m))
 pose=attached('B')
 p.place('Ribbon.Threads',sky,9.06,[affinekey(n,chain(pose(n),move(*rect[:2])),tween(n,[(3365,0.),(3368,.64),(3372,.97)])) for n in range(3365,3400)],role='threads')
 # Shade cuts the blue piping of the sleeve when the first loop swings over.
 m=boundary(rect,'M1149 650 C1298 697 1490 866 1544 1154 L1280 1150 Q1326 953 1149 650Z',feather=4.)
 sky=save('Ribbon.SleeveShade',paint([18.,15.,16.],m))
 p.place('Ribbon.SleeveShade',sky,8.97,[affinekey(n,chain(pose(n),move(*rect[:2])),tween(n,[(3364,0.),(3367,.21),(3369,.74),(3371,1.)])) for n in range(3364,3400)],role='fold_shadow')
 # Closing shutter sweeps across the outer wrist.
 rect=(1322,431,2165,1176);x,y=rectmap(rect)
 m=fade(x-.391*(y-800.),1626.,1664.)*fade(y,557.,687.)*fade(x,2083.,2010.)
 sky=save('Ribbon.Sweep',paint([10,10,10],m))
 keys=[]
 for n in range(3386,3400):
  dx=tween(n,[(3386,226.),(3388,194.),(3389,166.),(3391,97.),(3392,71.),(3393,59.),(3395,35.),(3397,16.),(3399,-17.)])
  keys.append(affinekey(n,chain(pose(n),move(rect[0]+dx,rect[1])),tween(n,[(3386,.0),(3390,.69),(3393,.98)])))
 p.place('Ribbon.Sweep',sky,11.1,keys,role='fold_shadow')
def main():
 p=Plan();band(p);seams(p)
 for n in samples(range(3352,3400)):
  loop(p,n)
  if n>=3368:turn(p,n)
  if n>=3371:face(p,n)
  if n%7==0:print('ribbon',n,flush=True)
 p.finish('ribbon')
if __name__=='__main__':main()
