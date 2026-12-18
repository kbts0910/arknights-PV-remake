from stage import *
# Diagnostic crops around each arc's apex, with 100 x 50 grid.
ARCS=[
[(1113,1000),(1117,750),(1120,510),(1124,220),(1127,50)],
[(1131,2180),(1135,2010),(1139,1810),(1143,1560),(1147,1330),(1151,1110),(1155,800),(1159,560),(1163,340),(1167,110),(1171,-110)],
[(1162,2200),(1167,2080),(1172,1870),(1177,1650),(1182,1400),(1187,1160),(1192,970),(1197,770),(1202,610),(1207,360),(1212,90),(1216,-95)],
[(1195,2300),(1200,2090),(1205,1890),(1210,1760),(1215,1570),(1220,1490)]
]
def build():
 keys=sorted(set(n for curve in ARCS for n,_ in curve))
 crops={(i,n):None for i,curve in enumerate(ARCS) for n,_ in curve}
 for n,a in source(keys):
  for i,curve in enumerate(ARCS):
   if n not in dict(curve):continue
   x0=int(np.clip(round(dict(curve)[n]/100)*100-500,0,920))
   if x0==920:x0=900
   vr=a[400:,x0:x0+1000]
   view=u8(vr.astype('float32')*2.25)
   for x in range(0,1000,100):
    for y in range(0,414,50):c.circle(view,(x,y),2,(67,173,205),-1)
    c.putText(view,str(x0+x),(x+2,22),0,.61,(60,186,241),2,c.LINE_AA)
   c.putText(view,str(n),(15,390),0,.85,(44,230,230),2,c.LINE_AA)
   crops[i,n]=fit(view,.575)
 for i,curve in enumerate(ARCS):
  ims=[crops[i,n] for n,_ in curve]
  if len(ims)%2:ims.append(ims[-1]*0)
  save(R/f'arc{i}.jpg',np.vstack([np.hstack(ims[j:j+2]) for j in range(0,len(ims),2)]))
if __name__=='__main__':build()
