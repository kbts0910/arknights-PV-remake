from pigment import *
groups=['ink','stone','breeze','gait3']
layers=[x for x in src['layers'] if not x['name'].startswith(('A01_','A02_','A03_','A04_','A05_','B01_','B02_','B03_','B04_','B05_','B06_'))]
for f in groups:
 data=json.loads((p/f/('wind.json' if f=='gait3' else 'patina.json' if f=='stone' else 'layers.json')).read_text(encoding='utf8'))
 print(f,len(data));layers.extend(data)
if (p/'ink/wind.json').exists():
 layers=[l for l in layers if l['name'] not in ('A03_Branches','A02_Swords') and (not l['name'].startswith('Gust_') or l['keys'][0][0]>324)]
 layers.extend(json.loads((p/'ink/wind.json').read_text()))
for l in layers:
 assert (p/l['file']).exists(),l['file']
 assert all(k[-1] is not None for k in l['keys'])
src['layers']=layers
src['preview']=122
(p/'scene.json').write_text(json.dumps(src,ensure_ascii=False),encoding='utf8')
print(len(layers),len(set(l['file'] for l in layers)))
