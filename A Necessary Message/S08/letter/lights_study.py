"""Review the falling streaks in undisturbed areas of the drawing."""
from serifs import *
from rig import *
from Studio.layers import draw,textures
EXPOSE=[2873,2876,2884,2893,2903,2915,2927,2937,2947,2957,
       2959,2968,2981,2993,3006,3018,3031,3043,3055,3061]
def mask(n,mono,lines):
    h,w=mono.shape
    output=np.ones((h,w),np.float32)
    for k,poses in lines.items():
        if n in poses:
            x,y,s=poses[n];u,v=field_of(k)
            x=max(0,round(x-23));y=max(0,round(y-23))
            output[y:y+round(v*s)+46,x:x+round(u*s)+46]=0.
    if n>=2960:output[:257,:704]=0.
    if n>=2972:output[400:,:916]=0.
    if n<=2874:
        output[:281]=0.
        output[:,873:]=0.
        output[:538,531:]=0.
    return output
def captures():
    f=STUDY/'light'
    f.mkdir(exist_ok=True)
    lines=paths()
    plates=[read(MATS/f'paint_{i}.png') for i in (0,1)]
    allrows=[]
    for n,pic in grab(EXPOSE,crop=False):
        change=P(pic[132:948])-P(screen(n,plates[phase(n)]))
        mono=change[:,:,1]
        keep=mask(n,mono,lines)
        view=blur(mono,1.4)*keep
        hits=np.uint8(view>21.)
        k,groups,labels,centers=c.connectedComponentsWithStats(hits)
        stripe=u8(24.+change*2.95*(.82*keep[:,:,None]+.18))
        for i in np.argsort(labels[1:,-1])[::-1][:21]+1:
            x,y,w,h,area=labels[i]
            if area<45:continue
            p,q=np.int32(np.round(centers[i]))
            mask0=groups[y:y+h,x:x+w]==i
            high=np.percentile(view[y:y+h,x:x+w][mask0],91)
            allrows.append([n,p,q,x,y,w,h,area,high])
            c.rectangle(stripe,(x,y),(x+w,y+h),(91,65,41),1)
            c.putText(stripe,f'{p},{q}',(min(p+14,1810),max(24,q)),c.FONT_HERSHEY_SIMPLEX,.7,(117,184,242),1,c.LINE_AA)
        c.putText(stripe,str(n),(20,56),c.FONT_HERSHEY_SIMPLEX,1.3,(61,188,242),2,c.LINE_AA)
        save(f/f'field_{n}.jpg',stripe)
        print(n,flush=True)
    np.savetxt(f/'fragments.csv',allrows,delimiter=',',fmt='%.1f',header='n,cx,cy,x,y,w,h,area,upper')
if __name__=='__main__':captures()
