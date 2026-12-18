"""Original redrawn, transparent busts on separate acrylic leaves.
Only the scan mask changes shape. All art moves rigidly with its carrier.
"""
section('05    Personnel / photographic plate')
art=['parvis','clooney','dorothy','muelsyse'][idx]
subject=['AHRENS PARVIS','FERDINAND CLOONEY','DOROTHY FRANKS','MUELSYSE'][idx]
race=['CAPRINAE','FELINE','ZALAK',''][idx];cm=[168,182,170,169][idx];birthplace=['LEITHANIEN','COLUMBIA','COLUMBIA',''][idx]
right=idx%2
px,py,pw,ph=[(148,18,573,500),(585,35,565,522),(154,27,546,481),(606,33,565,524)][idx]
bx,by,bw,bh=[(658,163,482,156),(28,127,684,164),(625,166,555,142),(238,145,527,156)][idx]
ax,ay,aw,ah=[(648,408,545,202),(68,426,578,208),(633,408,555,194),(118,427,564,202)][idx]
reveal0=[2783,3434,3879,4452][idx]
reveal1=[2797,3448,3896,4468][idx]
names_in=[2760,3416,3860,4417][idx]
info_in=[2837,3474,3916,4472][idx]
typed=[2895,3528,3972,4523][idx]
tag(reveal0,subject);tag(typed,'Personal data')
portrait+=[-8,-1,0,-1][idx]
portrait_frame=group(subject+' / acrylic',px,py,26,board)
photo=group('Scan in',p=portrait_frame)
for f,dx,k in [(0,1050,.76),(3,803,.94),(9,325,1.69),(14,104,1.29),(21,24,1.09),(29,7,1.011),(38,0,1)]:
 shift(portrait_frame,portrait+f,px+dx*(.65 if right else 1),py)
 size(photo,portrait+f,k,1,1)
# Soft, offset slab contacts are physically behind the translucent overlays.
for j in range(3):opalb(18+j*4,8+j*4,pw+5,ph,glass('947c4b',.092),j,photo)
opalb(0,-4,pw+3,ph+5,glass('fffffe',.621),4,photo)
opalb(0,0,pw,ph,tex('Frosted portrait stock','surfaces/ice.png'),6,photo)
opalb(0,-1,pw,4,glass('ffffff',.478),7,photo)
strip=plate('Diffuse scanner',0,0,110,ph,glass('c7dbd5',.37),8,photo)
for f,x,fac in [(portrait+1,0,2),(portrait+8,20,1.4),(portrait+20,45,.008)]:shift(strip,f,x,0);size(strip,f,fac,1,1)
visibility(photo,(portrait,hi))
show(strip,(portrait,portrait+20))
m,t,out=shader('Print / '+subject,'c4ba94')
vec=node(t,'TexCoord',-1350,290).outputs['Generated']
img=image(t,'film/portraits/'+art+'.png',vec,-1070,230)
# Very light dye absorption and a greenish reflective base in the laminated image.
sat=node(t,'HueSaturation',-625,378)
sat.inputs['Saturation'].default_value=[.662,.817,.681,.748][idx];sat.inputs['Value'].default_value=[1.095,.945,1.051,1.005][idx]
wire(t,img.outputs[0],sat.inputs['Color'])
tone=node(t,'MixRGB',-361,283);tone.blend_type='MULTIPLY'
wire(t,sat.outputs[0],tone.inputs[1]);tone.inputs[2].default_value=[(1.,1.05,.954,1),(.996,1.038,.94,1),(.994,1.043,.975,1),(1.,1.052,.942,1)][idx];tone.inputs[0].default_value=1
high=sep(t,vec,1,-1056,-350)
veil=mixlist(t,high,[
 [(0,.042),(.4,.042),(.63,.063),(.81,.068),(1,.058)],
 [(0,.003),(.27,.003),(.54,.008),(.72,.018),(1,.03)],
 [(0,.01),(.25,.029),(.52,.033),(.79,.047),(1,.056)],
 [(0,.001),(.4,.002),(.601,.02),(.76,.037),(1,.046)]][idx],-773,-547)
