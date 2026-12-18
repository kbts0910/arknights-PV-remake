"""Pressure-painted snow. Bright trajectories use measured centroids and
second moments only. Smaller drifting flakes follow the same depth-dependent
wind field in the camera coordinates of the scene.
"""
from stage import *
def flakes(frame,n):
 im=frame[:612,:,1]
 smooth=c.GaussianBlur(im,(3,3),.62)
 bg=c.morphologyEx(smooth,c.MORPH_OPEN,np.ones((14,14),np.uint8),anchor=(7,7))
 delta=c.subtract(smooth,bg)
 cand=((delta>7)&(smooth>52)).astype('uint8')
 # Exclude the type, the pole reflection and the fine silver fence.
 if n<=1188:
  cand[114:,0:783]=0
 else:
  cand[:124,0:802]=0
  cand[387:,:1390]=0
 cand[:142,1590:]=0
 cand[323:422]=0
 cand[318:,728:905]=0
 cand[290:,912:1114]=0
 cand[:315,956:1084]=0
 cand[:117,:660]&=(smooth[:117,:660]>65)
 cand[325:]&=(smooth[325:]>72)
 cand[420:,1535:]=0
 cand[460:,1430:]=0
 cand[560:,:]=0
 count,lab,stats,centroids=c.connectedComponentsWithStats(cand)
 output=[]
 for j in range(1,count):
  x,y,w,h,area=stats[j]
  if area<4 or h<2 or w>29 or h>48 or w>h*1.8:continue
  v,u=np.where(lab[y:y+h,x:x+w]==j)
  values=delta[y+v,x+u].astype('float32')
  peak=float(np.percentile(values,97))
  if peak<11.5 or peak>138:continue
  u=u+x;v=v+y
  weight=values/np.sum(values)
  mx=np.dot(weight,u);my=np.dot(weight,v)
  a=u-mx;b=v-my
  sigma=np.array([[np.dot(a*a,weight),np.dot(a*b,weight)],[np.dot(a*b,weight),np.dot(b*b,weight)]])
  sq,axes=np.linalg.eigh(sigma)
  thickness,length=np.sqrt(np.maximum(.18,sq))
  if thickness>7 or length>15 or (length>3. and abs(axes[1,1])<.57):continue
  if length>2. and thickness<.48:continue
  if length>4. and thickness/length>.87:continue
  if my>325 and length<1.65:continue
  tilt=np.degrees(np.arctan2(axes[0,1],axes[1,1]))
  tilt=(tilt+90)%180-90
  output.append((mx,my,thickness,length,tilt,peak))
 return output

def read_snow():
 table={}
 for n,a in source(range(1123,1218)):
  if n in HOLDS:continue
  q=flakes(a,n)
  table[n]=np.array(q).tolist()
  if n%12==0 or n==1123:
   v=np.array(q)
   print(n,len(q),'long',np.sum(v[:,3]>3),'median',np.median(v[:,2:],axis=0).round(2),flush=True)
 (R/'snow_centres.json').write_text(json.dumps(table))
 return table

if __name__=='__main__':read_snow()
