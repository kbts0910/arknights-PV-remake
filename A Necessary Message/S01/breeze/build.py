"""Ink studies, paper texture, ribbon and winter tree in the second long shot."""
from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root.parent/'.tools'))
import cv2 as c,numpy as np
from scipy.interpolate import PchipInterpolator
v2=json.loads((root/'v2/scene.json').read_text())['layers']
original=[l for l in v2 if l['name'].startswith(('B01_','B02_','B03_'))]
layers=[]
def emit(name,z,xy,texture,times):
    file='breeze/'+name+'.png'
    if texture is not None:
        assert c.imwrite(str(root/file),texture,[c.IMWRITE_PNG_COMPRESSION,5])
    layers.append({'name':name,'file':file,'z':z,'keys':[[n,round(x+xy[0],2),round(y+xy[1]+256,2),1.,round(a,4)] for n,x,y,a in times]})
def ramp(n):return np.clip((n-222)/9.,0.,1.)
def dry(f,a):
    # Remove warm snow paper from the ink, reduce compression ringing at cavity edges.
    a=np.clip(a,0,1)
    rgb=228+(f.astype(np.float32)-228)/np.maximum(.05,a[...,None])
    col=np.dstack((np.clip(rgb,0,255),a*255)).astype(np.uint8)
    col[a<.002]=0
    return col

# Y controls measured along the streamer relative to its knot in an approx 300px register.
# Along the material, samples are ~35px apart. Values stay constant until the next exposure.
curves={
222:[53,70,90,109,105,79,64,49,43],
227:[55,67,91,111,107,80,61,48,43],
231:[54,65,96,115,110,87,64,49,43],
234:[54,72,99,117,113,89,67,50,43],
237:[55,82,108,120,116,94,65,51,43],
240:[64,90,111,124,116,91,62,49,43],
243:[76,99,115,124,105,78,56,49,43],
246:[96,111,119,111,89,62,55,46,43],
249:[101,108,114,106,91,66,56,48,43],
252:[95,102,110,96,84,62,55,47,43],
256:[94,102,92,92,76,60,55,47,43],
259:[89,98,88,91,80,59,55,47,43],
262:[86,91,81,88,81,64,56,48,43],
265:[79,77,84,89,80,65,56,47,43],
268:[72,77,86,84,76,64,56,48,43],
271:[69,76,82,86,75,62,55,47,43],
274:[69,76,81,89,80,65,55,46,43],
277:[67,74,80,92,84,66,54,48,43],
281:[62,75,86,91,83,64,54,47,43],
284:[62,77,89,92,86,63,56,47,43],
287:[61,81,91,94,85,59,54,48,43],
290:[64,85,92,94,79,55,54,46,43],
294:[65,88,94,90,76,60,55,47,43],
296:[67,89,94,90,76,60,55,47,43],
299:[71,94,97,86,66,61,52,45,43],
302:[76,96,87,70,71,57,51,45,43],
306:[83,96,91,73,74,53,52,45,43],
309:[91,96,91,79,77,51,53,45,43],
312:[94,95,95,85,68,53,53,44,43],
315:[94,90,95,84,64,53,53,45,43],
319:[87,91,96,86,62,53,52,45,43],
321:[87,93,96,86,61,53,52,45,43],
324:[87,93,96,86,61,53,52,45,43]}
def ribbon(n,src):
    rng=np.random.default_rng(n)
    p=np.array(curves[n],float)
    baseX=round(480-.167*(n-222)); tip=round(189-.19*(n-222))
    left=tip-2
    area=src[155:305,left:baseX].copy()
    value=area[:,:,1].astype(float)
    y,x=np.indices(value.shape)
    w=value.shape[1]
    t=x[0]/w
    guide=PchipInterpolator(np.linspace(.01,.994,len(p)),p)(t)
    # Recover deviations and folds around the director's line, then synthesize
    # the taper and independently shade the brush into the established paper.
    for sig in (8,5):
        strength=np.clip(218-value,0,150)**1.35*np.exp(-.5*((y-guide)/sig)**2)
        disp=np.sum(strength*(y-guide),axis=0)/(np.sum(strength,axis=0)+140)
        guide+=c.GaussianBlur(disp[None],(13,1),2)[0]
    dist=y-guide
    ink=np.clip((223-value)/119,0,1)*np.exp(-.5*(dist/(3+3*np.exp(-8*t)))**4)
    density=ink.sum(axis=0)
    width=.7+np.clip(c.GaussianBlur(density[None],(9,1),2)[0],.4,6)*.57
    width+=.65*np.sin(t*13+.25*n)+2*np.exp(-((t-.053)/.044)**2)
    taper=np.clip(np.minimum((x+1)*.18,(w-x)*.26),0,1)
    brush=np.clip(width-np.abs(dist),0,1)*taper
    rand=rng.uniform(size=x.shape)
    modeled=np.maximum(ink*.89,brush*(.15+.49*np.minimum(1.,density/2))*(rand*.34+.78))
    modeled*=np.where(rand<.034,.18,1.)
    # Keep fine bristle breakups; slightly reddish at the wider, free end.
    mean=np.array([111,107,106])[None,None,:]+np.stack([7-7*t,3-3*t,44*(1-t)**3],axis=1)
    rgb=np.clip(mean+rng.normal(0,10,x.shape)[:,:,None],0,255)
    art=np.dstack([rgb,np.clip(modeled*255,0,255)]).astype('uint8')
    art[art[:,:,3]==0]=0
    return left,art
