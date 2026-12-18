"""Partner idents. The calligraphic trademarks are closed vector curves."""
sigils=read('film/sigils.json')
faces['UI']=b.data.fonts.load(str(root/'assets/private/segoeui.ttf'))
faces['Game']=b.data.fonts.load(str(root/'assets/private/msyh.ttc'))
faces['Serif']=b.data.fonts.load(str(root/'assets/private/times.ttf'))
faces['Impact']=b.data.fonts.load(str(root/'assets/private/impact.ttf'))
def fade(name,c,events):
 return coloranim(name,[(f,[round(t*v) for v in bytes.fromhex(c)]) for f,t in events])
def gryph(x,y,d,m):
 q=group('HYPERGRYPH',x,y)
 q.scale=(d,d,1)
 fill('Hypergryph / falcon and wordmark',sigils['gryph'],m,1,q)
 text('HYPERGRYPH',115,95,83,13,m,1,q,'Impact',shear=.18)
 text('Network Technology Co., Ltd.',132,109.7,46,2.8,m,1,q,'UI')
if scene_name=='preface':
 s['view_frame']=100
 section('01    bilibili')
 tag(1,'bilibili 游戏')
 blue=fade('Bili / cyan','24a9de',[(1,0),(18,1),(60,1),(77,0)])
 mark=group('bilibili',720,494)
 fill('bilibili / wordmark',sigils['bili'],blue,1,mark)
 text('游戏',295,43,177,81,blue,1,mark,'Game')
 visibility(mark,(1,77))
 section('02    Hypergryph')
 tag(79,'鹰角网络')
 ink=fade('HYPERGRYPH / white','ffffff',[(79,0),(95,1),(136,1),(152,0)])
 gryph(840,485,1,ink)
 visibility(b.data.objects['HYPERGRYPH'],(79,152))
 section('03    Boot film')
 tag(154,'Archive light')
 # Continue the actual original procedural opening paper shader.
 run('film/paper.py')
 show(bed,(154,168))
 for f,v in enumerate([0,5,25,46,67,88,109,128,146,164,180,193,206,216,223,226,228],153):
  key(t.nodes.get('Emission').inputs[1],'default_value',f,col([v]*3)[0]/col('e4e4e4')[0])
else:
 s['view_frame']=7900
 section('01    Main title')
 tag(7869,'明日方舟')
 ink=fade('End title / silver','ffffff',[(7869,0),(7886,1),(7944,1),(7967,0)])
 fill('Arknights / calligraphic mark',sigils['ark'],ink,1,group('Title',832,473))
 plate('Nameplate',911,587.7,106.8,8.4,ink,1)
 text('ARKNIGHTS',941,589,45,6.1,'000000',2,font='Serif')
 for x in (930.8,997):tile('Register',x,592,2.1,.8,'000000',2)
 section('02    Studio signature')
 gryph(806,918,.616,ink)
 for j in range(-7,8):
  k=j*5.55
  stroke('Montagne / cut',[(968+max(k,0),987+min(k,0)),(1012+min(k,0),943+max(k,0))],ink,1.86,1)
 text('STUDIO',1016,966,37,8.7,ink,1,font='Normal')
 text('MONTAGNE',1016,976.5,79,10.7,ink,1,font='Serif')
 text('© 2017-2022 Hypergryph Co., Ltd. All Rights Reserved.',839,991.6,257,11.1,ink,1,font='UI')
