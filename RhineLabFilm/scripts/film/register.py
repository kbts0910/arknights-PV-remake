"""Navigational status lamps and the two independent, clipped readouts.
All times are global. The layer survives cuts even when the screen is empty.
"""
# A pulse is usually three frames dark, three lit and three dark.
def windows(starts,begin=0,end=9999):
    a,z=max(lo,begin),min(hi,end)
    gaps=[]
    for first in starts:
        pattern={2170:(2,5,3),1981:(2,5,3),2166:(3,6,2)}.get(first,(3,6,3))
        l,g,m=pattern
        gaps.extend([(first,first+l-1),(first+g,first+g+m-1)])
    out=[]
    for p,q in sorted(gaps):
        if q<a or p>z:continue
        if p>a:out.append((a,p-1))
        a=q+1
    if a<=z:out.append((a,z))
    return out

def blink(o,starts,begin=0,end=9999):
    spans=windows(starts,begin,end)
    if spans:show(o,*spans)
    else:o.hide_viewport=o.hide_render=True
def exposure():
    # The readouts are printed in front of the shadow; close the aperture
    # separately as the camera crosses the edge of the contact sheet.
    if not founder:return 1
    return [(2343,1),(2345,.994),(2347,.97),(2348,.895),(2349,.79),(2350,.677),
            (2351,.553),(2352,.429),(2353,.31),(2354,.19),(2355,.106),
            (2356,.052),(2357,.016),(2358,0)]
def ink(c='020202',a=1):
    opacity=exposure()
    if isinstance(opacity,list):
        return glass(c,[(f,w*a) for f,w in opacity],'Navigation • '+c)
    return glass(c,a) if a<1 else paint(c)
nav_black=ink();nav_white=ink('ffffff')
section('10    Intranet / navigation')
axis=screen_layer('Register',120)
stripe=plate('Register line',428.4,0,2.75,1080,ink('1e1e1c'),0,axis)
if founder or scene_name=='structure':
 start=1818 if founder else 2369
 for f,h in [(start-1,0),(start,83),(start+6,579),(start+11,1080)]:key(stripe,'scale',f,(1,h/1080,1))
loc=tile('Acid green / file position',430,0,38,24,ink('b5ee2c'),2,axis)
coords=read('film/locator.json')
for f,y in coords:
 if founder and 1818<=f<2355 or not founder and 2360<=f:shift(loc,f,430,y)
if founder:show(loc,(1822,2355))
if scene_name=='structure':show(loc,(2376,hi))
console=screen_layer('Operator line',141)
jump=plate('Side scale',0,408,13,290,nav_black,1,console)
notch=plate('Notch',45,369,15,2.66,nav_black,1,console)
blink(notch,[2086,2184,2212,2640,2739,2767,2901,3005,3168,3311,3392,3417,3591,3772,3871,3899,4033,4137,4300,4443,4524,4549,4723,4845,4944,4972,5106],2373 if scene_name=='structure' else lo)
plate('Bottom rule',45,814,15,2.21,nav_black,1,console)
plate('Divider',69,814,190,1.22,nav_black,1,console)
for j in range(8):plate('Reference',45,740+7.7*j,1.88,1.83,nav_black,1,console)
def signal(caption,y,w,flashes,start):
    panel=group(caption,45,y,1,console)
    plate('Label',6,0,113,8,nav_black,1,panel)
    plate('Tick',0,0,3,8,nav_black,1,panel)
    text(caption,12,1.43,w,5.47,nav_white,2,panel,'Medium')
    if founder or scene_name=='structure':
        for f,k in [(start-1,.001),(start,.08),(start+5,.52),(start+9,.96),(start+11,1)]:size(panel,f,k,1,1)
    else:start=lo
    for member in panel.children:blink(member,flashes,start)
signal('RHINE LAB LLC DATABASE',406,98,[1985,2084,2112,2245,2539,2638,2666,2800,2904,3067,3210,3291,3316,3490,3681,3780,3808,3942,4046,4209,4352,4433,4458,4632,4775,4874,4902,5036,5140],1818 if founder else 2369)
signal('COMMAND ENTERED',717,82,[2471,2570,2598,2732,2836,2999,3142,3223,3248,3422,3585,3684,3712,3846,3950,4113,4256,4337,4362,4536,4700,4799,4827,4961,5065],1833 if founder else 2384)
if founder or scene_name=='structure':
 f0=1818 if founder else 2369
 for f,w in [(f0-1,0),(f0,.07),(f0+4,.29),(f0+10,.84),(f0+16,1)]:key(jump,'scale',f,(1,w,1))
 if not founder:
    for member in console.children:
        if member not in [notch] and member.type=='MESH':show(member,(2369,hi))
