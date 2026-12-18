"""The ribbon and small flourishes before the tree, in exposure register."""
from quill import *
RIBBON=(120,134,534,290)
# The x coordinates along the ribbon are material markers. Each held
# drawing has its own bends and its own gaps, including completely dry ones.
BEATS={
 316:'M50 111 Q67 105 96 114 C132 126 151 113 179 93 Q216 69 230 74 C269 79 287 57 345 64',
 319:'M49 105 Q71 108 91 115 Q126 121 151 115 C174 91 200 76 222 73 C257 78 285 59 340 62',
 321:'M49 102 C68 100 90 119 125 116 Q142 116 175 94 Q215 62 230 72 Q249 76 301 64 L342 62',
 324:'M51 105 C78 114 104 124 141 110 Q165 96 190 89 C201 77 219 60 232 72 Q281 68 339 61',
 327:'M50 105 Q77 121 101 117 L133 109 Q164 90 191 77 Q215 63 231 70 Q269 68 336 62',
 331:'M49 103 Q82 121 123 111 C147 102 155 85 177 87 L192 81 Q204 64 225 68 Q262 73 335 60',
 334:'M48 105 C89 127 121 113 145 92 Q187 76 211 68 C239 62 255 75 281 66 L337 62',
 337:'M49 112 Q92 127 118 107 Q153 83 184 75 Q205 73 218 66 C245 65 265 76 285 66 L339 63',
 340:'M49 117 Q73 131 106 113 Q134 95 163 83 Q187 78 212 66 Q248 65 260 71 L334 62',
 343:'M49 121 C80 137 107 100 143 90 Q169 78 202 73 Q215 57 236 69 L275 68 334 62',
 346:'M48 118 L72 119 Q91 116 115 100 L143 88 Q164 75 190 73 Q219 54 244 70 L296 64 334 62',
 349:'M46 118 C79 136 99 111 127 96 Q168 67 194 75 Q219 56 233 67 Q249 75 273 70 L333 61'}
# Small independent stains. On a few exposures they turn through nearly
# a right angle while the far end is still wrapped around the tree.
FLOURISH={
 316:['M87 87 L106 89 117 102 101 118 90 113Z'],
 319:['M248 52 L280 51 280 72 254 66Z'],
 321:['M180 65 L222 59 243 66 222 72Z'],
 324:['M171 71 L195 80 191 93 167 87Z','M221 63 L271 51 281 90 223 92Z'],
 327:['M74 101 L110 83 118 133 90 142Z','M152 73 L176 54 182 96 156 106Z','M224 53 L278 39 296 63 298 88 265 94 226 77Z'],
 331:['M42 96 L95 103 119 115 105 129 61 122Z'],
 334:['M146 83 L177 68 195 70 193 93 161 97Z'],
 337:['M135 78 L172 71 179 86 141 99Z'],
 340:['M145 86 L169 68 178 94 145 99Z'],
 343:['M144 76 L176 72 194 109 191 126 158 93Z','M224 66 Q253 21 277 70 L292 101 249 85Z'],
 346:['M50 117 L68 95 80 109 86 129 57 123Z','M143 61 L167 51 163 97 151 99Z','M170 59 L190 66 193 92 168 114Z','M278 39 L307 44 326 57 304 81 279 95 269 81Z'],
 349:['M35 122 Q51 81 79 102 L83 126Z','M183 54 L194 55 210 78 186 97 169 81Z']}
def paper(rect,seed,luma=220.5):
 noise=grain(rect,seed)
 return (noise*3.2+luma)[:,:,None]+U([.4,.9,1.7])
