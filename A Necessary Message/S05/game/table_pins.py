"""Screen-space controls for the public-facing chessmen. Each centre
is the point halfway between the base and crown in the F2050 camera.
"""
from table_study import *
# Name, x, y, approximate span, height, look, preferred view.
PAWNS=[
 ('ebony_far',-418,181,75,101,'shade',2020),
 ('dusk_pawn',-103,260,75,104,'shade',2023),
 ('falling_left',-274,355,78,107,'shade',2024),
 ('shadow_left',-403,492,75,106,'shade',2020),
 ('fillet',-106,567,75,107,'shade',2027),
 ('crest',-24,7,69,89,'warm',2066),
 ('white_left',170,230,75,99,'warm',2050),
 ('black_guard',495,58,69,93,'dark',2050),
 ('black_near',447,285,73,102,'dark',2075),
 ('white_far',916,12,69,95,'warm',2075),
 ('black_back',908,166,69,100,'dark',2075),
 ('white_back',1456,189,76,103,'warm',2066),
 ('white_king_side',1442,434,81,103,'warm',2050),
 ('black_right',1615,502,81,104,'dark',2050),
 ('rook',953,466,94,166,'rook',2050),
 ('black_rook',948,602,88,107,'dark',2040),
 ('fallen',1273,538,129,72,'fallen',2050),
 ('lower_left',312,741,82,109,'warm',2035),
 ('lower_center',643,750,84,110,'warm',2040),
 ('bottom_shadow',-439,899,85,107,'shade',2017),
 ('bottom_sepia',315,1017,89,111,'shade',2016),
 ('bottom_gold',647,1029,86,111,'shade',2016),
 ('bottom_cream',1019,1049,91,110,'warm',2016)]
CHECK=[2016,2018,2020,2025,2030,2035,2040,2050,2065,2075]
def views():
    rows=[[] for _ in PAWNS]
    data=[]
    for n,f in grab(CHECK,crop=False):
        img=f[132:948]
        for i,(label,x,y,w,h,kind,key) in enumerate(PAWNS):
            u,v=screen_points(n,P([x,y]))
            dw,dh=142,179
            q=c.getRectSubPix(img,(dw,dh),(float(u),float(v)))
            if u<0 or u>=1920 or v<0 or v>816:q[:]=0
            q=u8(q.astype(np.float32)*1.32+5.)
            c.drawMarker(q,(dw//2,dh//2),(68,143,139),c.MARKER_CROSS,7,1)
            title=f'{i} / {n}'
            c.putText(q,title,(3,18),c.FONT_HERSHEY_SIMPLEX,.41,(120,202,215),1,c.LINE_AA)
            rows[i].append(q)
            data.append([i,n,u,v])
    for i in range(0,len(rows),8):
        save(WORK/f'pawns_{i}.jpg',np.vstack([np.hstack(row) for row in rows[i:i+8]]))
    np.savetxt(CAM/'pawns_centres.csv',np.asarray(data),fmt='%.3f',delimiter=',')
if __name__=='__main__':views()
