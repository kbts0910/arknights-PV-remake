"""An oscilloscope, process meter and dossier terminal. Time is absolute."""
s.cycles.pixel_filter_type='BOX'
warn=scene_name=='warning'
s['view_frame']=7810 if warn else 6202
# The second typeface is the plain system face used in the case file.
faces['Console']=b.data.fonts.load(str(root/'assets/private/arial.ttf'))
section('01    CRT ground')
haze('000000')
def glow():
 m,t,out=shader('Residual phosphor')
 xyz=node(t,'TexCoord',-920,111).outputs['Object']
 d=node(t,'VectorMath',-697,98);d.operation='LENGTH';wire(t,xyz,d.inputs[0])
 fac=mathnode(t,'MULTIPLY',d.outputs[1],.00148,-477,220)
 result=mixlist(t,fac,[(0,'040404'),(.194,'030303'),(.326,'020202'),(.573,'000000')],-180,257)
 wire(t,result,out);return m
tile('Tube glow',960,512,1930,1180,glow(),-300)
ice='ffffff'
if warn:
 run('film/denied.py')
else:
 section('02    Login / tachometer')
 tag(6143,'Connection');tag(6156,'Selection');tag(6185,'Haydn');tag(6262,'Fault')
 tag(6278,'Processing');tag(6388,'New record');tag(6554,'Related archive')
 master=group('Optical lock',960,540)
 for f,d in [(6143,232.5),(6244,232.5),(6248,230.1),(6252,223.6),(6256,211.3),(6259,195),(6261,179),(6263,155),(6265,114),(6268,58)]:size(master,f,d/232.5)
 # The tail catches the descending white dot. Length is independent of scale.
 ring=group('Sweep',p=master)
 sweep=orbit('Trace',0,0,232.52,white,2.012,0,ring,start=0,end=360,n=640)
 dot=disc('Current address',232.52,0,1,ice,5,ring)
 # Angle in degrees in screen coordinates. The missing sector decreases from
 # just under half a circle to zero. Last column is the radius of the tracer.
 orbit_keys=[
 (6143,1584,354,309,78),(6147,1221,264,268,67),(6149,1067,213.4,247,59),
 (6150,995.6,191.4,237,54),(6151,928.5,170.3,226,51),(6152,866,151.8,216,47),
 (6153,810.7,135,207,43),(6154,759.9,119.4,196,40),(6155,713.1,105.3,184,38),
 (6156,670.5,92.1,174,35.7),(6157,631.6,80.1,165,33.5),(6158,595.9,69.8,154.6,31.3),
 (6159,563.1,60.5,144.4,29.5),(6160,532.6,51.6,135.4,27.6),(6161,504.7,43.4,127.1,25.6),
 (6162,478.7,35.7,119.4,23.8),(6163,454.7,28.6,112.3,22),
 (6165,411.9,15.9,99.2,18.9),(6166,392.8,10.1,93.3,17.5),(6168,358.8,-.6,82.7,15.2),
 (6170,330.1,-10.1,73.2,12.9),(6172,305.3,-18.6,64.8,10.7),(6175,276.8,-29.8,53.7,8.2),
 (6178,255.7,-39.6,44.3,6.4),(6180,245.7,-45.2,38.6,5.02),(6182,238.5,-50.3,33.6,4.19),
 (6184,233.9,-55,29.2,3.2),(6186,232.5,-59.4,25,2.6),(6188,232.5,-63.3,21.4,2.1),
 (6190,232.5,-66.8,18.2,1.49),(6193,232.5,-71.2,13.7,.98),(6197,232.5,-76.4,9,.05),
 (6201,232.5,-80.6,5.5,.01),(6205,232.5,-84.1,3,.01),(6210,232.5,-87,.4,.01),(6212,232.5,-88,0,.01)]
 for f,rad,angle,gap,d in orbit_keys:
  size(ring,f,rad/232.52)
  rot(ring,f,0,0,-angle)
  size(dot,f,d*232.52/rad)
  key(sweep.data,'bevel_factor_start',f,gap/360)
 fixed=disc('Stationary code',-13.6,-211.3,1,white,4,master)
 for f,k in [(6143,9),(6153,8.32),(6163,7.54),(6172,5.49),(6181,3.02),(6187,1.7),(6191,.01)]:size(fixed,f,k)
 focus=group('Inner sight',p=master)
 for i in [0,180]:
  orbit('Sight',0,0,83.63,white,1.5,3,focus,start=22+i,end=158+i,n=116)
 for f,ang in [(6143,87),(6149,69),(6153,48),(6156,27),(6158,17.4),(6160,11.1),(6163,5),(6166,2),(6169,1.28),(6206,1.28),(6231,.89),(6250,.75)]:rot(focus,f,0,0,ang)
 pair=group('Amber clocks',p=master)
 for sign in [-1,1]:
  orb=disc('Carrier',sign*159.56,0,1,'ef7b10',2,pair)
  for f,q in [(6151,.01),(6153,2.06),(6160,4.63),(6169,6.09),(6184,6.77),(6220,7.3),(6251,7.36)]:size(orb,f,q)
 for f,a0 in [(6151,57.4),(6160,18.7),(6170,-25.4),(6195,-134.7),(6210,-199),(6229,-277.8),(6248,-351.4),(6266,-419)]:rot(pair,f,0,0,-a0)
 visibility(master,(6143,6267))
 faces['Orbit']=b.data.fonts.load(str(root/'assets/private/Visit-Orbit.otf'))
 def retouch(o,centers,font='Orbit',sx=25.15,sy=25.37,base=547.78,dx=0):
  literal=o.data.body
  latin_layout[literal]=[font,sx,sy,base,*[x+dx for x in centers]]
  tune_latin(o,'',literal,0)
  return o
 prompt=text('YOU’VE SELECTED...',-107.7,-7.98,218,15.93,ice,7,master,'Normal',[6156,6157,6159,6160,6161,6162,6162,6163,6164,6165,6166,6167,6168,6170,6171,6171,6176,6181])
 retouch(prompt,[858.5,875,891.5,902.5,913.5,928.5,947.2,961,974.3,987,1001.5,1016,1030,1045.5,1056.5,1062.5,1068.5])
 show(prompt,(6156,6182))
 option='LAB-1 OF HAYDN PHARMACEUTICALS'
 reveal_lab=[6185,6186,6187,6188,6188,6188,6190,6190,6190,6191,6191,6192,6192,6193,6193,6194,6194,6195,6195,6196,6196,6196,6197,6197,6198,6199,6199,6200,6201,6202]
 show(retouch(text(option,-201.55,-7.92,403.57,15.93,ice,7,master,'Normal',reveal_lab),[763,776.5,791.8,805.5,817,836,852,872,887.5,902.5,918.5,934.7,956,969.5,985.2,1000.5,1016,1032.5,1048.7,1064,1078.5,1092.8,1102,1113.5,1129.5,1144,1156]),(6185,6267))
 # Expose the new meter through the disappearing lock.
 exit_curve=[(6247,0),(6252,.25),(6256,.628),(6261,.802),(6265,.977),(6267,1)]
 shade=plate('Acquire new lock',-5,-5,1930,1090,glass('000000',exit_curve),10)
 show(shade,(6247,6267))
 section('03    Meter / 2.37 pixels per frame')
 process=group('Process',956,540,12)
 light=glass('ffffff',[(6262,.00001),(6266,.004),(6269,.027),(6273,.225),(6275,.614),(6278,1)])
 retouch(text('PROCESSING',-68, -7.99,137,15.9,light,2,process,'Normal'),[893,905.7,921,938.5,953.8,966.5,979.5,989,1000.5,1017],dx=4)
 border('Meter',-155,24.03,310,13.97,light,1.86,1,process)
 load_bar=plate('Completed',-155,24.03,1,13.88,light,1.4,process)
 for f in (6262,6382):size(load_bar,f,59+(f-6278)*2.3719,1,1)
 for f,z in [(6262,1.68),(6269,1.47),(6274,1.241),(6278,1)]:size(process,f,z)
 visibility(process,(6262,6382))
 section('04    C-023 / file system')
 run('film/terminal_file.py')
