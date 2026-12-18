"""Foreground cutouts. All coordinates refer to the global F5516 HD frame.
Masks are deliberately wider than the strokes. A second pigment solve reduces
the gate to the visible bark and steel, leaving air clear between branches."""
from dolly import *
SURFACE=D/'marks'
SURFACE.mkdir(exist_ok=True)
KIND=(0.,132.,1920.,948.)
TREETOP=(905,558,1072,913)
# Lateral expansion of the sword rows and tree.
GRAVES=[
 ('OuterWest',-24,(-42,813,-10,874)),
 ('Sentinel',1,(-23,770,26,875)),
 ('West01',133,(110,815,143,864)),
 ('West02',249,(222,816,265,864)),
 ('West03',290,(269,792,313,867)),
 ('West04',336,(319,817,353,868)),
 ('West05',556,(541,797,587,868)),
 ('Centre01',694,(672,834,702,875)),
 ('Centre02',718,(698,813,738,875)),
 ('Centre03',748,(734,810,778,878)),
 ('Centre04',850,(830,835,871,877)),
 ('BehindRibbon',1076,(1062,839,1098,883)),
 ('East01',1188,(1164,813,1212,886)),
 ('East02',1241,(1219,822,1258,883)),
 ('East03',1264,(1247,811,1297,884)),
 ('East04',1324,(1300,827,1342,881)),
 ('East05',1490,(1474,832,1505,876)),
 ('East06',1516,(1498,822,1538,875)),
 ('Far01',1618,(1599,839,1635,877)),
 ('Far02',1632,(1617,815,1658,878)),
 ('Far03',1664,(1641,846,1679,881)),
 ('Far04',1702,(1679,820,1716,879)),
 ('Far05',1835,(1797,817,1850,882)),
 ('OuterEast',1921,(1902,837,1943,884))]
# Hand-drawn axes preserve the short crosspieces and avoid fragments at overlaps.
GATES={
 'West01':[(122,822,134,854),(115,832,135,841)],
 'West02':[(242,821,254,858),(233,839,256,828)],
 'West03':[(288,799,299,856),(273,814,307,819)],
 'West04':[(340,824,332,859),(323,834,346,838)],
 'West05':[(557,805,575,859),(572,807,553,841)],
 'Centre01':[(684,840,687,869),(676,848,696,850)],
 'Centre02':[(727,820,710,871),(703,826,734,843)],
 'Centre03':[(751,815,756,869),(740,834,773,831)],
 'Centre04':[(853,841,842,871),(837,849,859,854)],
 'BehindRibbon':[(1080,848,1079,875),(1068,851,1092,860)],
 'East01':[(1193,819,1185,877),(1172,840,1205,839)],
 'East02':[(1239,832,1247,876),(1226,846,1255,848)],
 'East03':[(1277,818,1259,876),(1253,826,1288,847)],
 'East04':[(1316,832,1328,876),(1309,854,1334,839)],
 'East05':[(1486,839,1494,869),(1477,852,1498,848)],
 'East06':[(1523,827,1512,869),(1503,837,1532,846)],
 'Far01':[(1622,841,1610,870),(1604,849,1629,849)],
 'Far02':[(1633,823,1642,872),(1618,841,1653,837)],
 'Far03':[(1662,852,1655,870),(1645,858,1667,865)],
 'Far04':[(1705,830,1691,871),(1690,835,1707,855)],
 'Far05':[(1825,825,1824,872),(1803,836,1840,851)],
 'OuterEast':[(1920,846,1922,876),(1909,856,1938,866)],
 'Sentinel':[(4,784,5,866),(-20,796,19,824)],
 'OuterWest':[(-27,827,-17,865),(-36,840,-12,840)]}
# The long stem and all hollow forks are traced separately.
TRACES={
 'Crown':[(4,(1006,575,1006,601,1011,615,1011,626,1017,643,1018,667,1015,687,1015,702)),
          (3,(1011,625,1004,620,991,619,969,611)),(2,(1018,610,1032,625,1041,638))],
 'WestFork':[(3,(984,607,986,621,992,635,1001,645,1010,653,1017,668))],
 'EastFork':[(4,(1052,610,1042,638,1038,655,1032,669,1023,683,1014,703)),
           (3,(1022,685,1019,676,1016,671))],
 'BrokenShoot':[(3,(954,671,957,682,970,693,971,720)),(3,(959,671,959,680,967,687)),
             (2,(966,671,973,692,978,711,985,721,992,726,998,734,1002,751)),
             (2,(981,670,975,694,972,699)),(2,(976,682,976,692))],
 'WestTwig':[(4,(931,691,940,699,948,704,956,712,962,718,967,726)),
          (3,(947,697,951,706,954,710)),(3,(958,705,969,723)),(2,(955,727,961,745))],
 'Fork':[(5,(971,703,970,737,968,755,968,783)),
         (7,(964,729,961,741,962,765,966,783)),
         (4,(967,781,978,771,977,751,990,733,1009,716)),(3,(975,753,983,728))],
 'BentArm':[(3,(989,781,997,791,1003,798,1002,805,994,809,983,810)),
          (2,(1004,799,1008,791,1019,776))],
 'Stem':[(7,(1016,694,1006,730,1002,749,991,772)),
         (12,(1003,739,994,765,986,783,983,814)),(10,(987,765,988,792)),
         (11,(966,778,970,810,976,836)),(16,(979,818,978,848,977,867,974,880))]}
