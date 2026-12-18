"""Optical bench for the black-background exposure.
Project each surface point from the current eye to the physical datum.
The reflected ruling stays continuous over the crown and two moving rails.
"""
def reflected(t,width=6.67):
 p=node(t,'TexCoord',-4870,-1606);p.object=wheel
 xyz=p.outputs['Object']
 eye=node(t,'CombineXYZ',-4590,-2018);eye.label='Eye in assembly coordinates'
 # Re-use the pinhole calibration of the back-projection bed.
 for j in range(3):
  driver=eye.inputs[j].driver_add('default_value').driver
  driver.type='AVERAGE'
  var=driver.variables.new();var.type='TRANSFORMS'
  var.name='camera_in_table';dest=var.targets[0]
  dest.id=eye_mark;dest.transform_type='LOC_'+'XYZ'[j];dest.transform_space='TRANSFORM_SPACE'
 def vec(op,a,d,x,y):
  n=node(t,'VectorMath',x,y);n.operation=op
  wire(t,a,n.inputs[0]);wire(t,d,n.inputs[3 if op=='SCALE' else 1])
  return n.outputs[0]
 ray=vec('SUBTRACT',xyz,eye.outputs[0],-4221,-1939)
 dz=mathnode(t,'DIVIDE',sep(t,xyz,2,-4189,-1453),sep(t,ray,2,-3976,-1935),-3706,-1571)
 offset=vec('SCALE',ray,dz,-3456,-1883)
 hit=vec('SUBTRACT',xyz,offset,-3176,-1431)
 return ruling(t,hit,width,-2857,-1323)

def steel_line(tint,name,alpha,knee=1):
 m,t,out=shader(name,tint)
 depth=node(t,'LightPath',-1620,64).outputs['Transparent Depth']
 after=mathnode(t,'GREATER_THAN',depth,knee,-1136,-82)
 cover=mathnode(t,'SUBTRACT',1,mul(t,after,.995,-918,-92),-727,-40)
 lighting(m,t,mul(t,variable(t,alpha,'Exposed',-793,-371),cover,-301,-116))
 return m

def guide_glass(tint,name,op):
 m,t,out=shader(name,tint)
 hair=reflected(t,6.5)
 q=variable(t,signal(.014,.031,.016),'Reflection',-1020,-354)
 a=variable(t,signal(*op),'Transmission',-901,150)
 density=mathnode(t,'ADD',a,mul(t,hair,q,-666,-476),-373,-325)
 lighting(m,t,density)
 return m

def base_edges():
 section('09    Rear registration')
 # The base has a projecting white datum. It almost merges with the
 # tension wire from the primary angle, then clears it on the reverse.
 polished=steel_line('ffffff','Datum / burnish',signal(.26,.987,.992),3.25)
 fine(354.07,-.05,polished,primary,4.21,'Base / polished datum')
 rimline=steel_line('aea097','Datum / lower edge',signal(.091,.336,.555),1.35)
 fine(358.8,38.4,rimline,primary,1.65,'Base / lower baffle')
 # Only the wall of each amber coil is dyed. The sides and the open
 # channel have separate optical densities and a small chamfer.
 coil=animate_color('Coil / polished side','ab5833','eb6208','b19177')
 t=coil.node_tree
 back=node(t,'NewGeometry',-939,794).outputs['Backfacing']
 lighting(coil,t,mul(t,variable(t,signal(.11,.951,.118),'Depth'),mathnode(t,'SUBTRACT',1,mul(t,back,.999,-632,740),-381,484),36,312))
 lip=side_light('ddbc9e','Coil / glint',(.061,.126,.247))
 for rad,z,h in [(214.78,20.8,9.55),(216.22,38.,12.9)]:
  spin_mesh('Winding / edge',[(rad-.84,z),(rad,z+1.05),(rad,z+h-1.4,1),(rad-1.2,z+h)],[coil,lip],spindle,loop=False,n=224)
