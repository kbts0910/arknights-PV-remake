"""Measure luminance response and orientation around the woven folds."""
from board import *
def study():
    scene=Scene(['S03/flag/layers.json'])
    rows=[]
    periods=[]
    flips=[]
    for n,source in grab(range(1222,1327),crop=False):
        f=source[132:948]
        test=scene.render(n)
        x0,sl,knot,notch,rise,ridge=hermite(PINS,n)[:6]
        base=round(float(ridge))
        pilot=[('sky',(10,4,403,295)),('type',(735,389,322,111)),('crest',(1240,max(0,base-48),296,185)),
               ('snow',(1648,495,269,319)),('giant',(0,0,388,253)),('tfoot',(133,662,374,152)),
               ('here',(837,374,229,105)),('spark',(15,446,316,323)),('hemi',(818,base+63,140,145)),
               ('heml',(871,base+69,82,82)),('seaml',(791,base+9,83,83)),('right',(1490,0,423,316))]
        for label,(u,v,w,h) in pilot:
            row=[n,label]
            for i,img in enumerate([f,test]):
                a=img[v:v+h,u:u+w].astype(np.float32)
                y=a[:,:,1]
                hi=y-blur(y,.96)
                med=y-blur(y,3.0)
                avg=float(y.mean())
                row.extend([avg,float(y.std()),float(hi.std()),float(med.std()),float(a[:,:,2].mean()),float(a[:,:,0].mean()),float((y>181.).mean())])
                if label in ('hemi','heml','seaml') and (n<=1264 or n>=1289):
                    hann=np.outer(np.hanning(h),np.hanning(w))
                    F=np.abs(np.fft.rfft2(med*hann))
                    xp,yp=np.meshgrid(np.fft.rfftfreq(w),np.fft.fftfreq(h))
                    F[np.hypot(xp,yp)<.11]=0
                    for z in range(2):
                        yt,xt=np.unravel_index(F.argmax(),F.shape)
                        fx,fy=xp[yt,xt],yp[yt,xt]
                        periods.append([n,label,i,z,fx*6.2831853,fy*6.2831853,F[yt,xt]*8./(w*h)])
                        F[np.hypot(xp-fx,yp-fy)<.061]=0
            rows.append(row)
        ys=np.r_[11:199,262:330].astype(np.float32)
        d=np.arange(-34.,35.).astype(np.float32)
        y,x=np.meshgrid(ys,d,indexing='ij')
        x=x+x0+sl*y*.001
        m=np.stack([c.remap(img[:,:,1],x,y,c.INTER_LINEAR) for img in [f,test]])
        profiles=m.mean(1)
        rough=m.std(1)
        for sample,mu,sd in zip(d,profiles.T,rough.T):
            flips.append([n,sample,*mu,*sd])
    import csv
    for name,group in [('levels',rows),('fft',periods),('shaft',flips)]:
        with (BASE/'study'/(name+'.csv')).open('w',newline='') as dst:
            csv.writer(dst).writerows(group)
if __name__=='__main__':study()
