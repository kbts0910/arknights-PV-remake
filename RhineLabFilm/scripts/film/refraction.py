"""Secondary reflections from the inclined windows and the rim springs.
Specular bands belong to the mouldings, including the interruption where
the guide enters the drum. The two bores remain unobstructed at every tilt.
"""
section('08b   Window / internal reflection')
def coat(c,q,late=.0,tag='Glass / inside glint'):
 return glass(c,[(1025,q),(1091,q),(1100,q*.917),(1110,q*.628),(1115,q*.473),(1120,q*.27),(1133,late)],tag)
glare=coat('fff9f2',.737,.073)
grey=coat('6b6467',.492,.045)
shine_ring=coat('f2ede8',.618,.062)
cream=coat('eee7df',.104,.023)
gap=coat('5c5659',.314,.018)
def glintset(p,collection0):
 for rr,height,mt,w,a0,a1 in collection0:
  fine(rr,height,mt,p,w,'Stray light',a0,a1)
# The thin internal reflection passes behind the amber crescent.
return_glow=group('Return / displacement',10.28,6.37,0,primary)
def reflection():
 m,t,out=shader('Glass / meniscus','746b6f')
 v=node(t,'TexCoord',-1599,74).outputs['Generated']
 n=node(t,'VectorMath',-1343,172);n.operation='MULTIPLY';n.inputs[1].default_value=(2,2,0)
 wire(t,v,n.inputs[0]);d=node(t,'VectorMath',-1110,203);d.operation='DISTANCE';d.inputs[1].default_value=(1,1,0)
 wire(t,n.outputs[0],d.inputs[0])
 norm=d.outputs['Value']
 base=mixlist(t,norm,[(0,'715f61'),(.863,'645b5e'),(.886,'797174'),(.912,'8b8384'),(.945,'756a6b'),(.966,'695e61'),(.981,'8f8783'),(1,'a89a95')],-684,203,'EASE')
 wire(t,base,out)
 fade=mixlist(t,norm,[(.83,.43),(.879,.137),(.913,.581),(.947,.688),(.982,.639),(1,.036)],-684,-125,'EASE')
 w=variable(t,[(1025,1.),(1091,1.),(1108,.682),(1115,.371),(1124,.187),(1132,0.)],'Tilt return',-628,-465)
 lighting(m,t,mathnode(t,'MULTIPLY',fade,w,-198,-248))
 return m
spin_mesh('Return / meniscus',[(200.5,117),(203.7,122),(212,125.81),(222.5,126.2),(232.6,126)],reflection(),return_glow,n=220,loop=False)
glintset(return_glow,[(198.51,133,grey,1.82,37,146),(199.95,135,glare,1.24,16,138),
 (226.86,148,glare,1.8,-92,89),(231.27,145,grey,1.36,51,130),(223.42,149,shine_ring,.9,89,182)])
# A short step at the opening, a faint ledge above and a second cut
# reflecting the long rectangular panel on the return.
glintset(primary,[(244.4,158,grey,2.28,150,270),(244.1,158,grey,2.1,278,311),
 (249.25,158.4,glare,1.5,127,254),(259.2,159,glare,2.13,194,253),(263.2,159,grey,.9,144,252),
 (337.22,154,cream,3.1,31,97),(348.7,156,gap,1.95,197,268),
 (352,153,grey,2.17,165,233),(359,153,cream,6.2,55,162),(368.3,149,grey,1.36,182,226),
 (319.1,158,glare,.82,100,181),(318.8,155,cream,1.42,278,337)])
def ledge(pts,z,width,mat):
 stroke('Feed slot / catch',pts,mat,width,z,primary)
ledge([(-75,-234),(-70,-234),(-26,-243),(0,-244)],161,4.1,gap)
ledge([(-74,-226),(-61,-232),(-24,-239),(0,-244)],162,3.1,glare)
ledge([(-73,-232),(-59,-235),(-28,-239),(-1,-243)],161,2.62,shine_ring)
ledge([(-24,-243),(-24,-266),(-25,-335),(-22,-343)],160,1.69,grey)
ledge([(-122,-327),(-90,-246),(-75,-218)],159,2.73,cream)
ledge([(-340,-32),(-256,-21),(-233,-16)],160,1.86,cream)
# Clouded spacers just under the outer glass leave a soft interrupted band.
for a0,a1,rr,n,c,z in [(122,180,310,11,cream,158),(113,171,278,6.1,cream,158),
 (34,82,323,22.8,cream,154),(208,254,315,5,cream,152),(229,269,336,5,cream,149),
 (283,318,335,16,cream,150),(199,222,262,3.7,gap,149)]:
 strip('Light baffle',rr,rr+n,z-2,z,a0,a1,c,primary,50)
# A tapered thread of orange paint behind the clear catch.
edge_color=coat('964f2c',.698,.05,'Copper enamel')
strip('Exposed stock',348.8,359.8,136,145,-34,-1,edge_color,primary,44)
strip('Exposed stock',350.7,360.1,136,146,-44,-33,edge_color,primary,14)
# Follower flange and light along the underside of the rewind hub.
glintset(spindle,[(210.7,98.21,grey,1.74,180,298),(208.2,98.31,shine_ring,1.46,179,310),
 (184.75,100.2,shine_ring,1.4,12,357),(184.46,94,grey,1.39,151,320),(156.12,102,glare,1.37,-30,131),
 (151.62,99,grey,1.42,-41,102),(145.5,101.2,shine_ring,1.83,-4,207),
 (164.04,95,shine_ring,1.2,105,225),(140.6,96,grey,.84,38,165)])
strip('Follower / inner dark edge',128.2,145.6,91,93,-76,104,coat('786161',.445,.016),spindle,103)
strip('Follower / reddish rim',175.2,180.66,96,99,2,319,coat('794234',.164,.016),spindle,154)
strip('Follower / return gleam',153.14,154.93,100,101,-11,138,cream,spindle,90)
strip('Follower / pickup',178,211.01,94,96,51,108,coat('d5cccc',.18,.029),spindle,64)
