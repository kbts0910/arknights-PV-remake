from paper import *
sample=frame(N0)
RINGS=((0,728,112,859),(1555,344,1620,411),(1621,580,1769,716),(1838,205,1900,280),(252,724,293,783))
def xcorr(r,n,v):
 l,t,h,b=r
 x,y=rectmap(r)
 s,dx,dy,_=describe(camera(n))
 X=s*(x-959.5)+959.5
 Y=s*(y-540.)+540.+dy
 target=gray(sample[box(r)]).astype(U)
 k=target-blur(target,2.)
 roi=(l,t,h,b)
 # Search by normalized texture correlation.
 offset=int(round(s*(l-959.5)+959.5));base=int(round(t+dy))
 if l<240 and offset<-105:return None
 delta=55
 extra=83
 x0=max(-100,offset-extra)
 x1=min(2050,offset+h-l+extra)
 y0=max(132-delta,base-delta)
 y1=min(948+delta,base+b-t+delta)
 if x1-x0<h-l or y1-y0<b-t:return None
 xx,yy=rectmap((x0,y0,x1,y1));color=cv.remap(v,xx,yy,cv.INTER_LINEAR)
 grayr=gray(color).astype(U);g=grayr-blur(grayr,2.)
 d=cv.split(color.astype(U));g[(d[2]-d[0]>55.)|(yy<135)|(yy>944)]=0.
 g[(xx<2)|(xx>=1918)]=0.
 g=cv.threshold(g,22.,22.,cv.THRESH_TRUNC)[1]
 val=cv.matchTemplate(np.maximum(g,-22.),k,cv.TM_CCOEFF_NORMED)
 _,score,_,(mx,my)=cv.minMaxLoc(val)
 if score<.13:return None
 return int(mx+x0-l),int(my+y0-t),round(score,2)
if __name__=='__main__':
 for n,v in grab([3549,3552,3554,3556,3558,3562,3568,3576,3583,3587,3588,3592,3600,3610,3618,3630,3642,3648]):
  print(n,round(float(describe(camera(n))[2]),2),*[xcorr(r,n,v) for r in RINGS])
