"""Service section legends, in the stationary frame after the pullback."""
legend=group('Service departments',-864,-486,647);legend.scale=(.9,.9,.9)
def note(x,y,line_to,end_x,caption,w,body,tx,tmark,thead,tend,tinfo):
 g=group(caption,x,y,2,legend)
 tile('Knockout',-18,-29,11,37,'ffffff',0,g)
 tile('Knockout',-6,-42,35,10,'ffffff',0,g)
 bar=plate('Status',0,-25,153,17,'050908',1,g)
 for f,k in [(thead-4,0),(thead+3,1)]:size(bar,f,k,1,1)
 text('SERVICES SECT.',10,-22,109,10.5,'ffffff',2,g,'DemiBold',at=(thead-1,thead+6))
 y0=31
 for i,(text0,w0) in enumerate(zip(caption.split('/'),w)):
  start=thead+7+i*12
  text(text0,0,27.7*i,w0,21.4,'050806',2,g,'Bold',at=(start,start+11))
  if i:y0+=25
 ax,ay=line_to;line=[(ax-x,ay-y),(end_x,y0),(tx,y0)]
 path=stroke('Section detail',line,'2a2723',1.97,1,g)
 for f,k in [(tmark,.002),(thead+3,1)]:key(path.data,'bevel_factor_end',f,k)
 pt=disc('Point',ax-x,ay-y,5.3,black,2,g)
 for f,k in [(tmark-1,.0001),(tmark+2,1)]:size(pt,f,k)
 fst=tinfo
 for i,(ln,w0) in enumerate(body):
  text(ln,1,y0+13+21*i,w0,9.65,'2c2924',2,g,'Medium',at=(fst,fst+len(ln)//2))
  fst+=len(ln)//2+1
 visibility(g,(tmark,hi))
note(115,499,(525,636),266,'BUSINESS SECTION',[262],[('PUBLIC AFFAIRS AND COMMUNICATIONS',257)],0,5460,5478,5495,5493)
note(549,580,(955,504),259,'DEFENSE SECTION',[258],[('R&D AND RELATED PERSONNEL SECURITY,',266),('INFORMATION DISCLOSURE, EMERGENCIES HANDLING',340)],0,5480,5495,5515,5512)
note(1346,232,(1201,371),0,'ENGINEERING SECTION',[327],[('MECHANICAL DESIGN AND ROBOTICS OF R&D EQUIPMENT',373)],327,5520,5538,5554,5553)
note(1464,685,(1318,634),0,'HUMAN RESOURCES/INVESTIGATION SECTION',[283,346],[('HUMAN RESOURCES MANAGEMENT',222)],347,5557,5564,5606,5604)
ui=group('Standby',1017,541,4,legend)
bar=plate('Rule',0,0,350,22,glass('fefefe',.832),1,ui)
for f,k in [(5492,0),(5503,.489),(5518,1)]:size(bar,f,k,1,1)
text('RHINE LAB.LLC.',21,5.2,130,11.6,'0e0e0e',2,ui,'DemiBold',at=(5498,5505))
cursor=group('Point',375,12,1,ui)
disc('Centre',0,0,6,'ffffff',1,cursor)
orbit('Ring',0,0,10.8,'ffffff',2,1,cursor)
for f,k in [(5509,.01),(5516,1)]:size(cursor,f,k)
visibility(ui,(5492,hi))
