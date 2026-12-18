from camera import *
landmarks=[
 ('tip',1055,76,34,44),('shaft',998,412,18,53),('post',963,407,23,47),
 ('cross',842,473,39,43),('arm',798,516,35,37),('grave',892,677,47,47),('peak',792,612,47,47),
 ('stone_L',623,677,41,39),('stone_A',1053,714,57,43),('stone_B',1164,674,54,48),
 ('stone_C',1395,696,54,43),('stone_D',1568,658,53,47),('stone_E',1759,731,43,36),
 ('sword',1871,608,41,45),('wood',1276,591,29,29),('distant',1431,537,32,47),
 ('stick_A',1326,421,27,49),('stick_B',1656,438,32,52),('stick_C',1656,624,26,53),('slab',1443,688,24,30),
 ('crest',564,595,52,41),('front',230,626,70,46),('ink',433,354,53,77),('seal',180,345,69,21)]
def feat(im):
 v=im[:,:,1].astype('float32')
 q=c.GaussianBlur(v,(3,3),.64)
 b=c.GaussianBlur(v,(15,15),3.7)
 return np.clip(q-b,-13.,13.)
def match(ref,b,n,x,y,u,v):
 a=ref[y-v:y+v,x-u:x+u]
 t=n-F0
 k=1+t*.00099
 tx=x+(x-1050)*.00145*t
 ty=y+t*(y*.00095-1.09)
 if (x,y) in [(433,354),(180,345)]:tx=x;ty=y-(n-F0);k=1.
 im=c.resize(a,None,fx=k,fy=k,interpolation=c.INTER_LINEAR)
 h,w=im.shape
 x0=max(0,int(tx-w*.5)-66);y0=max(0,int(ty-h*.5)-30)
 area=b[y0:int(ty+h*.5+30),x0:int(tx+w*.5+66)]
 if area.shape[0]<h or area.shape[1]<w:return [0,0,0]
 corr=c.matchTemplate(area,im,c.TM_CCOEFF_NORMED)
 _,score,_,(i,j)=c.minMaxLoc(corr)
 def sub(a,b,c):return np.clip((c-a)/max(.0003,2*(2*b-a-c)),-.5,.5)
 dx=sub(*corr[j,i-1:i+2]) if 0<i<corr.shape[1]-1 else 0
 dy=sub(*corr[j-1:j+2,i]) if 0<j<corr.shape[0]-1 else 0
 return [x0+i+dx+w*.5-x,y0+j+dy+h*.5-y,score]
def run():
 ref=feat(next(source([F0]))[1])
 table=[]
 for n,f in source(range(1115,1222)):
  b=feat(f)
  row=[n]
  for _,x,y,u,v in landmarks:row+=match(ref,b,n,x,y,u,v)
  table.append(row)
 np.savetxt(R/'anchors.csv',table,fmt='%.3f',delimiter=',')
if __name__=='__main__':run()
