"""Four live lines of print, a distressed black foil and a bevelled wordmark.
No letter shapes are drawn into the jacket texture.
"""
for k in ['Stamp','Catalog']:
 faces[k]=b.data.fonts.load(str(root/'assets/private'/('Visit-'+k+'.otf')))
 faces[k].name='Novecento • '+k
def stamp_reflection(inset=False):
 # Multiple soft boxes in a polished edge. Use a local normal so the latent
 # impression catches the light both in the carriage and on the work table.
 m,t,out=shader('Raised type / enamel','dccfc1')
 g=node(t,'NewGeometry',-2393,248)
 n=node(t,'VectorTransform',-2188,150);n.vector_type='NORMAL';n.convert_from='WORLD';n.convert_to='OBJECT'
 wire(t,g.outputs['Normal'],n.inputs[0])
 a=node(t,'VectorMath',-1957,200);a.operation='DOT_PRODUCT'
 wire(t,n.outputs[0],a.inputs[0]);a.inputs[1].default_value=(.65,.72,.235)
 # Bright spots on the perpendicular edge, broken by uneven foil thickness.
 coords=node(t,'TexCoord',-2387,-301)
 v=node(t,'VectorMath',-2177,-300);v.operation='MULTIPLY'
 wire(t,coords.outputs['Generated'],v.inputs[0]);v.inputs[1].default_value=(10,.83,.156)
 tex=node(t,'TexNoise',-1927,-293);wire(t,v.outputs[0],tex.inputs[0])
 tex.inputs['Scale'].default_value=7.48;tex.inputs['Detail'].default_value=1.58
 d=mathnode(t,'MULTIPLY',a.outputs[1],.48,-1713,268)
 d=mathnode(t,'ADD',d,.5,-1524,291)
 v=mathnode(t,'SUBTRACT',tex.outputs[0],.5,-1626,-253)
 d=mathnode(t,'ADD',d,mathnode(t,'MULTIPLY',v,.209,-1390,-161),-1163,187)
# Angular trough to either side of the polished face.
 vz=mathnode(t,'ABSOLUTE',sep(t,n.outputs[0],2,-1659,798),0,-1466,800)
 bands=mixlist(t,d,[(0,'735036'),(.105,'67411f'),(.18,'f5d6b7'),(.228,'614534'),(.348,'564032'),(.41,'fbf8f3'),(.472,'704c33'),(.533,'936844'),(.614,'b9a296'),(.647,'6a482a'),(.761,'fffdfb'),(.807,'785537'),(.928,'4f391f'),(1,'826244')],-883,297,'EASE')
 steep=mixlist(t,vz,[(0,.21),(.32,.008),(.76,.025),(.926,.065),(.962,.04),(.976,.14),(1,1)],-835,840,'EASE')
 sheen=mixlist(t,d,[( .03,'89694c'),(.146,'faf7f5'),(.245,'d2b391'),(.45,'efeff3'),(.492,'ffffff'),(.545,'ded2cc'),(.614,'d9cdbf'),(.694,'d0bdab'),(.909,'f9ead8'),(1,'fffbf9')],-814,-143,'EASE')
 nw=sep(t,n.outputs[0],1,-1693,-715)
 dirx=sep(t,n.outputs[0],0,-1793,-922)
 sgn=mathnode(t,'ADD',nw,mathnode(t,'MULTIPLY',dirx,-.19,-1483,-950),-1308,-668)
 edge=mixlist(t,sgn,[(0.,'8d735c'),(.21,'c3a58d'),(.32,'d6c1ae'),(.57,'ffdaca'),(.75,'fffaf8'),(.926,'fff9fc'),(1,'b09686')],-860,-637,'EASE')
 if not inset:
  reflect=mix(t,.064,bands,edge,-523,380)
  reflect=mix(t,.327,reflect,col('6b462d'),-313,428)
  light=mix(t,steep,reflect,sheen,-96,379)
  glint=mathnode(t,'MULTIPLY',mathnode(t,'SUBTRACT',tex.outputs[0],.546,-503,-191),8.4,-301,-190,True)
  glint=mathnode(t,'MULTIPLY',glint,mathnode(t,'SUBTRACT',.81,nw,-487,-438,True),-60,-197,True)
  light=mix(t,glint,light,col('ffffff'),37,332)
 else:
  dark=mix(t,.336,bands,col('523a21'),-551,378)
  light=mix(t,steep,dark,col('ddcfc0'),-229,353)
 wire(t,fade_ink(t,light),out)
 return m
