"""Faceted quartz portal. Dimensions in the 1326 on-axis gate.
Each facet owns its own triangular / polygonal light return, including
local striations. Refraction is approximated by a series of internal
reflective facets below the two front glass skins.
"""
def point(x,y,t=.922):return x*(1100/1920)+.271/t,y*(1100/1920),t
def mitre(line,col,w=.74,d=.86):
 for a,b0 in zip(line,line[1:]):bar('Cut edge',point(*a,d),point(*b0,d),w,col)
def cut(name,pts,colors,t=.9,angle=0,roll=0):
 if isinstance(colors,str) and len(colors)==6:m=paint(colors)
 elif isinstance(colors,str):
  colors=colors.split()
  m,tree,out=shader(name+' / reflection',colors[0])
  tx=node(tree,'TexCoord',-1778,104)
  V=tx.outputs['Generated']
  a=sep(tree,V,0,-1556,154);v=sep(tree,V,1,-1546,-190)
  # Spatial falloff on the receiving facet. The reflection shifts
  # slightly as the viewpoint moves through its field.
  co=cos(radians(angle));sn=sin(radians(angle))
  u=mathnode(tree,'MULTIPLY_ADD',a,co,-1283,159)
  u.node.inputs[2].default_value=max(0,-co)
  y0=mathnode(tree,'MULTIPLY_ADD',v,sn,-1283,-197)
  y0.node.inputs[2].default_value=max(0,-sn)
  dd=mathnode(tree,'ADD',u,y0,-1060,129)
  span=abs(co)+abs(sn)
  shift=variable(tree,[(1310,-.021*roll),(1326,0),(1488,roll)],'Angle of reflection',-1022,-312) if roll else 0
  dd=mathnode(tree,'ADD',dd,shift,-838,44)
  dd=mathnode(tree,'MULTIPLY',dd,1/span,-615,44,True)
  wire(tree,mixlist(tree,dd,[(i/(len(colors)-1),q) for i,q in enumerate(colors)],-321,68),out)
 else:m=colors
 verts=[]
 for x,y,*extra in pts:verts.append(position(*point(x,y,t+(extra[0] if extra else 0))))
 return mesh(name,verts,[list(range(len(verts)))],m)