# Terminal output. Small type appears in discrete groups, under the rack.
micro=ink('292727',.73)
for j,words in enumerate(['ACCESSING RHINE LAB INTERNAL INFORMATION SYSTEM','DATABASE INFORMATION ANALYSIS AND PROCESSING','FILE CONTROL','SEARCH RECORDS','ARCHIVE IDENTIFICATION / SECURITY PROTOCOL','REQUEST COMPANY INFORMATION']):
 y=431+j*6+(93 if j>2 else 0)
 o=text(words,64,y,len(words)*3.06,3.2,micro,2,console,'Normal')
 blink(o,[1961,2090,2195,2515,2644,2749,2913,3059,3213,3501,3700,3909,4144,4398,4800,4993],(2236+j*2 if j<3 else 2038+j*3) if founder else (2615+j*2 if j<3 else 2570+j*3))
for j,words in enumerate(['COMMAND RECEIVED','DATABASE ACCESS / INFORMATION SYSTEMS RESTORED','ARCHIVE DECOMPRESSION','INFORMATION RETRIEVAL REQUESTED']):
 o=text(words,58,739+j*6.6,3.12*len(words),3.1,micro,2,console,'Normal')
 blink(o,[2713,2845,3177,3476,3858,4410,4848],2220+j*3 if founder else 2661+j*3)
section('11    Department name')
footer=screen_layer('Key / department',175)
cue=plate('Cue',0,955,46,12.7,nav_black,0,footer)
blink(cue,[1867,1925,1943,1984,2019,2086,2108,2170,2239,2272,2420,2478,2496,2538,2573,2640,2662,2724,2794,2827,2912,2979,3037,3055,3097,3132,3199,3221,3283,3353,3386,3471,3527,3585,3603,3645,3680,3747,3769,3831,3901,3934,4019,4080,4138,4156,4198,4233,4300,4322,4384,4454,4487,4572,4667,4725,4743,4785,4820,4887,4909,4971,5041,5074,5159],2365 if scene_name=='structure' else lo)
signals=[1861,1939,1981,2015,2082,2166,2235,2426,2468,2503,2570,2654,2724,2818,2876,2894,2936,2971,3126,3193,3277,3347,3441,3499,3517,3559,3594,3730,3765,3832,3916,3986,4080,4269,4304,4371,4455,4525,4619,4783,4818,4885,4969,5039,5133]
def status(txt,x,y,w,h,a,z,enter,leave=(),fly=False):
    if z<lo or a>hi:return
    # Unlike the boot typewriter, the cursor can pass through a letter.
    stop=[(a-1,0)]+[(a+j,x0) for j,x0 in enumerate(enter)]
    if leave:
        stop+=[(z-len(leave),x+w+2)]+[(z-len(leave)+1+j,x0) for j,x0 in enumerate(leave)]
    mat,t,_=shader('Scan • '+txt,'000000')
    pos=sep(t,node(t,'TexCoord',-1150,198).outputs['Window'],0,-949,196)
    line=variable(t,[(i,k/1920.) for i,k in stop],'End of readout',-938,-22)
    visible=mathnode(t,'LESS_THAN',pos,line,-701,200)
    if founder:visible=mathnode(t,'MULTIPLY',visible,variable(t,exposure(),'Dissolve'),-411,186)
    lighting(mat,t,visible)
    lab=text(txt,x,y,w,h,mat,1,footer,'Bold')
    blink(lab,signals,a,z)
    if fly:
        original=lab.location.copy()
        for j,right in [(0,20),(4,72),(6,108),(8,153),(10,188),(11,199),(13,214),(15,223),(18,228)]:
            key(lab,'location',a+j,(original.x+right-228,original.y,original.z))
    return lab
if founder:
 status('SELECTING FILES',69,955,159,13.45,1818,1897,[231],[156,90],True)
 for txt,y,w in [('COMPONENTS CONTROL SECTION',954,310),('[LIMITED ACCESS]',972,165)]:
    status(txt,70,y-(1 if y>960 else 0),w,17.2 if y>960 else 13.6,1903,2358,[76,89,110,140,184,236,288,330,368,389])
else:
 for a,z in [(2369,2418),(3035,3087),(3639,3680),(4177,4218),(4693,4734)]:
    status('SELECTING FILES',69,955,159,13.45,a,z,[232] if a==2369 else [75,102,132,164,198,232],[156,90],a==2369)
 for k,x,width,a,z,erase in [('STRU',73,207,2421,3031,[266,241,215,188,162,137,112,90]),
             ('NRG',70,161,3089,3637,[215,188,162,137,112,90]),
             ('ORIG',70,226,3681,4175,[293,267,241,211,187,162,134]),
             ('ECO',70,206,4220,4692,[267,241,215,188,162,137,112,90]),
             ('SCIEN',69,338,4734,5214,[])]:
    enter=[103,177,242,293,329,352,365,369,369,370,370,370,370,370,370,371,372,374,377,381,388,396,407,425] if k=='SCIEN' else [103,177,242,293,320]
    status(codes[k][0],x,955,width,13.5,a,z,enter,erase)