stock=mixlist(t,high,[
 [(0,.946),(.68,.98),(1,1.)],
 [(0,.899),(.29,.926),(.61,.964),(1,1.)],
 [(0,.98),(.264,.992),(.79,1.),(1,.981)],
 [(0,.817),(.345,.792),(.606,.897),(.731,1.018),(1,1.076)]][idx],-739,-910)
absorb=node(t,'VectorMath',-286,511);absorb.operation='SCALE'
wire(t,tone.outputs[0],absorb.inputs[0]);wire(t,stock,absorb.inputs[3])
colour=mix(t,veil,absorb.outputs[0],col('fdf8ed') if idx==0 else col('fbfdf1'),-35,293)
wire(t,colour,out)
lighting(m,t,img.outputs[1])
# Correct the photographic aperture in the physical plane, accounting
# for the horizontal shortening at the subject's eye line. The sheet,
# its scan, and the ink on top all remain at their calibrated width.
# UV offset, headroom, exposure width in sheet units, vertical bleed.
xo,top,sx,sy=[(.0091,11,.949,1.015),(.0181,6.3,.918,1.047),
              (.033,2.7,.9405,1.024),(-.0201,.78,.985,1.029)][idx]
bust=plate(subject,0,top,pw,ph-top,m,10,photo)
uv=bust.data.uv_layers.new(name='Photographic aperture')
for lp in bust.data.loops:
 v=bust.data.vertices[lp.vertex_index].co
 uv.data[lp.index].uv=((v.x/pw-xo)/sx,1+v.y/((ph-top)*sy))
wire(t,node(t,'TexCoord',-1340,739).outputs['UV'],img.inputs[0]);img.extension='CLIP'
appear(bust,reveal0-1)
run('film/lanyard.py')
run('film/scanner.py')
section('06    Nameplate / '+subject)
pale=glass('fffffc',.344);silk=glass('fefcf6',.887)
op=group('Security fibre',0,0,18,board)
opalb(540 if not right else 106,-12,756 if not right else 1040,78,glass('fffffd',.29),0,op)
text(subject,605 if not right else 142,3,825 if len(subject)>12 else 552,52,glass('adaea3',.113),1,op,'Bold')
stripefill('Security threads',117 if right else 520,99 if right else 84,897 if right else 660,83,op,2,glass('fff7ec',.342),6,.72)
visibility(op,(names_in-5,hi))
ident=group('Director • '+subject,bx+bw*.5,by+bh*.5,70,board)
for f,k in [(names_in,.001),(names_in+2,.157),(names_in+5,.509),(names_in+8,.714),(names_in+12,.814),(names_in+17,.926),(names_in+25,.981),(names_in+34,1)]:
 size(ident,f,k,k,1)
 shift(ident,f,bx+bw*.5-(1-k)*(98 if not right else 57),by+bh*.5-(1-k)*2)
titlegroup=group('ID',-bw/2,-bh/2,0,ident)
opalb(11,13,bw,bh,glass('9d8e72',.206),0,titlegroup)
opalb(0,0,bw,bh,silk,2,titlegroup)
opalb(0,0,bw,54,drk,4,titlegroup)
length=[432,630,503,308][idx]
text(subject,bw-length-24 if idx==3 else 23,12.7,length,29.6,'fefefe',5,titlegroup,'PrintNormal')
bw0=[143,131,141,139][idx]
smallbadge=badge(code,23,84 if idx!=2 else 73,bw0,'121315',6,titlegroup);smallbadge.scale.y*=.796
intro=group('Director',p=board)
top_x=bx+26 if not right else bx+bw-184
for j,k in [(0,771),(3,529),(8,151),(13,47),(19,6),(23,0)]:
 shift(intro,names_in+j-1,top_x+k*(1 if not right else .568),by-43,52)
