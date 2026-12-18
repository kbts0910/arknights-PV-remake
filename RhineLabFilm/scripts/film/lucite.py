"""Dark-field studio. Each casting has a separate illumination and
transmission curve. The screen is black except for the graticule.
"""
def graded(name,a,c,opacity=1,early=None):
 # (neutral pigment, flat, tilted, reverse). Coverage here is per
 # interface, so each wall transmits through its neighbours.
 stock={
 'Turned silver':('fffdf8',.881,.912,.927),
 'Cut edge':('fceedd',.071,.158,.089),
 'Casting / bevel':('938989',.019,.032,.012),
 'Polycarbonate / back':('826968',.026,.044,.039),
 'Polycarbonate / backing':('493f40',.028,.082,.018),
 'Polycarbonate / wall':('746f72',.031,.055,.026),
 'Bore / throat':('524b4b',.09,.13,.08),
 'Bore / bevel':('817672',.054,.095,.067),
 'Bore / collar':('655e5c',.071,.141,.084),
 'Soft reflection':('fffaf7',.0016,.004,.0012),
 'Edge scatter':('fff3ef',.014,.043,.012),
 'Shellac / carriage':('c0977a',.066,.069,.043),
 'Grip / light':('e4dbd8',.009,.043,.004),
 'Return / clutch':('b0a9a8',.017,.117,.041),
 'Clamp / clear resin':('bfb8b6',.018,.035,.007),
 'Bushing / bevel':('a59791',.174,.231,.123),
 'Bushing / polished':('dfd4c9',.106,.085,.067),
 'Base / graphite':('544642',.129,.188,.131),
 'Floating bushing':('c4b9ad',.201,.192,.104),
 'Base lip':('e6d7d4',.075,.025,.021),
 'Lower baffle / reflective':('c5b2b8',.056,.069,.034),
 'Drive / stop':('d3cdcd',.044,.017,.489),
 'Magnetic stop':('dbcac4',.343,.279,.247),
 'Outer casing / gloss':('a49c9c',.042,.059,.014),
 'Shoulder / glossy':('a69b96',.025,.031,.017),
 'Coils / reflection':('c5aa9e',.025,.037,.013),
 'Ribbon / cast':('dacec7',.002,.012,.006),
 'Ribbon / side':('968d88',.004,.076,.012),
 'Ribbon / edge':('fdfbff',.923,.96,.973),
 'Ribbon / matte':('a69d96',.005,.009,.003),
 'Tension cord / binder':('e6dedd',.06,.186,.109),
 'Tension cord / steel':('fffafa',.628,.798,.809),
 'Amber / undercut':('8b3810',.89,.97,.105),
 'Amber / lit edge':('f0a565',.484,.681,.089)}
 if name not in stock:raise ValueError('no dark-field density assigned to '+name)
 tint,a0,a1,a2=stock[name]
 if name=='Drive / stop':return glass(tint,change(.008,.267),name)
 if name=='Tension cord / steel':return steel_line(tint,name,signal(a0,a1,a2),.51)
 if name=='Tension cord / binder':return steel_line(tint,name,signal(.04,.092,.045),1.05)
 if name in ('Bore / bevel','Bore / collar','Polycarbonate / wall'):return guide_glass(tint,name,(a0,a1,a2))
 if name=='Ribbon / cast':return guide_glass(tint,name,(a0,a1,a2))
 if name=='Magnetic stop':return steel_line(tint,name,signal(.084,.051,.047),.64)
 if name=='Cut edge':return steel_line(tint,name,signal(a0,a1,a2),.5)
 if name=='Turned silver':return steel_line(tint,name,signal(a0,a1,a2),.89)
 return glass(tint,signal(a0,a1,a2),name)
