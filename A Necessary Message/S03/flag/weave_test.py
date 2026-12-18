"""Small local evaluation of registration near the changing emblem."""
from surface import *
from weave import match_warp
def study(front):
    params=wind()
    plates=[]
    test=[]
    samples=[1238,1242,1246,1250,1254,1258,1262,1266,1270,1274,1278,1281,1283,1286,1290,1293,1295,1298,1302,1305,1308,1310,1314]
    for n,f in grab(samples,crop=False):
        # For held exposures compare against the pose on the preceding frame.
        a,b,u=pair(STUDIES,surface_at(n))
        if not u:continue
        target=Pose(surface_at(n),params)
        under=f[132:948,CUT:]
        def draw_swatch(stamp):
            dx,dy=target.maps(Pose(stamp),front)
            return c.remap(swatch(stamp,front),dx,dy,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
        one=draw_swatch(a)
        two=draw_swatch(b)
        raw=c.addWeighted(one,1.-u,two,u,0.)
        moved=match_warp(one,two,u)
        crop=np.s_[max(0,round(target.crest[1])-160):max(0,round(target.crest[1])-160)+365,742:1272]
        if front:
            r=max(0,round(target.ridge)-70)
            crop=np.s_[r:r+365,274:804]
        ref=under[crop]
        def estimate(im):
            patch=im[crop]
            return u8(patch[:,:,:3]+np.float32([12.,10.,10.])*(1.-patch[:,:,3:]/255.))
        old,new=estimate(raw),estimate(moved)
        mae0=c.absdiff(old,ref).mean()
        mae1=c.absdiff(new,ref).mean()
        metric=[n,float(mae0),float(mae1),float(mae0-mae1)]
        test.append(metric)
        if n in (1242,1258,1274,1283,1290,1298,1308,1314):
            row=np.hstack([ref,old,new])
            c.putText(row,str(n),(14,333),c.FONT_HERSHEY_SIMPLEX,1.,(210,211,216),2,c.LINE_AA)
            plates.append(c.resize(row,None,fx=.81,fy=.81,interpolation=c.INTER_AREA))
        print(n,round(float(mae0),2),round(float(mae1),2),flush=True)
    label='hem' if front else 'crest'
    save(BASE/'study'/(label+'0.jpg'),np.vstack(plates[:4]))
    save(BASE/'study'/(label+'1.jpg'),np.vstack(plates[4:]))
    np.savetxt(BASE/'study'/(label+'.csv'),np.asarray(test),delimiter=',',fmt='%.4f')
    print(np.mean(test,axis=0))
if __name__=='__main__':
    study(False)
    study(True)
