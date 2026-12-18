"""System overlay, search axis and moving section cards."""
run('film/badges.py')
def screen_layer(name,z):
 # Match source-frame pixel coordinates at any camera depth.
 ratio=1-z/film_lens
 p=group(name,960*(1-ratio),540*(1-ratio),z);p.scale=(ratio,ratio,ratio)
 return p
founder=scene_name=='kristen'
run('film/register.py')
run('film/deck.py')
section('13    Photographic section plates')
titleplane=screen_layer('Section / front focal plane',1770)
banner=group('Microfiche',p=titleplane)
border('Keyline',-200.5,-144,401,288,'fffdf9',2,0,banner)
tile('Microfiche / negative print',0,0,398,286,grunge(4 if founder else 1),1,banner)
disc('Punch',174,-119,9,glass('ffffff',.337),2,banner,segments=28)
if founder:
 developing=group('Print development',p=banner)
 badge('CMPT',-155,-86,310,'ffffff',4,developing)
 for f,k in [(1884,.002),(1890,.014),(1892,.114),(1895,.27),(1898,.497),(1901,.753),(1905,.925),(1910,.99),(1915,1)]:size(developing,f,k)
 tile('Label',-70,-146,161,41,glass('ffffff',.62),4,banner)
 text('SECTION',-125,-155,99,17,'1a1919',5,banner,'Normal')
 # Registration is fixed while the negative is pushed towards the observer.
 phases=[(1882,481,470,0),(1884,481,470,.086),(1888,500,471,.287),(1894,499,469,.75),(1898,494,468,.867),(1902,489,468,.916),(1910,483,466,.945),(1920,481,466,.964),(1940,474,464,.98),(1970,463,461,1.011),(2040,448,459,1.041),(2100,435,456,1.063),(2190,426,457,1.08),(2280,421,456,1.081),(2337,421,455,1.087),(2338,420,455,1.09),(2339,416,454,1.1),(2340,410,453,1.116),(2341,401,451,1.132),(2342,389,450,1.158),(2343,373,447,1.19),(2344,350,443,1.238),(2345,321,438,1.3),(2346,283,432,1.377),(2347,232,424,1.49),(2348,160,413,1.638),(2349,56,396,1.857),(2350,-102,372,2.191),(2351,-387,329,2.785),(2352,-887,247,3.79),(2355,-3722,36,6.7)]
 for f,x,y,k in phases:
  size(banner,f,max(k,.0001));shift(banner,f,x,y+2.55)
 visibility(banner,(1883,2352))
else:
 bw={'STRU':315,'NRG':330,'ORIG':356,'ECO':303,'SCIEN':365}[code]
 h=bw*codes[code][2]/codes[code][1]
 badge(code,-bw/2,-h/2-2,bw,'ffffff',4,banner)
 for f,x in title_keys:
  shift(banner,f,x,548.8)
 if code=='ORIG':banner.scale=(.965,.965,1)
