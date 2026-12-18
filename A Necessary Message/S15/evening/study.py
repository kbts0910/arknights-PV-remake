"""Exposure notes for the sunset and leafless tree."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from Studio.source import *
from Studio.layers import Stack,Scene,draw,over,state,textures,floats
import hashlib,json
D=ROOT/'S15/evening'
R=D/'review'
FIRST=5375
LAST=5624
def stack(folder=D,first=FIRST,last=LAST):return Stack(folder,first,last,0,(1920,1080))
def frames(ids):yield from grab(ids,False)
def full(n):return next(frames([n]))[1]
def scan():
 R.mkdir(parents=True,exist_ok=True)
 prev=None;data=[];contact=[]
 sample=set([FIRST-1,FIRST,FIRST+1,*range(FIRST+8,LAST-2,8),LAST-1,LAST,LAST+1])
 for n,b in frames(range(FIRST-1,LAST+2)):
  if prev is not None:
   diff=c.absdiff(prev,b)
   masks=[diff[:280],diff[429:680],diff[794:],diff[:,:631],diff[:,660:1260],diff[:,1353:]]
   g,r=b[:,:,1],b[:,:,2]
   light=np.sum((g>189)&(r>219))
   red=np.sum((r>153)&(r.astype('float32')-g>56.)&(g<136))
   record=[n,diff.mean(),*[p.mean() for p in masks],np.sum(diff[:,:,1]>31),light,red,np.mean(g),np.max(diff)]
   data.append(record)
   if diff.mean()<.66 or diff.mean()>6.8 or n in [FIRST,LAST]:
    print(n,np.round(record[1:8],3),record[8:11],flush=True)
  if n in sample:
   thumb=fit(b,.3125)
   c.putText(thumb,str(n),(7,23),0,.61,(51,51,51),3,c.LINE_AA)
   c.putText(thumb,str(n),(7,23),0,.61,(209,218,238),1,c.LINE_AA)
   contact.append(thumb)
   if len(contact)==6 or n==LAST+1:
    if len(contact)%2:contact.append(np.zeros_like(thumb))
    save(R/('Study'+str(n)+'.jpg'),np.vstack([np.hstack(contact[i:i+2]) for i in range(0,len(contact),2)]))
    contact=[]
  prev=b
 np.savetxt(R/'timing.csv',data,delimiter=',',fmt='%.5f',header='n,d,top,middle,foot,left,centre,right,changed,light,red,green,max',comments='')
if __name__=='__main__':scan()
