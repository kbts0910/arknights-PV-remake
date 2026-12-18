"""Compare decoded typography at fixed source locations. No render imports."""
import argparse,json,os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont

os.chdir(Path(__file__).resolve().parents[1])
parser=argparse.ArgumentParser()
parser.add_argument('baseline',help='Earlier Visit.mp4 from the same 856-frame interval')
args=parser.parse_args()
out=Path('review')
out.mkdir(exist_ok=True)
focus=[
 ('MOORE · 第一个 O',330,1021,1016,124,40,(1069,1023,18,27)),
 ('载入成功 · 入',1000,907,1016,124,40,(945,1022,24,28)),
 ('一般商业用途 · 商',900,942,1016,124,40,(992,1022,24,28)),
 ('CONFIRMED · M',355,983,519,124,40,(1057,528,17,22))]
# All coordinates are in the decoded 1920 x 1080 picture. No realignment,
# thresholding or selection of best frames based on the final render.
latin=[
 (191,790,528,340,24),(355,945,528,335,24),(400,945,528,220,24),
 (462,945,528,224,24),(355,59,117,275,43),(355,59,162,272,21),
 (355,55,186,200,39),(355,262,186,75,39),(355,1573,945,139,33),
 (355,1713,945,115,33),(650,755,409,415,54),(650,758,474,403,51),
 (650,753,534,420,43),(710,998,508,280,34),(789,969,508,315,34),
 (930,1197,495,220,34),(930,1419,495,166,34),(521,750,523,420,34),
 (355,512,608,320,32)]
regions=[]
for name,area in zip(json.loads(Path('assets/latin.json').read_text('utf8')),latin,strict=True):
 regions.append(('Latin',name,*area))
for a,z,txt in json.loads(Path('assets/captions.json').read_text('utf8')):
 f={278:330,865:900,990:1000}.get(a,(a+z)//2)
 regions.append(('Caption',txt,f,768,1008,400,56))
for name,f,x,y,w,h,box in focus:
 regions.append(('Detail',name,f,*box))
regions.extend([('Case','Label',1000,630,334,150,58),('Case','Emboss',1000,550,477,44,320)])
frames=sorted({row[2] for row in regions})
sources=[('reference/source.mp4',0),(args.baseline,169),('renders/Visit.mp4',169)]
def decode(path,offset):
 cap=cv2.VideoCapture(path)
 assert (cap.get(3),cap.get(4),cap.get(5))==(1920,1080,25)
 if offset:assert cap.get(7)==856
 result={}
 for f in frames:
  cap.set(cv2.CAP_PROP_POS_FRAMES,f-offset)
  ok,im=cap.read()
  assert ok and int(cap.get(cv2.CAP_PROP_POS_FRAMES))==f-offset+1
  result[f]=im
 cap.release()
 return result
movies=[decode(*item) for item in sources]
def highpass(im):
 gray=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('float32')
 return gray-cv2.GaussianBlur(gray,(0,0),1.55)
def compare(a,b):
 return round(float(np.corrcoef(a.ravel(),b.ravel())[0,1]),5)
rows=[]
for kind,name,f,x,y,w,h in regions:
 masks=[highpass(movie[f][y:y+h,x:x+w]) for movie in movies]
 row=dict(kind=kind,name=name,source_frame=f,box=[x,y,w,h],
          old=compare(masks[0],masks[1]),new=compare(masks[0],masks[2]))
 raw=Path(f'cache/F12_{f:04}.png')
 if raw.exists() and kind=='Detail':
  row['F12']=compare(masks[0],highpass(cv2.imread(str(raw))[y:y+h,x:x+w]))
 print(kind,name,row['old'],row['new'],row.get('F12',''))
 rows.append(row)
(out/'Typography.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',23)
def sheet(items,scale,filename):
 width=124*scale
 canvas=Image.new('RGB',(3*width+64,80+len(items)*(40*scale+78)),'#17191b')
 pen=ImageDraw.Draw(canvas)
 for i,title in enumerate(('原片','旧版','新版')):
  pen.text((16+(width+16)*i,16),title,font=font,fill='#ffbc75' if i==2 else '#f2f2ef')
 for j,(name,f,x,y,w,h,_) in enumerate(items):
  top=64+j*(h*scale+78)
  pen.text((16,top),f'{name}     /     F {f:04d}     /     {(f-169)/25:.2f} s     /     {scale}×',font=font,fill='#c0c5cb')
  for i,movie in enumerate(movies):
   crop=Image.fromarray(movie[f][y:y+h,x:x+w,::-1])
   canvas.paste(crop.resize((width,h*scale),Image.Resampling.NEAREST),(16+(width+16)*i,top+48))
 canvas.save(out/filename)
sheet(focus,4,'Focus.png')
sheet(focus[:2],6,'Moore-Loaded.png')
sheet(focus[2:],6,'Business-Confirmed.png')
