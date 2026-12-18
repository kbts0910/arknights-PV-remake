"""FIB focal section. Move a narrow sampling band through 3D granular media."""
def tissue():
 m,t,out=shader('Section • membrane / lumen')
 xyz=node(t,'TexCoord',-2700,120).outputs['Generated']
 n=image(t,'film/surfaces/medium.png',xyz,-2370,-50);n.image.colorspace_settings.name='Non-Color'
 gap=sep(t,n.outputs[0],0,-2050,30)
 thickness=sep(t,n.outputs[0],1,-2050,-230)
 grey=sep(t,n.outputs[0],2,-2050,-460)
 v=node(t,'VectorMath',-2340,540);v.operation='ADD';wire(t,xyz,v.inputs[0])
 for f,u,w,d in [(6886,0,0,0),(6896,-.002,-.003,.006),(6914,.002,0,.013),(6933,.003,.006,.023),(6946,.002,.005,.033),(6969,.006,.004,.049),(6984,.003,.007,.059),(7002,.004,.012,.07),(7016,.006,.013,.085)]:
  key(v.inputs[1],'default_value',f,(u,w,d))
 def granule(name,size,detail,distort,y):
  noise=node(t,'TexNoise',-1860,y);noise.noise_dimensions='3D';noise.label=name
  wire(t,v.outputs[0],noise.inputs[0])
  for k,val in [('Scale',size),('Roughness',.51),('Detail',detail),('Distortion',distort)]:noise.inputs[k].default_value=val
  return noise.outputs[0]
 coarse=granule('Cell walls',14,2.3,.33,860)
 fine=granule('Nuclei',38,2.2,.26,400)
 flowing=node(t,'VectorMath',-1500,1200);flowing.operation='SCALE'
 wire(t,node(t,'TexNoise',-1850,1410).outputs['Color'],flowing.inputs[0])
 warp=flowing.inputs[0].links[0].from_node
 warp.inputs['Scale'].default_value=21;warp.inputs['Detail'].default_value=1.35
 wire(t,v.outputs[0],warp.inputs[0])
 wire(t,.077,flowing.inputs[3])
 shot=node(t,'VectorMath',-1280,1050);shot.operation='ADD'
 wire(t,v.outputs[0],shot.inputs[0]);wire(t,flowing.outputs[0],shot.inputs[1])
 granules=node(t,'TexVoronoi',-1070,1350);granules.voronoi_dimensions='3D';granules.feature='SMOOTH_F1'
 wire(t,shot.outputs[0],granules.inputs['Vector']);granules.inputs['Scale'].default_value=19
 granules.inputs['Smoothness'].default_value=.165
 depth=mathnode(t,'MULTIPLY',granules.outputs['Distance'],-.521,-818,1260)
 bodies=mathnode(t,'ADD',depth,.785,-616,1260)
 fractal=mix(t,.52,coarse,fine,-1500,720)
 den=mix(t,.586,fractal,bodies,-1220,785)
 # Threshold is tied to the carriage, not the object scale.
 trough=variable(t,[(6886,-.129),(6898,-.091),(6907,-.044),(6919,-.039),(6931,-.029),(6944,-.006),(6961,.018),(6976,.046),(7016,.062)],'Stage / focal depth',-1850,-720)
 bias=mathnode(t,'MULTIPLY',thickness,.105,-1670,-75)
 margin=mathnode(t,'MULTIPLY',gap,-.22,-1660,-331)
 start=mathnode(t,'ADD',bias,trough,-1410,-55)
 offset=mathnode(t,'SUBTRACT',start,.079,-1250,-55)
 density=mathnode(t,'ADD',den,offset,-980,620)
 net=mathnode(t,'ADD',density,margin,-780,510)
 a=mixlist(t,net,[(.18,'111111'),(.31,'181818'),(.385,'1d1d1d'),(.427,'282828'),(.469,'111111'),(.483,'0d0d0d'),(.516,'717171'),(.54,'adadad'),(.567,'9a9a9a'),(.593,'444444'),(.624,'868686'),(.702,'cbcbcb'),(.81,'aeaeae')],-540,720)
 b1=mixlist(t,den,[(.21,'8e8e8e'),(.398,'979797'),(.48,'acacac'),(.54,'9f9f9f'),(.569,'4a4a4a'),(.617,'0a0a0a'),(.662,'686868'),(.707,'a4a4a4'),(.79,'b9b9b9')],-580,310)
 b2=mixlist(t,grey,[(.16,'585858'),(.46,'858585'),(.57,'929292'),(.88,'b7b7b7')],-570,-280)
 fade=variable(t,[(6959,0),(6968,.042),(6973,.075),(6978,.29),(6984,.69),(6994,1)],'Bright field',-350,-710)
 wash=mathnode(t,'MULTIPLY',gap,1.86,-230,-331,True)
 neg=mix(t,wash,b1,b2,-35,160)
 shade=mix(t,.32,neg,b2,152,-100)
 # A faint second, deeper layer is visible between the membranes.
 sub=mixlist(t,fine,[(0,'111111'),(.48,'161616'),(.57,'363636'),(.644,'8a8a8a'),(.73,'a5a5a5')],-340,1180)
 deep=variable(t,[(6886,.078),(6896,.097),(6915,.076),(6944,.041),(6961,.01)],'Underlayer',-340,1300)
 a=mix(t,deep,a,sub,-94,697)
 contraction=variable(t,[(6886,.20),(6930,.285),(6956,.435),(6979,.615),(7016,.07)],'Closing crescent',-450,-1490)
 pg=mathnode(t,'SUBTRACT',gap,contraction,-230,-1330,True)
 patch=mixlist(t,pg,[(0,.0),(.05,.05),(.36,.91),(.57,1)],-160,-980)
 tint=mixlist(t,variable(t,[(6886,.54),(6957,.54),(6966,.46),(6977,.15),(6988,.28),(7016,.34)],'Lacunae',-440,-1200),[(0,'323232'),(.54,'acacac')],20,-850)
 result=mix(t,patch,mix(t,fade,a,shade,375,290),tint,410,10)
 wire(t,result,out)
 return m
