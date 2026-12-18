"""A single physical top-to-bottom slit over the bust, pins and label.
Progress is normalized in local sheet space, not minutes or screen height.
"""
travel=[
 (2784,[0,.132,.253,.367,.471,.565,.647,.719,.784,.843,.891,.938,.974,1,1.064]),
 (3435,[0,.041,.148,.266,.379,.483,.579,.661,.735,.797,.854,.907,.951,.992,1.06]),
 (3879,[0,.044,.127,.24,.336,.445,.547,.634,.718,.791,.855,.914,.964,1.01,1.08]),
 (4452,[0,.092,.218,.251,.277,.313,.355,.401,.447,.501,.561,.633,.714,.806,.907,1.027,1.16])]
start0,levels=travel[idx]
m,t,out=shader('Scanner • '+subject,'ffffff')
v=node(t,'TexCoord',-1750,156).outputs['Generated']
y0=sep(t,v,1,-1487,247)
beam=variable(t,[(start0+i,.992-j) for i,j in enumerate(levels)],'Reveal',-1490,-65)
signed=mathnode(t,'SUBTRACT',y0,beam,-1278,6)
above=mathnode(t,'LESS_THAN',signed,0.,-875,-610)
reach=mathnode(t,'ABSOLUTE',signed,0,-1083,-125)
rim=mathnode(t,'SUBTRACT',1,mathnode(t,'MULTIPLY',reach,58,-910,-311),-723,-178,True)
base=image(t,'film/surfaces/ice.png',v,-1145,835).outputs[0]
color0=mix(t,.122,base,col('bee6ee'),-752,711)

# Lines of the sensor survive a few frames on the exposed portion.
interval=mathnode(t,'MULTIPLY',y0,2*pi*ph/4.64,-1028,318)
stripe=mathnode(t,'SINE',interval,0,-810,248)
dye=mathnode(t,'MULTIPLY_ADD',stripe,.075,-559,194)
dye.node.inputs[2].default_value=.128
k=variable(t,[(start0,1),(start0+12,.89),(start0+20,.34),(start0+37,0)],'Afterimage',-734,-43)
film=mathnode(t,'MULTIPLY_ADD',stripe,.08,-393,846)
film.node.inputs[2].default_value=1.
energy_rgb=node(t,'VectorMath',-55,744);energy_rgb.operation='SCALE'
wire(t,color0,energy_rgb.inputs[0]);wire(t,film,energy_rgb.inputs[3])
color=mix(t,rim,energy_rgb.outputs[0],col('fffff9'),183,550)
wire(t,color,out)
after=mathnode(t,'MULTIPLY',dye,k,-274,199)
cover=mathnode(t,'MAXIMUM',above,after,-72,-359)
gain=mathnode(t,'MAXIMUM',cover,mathnode(t,'MULTIPLY',rim,.835,-462,-169),219,-152)
lighting(m,t,gain)
appear(plate('Print head / common gate',0,0,pw,ph,m,34,photo),reveal0-1,start0+37)
