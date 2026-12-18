"""Local contact occlusion on the luminous end of the studio sweep.
Attenuation in camera rays complements the two softbox shadows."""
def footprint(x,y,length,width,angle,amount,name):
 stock,t,out=shader('Footprint / '+name,'241513')
 uv=node(t,'TexCoord',-1230,1).outputs['Generated']
 radial=node(t,'VectorMath',-1014,45);radial.operation='DISTANCE'
 wire(t,uv,radial.inputs[0]);radial.inputs[1].default_value=(.5,.5,.5)
 mask=mixlist(t,radial.outputs['Value'],[(0,amount),(.121,.914*amount),(.24,.619*amount),(.348,.207*amount),(.439,.026*amount),(.5,0)],-688,170,'EASE')
 lighting(stock,t,mask)
 o=tile(name,x,-y,length,width,stock,.029+.027*randomizer.random())
 o.rotation_euler.z=radians(angle)
 o.visible_shadow=False;o.visible_glossy=False;o.visible_diffuse=False
for x,y,angle in pills_floor:
 footprint(x+2,y,191,83,angle,.947,'Capsule • contact')
 footprint(x+32,y+11,214,201,angle*.54,.761,'Capsule • soft key')
 footprint(x+69,y+19,258,254,0,.498,'Capsule • window')
for x,y,r0 in [(1328,69,125),(1627,12,153)]:
 footprint(x+37,y+7,r0*3.5,r0*4.2,0,.857,'Jar • window')
 footprint(x+16,y,r0*2.64,r0*2.93,0,.86,'Jar • base')
footprint(1160,-177,723,148,-58,.88,'Jar • contact')
footprint(1196,-228,900,355,-54,.784,'Jar • cast')
footprint(1313,-407,421,216,-3,.615,'Jar • rim')