def tinted_insert(name):
 colors={
 'Crescent':('cf691b','bd5e12','ea8c4a'),
 'Amber / supply':('c17a37','bc4f0a','e6782b'),
 'Amber / bevel':('f3a153','c5642f','d99351'),
 'Amber / winding':('d36d21','e87320','d47832'),
 'Copper / coil':('834123','e26917','974a1f')}
 alpha={
 'Crescent':(.884,.96,.94),'Amber / supply':(.971,.835,.192),
 'Amber / bevel':(.79,.686,.092),'Amber / winding':(1.,1.,1.),
 'Copper / coil':(.025,.011,.0016)}
 c0,c1,c2=colors[name]
 m,t,out=shader(name,c1)
 shade=keypaint(t,[(7439,c0),(7451,c0),(7483,c1),*change(c1,c2)],-1761,463,'Light through amber')
 n=node(t,'NewGeometry',-1994,73)
 slope=mathnode(t,'ABSOLUTE',sep(t,n.outputs['True Normal'],2,-1716,159),0,-1454,190)
 tint=mixlist(t,slope,[(0,.617),(.24,.72),(.493,.839),(.712,.941),(.87,1.),(1,1.06)],-1140,111)
 v=node(t,'VectorMath',-820,341);v.operation='SCALE';wire(t,shade,v.inputs[0]);wire(t,tint,v.inputs[3])
 ink=v.outputs[0]
 if name=='Amber / winding':
  a=sep(t,node(t,'TexCoord',-1510,-533).outputs['Generated'],0,-1179,-565)
  keylight=mixlist(t,a,[(0,.015),(.139,.008),(.5,.0),(.85,.039),(1,.097)],-851,-359,'EASE')
  ink=mix(t,keylight,ink,col('fdb67d'),-153,423)
 wire(t,ink,out)
 if alpha[name]!=(1,1,1):lighting(m,t,variable(t,signal(*alpha[name]),'Dyed film'))
 return m
def well_lining():
 m,t,out=shader('Sleeve / taper','916652')
 co=node(t,'TexCoord',-1860,0).outputs['Generated']
 q=sep(t,co,2,-1538,78)
 shade=mixlist(t,q,[(0,'e8dedd'),(.048,'685d59'),(.13,'463b37'),(.183,'53413c'),
     (.379,'271e1c'),(.458,'bf9d87'),(.527,'251b17'),(.718,'251c1a'),(.925,'9f8a72'),(1,'f9cbaa')],-1129,337)
 wire(t,shade,out)
 line=reflected(t,6.82)
 wire(t,mix(t,mul(t,line,.18,-364,-546),shade,col('fdf7f7'),145,213),out)
 lighting(m,t,mixlist(t,q,[(0,.31),(.152,.11),(.38,.32),(.498,.41),(.693,.19),(.979,.398)],-911,-88))
 return m
