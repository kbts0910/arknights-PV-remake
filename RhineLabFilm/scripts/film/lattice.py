"""Staggered stacks. Work in metres on the pitch of the Z-lift.
Each rank has two independently keyed flanks. The tilted shoulder lines
are measured by the pitch and acceleration of a row of polished caps.
The marks are positions only. All lighting is evaluated on the actual
instanced trays.
"""
def rack_key(o,name,keys):
 # Add dense measurements in bulk. Sampled curves remain editable in
 # the Graph Editor. No handler, image reader or script is needed on load.
 if not o.animation_data:o.animation_data_create()
 if not o.animation_data.action:o.animation_data.action=b.data.actions.new(o.name+' • curve')
 action=o.animation_data.action
 for c in list(action.fcurves):
  if c.data_path==name:action.fcurves.remove(c)
 for j in range(len(keys[0][1])):
  fc=action.fcurves.new(data_path=name,index=j)
  pts=fc.keyframe_points;pts.add(len(keys))
  pts.foreach_set('co',[v for f,p in keys for v in (float(f),float(p[j]))]);fc.update()
def rack_axes(f):
 v=carriages[f]
 yaw,e,sc,x,y,dist=v[:6]
 R=Matrix.Rotation(-radians(yaw),3,'Z')@Matrix.Rotation(radians(90-e),3,'X')
 eye=Vector((0,0,1.85))+R@Vector(((960-x)/sc,(y-540)/sc,dist))
 def lift_xy(px,py,depth):
  ray=R@Vector((px-960,540-py,-sc*dist))
  return eye+ray*((depth-eye.y)/ray.y)
 return lift_xy
def rack_pose(f):
 v=carriages[f]
 pitch,span,h,drop,curve,offset,back,near,deep,far,slope,end=v[11:23]
 u=smooth(f,821,837)
 tilt=sample(f,[(821,0),(824,.0012),(828,-.006),(832,-.0212),(837,-.0324),(847,-.0351),
                 (914,-.0354),(946,-.0356),(959,-.0271),(969,-.0164),(979,-.0085),(989,-.0032),(1010,-.0011),(1024,-.001)])
 width=sample(f,[(821,1),(838,1.0035),(949,1.0028),(965,1.007),(980,1.012),(994,1.0161),(1024,1.0162)])
 # The nearer edge of each row sees a different inclination as the lens pans.
 def shoulder(base):
  n=base-1
  x,y,dx,dy,ax,ay=v[23:29]
  return (x+n*dx+n*n*ax,y+n*dy+n*n*ay)
 def other(base):
  n=base-1
  x,y,dx,dy,ax,ay=v[29:35]
  return (x+n*dx+n*n*ax,y+n*dy+n*n*ay)
 pin=rack_axes(f)
 step=lerp(pitch,.466,u)
 cz=arrange(f)
 # Anchor, not the object origin, is the centre of the turned fastener.
 # The pivot and pitch are real transforms on linked drawers.
 def seat(xyz,ax,sx):
  p=Matrix.Rotation(ax,3,'Y')@Vector((2.389*sx,-.003,3.546))
  return xyz-p
 first=pin(*shoulder(1),-step)
 def crest(n,hs,fall):
  # At the end of the return wave the apex is still travelling across
  # the lit strip. The independently advancing slopes meet around zero.
  away=hs+offset-back*abs(n) if n<0 else hs+offset+back*n
  toward=hs-fall*n+curve*n*n
  if f<758:
   delta=sample(f,[(744,.011),(751,.018),(758,.0)])
   return .5*(away+toward-sqrt((away-toward)**2+delta))
  return toward if n>0 else away
 def item(l,n):
  a=abs(n)
  # The left and right flanks of the neighbouring rank are further
  # behind the travelling ridge. Keep the centre highlighted until lift.
  bridge=sample(f,[(744,-.427),(748,-.28),(752,-.046),(758,.122),(770,-.04),(777,0)])
  sideh=near if l==-1 else deep if l<0 else far
  theta=0.;sx=1.
  if not l:
   z=crest(n,h,drop)
   if n==0 and f>=753:
    z=lerp(z,0,smooth(f,753,757)) if f<=770 else h-.087
  elif f<760:
   p0=sideh+bridge+.15*(abs(l)-1)
   z=min(sideh-slope*n+end*n*n,p0+.154*n)
  else:
   z=sideh-slope*a+end*a*a
   if not n:z-=.054
   if a>16:z=sideh-slope*16+end*256
   if abs(l)>1 and f>=772:z-=.21
  p=Vector((l*span,-n*pitch,z))
  if u>0:
   theta=tilt
   sx=width
   if l==0:
    if n>=1:
     b=pin(*shoulder(n),-step*n)
     q=seat(b,theta,sx)
    else:
     b=first+Vector((0,step*(1-n),-.086-.167*(a-1)))
     if n==0:b.z+=.06
     q=seat(b,theta,sx)
     if n<0:
      q.x-=.065
      q.z-=.0062*a+.088*smooth(f,951,991)
    p=p.lerp(q,u)
   elif l>0:
    # The distant bank has its own slope and responds to the lift
    # without being carried round with the camera.
    initial=pin(*other(max(n,0)),-step*max(n,0))
    if n<0:
     z0=min(1.717,.107*a-.00032*a*a)
     initial+=Vector((-.011*a,.464*a,-z0))
    q=seat(initial,theta,sx)
    q.x+=5.347*(l-1)
    if n==0:q.z-=.036
    b=first+Vector((l*5.32,step*(1-n),-1.14-.111*min(a,16)))
    q=q.lerp(seat(b,theta,sx),smooth(f,943,957))
    p=p.lerp(q,u)
   else:
    # Guide the near stack below the carriage as it leaves the rack.
    g=first+Vector((5.33*l,step*(1-n),-1.012-.11*a))
    p=p.lerp(seat(g,theta,sx),u)
  p.z+=cz
  if l==0 and n==0 and f>=771:
   p.x+=sample(f,[(771,.197),(820,.197),(830,.046),(837,-.318),(948,-.318),(965,-.131),(980,-.045),(999,0)])
   p.y+=sample(f,[(771,.07),(821,.069),(835,.088),(957,.088),(991,.011)])
   p.z-=sample(f,[(771,.05),(824,.045),(841,.01),(948,.01),(967,.113),(988,.223),(1024,.222)])
   theta*=.47
  if n<0 and l==0:p.z+=.016
  return p,(0,theta,0),(sx,lerp(.718,.77,u),1)
 return item