# Top plate. Offset the mirror surfaces so the glints parallax.
def sill(pts,c,z,angle=0,speed=0):return cut('Top / quartz',pts,c,.913-z,angle,speed)
sill([(1055,356),(1608,342),(1616,400),(1057,422)],'b0aaa6 e4dfd8 b9b2ac ede8e2 c4bcb3',0,116)
sill([(1056,359),(1122,358),(1103,395),(1057,396)],'f0eae2 e1dbd4',.005,0)
sill([(1103,393),(1122,357),(1147,356),(1149,398)],'a99f98 ccc3bc c6beb9 bfb9b5 9a948e',.008,6,.23)
sill([(1153,358),(1224,356),(1267,397),(1158,396)],'a29e99 dedbd6 c4bfb9 9a9590 f5f1eb',.007,16,-.14)
sill([(1166,356),(1270,354),(1215,379),(1183,378)],'cbc5be a39d99 777371 b6b1ae',.014,19,-.29)
sill([(1200,397),(1273,353),(1355,352),(1294,396)],'e3ddd6 fdf9f2 f9f6f1 ece9e5',.015,22,-.14)
sill([(1231,393),(1245,372),(1256,371),(1263,397)],'edece8 8e8b88 f1ebe3',.019,31,.08)
sill([(1287,396),(1365,351),(1432,351),(1374,389)],'f5f0ea e7e3de a29d98 b9b4b1 f8f3ee',.011,79,.17)
sill([(1337,393),(1379,369),(1379,395)],'6e6a6a 989491 544d4c',.015,24,.32)
sill([(1380,381),(1448,344),(1562,346),(1547,389),(1473,389)],'e9e3db fbf6ef f9f5ef fbf6ee d4d0ca',.016,94)
sill([(1451,385),(1542,361),(1547,386)],'d9d1c9 f9f6f1 d0cac3 8d8885',.022,42,-.32)
sill([(1550,345),(1590,345),(1578,395),(1562,388)],'afa8a2 bbb7b2 d4cfc9',.021,-4)
sill([(1070,395),(1575,386),(1570,401),(1076,411)],'aea9a4 e6e1db fbf7f3 bdb5ac',.03,89)
sill([(1104,391),(1220,395),(1226,404),(1089,403)],'aca6a0 beb6b0 e9e5de fef9f3',.038,7,.32)
sill([(1284,386),(1315,386),(1320,400),(1261,401)],'fffaf2 dfdbd5 bbb6b2',.044,61)
sill([(1321,401),(1423,389),(1452,401),(1392,422)],'f3eee9 bcb7b1 82807d 75726f a8a4a0',.026,5,.143)
sill([(1429,399),(1490,393),(1520,430),(1466,417)],'f9f5ef cbc5be 918b86 625c57 ded6cf',.019,-21,-.05)
sill([(1153,404),(1323,407),(1310,415),(1168,421)],'b0a9a4 c7c1ba dad5cf fcfcf5',.017,-3,.041)
sill([(1356,405),(1412,402),(1433,410),(1380,421)],'908a88 6b6867 b3afa9',.035,-19,-.31)
mitre([(1056,356),(1608,342)],'faf8f1',.91,.839)
mitre([(1087,404),(1281,402),(1323,400),(1471,396),(1583,397)],'efe9e2',1.05,.83)
mitre([(1056,395),(1107,396),(1196,395)],'aca6a1',.617,.832)
mitre([(1405,418),(1443,404),(1487,401)],'fffaf2',1.67,.839)
mitre([(1439,391),(1512,445)],'f8f3ed',1.75,.834)
# Left jamb. The middle of the post is offset towards the door and
# broken into diagonal folds. Fine internal flutes occupy the dark edge.
def jamb(pts,c,z=0,angle=0,speed=0):
 return cut('Stile / left',pts,c,.977-z,angle,speed)
jamb([(1059,389),(1106,397),(1131,670),(1111,776),(1075,781),(1060,734)],'a9a398 dfdbd6 9f9996 d4cec8 cec6be 928982',0,8,.026)
jamb([(1064,416),(1087,409),(1091,766),(1067,744)],'b9b5af d6cfc8 bab4ae cdc6c0 f9f6ef 8e8882',.017)
jamb([(1087,404),(1136,406),(1156,574),(1133,672),(1089,642)],'89847e f9f4ee d4ccc3',.012)
jamb([(1092,412),(1125,414),(1134,495),(1116,558)],'67615c b1a89e cec7c1 d7d2ce',.024)
jamb([(1082,413),(1095,418),(1111,556),(1088,558)],'efeae4 d1c9c2 d9d2ca',.033,21,.22)
jamb([(1123,415),(1148,415),(1136,492),(1125,476)],'88837e c4bdb5 dbd5ce ece5de',.034,8,.194)
jamb([(1118,496),(1135,484),(1152,573),(1128,575)],'beb7b1 e6ded7 ddd7d1',.027,-71)
jamb([(1083,557),(1115,544),(1131,586),(1089,594)],'b2a99f e1dbd3 d1cbc2 b5ada6',.04,18)
jamb([(1087,559),(1110,567),(1087,605)],'faf9f1 f8f3ec dad5ce',.043,41)
jamb([(1131,578),(1155,576),(1140,613),(1123,622)],'cec6be b9b0a8 d8d1c9',.056,31)
jamb([(1086,597),(1118,573),(1130,667),(1109,698)],'dcd6ce d2ccc6 d9d0c9',.047,71)
jamb([(1086,645),(1110,639),(1127,671),(1109,735),(1084,680)],'c6bfb7 e0d9d1 cac4bd',.051,13)
jamb([(1110,698),(1128,669),(1114,767),(1101,777)],'766e69 c4bdb6 98908a b7afa7',.058,4,.122)
for x,y,l in [(1124,471,16),(1086,542,31),(1122,576,29),(1095,648,21)]:
 for j in range(5):
  yy=y+j*2.98
  mitre([(x,yy),(x+l,yy+l*.36)],'8b8077' if j%2 else 'a39a91',.46,.877)
