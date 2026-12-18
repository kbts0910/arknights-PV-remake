"""Second pass: a sparse glaze of grain, pooled wash and broken tips only on the dark foreground."""
from pigment import *
D=p/'stone'
ls=json.loads((D/'layers.json').read_text())
for layer in ls:
 if len(layer['name'].split('_'))>=3:
  for k in layer['keys']:
   k[4]=min(1,k[4]*1.1)
path=D/'grain';path.mkdir(exist_ok=True)
rng=np.random.default_rng(317)
y,x=np.mgrid[:560,:780].astype('float32')
for n,im in readframes(234,325):
 if n not in B_TIMES:continue
 k=B_TIMES[B_TIMES.index(n)+1]-1
 patch=im[:,1140:].astype('float32')
 # Follow only the broad tone of the column and ground. No drawing pixels transferred.
 tone=c.resize(c.resize(patch,(52,37),interpolation=c.INTER_AREA),(780,560),interpolation=c.INTER_CUBIC)
 g=tone[:,:,1]
 field=clip((198-g)/52)*clip((x-41)/110)*clip((y+1.3*x-487)/65)
 field*=clip(np.maximum((x-266)/80,(y-262)/45))
 b=grain(int(rng.choice(KEYS)))
 u=rng.integers(0,240)
 sample=b[:,u:u+780].astype('float32')
 charge=(sample[:,:,0]-128)*2.1+(sample[:,:,1]-128)*2.3
 direction=roughnoise(rng,37,780,560)*18+roughnoise(rng,12,780,560)*12
 mark=direction+charge
 alpha=clip((np.abs(mark)-4)/48)*field*.55
 guided=to8(tone+np.clip(mark,-69,65)[:,:,None])
 guided[alpha<.006]=0
 file=path/f'grain_{n}.png'
 c.imwrite(str(file),np.dstack([guided,to8(255*alpha)]))
 ls.append(dict(name='B07_Dapple_'+str(n),file=file.relative_to(p).as_posix(),z=16.55,keys=[[i,1140,256,1,float(np.interp(n,[234,240,318,324],[.42,1,1,.43]))] for i in [n,k]]))
(D/'patina.json').write_text(json.dumps(ls))
