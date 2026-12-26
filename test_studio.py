"""End-to-end smoke test with the sample as local file inputs. Never visit the giving site."""
import base64,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
import numpy as np
import cv2
url = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:18802/'
with TemporaryDirectory() as tmp, sync_playwright() as p:
    browser=p.chromium.launch(channel="msedge",args=['--disable-gpu'])
    t=browser.new_page(viewport=dict(width=1366,height=768))
    errors=[];requests=[]
    t.set_default_timeout(6000)
    t.on('pageerror',lambda e:errors.append(str(e)))
    t.on('request',lambda req:requests.append(req.url))
    t.goto(url)
    t.wait_for_selector('#strip button')
    assert t.evaluate("state.manual!==null && state.selected.number===2")
    for width,height in [(320,640),(390,844),(1366,768),(1920,1080)]:
        t.set_viewport_size(dict(width=width,height=height))
        assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
        t.click('#make')
        assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
        t.click('#back')
    pics=t.evaluate("[state.first,...state.recent].map(item=>item.canvas.toDataURL().split(',')[1])")
    files=[dict(name=f'p{i}.png',mimeType='image/png',buffer=base64.b64decode(v)) for i,v in enumerate(pics)]
    requests.clear()
    t.set_input_files('#recent',files[1:]*4+files[1:2])
    assert 'up to 12' in t.inner_text('#notice')
    t.set_input_files('#first',dict(name='x.png',mimeType='image/png',buffer=b'corrupt'))
    t.get_by_text('Could not read').wait_for()
    assert t.evaluate('state.sample')
    t.set_input_files('#first',files[0])
    t.get_by_text('Your photos',exact=True).wait_for()
    assert t.is_disabled('#make') and t.locator('#strip button').count()==0
    t.set_input_files('#recent',[files[3],files[1],files[2]])
    t.wait_for_selector('#strip button')
    assert t.evaluate('state.selected.number===3 && state.manual===null')
    t.click('#strip button:nth-child(2)')
    assert t.evaluate('state.selected.number===2')
    t.click('#strip button:first-child')
    t.click('#viewMode');assert t.is_hidden('#slider')
    t.click('#viewMode');t.focus('#slider');t.keyboard.press('ArrowLeft')
    assert t.input_value('#slider')=='499'
    t.click('#align')
    for x,y in [(.402,.295),(.598,.293),(.397,.249),(.620,.244)]:
        rect=t.locator('#guide').bounding_box()
        t.mouse.click(rect['x']+x*rect['width'],rect['y']+y*rect['height'])
    t.click('#apply')
    assert t.evaluate('state.manual!==null')
    t.click('#make')
    t.fill('#name','Maple')
    t.fill('#then','2025-03-11');t.fill('#now','2024-03-11')
    assert t.is_disabled('#save')
    t.fill('#now','2026-03-11')
    assert not t.is_checked('#qr')
    t.check('#qr')
    with t.expect_download(timeout=20000) as event:t.click('#save')
    path=Path(tmp)/'result.png'
    event.value.save_as(path)
    frame=cv2.imdecode(np.frombuffer(path.read_bytes(),dtype=np.uint8),1)
    assert frame.shape==(2400,2000,3)
    link=cv2.QRCodeDetector().detectAndDecode(frame[1960:2380,:470])[0]
    assert link==t.evaluate("window.GivingLink.target")=='https://www.petfinder.my/sponsorship.htm'
    assert not errors,errors
    assert not [r for r in requests if not r.startswith('blob:')],requests
    print('PASS',url,'4 widths, invalid files, replacement, ranking, override, align, dates, download, QR, no requests')
    browser.close()


