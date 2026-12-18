# Cross-sections are ordered around the ring. Keep the bores fully open.
def annulus(name,r1,r2,z1,z2,mat,p,bevel=2):
 d=min(bevel,(z2-z1)*.46,(r2-r1)*.46)
 prof=[(r1,z1+d),(r1+d,z1),(r2-d,z1),(r2,z1+d),(r2,z2-d),(r2-d,z2),(r1+d,z2),(r1,z2-d)]
 return spin_mesh(name,prof,mat,p,n=192,smooth=False)
def strip(name,R1,R2,z1,z2,a0,a1,m,p,N=112):
 vs=[];fs=[]
 for j in range(N+1):
  a=radians(lerp(a0,a1,j/N))
  for rad,v in [(R1,z1),(R2,z1),(R2,z2),(R1,z2)]:vs.append((rad*cos(a),rad*sin(a),v))
  if j:
   for k in range(4):fs.append((4*j+k-4,4*j+(k+1)%4-4,4*j+(k+1)%4,4*j+k))
 fs.extend([(0,1,2,3),(-1+len(vs),-2+len(vs),-3+len(vs),-4+len(vs))])
 return mesh(name,vs,fs,m,p)
def fine(rad,z,c,p,w=1.6,name='Specular line',start=0,end=360):
 return orbit(name,0,0,rad,c,w,z,p,start=start,end=end,n=220)
