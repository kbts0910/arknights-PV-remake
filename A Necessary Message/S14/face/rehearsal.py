"""In-memory proof of layer edits. Does not replace production frames."""
from tableau import *
from lumen import SKY
class Preview(Folio):
    def __init__(self):
        super().__init__()
        self.ctrl={}
        self.animated={}
        self.buffer=np.zeros((1080,W,3),np.uint8)
    def note(self,key,z,n,im,x,y,scale=1.,finish=None):
        a,b,k,w=self.params(key,n)
        pose=[(x-960.)*k+960.+a,(y-540.)*k+540.+b-256.,scale*k,w,0.]
        draw(self.buffer,im,pose,0)
    def render(self,n):
        self.buffer[:]=0
        with getcam(n) as cam:
            project_paint(self,n,cam)
            project_letters(self,n)
            project_frame(self,n,cam)
        return self.buffer.copy()
def proof():
    model=Scene([BASE/'layers.json'],origin=0,h=1080)
    edit=Preview()
    n=5374
    for m in (5301,5318,5356,n):
        baseline=edit.render(m)
        paired=model.render(m)
        d=c.absdiff(baseline,paired)
        print(m,'default equality, MAE, maximum',bool(np.array_equal(baseline,paired)),d.mean(),d.max(),flush=True)
        assert np.array_equal(baseline,paired)
    edit.ctrl={a:[0.,0.,1.,0.] for a,x,y in FONT}
    plain=edit.render(n)
    edit.ctrl.update({a:[0.,0.,1.,0.] for a in SKY})
    dry=edit.render(n)
    assert c.absdiff(plain,baseline).mean()>1.
    assert c.absdiff(plain,dry).mean()>1.
    experiment=Preview()
    experiment.ctrl={'Crown':[0.,0.,1.,0.]}
    missing=experiment.render(n)
    diff=c.absdiff(missing,baseline)
    assert diff[255:580,1320:1700].mean()>1.
    print('Type hidden',round(c.absdiff(plain,baseline).mean(),3),'bokeh hidden',round(c.absdiff(plain,dry).mean(),3),'one lamp off',round(diff.mean(),3),flush=True)
    check=Preview()
    check.animated={'Crown':[[5368,0,0,1.,1.],[5374,-6.,3.,1.,.9]]}
    assert np.allclose(check.params('Crown',5371),[-3.,1.5,1.,.95])
    print('Interpolation validated',check.params('Crown',5371),flush=True)
    montage=[]
    for img,name in [(baseline,'F5374    /    Calibrated exposure'),(plain,'Typography hidden'),(dry,'Typography and lamps hidden'),(missing,'Crown lamp hidden')]:
        tile=small(img,(960,540))
        c.putText(tile,name,(20,58),0,.7,(208,223,242),1,c.LINE_AA)
        montage.append(tile)
    save(BASE/'review/Controls.jpg',np.vstack([np.hstack(montage[:2]),np.hstack(montage[2:])]))
if __name__=='__main__':proof()
