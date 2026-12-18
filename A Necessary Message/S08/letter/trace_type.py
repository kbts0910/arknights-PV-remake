"""Track the live serif baseline from the ink valleys, separately per word.
Coordinates are in the 816-pixel gate and never refer to a whole-screen plate.
"""
from painter import *
from rig import *
import csv
# sample instant, aperture around glyph, search rectangle, time window
LETTERS={
'verse':(2900,(151,411,301,443),(63,320,399,502),(2869,2958)),
'hopeless':(2900,(151,464,504,543),(0,389,574,627),(2869,2958)),
'in':(2900,(204,571,281,650),(126,464,387,762),(2872,2957)),
'her':(2900,(326,570,469,654),(272,478,654,775),(2878,2957)),
'reverie':(2900,(616,579,896,661),(386,490,1112,816),(2880,2957)),
'all_her':(2959,(105,154,393,235),(45,13,513,342),(2957,3061)),
'strength':(2970,(111,236,471,321),(31,99,744,413),(2959,3061)),
'is_gone':(3000,(769,639,1099,722),(495,459,1326,803),(2962,3061))}
def channel(pic,ink=23.,span=48.):
    g=P(pic[:,:,1])
    close=c.morphologyEx(g,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(19,13)))
    heavy=unit((ink+span-g)/span)
    a=unit((close-g)/np.maximum(27.,close-ink))
    return a*(.31+.69*heavy)
def black(name,n):
    return (54. if n>2958 else 28.) if name in ('all_her','strength') else 29. if name=='is_gone' else 21.
def template(pic,name):
    n,(x,y,u,v),_,_=LETTERS[name]
    a=channel(pic,black(name,n),40.)[y:v,x:u]
    return a*smooth((a-.2)/.51)
def locate(pic,pattern):
    correlation=c.matchTemplate(pic,pattern,c.TM_CCOEFF_NORMED)
    _,peak,_,(x,y)=c.minMaxLoc(correlation)
    def offset(curve,i):
        if not 0<i<len(curve)-1:return 0.
        l,m,r=curve[i-1:i+2]
        return float(np.clip(.5*(l-r)/min(-1e-6,l+r-2.*m),-.5,.5))
    return x+offset(correlation[y],x),y+offset(correlation[:,x],y),peak
def run():
    refs=frames(sorted({d[0] for d in LETTERS.values()}))
    samples={key:template(refs[t[0]][132:948],key) for key,t in LETTERS.items()}
    data={}
    for n,fr in grab(range(START,END+1),crop=False):
        view=fr[132:948]
        row={}
        for key,(instant,rect,(x,y,u,v),(a,b)) in LETTERS.items():
            if not a<=n<=b:continue
            ink=black(key,n)
            if n<2873:ink=78.
            base=channel(view[y:v,x:u],ink,46.)
            px,py,good=locate(base,samples[key])
            row[key]=(x+px,y+py,good)
        data[n]=row
        if n%15==0:print(n,{k:np.round(v,2).tolist() for k,v in row.items()},flush=True)
    (TRACK/'letters.json').write_text(json.dumps(data,indent=1))
    with (TRACK/'letters.csv').open('w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['frame','word','x','y','match'])
        for n,row in data.items():
            for word,info in row.items():writer.writerow([n,word,*info])
def positions():
    return {int(n):row for n,row in json.loads((TRACK/'letters.json').read_text()).items()}
if __name__=='__main__':run()
