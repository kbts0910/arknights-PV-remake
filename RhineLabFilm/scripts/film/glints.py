"""Synthetic reflection cards and celluloid for the specimens."""
from surface import save,A
import cv2,numpy as np
def cap():
 y,x=np.mgrid[-1:1:1024j,-1:1:1024j].astype('float32')
 rad=np.hypot(x,y)
 a=np.arctan2(y,x)
 def gauss(X,Y,u,v,theta=0):
  dx=x-X;dy=y-Y
  return np.exp(-.5*(((dx*np.cos(theta)+dy*np.sin(theta))/u)**2+((dy*np.cos(theta)-dx*np.sin(theta))/v)**2))
 for name in ['pearl','water','obsidian','latex','steel']:
  arr=np.full((1024,1024,3),[238,229,223],'float32')
  def blend(c,mask):
   arr[:]+=(np.array(c)-arr)*np.clip(mask,0,1)[...,None]
  def ring(centre,s):
   return np.exp(-.5*((rad-centre)/s)**2)
  white=[255,255,254]
  if name in ['water','pearl']:
   dark=[144,118,98] if name=='pearl' else [100,83,70]
   blend(white,gauss(.22,-.05,.45,.42)*.88+.37*gauss(-.35,.48,.44,.1))
   blend(dark,ring(.833,.108)*(.44-.4*np.cos(a-.29)))
   blend(dark,gauss(-.49,.38,.24,.16,.21)*.56+gauss(-.36,-.51,.19,.16,.88)*.27+gauss(.47,.2,.25,.44)*.129)
   blend(white,.54*gauss(.7,.03,.37,.69))
   blend([208,181,157],.51*gauss(-.18,.62,.55,.096,.085)+ring(.936,.019)*.884)
   blend(white,gauss(-.07,.747,.46,.109,-.08)*1.08+gauss(.266,.465,.185,.056,-.31)*.78+gauss(-.38,-.28,.117,.19,.35)*.39)
   blend(dark,gauss(.41,-.587,.186,.097,.79)*.307+gauss(-.42,.29,.109,.059)*.25)
   for i in range(5):
    blend(white,gauss(.42+i*.03,-.64+.041*i,.017,.059,-.8)*.684)
   blend(white,ring(.901,.051)*(.536+.474*np.cos(a+1.8))+ring(.84,.029)*gauss(-.41,-.692,.26,.22))
   blend([104,76,50],ring(.981,.012)*(.56-.49*np.cos(a+1.6)))
   blend(white,ring(.993,.005))
   if name=='water':
    blend([120,105,84],gauss(.36,-.55,.365,.073,-.617)*.5+ring(.717,.046)*gauss(.18,.56,.24,.15)*1.23)
    blend(white,gauss(.23,-.385,.583,.081,-.6)+gauss(-.55,.31,.48,.091,.756)*1.32)
  else:
   if name=='obsidian':
    arr[:]=[56,53,54]
    blend([23,23,24],np.sin(a*7+rad*3)*.54-.06+gauss(-.61,.21,.33,.45))
    blend([99,94,91],.51*gauss(.02,-.71,.44,.145,-.12)+.51*gauss(.74,.4,.14,.178)+.44*gauss(.15,.32,.13,.444,-.29))
    blend([210,206,201],gauss(-.42,-.45,.098,.261,.56)*.91+ring(.92,.008)*.92)
    blend([243,241,239],gauss(.57,.41,.25,.039,-.34)+gauss(-.24,.7,.078,.15,.1)*.81)
    blend([149,144,140],(np.cos(a*16+rad*2)>.972)*gauss(-.36,.2,.35,.59)*.362)
   else:
    arr[:]=[193,185,171] if name=='steel' else [236,236,236]
    blend([80,77,69],ring(.86,.061)*.61+gauss(-.5,.32,.36,.15,-.2)*.45)
    blend(white,gauss(.04,-.36,.72,.23,.16)*.97+gauss(.39,.55,.26,.105,-.24))
    blend([38,37,35],ring(.94,.02)*.75)
    blend(white,ring(.972,.043)*.84+gauss(-.69,-.12,.02,.57)*.85)
  save(name,arr)
def quartz():
    # Studio reflection field expressed in camera-space normals. The
    # fine arcs are the upper and lower edges of a long strip light.
    y,x=np.mgrid[-1:1:896j,-1:1:896j].astype('float32')
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    rng=np.random.default_rng(25491)
    def ring(u,w):
        return np.exp(-.5*((r-u)/w)**2)
    def box(u,v,w,h,p=0):
        dx=x-u;dy=y-v
        return np.exp(-.5*(((np.cos(p)*dx+np.sin(p)*dy)/w)**2+((np.sin(p)*dx-np.cos(p)*dy)/h)**2))
    def add(color,mask):
        card[:]+=(np.array(color)-card)*np.clip(mask,0,1)[...,None]
    for tube in (False,True):
        card=np.full((*x.shape,3),[232,224,216],'float32')
        white=[255,255,255]
        add([250,245,241],box(.16,-.21,.456,.73)*.86+box(.03,.28,.71,.227)*.23)
        add([159,135,116],box(-.62,-.176,.246,.597,.38)*.93)
        add([132,108,97],ring(.736,.106)*(.22-.21*np.cos(a-.54)))
        add([255,242,231],ring(.878,.125)*.59+.257*box(-.492,.286,.171,.48,-.23))
        add([167,143,121],ring(.946,.046)*(.43+.29*np.cos(4*a+1)))
        add(white,box(-.11,.66,.46,.11,-.046)*1.33+box(.48,.27,.14,.42,.67)*.37)
        add([114,93,84],ring(.973,.016)*(.443+.376*np.cos(5*a-.74)))
        add(white,ring(.996,.0085)*.931)
        add(white,box(-.433,-.745,.325,.037,-.58)*.92+box(-.526,.451,.145,.034,.354)*.61)
        add([115,84,57],ring(.863,.021)*box(-.47,.40,.153,.56)*.547)
        add(white,ring(.842,.013)*box(-.55,.37,.318,.371)*.86)
        for u,v,w,h,p in [(-.61,-.48,.076,.04,-.48),(-.58,-.59,.067,.019,-.91),
                          (-.81,-.36,.018,.029,.774),(-.327,.272,.12,.053,.105),
                          (-.29,.377,.043,.021,-.19),(-.116,.36,.036,.016,0),
                          (-.574,-.102,.033,.009,.411),(.49,.523,.022,.024,-.16)]:
            add(white,box(u,v,w,h,p)*.771)
        if tube:
            card[:]=[241,234,229]
            add([201,179,166],np.clip(.21+np.cos(a+.134)*.34+np.cos(2*a)*.14,0,1))
            add([151,115,92],ring(.896,.104)*(.636+.166*np.sin(2*a)))
            add([108,77,66],ring(.972,.045)*(.556-.189*np.cos(3.7*a)))
            add(white,ring(.667,.138)*.68+ring(.993,.007)*1.03+ring(.33,.211)*.263)
        noise=cv2.resize(rng.normal(0,1,(156,156)).astype('float32'),(896,896),interpolation=2)
        card+=noise[...,None]*(1.39+15*ring(.924,.053)+29*box(-.78,-.41,.048,.105,.38))[...,None]
        save('tapered' if tube else 'quartz',card)

if __name__=='__main__':cap();quartz()
