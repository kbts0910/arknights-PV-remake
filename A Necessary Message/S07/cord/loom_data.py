"""Pack unwrapped ink plates for the 3D deformation scene.
The support files are generated from the spline controls and the dye bank."""
from .pigments import *
LOOM=D/'loom'
def bake():
 result=dict(timeline=[[int(n),float(offset(n)),phase(n)] for n in range(2690,2870)],
             strips={},exposure=[int(n) for n in book()['time']])
 for name in STATIONS:
  controls=np.load(BANK/(name+'.npz'))
  frames=controls['frames']
  weights=[]
  for n in range(2690,2870):
   a,b,m=interval(name,n)
   weights.append([plates()[name].index(a),plates()[name].index(b),m])
  # Each wash is a separate tile with four texels of gutter.
  w=size(name);h=NORM
  shrink=np.sqrt(len(plates()[name])*(h+8)/(w+8))
  cols=max(1,round(shrink));rows=math.ceil(len(plates()[name])/cols)
  sheet=np.zeros((rows*(h+8),cols*(w+8),3),np.uint8)
  for i,n in enumerate(plates()[name]):
   y,x=divmod(i,cols);x*=w+8;y*=h+8
   sheet[y:y+h+8,x:x+w+8]=c.copyMakeBorder(dry(name,n),4,4,4,4,c.BORDER_REPLICATE)
  result['strips'][name]=dict(frames=[int(i) for i in frames],poses=weights,size=[w,h],tiles=[cols,rows])
  print(name,len(frames),sheet.shape,flush=True)
  save(LOOM/(name+'.png'),sheet)
 (LOOM/'score.json').write_text(json.dumps(result,indent=None),encoding='utf8')
if __name__=='__main__':bake()
