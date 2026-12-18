"""The bright advancing ledge and the faint pawn behind the explosion."""
from close_set import *
GLASS={1995:(946,360,361,362),1996:(886,361,359,364),
  1998:(782,361,356,368),2001:(701,361,354,372),2006:(584,361,348,379),
  2010:(538,361,345,382),2013:(481,361,343,385),2014:(411,361,341,389),2015:(337,361,340,392)}
def stage_light(cam):
    # Chipped trim, dark top, honey reflection and white front edge.
    small=frames([2015])[2015][132:948]
    mineral=small[718:737,956:1562].astype(np.float32)
    mineral=c.resize(mineral,(1340,156),interpolation=c.INTER_CUBIC)
    x,y=coords(156,1340)
    rough=field(692,(156,1340),15,1)*5.4+field(120,(156,1340),57,3)*3.7
    topo=P([50.,57.,56.])[None,None]+rough[:,:,None]
    ray=smooth((x-256.)/171.)*smooth((880.-x)/325.)
    top=topo+(mineral-topo)*.26
    dark=P([14.,13.,14.])+field(65,(156,1340),43,8)[:,:,None]
    for n in range(1995,2016):
        if n in HOLDS:continue
        left,front,upper,right=keyed(GLASS,n)*2.
        u=1920.-1340.+x-left
        t=unit(u/max(54.,1920.-left))
        lip=front+(right-front)*t
        limit=front+(upper-front)*smooth(t**.44)
        yy=y+660.
        coverage=smooth((u+10.)/8.)*smooth((yy-limit+4.)/7.)
        # Darken the old footprint as the front edge recedes from its
        # previous position. This is a separate layer beneath the pawns.
        black=smooth((yy-701.)/27.)*smooth((x-391.)/216.)
        coat=(.18+.74*smooth((n-2003.)/12.))*np.exp(-((u-451.)/257.)**4)
        honey=P([131.,178.,207.])+rough[:,:,None]
        lit=top+(honey-top)*coat[:,:,None]
        trim=smooth((yy-lip+1.5)/1.8)*smooth((lip+7.6-yy)/2.)
        lit=lit+(P([163.,205.,224.])-lit)*trim[:,:,None]
        cut=smooth((lip+9.2-yy)/1.86)
        surf=dark+(lit-dark)*cut[:,:,None]
        opacity=unit(coverage+.86*black)
        colour=dark+(surf-dark)*coverage[:,:,None]
        cam.unique('moving_glass',22.,n,encode(colour,opacity),580.,132.+660.)
def roundel(cam):
    x,y=coords(227,230)
    x-=115.
    y-=85.
    r=np.hypot(x*.96,y)
    dome=smooth((73.-r)/3.)
    stem=smooth((y-23.)/8.)*smooth((41.-np.abs(x))/4.)*smooth((142.-y)/16.)
    ribbon=np.exp(-((y-59.)/11.)**2)*smooth((85.-np.abs(x))/4.)
    mask=unit(np.maximum(dome,stem)+ribbon)
    under=mask*smooth((139.-y)/29.)
    shine=np.exp(-((x+34.)/7.)**2-((y+43.)/8.)**2)
    rim=unit((r-56.)/18.)*dome*smooth((-x+7.)/60.)
    front=P([61.,65.,65.])+shine[:,:,None]*P([91.,167.,185.])+rim[:,:,None]*P([28.,33.,44.])
    noise=field(927,mask.shape,4)*1.7
    front+=noise[:,:,None]
    keys=[]
    for n in range(1995,2016):
        pos=keyed(DOT,n)[1]
        keys.append([n,2.*pos-115.,132.+469.-85.,1.,.89,0.])
    cam.put('sunken_pawn',19.,encode(front,under),keys,trim=False)
def main():
    desk=Board()
    roundel(desk)
    stage_light(desk)
    desk.marked('close_trim')
if __name__=='__main__':main()
