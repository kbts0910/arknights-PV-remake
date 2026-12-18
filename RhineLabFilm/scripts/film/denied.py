"""Terminal interruption. Each flash and status square is a timing cue."""
for f,nm in [(7663,'Resynchronise'),(7670,'Alert'),(7686,'Illegal access'),(7736,'Forbidden'),(7772,'Log out'),(7828,'Tube collapse')]:tag(f,nm)
section('02    Warning / carriage')
bar=group('Message / expanded scan',0,0,2)
amber='f08106'
border('Outline',.4,434.4,447.9,59.1,'e58338',1.18,1,bar)
for x in (0,433.15):plate('Terminal edge',x,434.16,15.55,59.65,amber,2,bar)
notice=text('WARNING',106.97,446.21,237.28,36.71,amber,3,bar,'Console',[7670,7671,7673,7676,7680,7684,7688])
latin_layout['WARNING']=['Console',66.54,67.15,482.20,*[x+225 for x in (865,905,941.5,976,1001,1026,1063)]]
tune_latin(notice,'','WARNING',0)
notice.location.y-=540
for i,(x,x1) in enumerate([(-504,624),(-26,873),(292,986),(454,1049),(548,1088),(607,1113),(645,1132),(672,1145),(691,1155),(704,1162),(713,1167),(720,1171),(725,1175),(728,1177),(730,1179),(732,1180),(733,1181),(733.7,1182),(734.4,1183),(735,1183.9)]):
 f=7670+i
 size(bar,f,(x1-x)/448.9,1,1)
 shift(bar,f,x,0)
visibility(bar,(7670,7827))
section('03    Alert / flashes')
flash=group('Exclamation mark',217.52,380.2,3,bar)
tri=[(-28.37,22.11),(-1.75,-23.81),(0,-24.55),(1.75,-23.81),(28.38,22.11),(27.91,23.59),(26.18,24.63),(-26.47,24.63),(-27.94,23.92)]
stroke('Amber outline',tri,'e49254',1.45,1,flash,True)
poly('Exclamation',[(-1.61,-6.83),(1.58,-6.83),(.21,10.09),(-.2,10.09)],'ef9b55',1,flash)
disc('Exclamation dot',0,11.6,.56,'ef9b55',1,flash)
visibility(flash,(7671,7671),(7673,7673),(7675,7675),(7677,7677),(7679,7679),(7681,7681),(7683,7683),(7688,7690),(7694,7696),(7700,7702),(7706,7708),(7712,7713),(7717,7719),(7723,7725),(7729,7731),(7735,7737),(7740,7740),(7743,7745),(7749,7751),(7755,7757),(7761,7763),(7767,7768),(7772,7774),(7778,7780),(7784,7786),(7790,7792),(7798,7800),(7804,7806),(7810,7812),(7816,7818),(7822,7823))
section('04    Revocation')
for txt,x,y,w,a,z,check in [
 ('ILLICIT ACCESS DETECTED',737,512.94,185.18,7686,7733,7735),
 ('PERMISSION DENIED',736.65,536.94,143.7,7736,7770,7772),
 ('EXITING THE DATABASE PORTAL',735.66,588.98,227.47,7772,7814,7815)]:
 line=text(txt,x,y,w,10.16,white,2,None,'Console',(a,z))
 show(line,(a,7827))
 box=border('End of record',1174.23,y-1.98,8.66,8.83,white,1.13,1)
 show(box,(check,check),(check+2,check+2),(check+4,check+6),(check+8,7827))
section('05    CRT collapse')
# Phosphor decay along the once illuminated scanline.
tail=gradient('Afterimage',[(0,'000000'),(.035,'797979'),(.083,'fefefe'),(.914,'ffffff'),(.967,'838383'),(1,'000000')],0)
for f,x,w,h,c in [(7828,960,2520,88,1),(7829,976,1814,38,1),(7830,971,1254,14,.98),(7831,968,890,8,.654),(7832,967,632,7,.105)]:
 show(tile('Sweep',x,540,w,h,tail,5),(f,f))
 if c<1:show(plate('Fade',0,0,1920,1080,glass('000000',1-col((round(255*c),0,0))[0]),8),(f,f))
show(plate('Off',0,0,1920,1080,'000000',7),(7833,7833))
