"""Dry-brushed and acid-etched external surfaces of the ink tank."""
section('07    Ferrule / grain')
def brush(label,img,c,op,neg,mode=1):
 m,t,out=shader(label,c)
 v=node(t,'TexCoord',-1740,130).outputs['Generated']
 layer=image(t,'film/surfaces/'+img+'.png',v,-1460,190).outputs[0]
 density=flip(t,op,neg,-691,142)
 a=mathnode(t,'MULTIPLY',density,layer,-465,65)
 if mode==2:
  h=sep(t,v,1,-1240,-234)
  grad=mixlist(t,h,[(0,.04),(.07,.27),(.38,.095),(.61,.12),(.77,.98),(.91,.46),(1,.01)],-974,-234)
  a=mathnode(t,'MULTIPLY',a,grad,-180,-100)
 lighting(m,t,a)
 return m
def flint():
 m,t,out=shader('Paper / cold white')
 u=node(t,'TexCoord',-1640,0).outputs['Generated']
 v=sep(t,u,0,-1430,150);fac=sep(t,u,1,-1390,-280)
 a=mixlist(t,v,[(0,.323),(.08,.186),(.16,.014),(.26,.004),(.41,.009),(.71,.001),(.93,.004),(1,.105)],-942,267)
 d=mixlist(t,fac,[(0,.55),(.03,.456),(.14,.21),(.38,.069),(.56,.016),(.79,.001),(1,0)],-930,-57)
 g=mathnode(t,'MULTIPLY',a,d,-542,122)
 wire(t,flip(t,col('abc7d9'),col('ffffff')),out);lighting(m,t,g)
 return m
clearcoat=brush('Dry brush','dry','fff9f5',.75,.006)
plate('Back card / scumble',0,-10,770,776,clearcoat,-650,field)
plate('Crosshatch',0,-10,770,776,brush('Brush through','dry','ffffff',.003,.089,2),876,field)
salts=brush('Silver salts','foam','fefcff',.009,.55)
plate('Sweat',0,-37,304,910,salts,878,field)
plate('Sweat • top',134,-87,364,502,brush('Salts on dark','foam','ffffff',.008,.47),879,field)
plate('Dry streaks',0,-4,770,770,brush('Runs','etching','ffffff',.014,1.),883,field)
plate('Backscatter',0,-27,770,832,flint(),884,field)
def pattern():
 m,t,out=shader('Embossed resin','fff5f8')
 v=node(t,'TexCoord',-1410,223).outputs['Generated']
 u=sep(t,v,0,-1200,-170);n=node(t,'TexWhiteNoise',-1150,320);wire(t,v,n.inputs[0])
 d=mathnode(t,'POWER',n.outputs['Value'],5,-889,250)
 k=mixlist(t,u,[(0,.38),(.41,.17),(.72,.16),(1,.91)],-886,-110)
 power=flip(t,.027,.119,-546,51)
 a=mathnode(t,'MULTIPLY',power,mathnode(t,'MULTIPLY',k,d,-545,344),-308,72)
 lighting(m,t,a);return m
plate('Chalk halo',0,144,770,745,pattern(),896,field)
for j in range(3):
 a=group('Crescent',210-j*5,456+j*3,902+j,field)
 a.rotation_euler.z=-.17
 pts=[(i*5,137*(1-((i-42)/100)**2)+sin(i*.26)*3) for i in range(123)]
 stroke('Wipe',pts,glass('fff7f6',[(7298,.006),(7299,.51),(7300,.51),(7301,.006),(7306,.006),(7307,.47)]),2.2,a.location.z*.001,a)
section('08    Offsets • linear')
for x,y,window0 in [(1418.5,319.5,[(7329,7333),(7344,7373)]),(1422.5,805.5,[(7331,7334)]),(480.5,848.5,[(7335,7339),(7344,7373)]),(472.5,305.5,[(7339,7342)])]:
 show(tile('Gate marker',x,y,25,25,'ffffff',1520),*window0)
cut=group('Scribe',481,846,1523)
cut.rotation_euler.z=radians(29.62)
o=plate('Scratch • black',0,-2,1080,4,'181818',1,cut)
for f,t0 in [(7336,.001),(7337,.16),(7339,.47),(7341,.81),(7343,1)]:size(o,f,t0,1,1)
show(o,(7337,7373))
