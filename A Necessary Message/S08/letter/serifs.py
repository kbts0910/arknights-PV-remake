"""Recover the thin strokes from samples aligned to a common baseline.
Dark type is editable one word at a time. The stipple and the large white
letter shadows are exposed separately.
"""
from trace_type import *
STARTS={'verse':2870,'hopeless':2870,'in':2876,'her':2884,'reverie':2887,
        'all_her':2958,'strength':2965,'is_gone':2984}
ENDS={'verse':2958,'hopeless':2957}
FRONT=(2870,2875)
def bounds(name):return STARTS[name],ENDS.get(name,2957 if name in ('in','her','reverie') else 3061)
def field_of(name):
    _,(x,y,u,v),_,_=LETTERS[name]
    return (u-x,v-y)
def mask_for(name,pose,im,q=2):
    x,y,s=pose
    w,h=field_of(name)
    M=mat(-x*q/s,-y*q/s)
    M[0,0]=M[1,1]=q/s
    return warp(im,M,(q*w,q*h),interp=c.INTER_CUBIC)
def curve(name,data):
    a,b=bounds(name)
    result={n:[*data[n][name][:2],1.] for n in range(a,b+1)}
    return result
def refine():
    ref=frames([2900])[2900][132:948]
    sample=template(ref,'in')
    raw=positions()
    curve0=curve('in',raw)
    # The first appearance of IN descends and shrinks from the O.
    for n,f in grab(range(2876,2895),crop=False):
        source=channel(f[132+488:132+715,164:325],21.)
        best=None
        for s in np.arange(.97,1.531,.006):
            template0=c.resize(sample,None,fx=s,fy=s,interpolation=c.INTER_CUBIC)
            x,y,good=locate(source,template0)
            if best is None or good>best[-1]:
                best=[164+x,488+y,s,good]
        print(n,np.round(best,3).tolist(),flush=True)
        curve0[n]=best[:3]
    paths={name:curve(name,raw) for name in LETTERS}
    paths['in']=curve0
    (TRACK/'paths.json').write_text(json.dumps(paths,indent=1))
def paths():
    return {name:{int(i):v for i,v in row.items()} for name,row in json.loads((TRACK/'paths.json').read_text()).items()}
def type_color(name):
    return P([76,53,33] if name in ('all_her','strength') else [37,30,18] if name=='is_gone' else [26,20,7])
def powder_color(name):
    return P([147,135,105] if name in ('all_her','strength') else [138,138,125] if name=='is_gone' else [137,131,110])
def form(name,samples):
    ink=type_color(name)[1]
    halo=powder_color(name)[1]
    p=66 if STARTS[name]<2958 else 29 if name=='is_gone' else 37
    # Bright scratches appear in front of the second line.
    mono=np.percentile(np.stack([pic[:,:,1] for pic in samples]),p,axis=0).astype(np.float32)
    if name=='all_her':
        mono=P(samples[1][:,:,1])
    k=c.getStructuringElement(c.MORPH_ELLIPSE,(29,25))
    roof=c.morphologyEx(mono,c.MORPH_CLOSE,k)
    tone=np.clip(roof,ink+23.,halo+9.)
    mix=unit((tone-mono)/np.maximum(30.,tone-ink))
    dark=smooth((halo-mono-6.)/(halo-ink))
    thick=smooth((ink+28.-mono)/29.)
    body=unit(mix+(.07*thick-.027))
    body*=smooth((mix-.08)/.28)*(.46+.54*dark)
    # Flood the hairlines, leaving the paper grain out.
    out=unit((body+.11*(body-blur(body,1.05)))*1.08)
    return out
def clean(name,pic,letters):
    # Retain only connected serif strokes. Reuse the engraved S and G
    # to fill the portions swept by the foreground white slab.
    _,regions,bounds,_=c.connectedComponentsWithStats(np.uint8(pic>.415))
    valid=np.zeros(len(bounds),np.float32)
    for i,(x,y,w,h,area) in enumerate(bounds):
        if i==0:continue
        if name=='verse':good=area>59 or (126<x<145 and 23<y<44 and area>12)
        elif name=='is_gone':good=area>600 and x>9
        else:good=area>1100 and x>6
        if name=='in' and x>=130:good=False
        valid[i]=float(good)
    d=spread(valid[regions],3)
    a=pic*d
    if name=='is_gone':
        a[:,52:323]=0.
        b=letters['strength']
        for x1,x2,u in ((9,85,55),(400,542,183)):
            a[:,u:u+x2-x1]=0.
            a[4:,u:u+x2-x1]=b[:a.shape[0]-4,x1:x2]
    return a
def cast():
    refine()
    curves=paths()
    letters={name:[] for name in LETTERS}
    ids=sorted(set(range(2876,2958,3))|{2958,2959,2960,2967,2970,2971,2984,2985,2986,2987,2988}|set(range(2972,3062,3)))
    for n,pic in grab(ids,crop=False):
        for name,target in curves.items():
            if n not in target:continue
            if name=='in' and n<2896:continue
            letters[name].append(mask_for(name,target[n],pic[132:948]))
    atlas=[]
    shapes={}
    for name,samples in letters.items():
        outline=clean(name,form(name,samples),shapes)
        shapes[name]=outline
        save(MATS/('alpha_'+name+'.png'),u8(255.*outline))
        sheet=u8(255.-255.*outline)
        atlas.append(c.copyMakeBorder(sheet,8,8,0,740-sheet.shape[1],c.BORDER_CONSTANT,value=187))
    save(STUDY/'print_forms.png',np.vstack(atlas))
if __name__=='__main__':cast()
