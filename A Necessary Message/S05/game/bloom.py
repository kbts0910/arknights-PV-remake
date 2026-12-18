"""Halation on the large overexposed strokes. This is projected from the
letterpress mattes only, so intensity stays editable independently."""
from board import *
INTENSITY={
1901:.28,1902:.68,1903:.69,1915:.15,1916:.23,1917:.27,1918:.13,
1922:.24,1923:.66,1924:.67,1925:.24,1935:.19,1936:.22,
2012:.11,2013:.24,2014:.36,2015:.55,2016:.12,2017:.55,2018:.53,2019:.31,
2020:.19,2073:.17,2074:.26,2075:.36,
2078:.41,2079:.36,2080:.22,2085:.29,2086:.23,2102:.17,2103:.15,
2137:.105,2138:.11,2139:.115,2140:.145,2141:.26,2142:.34,2143:.39,
2144:.45,2145:.48,2146:.47}
def main():
    deck=Board()
    words=show(['letterpress'],origin=132,h=816)
    for n,multiplier in INTENSITY.items():
        design=words.render(n)[:,:,1].astype(np.float32)/255.
        soft=blur(design,3.)
        reduced=c.resize(design,(480,204),interpolation=c.INTER_AREA)
        wide=c.resize(blur(reduced,5.4),(1920,816),interpolation=c.INTER_CUBIC)
        superwide=c.resize(blur(reduced,13.),(1920,816),interpolation=c.INTER_CUBIC)
        cloud=.73*soft+.41*wide+.29*superwide
        haze=unit(multiplier*cloud)
        if n==1924:
            # The dry brush touches both sides of the aperture.
            haze[320:407]+=multiplier*unit(c.resize(blur(reduced,6.),(1920,816))[320:407])*.18
        if 1922<=n<=1925:haze*=smooth((np.arange(816,dtype=np.float32)[:,None]-277.)/51.)
        hue=[216.,229.,246.] if n<=2015 else [223.,233.,248.]
        deck.unique('halo_'+str(int(multiplier*100)),155.,n,encode(hue,haze*unit((wide+.036*soft)*14.)),0,132)
    deck.marked('bloom')
if __name__=='__main__':main()
