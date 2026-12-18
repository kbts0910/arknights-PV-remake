from stage import *
def test():
 iw=[]
 wires=[]
 keys=list(range(1119,1221,4))
 for n,a in source(keys):
  roi=remap(a,n,-.84,942,0,204,688)
  view=u8(roi.astype(np.float32)*2.15)
  c.putText(view,str(n),(5,30),0,.65,(38,208,255),1,c.LINE_AA)
  iw.append(fit(view,.61))
  low=c.resize(a[385:,:],(732,165),interpolation=c.INTER_AREA)
  low=u8(low.astype('float32')*2.45)
  c.putText(low,str(n),(4,22),0,.56,(145,238,255),1,c.LINE_AA)
  wires.append(low)
 save(R/'flags.jpg',np.vstack([np.hstack(iw[0:13]),np.hstack(iw[13:])]))
 for k,i in enumerate([0,14]):
  save(R/f'wires{k}.jpg',np.vstack([np.hstack(wires[j:j+2]) for j in range(i,min(i+14,len(wires)),2)]))
if __name__=='__main__':test()
