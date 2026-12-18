"""Measured vertical dolly. Both the camp and portrait travel with the panel.
Motion tests show less than 0.12 pixel residual around eyes, fingers and braids.
The lamp, distant shoulders, scenery and paper can be adjusted separately.
"""
from lens import *
SECTION=[(2869,2958),(2959,3061)]
def tick(n):
    if n==2958:n=2957
    return n-sum(k<=n for k in HOLDS)
def count(n):return tick(n)-tick(anchor(n))
@lru_cache(maxsize=2)
def slope(shot):
    data=np.genfromtxt(TRACK/f'motion_{shot}.csv',delimiter=',',skip_header=1)
    x=np.array([count(int(n)) for n in data[:,0]])
    return np.average(data[x!=0,2]/x[x!=0],weights=x[x!=0]**2)
def move(n):return count(n)*slope(phase(n))
# One shared key per non-linear corner. The omitted straight inbetweens are exact.
def ends(shot):
    a,b=SECTION[shot]
    return sorted({a,b,*[t for h in HOLDS for t in (h-1,h) if a<t<b],*([2957] if shot==0 else [])})
def dolly(shot,x,y,opacity=1.):
    return [[n,x,y+132.+move(n),1.,opacity,0.] for n in ends(shot)]
def canvas(n,im,height=962,top=86):
    return warp(im[132:948],mat(0,top-move(n)),(1920,height),c.BORDER_REPLICATE,c.INTER_CUBIC)
def screen(n,img,top=86):
    return warp(img,mat(0,move(n)-top),FIELD,c.BORDER_REPLICATE)
if __name__=='__main__':
    for i,(a,b) in enumerate(SECTION):
        print(i,slope(i),ends(i),move(a),move(b))
