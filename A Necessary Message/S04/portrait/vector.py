"""Traced inscription masters. Units are original pixels, top at frame row 415."""
from typeset import *
DRAW={
 'O':(108,[
  'M110 14 C178 14 225 66 225 128 C225 185 181 235 110 235 C45 235 0 190 0 130 C0 57 49 14 110 14 Z',
  '!M99 20 C167 17 204 79 205 137 C207 193 179 231 120 230 C66 229 20 187 19 111 C19 60 49 21 99 20 Z']),
 'N':(330,[
  'M0 19 Q22 20 30 21 L102 178 C104 182 104 178 104 172 L104 50 Q103 22 86 25 L86 20 L129 21 L129 25 Q110 24 110 54 L110 233 L105 233 L24 52 L25 198 Q24 226 43 226 L44 231 L2 230 L2 226 Q19 225 19 203 L18 47 Q18 22 1 24 Z']),
 'e':(454,[
  'M102 15 C150 15 161 55 191 38 L197 35 L200 39 L35 184 Q68 227 115 226 C151 226 171 206 190 180 L195 180 C177 213 149 235 108 235 C41 235 0 189 0 126 C0 62 47 15 102 15 Z',
  '!M34 179 C21 162 19 138 19 114 C19 57 49 20 101 20 Q133 20 151 38 Q166 54 142 76 L34 179 Z']),
 'B':(1214,[
  'M0 19 Q28 22 58 21 C100 21 96 73 65 77 Q122 82 122 147 C122 202 92 235 42 233 Q33 220 18 219 L18 45 Q19 24 0 24 Z',
  '!M38 41 Q38 25 54 25 Q78 25 73 56 Q70 78 48 78 Q38 79 38 70 Z',
  '!M38 96 Q37 82 51 82 Q102 82 102 151 Q102 225 55 227 Q38 228 38 214 Z']),
 'L':(1334,[
  'M0 20 L56 21 L56 25 C38 25 37 33 37 52 L37 199 Q37 225 55 226 L72 226 C98 226 102 213 100 145 L105 145 L107 231 L0 231 L0 226 Q19 227 19 206 L19 46 Q18 24 0 24 Z']),
 'A':(1430,[
  'M0 227 Q17 226 25 202 L67 18 L71 18 L117 203 Q122 226 139 226 L139 230 L87 230 L87 226 Q101 225 98 209 L81 114 Q80 106 69 106 L57 106 Q49 106 48 115 L29 204 Q25 226 42 226 L42 231 L0 231 Z',
  '!M52 96 L61 57 L73 98 Q73 102 68 102 L56 102 Q50 102 52 96 Z']),
 'D':(1562,[
  'M0 19 Q56 22 86 22 C164 22 190 78 190 129 C190 189 143 234 77 231 L0 230 L0 226 Q20 226 20 207 L18 47 Q18 25 0 24 Z',
  '!M37 24 Q69 24 95 28 C148 34 171 72 171 127 C171 198 126 227 85 227 L39 226 Q36 130 37 24 Z']),
 'T':(95,[
  'M9 17 L113 22 L115 109 L110 109 C106 48 104 25 80 25 Q70 25 70 40 L72 204 Q71 225 89 226 L89 231 L37 231 L37 226 Q53 226 53 203 L51 41 Q51 23 44 23 Q22 20 21 46 L18 106 L14 106 Z']),
 'H':(225,[
  'M2 21 L55 21 L55 25 Q37 25 37 46 L37 66 Q37 78 45 78 L84 78 Q94 78 94 68 L94 49 Q94 25 77 25 L77 20 L131 21 L131 25 Q114 25 114 46 L112 201 Q113 226 131 226 L131 231 L77 231 L77 226 Q94 226 94 202 L93 95 Q93 82 83 82 L47 82 Q37 82 37 95 L39 204 Q39 226 54 226 L54 231 L1 231 L1 226 Q19 226 19 204 L19 45 Q19 25 2 25 Z']),
 'R':(1501,[
  'M0 19 L61 20 C114 20 138 75 67 82 Q97 91 100 159 C104 194 112 225 130 226 L130 231 L104 231 Q86 223 79 137 Q75 83 48 83 Q38 83 38 97 L39 204 Q39 226 58 226 L58 231 L3 231 L3 226 Q20 226 20 205 L19 46 Q19 25 1 24 Z',
  '!M38 37 Q39 24 53 24 C74 24 92 29 92 50 C92 75 77 78 56 78 L48 78 Q38 78 38 68 Z'])}
