from S06.steps.ground import *
for n in range(2409,2482):
 if n not in range(2409,2422) and n not in range(2432,2447) and n not in range(2458,2473):continue
 j=0 if n in range(2432,2447) else 1
 p=feet(n)[j];q=xyz(p)+camera(n)
 v=deform(model(bool(j)),p)+camera(n)
 tip=v[np.where(model(bool(j)).P[:,1]>160.)]
 print(n,j,mode(n)[j],int(p[0]),'heel',q[:2].round(1),'toe',tip[:,:2].mean(0).round(1),'yaw',round(p[4],1),'cam',camera(n)[:2].round(1))
