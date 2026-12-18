from .micro import *
def test():
 scene=Scene([D/k for k in ('paintings.json','symbols.json','print.json')],0,1080)
 for index,frames in enumerate([[1478,1483,1497,1510,1519,1526,1527,1528,1529,1530,1531,1533,1539,1546,1551,1559,1565,1581,1584],[1585,1588,1599,1617,1626,1633,1643,1644,1645,1647,1652,1668,1682,1694,1701,1707,1715]]):
  z=[]
  for n in frames:
   out=scene.render(n);ref=sample(n)
   def strip(im):
    if index==0:
     return np.hstack((im[485:563,95:485],im[485:563,1236:1674]))
    return im[449:587,1234:1622]
   a,b=strip(ref),strip(out)
   row=np.hstack((a,b))
   c.putText(row,str(n),(0,22),0,.55,(112,248,231),1)
   z.append(row)
  save(R/f'microcheck{index}.png',np.vstack(z))
if __name__=='__main__':test()
