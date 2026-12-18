"""Two pigmented dot screens in the opening spinning title.
Use the local type footprint to condition where metal may be exposed.
"""
from words import *
from Studio.layers import textures
textures.limit=100*2**20

def film(alpha):
    # The brush is dry at the edge, with a dense centre. Retain
    # the connected small flecks, free of the solid white letter.
    small=c.resize(alpha,(640,360),interpolation=c.INTER_AREA)
    mass=blur(small,2.45)
    dots=np.sqrt(np.maximum(0.,blur(small*small,1.5)-blur(small,1.5)**2))
    chance=smooth((mass-.018)/.075)*smooth((.975-mass)/.1)*smooth((dots-.010)/.026)
    return unit(c.resize(chance,FIELD,interpolation=c.INTER_CUBIC))*(1.-smooth((alpha-.73)/.23))
def glint(board,n,floor,obs,zone,col,name,z):
    a,e,v=pigment(obs,floor,col)
    b,g,r=[P(t) for t in c.split(obs)]
    warm=smooth((r-b-10.)/26.)*smooth((r-g-2.)/18.)*smooth((g-35.)/54.)
    deposit=unit((a-.014)*1.04)*smooth((v-21.)/34.)*smooth((52.-e)/33.)
    deposit*=zone*warm
    deposit=np.minimum(deposit,.62)
    deposit[deposit<.036]=0.
    image=encode(col,deposit)
    board.unique('KINGS_'+name,z,n,image)
    over(floor,image)
    return deposit
def run():
    board=Board()
    scene=show(['turn','warmth','flames','kings'])
    for n,pic in grab(list(range(4129,4137)),crop=False):
        stencil=Pull(None,n).base
        zone=film(stencil)
        img=scene.render(n)
        before=float(c.absdiff(img,pic).mean())
        copper=glint(board,n,img,pic,zone,P([51,108,231]),'copper',94.2)
        golden=glint(board,n,img,pic,zone,P([114,191,255]),'honey',94.3)
        after=float(c.absdiff(img,pic).mean())
        print(n,round(before,3),round(after,3),round(float(copper.sum())),round(float(golden.sum())),flush=True)
    board.marked('copper')
if __name__=='__main__':run()
