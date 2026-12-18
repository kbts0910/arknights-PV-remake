"""Independent contact accent, dust cloud, and fading side glow."""
from gallery import *
def landing(board):
    f=frames([2099])[2099][132:948]
    points=P([(940,491),(950,484),(988,482),(1009,518),(998,522),(1004,531),
      (990,534),(938,533),(934,531),(965,522),(951,514)])
    img,top=piece_cut(f,points,.69)
    x=np.arange(img.shape[1])+int(top[0])
    damage=np.broadcast_to(abs(x-960)<2,img.shape[:2])
    img[:,:,:3]=c.inpaint(img[:,:,:3],np.uint8(damage),3.,c.INPAINT_TELEA)
    keys=[]
    for n in range(2077,2146):
        xy,s=body_pose(n)
        v=rails(n)[1]
        px=xy[0]+(top[0]-949.5)*s
        py=v+(top[1]-556.)*s
        keys.append([n,px,132.+py,s,1.,0.])
    board.put('court_contact',39.,img,keys,trim=False)
def dust(board):
    rng=np.random.default_rng(82)
    for level in range(3):
        img=np.zeros((461,816,4),np.uint8)
        for j in range(97):
            x,y=np.int32(np.rint([rng.normal(388.,171.),rng.normal(177.,136.)]))
            if x<2 or x>813 or y<2 or y>458:continue
            w,h=rng.choice([1,1,1,2,3],size=2)
            if rng.random()<.18:col=(146,183,217,124)
            else:col=(21,20,19,int(rng.integers(82,191)))
            pts=np.int32([(x-w,y-1),(x,y-h),(x+w,y),(x+1,y+h)])
            c.fillConvexPoly(img,pts,col,lineType=c.LINE_AA)
        keys=[]
        for n in range(2077,2146):
            uv,s=body_pose(n)
            k=s*(1.+(s-1.)*.064*(level-1))
            pt=uv-k*P([408.,238.])
            pt+=P([(level-1)*(n-2099)*.09,level*(n-2099)*.035])
            keys.append([n,pt[0],pt[1]+132.,k,.95 if n<2107 else .81,0.])
        board.put('pumice_'+str(level),54.+level,shade_fade(img,.43),keys,trim=False)
def mist(board):
    x,y=coords(382,1062)
    pale=np.exp(-((x-745.)/535.)**2-((y-162.)/112.)**2)
    right=encode([110.,87.,86.],pale*.42)
    board.put('warm_wash',116.,right,[[2077,858,421,1.,.05,0.],[2099,858,417,1.,.34,0.],
        [2105,858,374,1.,.44,0.],[2117,858,360,1.,.28,0.],[2134,858,316,1.,.21,0.],
        [2140,858,288,1.,.5,0.],[2145,858,161,1.,.95,0.]])
    x,y=coords(360,1920)
    fade=smooth((y+33.)/147.)*(.86+.14*smooth((x-1234.)/454.))
    board.put('dark_lip',115.,encode([11.,10.,10.],fade),[
        [2137,0,691,1.,0.,0.],[2141,0,655,1.,.22,0.],
        [2143,0,619,1.,.34,0.],[2145,0,567,1.,.79,0.]])
    # Distant haze on the high column of chips.
    x,y=coords(510,890)
    volume=np.exp(-((x-440.)/298.)**2-((y-258.)/232.)**2)
    prism=encode([110.,133.,149.],volume*.28)
    board.put('ash_depth',67.,prism,[[2101,510,132,1.,0.,0.],[2109,510,132,1.,.29,0.],
      [2116,510,132,1.,.76,0.],[2138,510,132,1.,.89,0.],[2145,510,132,1.,.41,0.]])
def main():
    board=Board()
    landing(board)
    dust(board)
    mist(board)
    board.marked('accents')
if __name__=='__main__':main()