run('film/socket_tag.py')
run('film/lightbank.py')
run('film/perspex.py')
def changeover(keys,waves,f,l,n):
 if f<744:return waves[f](l,n)
 a=keys[f](l,n)
 if f>=764:return a
 q=waves[f](l,n)
 # Blend into the held rack on the positive and negative flanks of the
 # crest independently, without an object swap on the travelling wave.
 start=744 if n>=1 else 751
 k=smooth(f,start,755 if n>=1 else 764)
 if l==-1:k=smooth(f,749,762)
 if l>0 and n>0:k=smooth(f,744,760)
 return q[0].lerp(a[0],k),a[1],tuple(lerp(i,j,k) for i,j in zip(q[2],a[2]))
def transition(keys,waves,f,l,n):
 p,rot,size=changeover(keys,waves,f,l,n)
 if f<742 or f>=838:return p,rot,size
 sx,sy,sz=size
 # Recess behind the spine. The lay of the rear shelves lets the
 # folded tabs clear the top shoulder as the two banks pass.
 u=smooth(f,742,762)*(1-smooth(f,822,838))
 if l==-1:
  if n<=0:
   shift=sample(f,[(743,.0),(749,.036),(752,.088),(755,.131),(757,.136),(758,.128),(760,.056),
     (763,.027),(765,.027),(770,.0),(782,-.021),(819,-.026),(828,.019),(835,0)])
   p.z-=shift
   if n<0:p.z-=sample(f,[(743,0),(748,.018),(752,.096),(756,.117),(759,.147),(765,.143),
       (771,.05),(781,.016),(821,.017),(836,0)])
  elif n>0:
   p.z-=sample(f,[(744,0),(746,-.038),(749,-.016),(752,.066),(755,.041),(760,0)])
 else:
  if n<0:p.z+=.016*u
  if n>=1 and f<753:p.z+=sample(f,[(744,0),(747,.031),(749,.047),(753,.0)])
 if l!=0 or n!=0:
  dw=.0328*u
  sx-=dw
  p.x+=2.39*dw
 if n<0:p.y-=.017*u
 if l==0 and n>=1:
  # During the incline a small residual is shared by the shoulders
  # before they are fixed to the two measured fastener curves.
  delta=sample(f,[(821,0),(824,.009),(828,.038),(831,.033),(835,.009),(838,0)])
  p.x+=delta*.38;p.y-=delta*1.29;p.z-=delta*1.028
 return p,rot,(sx,sy,sz)