curves[224]=curves[222]
stamps=sorted(curves)
def bounds(i):return (stamps[i],stamps[i+1]-1 if i+1<len(stamps) else 324)
def span(a,b,dx=0,dy=0):
    return [(n,dx*(n-a),dy*(n-a),ramp(n)) for n in sorted(set([a,b]))]
def tree(n,f):
    x0=round(480-.167*(n-222))
    field=f[:335,x0-94:x0+131].copy()
    l=field[:,:,1].astype(float)
    y,x=np.indices(l.shape)
    trunk=np.clip((222-l)/130,0,1)
    fade=np.clip((x-70+np.maximum(0,140-y)*.48)/13,0,1)
    fade=np.maximum(fade,np.clip((y-248)/28,0,1))
    fade*=np.clip((332-y)/15,0,1)*np.clip((223-x)/10,0,1)*np.clip(x/15,0,1)
    return dry(field,trunk*fade)
def main():
    films={}
    video=c.VideoCapture(str(root.parent/'A Necessary Message.mp4'))
    video.set(1,222)
    for n in range(222,325):
        ok,frame=video.read()
        if n in stamps:films[n]=frame[256:816].copy()
    video.release()
    # Remove the static semicircle on the former plate. The interactive dry
    # marks in this shot are composited in a separate gust pass.
    paper=c.imread(str(root/original[0]['file']),-1)
    paper[300:,:100]=paper[300:,100:200][:,::-1]
    paper=c.copyMakeBorder(paper,5,5,6,30,c.BORDER_REFLECT)
    times=[]
    for i,n in enumerate(stamps):
        a,b=bounds(i)
        for k in sorted(set((a,b))):
            times.append((k,-round((n-222)*.16),0,ramp(k)))
    emit('B01_Paper',10,(-3,-5),paper,times)
    # Reusable snow wash patches. Their combinations vary over the animated plate.
    for j,s in enumerate([231,246,265,277,287,306,315]):
        patch=films[s][:250,594:929].copy()
        y,x=np.indices(patch.shape[:2])
        cont=np.clip((229.-patch[:,:,1].astype(float))/19.,0,1.)
        fall=np.clip(np.minimum.reduce([x,334-x,y,249-y])/26.,0,1)
        rgba=dry(patch,cont*fall)
        for m,(px,py,scale) in enumerate([(586,5,.89),(42,277,.47),(1050,12,.74),(540,291,.46),(1285,245,.36)]):
            ks=[]
            for k,n in enumerate(stamps):
                a,b=bounds(k)
                phase=(k+m*2)%7
                gain=scale*(1 if phase==j else .25 if phase==(j+1)%7 else 0)
                for f in sorted(set((a,b))):
                    ks.append((f,round(-.22*(n-222)+12*np.sin(k*.19+m)),round(7*np.sin(k*.37+m)),ramp(f)*gain))
            name='B01_Flecks_%d_%d'%(j,m)
            emit(name,10.5,(px,py),rgba if m==0 else None,ks)
            if m:layers[-1]['file']='breeze/B01_Flecks_%d_0.png'%j
    # Six variable bark impressions, with the trunk tied to the knot.
    for j,s in enumerate([234,243,252,262,271,290,306,315]):
        ks=[]
        for k,n in enumerate(stamps):
            a,b=bounds(k)
            phase=[1,4,6,0,3,7,2,5,4,1,3,0,6,2,7,1,2,4,5,1,3,7,5,2,0,4,5,6,2,7,1,7,0,3][k]
            for f in sorted(set((a,b))):
                ks.append((f,round(-.167*(n-222)),0,ramp(f)*(phase==j)))
        emit('B02_Tree_%02d'%j,11,(386,0),tree(s,films[s]),ks)
    for i,n in enumerate(stamps):
        a,b=bounds(i)
        x,rgba=ribbon(n,films[max(n,231)])
        emit('B03_Ribbon_Wind_%03d'%n,12,(x,155),rgba,span(a,b))
    # Retain the original shot after 13.00 s.
    for l in original:
        keys=np.array(l['keys'])
        if keys[-1,0]<325:continue
        if keys[0,0]<325:
            sample=[325]+[float(np.interp(325,keys[:,0],col)) for col in keys.T[1:]]
            l['keys']=[sample]+[k for k in l['keys'] if k[0]>325]
        if l['name']=='B01_Paper':l['name']='B01_Paper_original'
        layers.append(l)
    (here/'layers.json').write_text(json.dumps(layers,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':main()
