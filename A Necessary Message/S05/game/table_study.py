"""A clean tabletop and depth studies from a small number of aligned
glimpses. The intermediate mosaic is never included in the playback.
Its individual pieces are later lifted onto their own pivots.
"""
from table_fit import *
HOME=MATS/'table'
HOME.mkdir(parents=True,exist_ok=True)
XMIN,YMIN=-1050,-141
WW,HH=3296,1358
def atlas_xy(point):
    return P(point)-P([XMIN,YMIN])
def paint(width,height,f,dx=0.,dy=0.,cells=11.):
    h,w=round(height/cells),round(width/cells)
    y,x=np.indices((h,w),np.float32)
    xy=np.stack(((x+.5)*width/w-.5+dx,(y+.5)*height/h-.5+dy),axis=2)
    q=f(xy)
    return c.resize(q,(width,height),interpolation=c.INTER_CUBIC)
def study():
    board=np.zeros((HH,WW,3),np.uint8)
    best=np.zeros((HH,WW),np.float32)
    sample=np.zeros((HH,WW),np.uint16)
    total=np.zeros((HH,WW),np.float32)
    light=np.zeros((HH,WW,3),np.float32)
    for n,f,erased in guide_frames(BOARD_KEYS):
        # In the first turn the active plane wraps outside the aperture.
        # Leave margin behind it to permit re-framing.
        corners=global_points(n,P([[0.,0.],[0.,816.],[1920.,0.],[1920.,816.]]))
        x0,y0=np.maximum(np.floor(atlas_xy(corners.min(0))).astype(int)-24,0)
        x1,y1=np.minimum(np.ceil(atlas_xy(corners.max(0))).astype(int)+24,[WW,HH])
        crop=np.s_[y0:y1,x0:x1]
        uv=paint(x1-x0,y1-y0,lambda p: screen_points(n,p),x0+XMIN,y0+YMIN)
        def warp_picture(q):
            return c.remap(q,uv,None,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
        clear=1.-spread(erased,3)
        lit=warp_picture(f)
        b,g,r=c.split(lit)
        weight=warp_picture(clear)
        x=uv[:,:,0]
        y=uv[:,:,1]
        falloff=unit((1.-((x-960.)/960.)**2)*(1.-((y-408.)/408.)**2))
        inside=.21+.67*falloff
        # The centre turn is sharpest, while the fast pan is soft.
        power=.37 if n==2016 else .66 if n==2018 else 1.
        weight*=inside*power
        weight*=1.-.49*smooth((166.-y)/123.)
        weight*=1.-.16*smooth((g.astype(np.float32)-211.)/27.)
        select=(weight>best[crop])&(x>=0.)&(x<=1919.)&(y>=0.)&(y<=815.)
        # Feather neighbouring observations in the glassy upper band.
        # A smooth selection hides the edge of moving letter mattes.
        smooth0=blur(weight,8.)
        rank=weight*(.12+smooth0)**1.24
        rank*=np.maximum(.0001,weight)**1.28
        rank*=np.float32((x>=0.)&(x<=1919.)&(y>=0.)&(y<=815.))
        total[crop]+=rank
        light[crop]+=rank[:,:,None]*lit
        board[crop][select]=lit[select]
        best[crop][select]=weight[select]
        sample[crop][select]=n
        print(n,round(float(select.mean()),3),flush=True)
    # Infill unobserved edge cells using neighbouring stone colours.
    known=np.float32(best>.0001)
    x,y=coords(HH,WW)
    rough=np.maximum(smooth((311.-(y+YMIN))/114.),smooth((-(x+XMIN)+32.)/118.))
    rough*=unit(total/.0006)
    light/=np.maximum(.00001,total[:,:,None])
    board=u8(board+(light-board)*rough[:,:,None])
    save(WORK/'table_stitched.png',board)
    fill0=diffuse(board,known)
    fill0=u8(fill0)
    factor=blur(known,2.65)
    loose=board.astype(np.float32)
    loose[known<.01]=fill0[known<.01]
    save(WORK/'table_mosaic.png',u8(loose))
    save(WORK/'table_visit.png',u8((sample.astype(np.float32)-2012.)*3.8))
    save(WORK/'table_valid.png',u8(known*255.))
    a=u8(loose*1.33+9.)
    for x in range(-1000,2201,100):
        for y in range(-100,1201,100):
            u,v=x-XMIN,y-YMIN
            c.drawMarker(a,(u,v),(113,149,169),c.MARKER_CROSS,9,1)
            if y in (0,400,800,1100):c.putText(a,str(x),(u-18,v-8),c.FONT_HERSHEY_SIMPLEX,.45,(132,199,221),1,c.LINE_AA)
            if x%500==0:c.putText(a,str(y),(u+4,v+14),c.FONT_HERSHEY_SIMPLEX,.45,(178,174,157),1,c.LINE_AA)
    save(WORK/'grid_table.jpg',a)
if __name__=='__main__':study()
