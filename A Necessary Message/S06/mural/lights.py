"""Separate emission and the spill in the two black gates."""
from art import *
def band(p,k):
 lo,hi,_=SHOTS[k]
 a=np.load(str(QA/(k+'_tone.npz')))['bars']
 selected={
  'Hilt':[2147,2148,2153,2160,2177,2193,2199,2203,2204],
  'Silk':[2205,2210,2218,2227,2237,2247,2253,2258],
  'Sight':[2259,2260,2263,2270,2285,2297,2309,2315],
  'Song':[2316,2317,2320,2325,2334,2346,2358,2370,2387,2397,2404,2408,2411,2415]}[k]
 for i,n in enumerate(selected):
  n0=selected[max(0,i-1)]
  n1=selected[min(len(selected)-1,i+1)]
  z=22.47+.53*(i/(len(selected)-1))
  for j,band in enumerate(['North','South']):
   ink=a[n-lo,33*j:33*(j+1)]
   tex=up(ink,(480,33))
   strip=k+'_'+band+'_'+str(n)
   asset=save(strip,tex)
   y=0 if j==0 else 948
   times=[]
   if n0<n:times.append(key(n0,0,y,4.,0.))
   times.append(key(n,0,y,4.))
   if n1>n:times.append(key(n1,0,y,4.))
   p.place(strip,asset,z,times,plane='gate')
def light(p):
 k='Song';a=load(k+'_clean.png')
 ratio=2
 q=area(gray(a),(a.shape[1]//ratio,a.shape[0]//ratio)).astype(U)/255.
 # The paper whites lift faster than the red lacing. Preserve the dark knot.
 ink=area(a,(a.shape[1]//ratio,a.shape[0]//ratio)).astype(U)
 chroma=ink.max(axis=2)-ink.min(axis=2)
 pale=fade(chroma,161.,27.)
 exposure=np.power(q,1.265)*.67+.405*fade(q,.455,.806)
 exposure*=.62+.38*pale
 exposure=clip(exposure)
 warm=paint([244,249,255],exposure)
 a=save('Flash_gesso',warm)
 ts=[2316,2317,2320,2322,2327,2331,2336,2342,2346]
 va=[0,1.,.99,.87,.46,.28,.114,.048,0.]
 p.place('Flash_gesso',a,11.2,[affinekey(n,where(n,k,*origin(k),ratio),np.interp(n,ts,va)) for n in range(2316,2347)],plane='emission')
def beam(p):
 x,y=np.meshgrid(np.arange(320,dtype=U)*6.,np.arange(180,dtype=U)*6.)
 def cone(cx,cy,w,h):return np.exp(-.5*(((x-cx)/w)**2+((y-cy)/h)**2))
 plume=cone(1630.,304.,255.,160.)*.34+cone(1280.,401.,290.,174.)*.115+cone(1843.,183.,102.,128.)*.12
 lamp=save('Flare_overhead',paint([186,213,249],clip(plume)))
 ks=[(2316,.46),(2317,1.),(2320,.975),(2322,.869),(2326,.57),(2331,.36),(2336,.219),(2343,.092),(2356,0.)]
 p.place('Flare_overhead',lamp,12.88,[key(n,0.,0.,6.,v) for n,v in ks],plane='emission')
 u,v=np.meshgrid(np.arange(304,dtype=U)-152.,np.arange(122,dtype=U)-61.)
 beam=.233*np.exp(-.5*((u/58.)**2+(v/17.)**2))+.18*np.exp(-.5*((u/87.)**2+(v/4.2)**2))
 glint=save('Flare_under',paint([126,150,255],beam))
 ks=[(2316,0.),(2317,.95),(2320,.96),(2322,.77),(2327,.61),(2332,.32),(2341,.1),(2350,0.)]
 p.place('Flare_under',glint,11.44,[affinekey(n,where(n,'Song',139.,507.,2.),np.interp(n,*zip(*ks))) for n in range(2316,2351)],plane='emission')
def publish():
 p=Plan()
 for k in SHOTS:band(p,k)
 light(p)
 beam(p)
 p.finish('light')
if __name__=='__main__':publish()