def panel_lights(t,vec,small):
 # A broad overhead softbox and a streak from either end of the table.
 # The azimuth is in assembly space, the long strip shifts on the reverse.
 x=mathnode(t,'SUBTRACT',.5,sep(t,vec,0,-3381,2160),-3144,2182)
 y=mathnode(t,'SUBTRACT',.5,sep(t,vec,1,-3381,1910),-3144,1939)
 a=mathnode(t,'ARCTAN2',y,x,-2918,2134)
 u=mathnode(t,'MULTIPLY_ADD',a,1/tau,-2675,2094);u.node.inputs[2].default_value=.5
 def lamp(stops,j):
  return mixlist(t,u,[(deg/360,g) for deg,g in stops],-2358,2642+j*418,'EASE')
 if not small:
  bank=lamp([(0,.32),(39,.208),(97,.033),(128,.089),(156,.591),(170,1.01),
             (198,.198),(223,.157),(250,.551),(272,.009),(296,.053),(332,.648),(360,.32)],0)
  side=lamp([(0,.331),(60,.188),(88,.031),(142,.096),(184,.71),(215,.552),
              (238,.896),(259,.494),(300,.019),(346,.351),(360,.331)],1)
  far=lamp([(0,.01),(35,.003),(62,.021),(84,.134),(122,.179),(170,.163),(210,.268),
             (246,.418),(273,.626),(295,.473),(325,.106),(352,.013),(360,.01)],2)
 else:
  bank=lamp([(0,.47),(45,.243),(107,.201),(165,.387),(219,.894),(246,.516),
             (290,.31),(336,.537),(360,.47)],0)
  side=bank
  far=lamp([(0,.11),(63,.191),(135,.126),(211,.096),(282,.064),(344,.021),(360,.11)],1)
 aim=variable(t,[(7439,0),(7511,0),(7530,.29),(7550,1)],'West lamp',-2222,2275)
 front=mix(t,aim,bank,side,-1829,2571)
 reverse=variable(t,change(0,1),'Reverse field',-1854,3040)
 far_light=variable(t,[(7553,.716),(7588,.704),(7610,.867),(7632,1.)],'Back light',-1923,3378)
 return mix(t,reverse,front,mul(t,far,far_light,-1619,3177),-1301,2884)

def side_light(tint,name,op):
 m,t,out=shader(name,tint)
 back=node(t,'NewGeometry',-1477,514).outputs['Backfacing']
 front=mathnode(t,'SUBTRACT',1,mul(t,back,.989,-993,376),-702,229)
 v=variable(t,signal(*op),'Depth',-918,-301)
 lighting(m,t,mul(t,v,front,-358,-12))
 return m
