"""Register the two pale ornaments independently of the camp."""
from painter import *
SHOTS=[3436,3444,3451,3457,3466,3475,3484,3485,3495,3503,3514,3521,3531,3540,3548,3549,3565,3586]
def engraving(src):
    l=P(src.min(2))
    g=P(src[:,:,1])
    # normalize under bright and dark pigment
    soft=blur(g,4.)
    high=g-soft
    k=c.getStructuringElement(c.MORPH_ELLIPSE,(15,15))
    local=c.morphologyEx(g,c.MORPH_OPEN,k)
    pressure=unit((g-local)/np.maximum(14.,246.-local))
    purity=smooth((l-172.)/48.)
    slope=unit(high/np.maximum(5.,(253.-soft)*.41))
    return pressure*purity*.74+slope*purity*.26
def region(im,k):return im[132:948,:488] if k==0 else im[132:948,-488:][:,::-1]
def match(patch,im,x,y,r=80):
    h,w=patch.shape
    x0,y0=max(0,x-r//2),max(0,y-r)
    x1,y1=min(im.shape[1],x+w+r//2),min(im.shape[0],y+h+r)
    m=c.matchTemplate(im[y0:y1,x0:x1],patch,c.TM_CCOEFF_NORMED)
    _,best,_,(u,v)=c.minMaxLoc(m)
    def sub(q,b):
        if b<=0 or b>=len(q)-1:return 0.
        return np.clip(.5*(q[b-1]-q[b+1])/min(-.001,q[b-1]+q[b+1]-2.*q[b]),-.5,.5)
    xfit=u+x0+sub(m[v],u)
    yfit=v+y0+sub(m[:,u],v)
    return xfit-x,yfit-y,best
PINS=[(92,92,193,111),(0,194,131,170),(46,363,178,130),
        (119,443,178,148),(82,552,191,125),(211,673,208,114)]
def inspect():
    book=frames([3485,3521])
    ref=[engraving(region(book[n],i)) for i,n in enumerate((3485,3521))]
    save(STUDY/'border_hint.jpg',u8(255.*np.hstack(ref)))
    for n,f in grab(SHOTS,crop=False):
        line=[n]
        for i in [0,1]:
            v=engraving(region(f,i))
            row=[]
            for x,y,w,h in PINS:
                dx,dy,g=match(ref[i][y:y+h,x:x+w],v,x,y)
                if g>.18:row.append([round(float(dx),1),round(float(dy),1),round(g,2)])
                else:row.append('-')
            line.append(row)
        print(*line,flush=True)
if __name__=='__main__':inspect()
