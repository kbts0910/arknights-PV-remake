"""The near archive rack has two movements.
The whole line advances by 20 positions per seek. The short ripple
around the selected file runs in the opposite direction to transport.
"""
rest,flip=read('film/fan.json')['intro' if is_intro else 'archive']
peaks=([1945,2064,2183] if is_intro else
       [2453,2591,2842,3180,3467,3948,4047,4244,4505,4754,4892,5015,5139])
peaks=[f for f in peaks if lo-85<=f<=hi+40]
# Lead edge of the sequence, in source time. A seek is cut across two
# cameras in four places. Keep exactly the same phase on both sides.
fetches=[a for a in [2664,2970,3252,3559,3771,4113,4328,4626] if lo-86<=a<=hi]
entry_feed=[(1853,-21.18),(1854,-17.61),(1855,-14.53),(1856,-12.13),(1857,-9.83),(1858,-8.21),
            (1859,-6.97),(1860,-5.94),(1861,-5.3),(1862,-4.53),(1863,-3.99),(1864,-3.45),
            (1865,-3.17),(1866,-2.79),(1867,-2.43),(1868,-2.17),(1869,-2.01),(1870,-1.79),
            (1871,-1.63),(1872,-1.45),(1874,-1.27),(1876,-1.11),(1878,-1.03),(1881,-1.),
            (2316,-1.),(2320,-1.27),(2322,-1.53),(2324,-2.01),(2325,-2.25),(2326,-2.67),
            (2327,-3.17),(2328,-3.65),(2329,-4.37),(2330,-5.07),(2331,-6.23),
            (2332,-7.79),(2333,-9.23),(2334,-11.89),(2335,-14.51),(2336,-18.),(2337,-21.6)]
pick_up=[(2363,-2.8),(2364,-2.20),(2365,-1.60),(2366,-1.34),(2367,-1.16),(2368,-1.02),
         (2370,-.82),(2373,-.46),(2375,-.30),(2378,-.16),(2381,-.06),(2384,0)]
advance=[(0,0),(7,0),(8,.02),(9,.06),(10,.14),(11,.24),(12,.38),(13,.60),
         (14,.82),(15,1.06),(16,1.36),(17,1.78),(18,2.18),(20,3.20),(22,4.42),
         (24,5.84),(26,7.30),(28,8.80),(30,10.18),(32,11.50),(34,12.58),
         (36,13.74),(38,14.66),(40,15.54),(42,16.26),(44,16.98),(46,17.62),(48,18.14),(49,18.40)]
stop=[(50,18.70),(51,18.84),(52,18.92),(55,19.12),(58,19.30),(61,19.50),
      (65,19.66),(70,19.82),(74,19.90),(78,19.96),(82,20.)]
fast_stop=[(50,18.68),(51,18.9),(52,19.12),(55,19.36),(58,19.56),(61,19.74),
           (65,19.86),(70,19.98),(72,20.)]

def runout(f):
 if is_intro:return sample(f,entry_feed)
 if f<2385:return sample(f,pick_up)
 for a in fetches:
  if a<=f<=a+82:
   if a==2664:
    tail=[(50,18.68),(51,18.9),(52,19.04),(54,19.18),(58,19.42),(63,19.66),
          (70,19.86),(74,19.94),(81,20.)]
   elif a in (4113,4626):tail=fast_stop
   else:tail=stop
   return sample(f-a,advance+tail)
 return 0

def rail_pose(row,u):
 # Cubic interpolation through the measured 3-D rotations. The continuous
 # path extends past the film gate. Wrap the stock completely out of shot.
 i=max(0,min(len(row)-2,int(floor(u))))
 t=u-i
 if t<0 or t>1:
  return [lerp(v0,v1,t) for v0,v1 in zip(row[i],row[i+1])]
 points=[row[max(0,min(len(row)-1,i+j))] for j in (-1,0,1,2)]
 return [lerp(v,w,smooth(t))+.5*t*(1-t)*((w-a)*(1-t)-(d-v)*t) for a,v,w,d in zip(*points)]

def rack_pose(u,f):
 a0=rail_pose(rest,u)
 b0=rail_pose(flip,u)
 dt=(3.37-u)*3.27 if is_intro else (4.31-u)*2.72
 k=max([0]+[smooth(f,j+dt-6.15,j+dt+6.15)*(1-smooth(f,j+dt+46,j+dt+59)) for j in peaks])
 return [lerp(v,w,k) for v,w in zip(a0,b0)]

times={lo,hi}
def span(x,y):
 times.update(range(max(lo,x),min(y,hi)+1))
for a in peaks:span(a-39,a+83)
if is_intro:
 span(1852,1883)
 span(2314,2338)
else:
 span(2360,2387)
 for a in fetches:span(a-2,a+84)
time_map=[(f,runout(f)) for f in sorted(times)]
for i in range(20):
 plane=screen_layer('Distance %02d'%i,410)
 anchor=group('Leaf %02d'%i,p=plane)
 anchor.scale.z=.282
 mount=group('Torque %02d'%i,p=anchor)
 page=group('Archive jacket %02d'%i,p=mount)
 page.instance_type='COLLECTION'
 page.instance_collection=artwork
 # A short strobe indexes the fan while the titles track in long exposure.
 page.cycles.use_motion_blur=False
 start=None
 gates=[]
 for f,advance0 in time_map:
  u=(i+advance0+3)%20-3
  in_gate=-1.8<u<(9.2 if is_intro else 12.5)
  if is_intro:
   # Slot 18 is the leading edge of the first load.
   in_gate=in_gate and 1854<=f<=2336
   if f<1857 or f>=2335:in_gate=in_gate and u<=19.05+advance0
   if f==1854:in_gate=-1.8<=u<3.72
   if f==1855:in_gate=-1.8<=u<6.54
  elif scene_name=='structure':in_gate=in_gate and f>=2365
  if in_gate and start is None:start=f
  if not in_gate and start is not None:
   gates.append((start,f-1))
   start=None
  if not -2.7<u<(10.45 if is_intro else 13.8):continue
  x,y,mag,tilt,turn,spin,elongation=rack_pose(u,f)
  depth=403+u*72
  ratio=1-depth/film_lens
  shift(plane,f,960*(1-ratio),540*(1-ratio),depth)
  size(plane,f,ratio)
  shift(anchor,f,x,y)
  size(page,f,mag,mag*elongation,mag)
  rot(mount,f,tilt,turn,spin)
 if start is not None:gates.append((start,hi))
 if gates:show(page,*gates)
 else:page.hide_viewport=page.hide_render=True
