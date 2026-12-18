"""Carve two colliding kings and the suspended rock field out of
local material samples. Coordinates below are measured in the 816 gate.
"""
from release import *
from table import blur_sweep
PALE=[(625,292),(637,273),(652,261),(685,257),(684,244),(702,237),(738,229),
 (747,220),(761,202),(762,183),(768,163),(785,154),(791,136),(805,116),(806,104),
 (832,95),(842,96),(842,90),(880,90),(890,82),(907,74),(946,84),(959,105),
 (927,106),(944,119),(945,136),(923,150),(922,169),(907,183),(893,195),
 (893,222),(879,226),(844,219),(830,234),(811,243),(811,260),(828,274),
 (831,300),(820,336),(808,353),(808,393),(803,402),(773,410),(751,398),
 (740,391),(717,388),(688,367),(664,350),(643,335),(632,314)]
DARK=[(900,110),(927,105),(955,107),(971,92),(1000,87),(1026,89),
 (1052,101),(1066,115),(1077,134),(1097,142),(1104,165),
 (1101,183),(1123,196),(1150,194),(1174,213),(1186,203),(1207,213),
 (1230,232),(1245,260),(1234,285),(1224,308),(1218,325),
 (1191,352),(1168,373),(1134,391),(1109,399),(1060,394),(1044,386),
 (1024,359),(1017,336),(1027,301),(1029,272),(1022,247),(1004,257),
 (980,239),(959,226),(934,198),(925,174),(949,151),(954,124)]
CHIPS=[
 [(128,174),(143,164),(178,169),(188,178),(177,189),(151,201),(129,187)],
 [(65,48),(86,43),(121,56),(89,67)],
 [(251,136),(264,130),(271,118),(296,113),(312,117),(319,126),(318,149),(304,166),(280,167),(273,156),(250,155)],
 [(351,43),(382,23),(419,66),(409,78),(385,94),(353,66)],
 [(419,77),(483,50),(489,79),(487,92),(424,95)],
 [(488,49),(496,31),(516,15),(548,24),(553,40),(546,52),(530,53),(541,62),(527,71),(496,64)],
 [(543,0),(581,0),(588,15),(573,28),(545,17)],
 [(555,83),(566,69),(588,63),(607,68),(590,95),(570,103)],
 [(582,0),(633,0),(624,14),(596,24)],
 [(653,70),(657,50),(690,47),(691,55),(711,49),(718,64),(720,96),(688,110),(677,98),(665,94)],
 [(798,151),(803,130),(823,114),(841,133),(827,158),(811,169),(799,158)],
 [(862,259),(887,243),(899,254),(890,277),(870,283)],
 [(883,286),(895,271),(907,281),(895,294)],
 [(1018,32),(1033,20),(1050,15),(1072,22),(1087,46),(1055,77),(1034,53)],
 [(194,314),(213,319),(222,334),(214,360),(187,361),(182,349)],
 [(229,378),(240,371),(259,373),(266,395),(251,397),(230,397)],
 [(345,205),(377,189),(403,201),(417,230),(394,252),(375,226),(351,220)],
 [(407,286),(425,298),(432,310),(428,350),(415,360),(403,354)],
 [(406,350),(432,353),(441,376),(435,391),(406,378)],
 [(419,275),(447,265),(471,281),(468,294),(445,301)],
 [(450,237),(461,224),(495,249),(484,263),(454,266)],
 [(493,244),(512,247),(525,270),(511,283)],
 [(486,347),(504,330),(523,337),(519,365),(494,378)],
 [(515,221),(525,212),(536,216),(533,241),(516,236)],
 [(535,219),(555,208),(578,233),(555,251),(542,239)],
 [(566,240),(585,221),(599,245),(594,266),(577,259)],
 [(523,359),(531,355),(560,373),(548,391),(520,376)],
 [(584,352),(608,359),(627,363),(634,382),(629,398),(602,402),(581,384)],
 [(737,392),(746,374),(769,367),(779,386),(768,398),(745,406)],
 [(764,350),(813,322),(839,332),(832,351),(814,384),(791,380)],
 [(832,424),(849,426),(868,440),(859,460),(833,471),(825,457)],
 [(749,447),(760,433),(783,438),(788,450),(775,471),(756,468)],
 [(421,408),(430,411),(435,425),(427,435)]]
# Broad chips appear as the lens retreats. Their coordinates refer to a
# 0.75 optical study of F2105, then the final few to a 0.65 view of F2122.
OUTER=[
 (532,58,554,78),(597,26,616,47),(621,75,638,93),(656,0,696,38),
 (667,91,694,110),(704,116,748,137),(742,103,780,119),(801,51,823,71),
 (787,4,812,24),(844,72,871,99),(541,157,564,169),(561,107,578,132),
 (388,207,418,230),(885,137,932,161),(947,124,967,151)]
