"""Measure camera advance, local parallax and aperture illumination."""
from painter import *
import csv
WINDOWS=[(0,1920),(0,368),(369,718),(719,1101),(1101,1463),(1464,1920)]
def permit(f):
    m=np.zeros(f.shape,np.uint8)
    m[22:-22,:]=255
    m[186:373]=0
    m[(f>235)|(f<8)]=0
    return m
def follow(a,b):
    result=[]
    for l,r in WINDOWS:
        w=a[:,l:r]
        t=b[:,l:r]
        x=c.goodFeaturesToTrack(w,460,.0009,11,mask=permit(w),blockSize=7)
        p=np.zeros(6,np.float64)
        if x is not None and len(x)>4:
            y,ok,e=c.calcOpticalFlowPyrLK(w,t,x,None,winSize=(29,29),maxLevel=3)
            use=(ok.ravel()>0)&(e.ravel()<24.)
            dx=(y-x).reshape(-1,2)[use]
            if len(dx):
                v=np.median(dx,0)
                d=np.median(np.abs(dx-v),0)
                p=np.r_[v,d,len(x),len(dx)]
        result.extend(p.tolist())
    return result
def run():
    previous=None
    data=[]
    horizons=[]
    baffle=[]
    for n,f in whole(range(START-1,END+2)):
        scene=crop(f)
        a=grey(scene)
        prof=f.mean(1)
        horizons.append(prof)
        brt=a.mean()
        small=down(a)
        top=f[:256].mean((0,1))
        bottom=f[816:].mean((0,1))
        dark=f[2:75].mean((0,1))
        if previous is None:row=[0.]*(len(WINDOWS)*6+1)
        else:
            row=[float(c.absdiff(small,old).mean()),*follow(previous,a)]
        data.append([n,brt,*row,*top,*bottom,*dark])
        if row[0]<1.4 or n%5==0:
            print(n,round(brt,2),'delta',round(row[0],3),'advance',np.float64(row[1:]).reshape(-1,6)[:,:2].reshape(-1).round(2),'bars',np.r_[top,bottom].round(2),flush=True)
        old=small
        previous=a
        baffle.append(np.vstack((c.resize(f[:256],(120,64),interpolation=c.INTER_AREA),
                          c.resize(f[816:],(120,66),interpolation=c.INTER_AREA))))
    fields='frame,luma,delta,'+','.join(f'{a}_{b}_{key}' for a,b in WINDOWS for key in ['x','y','mad_x','mad_y','seeds','accepted'])+',top_b,top_g,top_r,btm_b,btm_g,btm_r,base_b,base_g,base_r'
    np.savetxt(TRACK/'survey.csv',np.float64(data),delimiter=',',header=fields,comments='',fmt='%.6f')
    np.savez_compressed(TRACK/'horizons.npz',trace=np.float32(horizons),dark=np.asarray(baffle))
if __name__=='__main__':run()
