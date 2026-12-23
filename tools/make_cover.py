#!/usr/bin/env python3
"""Renders content/covers/<post-address>.html to images/blog/<post-address>.jpg (1200x675).
Usage: python3 tools/make_cover.py <post-address> [...]   Each file is the inside of one 1200x675 stage; shared styles are below."""
import sys,io
from PIL import Image
from playwright.sync_api import sync_playwright
CSS='''*{box-sizing:border-box;margin:0}body{width:1200px;height:675px;overflow:hidden;font-family:Poppins,sans-serif;color:#0B1E33;position:relative;
--navy:#0B1E33;--navy2:#12283F;--gold:#F5B400;--paper:#F7F5F0;--steel:#5C6670;--red:#D8232A;--sand:#EFEBE1}
.abs{position:absolute}h1{font-weight:700;letter-spacing:-.03em;line-height:1.02}svg{display:block;overflow:visible}
.grid{background-image:linear-gradient(rgba(247,245,240,.09) 1px,transparent 1px),linear-gradient(90deg,rgba(247,245,240,.09) 1px,transparent 1px);background-size:44px 44px}'''
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for s in sys.argv[1:]:
        g=b.new_page(viewport={'width':1200,'height':675})
        g.set_content(f'<!DOCTYPE html><style>{CSS}</style>'+open(f'content/covers/{s}.html').read());g.wait_for_timeout(300)
        over=g.evaluate("[...document.querySelectorAll('[data-in]')].filter(e=>{const r=e.getBoundingClientRect();return r.left<30||r.top<30||r.right>1170||r.bottom>645||e.scrollWidth>e.clientWidth+2}).map(e=>e.textContent.trim().slice(0,30))")
        Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(f'images/blog/{s}.jpg',quality=88,optimize=False);print(s,'text outside the safe area:' if over else 'ok',over or '')
    b.close()
