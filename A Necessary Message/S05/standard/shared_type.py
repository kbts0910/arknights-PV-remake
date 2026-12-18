"""Isolate the three shared lyrics in full-frame coordinates at F1716."""
from Studio.source import *
D=ROOT/'S05/standard'
R=D/'review'
TYPE=D/'type'
def make(rgb,a,grain=0):
 rng=np.random.default_rng(438)
 out=np.zeros((*a.shape,4),np.uint8)
 out[:,:,:3]=u8(np.float32(rgb)+grain*rng.normal(size=(*a.shape,1)))
 out[:,:,3]=u8(255*unit(a))
 return out
def letter(im,black,size=31,limit=150):
 y=.72*im[:,:,1].astype('float32')+.28*im[:,:,0]
 k=c.getStructuringElement(c.MORPH_ELLIPSE,(size,size))
 top=c.morphologyEx(c.GaussianBlur(y,(3,3),.7),c.MORPH_CLOSE,k)
 a=unit((top-y)/np.maximum(top-black,15))
 if not limit:return unit((a-.12)*1.14)
 q,l,s,_=c.connectedComponentsWithStats((a>.44).astype('uint8'))
 pick=np.array([False]+[s[i,4]>limit for i in range(1,q)])
 shape=c.dilate(pick[l].astype('uint8'),np.ones((5,5),np.uint8))
 a=unit((a-.052)*1.15)
 return shape*a
def build():
 frames=dict(grab([1715,1716],False))
 the=letter(frames[1715][424:628,96:469],25)
 prev=letter(frames[1716][690:894,96:469],30)
 the[:,:190]=prev[:,:190]
 word=letter(frames[1716][690:894,1048:1376],21)
 cap=letter(frames[1716][507:579,1248:1594],31,7,None)
 yy,xx=np.indices(cap.shape)
 cap[((yy<4)|((yy>23)&(yy<42))|(yy>61))|((yy<30)&(((xx>220)&(xx<253))|(xx>321)))|((yy>30)&((xx>147)&(xx<256)))]=0
 save(TYPE/'SkyThe.png',make((31.,25.,22.),the,1.1))
 save(TYPE/'SkyWord.png',make((20.,17.,16.),word,1.02))
 save(TYPE/'SkyCaption.png',make((33.,28.,27.),cap,3.8))
 save(R/'SkyAlpha.jpg',u8(255*np.vstack([the,c.copyMakeBorder(word,0,0,0,45,0),c.copyMakeBorder(cap,0,0,0,27,0)])))
if __name__=='__main__':build()
