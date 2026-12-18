"""Printed names uncovered by the moving edge of a black laminate."""
def exposed_words(label,points,ink):
    m,t,out=shader('Aperture / '+label,ink)
    u=sep(t,node(t,'TexCoord',-670,251).outputs['Window'],0,-430,215)
    blade=variable(t,[(f,x/1920) for f,x in points],'Edge / screen X',-456,-61)
    opening=mathnode(t,'LESS_THAN',u,blade,-99,177)
    lighting(m,t,opening)
    return m
def tip(f,x):
    return [(f+i,u) for i,u in enumerate(x)]
run1=tip(2483,[954,978,1027,1084,1130,1164,1189,1209,1226,1239,1250,1259,1265])
run1+=tip(2542,[1267,1244,1206,1145,1081,1034,1002,979,961,955])
run2=tip(2557,[955,957,961,966,974,986,1001,1022,1051,1090,1137,1185,1226,1258,1282,1300,1313,1322,1329,1334,1336,1337])
run2+=tip(2630,[1339,1329,1300,1264,1225,1187,1152,1120,1091,1066,1044,1025,1008,995,983,974,967,961,957,955])
run3=tip(2655,[955,957,961,966,974,986,1002,1023,1053,1092,1140,1189,1231,1263,1287,1306,1319,1328,1335,1339,1342,1343])
run3+=[(2711,1345)]
rule=mounted('Index / bar',922,547.8,2,front,-.14)
opalb(0,0,16,101,'101714',0,rule,14)
for f,k in [(2470,.001),(2472,.15),(2475,.534),(2480,.855),(2485,.982),(2489,.997),(2651,1.021),(2712,1.03)]:
 size(rule,f,1,k,1)
# A slight taper follows the glass plane. The left edge is in register
# with the pointer; the right edge is four percent closer to the camera.
for j,(word,sub,ww,sw,points,first,last) in enumerate([
 ('BASIC','PARTICLES',141,264,run1,2483,2556),
 ('STRUCTURAL','STUDIES',334,209,run2,2557,2654),
 ('BIOLOGICAL','MOLECULES',315,326,run3,2655,2723)]):
 g=group('Section / '+word,32,0,3,rule)
 m=exposed_words(word,points,'f4f4ef')
 bg=poly('Title black',[(0,0),(390,0),(390,110),(0,101)],'16201b',1,g)
 ds=poly('Contact',[(13,14),(403,14),(403,124),(13,115)],glass('b9aa89',.326),0,g)
 for f,x in points:
    for o in [bg,ds]:size(o,f,max(.001,(x-954)/390),1,1)
 for txt,yy,w in [(word,12,ww),(sub,53.1,sw)]:
    leaf=text(txt,21,yy,w,37.65,m,2,g,'Reverse')
    leaf.rotation_euler.z=-.0081 if yy<20 else -.014
 visibility(g,(first,last))
