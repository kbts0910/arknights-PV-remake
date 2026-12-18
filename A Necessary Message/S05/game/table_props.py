"""Measured silhouettes and independent pivots for the diagonal board.
The board is consolidated in F2050 coordinates; each figure has its own
depth, holdout, tracking constraints and contact shadow.
"""
from table_marks import *
from math import hypot
TOOL=CAM/'table_objects.json'
ATLAS=HOME/'floor.png'
AUGMENT={5:(6,-24,7),7:(8,495,58),9:(6,916,12)}
SHOTS=dict(SHOTS)
SHOTS[18]=(2050,639,725,646,776,29,37,23)
SHOTS[3]=(2020,65,341,78,391,26,34,20)
SHOTS[11]=(2020,1840,63,1819,105,25,35,21)
SHOTS[20]=(2016,1109,720,1100,766,27,36,23)
SHOTS[21]=(2016,1423,738,1412,786,27,36,23)
SHOTS[23]=(2050,301,337,394,456,55,70,49)
NAMES=[o[0] for o in PAWNS]+['knight_on_side']
# Manual multipoint cuts for the distinctive asymmetrical pieces.
ROOK=[(151,173),(157,165),(178,165),(181,156),(214,153),(244,155),
 (245,161),(262,162),(274,165),(279,172),(277,189),(278,221),
 (274,228),(250,235),(249,246),(252,251),(253,289),(255,309),
 (264,326),(277,342),(275,351),(267,357),(272,365),(282,375),
 (286,392),(284,407),(279,413),(259,419),(224,425),(177,421),
 (159,415),(149,406),(147,388),(152,374),(164,364),(165,359),
 (156,355),(151,347),(154,340),(164,329),(171,316),(176,299),
 (178,250),(175,238),(155,231),(151,205)]
ASH=[(754,552),(779,542),(794,552),(796,570),(809,581),(842,587),(874,584),
 (882,566),(894,591),(895,632),(878,665),(852,687),(826,674),(789,648),
 (761,625),(719,599),(724,585),(773,579)]
FALLEN=[(106,195),(106,167),(114,146),(137,123),(161,114),
 (186,112),(203,119),(227,129),(245,107),(263,101),
 (292,104),(317,103),(333,111),(347,124),(350,142),
 (335,177),(307,197),(284,198),(272,195),(257,204),(221,205),
 (188,224),(168,240),(141,235),(121,223)]
HORSE=[(106,149),(117,140),(132,160),(180,160),(207,153),(217,163),
 (206,183),(224,182),(212,203),(191,213),(179,234),
 (204,241),(254,242),(282,254),(302,270),(310,292),
 (298,309),(346,315),(348,328),(371,331),(390,334),(416,356),
 (401,380),(372,415),(323,449),(279,456),(253,443),(237,413),
 (246,370),(264,355),(229,344),(201,333),(175,321),(153,312),
 (128,286),(108,261),(99,238),(99,212),(111,179),(126,173)]
CUTS={14:P(ROOK)/1.6+P([702,323]),15:P(ASH),16:P(FALLEN)/2.+P([1170,448]),
      23:P(HORSE)/1.7+P([186,220])}
def constraint(i):
    n,x1,y1,x2,y2,r1,r2,edge=SHOTS[i]
    center=P([x1+x2,y1+y2])*.5
    if i in CUTS:
        boundary=CUTS[i]
        a,b=boundary.min(0),boundary.max(0)
    else:
        a=P([min(x1-r1,y1*0+x2-r2),y1-r1])
        b=P([max(x1+r1,x2+r2),y2+edge])
    first=np.int32(np.floor(a)-12)
    end=np.int32(np.ceil(b)+13)
    w,h=end-first
    if i in CUTS:
        mask=poly((h,w),CUTS[i]-first)
    else:
        x,y=coords(h,w)
        x+=first[0]
        y+=first[1]
        dist=unit((y-y1)/(y2-y1))
        mid=x1+dist*(x2-x1)
        # Upper and lower turning of the body, separated by a slender neck.
        shaft=np.interp(dist,[0.,.23,.40,.45,.53,.59,.68,.74,.86,.96,1.],
             [.55,.67,.81,.84,.83,.66,.67,.73,.86,.97,1.]).astype('float32')*r2
        foot=np.hypot(x-x2,(y-y2)*(r2/edge))
        mask=np.maximum(smooth(r1+1.3-np.hypot(x-x1,y-y1)),smooth(r2+1.-foot))
        body=smooth(shaft-np.abs(x-mid)+.6)*np.float32((y>=y1)&(y<=y2))
        mask=np.maximum(body,mask)
    feather=.94 if i in (14,15,16,23,8,10) else 1.7
    return n,center,first,blur(mask,feather)
def lift(samples,index):
    n,center,first,mask=constraint(index)
    f=samples[n][132:948]
    h,w=mask.shape
    gate=mat(*-first)
    color=camera(f,gate,(w,h),c.BORDER_REPLICATE)
    # Perspective lens and cursor highlights do not belong to the piece.
    if index in (8,11,23):
        scene=screen()
        unwanted=camera(cover(scene,n),gate,(w,h))
        damage=(unwanted>12)&(mask>.01)
        color=c.inpaint(color,np.uint8(damage),3.,c.INPAINT_TELEA)
    return encode(color,mask),center,first,n
