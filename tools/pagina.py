#!/usr/bin/env python3
"""Gera mini-sites de 1º contato (substituem o PDF).

Prontos (PPM, sem nome do prédio, sem endereço, sem código):
  python3 tools/pagina.py pronto <slug> "<Nome do cliente>" V4180 V1431 V2288
  -> o/<slug>/index.html

Lançamento (dados de lanc.json + fotos do pacote p/<k>.jpg; sem valor total):
  python3 tools/pagina.py lanc L-QUINTA
  -> e/<slug do nome>/index.html
"""
import json, os, re, struct, sys, html, unicodedata, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WA = '5581979134232'
E = html.escape


def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def unpack(path):
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[-4:])[0]
    sizes = json.loads(b[-4 - n:-4])
    return b, sizes


def brl(v):
    return 'R$ ' + f'{v:,.0f}'.replace(',', '.')


CSS = """
:root{--mar:#0E3B36;--areia:#F3EEE4;--ouro:#B8894A;--tinta:#1E2523;--cinza:#5E6965}
*{box-sizing:border-box;margin:0;padding:0}html{scroll-behavior:smooth}
body{font-family:Manrope,system-ui,sans-serif;color:var(--tinta);background:var(--areia);line-height:1.55;font-size:17px}
img,video{display:block;max-width:100%}h1,h2,h3.t{font-family:Fraunces,Georgia,serif;font-weight:600;line-height:1.1}
.wrap{max-width:980px;margin:0 auto;padding:0 20px}
.hero{position:relative;min-height:78vh;display:flex;align-items:flex-end;color:#fff;background:#0b2e2a}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,30,27,0) 35%,rgba(7,30,27,.88) 100%)}
.hero .wrap{position:relative;z-index:1;padding-bottom:40px;width:100%}
.hero small{display:block;font-size:15px;opacity:.9;margin-bottom:10px}
.hero h1{font-size:clamp(36px,8vw,68px)}.hero p{font-size:clamp(18px,3.6vw,22px);max-width:34ch;margin-top:12px}
.top{background:var(--mar);color:#fff;padding:48px 0 36px}.top h1{font-size:clamp(32px,7vw,54px)}.top p{color:#cfe0dc;margin-top:10px;max-width:52ch}
.chave{background:var(--mar);color:#fff}.chave .wrap{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:rgba(255,255,255,.12)}
.chave div{background:var(--mar);padding:20px 12px}.chave b{display:block;font-family:Fraunces,serif;font-size:24px;font-weight:600}.chave span{font-size:15px;color:#cfe0dc}
section{padding:56px 0}h2{font-size:clamp(28px,6vw,42px);margin-bottom:14px;color:var(--mar)}
.lead{font-size:18px;color:var(--cinza);max-width:60ch;white-space:pre-line}
.gal{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:24px}
.gal img{width:100%;aspect-ratio:16/10;object-fit:cover;border-radius:4px;cursor:zoom-in}
.gal img:first-child{grid-column:span 2;grid-row:span 2;aspect-ratio:auto;height:100%}
.lista{list-style:none;margin-top:16px}.lista li{padding:9px 0;border-bottom:1px solid #ddd3c2}.lista li:last-child{border:0}
.op{background:#fff;border-radius:6px;padding:0 0 26px;margin-top:30px;overflow:hidden;box-shadow:0 1px 0 #e3dccd}
.op .cap{padding:22px 24px 0}.op .n{font-size:14px;color:var(--ouro);font-weight:700}
.op h3{font-family:Fraunces,Georgia,serif;font-size:clamp(24px,5vw,32px);color:var(--mar);margin:4px 0 6px;line-height:1.15}
.op .sp{color:var(--cinza)}.op .gal{padding:0 8px;margin-top:16px}
.vals{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:14px;padding:18px 24px 0}
.vals div{border-top:3px solid var(--ouro);padding-top:8px;font-size:14px;color:var(--cinza)}.vals b{display:block;color:var(--tinta);font-size:19px}
.vals .v b{font-family:Fraunces,serif;font-size:28px;color:var(--mar)}
.op .lead{padding:16px 24px 0;font-size:16px}
.pag{background:#fff;border-radius:6px;padding:30px;margin-top:24px}
.preco{font-family:Fraunces,serif;font-size:clamp(40px,10vw,64px);color:var(--mar);line-height:1}
.nota{font-size:13px;color:var(--cinza);margin-top:16px}
.cta{background:var(--mar);color:#fff;text-align:center}.cta h2{color:#fff}.cta p{color:#cfe0dc;max-width:46ch;margin:0 auto}
.btn{display:inline-block;margin-top:24px;background:#25D366;color:#073b1f;font-weight:700;text-decoration:none;padding:16px 28px;border-radius:40px;font-size:18px}
.btn:focus-visible,.flut:focus-visible{outline:3px solid #fff;outline-offset:3px}
.assin{margin-top:30px;font-size:14px;color:#a9c3bd}
.flut{position:fixed;right:16px;bottom:16px;z-index:5;background:#25D366;color:#073b1f;font-weight:700;text-decoration:none;padding:13px 18px;border-radius:40px;box-shadow:0 4px 14px rgba(0,0,0,.25);font-size:15px}
#lb{position:fixed;inset:0;background:rgba(5,20,18,.94);display:none;align-items:center;justify-content:center;z-index:9;padding:20px}#lb.on{display:flex}#lb img{max-height:90vh;border-radius:4px}
@media (max-width:720px){section{padding:44px 0}.gal{grid-template-columns:1fr 1fr}.gal img:first-child{grid-column:span 2;grid-row:auto;aspect-ratio:16/10}}
.dois{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:30px;text-align:left}.dois>div{background:rgba(255,255,255,.07);border-radius:6px;padding:24px}.dois h3{font-family:Fraunces,Georgia,serif;font-size:22px;margin-bottom:6px}.dois p{margin:0;color:#cfe0dc}.dois .btn{margin-top:18px;font-size:16px;padding:13px 20px}@media (max-width:720px){.dois{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""

HEAD = """<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><meta name="robots" content="noindex">
<meta property="og:title" content="{ogt}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{ogi}"><meta property="og:type" content="website">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600&family=Manrope:wght@400;500;700&display=swap" rel="stylesheet">
<style>{css}</style></head><body>"""

FOOT = """<section class="cta"><div class="wrap"><h2>{h}</h2><p>{p}</p>
<a class="btn" href="{wa}">Falar com o Fernando no WhatsApp</a>
<a class="ig" href="https://www.instagram.com/fernandocfarias.imoveis/" style="display:inline-block;margin:18px 0 6px;color:#F3EDE2;text-decoration:none;border:1px solid rgba(243,237,226,.45);border-radius:999px;padding:10px 20px;font-weight:600">Siga no Instagram: @fernandocfarias.imoveis</a>
<p class="assin">Fernando Farias · Consultor imobiliário · Hub Nogueira · CRECI-PE 17135-J</p></div></section>
<a class="flut" href="{wa}" aria-label="Falar no WhatsApp">WhatsApp</a>
<div id="lb" role="dialog" aria-label="Foto ampliada"><img alt=""></div>
<script>const lb=document.getElementById('lb'),li=lb.querySelector('img');document.addEventListener('click',e=>{if(e.target.matches('.gal img')){li.src=e.target.src;li.alt=e.target.alt;lb.classList.add('on')}else if(lb.contains(e.target))lb.classList.remove('on')});document.addEventListener('keydown',e=>{if(e.key==='Escape')lb.classList.remove('on')})</script>
</body></html>"""


def cta_lanc(nm):
    import urllib.parse as u
    w=lambda m:'https://wa.me/'+WA+'?text='+u.quote(m)
    return '<section class="cta"><div class="wrap"><h2>Para saber mais, vamos conversar</h2>\n<p>Te apresento o __NM__ em detalhes, com tabela, plantas e uma simulação no valor que cabe no seu planejamento.</p>\n<div class="dois">\n<div><h3>Está em Recife ou região?</h3><p>Venha para uma reunião presencial com a gente na Hub Nogueira, no Center II, em Boa Viagem.</p><a class="btn" href="https://wa.me/5581979134232?text=Oi%2C%20Fernando%21%20Vi%20a%20p%C3%A1gina%20do%20__NMQ__%20e%20quero%20agendar%20uma%20reuni%C3%A3o%20na%20Hub%20Nogueira.">Agendar reunião na Hub</a></div>\n<div><h3>Está em outra cidade?</h3><p>Marcamos uma videochamada rápida para você conhecer o produto sem sair de casa.</p><a class="btn" href="https://wa.me/5581979134232?text=Oi%2C%20Fernando%21%20Vi%20a%20p%C3%A1gina%20do%20__NMQ__%20e%20quero%20agendar%20uma%20videochamada.">Agendar videochamada</a></div>\n</div>\n<a class="ig" href="https://www.instagram.com/fernandocfarias.imoveis/" style="display:inline-block;margin:18px 0 6px;color:#F3EDE2;text-decoration:none;border:1px solid rgba(243,237,226,.45);border-radius:999px;padding:10px 20px;font-weight:600">Siga no Instagram: @fernandocfarias.imoveis</a>\n<p class="assin">Fernando Farias · Consultor imobiliário · Hub Nogueira · CRECI-PE 17135-J</p></div></section>'.replace('__NMQ__', u.quote(nm)).replace('__NM__', E(nm))


def ff(h,p,wa):
    return FOOT.replace('{h}',h).replace('{p}',p).replace('{wa}',wa)


def wa(msg):
    return f'https://wa.me/{WA}?text=' + urllib.parse.quote(msg)


def limpa_desc(t):
    t = t or ''
    t = t.split('Ficha do imóvel')[0]
    out = []
    for ln in t.splitlines():
        l = ln.strip()
        if re.search(r'consultar regulariza|agende|visita!|\b(rua|av\.|avenida|travessa|n[ºo°]\s*\d|cep)\b', l, re.I):
            continue
        out.append(l)
    t = re.sub(r'\n{3,}', '\n\n', '\n'.join(out)).strip()
    return t[:900]


def pronto(slug, cliente, codes):
    data = json.load(open(os.path.join(ROOT, 'prontos/data.json')))['l']
    by = {x['k']: x for x in data}
    outdir = os.path.join(ROOT, 'o', slug)
    os.makedirs(os.path.join(outdir, 'img'), exist_ok=True)
    packs = {}
    blocos = []
    bairros = []
    og = None
    for i, c in enumerate(codes, 1):
        c = c.upper().replace('S', 'V', 1) if c.upper().startswith('S') else c.upper()
        if not c.startswith('V'):
            c = 'V' + c
        x = by[c]
        if x['pb'] not in packs:
            packs[x['pb']] = unpack(os.path.join(ROOT, f"prontos/p/b{x['pb']}.jpg"))
        b, G = packs[x['pb']]
        off = sum(sum(g) for g in G[:x['pi']])
        fotos = []
        extra = os.path.join('/home/claude/fotos_extra', c)
        if os.path.isdir(extra):
            import shutil
            for j, f in enumerate(sorted(os.listdir(extra))):
                fn = f'img/{i}-{j + 1}.jpg'
                shutil.copy(os.path.join(extra, f), os.path.join(outdir, fn))
                fotos.append(fn)
        else:
          for j, sz in enumerate(G[x['pi']]):
            fn = f'img/{i}-{j + 1}.jpg'
            open(os.path.join(outdir, fn), 'wb').write(b[off:off + sz])
            off += sz
            fotos.append(fn)
        if og is None and fotos:
            og = fotos[0]
        local = x['b'] + (', ' + x['ci'] if x['ci'] != x['b'] else '')
        bairros.append(x['b'])
        tit = f"{x['t']} de {x['q']} quarto{'s' if x['q'] != 1 else ''} em {x['b']}" if x.get('q') else f"{x['t']} em {x['b']}"
        sp = [f"{x['ar']:g} m²".replace('.', ',')] if x.get('ar') else []
        if x.get('q'): sp.append(f"{x['q']} quarto{'s' if x['q'] != 1 else ''}")
        if x.get('su'): sp.append(f"{x['su']} suíte{'s' if x['su'] != 1 else ''}")
        if x.get('vg'): sp.append(f"{x['vg']} vaga{'s' if x['vg'] != 1 else ''}")
        vals = [f'<div class="v"><b>{brl(x["v"])}</b>valor</div>']
        if x.get('cd'): vals.append(f'<div><b>{brl(x["cd"])}</b>condomínio/mês</div>')
        if x.get('ip'): vals.append(f'<div><b>{brl(x["ip"])}</b>IPTU/mês</div>')
        if x.get('ano'): vals.append(f'<div><b>{x["ano"]}</b>ano</div>')
        gal = ''.join(f'<img src="{f}" alt="{E(tit)} – foto {k + 1}" loading="lazy">' for k, f in enumerate(fotos))
        blocos.append(f'''<article class="op"><div class="cap">{f'<p class="n">Opção {i} de {len(codes)}</p>' if len(codes) > 1 else ''}<h3>{E(tit)}</h3><p class="sp">{E(local)} · {E(" · ".join(sp))}</p></div>
<div class="gal">{gal}</div><div class="vals">{"".join(vals)}</div><p class="lead">{E(limpa_desc(x.get("d")))}</p></article>''')
    bset = ' e '.join(dict.fromkeys(bairros)) if len(set(bairros)) <= 2 else ', '.join(dict.fromkeys(bairros))
    nome1 = cliente.split()[0] if cliente else ''
    title = (f'Opções em {bset}' if len(codes) > 1 else f'Apartamento em {bset}') + ' | Fernando Farias'
    desc = (f'{len(codes)} imóveis selecionados' if len(codes)>1 else 'Imóvel selecionado') + f' para você em {bset}, com fotos e valores.'
    url = f'https://fernandocfarias-byte.github.io/o/{slug}/'
    h = HEAD.format(title=E(title), desc=E(desc), ogt=E(f'Opções em {bset}' + (f' para {nome1}' if nome1 else '')), ogi=url + (og or ''), css=CSS)
    top = f'''<header class="top"><div class="wrap"><small style="color:#cfe0dc">Imóveis prontos para morar</small><h1>{E(((nome1 + ", separei estas opções") if nome1 else "Opções selecionadas") if len(codes) > 1 else ((nome1 + ", aqui estão todos os detalhes do imóvel") if nome1 else "Detalhes do imóvel"))}</h1>
<p>{(f"{len(codes)} imóveis em {E(bset)} no perfil que você procura." if len(codes) > 1 else f"Fotos, valores e características do apartamento em {E(bset)}.")} Toque nas fotos para ampliar.</p></div></header><main class="wrap">'''
    if len(codes) > 1:
        msg = f'Oi, Fernando! Vi as opções em {bset}' + (f' (sou {nome1})' if nome1 else '') + ' e quero saber mais.'
        foot = ff(h='Gostou de alguma?', p='Me diz qual te interessou que eu passo os detalhes e já organizo a visita.', wa=E(wa(msg)))
    else:
        msg = f'Oi, Fernando! Vi o apartamento em {bset}' + (f' (sou {nome1})' if nome1 else '') + ' e quero combinar a visita.'
        foot = ff(h='Vamos conhecer pessoalmente?', p='Me chama que eu organizo a visita no melhor horário para você e tiro qualquer dúvida.', wa=E(wa(msg)))
    ops = [dict(n=f"Opção {i}", v=by[(c.upper().replace('S','V',1) if c.upper().startswith('S') else (c.upper() if c.upper().startswith('V') else 'V'+c.upper()))]['v']) for i, c in enumerate(codes, 1)]
    simcfg = json.dumps(dict(tipo='fin', opcoes=ops, taxa=11.19, eMin=20, nota='Estimativa de financiamento bancário com taxa de 11,19% a.a. + TR (referência Caixa SBPE 2026), sem seguros e tarifas. Imóvel usado: entrada mínima de 20%, que pode incluir o FGTS. A taxa final depende da análise de crédito.'), ensure_ascii=False)
    sim = f'<section class="op" id="simulador"><div class="cap"><h3>Simule o financiamento</h3><p class="sp">Escolha o imóvel, a entrada e o prazo.</p></div><div class="simx" style="padding:0 18px 20px" data-cfg=\'{simcfg}\'></div></section><script src="../../assets/sim.js"></script>'
    sim = ''  # padrão 10/12 (Fernando): sem simulação de financiamento nas páginas de opções
    open(os.path.join(outdir, 'index.html'), 'w').write(h + top + ''.join(blocos) + sim + '</main><div style="height:40px"></div>' + foot)
    return url


def lanc(k):
    L = json.load(open(os.path.join(ROOT, 'lanc.json')))
    x = [i for i in L if i['k'] == k][0]
    slug = slugify(x['nm'])
    outdir = os.path.join(ROOT, 'e', slug)
    if os.path.exists(os.path.join(outdir, 'index.html')) and '--force' not in sys.argv:
        return f'https://fernandocfarias-byte.github.io/e/{slug}/ (já existe)'
    os.makedirs(os.path.join(outdir, 'img'), exist_ok=True)
    fotos = []
    pk = os.path.join(ROOT, (x.get('pk') or '').split('?')[0].replace('../', ''))
    if x.get('pk') and os.path.exists(pk):
        b, sizes = unpack(pk)
        o = 0
        for j, sz in enumerate(sizes):
            fn = f'img/{j:02d}.jpg'
            open(os.path.join(outdir, fn), 'wb').write(b[o:o + sz]); o += sz
            fotos.append(fn)
    elif x.get('cv'):
        import shutil
        shutil.copy(os.path.join(ROOT, x['cv'].split('?')[0].replace('../', '')), os.path.join(outdir, 'img/00.jpg'))
        fotos = ['img/00.jpg']
    local = x.get('loc', '')
    st = x.get('st', '')
    title = f"{x['nm']} · {x.get('lc') or local} | Fernando Farias"
    desc = (x.get('d') or '').split('\n')[0][:200]
    url = f'https://fernandocfarias-byte.github.io/e/{slug}/'
    h = HEAD.format(title=E(title), desc=E(desc), ogt=E(f"{x['nm']} · {x.get('lc') or local}"), ogi=url + (fotos[0] if fotos else ''), css=CSS)
    hero = f'''<header class="hero">{f'<img src="{fotos[0]}" alt="{E(x["nm"])}">' if fotos else ''}<div class="wrap"><small>{E(local)} · {E(st)}{(' · ' + E(x['co'])) if x.get('co') else ''}</small><h1>{E(x['nm'])}</h1><p>{E(desc)}</p></div></header>'''
    chave = ''.join(f'<div><b>{E(f)}</b></div>' for f in (x.get('f') or [])[:4])
    chave = f'<div class="chave"><div class="wrap">{chave}</div></div>' if chave else ''
    # descrição sem valor total
    d = x.get('d') or ''
    d = re.sub(r'[^.\n]*(a partir de R\$|R\$\s*[\d.,]+\s*(mil|mi)\b)[^.\n]*\.?', '', d)
    d = re.sub(r'\n{3,}', '\n\n', d).strip()
    sec1 = f'<section><div class="wrap"><h2>O empreendimento</h2><p class="lead">{E(d)}</p></div></section>' if d else ''
    gal = ''.join(f'<img src="{f}" alt="{E(x["nm"])} – imagem {j + 1}" loading="lazy">' for j, f in enumerate(fotos[1:]))
    sec2 = f'<section style="padding-top:0"><div class="wrap"><h2>Imagens</h2><div class="gal">{gal}</div></div></section>' if gal else ''
    cond = [c for c in (x.get('c') or []) if 'R$' not in c[1] and not re.search(r'valor', c[0], re.I)]
    # padrão (04/12): destaque = "parcelas a partir de" (se houver em x['parc']); depois condições; valor total só em letra miúda
    li = ''.join(f'<li><b>{E(a)}:</b> {E(b)}</li>' for a, b in cond)
    parc = x.get('parc')
    topo = f'<p style="color:var(--cinza);font-weight:500">Parcelas a partir de</p><div class="preco">{E(parc)} <small style="font-family:Manrope;font-size:18px;color:var(--cinza)">/mês</small></div>' if parc else ''
    total = (x.get('pt') or '').strip()
    if x.get('preco_dest') and total:
        topo = f'<p style="color:var(--cinza);font-weight:500">Unidades a partir de</p><div class="preco">{E(re.sub(r"^a partir de ", "", total, flags=re.I))}</div>' + topo
        total = ''
    miuda = (('Unidades ' + total + '. ') if total else '') + 'Valores e disponibilidade sujeitos a alteração pela construtora. Imagens ilustrativas.'
    sec3 = ''
    if topo or li:
        sec3 = f'<section style="background:#fff"><div class="wrap"><h2>Como pagar</h2><div class="pag" style="box-shadow:none;padding:0">{topo}{("<h3 style=\"font-family:Manrope,sans-serif;font-size:16px;margin-top:24px;color:var(--mar)\">Condições de pagamento</h3><ul class=\"lista\">" + li + "</ul>") if li else ""}<p class="nota">{E(miuda)}</p></div></div></section>'
    msg = f"Oi, Fernando! Vi a página do {x['nm']} e quero saber mais."
    foot = cta_lanc(x['nm']) + ff(h='', p='', wa=E(wa(msg))).split('</section>',1)[1]
    # padrão 06/12: todo empreendimento com simulador (x['sim'] = config do assets/sim.js) ou, sem tabela, bloco "Pedir minha simulação"
    if x.get('sim'):
        blk = '<h3 style="font-family:Fraunces,Georgia,serif;font-size:26px;margin:34px 0 14px;color:var(--mar)">Simule seu plano</h3><div class="simx" data-cfg=\'' + json.dumps(x['sim'], ensure_ascii=False) + '\'></div>'
        foot = foot.replace('</body>', '<script src="../../assets/sim.js"></script>\n</body>', 1)
    else:
        blk = '<div class="simx-fb" style="margin-top:28px;background:var(--areia);border-radius:6px;padding:20px"><b style="color:var(--mar)">Simulação personalizada</b><p style="color:var(--cinza);margin:6px 0 12px">Me diga quanto quer dar de entrada que eu monto o seu plano com a tabela atualizada da construtora.</p><a class="btn" style="margin-top:0" href="https://wa.me/5581979134232?text=Oi%2C%20Fernando%21%20Quero%20uma%20simula%C3%A7%C3%A3o%20de%20pagamento.">Pedir minha simulação</a></div>'
    if sec3.endswith('</div></div></section>'):
        sec3 = sec3[:-len('</div></div></section>')] + blk + '</div></div></section>'
    open(os.path.join(outdir, 'index.html'), 'w').write(h + hero + chave + sec1 + sec2 + sec3 + foot)
    return url


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'pronto':
        print(pronto(a[1], a[2], [c for c in a[3:] if not c.startswith('--')]))
    elif a[0] == 'lanc':
        for k in [c for c in a[1:] if not c.startswith('--')]:
            print(lanc(k))
