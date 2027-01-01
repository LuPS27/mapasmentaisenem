#!/usr/bin/env python3
"""Gera a home, /blog/ e as paginas /materias/<area>/ a partir de tools/guias.json.
Uso: python3 tools/gerar-paginas.py   (na raiz do repositorio)"""
import json,re,os,html
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=lambda *a:os.path.join(R,*a)
VOLTAR='<script data-auto>(function(){var a=document.querySelector("a.voltar");if(!a)return;a.addEventListener("click",function(e){var r=document.referrer;if(r&&r.indexOf(location.origin)===0&&history.length>1){e.preventDefault();history.back()}})})()</script>'
G=json.load(open(P('tools','guias.json'),encoding='utf-8'))
SITE='https://mmenem.exponha.com'
def _descobrir():
    """Inclui no catalogo todo guia que existe em public/blog/<slug>/ e ainda nao esta no json."""
    tem={g['href'] for g in G}; novos=[]
    for d in sorted(os.listdir(P('public','blog'))):
        f=P('public','blog',d,'index.html')
        if not os.path.isfile(f): continue
        href='/blog/%s/'%d
        if href in tem: continue
        t=open(f,encoding='utf-8').read()
        ey=re.search(r'<p class="eyebrow">([^<]*)</p>',t); h1=re.search(r'<h1>(.*?)</h1>',t,re.S); de=re.search(r'<meta name="description" content="([^"]*)"',t)
        if not (ey and h1): print('AVISO: guia sem eyebrow/h1, ignorado:',href); continue
        partes=[x.strip() for x in ey.group(1).split('•')][:2]
        desc=html.unescape(de.group(1)) if de else ''
        if len(desc)>150: desc=desc[:150].rsplit(' ',1)[0].rstrip(',;:')+'…'
        novos.append(dict(eyebrow=' • '.join(partes),title=re.sub(r'<[^>]+>','',h1.group(1)).strip(),desc=html.escape(desc,quote=False),href=href))
        print('Novo guia no catalogo:',href)
    if novos:
        G.extend(novos); json.dump(G,open(P('tools','guias.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
_descobrir()
def _data(href):
    f=P('public',href.strip('/'),'index.html')
    m=re.search(r'article:published_time" content="([^"]*)"',open(f,encoding='utf-8').read()) if os.path.isfile(f) else None
    return m.group(1) if m else ''
AREAS=[
 dict(slug='matematica',nome='Matemática',emoji='📐',cor='var(--blue)',txt='Funções, porcentagem, geometria, probabilidade e estatística com raciocínio visual.',keys=['MATEMÁTICA','GEOMETRIA','ESTATÍSTICA','ÁLGEBRA']),
 dict(slug='linguagens',nome='Linguagens',emoji='📖',cor='var(--pink)',txt='Interpretação, gêneros textuais, semântica, figuras de linguagem e variação linguística.',keys=['LINGUAGENS','LITERATURA','ARTES','PORTUGUÊS','GRAMÁTICA','INTERPRETAÇÃO','INGLÊS','ESPANHOL']),
 dict(slug='natureza',nome='Ciências da Natureza',emoji='🧪',cor='var(--green)',txt='Biologia, Química e Física conectadas a fenômenos do dia a dia.',keys=['BIOLOGIA','QUÍMICA','FÍSICA','NATUREZA','CIÊNCIAS DA NATUREZA']),
 dict(slug='humanas',nome='Ciências Humanas',emoji='🌎',cor='var(--yellow)',txt='História, Geografia, Sociologia e Filosofia: processos, conceitos e contextos.',keys=['GEOGRAFIA','HISTÓRIA','SOCIOLOGIA','FILOSOFIA','HUMANAS','CIÊNCIAS HUMANAS','ATUALIDADES']),
 dict(slug='redacao',nome='Redação',emoji='✍️',cor='var(--lav)',txt='Competências, repertório, tese, proposta de intervenção e erros comuns.',keys=['REDAÇÃO']),
 dict(slug='estrategia',nome='Estratégia e Planejamento',emoji='🎯',cor='var(--orange)',txt='Cronograma, simulados, caderno de erros, tempo de prova e dicas do ENEM 2026.',keys=['SISU','ESTRATÉGIA','ESTRATÉGIA DE PROVA','PLANEJAMENTO','ENEM 2026','DÚVIDAS FREQUENTES','REVISÃO ATIVA']),
]
def area_de(g):
    k=g['eyebrow'].split('•')[0].strip()
    for a in AREAS:
        if k in a['keys']: return a
    print('AVISO: sem area para',g['eyebrow'],'- indo para Estratégia e Planejamento');return AREAS[-1]
for g in G: g['area']=area_de(g)
por={a['slug']:[g for g in G if g['area'] is a] for a in AREAS}
e=html.escape
def card(g):
    return ('<article class="card" style="--accent:%s"><div class="eyebrow">%s</div><h3>%s</h3><p>%s</p><a href="%s">Ler guia completo</a></article>'
            %(g['area']['cor'],g['eyebrow'],g['title'],g['desc'],g['href']))
def head(title,desc,url,extra='',img=None):
    img=img or SITE+'/assets/hero.svg'
    return ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s"><link rel="stylesheet" href="/styles.css?v=12"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#ffd934"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Mapas Mentais ENEM"><meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta name="twitter:card" content="summary_large_image">%s</head>'
            %(e(title),e(desc),url,e(title),e(desc),url,img,extra))
HEADER='<header class="top"><a class="brand" href="/"><span class="logo">MM</span> MAPAS MENTAIS ENEM</a><nav class="nav"><a href="/#materias">MATÉRIAS</a><a href="/#como">COMO FUNCIONA</a><a href="/blog/">GUIAS</a><a class="nav-app" href="/app/">APP</a></nav></header>'
def footer():
    links=' • '.join('<a href="/materias/%s/">%s</a>'%(a['slug'],a['nome']) for a in AREAS)
    return '<footer><div class="wrap"><strong>Mapas Mentais ENEM</strong> • Conteúdo educativo para estudantes<br>%s • <a href="/blog/">Todos os guias</a> • <a href="/mapas-mentais-enem/">Coleção completa</a> • <a href="/app/">App de revisão</a> • <a href="/privacidade/">Privacidade</a></div></footer><script data-auto src="/cookies.js?v=1" defer></script>'%links
def page(h,body):
    return h+'<body><div class="wrap">'+HEADER+'<main>'+body+'</main></div>'+footer()+'</body></html>'
SEARCH='<form class="search" role="search" action="/blog/" method="get"><label class="sr" for="q">Buscar guia</label><input id="q" name="q" type="search" placeholder="Buscar guia: ex. redação, funções, genética…" autocomplete="off" enterkeyhint="search"><button class="btn" type="submit">Buscar</button></form>'
JS='<script>(function(){var i=document.getElementById("q");if(!i||!document.querySelector(".sec"))return;var cs=[].slice.call(document.querySelectorAll(".sec .card")),ss=[].slice.call(document.querySelectorAll(".sec")),m=document.getElementById("nada");function n(t){return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")}cs.forEach(function(c){c._t=n(c.textContent)});function f(){var q=n(i.value.trim()),k=0;cs.forEach(function(c){var h=q&&c._t.indexOf(q)<0;c.hidden=!!h;if(!h)k++});ss.forEach(function(s){s.hidden=!s.querySelector(".card:not([hidden])")});m.hidden=k>0;m.textContent=q?"Nenhum guia encontrado para \u201c"+i.value.trim()+"\u201d.":""}var u=new URLSearchParams(location.search).get("q");if(u)i.value=u;i.addEventListener("input",f);f()})()</script>'
def chips(ativo=None):
    s=''.join('<a class="chip%s" href="/materias/%s/" style="--accent:%s"><span>%s</span>%s<b>%d</b></a>'%(' on' if a['slug']==ativo else '',a['slug'],a['cor'],a['emoji'],a['nome'],len(por[a['slug']])) for a in AREAS)
    return '<nav class="chips" aria-label="Matérias">'+s+'</nav>'
# ---- SVG do mapa mental (hero)
def node(x,y,w,txt,cor):
    return ('<g class="n"><rect x="%d" y="%d" width="%d" height="58" rx="16" fill="#111"/><rect x="%d" y="%d" width="%d" height="58" rx="16" fill="%s" stroke="#111" stroke-width="3"/><text x="%d" y="%d" text-anchor="middle" font-size="21" font-weight="800" fill="#111">%s</text></g>'
            %(x+5,y+6,w,x,y,w,cor,x+w//2,y+37,txt))
N=[(30,40,170,'Matemática','#2e8fea',(115,69)),(400,30,170,'Linguagens','#ff7096',(485,59)),(0,232,190,'Natureza','#6dd285',(95,261)),(410,240,170,'Humanas','#ffd934',(495,269)),(50,430,170,'Redação','#cfc4ff',(135,459)),(375,425,190,'Estratégia','#ff9f43',(470,454))]
paths=''.join('<path d="M300 260 L%d %d" stroke="#111" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="1 9"/>'%(n[5][0],n[5][1]) for n in N)
SVG=('<svg class="mapa" viewBox="0 0 600 520" role="img" aria-label="Mapa mental do ENEM ligando Matemática, Linguagens, Natureza, Humanas, Redação e Estratégia">'
 +paths+'<circle cx="305" cy="266" r="74" fill="#111"/><circle cx="300" cy="260" r="74" fill="#ffd934" stroke="#111" stroke-width="3"/><text x="300" y="272" text-anchor="middle" font-size="38" font-weight="900" fill="#111">ENEM</text>'
 +''.join(node(*n[:5]) for n in N)+'</svg>')
# ---- HOME
DEST=None
_ord=sorted(range(len(G)),key=lambda i:(_data(G[i]['href']),i),reverse=True)
dest=[G[i] for i in _ord[:6]]
areas_html=''.join('<a class="area" href="/materias/%s/" style="--accent:%s"><img class="cap" src="/assets/capas/%s.svg" alt="" width="1200" height="630" loading="lazy" decoding="async"><h3>%s</h3><p>%s</p><span class="go"><b>%d guias</b> <i>→</i></span></a>'%(a['slug'],a['cor'],a['slug'],a['nome'],a['txt'],len(por[a['slug']])) for a in AREAS)
home=('<section class="hero"><div><span class="pill">%d GUIAS • 6 ÁREAS • GRÁTIS</span><h1>Estude o ENEM <span class="underline">conectando</span> ideias.</h1><p class="lead">Mapas mentais e guias objetivos para entender os conceitos, ligar um assunto ao outro e revisar sem decorar listas.</p><div class="ctas"><a class="btn" href="#materias">Escolher matéria</a><a class="btn alt" href="/blog/">Ver todos os guias</a></div></div><div class="art">%s</div></section>'
 '<section id="materias" class="section"><h2>Escolha sua matéria</h2><p class="sub">Cada área reúne os guias organizados por tema.</p>'+SEARCH+'<div class="areas">%s</div></section>'
 '<section id="como" class="section"><h2>Como funciona</h2><ol class="steps"><li><b>1</b><h3>Escolha o tema</h3><p>Comece pela matéria em que você sente mais dificuldade.</p></li><li><b>2</b><h3>Monte o mapa</h3><p>Ligue conceitos, causas e exemplos em vez de copiar resumos.</p></li><li><b>3</b><h3>Revise ativamente</h3><p>Explique sem olhar, corrija e registre seus erros.</p></li></ol></section>'
 '<section class="section"><div class="promo"><div><p class="eyebrow">NOVO • APP</p><h2>Revisão ENEM: flashcards no seu celular</h2><p>324 cartões criados a partir dos guias, com revisão espaçada: o app mostra de novo o que você errou, na hora certa. Funciona offline e dá para instalar na tela inicial.</p><a class="btn" href="/app/">Abrir o app grátis</a> <a class="btn alt" href="/mapas-mentais-enem/">Ver a coleção completa</a></div><div class="promo-i"><img src="/assets/capas/estrategia.svg" alt="" width="1200" height="630" loading="lazy"></div></div></section>'
 '<section class="section"><div class="rowh"><h2>Guias para começar</h2><a class="more" href="/blog/">Ver todos os %d →</a></div><div class="grid">%s</div></section>'
 '<section class="section"><div class="band"><h2>Pronto para estudar com mais clareza?</h2><p>Escolha uma área e abra o primeiro guia agora.</p><a class="btn" href="#materias">Ver matérias</a></div></section>'
 )%(len(G),SVG,areas_html,len(G),''.join(card(g) for g in dest))
raw=open(P('public','index.html'),encoding='utf-8').read()
hd=raw[:raw.index('<body>')].replace('styles.css?v=3','styles.css?v=12').replace('styles.css?v=2','styles.css?v=4')
hd=re.sub(r'<title>.*?</title>','<title>Mapas Mentais ENEM | Guias e mapas mentais por matéria</title>',hd)
open(P('public','index.html'),'w',encoding='utf-8').write(page(hd,home))
# ---- /blog/
raw=open(P('public','blog','index.html'),encoding='utf-8').read()
hd=raw[:raw.index('<body>')].replace('styles.css?v=3','styles.css?v=12').replace('styles.css?v=2','styles.css?v=4')
secs=''.join('<section id="%s" class="section sec"><h2><span>%s</span> %s <small>%d guias</small></h2><div class="grid">%s</div></section>'%(a['slug'],a['emoji'],a['nome'],len(por[a['slug']]),''.join(card(g) for g in sorted(por[a['slug']],key=lambda g:(g['eyebrow'],g['title'])))) for a in AREAS)
blog='<div class="pagehead"><div class="eyebrow">BIBLIOTECA</div><h1>Todos os guias do ENEM</h1><p class="lead">%d guias organizados por área. Escolha uma matéria ou busque pelo assunto.</p>%s%s</div><p id="nada" class="nada" hidden></p>%s'%(len(G),SEARCH,chips(),secs)
open(P('public','blog','index.html'),'w',encoding='utf-8').write(page(hd,blog).replace('</body>',JS+'</body>'))
# ---- /materias/<area>/
urls=[]
for a in AREAS:
    url='%s/materias/%s/'%(SITE,a['slug']);urls.append(url)
    desc='%d guias de %s para o ENEM: %s'%(len(por[a['slug']]),a['nome'],a['txt'])
    # agrupa por assunto
    subs={}
    for g in sorted(por[a['slug']],key=lambda g:(g['eyebrow'],g['title'])):
        subs.setdefault(g['eyebrow'].split('•')[0].strip(),[]).append(g)
    if len(subs)>1:
        body=''.join('<h2 class="subh">%s <small>%d</small></h2><div class="grid">%s</div>'%(k.capitalize() if k.isupper() else k,len(v),''.join(card(g) for g in v)) for k,v in subs.items())
    else:
        body='<div class="grid">%s</div>'%''.join(card(g) for g in por[a['slug']])
    pg='<div class="pagehead" style="--accent:%s"><a class="voltar" data-auto href="/blog/" aria-label="Voltar para a página anterior">&larr; Voltar</a><nav class="crumb" aria-label="Trilha de navegação"><a href="/">Início</a> / <a href="/blog/">Guias</a> / %s</nav><div class="ph"><div class="ph-t"><h1><span class="ico">%s</span> %s no ENEM</h1><p class="lead">%s</p></div><img class="ph-i" src="/assets/capas/%s.svg" alt="" width="1200" height="630" decoding="async" fetchpriority="high"></div>%s</div><section class="section">%s</section>'%(a['cor'],a['nome'],a['emoji'],a['nome'],a['txt'],a['slug'],chips(a['slug']),body)
    os.makedirs(P('public','materias',a['slug']),exist_ok=True)
    open(P('public','materias',a['slug'],'index.html'),'w',encoding='utf-8').write(page(head('%s no ENEM: guias e mapas mentais'%a['nome'],desc,url,img='%s/assets/capas/%s.png'%(SITE,a['slug'])),pg).replace('</body>',VOLTAR+'</body>'))
# ---- sitemaps
for f in (P('public','sitemap.xml'),P('sitemap.xml')):
    s=open(f,encoding='utf-8').read()
    for u in urls+[SITE+'/app/',SITE+'/mapas-mentais-enem/',SITE+'/privacidade/']+[SITE+g['href'] for g in G]:
        if u not in s: s=s.replace('</urlset>','<url><loc>%s</loc></url>\n</urlset>'%u)
    open(f,'w',encoding='utf-8').write(s)
print('ok',len(G),'guias',{a['slug']:len(por[a['slug']]) for a in AREAS})

OUVIR='<div id="ouvir" data-auto class="ouvir"><div class="ouvir-in"><button type="button" class="ouvir-btn btn" aria-pressed="false">\u25B6 Ouvir este guia</button><label class="sr" for="ouvir-v">Velocidade da leitura</label><select id="ouvir-v"><option value="0.85">0,85x</option><option value="1" selected>1x</option><option value="1.25">1,25x</option><option value="1.5">1,5x</option></select><span class="ouvir-st" role="status" aria-live="polite"></span></div></div>'
OUVIR_JS='<script data-auto src="/ouvir.js?v=1" defer></script>'
# ---- artigos: cabecalho/rodape novos, trilha e guias relacionados
ordem={a['slug']:sorted(por[a['slug']],key=lambda g:(g['eyebrow'],g['title'])) for a in AREAS}
n=0
for a in AREAS:
    lst=ordem[a['slug']]
    for i,g in enumerate(lst):
        f=P('public',g['href'].strip('/'),'index.html')
        if not os.path.exists(f): continue
        t=open(f,encoding='utf-8').read();o=t
        t=re.sub(r'<header class="top">.*?</header>',HEADER,t,count=1,flags=re.S)
        t=re.sub(r'<footer>.*?</footer>(<script data-auto src="/cookies\.js[^>]*></script>)?',footer(),t,count=1,flags=re.S)
        if '/cookies.js' not in t: t=t.replace('</body>','<script data-auto src="/cookies.js?v=1" defer></script></body>',1)
        t=re.sub(r'<nav class="crumb" data-auto[^>]*>.*?</nav>','',t,flags=re.S)
        t=re.sub(r'<aside class="rel" data-auto>.*?</aside>','',t,flags=re.S)
        t=re.sub(r'<a class="voltar" data-auto[^>]*>.*?</a>','',t,flags=re.S)
        t=re.sub(r'<script data-auto>.*?</script>','',t,flags=re.S)
        t=re.sub(r'<div id="ouvir" data-auto.*?</div>\s*</div>','',t,flags=re.S)
        t=re.sub(r'<script data-auto src="/ouvir.js[^>]*></script>','',t)
        crumb='<nav class="crumb" data-auto aria-label="Trilha de navegação"><a href="/">Início</a> / <a href="/materias/%s/">%s</a></nav>'%(a['slug'],a['nome'])
        voltar='<a class="voltar" data-auto href="/materias/%s/" aria-label="Voltar para a página anterior">&larr; Voltar</a>'%a['slug']
        t=t.replace('<main class="article">','<main class="article">'+voltar+crumb,1)
        t=t.replace('</body>',VOLTAR+OUVIR_JS+'</body>',1)
        t=re.sub(r'(<p class="meta">.*?</p>)',lambda m:m.group(1)+OUVIR,t,count=1,flags=re.S)
        rel=[lst[(i+k)%len(lst)] for k in (1,2,3) if len(lst)>k]
        if rel:
            box='<aside class="rel" data-auto><h2>Continue estudando em %s</h2><div class="grid">%s</div><p><a href="/materias/%s/">Ver todos os guias de %s →</a></p></aside>'%(a['nome'],''.join(card(r) for r in rel),a['slug'],a['nome'])
            t=t.replace('</main>',box+'</main>',1)
        if t!=o: open(f,'w',encoding='utf-8').write(t);n+=1
print('artigos atualizados',n)

# ---- cartoes do app de revisao (perguntas frequentes de cada guia)
def _cartoes():
    out=[]
    for g in G:
        f=P('public',g['href'].strip('/'),'index.html')
        if not os.path.isfile(f): continue
        t=open(f,encoding='utf-8').read()
        m=re.search(r'<h2>Perguntas frequentes</h2>(.*?)(?=<h2>|</main>)',t,re.S)
        if not m: continue
        slug=g['href'].strip('/').split('/')[-1]
        for i,(q,a) in enumerate(re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>',m.group(1),re.S)):
            cl=lambda x:html.unescape(re.sub(r'<[^>]+>','',x)).strip()
            out.append(dict(id='%s-%d'%(slug,i+1),a=g['area']['slug'],s=g['eyebrow'].split('\u2022')[0].strip().capitalize(),g=g['title'],q=cl(q),r=cl(a),h=g['href']))
    os.makedirs(P('public','app'),exist_ok=True)
    json.dump(out,open(P('public','app','cartoes.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    return len(out)
print('cartoes do app:',_cartoes())

# ---- pagina de vendas da colecao (produto na Cakto)
CHECKOUT='https://pay.cakto.com.br/33r6si7_1112217?sck=site'
def _vendas():
    url=SITE+'/mapas-mentais-enem/'
    t='Mapas Mentais ENEM: 80 mapas mentais e 80 cards visuais + app de revisão'
    d='Coleção digital com 80 mapas mentais e 80 cards visuais para revisar o ENEM com clareza e rapidez, mais o app Revisão ENEM com flashcards. R$ 27,90, garantia de 7 dias.'
    ld='<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"Product","name":"Mapas Mentais ENEM","description":d,"image":SITE+"/assets/amostra-funcao-exponencial-logaritmos.webp","brand":{"@type":"Brand","name":"Mapas Mentais ENEM"},"offers":{"@type":"Offer","price":"27.90","priceCurrency":"BRL","availability":"https://schema.org/InStock","url":url}},ensure_ascii=False)+'</script>'
    cta='<a class="btn big" href="%s" rel="noopener">Quero a coleção por R$ 27,90</a>'%CHECKOUT
    faq=[('Como eu recebo o material?','Depois da compra aprovada, você recebe o acesso por e-mail e entra na área de membros da Cakto, no computador ou no celular.'),
         ('Como libero o app Revisão ENEM?','Abra o app, toque em “Já comprei” e digite o e-mail usado na compra. A liberação é automática e vale para até 2 aparelhos seus.'),
         ('Preciso de internet para estudar?','Os mapas ficam na área de membros, que precisa de internet. O app funciona sem internet depois de aberto e liberado uma vez.'),
         ('Posso pedir o dinheiro de volta?','Sim. Você tem 7 dias de garantia, contados a partir da compra, para pedir o reembolso pela Cakto.'),
         ('O pagamento é seguro?','O pagamento é processado pela Cakto, plataforma de pagamentos. Este site não guarda dados de cartão.'),
         ('O material serve para quem está começando?','Sim. Os mapas organizam os temas por área, do básico ao que mais cai, e servem tanto para a primeira leitura quanto para a revisão final.')]
    faqh=''.join('<details><summary>%s</summary><p>%s</p></details>'%(e(q),e(r)) for q,r in faq)
    fld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":r}} for q,r in faq]},ensure_ascii=False)
    body=('<section class="vd-hero"><div><p class="eyebrow">COLEÇÃO DIGITAL • ENEM</p><h1>Estude o ENEM com <span class="underline">80 mapas mentais</span> e 80 cards visuais.</h1>'
      '<p class="lead">Coleção digital com 80 mapas mentais e 80 cards visuais para revisar os principais conteúdos do ENEM com clareza, rapidez e organização. E de bônus, o app Revisão ENEM.</p>'
      '<div class="vd-cta">'+cta+'<span class="mini">R$ 27,90 • acesso imediato • garantia de 7 dias</span></div></div>'
      '<div class="vd-hero-img"><img src="/assets/amostra-funcao-exponencial-logaritmos.webp" alt="Exemplo de mapa mental: Função exponencial e logaritmos" width="1080" height="1080" fetchpriority="high"><span class="tag">Exemplo do material</span></div></section>'
      '<section class="section"><h2>Veja o material por dentro</h2><p class="lead">Cada mapa resume o tema em blocos coloridos, com definição, exemplo, aplicação e o foco que o ENEM cobra. Estes são dois exemplos reais da coleção.</p><div class="vd-amostras">'
      '<figure><img src="/assets/amostra-funcao-exponencial-logaritmos.webp" alt="Mapa mental de Matemática: Função exponencial e logaritmos, com definição, relação com logaritmos, aplicação e foco no ENEM" width="1080" height="1080" loading="lazy"><figcaption><b>Matemática</b> • Função exponencial e logaritmos</figcaption></figure>'
      '<figure><img src="/assets/amostra-estrategia-prova-tempo.webp" alt="Mapa mental de Estratégia: prova e tempo, com dicas para começar com calma, priorizar, marcar as difíceis, controlar o ritmo e revisar" width="777" height="1100" loading="lazy"><figcaption><b>Estratégia</b> • Prova e tempo</figcaption></figure></div></section>'
      '<section class="section"><h2>O que você recebe</h2><div class="vd-grid">'
      '<div class="vd-c" style="--c:var(--blue)"><b>80 mapas mentais</b><p>Os principais conteúdos do ENEM em mapas claros e ilustrados, com os conceitos ligados entre si, por área do conhecimento.</p></div>'
      '<div class="vd-c" style="--c:var(--pink)"><b>80 cards visuais</b><p>Cards diretos para revisar rápido, no celular, antes da prova ou nos intervalos do estudo.</p></div>'
      '<div class="vd-c" style="--c:var(--green)"><b>Bônus: app Revisão ENEM</b><p>541 flashcards com revisão espaçada: o app mostra de novo o que você errou, na hora certa. Funciona offline.</p></div></div></section>'
      '<section class="section"><h2>Como funciona</h2><ol class="vd-steps"><li><b>Compre</b> pela Cakto, com pagamento seguro.</li><li><b>Entre</b> na área de membros com o acesso enviado por e-mail.</li><li><b>Libere o app</b> tocando em “Já comprei” e digitando o e-mail da compra.</li></ol></section>'
      '<section class="section"><div class="promo"><div><p class="eyebrow">VEJA ANTES DE COMPRAR</p><h2>Teste o app e leia os guias, de graça</h2><p>O app tem uma parte liberada para testar e o site tem mais de 150 guias gratuitos para você conhecer o estilo do material.</p><a class="btn" href="/app/">Testar o app grátis</a> <a class="btn alt" href="/blog/">Ver os guias</a></div><div class="promo-i"><img src="/assets/capas/humanas.svg" alt="" width="1200" height="630" loading="lazy"></div></div></section>'
      '<section class="section"><h2>Perguntas frequentes</h2><div class="vd-faq">'+faqh+'</div></section>'
      '<section class="section"><div class="vd-final"><h2>Comece a revisar hoje</h2><p>R$ 27,90 em pagamento único, com garantia de 7 dias.</p>'+cta+'</div></section>')
    h=head(t,d,url,extra=ld+'<script type="application/ld+json">'+fld+'</script>',img=SITE+'/assets/amostra-funcao-exponencial-logaritmos.webp')
    os.makedirs(P('public','mapas-mentais-enem'),exist_ok=True)
    open(P('public','mapas-mentais-enem','index.html'),'w',encoding='utf-8').write(page(h,body))
_vendas()

# ---- politica de privacidade
def _priv():
    url=SITE+'/privacidade/'
    t='Política de privacidade e cookies'
    d='Como o Mapas Mentais ENEM trata seus dados: sem cookies de rastreamento, com dados guardados no seu aparelho e só o necessário para liberar o app após a compra.'
    B=lambda h,x:'<h2>%s</h2>%s'%(h,x)
    body=('<div class="pagehead"><nav class="crumb" aria-label="Trilha de navegação"><a href="/">Início</a> / Privacidade</nav><h1>Política de privacidade e cookies</h1><p class="lead">Explicamos, de forma simples, o que este site guarda e por quê. Atualizada em janeiro de 2027.</p></div>'
      '<article class="article priv">'
      +B('Resumo',"<ul><li>Não usamos cookies de rastreamento, de publicidade nem ferramentas de análise de visitantes.</li><li>O progresso do app fica só no seu aparelho.</li><li>Se você comprar, usamos seu e-mail para liberar o app para você.</li></ul>")
      +B('O que fica guardado no seu aparelho',"<p>O app Revisão ENEM usa o armazenamento do navegador (localStorage) para guardar seu progresso, suas preferências (como quantos cartões novos por dia) e, se você liberar a versão completa, os cartões exclusivos, para funcionar sem internet. O botão “Ouvir este guia” usa a voz do seu próprio aparelho. O aviso de privacidade guarda apenas que você já o viu. Você pode apagar tudo isso a qualquer momento nos ajustes do app ou limpando os dados do navegador.</p>")
      +B('Compra e liberação do app',"<p>A compra é feita na plataforma Cakto, que processa o pagamento e tem a própria política de privacidade. Este site não recebe nem guarda dados de cartão. Quando a compra é aprovada, a Cakto nos avisa e guardamos seu e-mail e o número do pedido, somente para liberar o app. Para limitar o uso a 2 aparelhos por compra, guardamos também um identificador aleatório de cada aparelho em que você liberou o app. Se a compra for reembolsada, o acesso ao app é cancelado.</p>")
      +B('Onde os dados ficam',"<p>Os dados da liberação ficam em um banco de dados do serviço Supabase, na região da América do Sul, com acesso restrito. O site é hospedado na HostGator, que pode manter registros técnicos de acesso (como endereço IP e data), como qualquer servidor web.</p>")
      +B('Seus direitos',"<p>Pela Lei Geral de Proteção de Dados (LGPD), você pode pedir acesso, correção ou exclusão dos seus dados, e saber como eles são usados. Para isso, fale conosco pelo canal de suporte informado na sua compra, indicando o e-mail usado.</p>")
      +B('Links para outros sites',"<p>Os botões de compra levam à Cakto. Ao sair deste site, valem as regras do site de destino.</p>")
      +B('Mudanças','<p>Se algo mudar, atualizamos esta página.</p>')
      +'</article>')
    os.makedirs(P('public','privacidade'),exist_ok=True)
    open(P('public','privacidade','index.html'),'w',encoding='utf-8').write(page(head(t,d,url),body))
_priv()
