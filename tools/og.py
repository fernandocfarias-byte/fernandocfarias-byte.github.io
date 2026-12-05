#!/usr/bin/env python3
"""Imagem de prévia do link (og.jpg 1200x630) segura para o WhatsApp.
O WhatsApp às vezes mostra a prévia como miniatura QUADRADA cortada no centro;
por isso todo o texto fica dentro do quadrado central (~560 px) e centralizado.
python3 tools/og.py <pasta da página> "<linha pequena>" "<Título>" "<linha de baixo>" [foto.jpg]
Sem foto, usa <pasta>/img/00.jpg ou img/1-1.jpg; com fundo escurecido."""
import sys, os, base64
from playwright.sync_api import sync_playwright

d, kicker, title, sub = sys.argv[1:5]
foto = sys.argv[5] if len(sys.argv) > 5 else None
if not foto:
    for c in ('img/00.jpg', 'img/1-1.jpg'):
        if os.path.exists(os.path.join(d, c)):
            foto = os.path.join(d, c); break
bg = '#0E3B36'
if foto:
    b64 = base64.b64encode(open(foto, 'rb').read()).decode()
    bg = f'linear-gradient(rgba(8,40,36,.55),rgba(8,40,36,.72)),url(data:image/jpeg;base64,{b64}) center/cover'
fs = 96 if len(title) <= 10 else 78 if len(title) <= 14 else 62
html = f'''<html><body style="margin:0;width:1200px;height:630px;background:{bg};display:flex;align-items:center;justify-content:center;overflow:hidden">
<div style="width:560px;text-align:center;color:#fff;font-family:Arial,sans-serif">
<div style="font-size:24px;color:#E7C98E;letter-spacing:.5px">{kicker}</div>
<div style="font-family:Georgia,serif;font-weight:bold;font-size:{fs}px;line-height:1.05;margin:14px 0 16px">{title}</div>
<div style="font-size:26px;line-height:1.3;color:#F2F2F2">{sub}</div>
<div style="font-size:19px;color:#E7C98E;margin-top:26px">Fernando Farias · Hub Nogueira</div>
</div></body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1200, 'height': 630})
    pg.set_content(html); pg.wait_for_timeout(300)
    out = os.path.join(d, 'og.jpg')
    pg.screenshot(path=out, type='jpeg', quality=85)
    b.close()
print(out)
