"""Compare the local encoded production video with the Cycles proofs.
Export whole canvases at two columns with an identifying caption above."""
from Studio.source import *
from PIL import Image,ImageDraw,ImageFont
def main():
 ds=ROOT/'S01'
 d=ds/'review'
 v=c.VideoCapture(str(ds/'Snowfield_01.mp4'))
 keys=[106,224,234,309,331,349,352,356,359,362,365,434,446,469,474,475,487,490,495,499]
 font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',17)
 rows=[];metrics=[]
 for i in range(500):
  assert v.grab()
  if i not in keys:continue
  ok,b=v.retrieve();assert ok
  p=(ds/'check.png' if i==487 else d/f'cycle_{i}.png')
  a=c.imread(str(p));assert b.shape==a.shape and a.shape==(1080,1920,3)
  delta=c.absdiff(a,b)
  val=[i,delta.mean(),delta[256:816].mean(),float((delta[256:816]>40).mean())]
  print(i,*[round(float(q),4) for q in val[1:]],flush=True)
  metrics.append(val)
  size=(1024,34)
  hdr=Image.new('RGB',size,(29,32,34))
  pen=ImageDraw.Draw(hdr)
  for x,tag,col in [(9,'COMPOSITE','#e4aa74'),(521,'CYCLES','#abc4d1')]:
   pen.text((x,6),f'F{i:03}   {tag}',fill=col,font=font)
  full=c.resize(np.hstack([b,a]),(1024,288),interpolation=c.INTER_AREA)
  rows.append(np.vstack([np.asarray(hdr)[:,:,::-1],full]))
 v.release()
 for j in range(4):
  save(d/f'cycles_09{chr(97+j)}.jpg',np.vstack(rows[j*5:(j+1)*5]))
 np.savetxt(d/'cycles_09.csv',metrics,fmt='%d,%.6f,%.6f,%.6f',delimiter=',',header='frame,mean_abs_full,mean_abs_crop,area_over_40',comments='')
if __name__=='__main__':main()
