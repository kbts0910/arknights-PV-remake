"""Recreate a sample of the cloth preparations without writing to the atlas."""
from surface import *
import csv
def run():
    scene=Scene(['S03/flag/type_matte.json'])
    rows=[]
    for n,frame in grab([1231,1248,1268,1288,1291,1306,1318,1323],crop=False):
        crop=frame[132:948]
        ref=clean_study(crop,n,type_holdout(scene,n))
        for front,label in [(False,'fly'),(True,'seam')]:
            if front and n<1237:continue
            out=fill_print(n,strip(Pose(n),ref,front),front)
            old=read(CELLS/f'{label}_{n}.png')
            error=c.absdiff(out,old)
            row=(n,label,int(error.max()),float(error.mean()))
            rows.append(row)
            print(*row,flush=True)
    review=BASE/'review'
    review.mkdir(exist_ok=True)
    with (review/'material_check.csv').open('w',newline='') as dest:
        w=csv.writer(dest)
        w.writerow(('frame','panel','max_difference','mean_difference'))
        w.writerows(rows)
    assert all(row[2]==0 for row in rows)
if __name__=='__main__':run()