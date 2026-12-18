"""Estimate the lens transition from the two masonry crosses, cloud and stones."""
from far_fit import *
def sigmafit():
 ref=frame(2625)[:,:,1].astype('float32')
 cols=['crossA','crossB','crossC','crossD','mast','foot','drift','branch','gap']
 sigmas=[.01,.36,.5,.64,.79,.92,1.10,1.25,1.4,1.56,1.72,1.9,2.1,2.4,2.8,3.2,3.6,4.0,4.4,4.9,5.5,6.3,7.1,8,9,10,11.3,12.6,14.4]
 lib={k:[] for k in cols}
 for k in cols:
  x,y,w,h=PATCH[k]
  for s in sigmas:
   il=max(0,x-43);jt=max(0,y-43)
   temp=ref[jt:y+h+43,il:x+w+43]
   img=c.GaussianBlur(temp,(0,0),s)
   lib[k].append(img[y-jt:y-jt+h,x-il:x-il+w].copy())
 values=[]
 for n,b in active([*range(2599,2616),2618,2623,2639,2651,2682]):
  g=b[:,:,1].astype('float32')
  row=[]
  for k in cols:
   x,y,w,h=PATCH[k]
   e=75 if k=='drift' else 28
   left=max(0,x-e)
   search=g[y-6:y+h+6,left:x+w+e]
   winner=[-1.,0.,0.]
   for s,t in zip(sigmas,lib[k]):
    corr=c.matchTemplate(search,t,c.TM_CCOEFF_NORMED)
    j,i=np.unravel_index(np.argmax(corr),corr.shape)
    z=corr[j,i]
    if z>winner[0]:winner=[z,s,i+left-x]
   row+=winner
  print(n,' '.join('%s %.2f %d'%(k,s,x) for k,(_,s,x) in zip(cols,np.reshape(row,(-1,3)))),flush=True)
  values.append([n,*row])
 np.savetxt(R/'aperture.csv',values,fmt='%.5f',delimiter=',')
if __name__=='__main__':sigmafit()
