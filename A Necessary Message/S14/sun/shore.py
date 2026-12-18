from S14.sun.meters import *
def review():
 rows=[]
 for n in [4908,4912,4931,4954,4968,4983,5011,5034,5067,5086,5105,5113]:
  y=int(point(n,960.,574.,.14)[1])
  ground0=frame(n)[y-56:y+97]
  t=ground0.copy()
  for i in range(0,1920,100):c.line(t,(i,56),(i+15,56),(34,198,247),1)
  c.putText(t,str(n),(8,31),0,.65,(123,178,245),1,c.LINE_AA)
  rows.append(t)
 for j in [0,6]:save(S/('shelf_'+str(j)+'.jpg'),np.vstack(rows[j:j+6]))
 d=frame(REF)
 patch=d[533:638]
 save(S/'snowdetail.jpg',fit(patch[:,640:1178],2.))
 for x in range(45,1920,70):
  p=patch[:,x-35:x+35].astype('float32')
  a=p.mean(1)[:,2]
  g=a[19:65]-a[22:68]
  print(x,'ridge',int(np.argmax(g))+553,'contrast',round(float(g.max()),2),'red',a[26:80:5].round().astype('int32'))
if __name__=='__main__':review()
