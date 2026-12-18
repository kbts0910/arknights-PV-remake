"""Frame-exact subtitle cue list and the two persistent corner marks."""
clear()
s.cycles.pixel_filter_type='BOX'
if scene_name=='dialogue':
 section('01    Dialogue   /   Noto Sans SC 500')
 s['view_frame']=2460
 for code,file in [('Profile','Visit-ProfileSC'),('Incident','Visit-IncidentSC')]:
  faces[code]=b.data.fonts.load(str(root/f'assets/private/{file}.ttf'))
 for a,end,kind,txt in CUES:
  italic=kind=='i'
  bio=1818<=a<5167
  face='Profile' if bio else 'Incident' if kind=='b' else 'Chinese'
  o=typeset(txt,face,white,shear=.18 if italic else 0,center=True)
  sx=68.48+(.4 if 1818<=a<=2328 else .335 if bio or 6636<=a<7446 else 0)
  o.scale=(sx,68.48,1)
  x=967.34+(.43 if bio else 0)+(2.96 if a==4705 else 0) if a<6636 else 959.77
  y=1044.125 if bio else 1044.875 if a<6636 else 1046.19 if a<7446 else 1045.96
  o.location=(x,-y,0)
  o['in']=a;o['out']=end
  from timeline import DAMAGE
  for frame,(start,dx,dy,u,v) in DAMAGE.items():
   if start!=a:continue
   if frame-1 not in DAMAGE:
    key(o,'location',frame-1,(x,-y,0));key(o,'scale',frame-1,(sx,68.48,1))
   key(o,'location',frame,(x+dx,-y-dy-9.42*(v-1),0))
   key(o,'scale',frame,(sx*u,68.48*v,1))
  if a==7446:show(o,(7439,7439),(7445,7446),(7448,end))
  else:show(o,(a,end))
  tag(a,txt[:21])
 # The live VSE strip uses a soft pure-alpha black halo around the type.
 s.use_nodes=True
 t=s.node_tree;t.nodes.clear()
 def comp(k,x,y):
  n=t.nodes.new('CompositorNode'+k);n.location=(x,y);return n
 src=comp('RLayers',-980,200)
 alpha=src.outputs['Alpha']
 def calc(op,a,v,x,y):
  m=comp('Math',x,y);m.operation=op;m.use_clamp=True
  wire(t,a,m.inputs[0]);wire(t,v,m.inputs[1]);return m.outputs[0]
 halo=comp('Blur',-770,-240);halo.filter_type='GAUSS';halo.size_x=halo.size_y=8
 wire(t,alpha,halo.inputs[0]);density=calc('MULTIPLY',halo.outputs[0],1.427,-550,-260)
 shade=calc('POWER',density,.841,-330,-260);opacity=calc('POWER',alpha,.866,-330,170)
 shadow=comp('SetAlpha',-80,-120);shadow.mode='REPLACE_ALPHA'
 shadow.inputs[0].default_value=(0,0,0,1);wire(t,shade,shadow.inputs[1])
 caption=comp('SetAlpha',-80,170);caption.mode='APPLY'
 caption.inputs[0].default_value=(1,1,1,1);wire(t,opacity,caption.inputs[1])
 over=comp('AlphaOver',165,180);wire(t,shadow.outputs[0],over.inputs[1]);wire(t,caption.outputs[0],over.inputs[2])
 wire(t,over.outputs[0],comp('Composite',430,180).inputs[0])
else:
 section('01    System marks')
 s['view_frame']=1200
 # Three independent line returns. The same camera tracks the loss and
 # recovery of the OS, the black interface and the final lock-out.
 slide=[236,221,189,149,119,97,80,67,56,47,39,32,26,22,17,14,11,8,6,4,3,2,1,0]
 tail=[320,274,246,216,185,152,127,108,92,79,68,59,51,44,38,33,28,24,20,17,14,11,9,7,6,4,3,2,1,1,0]
 parts=[[('brand',61,121,266,35,'')],[('thin',60,166,267,14,'SYNTHESIZE INFORMATION')],
        [('thin',60,191,188,27,'ANALYSIS'),('heavy',272,191,54,27,'OS')],
        [('thin',1583,954,126,13.5,'POWERED BY'),('heavy',1716,954,104,13.5,'RHINE LAB')],[]]
 for j,section_lines in enumerate(parts):
  mat,t,sock=shader('System ink / line '+str(j+1))
  for f,c in [(1025,'030403'),(6139,'030403'),(6140,'fbfbfb')]:key(sock,'default_value',f,col(c))
  p=group('Return / '+str(j+1),p=hud)
  levels=[(1025,1),(1488,1),(1489,0),(1500,0),(1501,.48),(1817,.48),(1818,1),(5173,1),(5209,0)]
  for start in (5461,6145,7663):
   y0=3.1 if start>7000 else 0
   dt=[0,2,4,0,0][j]
   if start==6145:levels.extend([(6139,1),(6140,0)])
   if start==7663:levels.extend([(6628,1),(6635,.08),(6636,0)])
   t0=start+dt
   levels.extend([(t0-1,0),(t0,.25),(t0+3,1)])
   positions=slide if j<3 else tail if j==3 else [0]
   key(p,'location',start-1,(0,y0,0))
   for m,x in enumerate(positions):key(p,'location',t0+m,(x,y0,0))
  levels.extend([(7823,1),(7824,[.19,.34,.79,.24,.24][j]),(7825,0)])
  amount=variable(t,levels,'Exposure')
  if j==3:
   u=sep(t,node(t,'TexCoord',-1505,580).outputs['Window'],0,-1231,649)
   w=mathnode(t,'LESS_THAN',u,1821/1920,-980,691)
   amount=mathnode(t,'MULTIPLY',w,amount,-98,405)
  lighting(mat,t,amount)
  for k,x,y,w,h,txt in section_lines:
   letters(k,x,y,w,h,[(lo,hi)],mat,txt,p,7,spacing=int(y==954))
  if j==4:rect('Terminal',p,1848,959,25,6,mat,7)