HIGH=[(492,68,508,81),(520,67,538,81),(560,79,577,94),(569,63,588,79),
      (665,30,680,48),(617,91,633,105),(631,93,645,109),(662,64,680,81)]
def components():
    yield 'pale_king',2099,P(PALE),47.,0.
    yield 'dark_king',2099,P(DARK),48.,0.
    for i,pts in enumerate(CHIPS):
        if i in (1,6,8,13):continue
        yield 'splinter_%02d'%i,2099,P(pts)+P([400.,0.]),50.+(i%7)*.1,.033*np.sin(i*2.)
    yield 'aside_ochre',2099,P([(124,224),(135,201),(158,207),(186,232),(193,240),(181,252),(151,250)]),51.,.053
def piece_cut(img,polygon,soft=.71):
    a=np.int32(np.floor(polygon.min(0)))-7
    b=np.int32(np.ceil(polygon.max(0)))+8
    w,h=b-a
    alpha=blur(poly((h,w),polygon-a),soft)
    colour=camera(img,mat(*-a),(w,h),border=c.BORDER_REPLICATE)
    return encode(colour,alpha),a
def small_stone(img,box,scale):
    x,y,u,v=np.int32(np.rint(P(box)/scale))
    x-=6
    y=max(0,y-6)
    u+=7
    v+=7
    roi=img[y:v,x:u]
    guide=roi[:,:,1].astype(np.float32)
    marks=np.zeros(guide.shape,np.float32)
    marks[:5]=1.
    marks[-5:]=1.
    marks[:,:5]=1.
    marks[:,-5:]=1.
    # Fit the gently varying sky along the patch border, so only
    # the stone remains when it is magnified through the travel.
    xx,yy=coords(*marks.shape)
    A=np.stack((np.ones_like(xx),xx,yy),axis=-1)
    fit=np.linalg.lstsq(A[marks>.5],roi[marks>.5].astype(np.float32),rcond=None)[0]
    bg=A@fit
    d=np.max(abs(roi.astype('float32')-bg),axis=2)
    mask=c.morphologyEx(np.uint8(d>14.),c.MORPH_CLOSE,np.ones((3,3),np.uint8))
    mask[:5]=mask[-5:]=mask[:,:5]=mask[:,-5:]=0
    blobs,_=c.findContours(mask,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)
    mask*=0
    for outline in blobs:
        if c.contourArea(outline)>4:
            c.drawContours(mask,[outline],0,1,-1)
    return encode(roi,blur(mask.astype(np.float32),.81)),P([x,y])
def pieces():
    gallery=frames([2099,2105,2122])
    panels={n:g[132:948] for n,g in gallery.items()}
    store={}
    for label,n,polygon,z,depth in components():
        sprite,top=piece_cut(panels[n],polygon,.91 if 'king' in label else .78)
        store[label]=(sprite,top,n,z,depth)
    for keys,n,size,prefix in [(OUTER,2105,.75,'cloud'),(HIGH,2122,.65,'cinder')]:
        for i,box in enumerate(keys):
            if n==2105 and i==12:continue
            sprite,top=small_stone(panels[n],box,size)
            store[prefix+'_%02d'%i]=(sprite,top,n,45.+(i%4)*.18,.026*np.cos(i*1.9))
    return store
def stamp(markers,n0,n,centre,depth):
    c0,k0=body_pose(n0)
    uv,k=body_pose(n)
    base=k/k0
    # A small depth spread reflects parallax within the debris column.
    mag=base*(1.+depth*(base-1.))
    pos=(centre-c0)*mag+uv
    return pos,mag
def profile(camera,controls):
    archive={}
    for label,(sprite,top,n0,z,depth) in pieces().items():
        h,w=sprite.shape[:2]
        if not sprite[:,:,3].any():continue
        midpoint=P([w,h])*.5
        centre=P(top)+midpoint
        asset=save(BATTLE/(label+'.png'),sprite)
        keys=[]
        for n in range(2077,2146):
            xy,s=stamp(None,n0,n,centre,depth*controls['scatter'])
            xy+=P(controls['centre'])
            xy+=P(controls.get(label,[0.,0.]))
            place=xy-s*midpoint
            keys.append([n,place[0],place[1]+132.,s,1.,0.])
        camera.track('collision_'+label,asset.relative_to(ROOT).as_posix(),z,keys)
        archive[label]=dict(key=n0,top=P(top).tolist(),size=[w,h],layer=z,depth=float(depth))
    (CAM/'chips.json').write_text(json.dumps(archive,indent=1))
def main():
    board=Board()
    path0=BASE/'collision_controls.json'
    if not path0.exists():
        params=dict(centre=[0.,0.],scatter=1.,pale_king=[0.,0.],dark_king=[0.,0.])
        path0.write_text(json.dumps(params,indent=1))
    profile(board,json.loads(path0.read_text()))
    board.marked('collision')
if __name__=='__main__':main()
