"""Two-dimensional drawing surfaces along curved object axes.
The control rail is measured in a 960 by 408 layout, half of the render
field. A local frame follows each crown, collar and foot separately.
"""
from orbit_layout import *
from dataclasses import dataclass
from math import hypot
from table import blur_sweep
from Studio.layers import over
def keyed(table,n):
    a,b,t=window(sorted(table),surface_at(n))
    return P(table[a])*(1.-t)+P(table[b])*t
def timed_keys(table):
    return {int(k):v for k,v in table.items()}
def rail(pose):
    # Along-rail distance and the lateral bend at the collar are independent.
    pin=P(pose).reshape((-1,2))*2.
    foot,mid,top=pin[:3]
    d=top-foot
    length=max(1.,hypot(*d))
    t=d/length
    normal=P([-t[1],t[0]])
    bend=(mid-.5*(foot+top))@normal
    return foot,d,length,t,normal,bend
def project(p,donor,visitor):
    a,da,la,ta,na,ba=rail(donor)
    b,db,lb,tb,nb,bb=rail(visitor)
    link=p-b
    t=(link[...,0]*tb[0]+link[...,1]*tb[1])/lb
    u=4.*unit(t)*(1.-unit(t))
    dist=link[...,0]*nb[0]+link[...,1]*nb[1]-bb*u
    # Only a small fraction of the apparent axial shortening is a real
    # change of focal length. Preserve the width of the carved material.
    delta=dist*min(1.065,max(.943,1.+.18*(la/lb-1.)))+ba*u
    return a+t[...,None]*da+delta[...,None]*na
def proxy(image,x,y,w,h):
    return camera(image,mat(-x,-y),(w,h),border=c.BORDER_REPLICATE)
def sample_ids(pieces):
    return sorted({n for piece in pieces for n in piece.cuts})
def load_sources(ids):
    views={}
    for n,f in grab(ids,crop=False):
        hold=read(GUIDES/f'reserve_{n}.png').astype(np.float32)/255.
        hold=spread(hold,1)
        views[n]=(f[132:948].copy(),hold)
    return views
