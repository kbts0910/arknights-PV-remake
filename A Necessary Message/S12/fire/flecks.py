"""Survey moving high-contrast flecks for the sparks rig. Retain only
the position and ellipse dimensions. Exclude all stencils with sustained
line-like structure as well as long or rectangular title strokes.
"""
from boards import *
def features(n,f):
    b,g,r=c.split(f)
    low=c.min(c.min(b,g),r)
    high=c.max(c.max(b,g),r)
    bright=(low>185)&(c.subtract(high,low)<56)
    bright[:,:220]=bright[:,1700:]=False
    count,lab,stats,centers=c.connectedComponentsWithStats(np.uint8(bright))
    rows=[]
    for i,(x,y,w,h,a) in enumerate(stats):
        if i==0 or a<85 or a>7100 or min(w,h)<6 or max(w,h)>133:continue
        if max(w/h,h/w)>3.8 or a<.49*w*h or a>.957*w*h:continue
        x0,y0=int(x),int(y)
        region=np.s_[y:y+h,x:x+w]
        roi=lab[region]==i
        pts=c.findNonZero(np.uint8(roi))
        (u,v),(W,H),r=c.fitEllipse(pts)
        score=float(a)/max(.01,float(W*H))
        if score<.55 or score>.9:continue
        halo=bright[max(0,y-10):y+h+10,max(0,x-10):x+w+10]
        if halo.sum()-a>max(9.,a*.12):continue
        rows.append([n,u+x0,v+y0,W,H,r,int(a),*np.rint(f[region][roi].mean(0))])
    return rows
def run():
    data=[]
    for n,im in grab(range(4127,4328),crop=False):
        if n in HOLDS:continue
        d=features(n,im)
        if d:print(n,len(d),[np.round(k[1:5]).astype(int).tolist()for k in d[:7]],flush=True)
        data+=d
    np.savetxt(TRACK/'flecks.csv',D(data),delimiter=',',fmt='%.4f',header='n,x,y,w,h,angle,area,b,g,r')
if __name__=='__main__':run()
