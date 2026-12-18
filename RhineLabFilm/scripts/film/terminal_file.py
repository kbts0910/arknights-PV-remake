"""The faint indexed storage bays and the slowly retreating record label."""
ui=group('Pull away',960,540)
for f,x in [(6384,1.048),(6428,1.021),(6459,1),(6627,.9075),(6635,.9034)]:size(ui,f,x)
# Printed on the very back of the console.
back=group('Filed permissions',0,0,-14,ui)
lines=[]
for j in range(-10,11):
 for k in range(-7,8):
  rr=hypot(j,k)
  if rr>9.2:continue
  col0='060606' if rr>6 else '090909' if rr>3.6 else '070707'
  if (j+k*5)%7:lines.append([(j*72-36,k*72-48),(j*72+36,k*72-48)])
  if (j*6-k)%8:lines.append([(j*72-36,k*72-48),(j*72-36,k*72+24)])
strokes('Graticule',lines,'070707',.93,0,back)
for cx,cy in [(408,-340),(-1224,238)]:
 for j in range(3):
  for i in range(2):
   q=group('Storage',cx+j*257,cy+i*123,-1,back)
   poly('Folder',[(-54,-27),(54,-27),(54,19),(42,27),(-54,27)],'070707',.1,q)
   tile('Index',0,-7,108,2.1,'101010',.2,q)
   tile('Tab',-23,-23,51,3,'090909',.3,q)
   text('RL',-47,-18,7.5,5,'191919',.5,q,'Medium')
   if j==1 and i==0:
    disc('Selected',0,-164,30.8,'080808',0,q)
    poly('Pointer',[(-12,-128),(12,-128),(0,-109)],'080808',0,q)
text('RHINE LAB',467,272,621,58,'0b0b0b',1,back,'Bold')
visibility(back,(6384,6635))
# A tracing line is followed by a square and the left side of the pop-up.
lead=plate('Lead',-1200,-5.89,1,.95,'fbfbfb',1,ui)
for f,x in [(6387,-12),(6388,61),(6390,193),(6392,294),(6394,369),(6396,425),(6398,470),(6400,507),(6402,538),(6404,564),(6406,586),(6408,605),(6410,622),(6413,642),(6416,658),(6419,671),(6422,681),(6426,690),(6429,695),(6432,699),(6437,704)]:
 z=sample(f,[(6384,1.048),(6428,1.021),(6459,1)])
 size(lead,f,1200+(x-960)/z,1,1)
show(lead,(6388,6635))
point=tile('Anchor',-253.38,-5.7,14.99,14.99,white,3,ui)
show(point,(6427,6427),(6429,hi))
tab=plate('Selected',-223.58,-68,1,117.55,white,1,ui)
for f,w in [(6429,0),(6430,4.9),(6431,11.12),(6432,13.98),(6435,18),(6438,18.82)]:size(tab,f,w,1,1)
show(tab,(6430,hi))
frame=border('Classified',0,0,446.7,117.49,white,1.05,2,ui)
frame.location=(-223.1,67.9,2)
for f,k in [(6434,.038),(6436,.0822),(6440,.233),(6449,.587),(6459,1)]:size(frame,f,k,1,1)
show(frame,(6435,hi))
def info(line,w,y,a,z):
 obj0=text(line,-169.3,y,w,12.42,white,5,ui,'Console',(a,z))
 show(obj0,(a,hi))
info('FILE NUMBER: C-023',167.76,-38.62,6440,6455)
info('CONFIDENTIALITY: HIGHLY CONFIDENTIAL',357.51,-15.8,6469,6539)
# The third line in the supplied recording actually prints a lowercase alpha.
info('RELATED ARCHIVE: DIαBOLIC CRISIS',311.38,7.03,6554,6624)
