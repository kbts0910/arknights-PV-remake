"""Three pairs of translucent leaves, each held by a bevelled ferrule."""
section('06    Registration fingers')
def pin_face(tag,density,bright=False):
 if night:density=.137 if bright else .041
 m,t,out=shader(tag,'837c79')
 n=node(t,'NewGeometry',-1470,260)
 v=node(t,'VectorMath',-1220,430);v.operation='DOT_PRODUCT'
 wire(t,n.outputs['Normal'],v.inputs[0]);v.inputs[1].default_value=(-.65,.612,.464)
 slope=mathnode(t,'ABSOLUTE',v.outputs[1],0,-994,255)
 face=mixlist(t,slope,[(0,'514d4e'),(.32,'70696a'),(.62,'887f7e'),(.71,'c9c1ba'),(.767,'7f7978'),(.979,'a39d9a')] if bright else [(0,'554f51'),(.37,'847d7e'),(.69,'5a5253'),(.91,'a49d99'),(1,'605a5c')],-719,345,'EASE')
 wire(t,face,out)
 lighting(m,t,variable(t,[(1025,density*.89),(1088,density*.85),(1110,density*.92),(1136,density)],'Cover'))
 return m
steel=pin_face('Index / matte steel',.69,True)
pin_film=pin_face('Index / laminate',.278)
spark=glass('fdf8f2',[(1025,.594),(1056,.473),(1120,.27)],'Index / polished edge')
edge=glass('554d51',[(1025,.487),(1053,.486),(1060,.566),(1120,.618)],'Index / cut edge')
def blade(p,j):
 # The two sheets are slightly skewed. Their changing overlap makes the
 # triangular silhouettes when viewed through the cover from the front.
 def axis(z):
  return (-.049*(z-178), -7-.031*(z-178))
 heights=(-18,-11,121,162,206,287,347,351)
 depths=(4,7.4,8.2,8.5,8.3,4.67,1.92,.67)
 vs=[];fs=[];lead=[];back=[]
 for i,(z,h) in enumerate(zip(heights,depths)):
  xx,yy=axis(z)
  xx+=j*(7 if z<196 else lerp(7,.95,(z-196)/155))
  yy+=j*(6 if z<196 else lerp(6,.4,(z-196)/155))
  lead.append((xx-3,yy-h,z));back.append((xx+3,yy+h,z))
  for x,y in [(-3,-h),(-6,-h*.5),(2,h),(6,h*.33)]:
   vs.append((xx+x,-(yy+y),z))
  if i>0:
   for k in range(4):fs.append((i*4+k-4,i*4+(k+1)%4-4,i*4+(k+1)%4,i*4+k))
 fs.extend([(0,1,2,3),(31,30,29,28)])
 mesh('Sight / left' if j<0 else 'Sight / right',vs,fs,pin_film,p)
 stroke('Sight / edge',lead,edge,1.64,p=p)
 stroke('Sight / edge',back,edge,1.23,p=p)
 stroke('Sight / highlight',[(xx+2,yy+2,z) for xx,yy,z in lead],spark,1.57,p=p)
def pawl(x,y,q,i):
 p=group('Index '+str(i),x,y,0,wheel)
 p.scale=(q,q,q)
 blade(p,-1);blade(p,1)
 clamp=group('Ferrule',0,0,186,p)
 clamp.rotation_euler=(radians(4.5),radians(-4.21),radians(-32.3))
 block('Clamp / receptor',0,0,47,22,34,steel,0,clamp,4.6,3)
 block('Clamp / flange',0,0,47.5,23,6.1,pin_film,-7.7,clamp,2.2,4)
 block('Clamp / glass',-9.6,-2.2,27,32,12,steel,13.6,clamp,3.6,4)
 block('Clamp / cut',0,.1,27,13,6,edge,18.6,clamp,1.6,3)
 stroke('Catch light',[(-21,12,16),(21,12,16),(24,9,11)],spark,1.7,p=clamp)
 visibility(p,(lo,hi))
for i,(x,y,q) in enumerate([(-478,-131.6,1),(-524.5,127.8,1),(-396.3,172.1,1.372)]):
 pawl(x,y,q,i+1)
for yy,z,ww in [(74,79,89),(156,88,112)]:
 block('Pawl tongue',-359,yy,ww,5,16,pin_film,z,wheel,2.4,3)
 stroke('Pawl bevel',[(-359-ww/2,yy,z-7),(-370-ww/2,yy,z+7),(-326,yy,z+7)],edge,1.4,p=wheel)
