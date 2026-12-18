"""Separable word animation, sweeping dry-ink exposures and notes in
the lower margin. All screen coordinates have a 1920 x 1080 origin.
Each mark is identified by its own lyric or typographic role.
"""
from forms import *
DECREE={4128:'kings',4229:'worlds',4282:'kingdoms'}
RUNS={'kings':(4128,4228),'worlds':(4229,4281),'kingdoms':(4282,4327)}
def roughen(m,n):
    # Discard isolated specks without disturbing the many dry dots
    # visible under the camera shutter.
    if n in (4139,4160,4230,4259):return m
    if n not in range(4129,4161) and not 4233<=n<=4251 and not 4283<=n<=4301:return m
    low=c.resize(m,(384,216),interpolation=c.INTER_AREA)
    around=blur(low,1.4)
    support=unit((c.resize(around,(1920,1080))-.023)/.095)
    return m*support
def mist(block,margin=6):
    soft=blur(spread(block,margin),2.3)
    return smooth((soft-.014)/.22)
def scaled(m,side):
    return m[:,:WIDTH] if not side else m[:,::-1][:,:WIDTH]
@lru_cache(maxsize=1)
def borders():return stencils()
def decor(m,n):
    # If a title passes through the fire it has wide stroke support.
    # Keep that support. Remove disjoint copies of the fine edging.
    for side,shape in enumerate(borders()):
        sub=scaled(m,side)
        small=c.resize(sub,(36,180),interpolation=c.INTER_AREA)
        dense=smooth((blur(small,2.4)-.114)/.226)
        density=c.resize(dense,(WIDTH,HEIGHT),interpolation=c.INTER_CUBIC)
        flame=unit(blur(shape,4.)/.095)
        gate=unit(1.-flame+flame*density)
        if not side and n>=4229:gate[764:,91:]=1.
        if side and 4250<=n<=4281:gate[470:650,40:]=1.
        sub*=gate
def send(board,label,z,n,alpha,x=0,y=0,pigment=None):
    if alpha.size==0:return
    xx,yy,w,h=c.boundingRect(np.uint8(alpha>.024))
    if w*h<5:return
    a,b=max(0,xx-2),max(0,yy-2)
    sample=alpha[b:yy+h+2,a:xx+w+2]
    if sample.max()<.049:return
    ink=encode(tone(n) if pigment is None else pigment,sample)
    return board.unique(label,z,n,ink,x+a,y+b,trim=False)
class Pull:
    def __init__(self,board,n):
        self.n=n
        self.board=board
        self.m=stock(n)
        decor(self.m,n)
        self.base=roughen(self.m,n)
        self.open=self.base.copy()
    def layer(self,name,z=92,x=0,y=0,r=1920,b=1080,matte=None,full=None,action='claim'):
        window=np.s_[y:b,x:r]
        raw=self.open[window]
        part=raw if full is None else full[window]
        if matte is not None:part=part*matte[window]
        send(self.board,name,z,self.n,part,x,y)
        if action=='claim':
            if matte is None:raw.fill(0)
            else:raw*=1.-matte[window]
        elif action=='reserve':
            self.open[window]=unit((raw-part)/np.maximum(.015,1.-part))
    def type(self,k,name,z,strength=.16,pad=7,cross=False):
        shape=moved(k,self.n)
        if not np.any(shape):return
        x,y,w,h=c.boundingRect(np.uint8(shape>.013))
        x,y,r,b=max(0,x-pad*2),max(0,y-pad*2),min(1920,x+w+pad*2),min(1080,y+h+pad*2)
        clip=np.s_[y:b,x:r]
        model=shape[clip]
        source=self.open[clip]
        if cross:
            alpha=model
            source[:]=unit((source-alpha)/np.maximum(.03,1.-alpha))
        else:
            support=mist(model,pad)
            measured=source*support
            # Fill gaps where the luminous backdrop reaches the same
            # value as the engraving.
            alpha=measured+(model-measured)*strength
            alpha=np.maximum(alpha,model*.66)
            source*=1.-support
        send(self.board,name,z,self.n,alpha,x,y)
def lower(p):
    n=p.n
    if n<4159:return
    if n==4228:
        p.open[794:842,578:1363]=0.
        p.open[800:837,620:1309]=stock(4221)[800:837,620:1309]
    y,b=797,839
    if n<4187:
        p.layer('subtitle_KingsAndQueens',119,689,y,1242,b)
    else:
        x={4187:958,4188:971,4189:979,4190:981}.get(n,982)
        p.layer('subtitle_KingsAndQueens',119,581,y,x,b)
        p.layer('subtitle_BeatTheDrums',119,x,y,1360,b)
