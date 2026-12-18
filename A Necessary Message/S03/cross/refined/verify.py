"""Live integration probe, using the actual two scene renderers."""
from proof import *
def check(ids):
    from S02.verse.player import render as scroll
    rows=[]
    for n,img in grab(ids,False):
        ref=img[FRAME]
        a=scroll(n) if n<=1110 else None
        b=edit.project('S03/graves').render(n) if n>=1098 else None
        former=original(n,a,b.copy() if b is not None else None)
        current=render(n,a,b)
        if (TMP/f'Before_{n}.png').is_file():
            assert np.array_equal(former,previous(n)),n
        if n in (1097,1119):assert np.array_equal(former,current)
        for j,region in enumerate((np.s_[:,:],np.s_[:,960:],EYE,FAN)):
            def report(a):return a[region].mean((0,1))[::-1]
            row=[n,j,*report(ref),*report(former),*report(current)]
            rows.append(row)
            if n==1106:print('RGB',n,j,np.round(row[2:],2),flush=True)
        print(n,'baseline and refined image',round(c.absdiff(ref,former).mean(),3),round(c.absdiff(ref,current).mean(),3),flush=True)
        if n==1106:
            pieces=[]
            model=coating()
            pressure=read(D/'brush'/f'brush_{n}.png')
            title=c.cvtColor(pressure,c.COLOR_GRAY2BGR)
            for name,canvas in [('Pressure',title),('Slate',None),('Ivory',None),('Falloff',None)]:
                if canvas is None:
                    canvas=np.zeros_like(ref)
                    for obj,pose in model.byframe[n]:
                        if obj['name'].startswith(name):
                            draw(canvas,textures.get(obj['file']),pose,132)
                pane=resize(active(canvas),(960,540))
                c.putText(pane,name,(18,41),0,.67,(156,200,223),1,c.LINE_AA)
                pieces.append(pane)
            save(R/'Brush_1106.jpg',np.vstack([np.hstack(pieces[:2]),np.hstack(pieces[2:])]))
    np.savetxt(R/'colour.csv',rows,fmt='%.4f',delimiter=',',header='frame,region_0active_1right_2eye_3fan,Rref,Gref,Bref,Rbefore,Gbefore,Bbefore,Rafter,Gafter,Bafter')
if __name__=='__main__':check([1097,1105,1106,1107,1110,1111,1118,1119])
