"""Tiny enamel pins, metal clasps and the live names of the two scientists.
Mounted to the emulsion, they enter the aperture with the scan."""
if idx in (0,1):
    if 'Pin' not in faces:faces['Pin']=b.data.fonts.load(str(root/'assets/private/arialbd.ttf'))
    ex,ey,dw,dh,cx,cy,cw,ch,who=[
        (195,255,69,15.8,198,322,78,81,'Ahrens Parvis'),
        (340,298,71,17.9,339,379,75,89,'Ferdinand')][idx]
    fastener=group('Staff pass • '+who,ex,ey,12,photo)
    pin=group('Name',p=fastener)
    metallic=gradient('Satin steel',[(0,'6a6153'),(.14,'efebe1'),(.66,'b8ab97'),(.92,'f2ead9'),(1,'94826e')])
    tile('Pin',0,1,dw+3,dh+2,'695645',0,pin)
    tile('Pin',0,0,dw,dh,metallic,1,pin)
    tile('Plate',0,0,dw-5,dh-3,'f5ecd9',1.4,pin)
    text(who,-dw*.391,-dh*.192,dw*.78,dh*.425,'574c42',1.7,pin,'Pin')
    for xx in (-dw*.502,dw*.502):tile('End cap',xx,0,3.5,dh*.832,metallic,1,pin)
    drum=group('Spring',cx,cy-ch/2,14.8,photo)
    tile('Clip',0,-9,9,18,'908571',0,drum)
    tile('Catch',-.8,-8,6,14,metallic,.25,drum)
    orbit('Grommet',0,-4,3.85,'564b45',1,.57,drum)
    disc('Bolt',0,-4,1.53,'f5efe5',.76,drum)
    pass_card=group('Identification',cx,cy,15.5,photo)
    pass_card.scale=(cw/76,ch/86,1)
    tile('Cast shadow',3,3,78,88,glass('4b3e31',.22),0,pass_card)
    tile('Bakelite border',0,0,76,86,'625648',1,pass_card)
    tile('Card',0,0,73,82,'eee7dc',1.41,pass_card)
    tile('Rail',0,-41,76,9,metallic,1.84,pass_card)
    tile('Card face',0,-11,70,50,'2c2421',2,pass_card)
    tile('Lower band',0,16,70,2.7,'6a3837',2.21,pass_card)
    tile('Upper band',0,-34.1,54,.61,'ccc5ab',2.42,pass_card)
    cross=gradient('Photo ID / opal',[(0,'bb9988'),(.29,'f4ebbe'),(.55,'e9dab3'),(.94,'c09f8e'),(1,'c8aa91')],0)
    poly('Registered mark',[(-11,-28),(10,-28),(10,-10),(31,-10),(31,6),(-31,6),(-31,-10),(-11,-10)],cross,2.63,pass_card)
    for x in (11,16,23):tile('Contact',x,11,3.35,1.28,'e2dabc',2.68,pass_card)
    stamp_id=logo('ID / Rhine',-15.6,30.4,29.5,'292723',3.22,pass_card)
    stamp_id.scale.y*=.76
    disc('Contact',26,29,2.8,'362d2c',3.3,pass_card)
    tile('Rule',17,36,22,1.1,'57463e',3.4,pass_card)
    text('RHINE LAB',4,29,17,1.92,'38322d',3.36,pass_card,'Bold')
    for part in (pin,drum,pass_card):visibility(part,(reveal0-1,hi))
    if idx==1:
        # Four-point collar tab, cut with concave sides.
        pin=group('Gilt collar tab',284,224,14,photo)
        vertices=[(0,-17),(4,-6),(13,-1),(4,3),(0,16),(-4,4),(-12,-1),(-4,-6)]
        poly('Bezel',vertices,'685639',1,pin)
        poly('Enamel',[(.77*x,.83*y) for x,y in vertices],'a58c5b',1.65,pin)
        poly('Highlight',[(0,-13),(2,-4),(8,-1),(0,0)],'d4b783',1.91,pin)
        visibility(pin,(reveal0-1,hi))
elif idx==3:
    tag_card=group('Ecology / security pass',99,412,14,photo)
    tag_card.rotation_euler.z=-.113
    tile('Edge',0,0,37.7,49.8,'524334',1,tag_card)
    tile('Enamel',0,1,31,44,'eae5cf',2,tag_card)
    tile('Cap',0,-21,35,5,'433533',3,tag_card)
    disc('Stud',0,-20,3.23,'847555',3.53,tag_card)
    logo('Gilt staff seal',0,-10.5,20.6,'423634',4,tag_card)
    text('RHINE LAB',-9,-4,18,2.2,'514437',3,tag_card,'Bold')
    for j in range(4):tile('Mechanism',-1,3+j*2.2,20,1.1,'9b9178',3.2,tag_card)
    disc('Contact',9.3,17.4,1.37,'605444',3.37,tag_card)
    visibility(tag_card,(reveal0-1,hi))
