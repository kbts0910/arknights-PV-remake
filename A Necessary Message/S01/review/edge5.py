from pathlib import Path
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
with TemporaryDirectory(dir='.',prefix='edge_review_',ignore_cleanup_errors=True) as d, sync_playwright() as p:
    c=p.chromium.launch_persistent_context(str(Path(d).resolve()),channel='msedge',headless=True,viewport={'width':1440,'height':900},args=['--allow-file-access-from-files'])
    page=c.pages[0]
    errors=[]
    page.on('pageerror',lambda ex:errors.append(str(ex)))
    page.goto(Path('Compare.html').resolve().as_uri(),wait_until="domcontentloaded")
    page.wait_for_function("ready && frame===300 && vs.every(v=>v.readyState>=2&&!v.seeking)")
    page.screenshot(path="review/Compare-stack.jpg")
    page.evaluate("()=>{window.trace=[]; const prevDisplay=display;display=n=>{window.trace.push(n);prevDisplay(n)};}")
    page.click('#loop')
    page.wait_for_function("trace.filter((n,i)=>i>0&&n<trace[i-1]).length>=2 && playing && frame>313",timeout=19000)
    page.keyboard.press('Space')
    page.wait_for_function("!playing && vs.every(v=>!v.seeking)")
    trace=page.evaluate("window.trace.slice()")
    print("displayed frame count",len(trace),flush=True)
    assert min(trace)>=300 and max(trace)<=349 and max(trace)>=346
    print('loop min/max/restarts',min(trace),max(trace),trace.count(300))
    page.click('#pair')
    page.screenshot(path="review/Compare-pair.jpg")
    page.click('[data-n="365"]')
    page.wait_for_function("frame===365 && !repeatWalk")
    page.keyboard.press('ArrowRight')
    page.wait_for_function("frame===366")
    for n in (87,118,152,250,300):
        page.click(f'[data-n="{n}"]')
        page.wait_for_function(f"frame==={n} && vs.every(v=>v.readyState>=2&&!v.seeking)")
    for width in [1920,1440,1366,1090,900,860,720]:
        page.set_viewport_size({'width':width,'height':810})
        print(width,page.evaluate("document.body.scrollWidth"))
    print('errors',errors)
    assert not errors
    c.close()