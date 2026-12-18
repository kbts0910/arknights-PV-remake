from pathlib import Path
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory
with TemporaryDirectory(dir='.',prefix='edge_review_',ignore_cleanup_errors=True) as d, sync_playwright() as p:
    c=p.chromium.launch_persistent_context(str(Path(d).resolve()),channel='msedge',headless=True,viewport={'width':1440,'height':900},args=['--allow-file-access-from-files'])
    page=c.pages[0]
    page.on('pageerror',lambda ex:print(str(ex)))
    page.goto(Path('Compare.html').resolve().as_uri(),wait_until="domcontentloaded")
    page.wait_for_function("ready && vs.every(v=>v.readyState===4&&!v.seeking)")
    def check():
        print(page.evaluate('[ready, playing, frame, pending, vs.map(v=>[v.currentTime,v.error?.message,v.readyState]),queue.map(q=>q.size),[$("status").className]]'))
    check()
    page.screenshot(path="review/Compare-stack.jpg")
    for n in (118,152,250):
        page.click(f'[data-n="{n}"]')
        page.wait_for_function(f"frame==={n} && vs.every(v=>v.readyState>=2&&!v.seeking)")
        check()
    page.click('#pair')
    page.click('[data-n="365"]')
    page.wait_for_function("frame===365");check()
    page.screenshot(path="review/Compare-pair.jpg")
    page.keyboard.press('ArrowRight')
    page.wait_for_function("frame===366");check()
    page.click('#run')
    for _ in range(4):
        page.wait_for_timeout(460);check()
    page.keyboard.press('Space')
    page.wait_for_timeout(300);check()
    c.close()
