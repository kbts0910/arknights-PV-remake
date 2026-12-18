"""Shared native FONT lockups for the directory, departmental chips and ID cards."""
codes={
 'CMPT':('COMPONENTS CONTROL SECTION',271,78,12.2),
 'STRU':('STRUCTURAL SECTION',315,104,14),
 'NRG':('ENERGY SECTION',125,47,7.7),
 'ECO':('ECOLOGICAL SECTION',123,47,7.7),
 'ORIG':('ORIGINIUM ART SECTION',215,73,11),
 'DEF':('DEFENSE SECTION',114,47,7.7),
 'BSN':('BUSINESS SECTION',168,73,10.8),
 'SCIEN':('SCIENTIFIC INVESTIGATION SECTION',172,47,7.6),
 'HRI':('HUMAN RESOURCES INVESTIGATION SECTION',90,47,7),
 'ENG':('ENGINEERING SECTION',158,60,9.6)}
if 'Silver' not in faces:
 faces['Silver']=b.data.fonts.load(str(root/'assets/private/Section-Silver.otf'))
 faces['Silver'].name='Section / Silver'
def badge(code,x,y,w,c,z=0,p=None,label=True):
 title,design,h,small=codes[code]
 sizek=w/design
 o=group('Section / '+code,x,y,z,p)
 o.scale=(sizek,sizek,sizek)
 def display(k,x,y,w,h):
  if k not in faces:
   faces[k]=b.data.fonts.load(str(root/('assets/private/Section-'+k+'.otf')))
   faces[k].name='Section / '+k
  return text(k,x,y,w,h,c,1,o,k)
 if code=='CMPT':
  display('CMPT',0,0,270,78);display('CTRL',0,69.8,246,78)
  if label:text(title,-1,155.3,274,small,c,1.5,o,'Silver' if scene_name=='kristen' else 'Normal')
 else:
  display(code,0,0,design,h)
  if label:
   if code=='HRI':
    text('HUMAN RESOURCES',0,h+2,90,small,c,2,o,'DemiBold')
    text('INVESTIGATION SECTION',0,h+12,110,small,c,2,o,'DemiBold')
   else:
    width={'DEF':86,'BSN':130,'ENG':134,'STRU':218,'SCIEN':166,'NRG':79,'ECO':102,'ORIG':165}.get(code,.83*design)
    text(title,(design-width)/2,h+h*.08,width,small,c,2,o,'Silver' if scene_name!='directory' and c=='ffffff' else ('Medium' if code=='STRU' else 'DemiBold'))
 return o
def grunge(j=1,a=1):
 return tex('Photographic paper • '+str(j),'surfaces/film'+str(j)+'.png',True,a)
