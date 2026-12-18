"""Secondary high-resolution drawing boards for the individual lenses.

The registries are shared across the scene. Where a closer drawing is
visible, promote it only in the corresponding lens. Obscured corners are
completed from the wider drawing, in the common survey coordinate system.
"""
from landscape import *
BOARDS={
 'blade':(tr(1.47307,-360,-652),(2320,1336),4122,4128),
 'turn':(tr(1.47307,-445,266),(2360,2230),4129,4184),
 'profile':(tr(3.8829,-3020,-98),(3120,1800),4185,4209),
 'iris':(tr(14.16868,-13930,-1994),(3860,1910),4210,4228),
 'fortress':(tr(1.93381,1360,642),(2790,2390),4229,4281),
 'camp':(mat(-474,-160)@WORLD,(2942,1730),4282,4327)}
NAMES=list(BOARDS)
def scope(n):return next(k for k,(_,__,a,b) in BOARDS.items() if a<=n<=b)
def glass(tag):return BOARDS[tag][0]
def dims(tag):return BOARDS[tag][1]
def optics(tag,n):return lens(n)@np.linalg.inv(glass(tag))
def canvas(tag):return read(material(tag))
def dates(tag):return range(BOARDS[tag][-2],BOARDS[tag][-1]+1)
def donate(tag):
    if tag=='blade':
        return {4127:1.37,4128:1.33}
    if tag=='turn':
        return {n:v for n,v in SAMPLES.items() if 4135<=n<=4326 and (n<=4209 or n>=4282)}
    if tag=='profile':
        return {4185:.78,4186:.73,4188:.82,4192:1.73,4194:2.,4195:2.1,
                4197:.55,4199:.81,4203:1.11,4204:1.15,4205:1.66,4206:1.85,4208:2.6,4209:2.72}
    if tag=='iris':
        return {4210:.51,4211:.66,4212:1.02,4213:1.31,4214:1.66,4215:2.12,4216:2.21,
                4217:2.11,4218:1.91,4219:1.32,4220:1.23,4221:.91,4222:.64,4223:.40,
                4225:.27,4226:.17,4227:.09}
    if tag=='fortress':
        return {n:v for n,v in SAMPLES.items() if 4230<=n<=4281}
    return {}
def locate(M,tag):
    if tag=='iris':return glass('profile')
    return WORLD
def lower(tag):
    if tag=='iris':return canvas('profile')
    return read(material('guide'))
def relay(tag):
    size=dims(tag)
    M=glass(tag)
    base=warp(lower(tag),M@np.linalg.inv(locate(M,tag)),size,c.BORDER_REPLICATE,c.INTER_CUBIC)
    if tag=='blade':
        base=u8(P(base)*P([.91,.94,1.11])+P([0.,10.,34.]))
    if tag=='camp':
        save(material(tag),base)
        return
    tests=donate(tag)
    paint=Stitch(M,size)
    for n,pic in grab(tests,crop=False):
        if tag=='blade' and n==4127:blind=pic.copy()
        if tag=='blade' and n==4128:
            pic=pic.copy()
            earlier=warp(blind,lens(n)@np.linalg.inv(lens(n-1)),FIELD,c.BORDER_REPLICATE)
            pic[849:,985:1312]=earlier[849:,985:1312]
        paint.add(n,pic,tests[n],correct=False)
    sample,mask=paint.result()
    low=(.021 if tag=='iris' else .002)
    weight=smooth(paint.sum/low)
    del paint
    # Smooth the joins, adjusting for the differing paint exposure of
    # the ruby weapon and the cold backdrop from the outer view.
    proxy=(size[0]//9,size[1]//9)
    q=c.resize(weight,proxy,interpolation=c.INTER_AREA)
    q=blur(q,3.1)
    for j in range(3):
        error=P(sample[:,:,j])-P(base[:,:,j])
        if tag in ('blade','turn','fortress'):
            change=blur(c.resize(error*weight,proxy,interpolation=c.INTER_AREA),3.1)
            change=change/np.maximum(.0025,q)
            change=c.resize(change,size,interpolation=c.INTER_CUBIC)
            error=error*weight+change*(1.-weight)
        else:error*=weight
        base[:,:,j]=u8(P(base[:,:,j])+error)
    # Recover a faint amount of ink contrast removed in registration.
    if tag!='iris':
        base=c.addWeighted(base,1.31,blur(base,1.27),-.31,0.)
    save(material(tag),base)
    print(tag,len(tests),'samples',round(float(mask.mean()),4),'covered',flush=True)
if __name__=='__main__':
    for tag in (sys.argv[1:] or NAMES):relay(tag)
