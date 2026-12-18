from tune import *
new=json.loads((D/'layers.json').read_text())
def rest(src):
 return sorted([(l['file'],k) for l in src for k in l['keys'] if k[0]>=325])
assert rest(new)==rest(v2)
for b in [False,True]:
 cuts=[n for n in TIMES if (231<=n<=324 if b else 93<=n<=215)]
 obs=[min(324,key(n)) for n in cuts]
 row=[]
 for src in [v2,new]:
  registry={k[0]:(l,k) for l in src if l['name'].startswith(('B04' if b else 'A04')+'_Collar') for k in l['keys']}
  m=[]
  for n in obs:
   l,k=registry[n]
   q=proxy(tex(l),rootmat(k,b))
   m.append(measure(q,b)[[0,2]])
  mat=np.array(m)
  print('AB'[b], 'V2' if src is v2 else 'V3',len(m), 'SD',mat.std(0).round(2),'mean jump',np.abs(np.diff(mat,axis=0)).mean(0).round(2),'p95',np.quantile(np.abs(np.diff(mat,axis=0)),.95,axis=0).round(2))
 print('n325+ pass')

