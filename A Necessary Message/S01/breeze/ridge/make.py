"""Rebuild the short, held marks from F56 through F216, inclusive."""
from western import *
from ice import plate
def build(tag='layers'):
 sheet=Sheet(tag)
 for n,src in grab(sorted(WEST|ACTIVE)):
  under=plate(n)
  east(sheet,n,src,under)
  near(sheet,n,src,under)
  print(n,len(sheet.stack.layers),flush=True)
 assert len(REMOVE)==20
 assert all(x.startswith(('A02_Spindrift_','Dry_Brush_')) for x in REMOVE)
 sheet.finish()
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else 'layers')
