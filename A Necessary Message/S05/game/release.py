"""Release camera. Match the engraved diagonal crack pattern solely to
solve the scale and pivot. The animated assets are isolated silhouettes.
"""
from exposure import *
import csv
BATTLE=MATS/'collision'
BATTLE.mkdir(parents=True,exist_ok=True)
TEMP=CAM/'release.csv'
BODY_SAMPLE=2099
BODY_CENTER=P([950.,238.])
BODY_HINT={2077:1.12,2099:1.,2101:.99,2103:.733,2105:.526,2107:.43,2110:.36,
           2113:.33,2116:.30,2123:.284,2145:.261}
CROWN_HINT={2114:1.52,2115:1.29,2117:1.11,2122:1.,2130:.93,2145:.88}
def find_shape(ref,f,centre,scale,search=51,elastic=.16):
    anchor=ref
    h,w=anchor.shape
    best=[-.25]
    u,v=centre
    radius=search
    for step in (elastic,.023,.006):
        wh=round(2*radius+scale*w*(1.+step)),round(2*radius+scale*h*(1.+step))
        crop=c.getRectSubPix(f,wh,(float(u),float(v)))
        for size in np.linspace(max(.04,scale*(1.-step)),scale*(1.+step),15):
            dims=round(w*size),round(h*size)
            sample=c.resize(anchor,dims,interpolation=c.INTER_AREA if size<1. else c.INTER_LINEAR)
            score=c.matchTemplate(crop,sample,c.TM_CCOEFF_NORMED)
            _,s,_,(x,y)=c.minMaxLoc(score)
            if s>best[0]:
                uv=P([u+x+(dims[0]-wh[0])*.5,v+y+(dims[1]-wh[1])*.5])
                best=[s,uv,float(size)]
        s,(u,v),scale=best
        radius=7.
    return best
def camera_measure():
    a=frames([2099,2122])
    l,h=762,1138
    t,b=117,359
    anchor=a[2099][132+t:132+b,l:h,1]
    crown=a[2122][132+59:132+219,374:512,1]
    obs0=[]
    obs1=[]
    for n,img in grab(range(2077,2146),crop=False):
        field=img[132:948,:,1]
        hint=nmap(n,BODY_HINT)
        center=[950.,409.-171.*hint]
        score,(x,y),scale=find_shape(anchor,field,center,hint,43,.14)
        obs0.append([n,x,y,scale,score])
        if n>=2114:
            hint=nmap(n,CROWN_HINT)
            center=[960.-517.*hint,408.-269.*hint]
            score,(x,y),scale=find_shape(crown,field,center,hint,65,.145)
            obs1.append([n,x,y,scale,score])
        print(n,[round(float(x),3) for x in obs0[-1][1:]],flush=True)
    for name,data in [(TEMP,obs0),(CAM/'crown.csv',obs1)]:
        np.savetxt(name,np.asarray(data),delimiter=',',fmt='%.6f')
@lru_cache(2)
def data(name):
    return {int(r[0]):r[1:] for r in np.loadtxt(name,delimiter=',')}
# The exit flare and foreground flanks displace the feature matcher.
# Keys on the stable crown edge and the arc of isolated stones take over.
BRIDGE={
    2108:(946.7,298.,.498),2109:(946.1,297.8,.494),
    2110:(945.9,297.6,.488),2111:(945.9,298.,.485),
    2112:(946.,300.,.472),2113:(946.,306.9,.436),
    2141:(948.,318.,.271),2142:(948.,311.,.269),
    2143:(948.,302.,.267),2144:(948.,290.,.265),2145:(948.,277.,.264)}
def crown_pose(n):
    manual={2112:(-382.,-235.,2.67),2113:(-42.,-80.,2.03),
       2114:(152.,3.,1.60),2115:(299.,72.,1.285),
       2125:(453.5,143.,.972),2140:(500.,134.,.88),
       2141:(503.,125.,.875),2142:(506.,113.,.87),
       2143:(508.5,98.,.864),2144:(511.,80.,.859),2145:(513.,58.,.854)}
    x,y,k=manual[n] if n in manual else data(CAM/'crown.csv')[n][:3]
    return P([x,y]),float(k)
def body_pose(n):
    x,y,k,score=data(TEMP)[surface_at(n)]
    if n in BRIDGE:x,y,k=BRIDGE[n]
    return P([x,y]),float(k)
def project_body(n,p):
    xy,s=body_pose(n)
    return (P(p)-BODY_CENTER)*s+xy
def back_project(n,points):
    xy,s=body_pose(n)
    return (P(points)-xy)/s+BODY_CENTER
if __name__=='__main__':camera_measure()