word=typeset('RHINE LAB,LLC.','PrintBold',stamp_reflection())
for fmt,delta in zip(word.data.body_format,[1,4,-1,2,-1,4,0,1,3,-4,0,0,4,0]):fmt.kerning=delta
b.context.view_layer.update()
place(word,panel,0,0,0,563.6,56.16)
word.location=(230.5+word.location.y,-529.56-word.location.x,14.3)
word.rotation_euler.z=-pi/2
word.scale.z=word.scale.y
word.data.bevel_depth=.0306;word.data.bevel_resolution=5;word.data.extrude=.0011
word.data.offset=-.0196
# Refraction through the sheet produces a second impression below the
# lettering. Propagate edits, sidebearings and bevels, including the comma.
def echo_type(o):
 g,add,a,z=geometry_group('Enamel / reverse impression')
 link=g.links.new
 join=add('GeometryNodeJoinGeometry',273,73)
 off=add('GeometryNodeTransform',-152,-221)
 off.inputs['Translation'].default_value=(-.0725,.0615,-.134)
 mat=add('GeometryNodeSetMaterial',-430,-189)
 mat.inputs['Material'].default_value=stamp_reflection(True)
 link(a.outputs[0],mat.inputs[0]);link(mat.outputs[0],off.inputs[0]);link(off.outputs[0],join.inputs[0])
 # A narrower specular edge is picked up between the two faces.
 coat=add('GeometryNodeSetMaterial',-430,-443)
 coat.inputs['Material'].default_value=screen('f6e9de','f7ece2')
 glint=add('GeometryNodeTransform',-154,-545)
 glint.inputs['Translation'].default_value=(-.024,.023,-.0719)
 link(a.outputs[0],coat.inputs[0]);link(coat.outputs[0],glint.inputs[0])
 link(glint.outputs[0],join.inputs[0])
 link(a.outputs[0],join.inputs[0]);link(join.outputs[0],z.inputs[0])
 o.modifiers.new('Reflection inside sheet','NODES').node_group=g
echo_type(word)
def foil():
 m,t,out=shader('Die label / flecked graphite','272827')
 v=node(t,'TexCoord',-1555,250).outputs['Generated']
 u=sep(t,v,0,-1152,550)
 a=node(t,'VectorMath',-1357,110);a.operation='MULTIPLY'
 wire(t,v,a.inputs[0]);a.inputs[1].default_value=(4.84,1,.3)
 cloud=node(t,'TexNoise',-1130,40);wire(t,a.outputs[0],cloud.inputs[0])
 cloud.inputs['Scale'].default_value=4.683;cloud.inputs['Detail'].default_value=3.8
 h=mathnode(t,'ADD',u,cloud.outputs[0],-878,202)
 br=mathnode(t,'MULTIPLY',h,.59,-680,221)
 ink=mixlist(t,br,[(0,'222728'),(.573,'242526'),(.672,'272321'),(.695,'665953'),(.726,'ffeeda'),(.748,'201e1d'),(.849,'dacdc5'),(.937,'fff8f3')],-398,220)
 wire(t,fade_ink(t,ink),out)
 return m
# Paper. The die-cut frame crosses it and the coating, but not the type.
plate('Label / background',319.8,232.0,276.2,118.54,screen('eae5e2','e9e4df'),3.94,register)
plate('Label / cut seal',512.8,244.9,77.2,16.49,foil(),4.3,register)
for i in (0,1,2):
 x=554.6+10.9*i
 ink=screen('b6aba2') if i==2 else screen('e2d7c9')
 poly('Foil / scratch',[(x,245.6),(x+2,245.6),(x+5.4,254.3),(x+3.6,254.3)],ink,4.53,register)
for y,c,w in [(287.55,'635a54',.927),(340,'76655b',.842),(343.2,'897971',1)]:
 tool('Rule',[(330.9,y),(590.9,y)],c,w,4.91,register)
for txt,font,x,y,w,h,c,c0 in [
 ('RHINE LAB, LLC.','Stamp',329.4,244.83,174.59,18.42,'282521','362d27'),
 ('INTERNAL DATABASE','PrintNormal',329.6,270.46,124.05,9.43,'a99c92','b1a49c'),
 ('NO.001','Catalog',331.33,298.79,117.1,28.49,'605753','615654'),
 ('INFO','Stamp',534.42,267.1,54.59,15.57,'302721','362d27')]:
 t0=text(txt,x,y,w,h,screen(c,c0),5.32,register,font)
 if font=='Stamp':t0.data.bevel_depth=.0046;t0.data.bevel_resolution=1
logo('Label / power',560.13,312.83,53.91,screen('584f4d','625852'),5,register,thick=28.7)
for j in range(6):disc('Register mark',539+j*9,335,.44,screen('897568'),4.85,register)