def shadow(index):
    i=AUGMENT.get(index,(index,))[0]
    n,c1,f1,mask=constraint(i)
    w,h=220,128
    x,y=coords(h,w)
    cx,cy=SHOTS[i][3:5]
    u,v=P([cx,cy])-c1
    x-=w//2
    y-=h//2
    width=42. if i in (14,15,16) else 72. if i==23 else 32.
    shade=.48*np.exp(-((x/width)**2+(y/(width*.61))**2))
    shade+=.21*np.exp(-((x/(width*1.36))**2+((y-12.)/(width*.77))**2))
    return encode([9,8,8],shade),P([u-w//2,v-h//2])
def material():
    samples=frames(set(r[0] for r in SHOTS.values()))
    store={}
    for i,label in enumerate(NAMES):
        src=AUGMENT.get(i,(i,))[0]
        sprite,target,first,n=lift(samples,src)
        world=global_points(n,target)
        if i in AUGMENT:
            world=P(AUGMENT[i][1:])
            if i==5:sprite[:,:,:3]=u8(sprite[:,:,:3].astype(np.float32)*.75)
        shaft=first-target
        save(HOME/(label+'.png'),sprite)
        shade,delta=shadow(i)
        save(HOME/(label+'_foot.png'),shade)
        store[i]=dict(id=i,label=label,n=n,center=target.tolist(),world=world.tolist(),
                      sprite=shaft.tolist(),shadow=delta.tolist())
    TOOL.write_text(json.dumps(store,indent=1),encoding='utf8')
    return store
def remove(stamps):
    # Paint out all independently tracked pieces before using this atlas
    # on the camera plane. Leave chips in crevices that are part of the tile.
    src=read(WORK/'table_mosaic.png')
    valid=read(WORK/'table_valid.png').astype(np.float32)/255.
    mask=np.zeros((HH,WW),np.float32)
    for i,record in stamps.items():
        sprite=read(HOME/(record['label']+'.png'))
        h,w=sprite.shape[:2]
        x,y=np.int32(np.rint(atlas_xy(record['world'])+P(record['sprite'])))
        area=np.s_[y:y+h,x:x+w]
        mask[area]=np.maximum(mask[area],sprite[:,:,3].astype(np.float32)/255.)
        # Camera parallax in the lowest row displaces the surveyed crown
        # relative to its contact point. Clear the swept silhouette too.
        if i in (17,18,19,20,21,22):
            for dx in range(-46,55,6):
                dy=-round(.35*dx)
                region=np.s_[y+dy:y+dy+h,x+dx:x+dx+w]
                mask[region]=np.maximum(mask[region],sprite[:,:,3].astype(np.float32)/255.)
        if i in (6,8,10,11,14,16,23):
            for dx in (-10,-5,5,10):
                region=np.s_[y:y+h,x+dx:x+dx+w]
                mask[region]=np.maximum(mask[region],sprite[:,:,3].astype(np.float32)/255.)
    guard=spread(unit((mask-.02)*10.),7)
    save(WORK/'table_lifted.jpg',u8(src*(1.-guard[:,:,None])*.93))
    known=valid*(1.-guard)
    x,y=coords(HH,WW)
    x+=XMIN
    y+=YMIN
    # At the upper right the titles and gauze leave a small area of
    # unobserved stone. Continue the cool edge of the vignette here.
    back=smooth((x-1010.)/405.)*smooth((265.-y)/129.)
    known*=1.-back
    known*=1.-.99*smooth((-y-15.)/56.)
    clean=diffuse(src,known)
    hue=clean.copy()
    tone=(field(37,(HH,WW),28,44)*1.4+field(259,(HH,WW),2)*.57+field(85,(HH,WW))*.59)
    clean+=tone[:,:,None]*(1.-known[:,:,None])
    cast=(.37+.63*smooth((120.-y)/155.))*back
    fog=unit((263.-y)/269.)**1.19
    color=P([14.,13.,13.])[None,None]+fog[:,:,None]*P([42.,31.,24.])[None,None]
    clean+=(color-clean)*cast[:,:,None]
    # Tiny specular flecks and seams near the skyline diffuse into mist.
    haze=.66*smooth((256.-y)/223.)+.12*smooth((243.-y)/276.)
    haze*=.46+.54*back
    haze*=1.-.80*guard
    small=c.resize(u8(clean),(WW//5,HH//5),interpolation=c.INTER_AREA)
    sweep=c.resize(blur(small,2.4),(WW,HH),interpolation=c.INTER_LINEAR)
    clean+=(sweep-clean)*haze[:,:,None]
    # Veil the badly exposed left edge with the blue smoke colour seen
    # through the opening title. Detail remains near the bright diagonal.
    rim=smooth((-x-21.)/222.)*smooth((341.-y)/154.)
    foggy=P([19.,17.,16.])[None,None]+np.exp(-((y-149.)/151.)**2)[:,:,None]*P([26.,20.,17.])[None,None]
    clean+=(foggy-clean)*rim[:,:,None]*.77
    known2=1.-guard
    low=blur(known2,7.)
    wash=blur(clean*known2[:,:,None],7.)/np.maximum(.001,low[:,:,None])
    amount=smooth((low-.02)/.23)*guard
    clean+=(wash-clean)*amount[:,:,None]*.34
    save(ATLAS,u8(clean))
if __name__=='__main__':remove(material())
