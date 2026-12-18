"""Build reusable cels for the cropped cloth study, using selected painted details."""
import sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parents[1]/'.tools'))
import cv2 as c

# Isolate the moving hem from the trunk. The last point is the lower border of the slit.
# Measurements here are at 1:3. Retain the ink spatters adjacent to the hem.
cuts={
465: (94,88, [(0,125),(90,111),(153,84),(155,75),(90,100),(90,82),(140,32)]),
471: (87,74, [(0,130),(75,107),(135,85),(135,77),(93,86),(85,77),(111,24)]),
477: (81,79, [(0,126),(82,106),(122,86),(113,77),(81,83),(80,68),(112,17)]),
484: (96,85, [(0,129),(72,123),(160,76),(157,62),(99,89),(96,68),(106,33)]),
490: (95,87, [(0,128),(99,92),(150,70),(147,57),(106,94),(96,86),(111,48)]),
496: (72,78, [(0,125),(68,115),(139,82),(138,75),(72,79),(72,74),(118,50)]),
502: (90,94, [(0,133),(75,117),(145,81),(138,78),(89,104),(90,85),(122,54)])
}
def save(name,x):
    if not c.imwrite(str(ROOT/(name+'.png')),x,[c.IMWRITE_PNG_COMPRESSION,3]):raise IOError(name)

def isolate(f,outline):
    Y,X=np.mgrid[:560,:1430]
    img=f[:,:1430].astype('float32')
    l=c.cvtColor(img,c.COLOR_BGR2GRAY)
    # Colour-derived coverage preserves semitransparent dry-brush hairs.
    matte=np.clip((222.-l)/90.,0,1).astype('float32')
    matte=np.where(X>1020,np.clip((221.-l)/165.,0,1),matte)
    # Allow white highlights inside the solid cloth.
    core=c.morphologyEx((l<105).astype('uint8'),c.MORPH_CLOSE,np.ones((20,20),'uint8'))
    core=c.erode(core,np.ones((14,14),'uint8'))
    matte=np.maximum(matte,core*(X<1160))
    poly=np.array(outline+[(154,-1),(490,-1),(490,190),(-1,190)],np.int32)
    poly[0,0]=-1
    # Remove the out-of-focus tree from gaps in cloth.
    keep=np.zeros(l.shape,'uint8')
    c.fillPoly(keep,[3*poly],255)
    keep=np.maximum(keep,255*(l<66).astype('uint8'))
    keep=c.GaussianBlur(keep,(9,9),1.9)
    alpha=matte*keep/255
    alpha*=np.clip((1420-X)/42,0,1)
    # Unmix the off-white paper from partially transparent edges.
    rgb=228+(img-228)/np.maximum(.05,matte[...,None])
    out=np.dstack((np.clip(rgb,0,255),alpha*255)).astype('uint8')
    out[alpha==0]=0
    return out

def scenery(a,b):
    # Compose a panorama from two snowfield samples and one side of the tree.
    ice=c.flip(a[:,1390:1860],1)
    blank=c.flip(b[:,1390:1870],0)
    panel=np.concatenate((ice,blank,ice[:,::-1],blank[:,::-1],ice),1)
    panel=c.GaussianBlur(panel,(3,3),.36)
    for s in (470,950,1420,1900):
        panel[:,s-36:s+36]=c.resize(panel[:,s+50:s+122],(72,560))
        for i in (s-36,s+36):panel[:,i-18:i+18]=c.GaussianBlur(panel[:,i-18:i+18],(19,5),4)
    save('snow',panel)
    # Deep winter tree moves behind the flapping fabric, with its lower trunk continued below the cape.
    tree=np.full((560,420,4),0,'uint8')
    tree[:282,:,:3]=a[:282,:420]
    tree[282:,:,:3]=a[277::-1,:420]
    Y,X=np.mgrid[:560,:420]
    fade=np.clip((417-X)/30.,0.,1.)
    fade*=np.clip((297-X+np.maximum(0,112-Y)*1.12)/22.,0.,1.)
    fade*=np.clip((382-Y)/50,0,1)
    tree[:,:,3]=np.clip((230-c.cvtColor(tree,c.COLOR_BGRA2GRAY).astype('float32'))*5,0,255)*fade
    save('tree',tree)
    
def main():
    cap=c.VideoCapture(str(ROOT.parents[1]/'A Necessary Message.mp4'))
    cap.set(c.CAP_PROP_POS_FRAMES,min(cuts))
    for n in range(min(cuts),max(cuts)+1):
        ok,frame=cap.read()
        if not ok:raise RuntimeError(n)
        if n not in cuts:continue
        f=frame[256:816].copy()
        save('cloth_'+str(n),isolate(f,cuts[n][2]))
        if n==490:a=f
        if n==496:b=f
    cap.release()
    scenery(a,b)

if __name__=='__main__':main()
