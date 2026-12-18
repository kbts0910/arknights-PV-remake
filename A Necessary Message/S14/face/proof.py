"""Retain unencoded full-aperture reference pairs without cutting the
image down the center. SSIM is evaluated at 640 x 360 in luminance."""
from extract import *
from painter import down,grey
REVIEW=BASE/'review'
REVIEW.mkdir(exist_ok=True)
MARKS=(5297,5298,5299,5300,5301,5303,5305,5308,5313,5317,5318,5322,5323,5324,5334,5338,5343,5344,5346,5352,5355,5356,5362,5367,5371,5373,5374)
def show(ids):
    return Scene(['S14/face/'+k+'.json' for k in ids],origin=0,h=1080)
def whole(ids):return grab(ids,False)
def crop(f):return f[FRAME]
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
        partial=zone[BAND]
        sim=ssim(f,art)
        stats.append([n,err.mean(),zone.mean(),partial.mean(),np.percentile(zone,98),sim,true,now,zone[181:291,776:1176].mean(),zone[:,1380:].mean()])
        if n in MARKS or draft:
            print(n,'full,active,words,P98,SSIM,diffRef,diffArt,eyes,east',np.round(stats[-1][1:],4),flush=True)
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
    np.savetxt(REVIEW/('draft.csv' if draft else 'scores.csv'),a,fmt='%.7f',delimiter=',',header='frame,full_mae,inside_mae,words_mae,p98,ssim640,step_reference,step_remake,eyes_mae,east_mae')
    print('Means',a[:,1:].mean(0),'worst',a[a[:,1].argmax()],flush=True)
    print('Samples',len(a),'proofs',total,'layers',len(scene.layers),'distinct assets',len(set(e['file'] for e in scene.layers)),flush=True)
def inspect(ids):
    model=show(['layers'])
    for n,ref in whole(ids):
        im=model.render(n)
        line=np.full((26,1920,3),23,'uint8')
        c.putText(line,'F%d   %.2f s       ^ Original       v Rebuild'%(n,n/25.),(11,19),0,.58,(211,225,242),1,c.LINE_AA)
        save(REVIEW/f'Pair_{n}.jpg',np.vstack([ref,line,im]))
        print(n,'full',round(float(c.absdiff(ref,im).mean()),5),flush=True)
if __name__=='__main__':
    if 'marks' in sys.argv:inspect([int(k) for k in sys.argv[2:]])
    else:proof('draft' in sys.argv)
