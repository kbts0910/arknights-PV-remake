from pigment import *
def color(patch):
 return c.cvtColor(patch,c.COLOR_BGR2GRAY).astype('float32')
def compare():
 runs=[]
 ns=[81,90,96,99,102,109,118,131,143,149,156,168,174,187,199,206,215]
 stats=[]
 prev=None
 def shrink(im,w):return c.resize(im,(w,round(w*560/1920)),interpolation=c.INTER_AREA)
 for n,im in readframes(80,219):
  if n not in A_TIMES:continue
  fg=c.imread(str(root/f'fields/wash_{n:03}.png'),-1)
  if fg is None:break
  im=lift(n,im)
  base=plate(n)
  a=fg[:,:,3].astype('float32')/255
  out=c.blendLinear(fg[:,:,:3],base,a,1-a)
  panels=[im,base,out]
  if n in ns:
   pict=np.hstack([c.resize(x[68:500,94:734],(342,225),interpolation=c.INTER_AREA) for x in panels])
   c.putText(pict,str(n),(4,219),0,.55,(0,0,170),1,c.LINE_AA)
   runs.append(pict)
  groups=[color(t)[25:518,33:793] for t in panels]
  if prev is not None:
   DX=[np.abs(a-b).mean() for a,b in zip(groups,prev)]
   n0=A_TIMES[A_TIMES.index(n)-1]
   x1,y1,s1=camera(middle(n));x0,y0,s0=camera(middle(n0))
   s=s1/s0;tr=np.array([[s,0,x1-x0*s+33*(s-1)],[0,s,y1-y0*s+25*(s-1)]])
   dx=[]
   for blur in [0,5,17]:
    for a,b in zip(groups,prev):
     diff=(c.warpAffine(b,tr,(760,493),borderMode=c.BORDER_REFLECT)-a)[20:-20,20:-20]
     if blur>0:diff=c.GaussianBlur(diff,(0,0),blur)
     dx.append(np.abs(diff).mean())
   stats.append([n]+DX+dx+[np.abs(groups[0]-q).mean() for q in groups[1:]])
  prev=groups
 a=np.array(stats)
 print('sample',len(a),'end',n)
 print('change ref/old/new, tracked 0,5,17, error old/new',a.mean(axis=0).round(2))
 np.savetxt('ink/metric.csv',a,fmt='%.3f',delimiter=',')
 c.imwrite('ink/study.jpg',np.vstack(runs[:6]),[c.IMWRITE_JPEG_QUALITY,90])
 if len(runs)>8:c.imwrite('ink/study2.jpg',np.vstack(runs[8:14]),[c.IMWRITE_JPEG_QUALITY,92])
if __name__=='__main__':compare()