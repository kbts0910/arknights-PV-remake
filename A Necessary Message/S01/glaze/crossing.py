"""A drawn three-exposure dissolve F352–361 and a toe lift at F362–364.
The distant sword and traveller fade in different phases. No rigid boot
appears under the first dry wash. Coordinates use the 560-row gate."""
from .pressure import *
from S01.frost.slope import value
SHAPE={
352:[(665,-5),(927,-5),(1005,179),(1027,318),(898,429),(739,324),(684,261)],
356:[(428,-5),(749,-5),(858,302),(1008,521),(962,559),(693,559),(527,313)],
359:[(212,-5),(576,-5),(667,177),(774,334),(700,424),(390,324)],
362:[(96,-8),(369,-8),(473,114),(581,170),(518,284),(281,272),(167,203)]}
def paint_cross(st,n,end,q):
 b,g,r=c.split(q.astype('float32'))
 rng=np.random.default_rng(n*323)
 texture=rng.standard_normal((560,1920),dtype='float32')
 fibre=blur(texture,.91)
 cloud=np.minimum(228.,.84*g+.16*blur(g,.83)+.74*texture+.93*fibre)
 # Ink pressure is measured independently for the light snow and deep sole.
 v=unit((228.-cloud)/np.maximum(1.,228.-np.minimum(cloud*.63,69.)))
 tint=value(cloud,.51*fibre)
 paper=np.float32([228.8,228.,227.7])
 dye=unit((paper+(tint-paper)/np.maximum(.0001,v[:,:,None]))/255.)*255.
 left=mask(SHAPE[n],21)
 stop={352:839.,356:637.,359:392.,362:246.}[n]
 # Stabilise overlap between the sleeve of snow and two rows of straps.
 reserve=v
 def grant(name,a,z):
  nonlocal reserve
  alpha=a*reserve
  reserve=unit((reserve-alpha)/np.maximum(.0001,1.-alpha))
  if alpha.max()<.01:return
  crop(st,f'J0{z}_{name}_{n}',u8(np.dstack((dye,alpha*255.))),19.+z,n,end)
 strip=unit((X-stop+.38*(268.-Y))/36.)
 spray=unit((Y-243.)/149.)*left
 if n==362:
  # The heel is clear of the ground. Avoid the wake used by the plant.
  # Strap centreline runs through x=1001. Heel tip x=808 y=240.
  swing=mask([(767,-8),(1108,-8),(1142,95),(1123,254),(1163,355),(1134,481),
              (1002,456),(887,392),(844,341),(868,227),(849,147),(813,250),
              (769,231),(792,108)],8)
  tongue=mask([(985,-3),(1157,-3),(1141,304),(1075,406),(973,415),(1011,200)],6)
  heel=mask([(773,94),(866,89),(824,251),(762,236)],4)
  metal=mask([(769,-4),(962,-4),(929,38),(851,111),(804,82)],3)
  grant('Laces',tongue*swing,9)
  grant('Buckles',metal*swing,8)
  grant('LiftedHeel',heel*swing,7)
  grant('Instep',swing,6)
  grant('Retreat',left,5)
  grant('Snow',mask([(481,4),(793,0),(847,243),(817,307),(639,290),(522,211)],17),4)
  grant('Crystals',unit((84.-np.abs(Y-432.+.42*(1003.-X)))/62.)*unit((210.-np.abs(X-1021.))/86),3)
  grant('Ground',1.,0)
  return
 if n==352:grant('Fragments',mask([(693,145),(769,92),(922,146),(947,342),(751,376)],12.)*.72,9)
 grant('Powder',spray*unit((g-120.)/73.)*.83,8)
 grant('Straps',left*strip,7)
 grant('Sole',left,6)
 grant('Traveller',unit((171.-np.hypot(X-1227.,Y-139.))/45.),5)
 grant('Sword',unit((111.-np.abs(X-1708.))/33.)*unit((474.-Y)/52.),4)
 grant('Obelisk',unit((145.-np.abs(X-1546.))/56.)*unit((389.-Y)/82.),3)
 grant('Branch',unit((530.-X)/149.)*unit((404.-Y)/105.),2)
 grant('Rocks',unit((X-913.)/180.)*unit((Y-219.)/140.),1)
 grant('Ice',1.,0)
def build():
 st=Stack(T,352,364,256,(1920,560))
 bg=fabric();bg=np.maximum(0,bg.astype('int16')-1).astype('uint8')
 st.still('J_Base',bg,18.,352,364,-171,0)
 for n,q in grab([352,356,359,362]):
  paint_cross(st,n,{352:356,356:359,359:362,362:365}[n],q)
 st.dump('cross.json')
 print('Crossing plates',len(st.layers))
if __name__=='__main__':build()
