"""Clear stage, in the second illumination pass only."""
def fibreglass(rad,h,seed):
 m,t,out=shader('Plexiglass / return')
 uv=node(t,'TexCoord',-2140,110).outputs['Generated']
 # The printed edge is returned on the underside of the cover.
 noise=node(t,'TexNoise',-1890,150);wire(t,uv,noise.inputs[0]);noise.inputs['Scale'].default_value=5;noise.inputs['Detail'].default_value=4.2
 forward=node(t,'TexCoord',-1922,-436).outputs['Window']
 x=sep(t,forward,0,-1684,-468);y=sep(t,forward,1,-1692,-758)
 d=mathnode(t,'MULTIPLY',x,15.2,-1377,-568)
 e=mathnode(t,'MULTIPLY',y,8.66,-1377,-805)
 f=mathnode(t,'ADD',d,e,-1122,-605)
 q=mathnode(t,'ADD',f,variable(t,[(7444,5),(7510,6.1),(7552,7.4),(7656,9.5)],'Pan',-994,-1010),-899,-606)
 axis=mathnode(t,'SINE',q,0,-684,-622)
 shine=mixlist(t,axis,[(0,.125),(.44,.26),(.64,.13),(.92,.78),(1,.85)],-475,-652)
 clouds=mixlist(t,noise.outputs[0],[(.13,.087),(.46,.35),(.52,.821),(.70,.574),(.798,.15)],-1398,203)
 cover=mathnode(t,'MULTIPLY',shine,clouds,-170,-323)
 a=mathnode(t,'MULTIPLY',cover,variable(t,optical_switch(.204,.056,.045),'Irradiance',-477,-303),86,-306)
 wire(t,col('f4e8e4'),out)
 lighting(m,t,a)
 return m
for j,(mount,r0,r1,z0,z1) in enumerate([(wheel,214,370,-29,48),(spindle,148,222,-54,39)]):
 diffuse=fibreglass(r0,z0,j)
 annulus('Return bank',r0+3,r1-2,z1+3,z1+11,diffuse,mount,3)
 annulus('Wall / double refraction',r0-1,r0+2,z0,z1,diffuse,mount)
 annulus('Wall / underside',r1-7,r1-4,z0,z1+4,diffuse,mount)
 for k,rad0 in enumerate((r0,r0+15,r1-8,r1)):
  fine(rad0,z0,glass('dbcfc6',.03),mount,3.5,'Return / cold edge')
  fine(rad0,z0+14,glass('dbd6d1',.017),mount,2.4,'Return / warm edge')
 for k in range(7):
  start=(-75+j*120+72*k)%360
  rad=r0+13+(r1-r0-32)*((k*.347)%1.)
  strip('Ghost / polished annulus',rad,rad+randomizer.uniform(6,22),z1+14+k*.65,z1+14.41+k*.65,start,start+randomizer.uniform(9,45),diffuse,mount,41)
fine(161,39,rimlight,spindle,1.9)
fine(154,32,glass('d9c8aa',.04),spindle,5.1)
fine(104,-73,glass('d9cabc',.133),spindle,6.3)
annulus('Inner glass rail',83,139,-104,-86,glass('695953',.72),spindle)
annulus('Amber rim reflection',182,224,-48,-32,glass('f5dec8',.06),spindle)
annulus('Damped guide',209,221,-24,-13,glass('a49189',.051),wheel)
# The inner sleeve is open in the centre. Followed rays see the base grid.
for p,rad,h,offset in [(wheel,212,71,-29),(spindle,132,81,-60)]:
 for i in range(3):
  a=glass('e1cec4',.003+i*.004)
  annulus('Injection mark',rad-5+i*4,rad-2+i*4,offset+7*i,offset+h-13*i,a,p)
 plate0=glass('ecdacf',.052)
 for i in range(3):
  q=rad+8+i*4
  fine(q,offset+2,plate0,p,3.42)
