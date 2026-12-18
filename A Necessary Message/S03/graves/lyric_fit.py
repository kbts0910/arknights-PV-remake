from camera import *
boxes={
 'Verse':(108,267,255,309),
 'Hope':(103,317,309,416),
 'Is':(377,317,458,413),
 'Falling':(465,298,759,383),
 'Like':(109,507,271,604),
 'Dust':(333,502,747,610)}
def register(im,ref,name):
 x,y,r,b=boxes[name]
 dx,dy={'Hope':(126,90),'Falling':(17,145),'Dust':(16,83),'Like':(93,86)}.get(name,(12,86))
 lo=max(0,x-8)
 xx=min(810,r+dx)
 top=max(0,y-dy)
 bot=b+93
 a=im[top:bot,lo:xx]
 t=ref[y:b,x:r]
 z=c.matchTemplate(a,t,c.TM_CCOEFF_NORMED)
 _,score,_,(i,j)=c.minMaxLoc(z)
 def frac(t1,t2,t3):return np.clip((t3-t1)/max(.0003,2*(2*t2-t1-t3)),-.5,.5)
 fx=frac(*z[j,i-1:i+2]) if 0<i<z.shape[1]-1 else 0
 fy=frac(*z[j-1:j+2,i]) if 0<j<z.shape[0]-1 else 0
 patch=a[j:j+t.shape[0],i:i+t.shape[1]]
 val=np.percentile(patch[t>120],86)
 return [lo+i-x+fx,top+j-y+fy,score,val]
def bright(im):
 return np.maximum(im[:,:810,1].astype('float32')-66.,0.)
def run():
 ref=bright(next(source([1186]))[1])
 rows=[]
 for n,im in source(range(1112,1189)):
  a=bright(im)
  row=[n]
  for name in boxes:row+=register(a,ref,name)
  rows.append(row)
 arr=np.array(rows)
 np.savetxt(R/'text.csv',arr,fmt='%.4f',delimiter=',')
if __name__=='__main__':run()