slide=disc('Field diaphragm',934,535,483,tissue(),-5,segments=340)
for f,x,y,w in [(6886,934,535,479),(6890,933,535,467),(6898,933,536,464),(6941,933,537,464),(7016,932,537,464)]:
 shift(slide,f,x,y);size(slide,f,w/483)
# Larger lacunae at the crossover between bright and dark field.
def lacuna():
 m,t,out=shader('Nucleoli • absorption')
 co=node(t,'TexCoord',-1940,290).outputs['Object']
 wave=node(t,'TexNoise',-1540,120);wave.inputs['Scale'].default_value=2.421
 wire(t,co,wave.inputs[0]);wave.inputs['Detail'].default_value=1.77
 jitter=mathnode(t,'MULTIPLY',wave.outputs[0],.6,-1310,90)
 dist=node(t,'VectorMath',-1510,450);dist.operation='LENGTH';wire(t,co,dist.inputs[0])
 d=mathnode(t,'ADD',dist.outputs[1],jitter,-1050,210)
 q=mixlist(t,d,[(.28,'686868'),(.48,'464646'),(.64,'0f0f0f'),(.82,'040404'),(.99,'393939'),(1,'555555')],-510,240)
 a=mixlist(t,d,[(0,1),(.855,.99),(.99,.0)],-380,-150)
 wire(t,q,out);alpha(t,a)
 return m
mat=lacuna()
for j,(x,y,rx,ry,delta) in enumerate([(944,481,78,74,0),(698,676,70,76,9),(942,706,62,58,9),(1028,782,90,81,14),(834,686,60,53,11),(1218,429,46,42,21),(766,740,48,45,18),(880,857,70,84,17),(980,888,64,61,11),(849,588,39,41,8),(766,523,60,46,25),(1135,530,38,80,4)]):
 o=disc('Lacuna %02d'%j,x,y,1,mat,-4+.09*j)
 for f,scale0 in [(6911,.005),(6929,.41),(6939,.88),(6953,1.025),(6962,1.086),(6973,.89),(6982,.61),(6994,.015)]:
  u=f+round(delta*(1-ramp(f,6940,6960)))-round(delta*.53*ramp(f,6971,6986))
  size(o,u,rx*scale0,ry*scale0,1)
  shift(o,u,x+6*sin((u-6956)*.048+j),y+4*cos(j+x+u*.031));rot(o,u,z=66*j+u*.96)
tile('Black carrier',960,540,1950,1110,'000000',-50)
