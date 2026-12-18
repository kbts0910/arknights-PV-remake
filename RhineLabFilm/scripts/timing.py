"""Check decoded cue boundaries and typing against the same source frames."""
from pathlib import Path
import os,json,cv2,numpy as np
os.chdir(Path(__file__).resolve().parents[1])
cues=json.loads(Path('assets/captions.json').read_text('utf8'))
# Dark ink probes for the two Os, processing periods, file number and security level.
probes=[
 (330,338,1215,530,15,18,333),(330,338,1232,530,15,18,334),
 (440,486,1151,545,3,4,445),(440,486,1156,545,3,4,450),
 (440,486,1160,545,4,4,455),(770,777,1188,516,17,20,773),
 (765,777,1266,516,10,20,776),(857,868,1404,505,5,15,867),
 (893,903,1566,503,13,18,903)]
def read(path,offset):
 v=cv2.VideoCapture(path)
 v.set(1,offset)
 masks=[]
 onsets=[[] for _ in probes]
 for f in range(169,1025):
  ok,frame=v.read()
  assert ok
  a=frame[1008:1064,768:1168,1].astype('float32')
  masks.append((a-cv2.GaussianBlur(a,(0,0),1.55)).ravel())
  for j,(start,end,x,y,w,h,_) in enumerate(probes):
   if start<=f<=end:
    area=frame[y:y+h,x:x+w,1]
    if (area<80).sum()>=max(1,w*h*.065):onsets[j].append(f)
 v.release()
 return np.asarray(masks),onsets
src,original=read('reference/source.mp4',169)
new,rendered=read('renders/Visit.mp4',0)
result={'captions':[],'typing':[]}
for a,z,text in cues:
 template=src[(a+z)//2-169]
 matched=[]
 for frames in (src,new):
  strength=frames@template/(template@template)
  active=np.flatnonzero(strength>.5)+169
  matched.append([int(active[0]),int(active[-1]),len(active)])
 result['captions'].append([text,*matched])
 print(text,*matched)
for j,probe in enumerate(probes):
 result['typing'].append([probe,original[j],rendered[j]])
 print(probe[-1],original[j][:2],rendered[j][:2])
Path('review/Timing.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
for (_,orig,rev),(a,z,_) in zip(result['captions'],cues):
 assert orig==rev==[a,z,z-a+1],(orig,rev)
for probe,orig,rev in result['typing']:
 assert orig==rev and orig[0]==probe[-1],(probe,orig,rev)
