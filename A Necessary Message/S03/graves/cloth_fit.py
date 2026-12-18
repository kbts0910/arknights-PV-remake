from stage import *
def analyse():
 rows=[]
 marks=[]
 for n,a in source(range(1124,1218)):
  v=remap(a,n,-.84,910,0,288,675)
  g=v[:,:,1].astype('float32')
  if n in (1124,1137,1143,1164,1174,1185):
   lines=[]
   for y in [360,380,390,407,425,450,475,500,525,550,570,582,590,604,610,619,627,640,650]:
    r=np.mean(g[y-1:y+2],axis=0)[91:188]
    xs=1001+np.where(r<np.interp(y,[310,500,650],[41,53,51]))[0]
    lines.append(f'{y}/{xs[0]}-{xs[-1]}' if xs.size else str(y))
   print(n,' '.join(lines),flush=True)
  x,y=coords(g.shape);x+=910
  guard=(x>np.interp(y,[0,123,245,337,421],[1071,1065,1075,1081,1091]))|((x<np.interp(y,[0,123,245,370],[1034,1034,1004,975]))&(x>948))
  marks_mask=(g<38.)&(y>100)&(y<343)&guard
  ys,xs=np.where(marks_mask)
  if len(xs)>65:
   span=[xs.min(),ys.min(),xs.max(),ys.max()]
   rows.append([n,len(xs),*span])
   if len(marks)<50:
    roi=u8(v[82:358].astype('float32')*2.5)
    c.putText(roi,str(n),(11,25),0,.69,(15,210,250),1,c.LINE_AA)
    marks.append(fit(roi,.62))
 print(rows,flush=True)
 if marks:
  while len(marks)%7:marks.append(np.zeros_like(marks[0]))
  save(R/'flag_brush.jpg',np.vstack([np.hstack(marks[i:i+7]) for i in range(0,len(marks),7)]))
if __name__=='__main__':analyse()
