"""Local font instances for director captions and the bold incident title."""
from pathlib import Path
from timeline import ROOT
import os,sys
from fontTools.ttLib import TTFont
import json
os.chdir(ROOT)
sys.path.append(str(ROOT/'cache/modules'))
base=Path('assets/private')
def faces():
 import shutil
 # The live label needs the barred I, the short-shouldered N and the
 # slashed, full-height counters at a different weight from the captions.
 for name,weight,alts in [('Stamp','DemiBold',{'I':'I.ss03'}),
                          ('Catalog','Bold',{'N':'N.ss02','0':'zero.slsh.lf','1':'one.lf'})]:
  output=base/f'Visit-{name}.otf'
  if output.exists():continue
  t=TTFont(base/f'Novecentosanswide-{weight}.otf',recalcTimestamp=False)
  for table in t['cmap'].tables:
   if table.isUnicode():
    for ch,nm in alts.items():table.cmap[ord(ch)]=nm
  for i in [1,4,6]:t['name'].setName('Visit'+name,i,3,1,1033)
  t.save(output)
 # Use Novecento's existing full-height number and uppercase hyphen.
 target=base/'Visit-Orbit.otf'
 if not target.exists():
  face=TTFont(base/'Novecentosanswide-Normal.otf',recalcTimestamp=False)
  for table in face['cmap'].tables:
   if table.isUnicode():
    for ch,nm in {'1':'one.lf','-':'hyphen.case'}.items():
     assert nm in face.getGlyphOrder()
     table.cmap[ord(ch)]=nm
  for i in (1,4,6):face['name'].setName('Visit-Orbit',i,3,1,1033)
  face.save(target)
 target=base/'Visit-File.otf'
 if not target.exists():
  t=TTFont(base/'Novecentosanswide-Bold.otf',recalcTimestamp=False)
  for table in t['cmap'].tables:
   if table.isUnicode():
    for ch,nm in zip('023-',['zero.lf','two.lf','three.lf','hyphen.case']):table.cmap[ord(ch)]=nm
  for i in [1,4,6]:t['name'].setName('VisitFile',i,3,1,1033)
  t.save(target)
 for fn in ['arial.ttf','arialbd.ttf','times.ttf','ariblk.ttf','georgia.ttf','segoeui.ttf','msyh.ttc','impact.ttf']:
  if not (base/fn).exists():
   shutil.copyfile(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/fn,base/fn)
 target=base/'Visit-ProfileSC.ttf'
 if not target.exists():
  t=TTFont(base/'NotoSansSC-Medium.ttf',recalcTimestamp=False)
  # A narrow middle dot is only used on the biographical cards.
  k=t.getBestCmap()[ord('·')]
  g=t['glyf'][k]
  for i,(x,y) in enumerate(g.coordinates):
   g.coordinates[i]=(round((x-500)*.68+285),round((y-382)*.68+382))
  g.recalcBounds(t['glyf']);t['hmtx'][k]=(570,g.xMin)
  for i in [1,4,6]:t['name'].setName('VisitProfileSC',i,3,1,1033)
  t.save(target)
 # Tracked as small adjustments to an actual font. Preserve all curves,
 # TrueType flags and metrics, including glyphs outside the current copy.
 target=base/'Visit-IncidentSC.ttf'
 if not target.exists() or target.stat().st_mtime < Path('assets/film/incident-type.json').stat().st_mtime:
  t=TTFont(base/'NotoSansSC-Medium.ttf',recalcTimestamp=False)
  for ch,changes in json.loads(Path('assets/film/incident-type.json').read_text('utf8')).items():
   name=t.getBestCmap()[ord(ch)]
   g=t['glyf'][name]
   assert len(g.coordinates)==len(changes),ch
   for i,((x,y),(dx,dy)) in enumerate(zip(g.coordinates,changes)):
    g.coordinates[i]=(x+dx,y+dy)
   g.recalcBounds(t['glyf'])
   t['hmtx'][name]=(t['hmtx'][name][0],g.xMin)
  for i in [1,4,6]:t['name'].setName('VisitIncidentSC',i,3,1,1033)
  t.save(target)
if __name__=='__main__':faces()