opalb(0,0,184 if right else 166,23,drk,2,intro,11)
text('DIRECTOR',26,5.6,132 if right else 111,12.4,'fefefc',4,intro,'PrintNormal')
visibility(intro,*windows([2959,3561,4107,4560],names_in-1))
run('film/receipt.py')
lx,ly=[(1021,236),(419,239),(1021,236),(415,232)][idx]
stamp=group('Corporate foil',lx+80,ly+80,49,board)
growth(stamp,[2794,3404,3853,4408][idx],15)
opalb(-82,-82,164,164,glass('fdfbff',.849),0,stamp,13)
opalb(-82,-82,164,164,tex('Impressions','surfaces/ice.png',True,.196),1,stamp)
foil=logo('Gold leaf',0,-4,129,'ed982e',2,stamp,27)
foil.scale.y*=.813
text('RHINE·LAB',-55,29,110,5,'d68b27',2,stamp,'Bold',tracking=9.035)
section('07    Biographical fields')
info=group('Record / Personal information',ax,ay,52,board)
for i,k in [(0,1),(5,.655),(10,.318),(15,.089),(21,.01),(24,0)]:
 shift(info,info_in+i,ax+710*k,ay)
opalb(8,12,aw,ah,glass('998a65',.089),0,info)
opalb(0,0,aw,ah,glass('fffffd',.576),1,info)
border('Depth of jacket',4,6,aw,ah,glass('ffffff',.118),6,2,info)
visibility(info,(info_in,hi))
g=group('Information',48,64,6,info)
text('INFO',0,0,222,51,'ffffff',1,g,'DemiBold')
growth(g,info_in+17,18)
for j in range(3):
 v=group('Access channel',150+j*45,145,4,info)
 v.scale.y=.883
 orbit('Live',0,0,11.5,'ccec5d',2.8,1,v)
 orbit('Segment',0,0,11.5,'aba9ad',2.85,2,v,start=116, end=174)
 growth(v,info_in+28+4*j,11)
cw=204 if not right else 209
detail=group('Personal information',aw-148,102,9,info)
growth(detail,info_in+19,14)
fields=group('Profile',-cw/2,-65,0,detail)
opalb(0,0,cw,134,'ffffff',0,fields)
opalb(9,8,cw-18,17,drk,2,fields)
text('PROFILE',13,12,52,9,'ffffff',4,fields,'Medium',at=(info_in+42,info_in+50))
text('RHINE LAB.LLC.',86,114,cw-99,9,'b4b4af',4,fields)
opalb(9,104,cw-18,1.6,drk,4,fields)
for j,(attr,attr_w,data,dw) in enumerate([('RACE',42,race,101 if idx==0 else 66),('HEIGHT',59,str(cm),31),('POB',32,birthplace,120)]):
 at=typed+j*21;yy=36+25*j
 text(attr,10,yy,attr_w,10.1,drk,4,fields,'Normal',at=(at,at+5))
 if data:text(data,74,yy-1,dw,12.58,drk,4,fields,'Normal',at=(at+4,at+12))
 else:
  for k in range(7):appear(plate('Withheld',74+12.4*k,yy,10,8.2,drk,3,fields),at+4+k)
 if j==1:appear(text('CM',106,yy+4,20,8,drk,3,fields,'DemiBold'),at+13)
cue=group('File progress',274 if not right else 909,617 if not right else 549,77,board)
opalb(0,0,207 if not right else 228,14,drk,0,cue,12 if not right else 0)
growth(cue,info_in+35,32,'x')
go=group('File change',1195,674,90,board)
for dx,dy in [(0,-7),(0,7),(11,0)]:
 poly('Next',[(dx,dy-6),(dx,dy+6),(dx+9,dy)],drk,0,go)
visibility(go,*windows([2970,3585,4029],[2869,3484,3928,4484][idx]))
