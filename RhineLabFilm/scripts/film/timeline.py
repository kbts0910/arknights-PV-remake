"""Inclusive source-frame intervals, always 25 fps. Overlaps are real dissolves."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
CUTS={
 'preface':(0,168,'01  •  Partners'),
 'visit':(169,1024,'VISIT   /   X-001'),
 'reels':(1025,1309,'03  •  Optical archive'),
 'corridor':(1310,1488,'04  •  Trimounts'),
 'directory':(1489,1817,'05  •  Departments'),
 'kristen':(1818,2359,'06  •  General Control'),
 'structure':(2360,3025,'07  •  Structural Studies'),
 'energy':(3026,3635,'08  •  Energy'),
 'originium':(3636,4186,'09  •  Originium Arts'),
 'ecology':(4187,4699,'10  •  Ecology'),
 'expedition':(4700,5214,'11  •  Scientific Investigation'),
 'bound':(5176,5965,'12  •  Endless records'),
 'emblem':(5922,6139,'13  •  Identity'),
 'interface':(6140,6635,'14  •  Restricted access'),
 'infusion':(6636,6787,'15  •  Haydn'),
 'pills':(6788,6885,'16  •  Pharmaceuticals'),
 'cells':(6886,7016,'17  •  Chimerism'),
 'incident':(7017,7438,'18  •  C-023'),
 'ink':(7120,7373,'18b  •  Precipitate'),
 'transfer':(7439,7662,'19  •  Subject transfer'),
 'warning':(7663,7833,'20  •  Access denied'),
 'outro':(7834,7968,'21  •  Arknights'),
 'os':(1025,7833,'22  •  Analysis OS'),
 'dialogue':(1025,7833,'23  •  Dialogue')
}
SHOTS=list(CUTS)[:-2]
MOD={'preface':'credits','outro':'credits','reels':'turntable','transfer':'spools',
 'structure':'profile','energy':'profile','originium':'profile','ecology':'profile','expedition':'profile',
 'os':'type','dialogue':'type','warning':'terminal','interface':'terminal','infusion':'haydn','pills':'haydn'}
CUES=[(int(a),int(z),kind,line) for a,z,kind,line in (row.split('\t') for row in (ROOT/'assets/film/subtitles.tsv').read_text('utf8').splitlines() if row)]
GATES={'incident':[(7017,7119),(7200,7280),(7374,7438)],'ink':[(7120,7201),(7280,7373)]}
def strips(k):
 return GATES.get(k,[CUTS[k][:2]])
def shot_at(f):
 return [k for k in SHOTS if any(x<=f<=z for x,z in strips(k))]
def ranges(spec):
 for item in spec.split(','):
  args=list(map(int,item.split('-')))
  yield from range(args[0],args[-1]+1)
# The transfer has one stationary graphic over pictures with damaged sync.
TORN=(7517,7518,7526,7529,7563,7584)
# The final subtitles cross a damaged film gate. Some fields spill into
# neighbouring frames. Offsets and scaling are in the subtitle plane.
DAMAGE={7433:(7280, .61,4.54,1.001,1.02),7439:(7446,0.,34.21,1.031,1.064),
        7445:(7446,0.,24.8,1.056,.51),7446:(7446,0.,13.06,1.029,1.054),
        7448:(7446,-.2,-6.22,1.014,1.018),7449:(7446,0.,6.31,1.009,1.018),
        7450:(7446,0.,.05,1.002,1.007),7451:(7446,0.,0.,1.,1.),
        7656:(7580,151.18,.11,1.319,1.006)}
def ids(name):
 if name in ('transfer_type','transfer_clean'):return TORN
 a,z,_=CUTS[name]
 if name=='dialogue':return sorted(set([f for f,_,_,_ in CUES]+list(DAMAGE)))
 if name=='os':return [1025,*range(5461,5491),*range(6145,6175),6200,*range(7663,7693),7824]
 if name in GATES:return [f for start,end in strips(name) for f in range(start,end+1)]
 return range(a,z+1)
def sample_count(k,f):
 if k in ('dialogue','os','transfer_type'):return 96
 if k=='transfer_clean':return 36
 if k=='pills':return 80
 if k in ('corridor','infusion','interface','warning'):return 48
 if k in ('preface','outro'):return 36
 if k=='bound' and f<5370 or k in ('reels','transfer') and (1100<=f<=1140 or f>=7440):return 36
 return 24
# The same exposure keys drive the editable VSE and the offline finish.
DISSOLVE={'bound':[(5176,0.),(5184,.035),(5190,.14),(5196,.50),(5201,.698),(5208,.85),(5214,1.)],
          'ink':[(7199,1.),(7200,.55),(7201,.19),(7280,.62),(7281,1.)]}
MASTER='00  •  VISIT   /   05:18:19'
DURATION=7969
FPS=25
OS_LEVEL=[(1025,1),(1488,1),(1489,0),(1500,0),(1501,.48),(1817,.48),(1818,1),(5173,1),(5209,0),(5459,0),(5467,.88),(5476,1),(6139,1),(6140,0),(6144,0),(6150,1),(6628,1),(6635,.1),(6636,0),(7662,0),(7668,.87),(7676,1),(7823,1),(7825,0)]
# Motion tile edges for the foyer pullback, measured in the 1920 gate.
# These also set the native lens keys and principal point of the shot.
FOYER_FOLDS=[
 (351,1608,207,914),(259,1690,153,960),(194,1748,114,988),
 (145,1791,85,1010),(107,1824,63,1029),(78,1850,46,1041),
 (56,1870,33,1053),(39,1885,23,1062),(25,1896,15,1067),
 (15,1905,9,1072),(10,1910,6,1074),(6,1914,4,1076),
 (4,1916,2,1077),(2,1918,1,1078),(1,1919,0,1079)]
