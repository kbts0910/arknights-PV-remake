"""Measured time windows and physical separation of study samples and labels."""
run('film/light_table.py')
section('03    Study / secondary legend')
cutaway=[2711,3358,3798,4351,5240][idx]
study_time=[2464,3089,3684,4228,4780][idx]
# All specimen images and type are built as separate objects.
back=screen_layer('Faint caption',1720)
bench=screen_layer('Study • specimen',2234)
front=screen_layer('Clear titles',2710)
for p in (back,bench,front):
 base=p.scale.copy()
 for f,k in [(study-2,.00001),(study-1,1),(cutaway+11,1),(cutaway+12,.00001)]:key(p,'scale',f,tuple(x*k for x in base))
def mounted(label,x,y,z,p,angle=0):
 g=group(label,x,y,z,p);g.rotation_euler[2]=radians(angle);return g
def life(o,a,z=None):
 show(o,(a,cutaway+11 if z is None else z));return o
def underline(p,x,y,w,h,begin,stop,dark=False):
 # Box with an animated fill, fixed to the left baseline.
 m=glass('090d0b',.794) if dark else glass('ffffff',.858)
 border('Load / rail',x,y,w,h,m,1.93,4,p)
 f=plate('Load / progress',x,y,w,h,glass('090b08',.718) if dark else glass('ffffff',.582),5,p)
 for fr,v in [(begin,.011),(stop,.995)]:size(f,fr,v,1,1)
 return f
def abstract(p,x,y,w,begin,flipped=0):
 g=mounted('Output',x,y,10,p,-1.35)
 for i,k in enumerate(['DATA','','DATA','VISUALIZED','','VISUALIZED']):
  stripe=group('Sample / %02i'%i,0,i*19,1,g)
  width=w if k else .976*w
  opalb(0 if k else w*.32,0,width,12.7,['ffffff','f2eee9','ffffff','d3fb49','f6f3ef','0d100e'][i],0,stripe,11)
  if k:text(k,3.5,3.1,w*(.28 if i<3 else .683),6.95,'f6f5f5',2,stripe,'Medium')
  growth(stripe,begin+2*i,6,'x')
 return g
def white_text(p,x,y,word,w,h):
 text(word,x,y,w,h,'fefefe',4,p,'DemiBold')
def halo(p,x,y,t0,rad=36):
 q=group('Locator',x,y,10,p)
 orbit('Etching',0,0,rad,glass('ffffff',.72),1.9,0,q)
 disc('Luminescent disk',0,0,rad*.76,glass('ffffff',.63),1,q)
 disc('Co-ordinate',0,0,5.5,drk,2,q)
 growth(q,t0,7)
 return q
def endpoint(line,duration,start):
 # Arc-length draw-on with an editable curve bevel.
 for f,q in [(start,.0001),(start+duration,1)]:key(line.data,'bevel_factor_end',f,q)
 return line
def fade_study():
 m,t,out=shader('Defocus / wipe','ece8e1')
 v=node(t,'TexCoord',-1306,30).outputs['Generated']
 wire(t,image(t,'film/surfaces/opal.png',v,-945,114).outputs[0],out)
 lighting(m,t,variable(t,[(cutaway,0),(cutaway+3,.585),(cutaway+8,.874),(cutaway+11,.978),(cutaway+13,0)],'Fade'))
 global pane
 pane=screen_layer('Fade out',3050)
 life(plate('Specimen iris',837,121,1047,800,m,0,pane),cutaway,cutaway+13)
head=mounted('Section Profile',866,266,8,back,3.5)
opalb(0,0,300,22,glass('ffffff',.727),1,head,14)
growth(head,study_time,7,'x')
text('SECTION  PROFILE',29,6.1,117,9.62,'1e211f',2,head,'Medium',at=(study_time+1,study_time+9))
# Both plaques slide in at full size, 12 frames apart. The lettering
# trails each border, clipped in the moving plaque's local coordinates.
general=mounted('Access',1575,227,10,back,3.47)
label=group('Scope / engraved rail',0,0,1,general)
a=group('Institution',0,35,2,general)
border('Status',0,0,221,22,glass('22241f',.71),1.95,0,label)
opalb(0,0,221,24,glass('1f2423',.773),0,a,14)
start=[2508,3130,3687,4238,4792][idx]
def sliding_title(target,y,txt,x,top,w,h,ink,weight,offset,delay):
 if idx==4:
  text(txt,x,top,w,h,ink,1,target,weight)
  return
 f0=start+offset
 for dt,dx in [(0,346),(2,254),(4,155),(6,87),(8,50),(10,27),(12,15),(15,5),(19,.3),(23,0)]:
  shift(target,f0+dt,dx,y+dx*.003)
 m,t,out=shader('Rail / '+txt,ink)
 v=node(t,'TexCoord',-1353,22);v.object=target
 ux=sep(t,v.outputs['Object'],0,-1125,-12)
 lighting(m,t,mathnode(t,'LESS_THAN',ux,220.75,-771,-153))
 runout=group('Sliding inscription',0,0,1,target)
 text(txt,x,top,w,h,m,1,runout,weight)
 for dt,dx in [(0,208),(2,201),(4,184),(6,152),(8,108),(10,63),(12,29),(14,11),(16,3),(19,0)]:
  shift(runout,f0+delay+dt,dx,0)
sliding_title(label,0,'GENERAL ACCESS CONTENT' if idx!=4 else 'THE RESEARCH CONTENTS',14,6.3,190,9.67,'31302c','Medium',0,14)
sliding_title(a,35,'RHINE LAB.LLC.',16,5,188,14,'f2f3ef','DemiBold',11,15)
if idx==4:
 for f,x,y,sc in [(4792,1562,234,.952),(4840,1570,230,.968),(4960,1581,222,.99),(5136,1617,210,1.047),(5214,1633,206,1.064)]:
  shift(general,f,x,y);size(general,f,sc,sc,1)
visibility(general,(start,cutaway+11))
g=mounted('Section / '+code,860,834,8,back,-4.48)
tile('Bullet',0,3,6.4,6.4,drk,1,g)
word=codes[code][0];size0=len(word)*7.3
text(word,13,0,size0,8.8,drk,2,g,'DemiBold')
text(word,25,15,size0,8.7,glass('a09a89',.19),1,g,'DemiBold')
growth(g,[2496,3092,3688,4234,4798][idx],12,'x')
section('04    Scientific studies / '+code)
run('film/'+['molecule','thermal','crystal','splash','sami'][idx]+'.py')
if idx<4:fade_study()
# Do not submit the specimen geometry during the later personnel segment.
for parent in [back,bench,front]:
 for part in parent.children_recursive:
  if part.type=='EMPTY':continue
  anim=part.animation_data
  if anim and anim.action and anim.action.fcurves.find('hide_render'):continue
  show(part,(study-2,min(hi,cutaway+11)))
if idx==0:
 run('film/focus_stack.py')
 split_optics([('20   Ground glass',13.4,[caption,chart,shadowmodel]),
               ('21   Molecular model',0,[bench,front,pane])])
if idx==2:
 run('film/focus_stack.py')
 split_optics([('20   Ground glass',8.2,[warning,shadow]),
               ('21   Originium',0,[hatch,bench,front,pane])])
