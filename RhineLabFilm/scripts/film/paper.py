m,t,out=shader('Ivory • travelling helices')
v=node(t,'TexCoord',-1640,0).outputs['Window']
grad=node(t,'VectorMath',-1380,370);grad.operation='DISTANCE';wire(t,v,grad.inputs[0]);grad.inputs[1].default_value=(.58,.68,0)
c=mix(t,mathnode(t,'MULTIPLY',grad.outputs['Value'],1.46,-1150,380,True),col('eae9e5'),col('e3deda'),-880,360)
for i,(n,x,y,angle,strength,vel) in enumerate([(0,1520,602,0,.121,.43),(1,316,650,.795,.116,.35),(0,1690,458,-.59,.052,.32)]):
 a=node(t,'Mapping',-1370,-i*410);a.inputs['Scale'].default_value=(1920,1080,1);a.inputs['Rotation'].default_value[2]=angle
 wire(t,v,a.inputs[0])
 for f in [169,672]:
  k=f-169;X=x+(.04 if i==0 else .18)*k;Y=y+vel*k
  key(a.inputs['Location'],'default_value',f,(225-X*cos(angle)+Y*sin(angle),1100-X*sin(angle)-Y*cos(angle),0))
 div=node(t,'VectorMath',-1090,-i*410);div.operation='DIVIDE';div.inputs[1].default_value=(450,2200,1);wire(t,a.outputs[0],div.inputs[0])
 pat=image(t,'helix%d.png'%n,div.outputs[0],-900,-i*410);pat.extension='CLIP'
 fac=mathnode(t,'MULTIPLY',pat.outputs[0],strength,-600,-i*410)
 c=mix(t,fac,c,col('ffffff'),-430+i*215,260-i*170)
flash=value(t,'Whiteout',0,-480)
for f,x in [(169,0),(645,.02),(651,.1),(659,.5),(666,1)]:key(flash,'default_value',f,x)
wire(t,mix(t,flash,c,col('ffffff')),out)
bed=rect('Background',hud,960,540,1950,1100,m,-10)
