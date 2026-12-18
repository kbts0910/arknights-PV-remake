"""Independent motion of wordmarks. Register the ink of each stable
word in the engraving's own coordinate system. This also separates
cream highlights on the bright sleeve from white printed type.
"""
from press import *
TABLE=TRACK/'letter_paths.csv'
def fit(frame,plate,box):
    x,y,w,h=box
    target=frame[y:y+h]
    glyph=plate[y:y+h,x:x+w]
    response=c.matchTemplate(target,glyph,c.TM_CCOEFF_NORMED)[0]
    j=int(np.argmax(response))
    shift=.0
    if 0<j<len(response)-1:
        l,m,r=response[j-1:j+2]
        shift=float(np.clip(.5*(r-l)/max(1.e-5,2.*m-r-l),-.5,.5))
    return (j+shift-x,float(response[j]))
TERMS={
 'K':(4216,4138,4228,[(328,0,739,183),(699,0,682,193),(1050,0,496,200)]),
 'Q':(4216,4161,4228,[(315,846,966,226),(288,850,589,195),(1028,845,520,195)]),
 'W':(4265,4252,4281,[(369,402,786,242),(504,427,588,195),(786,410,692,216)]),
 'D':(4312,4302,4327,[(291,601,550,154),(535,819,623,96)])}
def measure_ink(parts):
    rows=[]
    for part in parts:
        ref,a,b,zones=TERMS[part]
        template=u8(255.*stock(ref))
        for n in range(a,b+1):
            if n in HOLDS or not (INK/f'white_{n}.png').is_file():continue
            f=u8(255.*stock(n))
            batch=[fit(f,template,r) for r in zones]
            seq=np.array(sorted(batch,key=lambda z:-z[1]))
            valid=seq[:,1]>.45
            match=seq[valid]
            if not valid.any():match=seq[:1]
            dx=np.median(match[:,0])
            rows.append([part,n,float(dx),*np.ravel(P(batch)).tolist()])
            print(part,n,round(float(dx),3),np.round(batch,2).tolist(),flush=True)
    return rows
def write_table(rows):
    with TABLE.open('w',encoding='ascii',newline='') as f:
        out=csv.writer(f)
        out.writerow(['mark','frame','measured_dx','ox1','r1','ox2','r2','ox3','r3'])
        out.writerows(rows)
if __name__=='__main__':
    rows=measure_ink(sys.argv[1:] or TERMS)
    if not sys.argv[1:]:write_table(rows)