for path,color,wd in [
 ([(1062,400),(1068,774)],'e8e2da',2.35),
 ([(1074,401),(1075,760)],'a39992',.62),
 ([(1087,407),(1089,744),(1108,774)],'c5bdb6',.93),
 ([(1121,412),(1124,477),(1112,558),(1120,614)],'a49c94',.67),
 ([(1134,426),(1138,476),(1154,575),(1131,664),(1104,682)],'afa8a3',.54),
 ([(1106,697),(1101,756),(1108,773)],'564f49',1.93),
 ([(1109,696),(1106,760),(1112,772)],'ded6cd',1.17)]:
 mitre(path,color,wd,.849)
for y in (411,525,662,727):
 for x in (1071,1080):
  panel('Tension clamp',*point(x,y,.828)[:2],1.616,5.2,.828,gradient('Stud',[(0,'aba49d'),(.12,'251e18'),(.43,'6a6461'),(.55,'dbd4cc'),(.79,'4d4744'),(1,'262322')]))
  mitre([(x+1,y+2),(x+1,y+9)],'48403c',.553,.809)
# Right jamb: broad triangular highlights sit behind a thin cover.
def reveal(pts,c,z=0,angle=0,speed=0):return cut('Stile / right',pts,c,.958-z,angle,speed)
reveal([(1534,398),(1602,389),(1608,786),(1561,780),(1540,674)],'958f8b bfb8b0 d8d2cb b2aca6 a9a29c d4cfc8',0,7,.029)
reveal([(1559,402),(1596,383),(1592,779),(1577,766)],'bdb7b0 d0c9c2 aea8a1 c6c3bb eeeae1 847b74',.014,-7,.003)
reveal([(1540,407),(1566,392),(1563,490),(1533,503)],'928b85 4b4643 ddd7ce 928b86 4c4846',.023,25,.097)
reveal([(1531,415),(1551,436),(1554,488),(1539,455)],'a7a099 f5f3ea e6e2dd d7d1ca 90877f',.049,36,.088)
reveal([(1539,483),(1581,476),(1574,535),(1545,551)],'f9f4ef e4ded9 c6beb6 b5aca5',.048,6,.153)
reveal([(1535,488),(1556,522),(1547,565)],'8d8782 e4e1da f1ede5',.054,7)
reveal([(1538,545),(1559,529),(1581,475),(1582,580),(1544,616)],'716a63 99928c d5cfc7 b3aba4',.059,40,.117)
reveal([(1536,542),(1555,560),(1542,597)],'8f8781 f7f4ed b2aba2',.067,16,.157)
reveal([(1542,610),(1581,542),(1585,637),(1551,651)],'e7e1d9 d6d0c9 fbf7f1 e3dfd9',.06,85,.194)
reveal([(1537,615),(1555,603),(1578,660),(1550,704),(1538,652)],'d8d1c8 fefbf6 f4efe9 79706a dcd6cd',.074,22,.07)
reveal([(1553,676),(1587,635),(1590,724),(1564,754)],'6f6964 c1bbb4 d1c7c1 9c948d',.066,-28,.251)
reveal([(1560,756),(1587,721),(1591,779),(1572,780)],'77716a b5ada6 d9d1c8 37322f',.067,44,-.197)
reveal([(1582,393),(1605,387),(1609,784),(1593,776)],'c3bcb5 cec9c0 8e867e c6c1bb eae6de',.05,1,-.13)
for path,c,w in [
 ([(1588,389),(1593,657),(1595,774)],'847e78',.57),
 ([(1590,394),(1597,767)],'faf9f5',.64),
 ([(1541,423),(1537,635),(1540,674)],'76716c',1.22),
 ([(1536,453),(1533,595),(1540,684)],'f5efea',.79),
 ([(1551,429),(1583,391),(1588,421)],'fffdf7',1.11),
 ([(1538,439),(1557,471),(1570,425),(1552,468),(1539,456)],'fef9f5',.91),
 ([(1557,411),(1578,471)],'e2dcd4',.7),
 ([(1564,478),(1558,534),(1544,601)],'f7f2eb',.64),
 ([(1544,601),(1580,610)],'d3cec7',.53),
 ([(1539,659),(1558,676),(1589,654)],'afa8a1',.76),
 ([(1556,681),(1564,696),(1569,715),(1594,768)],'75706a',1.33)]:
 mitre(path,c,w,.838)
