"""Independent amber / lamp correction, above the incoming street and below the aperture."""
from palette import *
from Studio.layers import draw,over
import csv
DIR=D/'lamp'
def mattecut(src,bg,gate,threshold=7.,allow=.04):
 a=src.astype('float32')
 q=bg.astype('float32')
 d=a-q
 # The channel-wise bound is the minimum opacity needed to represent
 # the measured mixture in 8-bit straight alpha.
 bound=np.max(np.maximum(d/(256.-q),-d/(1.+q)),axis=2)
 energy=np.max(np.abs(d),axis=2)
 p=np.maximum(bound,unit(energy/114.))
 p*=fade(energy,threshold*.48,threshold*1.5)
 return restore(src,bg,gate,p,suppress=allow)


def fix(n,src,dst,st):
 # Trace the actual lamp window separately from its soft pressure field.
 anchors={4081:(1649,788),4082:(1517,817),4083:(1396,843),4084:(1279,868),
          4085:(1165,893),4086:(1051,917),4087:(937,941)}
 x,y=anchors[n]
 h,w=dst.shape[:2]
 def apply(tag,z,l,t,r,b,gate):
  sl=np.s_[t:b,l:r]
  a=src[sl];u=dst[sl]
  diff=c.absdiff(a,u)
  ink=mattecut(a,u,gate,threshold=1.6,allow=.009)
  stamp(st,tag+'_'+str(n),ink,z,n,n,l,t-132)
  over(u,ink)
  return [round(np.mean(d),4) for d in [diff,c.absdiff(a,u)]]
 l,t=x-104,y-102
 r,b=x+105,min(948,y+106)
 j,i=np.ogrid[t:b,l:r];dx=i.astype('float32')-x;dy=j.astype('float32')-y
 gate=fade(np.sqrt((dx/.98)**2+dy**2),100.,68.)
 px=dx+dy*.18;py=dy+dx*.174
 glyph=fade(np.abs(dx-.10*py),31.,27.)*fade(np.abs(py),18.,13.)
 # Reconstruct both lobes against the current underlying wall, using straight alpha.
 halo=apply('AfterLampScatter',191,l,t,r,b,gate*(1.-glyph))
 core=apply('AfterLampWindow',192,l,t,r,b,glyph)
 if n<4085:return halo+core+[0,0]
 # The red light shafts project leftwards across the first tower.
 l={4085:1631,4086:1535,4087:1452}[n];t=553;r=1920;b=890
 dx=np.arange(r-l,dtype='float32')[None,:]
 dy=np.arange(b-t,dtype='float32')[:,None]
 gate=fade(dx,0.,93.)*fade(dy,0.,74.)*fade(dy,337.,270.)
 tower=apply('AfterTowerShaft',193,l,t,r,b,gate)
 return halo+core+tower
def build():
 st=stack(DIR,4081,4087)
 q=Scene([D/'layers.json'],origin=0,h=1080)
 report=[]
 for n,pic in grab(range(4081,4088),False):
  line=[n]+fix(n,pic,q.render(n),st)
  report.append(line)
  print(line,flush=True)
 st.dump()
 np.savetxt(DIR/'check.csv',report,delimiter=',',fmt='%.4f',
     header='n,halo_before,halo_after,core_before,core_after,shaft_before,shaft_after',comments='')
 result=Scene([D/'layers.json',DIR/'layers.json'],origin=0,h=1080)
 boards=[];small=[];windows=[]
 for n,src in grab(range(4081,4088),False):
  mid=q.render(n);out=result.render(n)
  x,y={4081:(1649,788),4082:(1517,817),4083:(1396,843),4084:(1279,868),
           4085:(1165,893),4086:(1051,917),4087:(937,941)}[n]
  sl=np.s_[y-95:y+45,x-142:x+141]
  def tag(v,txt):
   u=v.copy();c.putText(u,str(n)+' '+txt,(5,18),0,.45,(221,205,192),1,c.LINE_AA);return u
  windows.append(np.hstack([tag(src[sl],'ORIGINAL'),tag(mid[sl],'FIRST'),tag(out[sl],'REFINED')]))
  if n>=4084:
   sl=np.s_[564:948,1550:]
   small.append(np.hstack([tag(src[sl],'ORIGINAL'),tag(mid[sl],'FIRST'),tag(out[sl],'REFINED')]))
   boards.append(np.hstack([tag(fit(src,.35),'ORIGINAL'),tag(fit(out,.35),'REFINED')]))
 save(DIR/'Windows.jpg',np.vstack(windows))
 save(DIR/'Shaft.jpg',np.vstack(small))
 save(DIR/'Overview.jpg',np.vstack(boards))
if __name__=='__main__':build()