def slide():
 global C
 tray_hardware()
 for f,k in [(673,.74),(675,1.42),(678,.71),(680,1.79),(683,1.93),(686,1.74),(694,1.48),
             (698,1.78),(701,1.96),(704,1.74),(708,2.63),(712,2.84),(717,3.04),(724,2.82),
             (731,2.31),(736,2.26),(738,1.85),(742,1.71),(746,1.77),(753,2.45),(765,2.7),(787,2.43),(818,2.48),
             (832,2.55),(845,2.98),(945,2.91),(958,1.8),(978,1.72),(998,1.81),(1024,1.81)]:
  key(dof,'aperture_fstop',f,k)
 for f,k in [(673,.001),(674,.005),(675,.011),(676,.233),(677,.194),(678,.228),(679,.34),
             (680,.045),(681,.248),(682,.044),(683,.093),(686,.13),(688,.124),(690,.128),
             (694,.119),(696,.128),(698,.19),(699,.119),(700,.195),(701,.305),(702,.14),
             (703,.24),(704,.112),(706,.145),(707,.134),(712,.119),(723,.147),(727,.16),
             (728,.14),(735,.153),(740,.14),(745,.15),(753,.17)]:
  key(r,'motion_blur_shutter',f,k)
 # The index underneath the arm stays in place when X-001 leaves.
 bank=hero_proxy.users_collection[0]
 C=bank
 zero=obj('00   /   socket',case)
 show(zero,(771,1024))
 zero.pass_index=16
 cradle(zero)
 lightwell()
 for name in ('Slot','Rail print','Illuminated docking edge'):
  b.data.objects.remove(b.data.objects[name],do_unlink=True)
 frames=[*range(744,858),*range(858,875,2),*range(875,940,3),*range(940,1025)]
 rigs={f:rack_pose(f) for f in frames}
 waves={f:tide_rig(f) for f in range(673,764)}
 frames=list(range(673,744))+frames
 for lane in range(-2,3):
  for row in range(-39 if lane>=1 else -19,21):
   name='Lane %+d   /   %+.2d'%(lane,row)
   o=b.data.objects.get(name)
   if not o:
    o=obj(name,case)
    show(o,(673,1024))
   entry=673
   if lane==2 and row>10:entry=684
   if lane==1:entry=676 if row<=8 else 685
   if lane==0:entry=678 if row<=7 else 690
   if lane<0:entry=682 if lane==-1 else 692
   if entry>673:
    show(o,(entry,1024 if lane or row else 755))
    if not lane and not row:
     for prop in ('hide_render','hide_viewport'):key(o,prop,770,True)
    for field_name in ('hide_render','hide_viewport'):key(o,field_name,673,True)
   ft=[(f,transition(rigs,waves,f,lane,row)) for f in frames]
   for md in list(o.modifiers):o.modifiers.remove(md)
   o.pass_index=max(0,row+16)+64*(lane!=0)
   light=[*range(673,770),*range(770,850,2),866,930,940,*range(942,991,2),997,1009,1024]
   rack_key(o,'color',[(f,shelf_exposure(f,lane,row)) for f in light])
   rack_key(o,'location',[(f,q[0]) for f,q in ft])
   rack_key(o,'rotation_euler',[(f,q[1]) for f,q in ft])
   rack_key(o,'scale',[(f,q[2]) for f,q in ft])
   if not lane and not row:
    for j,k in enumerate(['location','rotation_euler','scale']):
     rack_key(zero,k,[(f,q[j]) for f,q in ft if f>=771])
    rack_key(zero,'color',[(f,shelf_exposure(f,0,0,True)) for f in light])
slide()
shelf_print()
