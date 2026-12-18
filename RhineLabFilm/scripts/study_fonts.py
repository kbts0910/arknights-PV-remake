"""Blender: bind locally provided fonts to the editable study file; write a new copy."""
import bpy as b
import sys
from pathlib import Path
src=Path(b.data.filepath)
if not b.context.scene.get('study_silent'):
    raise SystemExit('Use a silent study copy')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
fallback=Path(args[0]).resolve() if args else None
out=src.with_name(src.stem+'-Local.blend')
if out.exists():raise FileExistsError(out)
loaded={}
missing=set()
count=0
for c in b.data.curves:
    if not isinstance(c,b.types.TextCurve):continue
    for slot in ('font','font_bold','font_italic','font_bold_italic'):
        name=c.get('study_'+slot)
        if not name:continue
        if Path(name).name!=name:raise ValueError('Invalid font filename')
        path=src.parent/'assets/private'/name
        if not path.is_file():
            missing.add(name)
            if fallback is None:continue
            path=fallback
        if path not in loaded:loaded[path]=b.data.fonts.load(str(path),check_existing=True)
        setattr(c,slot,loaded[path])
        count+=1
if missing and not fallback:raise FileNotFoundError(', '.join(sorted(missing)))
print('Local font slots',count,'font files',len(loaded),'substituted',sorted(missing))
for font in loaded.values():
    if not font.packed_file:font.pack()
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