@dataclass
class Patch:
    corner:np.ndarray
    colour:np.ndarray
    matte:np.ndarray
    known:np.ndarray
    pose:list
    n:int
    def size(self):return self.matte.shape[::-1]
    def warp(self,field):
        return c.remap(self.colour,field,None,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
class Carving:
    def __init__(self,label,z,poses,cuts,first,last,feather=1.55,focus=None):
        self.name=label
        self.z=z
        self.first=first
        self.last=last
        self.poses=poses
        self.cuts=cuts
        self.feather=feather
        self.focus=focus or {first:0.,last:0.}
        self.materials={}
    def stamp(self,n,views):
        pic,hold=views[n]
        outline=P(self.cuts[n])*2.
        corner=np.int32(np.floor(outline.min(0)))-13
        end=np.int32(np.ceil(outline.max(0)))+14
        w,h=end-corner
        matte=blur(poly((h,w),outline-corner),self.feather)
        colour=proxy(pic,*corner,w,h)
        letter=proxy(hold,*corner,w,h)
        clear=(1.-letter)*unit(matte*3.7)
        return Patch(corner,colour,matte,clear,keyed(self.poses,n),n)
    def restore(self,raw,target):
        donors=sorted(raw.values(),key=lambda r:abs(r.n-target.n))
        w,h=target.size()
        x,y=target.corner
        estimate=target.colour.copy()
        known=target.known.copy()
        for item in donors:
            if item.n==target.n:continue
            if abs(item.n-target.n)>28:continue
            field=paint(w,h,lambda p:P(project(p,item.pose,target.pose)-item.corner),x,y,cells=9.)
            score=c.remap(item.known,field,None,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
            score*=np.clip(1.-abs(item.n-target.n)/46.,.37,1.)
            keep=score>known
            if not np.any(keep):continue
            estimate[keep]=item.warp(field)[keep]
            known[keep]=score[keep]
        fill=wash_through(estimate,unit(known*2.),4.8)
        # Small mineral pitting remains on a reconstructed opening even
        # when it was obscured by a letter in every donor view.
        rare=unit((.46-known)/.41)*target.matte
        grain=field_noise(target.n,(h,w))
        fill+=rare[:,:,None]*grain[:,:,None]
        correct=blur(unit((1.-target.known)*target.matte),1.15)
        out=target.colour.astype('float32')
        out+=(fill-out)*unit(correct*1.33)[:,:,None]
        return Patch(target.corner,u8(out),target.matte,known,target.pose,target.n)
    def lift(self,views):
        raw={n:self.stamp(n,views) for n in self.cuts}
        for n,stamp in raw.items():
            current=self.restore(raw,stamp)
            self.materials[n]=current
            save(ORB/(self.name+'_material_'+str(n)+'.png'),encode(current.colour,current.matte))
        print(self.name,len(raw),'poses',flush=True)
    def exposure(self,n):
        if n==1899:n=1898
        pose=keyed(self.poses,n)
        a,b,t=window(sorted(self.materials),surface_at(n))
        if a==b and n==a:
            item=self.materials[a]
            return encode(item.colour,item.matte),item.corner
        if n==1963 and b==1964:t=.99
        rows=[self.materials[i] for i in (a,b)]
        if t<=0. and n==a:
            item=rows[0]
            return encode(item.colour,item.matte),item.corner
        # Transform the entire boundary to find a tight rendering tile.
        extent=[]
        for obj in rows:
            coords0=2.*P(self.cuts[obj.n])
            extent.append(project(coords0,pose,obj.pose))
        extent=np.vstack(extent)
        x,y=np.int32(np.floor(extent.min(0)))-16
        x2,y2=np.int32(np.ceil(extent.max(0)))+17
        w,h=x2-x,y2-y
        tracks=[]
        for obj in rows:
            guide=paint(w,h,lambda p:P(project(p,obj.pose,pose)-obj.corner),x,y,cells=8.)
            colour=obj.warp(guide).astype(np.float32)
            matte=c.remap(obj.matte,guide,None,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
            tracks.append((colour,matte))
        (c0,m0),(c1,m1)=tracks
        mix=smooth(t)
        # Blend within the actual silhouette only. Keep the material
        # of the nearest unobscured face at a rolling contour.
        weight=((mix*m1)/np.maximum(.0001,mix*m1+(1.-mix)*m0))[:,:,None]
        colour=c0+(c1-c0)*weight
        mask=m0+(m1-m0)*mix
        mask=unit((mask-.14)/.72)
        return encode(colour,blur(mask,.48)),P([x,y])
    def draw(self,cam):
        for n in range(self.first,self.last+1):
            if n in HOLDS:continue
            stamp,top=self.exposure(n)
            focus=nmap(n,self.focus)
            if focus>.26:stamp=shade_fade(stamp,focus)
            cam.unique(self.name,self.z,n,stamp,top[0],132.+top[1])
def field_noise(seed,shape):
    return field(seed,shape,1)*1.04+field(seed+31,shape,7,3)*1.24
def dump_rails(path,pieces):
    content={p.name:{'rail':p.poses,'focus':p.focus,'depth':p.z} for p in pieces}
    if not path.exists():
        path.write_text(json.dumps(content,indent=1))
    params=json.loads(path.read_text())
    for item in pieces:
        if item.name not in params:continue
        row=params[item.name]
        item.poses=timed_keys(row['rail'])
        item.focus=timed_keys(row['focus'])
        item.z=float(row['depth'])
def assemble(parts,manifest,controls):
    deck=Board()
    dump_rails(BASE/controls,parts)
    shots=load_sources(sample_ids(parts))
    for actor in parts:
        actor.lift(shots)
        actor.draw(deck)
        print(actor.name,'complete',flush=True)
    deck.marked(manifest)