def smoke_roof(name,small):
 m,t,out=shader(name,'988783')
 co=node(t,'TexCoord',-2499,239)
 vec=co.outputs['Generated']
 t0=node(t,'VectorMath',-2222,384);t0.operation='MULTIPLY';t0.inputs[1].default_value=(1.,1.,0.)
 wire(t,vec,t0.inputs[0])
 d=node(t,'VectorMath',-1975,378);d.operation='DISTANCE';wire(t,t0.outputs[0],d.inputs[0]);d.inputs[1].default_value=(.5,.5,0)
 a=d.outputs[1]
 if small:palette=[(0,'c6a58d'),(.32,'b79581'),(.353,'826b5f'),(.381,'71534b'),(.413,'987b69'),(.452,'78635b'),(.485,'b8a289'),(.495,'635350'),(.5,'c6b7a1')]
 else:palette=[(0,'887a77'),(.331,'a99895'),(.355,'837875'),(.387,'655756'),(.426,'736864'),(.458,'8c807d'),(.473,'998c85'),(.485,'6c6162'),(.499,'aea5a0')]
 tone=mixlist(t,a,palette,-1702,425,'EASE')
 # Two reflected panels travel in camera space. The fixed grating can
 # also be seen in the underside of the roof at a grazing incidence.
 origin=node(t,'ObjectInfo',-2259,1092).outputs['Location']
 geometry=node(t,'NewGeometry',-2541,1552)
 sub=node(t,'VectorMath',-1981,1324);sub.operation='SUBTRACT'
 wire(t,geometry.outputs['Position'],sub.inputs[0]);wire(t,origin,sub.inputs[1])
 axis=node(t,'VectorMath',-1729,1262);axis.operation='NORMALIZE';wire(t,sub.outputs[0],axis.inputs[0])
 proj=node(t,'VectorMath',-1453,1352);proj.operation='DOT_PRODUCT';wire(t,axis.outputs[0],proj.inputs[0])
 proj.inputs[1].default_value=(-.893,.367,-.143)
 mask=mathnode(t,'MULTIPLY_ADD',proj.outputs[1],.5,-1211,1284)
 mask.node.inputs[2].default_value=.5
 lamp=mixlist(t,mask,[(0,.076),(.135,.118),(.324,.0),(.453,.115),(.646,.174),(.788,.36),(.835,.117),(.93,.041),(1,.144)],-946,1330,'EASE')
 texture=node(t,'TexNoise',-1868,-14);wire(t,vec,texture.inputs[0])
 texture.inputs['Scale'].default_value=7.52;texture.inputs['Detail'].default_value=6.5
 texture.inputs['Distortion'].default_value=.26;texture.inputs['Roughness'].default_value=.573
 cloud=mixlist(t,texture.outputs['Fac'],[(.07,.147),(.347,.221),(.421,.897),(.507,.126),(.618,.931),(.803,.281)],-1587,-35,'EASE')
 depth=panel_lights(t,vec,small)
 fres=mathnode(t,'ADD',mul(t,lamp,cloud,-844,1367),.018,-534,1477)
 mottling=mathnode(t,'MULTIPLY_ADD',cloud,.109,-754,2117);mottling.node.inputs[2].default_value=.926
 lamp=mathnode(t,'ADD',mul(t,mottling,depth,-527,2117),fres,-256,1693)
 ratio=mathnode(t,'ADD',mul(t,lamp,1.54,-47,1681),.11,156,1574)
 q=node(t,'VectorMath',-249,1053);q.operation='SCALE';wire(t,tone,q.inputs[0]);wire(t,ratio,q.inputs[3])
 tone=mix(t,mul(t,lamp,.556 if small else .519,115,896),q.outputs[0],col('fdfefd'),358,895)
 line=reflected(t,6.49)
 # This grating stays locked to the frame of the table; it is not a
 # photographed reflection. The back and the top line up differently.
 on=variable(t,signal(.019,.238 if not small else .199,.079 if not small else .172),'Reflected lines',-929,-938)
 wire(t,mix(t,mul(t,line,on,-773,-837),tone,col('faf5ee'),-214,362),out)
 v=variable(t,signal(.232,.395,.134) if small else signal(.013,.477,.28),'Transmission',-596,-312)
 coverage=mix(t,variable(t,change(0,1),'Black backing',151,-613),v,((.53 if small else .864),)*3+(1.,),406,-498)
 if small:
  backlight=variable(t,[(7439,.58),(7447,.58),(7448,.797),(7457,.601),(7470,.616),(7486,.723),(7525,.701),(7526,.239),(7529,.239),(7530,.619),(7546,.484),*change(.474,.239)[4:]],'Exposure',297,1343)
 else:
  backlight=variable(t,[(7439,.422),(7451,.425),(7463,.225),(7473,.512),(7486,.747),(7525,.756),
     (7526,.463),(7529,.463),(7530,.665),(7545,.578),(7552,.594),(7553,.468),(7560,.468),(7561,.588),
     (7562,.453),(7582,.458),(7583,.582),(7584,.467)],'Exposure',297,1343)
 src=out.links[0].from_socket
 back=node(t,'VectorMath',553,656);back.operation='SCALE';wire(t,src,back.inputs[0]);wire(t,backlight,back.inputs[3])
 wire(t,back.outputs[0],out)
 lighting(m,t,coverage)
 return m
