from Studio.source import *
D=ROOT/'S03/graves'
R=D/'review'
def ncc(a,b):
 z=c.matchTemplate(a,b,c.TM_CCOEFF_NORMED)
 mn,mx,_,(x,y)=c.minMaxLoc(z)
 off=0
 if y>0 and y<z.shape[0]-1:
  u,w,v=z[y-1:y+2,x]
  off=np.clip((v-u)/max(1e-4,2.*(2*w-u-v)),-.5,.5)
 return [x,y+off,mx]
def offsets():
 ref=next(grab([1221],False))[1][132:948,:,1]
 masks=[(376,415,901,504),(744,665,1080,732),(10,399,310,660),(674,472,1359,592),(696,712,1344,746)]
 rows=[]
 for n,im in grab(range(1189,1237),False):
  im=im[132:948,:,1]
  out=[n]
  for i,(x,y,r,b) in enumerate(masks):
   sample=im[y-27:min(816,b+124),x-4:r+4]
   target=ref[y:b,x:r]
   if n<1194 and i in (1,4):out+=[0,109,0];continue
   if i>=3:sample=255-np.minimum(sample,70)*3;target=255-np.minimum(target,70)*3
   xx,yy,corr=ncc(sample,target)
   out+=[xx-4,yy-27,corr]
  rows.append(out)
 np.savetxt(R/'words.csv',rows,fmt='%.3f',delimiter=',')
 print(np.array(rows)[::2,::1].round(1))
if __name__=='__main__':offsets()