def lift(sheet):
 # V8 contains a pale mark in the left paper at every exposure from
 # F325. It belongs on 340-342. Lift pigment only within its old footprint.
 t=render(330)
 r=(0,320,93,560)
 m=intensity(t[slice0(r)])
 b=stroke(r,'M-5 347 Q55 359 60 428 Q55 502 -5 548Z',soft=3.)
 ink=fade(m,218.,192.)
 ink=np.maximum(ink,blur(ink,.85)*.82)
 tex=pigment(paper(r,20,218.8),b*ink)
 sheet.stamp('PaperLift',r,tex,325,339,'paper')
 sheet.stamp('PaperLift',r,tex,343,351,'paper')
 # Short dash remaining at the tie when the old ribbon head is muted.
 r=(395,183,447,215)
 m=stroke(r,'M402 199 Q411 196 438 197',radius=8,soft=.85)
 sheet.stamp('KnotLift',r,pigment(paper(r,23,221.9),m),325,351,'paper')
def knot(sheet,n,src,clean=None):
 r=RIBBON
 v=src[slice0(r)]
 z=intensity(v)
 x,y=field(r)
 line=stroke(r,BEATS[n],radius=20,soft=1.5,local=True)
 # Wider turn of the streamer tip. The delicate leading fringe can
 # trail well above the centreline on F346 and F349.
 tip=stroke(r,'M42 100 L75 92 105 104 141 105 128 127 51 132Z',local=True,soft=2.1)
 line=np.maximum(line,tip)
 if n>321:line*=fade(x,463.,454.)
 else:line*=fade(x,466.,456.)
 flare=stroke(r,*FLOURISH[n],local=True,soft=1.18)
 flare*=1.-line
 mask=np.maximum(line,flare)
 # Resolve a continuous two-pigment wash from pressure and broad hue.
 # The tonal map is painted with new grain, not a cut piece of the plate.
 b,g,t=cv.split(U(v))
 base=221.9+1.4*fade(y,269.,193.)
 dark=base-z
 energy=fade(dark,13.,55.)*mask
 stain=blur((t-b-1.5)*energy,3.55)/(blur(np.maximum(dark,0.)*energy,3.55)+.28)
 blush=fade(stain,.019,.28)*.91
 blush=unit(blush+.13*fade(x,330.,194.))
 deep=U([40.,37.,38.]);warm=U([67.,66.,125.])
 colour=deep+(warm-deep)*blush[:,:,None]
 colour+=grain(r,n)[:,:,None]*4.8
 # Measure the transmittance against the unlettered material at this pose,
 # including the small clean notch left behind by the old knot.
 if clean is None:clean=sheet.render(n,render(n))
 backing=intensity(clean[slice0(r)])
 contrast=backing-z
 alpha=unit(contrast/np.maximum(backing-intensity(colour),36.))
 alpha*=fade(contrast,2.8,11.)*fade(dark,1.,9.)*unit(1.01+.025*grain(r,n+30))
 # Fill minor nicks in the reflective side of the ribbon from the
 # opposite direction. This is a paper-coloured glaze with new grain.
 clear=paper(r,n+91,231.0)
 lift=unit((z-backing)/np.maximum(intensity(clear)-backing,13.))
 lift*=fade(z-backing,4.,19.)*fade(backing,222.,202.)
 colour=np.where((lift>0.)[:,:,None],clear,colour)
 alpha+=lift
 # Clean transfer of overlaps. Lighter dry crumbles can be switched off
 # without cutting holes through the main ribbon.
 core=line*alpha
 dust=alpha*flare
 sheet.stamp('Silk',r,pigment(colour,core),n,category='ribbon')
 if np.max(dust)>.11:sheet.stamp('Fray',r,pigment(colour,dust),n,category='ribbon')
def test():
 sheet=Sheet('test');lift(sheet);rows=[]
 for n,v in grab(POSES):
  knot(sheet,n,v)
  b=render(n);q=sheet.render(n,b);raw=render(n,False)
  r=(129,156,508,291)
  u,t,w=[p[slice0(r)] for p in (v,raw,q)]
  e=cv.absdiff(u,t).mean();f=cv.absdiff(u,w).mean()
  print(n,round(e,2),round(f,2))
  rows.append(np.hstack([u,t,w]))
  if len(rows)==6:jpeg('silk'+str(n),np.vstack(rows));rows=[]
if __name__=='__main__':test()
