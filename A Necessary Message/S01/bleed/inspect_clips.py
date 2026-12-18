from pathlib import Path
import sys,json,numpy as np,cv2 as c
c.setNumThreads(3)
D=Path('bleed')
layers=[q for q in json.load(open('v3/scene.json'))['layers'] if q['name'].startswith('B04_')]
times=[q['keys'][0][0] for q in layers if 'Collar' in q['name'] and 232<=q['keys'][0][0]<=324]
def center(n):return np.rint([1035+1.675*(n-230),256+203-.538*(n-230)]).astype(int)
def anchor(n):return center(n)-[126,59]
def fetch():
 vs=[c.VideoCapture(f) for f in ['../A Necessary Message.mp4','v3/Snowfield_01.mp4']]
 for v in vs:v.set(1,230)
 buf=[]
 for n in range(230,325):
  for v in vs:v.grab()
  if n not in times:continue
  x,y=anchor(n)
  pair=[v.retrieve()[1][y:y+212,x:x+222] for v in vs]
  buf.append(pair)
 return np.array(buf)
def sheet(buf,f='clips'):
 imgs=[]
 for n,row in zip(times,buf):
  k=np.hstack(row)
  c.putText(k,str(n),(2,205),0,.55,(0,0,170),1,c.LINE_AA)
  imgs.append(k)
 for i in range(0,len(imgs),15):
  sub=imgs[i:i+15]
  while len(sub)%3:sub.append(sub[-1])
  c.imwrite(str(D/f'{f}{i}.jpg'),np.vstack([np.hstack(sub[j:j+3]) for j in range(0,len(sub),3)]))
if __name__=='__main__':
 buf=fetch();sheet(buf)
 np.savez_compressed('bleed/study.npz',buf=buf)
 print(times)
