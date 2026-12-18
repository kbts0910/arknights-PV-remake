"""Full-aperture, unencoded visual comparison. The intervening row is
outside both image rectangles, with the original above the remake."""
from painter import *
import time
REVIEW=BASE/'review'
REVIEW.mkdir(exist_ok=True)
MARKS=(5114,5119,5124,5127,5132,5144,5156,5157,5158,5159,5160,5176,5182,5195,5201,5206,5207,5208,5209,5218,5225,5231,5246,5250,5260,5274,5280,5293,5294,5295,5296)
def ssim(a,b):
    a=P(down(grey(a),3));b=P(down(grey(b),3))
    x=blur(a,1.5);y=blur(b,1.5)
    var1=blur(a*a,1.5)-x*x
    var2=blur(b*b,1.5)-y*y
    cov=blur(a*b,1.5)-x*y
    z=((2*x*y+6.5025)*(2*cov+58.5225))/((x*x+y*y+6.5025)*(var1+var2+58.5225))
    return float(np.mean(z))
def contact(rows,j):
    a=np.vstack(rows)
    save(REVIEW/('Overview_'+str(j)+'.jpg'),a)
def proof(draft):
    scene=show(['draft' if draft else 'layers'])
    ns=sorted(scene.byframe)
    old=None
    stats=[];sheet=[]
    total=0
    for n,f in whole(ns):
        art=scene.render(n)
        err=c.absdiff(f,art)
        true=0. if old is None else float(c.absdiff(graylast,grey(f)).mean())
        now=0. if old is None else float(c.absdiff(old,grey(art)).mean())
        old=grey(art)
        graylast=grey(f)
        zone=crop(err)
        partial=zone[193:365,303:1625]
        sim=ssim(f,art)
        stats.append([n,err.mean(),zone.mean(),partial.mean(),np.percentile(zone,98),sim,true,now])
        if n in MARKS or draft:
            print(n,'full,active,words,P98,SSIM,diffRef,diffArt',np.round(stats[-1][1:],4),flush=True)
            line=np.full((26,1920,3),23,'uint8')
            c.putText(line,'F%d   %.2f s       ^ Original       v Rebuild'%(n,n/25.),(11,19),0,.58,(211,225,242),1,c.LINE_AA)
            save(REVIEW/f'Pair_{n}.jpg',np.vstack([f,line,art]))
            tile=c.resize(np.hstack([f,art]),(1010,284),interpolation=c.INTER_AREA)
            c.putText(tile,' F'+str(n),(6,24),0,.52,(255,253,247),1,c.LINE_AA)
            sheet.append(tile);total+=1
            if len(sheet)>=4 or n==ns[-1]:
                contact(sheet,n)
                sheet=[]
    a=np.array(stats)
    np.savetxt(REVIEW/('draft.csv' if draft else 'scores.csv'),a,fmt='%.7f',delimiter=',',header='frame,full_mae,inside_mae,words_mae,p98,ssim640,step_reference,step_remake')
    print('Means',a[:,1:].mean(0),'worst',a[a[:,1].argmax()],flush=True)
    print('Samples',len(a),'proofs',total,'layers',len(scene.layers),'distinct assets',len(set(e['file'] for e in scene.layers)),flush=True)
if __name__=='__main__':proof('draft' in sys.argv)
