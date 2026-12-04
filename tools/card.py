#!/usr/bin/env python3
"""Card de compartilhamento (imagem que vai junto com o link no WhatsApp).
python3 tools/card.py <pasta da página> "<linha pequena>" "<Título>" "<destaque>" "<rodapé>"
Gera <pasta>/card.jpg (1080x1350) e og.jpg (1200x630)."""
import sys, os, base64
from playwright.sync_api import sync_playwright
d, kicker, title, big, foot = sys.argv[1:6]
hero = os.path.join(d, 'img', '00.jpg')
if not os.path.exists(hero):
    hero = os.path.join(d, 'img', '1-1.jpg')
b64 = base64.b64encode(open(hero, 'rb').read()).decode()
def page(w, h, ph):
    return f'''<html><body style="position:relative;margin:0;width:{w}px;height:{h}px;font-family:Georgia,serif;background:#0E3B36;overflow:hidden">
<div style="height:{ph}px;background:url(data:image/jpeg;base64,{b64}) center/cover"></div>
<div style="padding:{int(h*0.035)}px {int(w*0.06)}px;color:#fff">
<div style="font-family:Arial,sans-serif;font-size:{int(w*0.026)}px;letter-spacing:1px;color:#D9B57A">{kicker}</div>
<div style="font-size:{int(w*0.072)}px;font-weight:bold;line-height:1.05;margin-top:{int(h*0.012)}px">{title}</div>
<div style="font-family:Arial,sans-serif;font-size:{int(w*0.04)}px;margin-top:{int(h*0.018)}px;color:#fff">{big}</div>
<div style="font-family:Arial,sans-serif;font-size:{int(w*0.024)}px;margin-top:{int(h*0.02)}px;color:#BFD6D1">{foot}</div>
</div><div style="position:absolute;left:{int(w*0.06)}px;right:{int(w*0.06)}px;bottom:{int(h*0.03)}px;display:flex;justify-content:space-between;font-family:Arial,sans-serif;font-size:{int(w*0.022)}px;color:#D9B57A;border-top:1px solid rgba(255,255,255,.18);padding-top:{int(h*0.015)}px"><span>👉 Toque no link para ver fotos, vídeo e condições</span><span style="color:#BFD6D1">Fernando Farias · Hub Nogueira</span></div></body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, ph, fn in [(1080, 1350, 900, 'card.jpg'), (1200, 630, 330, 'og.jpg')]:
        pg = b.new_page(viewport={'width': w, 'height': h})
        pg.set_content(page(w, h, ph)); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(d, fn), type='jpeg', quality=82)
    b.close()
print(os.path.join(d, 'card.jpg'))
