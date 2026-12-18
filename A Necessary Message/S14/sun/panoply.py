"""Continuous outlines of the sunset traveller. The crown, collar, shoulder
pieces and boot greaves overlap, so there is a true underpainting. Coordinates
here use the unprojected drawing in traveller.py, before lens or light."""
from .thread import *
from .geometry import surface
BODY=D/'figure'
BODY.mkdir(exist_ok=True)
FOLD={
 'PaleLeg':'85.4,157 96,161 96.5,187 95.7,213 91,218 89.5,198 87,181',
 'BoundLeg':'98,163 107,166 104.8,202 102,216 97,215 97.9,195 97.5,180',
 'RidingBoot':'88,207.8 92.4,211 96.3,212.7 100.5,210.1 103,208.7 106.6,211 103.8,217 103,223.4 104.8,230 107.7,234.9 102,234.7 97,235.5 88,234.5 90.4,226.7 90.7,220.2',
 'Sleeve':'76,81 104,79 112,128 90,149 69,158 56,154.3 49,155.5 42.2,155 43,148.7 51.8,135.7 56,125.4 53,121 64,109.3',
 'Blade':'127,92 169,112 175.5,116.2 186,121.8 185.3,125.1 201,135.1 204.1,142.3 203.6,151.2 201.1,157.5 196.3,151.1 174.6,130.3 171.2,136.1 172.5,130.2 169,129.5 119,160.7 106,134',
 'Wing':'119,74 138,88.3 143.9,91.7 158,97.1 164.8,98.4 171,96.6 172.9,100.6 177,102.1 182.9,107.6 182.6,109.9 176.5,116.8 177.5,128.4 168,130 121,160 105,142 92,108',
 'Coat':'80.2,66 100,61.9 118.9,66.7 120,70 136.3,81.9 133.3,85.2 130.2,93 141.1,147 149,169.5 154.1,180.7 146,173.5 149.8,178 143,174 140,169 149.3,196.9 148.2,195.8 149.2,205.8 136.5,182.8 135.7,192 123.8,180.6 123.4,190.1 116.9,177.4 117.1,188.8 110,183.2 111.4,194.7 105.7,188.5 99.4,185.9 91,166.3 87.1,184.9 85.1,182.6 80.2,192.5 77.9,183.7 74.2,177.3 67,165.1 62.9,138 62.3,111.3 67.4,101 70.4,90.4 72.9,86 76.5,83.4 75.5,78.7 79,73.1 76,68.4',
 'Tail':'69.9,127 81.7,142 78.4,168.4 74.6,182.6 70,191.5 62.5,199.1 67.6,189.7 72.2,171.2 65,181.4 65.6,178.9 51,182.1 41.6,187 49,174.1 43.4,179.3 54.8,160.1 44.2,174.5 55.2,154.1',
 'Collar':'92,54 104,53 106,59 113,60.2 117.6,62.7 110.6,62.9 106,62.3 111.6,65.8 118,67.7 113,76 91,76 80,67.6 87,65.9 90.3,63.7 80.7,62.9 84.3,59.8 91.7,58.6',
 'Crown':'88.1,35.7 80.5,27.3 89.9,33.5 92.6,31.1 97.9,28.9 97.4,32.1 101,29 105.4,31.5 107.8,35.1 117.6,28.9 111.3,36.7 110.1,38.7 115.1,36.4 112.6,40 111.3,40.8 114.4,43.2 119.5,44.9 121,48.2 116,45.6 111.4,45.7 114.8,48.3 115.2,52.3 112.2,56.9 112.4,53.1 108.6,57.3 109.2,55.2 104,58.4 93.6,58.9 89.4,55.7 88.6,57.7 83,54.1 84.4,47.9 81,50.3 82.1,54.1 79.5,51 80.2,47 82,44.6 76.3,48 79.4,44 85.4,41.3 82.5,39.3 87,39.4 83.5,35.8',
}
LEVELS={'PaleLeg':7.,'BoundLeg':7.1,'RidingBoot':7.2,'Sleeve':7.3,'Blade':7.4,'Wing':7.5,'Coat':7.6,'Tail':7.7,'Collar':7.8,'Crown':7.9}
def vertices(label):
 return np.array([list(map(float,item.split(','))) for item in FOLD[label].split()])
def raster(v,s=4):
 a=np.zeros((H*s,W*s),'uint8')
 c.fillPoly(a,[np.int32(np.round((v+.5)*s-.5))],255,c.LINE_AA)
 return c.resize(a,(W,H),interpolation=c.INTER_AREA).astype('float32')*(1./255.)
def grid():
 yy,xx=np.indices((H,W),dtype='float32')
 return xx,yy
def strokes():
 pixels=aligned()
 sample=np.concatenate([pixels[18:35:2],pixels[37:48:3],pixels[97:124:3]])
 texture=np.percentile(sample,12,axis=0).astype('float32')
 x,y=grid()
 drawings={}
 for label in LEVELS:
  shape=raster(vertices(label))
  if label=='Crown':
   base=29.+14.*ease(y,58.,42.)
  elif label=='Collar':base=26.
  elif label=='RidingBoot':base=21.
  elif label in ['Sleeve','Blade','Wing']:base=27.
  elif label in ['PaleLeg','BoundLeg']:base=43.
  else:base=25.2-2.*ease(y,150.,185.)
  if label=='PaleLeg':
   shade=np.dstack([x*0.+48,x*0.+42,x*0.+48])
   shade+=np.clip(1.5*(x-93.),-7.,5.)[...,None]
  elif label=='BoundLeg':
   bands=ease(np.sin((x+y*.84-12.)*.52),-.8,.13)
   shade=np.dstack([x*0.+41,x*0.+40,x*0.+37])-bands[...,None]*10.
  else:
   shade=np.broadcast_to((np.asarray(base)[...,None]+np.float32([3.,0.,-1.])),texture.shape).copy()
   e=(texture-shade)
   shade+=np.clip(e,-5.,4.)*.94
  drawings[label]=(shade.astype('float32'),shape)
 return drawings
if __name__=='__main__':
 import json
 (D/'silhouette.json').write_text(json.dumps({k:vertices(k).tolist() for k in FOLD}),encoding='utf8')
 out=[]
 for k,(a,b) in strokes().items():
  im=u8(a*b[...,None]+np.float32([72.,121.,170.])*(1.-b[...,None]))
  c.putText(im,k,(8,19),0,.51,(255,255,255),1,c.LINE_AA)
  out.append(im)
 save(S/'panoply.jpg',np.vstack([np.hstack(out[j:j+5]) for j in [0,5]]))
