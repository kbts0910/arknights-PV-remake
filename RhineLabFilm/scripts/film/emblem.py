"""The records dissolve to a length-animated wordmark. The aperture moves
through the crossover twice. All distances are in samples on the measured path."""
s['view_frame']=6020
clear()
section('01    Milk glass / fade')
for f,name in [(5922,'Dissolve'),(5929,'Typeset'),(5943,'Charge'),(5953,'Polarity'),(6012,'Hold'),(6109,'Signal failure')]:tag(f,name)
fade=[(5922,0),(5926,.033),(5929,.092),(5932,.175),(5935,.267),(5938,.367),(5941,.488),(5944,.608),(5947,.725),(5950,.806),(5953,.88),(5956,.925),(5960,.958),(5964,.982),(5965,1)]
# The paper and white curve have different exposures during the hand-off.
plate('Opaque at 5965',-1,-1,1922,1082,glass('eeece8',fade,'Porcelain'),-76)
ink=glass('ffffff',[(5922,0),(5930,.034),(5936,.178),(5941,.368),(5946,.596),(5951,.78),(5956,.902),(5962,1)],'Seal')
section('02    Charge / never-ending line')
track=[(959.4+(x-155)*3.057,546.85+(y-71.61)*3.062) for x,y in V['contour'][:-1]]
# A single, continuous open spline, repeated four times. Both ends travel
# forward at the same rate, leaving the two squared-off terminals visible.
line=strokes('Rhine / negative space',[track*4+track[:1]],ink,78.62,0,detail=3)
line.data.bevel_factor_mapping_start='SPLINE'
line.data.bevel_factor_mapping_end='SPLINE'
gap=16.67
keys=[(5922,133),(5928,145),(5936,172),(5942,208),(5946,241),(5950,280),(5952,302),(5954,326),(5956,351.5),(5960,403),(5964,456),(5967,494),(5970,529),(5973,561),(5976,590),(5979,615),(5982,637),(5985,655.5),(5988,670.5),(5991,684),(5994,694),(5997,702),(6000,709),(6003,713.5),(6006,716.5),(6009,718),(6012,718),(6015,718.5),(6018,721),(6021,724),(6024,729),(6027,737),(6030,746),(6033,757),(6036,771.5),(6039,789),(6042,809),(6045,833),(6048,861.5),(6051,894.5),(6054,930),(6057,966),(6060,1009.5),(6063,1049.8),(6066,1089.5),(6069,1125),(6072,1158),(6075,1187),(6078,1212),(6081,1233),(6084,1252.5),(6087,1268),(6090,1281),(6093,1291),(6096,1300),(6099,1306.5),(6102,1312),(6105,1315),(6108,1317.5),(6112,1318),(6118,1321),(6124,1330),(6130,1347),(6139,1391)]
for f,pos in keys:
 key(line.data,'bevel_factor_end',f,(pos+600-gap*.5)/2400)
 key(line.data,'bevel_factor_start',f,(pos+gap*.5)/2400)
pos=group('Positive',722.5,546.75,55)
tile('Vertical',0,0,47.8,147.5,white,0,pos)
tile('Horizontal',0,0,147.5,47.8,white,.3,pos)
for i,(x,w) in enumerate([(901,34),(829,78),(791,102),(767,117),(752,127),(741,133),(733,139),(727,143),(724,145),(722.5,147.5)]):
 f=5943+i
 shift(pos,f,x,546.75-4*(x-722.5)/179)
 size(pos,f,w/147.5)
for i,angle in enumerate([0,15,40,56,65,72,77,81,84,86,88,89,89.6,90]):rot(pos,5952+i,0,0,angle)
visibility(pos,(5943,hi))
neg=tile('Negative',1206.4,548,134.35,47.75,white,55)
for i,w in enumerate([22,59,82,96,107,114,119,123,126,128,130,132,133.2,134.35]):
 size(neg,5953+i,w/134.35,1,1)
show(neg,(5953,hi))
section('03    RHINE · LAB')
for ch,x,w,f in zip('RHINE·LAB',[545,648,755,842,948.7,1055,1148,1242,1348.5],[28,29,8,28,23.4,9,24,32.5,27.5],[5929,5932,5935,5938,5941,5941,5944,5947,5950]):
 letter=text(ch,x,858 if ch=='·' else 845,w,10.65 if ch=='·' else 36.8,white,7,None,'Chinese' if ch=='·' else 'Bold')
 show(letter,(f,hi))
