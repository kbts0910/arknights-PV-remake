"""Pressure plates in the near snow, left of the logotype.

Warm paper shows through the dark areas at the fold. These short impressions
have their own held drawings, separate from the moving snow and slope.
"""
from eastern import *
RECT=(0,0,199,505)
# Curved sweep envelopes on the native 560-pixel strip. An exposure omitting
# the near mark is intentional. There is no slow travelling sprite here.
WESTMARKS={
 65:['M-4 -4 L42 -3 Q28 38 -6 65Z'],
 68:['M-4 -7 L75 -4 Q142 67 52 197 L-8 237Z'],
 71:['M-3 83 L69 100 Q105 188 -8 255Z','M-6 385 L47 394 Q31 449 -6 510Z'],
 75:['M-2 -8 L51 -2 Q26 32 -7 83Z'],
 77:['M-8 27 L32 20 Q65 59 -1 123Z'],
 81:['M-6 68 L45 72 Q0 105 -2 193Z'],
 87:['M23 65 L93 83 111 162 65 129Z','M17 239 Q78 264 110 176 L119 279 32 316Z'],
 90:['M-9 -9 L58 -4 Q32 47 -4 89Z'],
 93:['M-7 -3 L53 -4 4 88Z','M-8 89 Q95 166 57 322 L8 371 -3 354Z'],
 96:['M-4 103 L32 118 Q81 198 -4 317Z'],
 99:['M-6 58 L37 114 48 147 -3 136Z','M-7 162 Q112 233 -2 438Z'],
 102:['M-4 -6 L55 0 27 51 -10 52Z'],
 106:['M-5 60 L46 83 14 176 -8 158Z'],
 109:['M-8 45 L43 92 68 182 24 234 -6 250Z'],
 112:['M-8 105 Q75 192 23 273 L-9 318Z'],
 115:['M-8 113 Q55 148 53 250 L-9 286Z'],
 118:['M13 61 L57 84 73 151 28 128Z','M-8 235 L51 290 13 381 -8 381Z'],
 124:['M-8 82 L69 101 Q105 163 13 318 L-6 315Z'],
 127:['M-6 82 L54 105 Q99 184 25 286 L-8 313Z'],
 131:['M-5 -7 L35 1 Q75 71 -2 175Z'],
 137:['M-8 75 L54 89 Q86 155 47 241 L-8 235Z','M-7 222 L52 234 Q98 312 -7 443Z'],
 140:['M-5 66 L46 67 Q43 114 29 144 L-4 114Z','M-7 226 L36 248 27 318 -3 348Z'],
 143:['M-6 69 L42 86 39 146 -8 114Z','M-4 241 L42 206 Q55 292 -6 357Z'],
 146:['M-8 193 L75 216 Q109 319 22 424 L-8 462Z'],
 149:['M-7 73 L72 93 Q110 166 10 312 L-6 323Z'],
 152:['M-5 5 L59 22 Q69 89 11 222 L-4 323Z'],
 162:['M-9 83 L46 95 Q96 158 23 279 L-7 315Z'],
 165:['M-8 144 L54 158 Q108 213 24 371 L-5 402Z'],
 168:['M-8 193 L63 226 Q99 245 54 371 L-8 442Z'],
 172:['M-7 142 Q164 149 58 393 L-6 480Z'],
 174:['M-8 137 L35 155 12 230 -6 313Z'],
 181:['M-9 39 L58 110 67 194 -8 257Z'],
 184:['M-3 -5 L58 -4 41 78 -7 122Z'],
 187:['M-4 76 L21 95 23 154 -2 190Z'],
 190:['M-5 24 L75 49 53 128 -6 154Z','M-8 97 Q98 207 57 295 L-9 391Z'],
 193:['M-9 -5 L65 -6 Q92 84 -5 233Z'],
 202:['M-9 -5 L74 -3 Q88 80 -3 192Z'],
 206:['M147 204 L197 184 201 254 169 291Z'],
 209:['M-9 -4 L56 1 Q64 75 -8 219Z'],
 212:['M-7 20 L54 22 Q100 131 -4 286Z'],
 215:['M-8 14 L59 20 Q97 70 22 187 L-6 216Z']}
