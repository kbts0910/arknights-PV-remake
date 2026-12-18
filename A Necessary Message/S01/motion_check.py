from pigment import *
vs=[c.VideoCapture(path) for path in ['../A Necessary Message.mp4','v2/Snowfield_01.mp4','Snowfield_01.mp4']]
saved=[];prev=None;last=None;last_n=None;aa=[];bb=[];hold=[[],[]]
for v in vs:v.set(1,95)
for n in range(95,351):
 assert all(v.grab() for v in vs)
 b=n>=230
 if 219<=n<231:prev=last=None;continue
 if n>=325 and n not in (325,326,329,340,350):continue
 frames=[v.retrieve()[1][256:816] for v in vs]
 if n in [99,106,118,131,152,172,206,218,237,259,277,296,312,324]:
  saved.append(np.hstack([c.resize(t,(482,141),interpolation=c.INTER_AREA) for t in frames]))
 if n>=325:
  print('post',n,np.abs(frames[1].astype('float32')-frames[2]).mean());continue
 x,y,w,h=(1440,31,475,514) if b else (40,39,734,456)
 q=[i[y:y+h,x:x+w,1].astype('float32') for i in frames]
 if n not in (B_TIMES if b else A_TIMES):
  if prev is not None:hold[int(b)].append([np.abs(i-j).mean() for i,j in zip(q,prev)])
 else:
  if last is not None:
   if b:tr=np.array([[1.,0,-1.36*(n-last_n)],[0,1,-.035*(n-last_n)]])
   else:
    dx,dy,s=camera(middle(n));ux,uy,z=camera(middle(last_n))
    tr=np.array([[s/z,0,dx-ux*s/z+x*(s/z-1)],[0,s/z,dy-uy*s/z+y*(s/z-1)]])
   residuals=[(i-c.warpAffine(j,tr,(w,h),borderMode=c.BORDER_REFLECT))[17:-17,20:-20] for i,j in zip(q,last)]
   v1=[np.abs(i-j).mean() for i,j in zip(q,last)]
   v2=[np.abs(v).mean() for v in residuals]
   v3=[np.abs(c.GaussianBlur(v,(21,21),5)).mean() for v in residuals]
   (bb if b else aa).append(v1+v2+v3)
  last=q;last_n=n
 prev=q
for j,s in enumerate([aa,bb]):
 print('active, motion compensated, blurred',j,len(s),np.mean(s,0).round(2))
 print('hold',np.mean(hold[j],0).round(2))
for i in range(2):c.imwrite(f'review/v3_study{i}.jpg',np.vstack(saved[7*i:7*i+7]),[c.IMWRITE_JPEG_QUALITY,92])
