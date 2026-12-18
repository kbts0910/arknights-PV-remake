from pathlib import Path
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
with TemporaryDirectory(dir='.',prefix='edge_review_',ignore_cleanup_errors=True) as d, sync_playwright() as p:
 c=p.chromium.launch_persistent_context(str(Path(d).resolve()),channel='msedge',headless=True,viewport={'width':1440,'height':900},args=['--allow-file-access-from-files'])
 page=c.pages[0]
 errors=[]
 page.on('pageerror',lambda ex:errors.append(str(ex)))
 page.goto(Path('Compare.html').resolve().as_uri(),wait_until="domcontentloaded")
 page.wait_for_function("ready && frame===450 && vs.every(v=>v.readyState>=2&&!v.seeking)")
 page.evaluate("()=>{window.trace=[];const prevDisplay=display;display=n=>{window.trace.push(n);prevDisplay(n)};}")
 for button,first in [('hair',450),('loop',300)]:
  page.evaluate("window.trace=[]")
  page.click('#'+button)
  page.wait_for_function(f"trace.filter((n,i)=>i>0&&n<trace[i-1]).length>=2 && playing && frame>{first+7}",timeout=90000)
  page.keyboard.press('Space')
  page.wait_for_function("!playing && vs.every(v=>!v.seeking)")
  trace=page.evaluate("window.trace.slice()")
  print(button,min(trace),max(trace),trace.count(first),flush=True)
  assert min(trace)>=first and max(trace)<first+50
 page.click('[data-n="487"]')
 page.wait_for_function("frame===487 && !loopStart")
 page.screenshot(path='review/Compare-stack.jpg')
 page.click('[data-n="490"]')
 page.wait_for_function('frame===490 && !loopStart')
 page.click('#pair')
 for i in [491,492,493]:
  page.keyboard.press('ArrowRight')
  page.wait_for_function(f'frame==={i}')
 page.screenshot(path='review/Compare-pair.jpg')
 page.click('#run')
 page.wait_for_function("!playing&&frame===499")
 for width in [1920,1440,1366,1100,900,720]:
  page.set_viewport_size({'width':width,'height':810})
  assert page.evaluate('document.body.scrollWidth')<=width
 print('tested F487 & F490-F493, both layouts and end, errors:',errors)
 assert not errors
 c.close()