def kings(p):
    n=p.n
    if n==4128:
        p.layer('KINGS_crest',91,105,826,1443)
        return
    if n<=4136:
        p.layer('KINGS_sweep',94)
        return
    if n==4137:
        p.layer('parenthesis_tall',102,639,0,1388,242)
        p.layer('KINGS_sweep',94,y=240,b=845)
        return
    if 4138<=n<=4148:
        if n==4138:p.layer('parenthesis_tall',102,707,259,1215,521)
        elif n<=4145:p.layer('parenthesis_center',103,860,419,1125,579)
    if n>=4139:
        p.type('A','parenthesis_small',112,.76 if n<4185 else .28,3,cross=n<=4149)
    if n<=4227:
        if n==4138:
            p.type('K','KINGS',98,.41,8)
        elif 4144<=n<=4150:
            p.type('K','KINGS',98,.37,6,True)
        else:
            support=20 if n==4139 or n>=4226 else (12 if n>=4223 else 5)
            strength=.11 if n==4139 or n>=4223 else (.43 if n<=4184 else .18)
            p.type('K','KINGS',98,strength,support)
    if n==4228:
        x=np.arange(1920,dtype=np.float32)[None,:]
        y=np.arange(1080,dtype=np.float32)[:,None]
        sweep=smooth((1494.-x)/72.)*smooth((236.-y)/30.)
        tail=smooth((y-193.)/18.)*smooth((276.-y)/26.)*smooth((x-523.)/93.)*smooth((936.-x)/74.)
        top=np.maximum(tail,sweep)
        p.open[:312]*=unit(.22+.87*smooth((p.open[:312]-.28)/.59))
        p.layer('KINGS_streak',98,0,0,1518,292,matte=top)
        # The fine WITH is already written before the hard cut.
        first=stock(4229)
        p.layer('With_arrival',104,679,461,957,589,full=first)
    if n in (4138,4139):
        p.layer('KINGS_departure',91,0,243,1841,783)
    elif 4144<=n<=4158:
        y=0 if n<=4149 else 201
        p.layer('QUEENS_turn',107,0,y)
    elif n>=4159:
        lower(p)
        if n<=4160:
            p.layer('QUEENS_departure',99,0,308,1920,765)
            p.layer('QUEENS_arrival',106,y=778)
        elif n<=4227:
            wide=17 if n<=4164 or n>=4226 else 7
            weight=.16 if n<=4164 or n>=4223 else .29
            p.type('Q','QUEENS',104,weight,wide)
        else:
            skirt=smooth((y-827.)/20.)*smooth((1077.-y)/36.)
            slash=smooth((x-1238.)/175.)*smooth((y-819.)/30.)
            p.open[834:]*=unit(.26+.94*smooth((p.open[834:]-.24)/.57))
            p.layer('QUEENS_streak',105,0,807,matte=np.maximum(skirt,slash))
def corner(p):
    n=p.n
    if 4233<=n<=4249:
        # The spinning type momentarily travels in front of the small
        # engraving. Sample the stable border before the overlap.
        ink=stock(4231)
        p.layer('footer_Crest',89,118,818,242,942,full=ink,action='reserve')
        p.layer('footer_Reprise',89,112,963,407,1016,full=ink,action='reserve')
    else:
        p.layer('footer_Crest',89,118,818,242,942)
        p.layer('footer_Reprise',89,112,963,407,1016)
def star(n):
    raw=np.zeros((1080,1920),np.uint8)
    for width,pts in [
      (12,[(1340,978),(1414,866),(1499,756),(1575,646),(1650,534),(1710,450),(1769,341)]),
      (10,[(1356,958),(1442,843),(1520,733),(1562,667),(1593,607)]),
      (14,[(1471,491),(1498,500),(1558,547),(1600,593),(1663,683),(1716,760),
          (1759,844),(1757,856),(1733,847),(1668,813),(1614,760),(1572,711),(1557,678),
          (1569,643),(1541,654)]),
      (13,[(1412,769),(1446,736),(1493,709),(1583,685),(1626,678),(1712,651),(1818,605)]),
      (16,[(1594,591),(1583,653),(1575,804),(1595,704),(1598,676),(1584,643)]),
      (8,[(1512,925),(1544,881)]),(7,[(1644,948),(1658,996)])]:
        c.polylines(raw,[np.int32(pts)],False,255,width+(7 if n>=4280 else 0),c.LINE_AA)
    c.ellipse(raw,(1577,680),(38,51),0.,0.,360.,255,-1)
    return blur(P(raw)/255.,2.)