def darkbox():
 # A stepped, engraved strip under the crown. Light hits the milled
 # ridges side-on. The back of the same strip is black.
 section('09b    Machined edges')
 def profile(name,stops,coverage,col0='99918e',flutes=False):
  m,t,out=shader(name,col0)
  xyz=node(t,'TexCoord',-2547,281)
  phase=xyz.outputs['Generated']
  k=sep(t,phase,2,-2111,37)
  front=node(t,'NewGeometry',-2178,1398)
  tint=mixlist(t,k,stops,-1683,62,'EASE')
  incoming=front.outputs['Incoming'];normal=front.outputs['True Normal']
  dp=node(t,'VectorMath',-1487,1336);dp.operation='DOT_PRODUCT'
  wire(t,incoming,dp.inputs[0]);wire(t,normal,dp.inputs[1])
  face=mathnode(t,'GREATER_THAN',dp.outputs[1],.032,-1188,1382)
  if flutes:
   theta=mathnode(t,'ARCTAN2',sep(t,xyz.outputs['Object'],1,-2130,648),sep(t,xyz.outputs['Object'],0,-2130,972),-1848,855)
   g=mathnode(t,'SINE',mul(t,theta,214,-1511,901),0,-1260,909)
   ink=mathnode(t,'MAXIMUM',g,.0,-1042,844)
   strip=mul(t,ink,mixlist(t,k,[(0,0.),(.103,.0),(.311,.156),(.455,.039),(.532,.022),(.674,.211),(.878,.067),(.975,0.)],-1163,514),-775,684)
   tint=mix(t,strip,tint,col('bfbaba'),-544,570)
  v=variable(t,signal(*coverage),'Lamp',-748,1180)
  wire(t,tint,out)
  lighting(m,t,mul(t,face,v,-409,1198))
  return m
 stripes=profile('Chiselled film',[(0,'47474b'),(.098,'857d7a'),(.239,'373337'),(.349,'262123'),
       (.55,'0a080a'),(.659,'1f1d1e'),(.725,'27252a'),(.856,'080708'),(.94,'2c2827'),(1,'151212')],(.083,.17,.884),flutes=True)
 spin_mesh('Drive / knurled rim',[(362.3,67),(363.51,76),(365.2,97),(365.36,115.2),(363.2,126.6)],stripes,primary,n=348,loop=False)
 wrap=profile('Channel / follower',[(0,'473737'),(.078,'cfc8c0'),(.164,'6c605d'),(.326,'392829'),(.424,'654b3d'),(.493,'bba08b'),(.57,'493631'),(.714,'1a1616'),(.922,'080707'),(1,'171211')],(.058,.021,.861))
 spin_mesh('Follower / outer race',[(219.5,4),(221.3,14),(223.1,28),(225.6,41),(224.7,56),(226.8,69),(227.7,85),(228.,92.1)],wrap,spindle,loop=False,n=256)
 # Reflected skylight inside the well just below the amber insert.
 m,t,out=shader('Follower / internal rim','dfd1cd')
 n=node(t,'NewGeometry',-1487,426);q=sep(t,node(t,'TexCoord',-1508,-220).outputs['Generated'],2,-1278,-286)
 w=mixlist(t,q,[(0,.01),(.34,.131),(.54,.196),(.724,.74),(.9,.673),(1,.138)],-961,-263,'EASE')
 v=mul(t,w,n.outputs['Backfacing'],-551,85)
 lighting(m,t,mul(t,v,variable(t,signal(.8,.047,.75),'Rim',-455,-477),-219,-52))
 spin_mesh('Follower / bevel return',[(100,22),(108,41),(114,52),(119,59)],m,well,loop=False,n=172)
 # Suppress rear-wall doubling through the lightly tinted casing.
 m,t,out=shader('Follower / steep slope','473b38')
 v=variable(t,signal(.041,.074,.907),'Edge falloff')
 lighting(m,t,v)
 spin_mesh('Follower / inside wall',[(136,58),(136,86),(146,100)],m,spindle,n=184,loop=False)
 # A short, lower inner rail catches the lamp through the S opening.
 p=rail_path([(456.,-152,103),(463,-91,102),(461,-14,101),(431,63,101.8),(396,104,103.2),(329,137,104.6)])
 band=animate_color('Ribbon / inner bevel','a28275','ccb8a9','d8b2a4',signal(.01,.136,.342))
 stroke('Leader / return rail',[tuple(q) for q in p],band,2.55,p=wheel)
def contact_print():
 # Thin warm reflection in the channel and a white light over the bore.
 m,t,out=shader('Spool / enamel','b9a296')
 lighting(m,t,variable(t,signal(.034,.105,.011),'Shell'))
 spin_mesh('Follower / separator',[(213,11),(217,20),(219,27),(221,33),(219,39),(219,58),(220,65)],m,spindle,loop=False,n=195)
 fill=glass('e7d4ba',signal(.022,.086,.053),'Follower / flange')
 spin_mesh('Follower / lower return',[(120,-2),(171,5),(212,7),(217,20)],fill,spindle,n=176,loop=False)
 body=glass('bcb0a8',signal(.036,.022,.091),'Follower / milk glass')
 spin_mesh('Follower / translucent throat',[(81,-24),(92,-6),(103,11),(112,36),(121,61)],body,well,n=184,loop=False)
 # The exposed silver under the inner gate.
 m,t,out=shader('Bore / transmitted light','e8e3e0')
 g=reflected(t,6.75)
 q=variable(t,signal(.052,.112,.059),'Reflection')
 v=variable(t,signal(.001,.024,.011),'Absorption')
 density=mathnode(t,'ADD',mul(t,g,q,-596,-573),v,-342,-207)
 lighting(m,t,density)
 spin_mesh('Drive / translucent throat',[(218,42),(212,63),(214,98),(224,118)],m,primary,n=188,loop=False)
def wedge():
 # The top is sloping, but the foot turns on a horizontal bearing.
 # Lift the low end of the sidewall clear of the lower guide wire.
 for o in s.objects:
  if o.type!='MESH' or o.parent!=spindle:continue
  for v in o.data.vertices:
   x,y,z=v.co
   v.co.z+=max(y+18,0)*.128*(1.-smooth(z,7,94))