WORDSPECS={
 'One':[('O',108),('N',330),('e',454)],
 'Blade':[('B',1214),('L',1334),('A',1430),('D',1562),('e',1690)],
 'The':[('T',95),('H',225),('e',355)],
 'Earth':[('e',1217),('A',1380),('R',1501),('T',1620),('H',1739)]}
LIFT={'One':(1348,1387),'Blade':(1366,1387),'The':(1438,1457),'Earth':(1443,1458)}
HEIGHT=END-TOP
def render_glyph(letter):
 _,contours=DRAW[letter]
 a=np.zeros((HEIGHT*3,260*3),np.uint8)
 for spec in contours:
  p=path(spec.lstrip('!'))+[9.,0.]
  cv.fillPoly(a,[np.int32(np.rint(p*3))],0 if spec.startswith('!') else 255,cv.LINE_AA)
 return area(a,(260,HEIGHT)).astype(U)/255.
@lru_cache(1)
def pos():
 u=np.loadtxt(str(QA/'tracking.csv'),delimiter=',')
 return {(int(w),int(n),int(i)):(x,c) for n,w,i,x,c in u}
def shift(word,n,i):
 n=min(max(n,CLEAR[word][0]),CLEAR[word][1])
 dx,v=pos()[(list(WORDS).index(word),n,i)]
 if v<.49 or abs(dx)>35:
  return shift(word,n-1,i) if n>CLEAR[word][0] else 0.
 return float(dx)
def trace(word,i):
 letter,base=WORDSPECS[word][i]
 v=render_glyph(letter);low=base-9
 n,m,l,r,a=WORDS[word]
 t=[]
 for j in range(*LIFT[word]):
  d=shift(word,j,i)
  mat=U([[1.,0.,low-l+d],[0.,1.,0.]])
  art=warp(masks(word)[j-n],mat,(260,HEIGHT),True)
  t.append(art)
 q=np.median(np.stack(t),axis=0)/255.
 # Use the measured anti-aliased edge only in a narrow strip of the drawn master.
 # Occlusion by the pale rail or a neighbouring letter falls back to the drawing.
 d=blur(v,3.5)
 delta=clip((q-.13)/.69)-v
 trust=fade(d,.045,.19)*fade(d,.961,.8)
 trust[:,245:]=0.
 trust[70:94]*=.28 if word=='One' else .95
 trust[108:132]*=.28
 # A dark coat crosses the lower bowl and can falsely punch a hole through its ink.
 if letter=='B':trust[174:,:112]*=.075
 if letter=='e' and word in ('One','The'):
  trust*=.71
 if letter=='e' and word=='Blade':trust[:118,127:]*=.65
 if word=='The' and letter=='H':trust[116:175,:]*=.4
 u=clip(v+trust*delta*.86)
 a2=clip((u-.115)/.78)
 # Isolated dirt is animated separately.
 cnt,lab,boxes,_=cv.connectedComponentsWithStats((a2>.42).astype('uint8'))
 keep=(boxes[:,4]>15);keep[0]=False
 a2*=cv.dilate(np.uint8(keep[lab]),None)
 return low,blur(U(a2),.48)
def print_masters():
 rows=[]
 for k in WORDS:
  n,m,l,r,_=WORDS[k]
  a=np.zeros((HEIGHT,r-l),U);b=np.zeros_like(a)
  for i,(letter,x) in enumerate(WORDSPECS[k]):
   u,v=trace(k,i)
   q=slice(u-l,min(r-l,u-l+v.shape[1]))
   a[:,q]=np.maximum(a[:,q],v[:,:a[:,q].shape[1]])
   b[:,q]=np.maximum(b[:,q],render_glyph(letter)[:,:b[:,q].shape[1]])
  t=U(masks(k)[_-n])/255.
  match=(t>.5)&(a>.5)
  print(k,'pixels',int(t.sum()),int(a.sum()),int(b.sum()),'miss',int(((t>.63)&(a<.3)).sum()),'over',int(((a>.72)&(t<.36)).sum()))
  arr=u8(np.stack((t,a,match.astype(U)),axis=2)*255.)
  rows.append(cv.copyMakeBorder(arr,0,0,0,1088-arr.shape[1],cv.BORDER_CONSTANT))
 dump('master_overlay',np.vstack(rows))
if __name__=='__main__':print_masters()
