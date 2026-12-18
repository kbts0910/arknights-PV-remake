"""Register nape height, horn pivots and the moving edge of the left shoulder."""
from palette import *
from anchors import spans

def landmarks():
 records=[]
 for n,im in active(range(NEAR,FAR)):
  g=im[:,:,1]
  data=[]
  for y in [22,80,130,158,208]:
   row=spans(g[y,460:1470]<201,8)
   val=[row[0][0]+460,row[0][1]+460,row[-1][0]+460,row[-1][1]+460] if row else [-1]*4
   data.append(val)
  mid=int(np.mean(data[2])) if n<2571 else 1008
  top=np.where((g[17:191,max(5,mid-80):max(6,mid+80)]<202).sum(1)>=4)[0]
  ym=(int(top[0]+17) if len(top) else -1)
  # A full-width band of dark, low variance across the tall folded collar.
  yc=417+int(np.argmax(np.max(g[417:529,mid-61:mid+93],1)<118))
  row=spans(g[yc+9,508:1395]<139,62)
  if row:x1,x2=max(row,key=lambda p:p[1]-p[0]);x1+=508;x2+=508
  else:x1=x2=-1
  yb=yc+49+np.argmin((g[yc+49:yc+99,mid-180:mid-75]<141).sum(1))
  xys=[]
  for y in [554,624,710,801]:
   row=spans(g[y,409:1610]<132,29)
   xys.extend([row[0][0]+409,row[-1][1]+409] if row else [-1,-1])
  records.append([n,mid,ym,yc,x1,x2,yb,*xys,*np.array(data).flatten()])
  if n%3==1 or n>=2571:print(n,'C',(mid,ym),'neck',(yc,x1,x2,int(yb)),*data[1:4],*xys)
 np.savetxt(R/'pivot.csv',records,delimiter=',',fmt='%d')
if __name__=='__main__':landmarks()