def worlds(p):
    from embers import glow_position
    n=p.n
    if 4230<=n<=4237 or n in (4242,4243):
        x,y=glow_position(n)
        area=np.zeros_like(p.open)
        c.ellipse(area,(round(x),round(y)),(62 if n<4232 else 51,31),-10.,0,360,1.,-1)
        p.open*=1.-blur(area,2.)
    corner(p)
    if n<=4232:
        p.layer('WITH_upright',95,145,0,400,624)
        p.layer('WITH_right',96,400,0,1087,456)
        if n<=4230:p.layer('With_arrival',104,664,456,977,602)
        return
    if n<=4249:
        if n<=4238:
            vertical=stock(4231)
            use=vertical*p.open
            p.layer('WITH_upright',95,145,0,400,624,full=use,action='reserve')
            # The smaller WITH is underneath the descending O.
            tall=stock(4231)
            r=round(nmap(n,{4233:200,4234:287,4235:295,4237:295,4238:295}))
            q=np.zeros_like(tall)
            q[r:r+271,405:994]=tall[:271,405:994]
            p.layer('WITH_right',96,400,r,1030,r+278,full=q*p.open,action='reserve')
        p.layer('WORLDS_spin',106)
        return
    if n in (4250,4251):
        p.layer('RULE_cross',108,1091,292,1920,442)
        p.layer('star_slash',118,1290,605,1833,1001,matte=star(n))
        p.layer('WORLDS_rush',107)
        return
    p.layer('star_slash',118,1288,278,1845,1002,matte=star(n))
    p.layer('WITH_small',116,136,475,311,582)
    if n<=4260:
        x=1084 if n>4253 else 1098
        b=469 if n in (4259,4260) else 462
        p.layer('RULE_cross',109,x,321,1615,b)
    if n in (4252,4253,4254):
        p.layer('TO_RULE_AND',119,1653,467,1895,581)
        p.layer('WORLDS',106,249,374,1907,698)
    elif n<=4280:
        p.layer('TO_RULE_AND',119,1624,486,1879,576)
        p.type('W','WORLDS',106,.14,9)
    else:
        p.layer('TO_RULE_AND',119,1602,451,1884,598)
        p.layer('WORLDS_streak',107,138,349,1872,753)
def margin(p):
    n=p.n
    if 4284<=n<4301:
        guide=stock(4282)
        p.layer('turning_Reprise',88,154,797,214,1080,full=guide,action='reserve')
        p.layer('turning_Crest',89,217,795,348,961,full=guide,action='reserve')
    else:
        p.layer('turning_Reprise',88,154,797,214,1080)
        p.layer('turning_Crest',89,217,814,341,855)
        p.layer('turning_Rose',89,223,887,282,947)
def divide(p,cut,n0,n1,x0=0,x1=1920,tag=''):
    # The N's descending nib crosses the upper rim of the O. Split
    # along the nib instead of slicing it at the baseline.
    n=p.n
    if 4301<=n:
        line=np.zeros_like(p.open)
        line[:cut]=1.
        a=np.int32([[201,cut-68],[265,cut-67],[209,cut+16]])
        c.fillConvexPoly(line,a,1.)
        c.line(line,(705,cut-23),(779,cut+21),1.,3,c.LINE_AA)
        p.layer('KING'+tag,101,x0,n0,x1,n1,matte=line)
        p.layer('DOMS'+tag,102,x0,cut,x1,n1)
    else:
        p.layer('KING'+tag,101,x0,n0,x1,cut)
        p.layer('DOMS'+tag,102,x0,cut,x1,n1)
def kingdoms(p):
    n=p.n
    if n==4327:p.open[:681,1139:1320]=0.
    margin(p)
    if n==4282:return
    if n==4283:
        p.layer('KING_diagonal',97,0,0,1484,684)
        p.layer('KING_sweep',98,1387,345)
    elif n<=4289:
        p.layer('KINGDOMS_spin',99)
    elif n<=4298:
        edge={4290:572,4291:571,4292:580,4293:585,4294:610,4295:629,4296:681,4298:850}[n]
        divide(p,edge,151 if n<=4295 else 236,1080,tag='_large')
    elif n==4299:
        p.layer('WON_tall',114,1302,447,1920,793)
        p.layer('KING_return',105,190,353,980,591)
        p.layer('KINGDOMS_spill',103,0,581)
    elif n==4300:
        p.layer('WON_tall',114,1330,508,1920,867)
        p.layer('KINGDOMS_spill',103,100,368,1322)
    else:
        edge=round(nmap(n,{4301:699,4302:733,4303:750,4304:761,4305:767,4306:772,
            4308:782,4310:787,4312:791,4314:794,4316:797,4320:803,4321:806,4323:809,
            4324:812,4325:818,4326:826,4327:838}))
        head=edge-(240 if n<=4302 else 231)
        p.layer('WON',114,1332,max(524,edge-121),1660,min(edge+128,1080))
        divide(p,edge,max(481,head),min(1080,edge+217),157,1327)
def make(name):
    time=Board()
    a,b=RUNS[name]
    func=globals()[name]
    for n in range(a,b+1):
        if n in HOLDS:continue
        sheet=Pull(time,n)
        func(sheet)
        if n%8==0:print(n,name,len(time.layers),flush=True)
    time.marked(name)
    print(name,len(time.layers),'finished',flush=True)
if __name__=='__main__':
    for name in (sys.argv[1:] or RUNS):make(name)
