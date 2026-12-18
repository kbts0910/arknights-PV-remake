from board import *
from trace import white_mask
def centroid(mask,x0,x1,y0,y1):
    local=mask[y0:y1,x0:x1]
    idx=np.where(local.sum(0)>4.)[0]+x0
    idy=np.where(local.sum(1)>4.)[0]+y0
    if len(idx)<1 or len(idy)<1:return [0,0,0,0,0,0,0]
    y,x=np.nonzero(local)
    return [idx[0],idx[-1],idy[0],idy[-1],round(x.mean())+x0,round(y.mean())+y0,len(x)]
def reg():
    records=[]
    for n,f in grab(range(START,END+1),crop=False):
        m=white_mask(f)
        if n<2016:
            k=centroid(m,334,1584,128 if n<=1914 else 262,449 if n<=1913 else 497)
            a=centroid(m,712,1190,436 if n<=1914 else 468,617 if n<=1914 else 581)
            q=centroid(m,292,1626,597 if n<1937 else 574,919 if n<1937 else 789)
            d=[centroid(m,j,j+294,794,888)[-1] for j in (317,821,1354)]
        elif n<2077:
            k=centroid(m,130,1736,132,343)
            a=centroid(m,153,250,187,271)
            q=centroid(m,1390,1876,193,274)
            d=centroid(m,1184,1920,510,594)[0:3]
        else:
            k=centroid(m,0,809,132,878)
            a=centroid(m,782,1590,132,936)
            q=centroid(m,1645,1730,132,948)
            d=centroid(m,1777,1920,363,707)[:3]
        records.append([n,*k,*a,*q,*d])
    np.savetxt(BASE/'study'/'boxes.csv',np.array(records,int),delimiter=',',fmt='%d')
if __name__=='__main__':reg()
