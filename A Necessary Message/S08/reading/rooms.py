"""Inspection views of the editable pieces, independent from the reference."""
from assembly import *
def room(folder,which=lambda obj:True,paper=31):
 a=[o for o in load(D/folder/'layers.json') if which(o)]
 return Scene([{'layers':a}],bg=paper)
def plate(tile,who):
 c.putText(tile,who,(10,27),0,.62,(100,159,207),1,c.LINE_AA)
 return tile
def board():
 person=room('paint',lambda o:o['z']>=98 and o['name']!='Ribbon')
 letter=room('paint',lambda o:o['name'].startswith(('Letter','Hand','Cuff')))
 head=room('paint',lambda o:o['z']>=120)
 guards=room('paint',lambda o:o['name'].startswith(('Traveller','Kneeling','Guard','BlueDistant','Bedroll','NearFire')))
 stills=[]
 for title,sc,rect in [('Reader',person,np.s_[:816,807:1367]),('Watch',guards,np.s_[:816,0:745])]:
  img=plate(sc.render(3244)[rect].copy(),title)
  stills.append(img)
 save(R/'Figures.jpg',np.hstack(stills))
 plates=[]
 for n in [3062,3144,3201,3282]:
  x=head.render(n)
  h=x[:364,901:1257].copy()
  q=letter.render(n)[127:621,869:1239].copy()
  plates.append(plate(np.hstack([fit(h,430/364.),fit(q,430/494.)]),str(n)))
 save(R/'InHand.jpg',np.vstack([np.hstack(plates[i:i+2]) for i in (0,2)]))
 deep=room('snow',lambda o:o['z']==167,10)
 near=room('snow',lambda o:o['z']==177,10)
 rows=[]
 for n in [3062,3116,3144,3180,3211,3282]:
  v=deep.render(n).astype('float32')*.35
  f=near.render(n).astype('float32')*.35
  s=np.max(v,axis=2)[:,:,None]*np.float32([3.,2.5,.7])+np.max(f,axis=2)[:,:,None]*np.float32([.58,1.8,3.])
  rows.append(plate(fit(u8(s),.44),str(n)+'     ice   /   gust'))
 save(R/'Parallax.jpg',np.vstack(rows))
 white=room('type',lambda o:o['name'].startswith('DryBrush'),56)
 thin=room('type',lambda o:not o['name'].startswith('DryBrush'),192)
 rows=[]
 for n in [3068,3070,3075,3079,3083,3099,3110,3143]:
  v=white.render(n)[:464,:749]
  f=thin.render(n)[:464,:749]
  rows.append(plate(fit(np.hstack([v,f]),.69),str(n)))
 save(R/'White.jpg',np.vstack(rows))
if __name__=='__main__':board()
