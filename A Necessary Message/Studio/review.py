"""Offline functional review in a clean headless Edge profile, isolated from the user's browser."""
from pathlib import Path
import sys,os,json,tempfile,shutil,time
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'Watch'
Q=D/'checks';Q.mkdir(exist_ok=True)
tmp=ROOT/'Session08'
profile=Path(tempfile.mkdtemp(prefix='review_',dir=tmp))
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch_persistent_context(str(profile),channel='msedge',headless=True,viewport=dict(width=1600,height=900),args=['--disable-background-networking','--no-first-run','--mute-audio','--disable-component-update','--allow-file-access-from-files'])
  page=browser.pages[0] if browser.pages else browser.new_page()
  errors=[]
  page.on('pageerror',lambda err:errors.append(str(err)))
  page.on('console',lambda v:print(v.type,v.text,flush=True) if v.type=='error' else None)
  page.goto((D/'Review.html').as_uri())
  page.wait_for_function("ready && !v.seeking && document.querySelector('output').value.includes(' / ')",timeout=35000)
  print('Loaded',page.evaluate('[edit.out,frame,v.videoWidth,v.videoHeight,v.duration]'),flush=True)
  initial=page.evaluate("frame")
  def check(f):
   page.wait_for_function(f'frame==={f} && !v.seeking && !playing')
   r=page.evaluate("""()=>[...document.querySelectorAll('canvas')].map(c=>{const p=c.getBoundingClientRect();return [p.width,p.height,p.x,p.y]})""")
   assert all(abs(w/h-16/9)<.015 and w>260 and h>146 and x>=0 and y>=0 for w,h,x,y in r),(f,r)
   print('At',f,r,flush=True)
  check(initial)
  assert initial==450 and page.evaluate("edit.out")==5821
  page.screenshot(path=str(Q/'Review.png'))
  page.click('#moments [data-n="300"]');check(300)
  page.click('#moments [data-n="487"]');check(487)
  page.select_option('#chapter','450');check(450)
  page.evaluate("document.activeElement.blur()")
  page.keyboard.press('g')
  page.fill('#target','F487');page.keyboard.press('Enter');check(487)
  page.keyboard.press('n');check(490)
  page.evaluate('location.hash="F493"');check(493)
  page.fill('#target','495');page.click('#jump button');check(495)
  page.evaluate('location.hash="F450"');check(initial)
  page.keyboard.press('ArrowRight');check(initial+1)
  page.keyboard.press('ArrowLeft');check(initial)
  page.click('#stack')
  check(initial)
  page.select_option('#rate','.5')
  page.click('#loop')
  page.wait_for_function("playing && frame>edit.first+3")
  page.click('#run')
  page.wait_for_function("!playing && !v.seeking && frame===pending")
  print('Loop',page.evaluate('[frame,v.playbackRate,loop[0],loop[1]]'),flush=True)
  page.click('#loop')
  page.click('#pair')
  page.click('#flag')
  page.wait_for_function("!v.seeking && !playing && pending===frame")
  print('Next note',page.evaluate('[frame,active(frame)[2]]'),flush=True)
  page.set_viewport_size(dict(width=1280,height=720))
  for f in [500,660,815,1018,1105,1106,1318,1327,1500,1715,1901,2100,2350,2700,3100,3500,3900,4300,4700,5100,5377,5500,5624,5697,5771]:
   if f>=page.evaluate('edit.out'):continue
   page.evaluate(f'seek({f})');check(f)
   if f in (815,1500,2700,3900,5100):page.screenshot(path=str(Q/f'Edge_{f}.png'))
  last=page.evaluate('edit.out-1');page.evaluate("seek(last)");check(last)
  assert not errors,errors
  assert abs(page.evaluate('v.duration')-(last+1)/25)<.081
  browser.close()
 print('OK',flush=True)
finally:
 if profile.parent==tmp and profile.name.startswith('review_'):
  shutil.rmtree(profile,ignore_errors=True)
