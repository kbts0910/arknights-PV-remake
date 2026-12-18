"""Study shot focus, hand anchors, dark values and subtitle exposures."""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(BASE.parents[1]))
from Studio.source import np,c,grab,save,fit
STUDY=BASE/'study'
def template(g,base,boxes):
    vals=[]
    for x,y,w,h in boxes:
        patch=base[y:y+h,x:x+w]
        tx=max(0,x-175)
        ty=max(0,y-176)
        roi=g[ty:y+h+200,tx:x+w+175]
        cor=c.matchTemplate(roi,patch,c.TM_CCOEFF_NORMED)
        _,m,_,(u,v)=c.minMaxLoc(cor)
        vals.extend([u+tx-x,v+ty-y,m,float(g[y:y+h,x:x+w].max())])
    return vals
B1=[(155,42,369,254),(110,382,330,90),(476,390,261,80),(860,390,200,76),(1684,148,142,34)]
B2=[(217,363,123,92),(470,363,139,92),(470,488,487,88),(0,0,370,211),(857,0,399,214),(277,637,914,166)]
def main():
    refs={}
    for n,f in grab([1278,1307],crop=False):
        refs[n]=f[132:948,:,1].copy()
    text=[]
    mast=[]
    quant=[]
    grid=[]
    bands=[]
    for n,f in grab(range(1222,1327),crop=False):
        im=f[132:948].copy()
        G=im[:,:,1].copy()
        if 1237<=n<=1288:
            text.append([n]+template(G,refs[1278],B1)+[0,0,0,0])
        elif 1289<=n<1326:
            text.append([n]+template(G,refs[1307],B2))
        # Sweep the rod path as a local maximum of straight, achromatic edges.
        x0=max(375,int(501-.59*(n-1222))-42)
        vals=[n]
        for y in [15,115,215,315,415,515,615,715,798]:
            left=x0+int(.524*y)
            p=G[y-2:y+3,left:left+110].mean(0)
            idx=p.argmax()
            peak=p[idx]
            vals.extend([idx+left,peak])
        mast.append(vals)
        row=[n]
        for p in [im[239:310,30:208],im[80:188,1375:1539],im[631:714,1050:1119],im[90:270,724:1001]]:
            row+=list(np.median(p.reshape(-1,3),axis=0))
        quant.append(row)
        if n in [1222,1226,1231,1236,1239,1243,1247,1251,1255,1259,1263,1267,1271,1275,1279,1283,1287,1291,1295,1299,1303,1307,1311,1315,1318,1322]:
            a=np.uint8(np.clip(np.float32(im[:,400:])*1.37+9.,0,255))
            for x in range(0,1520,100):
                c.line(a,(x,0),(x,815),(79,78,88),1)
                c.putText(a,str((x+400)//10),(x+2,35),c.FONT_HERSHEY_SIMPLEX,.99,(96,161,137),2)
            for y in range(0,816,100):
                c.line(a,(0,y),(1519,y),(79,78,88),1)
                c.putText(a,str(y//10),(1,y+28),c.FONT_HERSHEY_SIMPLEX,.99,(96,161,137),2)
            c.putText(a,str(n),(1255,132),c.FONT_HERSHEY_SIMPLEX,1.7,(127,177,194),3)
            grid.append(fit(a,.5))
        if 1237<=n<1289:
            band=c.resize(im[325:554,55:1145],(479,101),interpolation=c.INTER_AREA)
            c.putText(band,str(n),(3,20),c.FONT_HERSHEY_SIMPLEX,.52,(175,198,211),1,c.LINE_AA)
            bands.append(band)
    for i in range(0,len(grid),6):
        save(STUDY/f'cloth{i}.jpg',np.vstack([np.hstack(grid[j:j+2]) for j in range(i,min(i+6,len(grid)),2)]))
    for i in range(0,len(bands),26):
        save(STUDY/f'words{i}.jpg',np.vstack([np.hstack(bands[j:j+2]) for j in range(i,i+26,2)]))
    for name,data in [('mast',mast),('text',text),('tone',quant)]:
        np.savetxt(STUDY/(name+'.csv'),np.asarray(data),delimiter=',',fmt='%.3f')
if __name__=='__main__':main()
