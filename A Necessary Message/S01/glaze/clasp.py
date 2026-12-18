"""Lapel, worn silver, lake pigment, and the left hand tree. Local strokes
only. The wind-tossed hair geometry and distant ink are strictly excluded."""
from .drape import *
from S01.coat.separate import pathmap
# Three body-edge points and the foot of the right fold. The surrounding
# ink is reserved for the loose lock and the independent dry brush.
SHAPE={
446:(959,1137,1112,1066),449:(943,1147,1113,1060),452:(944,1125,1118,1058),
456:(907,1151,1125,1089),459:(924,1151,1131,1089),462:(905,1138,1119,1072),
465:(952,1133,1116,1081),468:(877,1107,1108,1063),471:(903,1103,1094,1059),
474:(891,1123,1102,1059),477:(907,1160,1135,1091),481:(877,1127,1120,1078),
484:(960,1161,1133,1092),487:(940,1130,1113,1070),490:(967,1144,1110,1061),
493:(918,1116,1100,1074),496:(937,1114,1115,1063),499:(919,1140,1109,1062)}
def draw_lapel(st,t,end,pic):
 x0,x1,x2,x3=SHAPE[t]
 x=X[:,:1210];y=Y[:,:1210]
 b,g,r=c.split(pic[:,:1210].astype('float32'))
 distance=np.interp(y,[0,172,311,449,560],[x0,x1,x2,x3+1,x3-5]).astype('float32')-x
 rng=np.random.default_rng(202635+t)
 dust=rng.standard_normal(g.shape,dtype='float32')
 vl=unit((x-767.-y*.115)/62.)*unit((distance+24.)/33.)
 # Hard exclusion of the swept lock. No shared parent or sky texture.
 keep=np.ones_like(x)
 hair=pathmap(t)
 keep[:,900:]=1.-unit(c.dilate(hair,np.ones((7,7),'uint8'))[:,:310]*7.)
 if t in cape.gusts:
  ink=cape.get(f'separate/gust_{t}')[:,:,3].astype('float32')/255.
  keep[:,900:]*=1.-unit(c.dilate(ink,np.ones((5,5),'uint8'))[:,:310]*4.)
 vl*=keep
 vl*=unit((214.-g)/55.)
 # Irregular lift at the outer seam. It gradually changes to a dry edge.
 amount=.95 if t<465 else .82
 if t in (465,471,477,484,490,496):amount=.35
 chroma=unit((c.GaussianBlur(r-g,(5,5),1.1)+1.)/7.)
 collar=unit((x-815.)/32.)*unit((357.-y)/46.)*chroma
 g=np.maximum(0.,g*.884+c.GaussianBlur(g,(5,5),.87)*.116+dust*.56)
 dye=palette(g,t,.4*dust)
 lak=c.merge((g+np.clip(c.GaussianBlur(b-g,(5,5),1.35),-26,19),g,g+np.clip(c.GaussianBlur(r-g,(5,5),1.26),0.,96.)))
 # The blue lining, pale fasteners and red pigment can be graded separately.
 rivet=unit((g-73.)/36.)*unit((x-942.)/44.)*unit((y-121.)/31.)
 for j,(lab,field,im) in enumerate([('Velvet',vl*amount,dye),('Silver',vl*rivet,dye),('Lake',vl*collar,lak)]):
  rgba=u8(np.dstack([im,255*field]))
  crop(st,f'D11_{lab}_{t}',rgba,40.+j*.1,t,end)
def draw_trunk(st,t,end,pic):
 # The left branch changes drawing and cross-section on held frames.
 # Remove the moving arm and strokes, then re-ink bark on unbleached paper.
 x=X[:,:481];y=Y[:,:481]
 g=pic[:,:,1].astype('float32')
 coat,spin=mark(t,g,st)
 g=g[:,:481]
 wash=unit((478.-x)/45.)*unit((494.-y)/45.)
 wood=wash*unit((.93-coat[:,:481])*1.6)
 if t in SPIN:wood*=1.-spin[:,:481]
 if t==446:wood*=unit((x-270.)/42.)
 rng=np.random.default_rng(58962+t)
 d=rng.standard_normal(g.shape,dtype='float32')
 v=unit((222.-g+.7*d)/148.)
 v*=wood*unit((222.-g)/8.)
 colour=palette(np.minimum(g,73.+d*3.),t,.32*d)
 crop(st,f'D12_Bark_{t}',u8(np.dstack((colour,v*255))),36.6,t,end)
 if t==446:
  q=unit((316.-x)/42.)*unit((241.-y)/57.)
  crop(st,'D12_ToeFade_446',u8(np.dstack((colour,255.*q*unit((222.-g)/148.)))),36.62,t,end)
def main():
 st=Stack(T,446,499,256,(W,H))
 times=sorted(EDGE)
 for n,(t,pic) in enumerate(grab(times)):
  end=times[n+1] if n+1<len(times) else 500
  draw_lapel(st,t,end,pic)
  draw_trunk(st,t,end,pic)
  print(t,len(st.layers),flush=True)
 st.dump('details.json')
if __name__=='__main__':main()
