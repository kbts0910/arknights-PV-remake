"""A travelling amber key and a second ribbon of cooler reflected light.

The lighting controls below describe the two lobes in arc length order.
One set of controls is shared by the entire roll and repeats as each
sleeve turns over. Custom object colour holds the transverse normal and
two dimmers. No animated texture maps.
"""
# Each light position carries two soft lobes of rotation, both for the
# central incident value and the gradient across the case. A half turn
# exposes the same pair of lights again.
walk=read('film/studio.json')
def roll_key(o,u,n,rear):
 o.pass_index=2 if rear else 1
 q=u*members
 ring=walk+[[members,*walk[0][1:]]]
 a,z=next((x,y) for x,y in zip(ring,ring[1:]) if x[0]<=q<y[0])
 factor=ramp(q,a[0],z[0])
 co=[lerp(x,y,factor) for x,y in zip(a[1:],z[1:])]
 def lobe(c,rho):
  mean,p,q,r,s=c
  return mean+p*cos(rho)+q*sin(rho)+r*cos(2*rho)+s*sin(2*rho)
 for i in range(-8,92):
  frame=5410+6.25*i
  rho=i*.1*pi
  main=lobe(co[:5],rho)+3.
  slope=lobe(co[5:],rho)
  if frame<5416:
   # A strip of light follows the glass while the crane is still moving.
   def trough(at,fall):
    return max(0.,1.-abs(q-at)/fall)
   gain=1-smooth(frame,5399,5416)
   main+=gain*(-12*trough(104,10)-7*trough(17,12)+31*trough(65,16)+13*trough(119,18)+11*trough(1,14)+2.)
   slope+=gain*(-41*trough(105,11)+33*trough(76,16)+15*trough(134,15))
  key(o,'color',frame,(.5-.5*n.x,.5-.5*n.y,(main-64)/192,(slope+110)/220))
def studio_key(m,t,g,edge,weight,out):
 # Read the light controller at each actual mesh, so editing the roll
 # or the light curves recomputes the highlights in the 3D view.
 info=node(t,'ObjectInfo',-2290,-1581)
 cvect=node(t,'VectorMath',-1871,-1732);cvect.operation='MULTIPLY_ADD'
 wire(t,info.outputs['Color'],cvect.inputs[0])
 cvect.inputs[1].default_value=(2.,2.,0.);cvect.inputs[2].default_value=(-1.,-1.,0.)
 relative=node(t,'VectorMath',-1875,-1341);relative.operation='SUBTRACT'
 wire(t,g.outputs['Position'],relative.inputs[0]);wire(t,info.outputs['Location'],relative.inputs[1])
 cross=node(t,'VectorMath',-1618,-1424);cross.operation='DOT_PRODUCT'
 wire(t,relative.outputs[0],cross.inputs[0]);wire(t,cvect.outputs[0],cross.inputs[1])
 base=sep(t,info.outputs['Color'],2,-1530,-1726)
 falloff=mathnode(t,'SUBTRACT',info.outputs['Alpha'],.5,-1351,-2021)
 offset=mathnode(t,'MULTIPLY',falloff,220./(192*47),-1094,-2018)
 gain=mathnode(t,'MULTIPLY_ADD',offset,cross.outputs['Value'],-897,-1750,True)
 wire(t,base,gain.node.inputs[2])
 tint=mixlist(t,gain,[(0,'492f3e'),(.26,'7b6668'),(.5,'a7928a'),(.65,'c8b4a2'),(.77,'ded1bb'),(.98,'fffeef')],-603,-1452)
 # A little of the rough laminate remains under the soft reflected key.
 lighting_edge=mathnode(t,'MULTIPLY',weight,.395,-443,-1112)
 # Reflection off the upper lip changes sign as the roll turns. Keep
 # the clear faces open, so the other side of the binding is visible.
 z=sep(t,relative.outputs[0],2,-1236,-871)
 key=mixlist(t,z,[(-41,'fffef2'),(-12,'fffbeb'),(0,'fae0ca'),(14,'ab8e7e'),(30,'5d4240'),(46,'796644')],-947,-872)
 brushed=mix(t,.088,tint,key,-479,-824)
 pearl=mix(t,lighting_edge,brushed,col('fffdef'),-202,-1447)
 white=mix(t,.096,pearl,edge,71,-1402)
 mixlight=variable(t,[(5314,0),(5346,.016),(5370,.123),(5381,.445),(5391,.768),(5401,.934),(5410,.971)],'Broad studio strip',-442,756)
 exposed=mix(t,mixlight,edge,white,387,583)
 wire(t,exposed,out)
 rear=mathnode(t,'GREATER_THAN',info.outputs['Object Index'],1.5,-725,-2264)
 hold=variable(t,[(5345,1.),(5351,.714),(5360,.662),(5369,.66),(5377,.51),(5389,.295),(5397,.125),(5420,.075)],'Rear bank • depth haze',-1162,-2385)
 shade=mathnode(t,'MULTIPLY',rear,hold,-455,-2340)
 strength=mathnode(t,'SUBTRACT',1.,shade,-233,-2313)
 transmission=variable(t,[(5176,.848),(5230,.863),(5242,.731),(5264,.77),(5287,.874),(5295,.962),(5310,.959),(5322,.873),(5335,.762),(5348,.707),(5361,.867),(5379,.628),(5388,.581),(5410,.583)],'Transmission',-121,-2034)
 lighting(m,t,mathnode(t,'MULTIPLY',transmission,strength,531,-968))