# The outer cap has two textures at 2.5 degree pitch: glossy grain and a shadow.
for a0,a1 in [(-166,-9),(19,100),(130,177)]:
 cuts=[];marks=[]
 for n in range(a0,a1,2):
  u,v=cos(radians(n)),sin(radians(n))
  cuts.append([(u*367,-v*367,-3),(u*367,-v*367,46)])
  marks.append([(u*367-v*4,-v*367-u*4,5),(u*367-v*4,-v*367-u*4,43)])
 strokes('Rib',cuts,glass('090502',.251),7,0,wheel,detail=0)
 strokes('Light',marks,glass('dfd4cc',.037),6,0,wheel,detail=0)
def grid_echo(main,opacity):
 m,t,out=shader('Calibration card • refraction')
 ctrl=node(t,'TexCoord',-1690,60);ctrl.object=grid
 xyz=ctrl.outputs['Object']
 distance=[]
 for j in (0,1):
  u=sep(t,xyz,j,-1434,400-j*381)
  a=mathnode(t,'MULTIPLY',u,pi/(69.65 if main else 68.8),-1200,470-j*393)
  k=mathnode(t,'SINE',a,0,-985,379-j*430)
  distance.append(mathnode(t,'ABSOLUTE',k,0,-768,428-j*451))
 wire(t,col('ddd8d6'),out)
 line=mathnode(t,'MINIMUM',*distance,-555,305)
 blur=mixlist(t,line,[(0,1.),(.1,.91),(.165,.33),(.268,0),(1,0)],-333,250)
 a=mathnode(t,'MULTIPLY',blur,variable(t,opacity,'Projected return',-336,-218),114,-116)
 lighting(m,t,a);return m
clear_top=grid_echo(True,optical_switch(.105,.012,0))
inside=grid_echo(False,optical_switch(.142,.104,0))
annulus('Grid / upper plastic',231,359,56,56.2,clear_top,wheel)
annulus('Grid / inner lips',184,232,-19,-18,inside,wheel)
disc('Grid / bore',0,0,116,inside,-42,spindle,segments=127)
annulus('Grid / outer lip',136,224,47,47.15,grid_echo(False,optical_switch(.032,.027,0)),spindle)
# A partly opaque leading edge covers the far side of the winding.
for rad0,rad1,basez,q in [(315,368,59,wheel),(184,222,48,spindle)]:
 mm,t0,out0=shader('Rear occlusion','171419')
 coords=node(t0,'TexCoord',-1531,99);coords.object=pivot
 yaxis=sep(t0,coords.outputs['Object'],1,-1288,35)
 if q==spindle:
  local=node(t0,'TexCoord',-1420,900);local.object=spindle
  direction=node(t0,'VectorTransform',-1145,1020);direction.vector_type='VECTOR';direction.convert_from='OBJECT';direction.convert_to='WORLD'
  wire(t0,local.outputs['Object'],direction.inputs[0])
  yaxis=sep(t0,direction.outputs[0],1,-888,420)
 level=mathnode(t0,'MULTIPLY',yaxis,.031 if q==wheel else .068,-619,25,True)
 a0=mathnode(t0,'MULTIPLY',level,variable(t0,optical_switch(.51,.54,.0),'Return',-650,-264),-312,15)
 lighting(mm,t0,a0)
 annulus('Shade / spindle',rad0,rad1,basez,basez+.21,mm,q)
# A narrow transfer streak runs along the action side of the outer reel.
strip('Registration',361,373,-26,11,-47,0,coloranim('Window',optical_switch('803513','863d1e','3f2925')),wheel)
strip('Registration / return',356,373,-18,0,-42,-11,lining,wheel)
# Mask the virtual screen at the bottom aperture with the inset black plug.
disc('Base plug',0,0,108,'040306',-115,spindle,segments=120)
annulus('Clearance',73,84,-105,-96,glass('958574',.16),spindle)
fine(75,-108,glass('f0d4c1',.61),spindle,1.67)
fine(105,-89,glass('ead1b1',.137),spindle,4.1)
fine(231,-107,rimlight,spindle,2.02)
fine(375,-91,rimlight,wheel,1.88)
for angle in (61,209):
 strip('Clear sleeve / slanted return',133,157,24,35,angle,angle+72,glass('0f0a09',.64),spindle)
for z0 in (-60,-25,11):
 annulus('Oil film',202,232,z0,z0+7,glass('c5ad9f',optical_switch(.195,.044,.127)),spindle)
