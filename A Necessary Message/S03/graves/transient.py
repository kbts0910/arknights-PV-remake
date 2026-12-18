from stage import *
def run():
 ims={}
 features=[]
 for n,a in source(range(1122,1217)):
  ims[n]=a[:619,674:,1].copy()
 for n in range(1126,1213):
  i=ims[n]
  med=.5*(ims[n-4].astype('float32')+ims[n+4].astype('float32'))
  mask=(med-i>18.)&(i<42)&(med<85)
  count,lab,stats,centers=c.connectedComponentsWithStats(c.dilate(mask.astype('uint8'),np.ones((9,9),np.uint8)))
  for j in range(1,count):
   x,y,w,h,size=stats[j];x+=674
   if w<19 or h<22 or size<607 or w>210 or h>178 or y<29:continue
   if y>430 and size>2800:continue
   if n>=1189 and y>379 and x<1340:continue
   features.append([int(t) for t in (n,x,y,w,h,size)])
 (R/'transients.json').write_text(json.dumps(features))
 print(len(features))
if __name__=='__main__':run()
