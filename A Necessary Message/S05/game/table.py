"""Rig the diagonal dolly with a hand-pinned 2.5D board, optical blur,
and individually adjustable piece tracks. Coordinates in the gate plane.
"""
from table_track import *
from itertools import groupby
STATIC=BASE/'table_controls.json'
MANUAL={0:{2017:(-17.,4.),2018:(-8.,2.)},
 1:{2017:(-30.,6.),2018:(-19.,4.),2019:(-11.,2.)},
 2:{2016:(-28.,5.),2017:(-16.,4.),2018:(-11.,2.)},
 6:{2016:(-43.,10.),2017:(-28.,6.),2018:(-20.,3.),2020:(-14.,2.)},
 8:{2016:(-45.,10.),2020:(-17.,4.)},
 10:{2035:(-9.,1.)},14:{2016:(47.,-16.),2017:(36.,-16.)},
 16:{2016:(48.,-13.),2017:(42.,-11.),2018:(37.,-10.)},
 23:{2016:(51.,-14.),2017:(44.,-12.),2018:(39.,-11.)}}
def settings():
    if not STATIC.exists():
        params=dict(offset=[0.,0.],focus=1.,contact=.71,depth=1.,
                    adjustments={obj['label']:[0.,0.,1.,0.] for obj in objects().values()})
        STATIC.write_text(json.dumps(params,indent=1))
    return json.loads(STATIC.read_text())
def path(keys,n):
    times=sorted(keys)
    a,b,t=window(times,surface_at(n))
    return P(keys[a])*(1.-t)+P(keys[b])*t
def rolling(n):
    return nmap(n,{2016:0.,2017:5.25,2018:3.21,2019:2.45,2020:1.86,2022:1.2,
        2024:.93,2026:.70,2028:.46,2033:.23,2037:0.})
def blur_sweep(img,delta):
    if delta<.3:return img
    size=min(39,2*int(2.65*delta)+3)
    x,y=coords(size,size)
    x-=size//2
    y-=size//2
    w=np.exp(-.5*(((x-.34*y)/delta)**2+((.34*x+y)/max(.57,.24*delta))**2))
    w/=w.sum()
    a=img.shape[-1]==4
    result=c.filter2D(premul(img) if a else img,-1,w)
    return straight(result) if a else result
def characters(cam,controls):
    records=objects()
    track={int(i):{int(n):v for n,v in row.items()} for i,row in json.loads(FIXES.read_text()).items()}
    for i,items in MANUAL.items():track[i].update(items)
    for i,obj in records.items():
        label=obj['label']
        shape=read(HOME/(label+'.png'))
        dx,dy,custom_scale,spin=controls['adjustments'][label]
        tiles=[]
        for n in range(2016,2077):
            k=surface_at(n)
            middle,scale,angle=placement(obj,k)
            shift=path(track[i],k)
            center=middle+controls['depth']*shift+P([dx,dy])+P(controls['offset'])
            angle+=spin
            scale*=custom_scale
            M=affine(angle,scale)
            blurkey=0 if k>=2031 else round(rolling(k)*controls['focus'],1)
            tiles.append((n,center,M,scale,angle,blurkey))
        def key(row,point,alpha=1.):
            n,c0,M,s,r,focus=row
            x,y=c0+M@P(point)
            return [n,x,y+132,s,alpha,r]
        if all(t[1][0]<-129. or t[1][0]>2049. or t[1][1]<-148. or t[1][1]>964. for t in tiles):
            continue
        # The separated shadow can be recoloured or keyed independently.
        foot=(HOME/(label+'_foot.png')).relative_to(ROOT).as_posix()
        keys=[key(t,obj['shadow'],controls['contact']) for t in tiles]
        cam.track('seat_'+label,foot,19.,keys)
        depth={14:48.,15:34.,23:42.}.get(i,22.+min(8.,max(.01,obj['world'][1]/114.)))
        for f,group in groupby(tiles,key=lambda row:row[-1]):
            part=list(group)
            if all(t[1][0]<-155. or t[1][0]>2075. or t[1][1]<-148. or t[1][1]>964. for t in part):
                continue
            name='player_'+label+'_'+str(part[0][0])
            keys=[key(t,obj['sprite']) for t in part]
            if f>.29:cam.put(name,depth,blur_sweep(shape,f),keys,trim=False)
            else:cam.track(name,(HOME/(label+'.png')).relative_to(ROOT).as_posix(),depth,keys)
def remove_streaks(plate):
    x,y=coords(HH,WW)
    x+=XMIN
    y+=YMIN
    fringe=smooth((-x-421.)/107.)*smooth((y-369.)/64.)*smooth((661.-y)/76.)
    # The first view also catches the rear row outside the main footprint.
    # Suppress the extra edge of its shadow left by the rapidly skewing pan.
    extra=smooth((100.-np.abs(x+435.))/27.)*smooth((90.-np.abs(y-906.))/27.)
    far=smooth((y-927.)/68.)
    bright=smooth((x-10.)/86.)*smooth((320.-np.abs(x-405.))/104.)*smooth((-y+11.)/86.)
    mix=np.maximum(fringe*.88,np.maximum(extra,far))
    tile=c.resize(plate,(WW//6,HH//6),interpolation=c.INTER_AREA)
    wash=c.resize(blur(tile,4.9),(WW,HH),interpolation=c.INTER_LINEAR)
    source=plate.astype(np.float32)
    source+=(np.minimum(wash,22.)-source)*mix[:,:,None]
    source+=(wash-source)*(.91*bright[:,:,None])
    rough=smooth((277.-y)/149.)*smooth((-x+96.)/259.)
    source+=(wash-source)*(.68*rough[:,:,None])
    return u8(source)
def boards(cam,controls):
    plate=remove_streaks(read(ATLAS))
    shift=P(controls['offset'])
    x,y=coords()
    upper=np.exp(-(((x-1540.)/670.)**2+((y-103.)/183.)**2))
    lower=smooth((y-595.)/259.)*.16
    top_left=np.exp(-(((x-136.)/394.)**2+((y-125.)/109.)**2))
    for n in range(2016,2077):
        if n in HOLDS:continue
        uv=paint(1920,816,lambda pts: atlas_xy(global_points(n,pts-shift)),cells=8)
        board=c.remap(plate,uv,None,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
        frame=board.astype('float32')
        back=nmap(n,{2016:28.,2019:25.,2024:12.,2037:3.,2057:3.,2068:6.,2075:17.})
        early=nmap(n,{2016:8.,2018:15.,2024:11.,2033:6.,2048:0.,2075:0.})
        frame*=1.-lower[:,:,None]
        frame+=(upper*back+top_left*early)[:,:,None]*P([1.16,1.,.92])
        board=blur_sweep(u8(frame),rolling(n)*controls['focus'])
        cam.unique('marble_plane',8,n,board,0,132,kind='jpg')
        if n%9==0:print('board',n,flush=True)
def main():
    controls=settings()
    cam=Board()
    characters(cam,controls)
    boards(cam,controls)
    cam.marked('table')
if __name__=='__main__':main()