# Small hardware holes break the silver edge and its reflected image.
for x,y in [(1592,412),(1595,602),(1589,754),(1586,743),(1104,769),(1130,630)]:
 for j,colr in enumerate(('574f47','f8f4ec')):
  x0,y0,d0=position(*point(x,y,.824-.002*j))
  disc('Pin',x0,-y0,1.47-j*.79,colr,d0,None,segments=16)
# Silver channel on the right hand side. Two independently illuminated
# bevels run along the entire fixture.
cut('Cove / shadow',[(1642,292),(2017,-25,-.251),(2075,-30,-.251),(1676,344)],'776e6a 928783 d1cac3 8c8380 635d5b 89827e',.779,19,.103)
cut('Cove / nickel',[(1642,267),(2026,-67,-.216),(2084,-52,-.216),(1661,323)],'a09890 bfb9b2 d4cec5 9f9892',.766,-32,-.132)
cut('Cove / dark return',[(1650,283),(2040,-17,-.231),(2078,-4,-.231),(1668,339)],'b4ada7 928982 756d6b 5f5958 403b3b',.731,17,-.13)
cut('Cove / opal glass',[(1567,333),(1926,-89,-.192),(2023,-43,-.192),(1637,337)],'cdc6c1 e8e2db fdfaf5 d6cfc8 e6dfd9 c5bdb6',.62,4,.05)
cut('Cove / underside',[(1591,313),(1675,303),(1660,331),(1574,337)],'c9bfb6 8e8786 584f50 9f9994 bdb6ad',.585,16,-.134)
bar('Channel / fluorescent',point(1607,343,.588),point(2063,-94,.378),2.29,'fffefc')
bar('Channel / highlight',point(1607,343,.581),point(2065,-94,.369),.233,'ffffff')
for a,b0,c,w in [((1651,349,.703),(2076,-9,.484),'7c7773',1.54),
                 ((1660,350,.695),(2076,-6,.477),'f3f0ea',.708),
                 ((1652,346,.684),(2076,-7,.467),'b6aca5',.463)]:
 bar('Recess / silver',point(*a),point(*b0),w,c)
mitre([(1942,107),(2212,107)],'faf7f3',2.38,.71)
cut('Return / soffit',[(1642,280),(1978,73),(2174,69),(2212,319),(1844,323)],'f0ebe4 b8b0aa a09a95 cfc8c3 938d8b aba39e c8c1bb',1.375,86)
mitre([(1738,234),(2104,228)],'807872',.66,1.36)
mitre([(1742,235),(2104,230)],'ddd8d1',.66,1.36)
mitre([(1664,299),(2051,295)],'f9f6ee',2.58,1.35)
for j in (0,1):
 d=.639-j*.038
 x=1813+j*22
 cut('Return / cubicle',[(x,293),(x+7,289),(x+22,290),(x+22,328),(x,332)],'a49992 d1cbc4 b1aaa6 e9e3de',d,0,.078)
 mitre([(x+5,293),(x+5,330),(x+22,328)],'e2dcd4',.625,d-.006)