def marker_k(k):
 if k in [-24,1]:return 4.35
 if k in [1076]:return 4.85
 if k in [1618,1921]:return 4.804
 return camera()['Grave'+str(k)]
def solar_gain(n):
 # A working density lifted above the sunset midtones. Exposure is keyed
 # independently after all the dark marks have been put onto the field.
 return 1.23
def tint(a):return u8(a.astype('float32')*solar_gain(REF))
def lines(points,rect):
 x,t,r,b=rect
 mask=np.zeros((b-t,r-x),'uint8')
 for d,pts in points:
  c.polylines(mask,[np.int32(pts).reshape(-1,2)-np.int32([x,t])],False,255,d,c.LINE_AA)
 return mask.astype('float32')/255.
def branchmat():
 masks={name:lines(curves,TREETOP) for name,curves in TRACES.items()}
 union=np.maximum.reduce(list(masks.values()))
 x,t,r,b=TREETOP
 core=np.zeros_like(union,'uint8')
 for p in [(971,816,986,812,984,838,986,870,981,885,959,884,970,857),
           (984,757,997,768,991,786,981,785)]:
  c.fillPoly(core,[np.int32(p).reshape(-1,2)-np.int32([x,t])],255)
 masks['Stem']=np.maximum(masks['Stem'],core.astype('float32')/255.)
 return masks
def gate(tag,rect):
 width=8 if tag in ('Sentinel','Centre03','West03') else 5
 return lines([(width,f) for f in GATES[tag]],rect)
def wide(tag,rect):
 a=gate(tag,rect)
 return blur(c.dilate(a,np.ones((5,5),'uint8')),.82)
def view(rect,dx=0,dy=0):
 x,t,r,b=rect
 return np.s_[t-dy:b-dy,x-dx:r-dx]
def paste(canvas,patch,box):
 x,y,r,b=box
 x0,y0=max(0,x),max(0,y);x1,y1=min(canvas.shape[1],r),min(canvas.shape[0],b)
 if x0>=x1 or y0>=y1:return
 a=canvas[y0:y1,x0:x1];p=patch[y0-y:y1-y,x0-x:x1-x]
 np.maximum(p,a,out=a)
def cover_marks():
 mask=np.zeros((1080,1920),'float32')
 for name,k,rect in GRAVES:paste(mask,wide(name,rect),rect)
 trunk=np.maximum.reduce(list(branchmat().values()))
 paste(mask,blur(c.dilate(trunk,np.ones((5,5),'uint8')),.91),TREETOP)
 q=lines([(13,[975,821,1005,820,1038,825,1051,822,1078,827,1099,822,1124,818,1141,809])],(950,785,1150,853))
 paste(mask,blur(q,1.4),(950,785,1150,853))
 # A few loose clumps of snow at the roots and under the two east markers.
 for x,y,w,h in [(968,888,42,15),(1143,892,26,9),(1181,892,13,8)]:
  c.ellipse(mask,(x,y),(w,h),0,0,360,1.,-1,c.LINE_AA)
 return mask
def diagnostics():
 q=np.zeros((1080,1920,3),'uint8');q[132:948]=shot(REF)
 a=cover_marks()
 orig=u8(q.astype('float32')*2.)
 cleared=c.inpaint(orig,(a>.195).astype('uint8'),4.,c.INPAINT_NS)
 paint=orig.copy();paint[:,:,1]=np.maximum(paint[:,:,1],u8(a*189.))
 save(R/'Steel.jpg',np.vstack([v[770:904] for v in (orig,paint,cleared)]))
 save(R/'Stem.jpg',fit(np.hstack([v[568:906,900:1070] for v in (orig,paint,cleared)]),2.))
 print(json.dumps(camera(),indent=1))
if __name__=='__main__':diagnostics()
