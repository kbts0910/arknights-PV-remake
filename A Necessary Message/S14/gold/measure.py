"""Survey correction for the long vertical pan.

Track patches outside the changing lettering. Each source exposure
links to several other drawings, including longer jumps to discourage
integration drift.
"""
from painter import *
import csv
STEP=4.32
def tick(n):return surface_at(n)-START-sum(k<=surface_at(n) for k in HOLDS)
def raw(n):return STEP*tick(n)
def screen_crop(f):return f[262:818]
def available(y,x):
    return (y+34<=197 or y-34>=357 or x<276 or x>1644)
def sharpen(f):
    luminance=grey(screen_crop(f))
    fine=blur(luminance,1.1)
    return c.addWeighted(fine,2.,blur(luminance,5.8),-2.,128.)
def adjust(z,i,j,horizontal):
    k=i if horizontal else j
    q=z[j] if horizontal else z[:,i]
    if not 0<k<len(q)-1:return float(k)
    d=q[k-1]+q[k+1]-2.*q[k]
    return float(k+.5*(q[k-1]-q[k+1])/d) if d<-.00001 else float(k)
def measure(n,d1,m,d2):
    jump=round(raw(m)-raw(n))
    side=13
    answers=[]
    for y in range(47,510,44):
        if not (49<=y+jump<=507):continue
        for x in range(84,1850,141):
            if not (available(y,x) and available(y+jump,x)):continue
            q=d1[y-31:y+31,x-37:x+37]
            s=float(c.meanStdDev(q)[1][0,0])
            if s<3.6:continue
            sample=d2[y+jump-31-side:y+jump+31+side,x-37-side:x+37+side]
            cands=c.matchTemplate(sample,q,c.TM_CCOEFF_NORMED)
            _,energy,_,(i,j)=c.minMaxLoc(cands)
            if energy<.36 or not 0<i<2*side or not 0<j<2*side:continue
            u=adjust(cands,i,j,True)-side
            v=adjust(cands,i,j,False)-side+jump-(raw(m)-raw(n))
            answers.append([n,m,x,y,u,v,energy,s])
    return answers
def run():
    data=[]
    past={}
    for i,(m,img) in enumerate(whole(distinct())):
        p=sharpen(img)
        if i%3==0 or m==END:
            for j in (5,23,47,67,83,96):
                if i<j:continue
                n,q=past[i-j]
                data.extend(measure(n,q,m,p))
            if i%15==0:print(m,len(data),flush=True)
        if i>=96:past.pop(i-96,None)
        # Only future exposure targets on a three-drawing spacing
        # are checked. Keep small compressed high-contrast maps.
        past[i]=(m,p)
    np.savetxt(TRACK/'links.csv',np.float64(data),fmt='%.6f',delimiter=',',
      header='frame_a,frame_b,u,v,x_correction,y_correction,confidence,energy',comments='')
def overview():
    samples=np.loadtxt(TRACK/'links.csv',delimiter=',',skiprows=1)
    a,b,x,y,u,v,q,e=samples.T
    d=np.asarray([tick(k) for k in b])-np.asarray([tick(k) for k in a])
    for j in (5,23,47,67,83,96):
        for lower,upper in ((0,1920),(0,450),(450,820),(820,1170),(1170,1500),(1500,1920)):
            region=samples[(d==j)&(q>.715)&(x>=lower)&(x<upper)]
            if len(region)<9:continue
            mid=np.median(region[:,4:6],0)
            delta=np.median(np.abs(region[:,4:6]-mid),0)
            print(j,lower,upper,len(region),np.r_[mid,delta].round(3),round(float(STEP+mid[1]/j),4))
if __name__=='__main__':
    run()
    overview()
