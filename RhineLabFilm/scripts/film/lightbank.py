"""Illumination of the individual ranks in the long shot.
Each object stores three exposure controls (hinge, midpoint, foot) and
the strength of the internal lamp. They interpolate in time independently
of the mechanics, so the searching light can travel through a static rank.
"""
def shelf_exposure(f,l,n,under=False):
 a=abs(n)
 def falloff(rows):
  i=min(len(rows)-1,max(0,a))
  return rows[i]
 def gel(x,y,u):
  return tuple(lerp(k,m,u) for k,m in zip(x,y))
 def white(c,fac):
  return gel(c,(229,229,229),min(1,max(0,fac)))
 # Initial throw of light and completion of the wave.
 if not l:
  rising=falloff([(210,213,217),(202,215,228),(183,208,223),(170,201,218),(162,191,213),
   (159,184,209),(154,178,204),(152,173,201),(151,171,199),(149,170,198),(149,169,197),(149,170,195)])
  crest=falloff([(211,220,227),(177,200,228),(171,190,225),(167,182,220),(165,176,216),(162,171,210),
   (160,167,205),(158,163,198),(157,161,193),(155,159,189),(154,158,187),(153,157,184),(152,156,183)])
  picked=falloff([(220,218,218),(198,201,217),(168,183,212),(153,170,206),(145,163,203),(142,158,199),
          (140,154,195),(136,151,190),(134,146,186),(132,145,183)])
  turning=falloff([(216,218,217),(207,211,209),(202,191,202),(177,173,204),(156,164,201),(151,155,196),
                 (148,149,191),(144,146,188)])
  faceon=falloff([(221,222,222),(215,214,215),(188,199,205),(165,180,201),(148,167,196),(137,156,192),(133,148,189)])
  if n<0:
   rising=(214,219,222)
   crest=(214,221,225)
   picked=(213,219,224)
   turning=(212,218,223)
   faceon=(215,222,226)
  c=gel(rising,crest,smooth(f,755,784))
  if n>=4:
   c=gel(c,(136,145,194),.816*smooth(f,817,829)*(1-smooth(f,834,844)))
  c=gel(c,picked,smooth(f,818,833))
  c=gel(c,turning,smooth(f,941,969))
  c=gel(c,faceon,smooth(f,970,1009))
  if n==1:c=gel(c,(201,205,224),smooth(f,819,824)*(1-smooth(f,831,840)))
  if n<0:c=white(c,.75*smooth(f,955,981))
 elif l<0:
  rising=falloff([(211,214,221),(198,212,213),(178,191,195),(162,173,184),(151,165,177),
   (149,156,172),(146,154,166),(144,151,163),(142,151,161),(141,149,160)])
  crest=falloff([(201,212,206),(183,193,162),(171,179,152),(164,169,143),(160,161,137),(159,157,134),
   (157,153,132),(155,150,127),(153,146,125),(151,145,123),(151,143,122)])
  if n<0:rising=(214,222,224);crest=(211,219,223)
  if l==-2:
   rising=gel(rising,(172,156,144),.735*smooth(n,0,6))
   crest=gel(crest,(160,159,137),.28)
  c=gel(rising,crest,smooth(f,754,783))
  c=white(c,.959*smooth(f,828,853))
 else:
  rising=falloff([(229,229,229),(228,229,229),(226,229,229),(222,228,229),(216,227,229),
   (212,226,229),(210,226,229),(206,226,229),(203,225,229)])
  crest=falloff([(189,223,227),(197,225,229),(196,218,229),(195,213,227),(188,211,226),(184,207,225),
    (181,205,225),(180,202,224),(176,201,224),(174,201,224),(172,200,224)])
  picked=falloff([(202,221,225),(188,214,222),(182,202,221),(175,194,218),(168,187,216),
   (165,185,215),(160,180,213),(153,176,211),(149,173,209),(147,170,208)])
  if n<0:rising=(224,229,229);crest=(208,222,225);picked=(205,218,223)
  c=gel(rising,crest,smooth(f,757,785))
  c=gel(c,picked,smooth(f,816,834))
  if l>1:c=white(c,.563)
  c=white(c,.978*smooth(f,949,978))
 # Feather the ends of the moving array before the return.
 if n<0:
  if l==0:c=white(c,.44*smooth(a,3,15))
  if l>0:
   # Beyond the central V the two remote banks rise again, lit by
   # weak reflections from the same soft box as the primary shelf.
   where=sample(f,[(744,.0),(767,.062),(791,.10),(816,.13),(832,.87),(842,1),(948,1),(971,.16),(991,0)])
   d=gel((221,226,227) if l==1 else (224,228,229),
         (214,212,219) if l==1 else (210,220,227),where)
   c=white(d,.897*smooth(a,21,36)*smooth(f,743,757)*(1-.774*where))
 if l>0:c=white(c,.84*smooth(f,952,979))
 if n>0 and l==0:
  c=tuple(q-2.3-(3.9 if i<2 and n<=6 else 2.3)*smooth(f,798,820)*(1-smooth(f,827,842)) for i,q in enumerate(c))
 if n<0 and l<0:c=white(c,smooth(f,818,839))
 if l==0 and n<0 and f<769:c=white(c,.086)
 if l==1 and n>0 and f>=830:c=tuple(q-2.8 for q in c)
 at=sample(f,[(744,9),(751,9.37),(762,9.87),(770,11.4),(780,12.8),(815,13.4),(842,14.0)])
 if l==1:at-=1.6
 if n>0:c=white(c,smooth(n,at,at+4.17))
 lamp=0.
 if n==0:
  lamp=sample(f,[(744,.74),(753,.86),(763,.84),(778,1.),(828,.94),(940,.87),(966,.58),(986,0)])
  if l>0:lamp*=.76
  if l>1:lamp*=.216
 if under:lamp=sample(f,[(771,.73),(786,.81),(837,.9),(863,.72),(948,.7),(969,.52),(990,0)])
 if f<769 and not under:
  # The travelling lamp passes each label on its way to zero. When
  # exposure falls on a boundary two adjacent trays are half lit.
  centre=sample(f,[(715,-19.),(717,-17.93),(719,-17.6),(721,-16.5),(723,-15.95),(725,-15.02),
       (727,-14.),(729,-12.84),(730,-12.),(731,-11.),(733,-10.),(735,-9.),(737,-8.),(739,-7.),
       (741,-6.),(742,-5.),(743,-4.7),(744,-4.),(745,-4.),(746,-3.),(747,-3.),(748,-2.6),(749,-2.),
       (750,-2.),(751,-1.6),(752,-1.),(755,-1.),(756,-.33),(757,0)])
  hot=exp(-.5*((n-centre)/.485)**2)
  lamp=lerp(.91*hot*smooth(f,715,718)*(.68 if l>1 else 1.),lamp,smooth(f,757,769))
  # Grazing sky, milky transmission below the leading bank. Turn from
  # the pale face to the dark face as the ridge folds over.
  start=[(194,183,168),(193,183,166),(215,199,166),(214,205,197)][max(0,l+1)]
  flare=[(214,202,195),(213,209,191),(209,195,188),(216,211,212)][max(0,l+1)]
  still=[(213,219,213),(210,210,212),(209,211,207),(219,219,222)][max(0,l+1)]
  pulse=[(172,159,168),(185,177,167),(195,189,187),(204,203,202)][max(0,l+1)]
  wake=[(218,205,198),(208,202,197),(214,209,211),(215,218,226)][max(0,l+1)]
  x=slide_centre(f,max(-1,l))+n*[88.,78.,70.,63.][max(0,l+1)]
  r=gel(start,flare,smooth(f,676,682.86))
  r=gel(r,pulse,smooth(f,685,696))
  r=white(r, .12*smooth(f,690,696)*(1-smooth(f,699,704)))
  r=gel(r,still,smooth(f,699,707))
  r=gel(r,wake,smooth(f,721,731))
  r=white(r,.67*smooth(f,695,702)*(1-smooth(f,703,707))*(1-smooth(x,135,1530)))
  if f>=694:r=tuple(q-(17 if l<=0 else 10)*smooth(f,704,711)*smooth(x,941,1593)*(1-smooth(f,717,732)) for q in r)
  if 694<=f<=707:r=tuple(q-.37*smooth(f,694,697)*(1-smooth(f,701,707)) for q in r)
  if l==0 and n>=1 or l==-1 and n>=1:
   r=gel(r,(166,153,140) if l==-1 else (166,162,184),smooth(f,737,745)*smooth(n,0,6))
  r=white(r,.86*smooth(n,4.33,10.8)*(1-smooth(f,728,742)))
  c=gel(r,c,smooth(f,740+(1-l),753))
 if 720<=f<746:c=white(c,(1-smooth(n,-13,-4))*.229*smooth(f,720,731)*(1-smooth(f,742,746)))
 if 740<=f<790:
  delta=sample(f,[(740,0),(744,2.5),(748,-4.4),(752,-8),(756,-10),(762,-10.4),(771,-5.5),(782,-.47),(790,0)])
  c=tuple(q+delta*(2.13 if n>=4 else .53 if n<0 else .766) for q in c)
 if 781<=f<=832 and l<=0 and n>=1:
  k=sample(f,[(781,0),(793,.576),(808,.69),(822,1.),(825,1.),(832,0)])
  c=tuple(q-k*(1.8+3.2*smooth(n,1,8)) for q in c)
 if f>=954 and l!=0:c=white(c,.978*smooth(f,953,975))
 return tuple(i/255 for i in c)+(1-.84*lamp,)