# Lift just the stray bristle remnants embedded in the old mountain.
# Do not modify the pan, new silhouettes or any of the character artwork.
GHOST={
 106:'M35 52 L89 79 113 142 55 144Z',
 112:'M39 51 L102 86 117 143 44 153Z',
 131:'M32 73 L143 96 Q167 167 84 318 L35 320Z',
 134:'M37 51 L128 81 Q154 166 83 308 L36 324Z',
 140:'M24 43 L106 63 Q137 152 83 286 L27 350Z',
 143:'M0 63 L103 71 Q139 168 78 311 L11 347Z',
 149:'M53 99 L134 114 Q175 233 77 342 L34 333Z',
 156:'M-9 108 L81 131 Q78 195 -8 324Z',
 159:'M6 103 L79 136 72 254 53 298 -8 252Z',
 162:'M-8 134 L76 142 42 277 -2 312Z',
 165:'M-9 88 L65 121 21 227 -6 208Z',
 168:'M-9 120 L49 139 43 254 -7 305Z',
 174:'M-6 145 L32 167 57 352 -1 387Z',
 177:'M-3 144 L43 155 29 210 -9 248Z'}
WEST=set(WESTMARKS)|set(GHOST)
def foliage(under,src,n,r,mask,dampen):
 s=intensity(src[slice0(r)])
 b=intensity(under[slice0(r)])
 gain=float(np.interp(n,[56,99],[.005,.994]))
 # The palette is set in diffuse light, then exposed through the same
 # fade-in as the neighbouring painting. The two inks are disjoint.
 grain0=grain(r,170+n)
 dark=(U([43.,32.,24.])+5.*grain0[:,:,None])*gain
 pale=(U([245.,240.,238.])+4.1*grain0[:,:,None])*gain
 delta=s-b
 lift=unit(delta/np.maximum(intensity(pale)-b,18.*gain))
 drop=unit(-delta/np.maximum(b-intensity(dark),18.*gain))
 # Measure dry detail and broad pressure separately. This keeps the
 # gaps in adjacent filaments when a mark turns at the edge of the paper.
 detail=np.maximum(abs(s-blur(s,2.1)),.8*abs(s-blur(s,5.2)))
 olddetail=abs(b-blur(b,2.75))
 if dampen:relief=fade(olddetail,1.1*gain,12.*gain)
 else:relief=fade(detail,1.5*gain,12.*gain)
 bulk=fade(abs(delta),11.*gain,34.*gain)
 load=.13+.86*np.maximum(relief,bulk)
 load*=fade(abs(delta),2.65*gain,16.*gain)
 sign=np.where((delta>=0.)[:,:,None],pale,dark)
 value=unit(lift+drop)
 if dampen:value*=.94
 a=unit(value*load)*mask*unit(1.+.036*grain0)
 return pigment(sign,a)
def near(sheet,n,v,base):
 if n not in WEST:return
 r=RECT
 main=stroke(r,*WESTMARKS[n],soft=3.5) if n in WESTMARKS else None
 if n in GHOST:
  old=stroke(r,GHOST[n],soft=4.4)
  if main is not None:old*=1.-fade(main,.04,.84)
  if np.amax(old)>.1:
   cel=foliage(base,v,n,r,old,True)
   if np.count_nonzero(cel[:,:,3]>11.)>15:
    sheet.stamp('Lift',r,cel,n,category='wash')
 if main is not None:
  cel=foliage(base,v,n,r,main,False)
  if np.count_nonzero(cel[:,:,3]>11.)>15:
   sheet.stamp('Whorl',r,cel,n,category='foreground')
def test():
 p=Sheet('temp')
 view=[]
 ids=[68,71,93,96,99,112,118,124,131,134,137,140,143,146,149,152,156,159,162,165,168,172,193,212]
 for n,v in grab(ids):
  b=render(n);near(p,n,v,b)
  old=render(n,False);q=p.render(n,b)
  r=(0,0,171,456)
  a,t,s=[im[slice0(r)] for im in [v,old,q]]
  print(n,'MAE',np.round([cv.absdiff(a,img).mean() for img in [t,s]],3),flush=True)
  tile=np.hstack([a,t,s])
  cv.putText(tile,str(n),(92,430),0,.6,(25,65,201),1,cv.LINE_AA)
  view.append(tile)
  if len(view)==6:
   jpeg('chalk'+str(n),np.vstack([np.hstack(view[i:i+2])for i in [0,2,4]]));view=[]
if __name__=='__main__':test()
