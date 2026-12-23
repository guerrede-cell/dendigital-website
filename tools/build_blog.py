#!/usr/bin/env python3
"""Turns content/blog/*.md into blog pages, the blog index, sitemap.xml, feed.xml and 404.html.
Run from the repo root:  python3 tools/build_blog.py
Header, footer and base styles are copied from about-us.html, so the blog always matches the site."""
import re,json,html,glob,os,datetime,unicodedata
from email.utils import format_datetime
B='https://www.dendigital.co/'
esc=html.escape
tpl=open('about-us.html').read().replace('"images/','"/images/')
nav=tpl[tpl.index('<nav id="siteNav">'):tpl.index('</nav>')+6]
nav=nav.replace('href="/about-us" style="color:var(--red);"','href="/about-us"').replace('<a class="nav-link" href="/blog">','<a class="nav-link" href="/blog" style="color:var(--red);">')
foot=tpl[tpl.index('<footer>'):]
# ---- Spanish header, footer and labels
def tr(t,pairs):
    for a,b in pairs:t=t.replace(a,b)
    return t
ES=[('>Home<','>Inicio<'),('>About<','>Nosotros<'),('>About Us<','>Nosotros<'),('>Services <span','>Servicios <span'),('>Web Design<','>Páginas web<'),('>SEO Services<','>SEO<'),('>Social Media Management<','>Redes sociales<'),('>Social Media<','>Redes sociales<'),('>Content Creation<','>Fotos y video<'),(">Let's Talk<",'>Hablemos<'),('>Contact Us<','>Contacto<'),('href="/contact-us"','href="/es#contacto"'),('>Quick Links<','>Enlaces<'),('>Services<','>Servicios<'),('>Contact<','>Contacto<'),('Digital marketing for small businesses across New Jersey.','Marketing digital para negocios pequeños en New Jersey.'),('href="/es" lang="es">Español<','href="/" lang="en">English<')]
nav_es=tr(nav.replace(' style="color:var(--red);">Blog','>Blog'),ES);foot_es=tr(foot,ES)
L={'en':dict(home='Home',short='Short answer',toc='On this page',more='Keep reading',by='By',upd='updated',cta='Let\'s Connect',ctah='Want a site that brings in local work?',ctal='/contact-us',bio='Founder of DenDigital in North Plainfield, New Jersey. He builds websites and runs SEO for contractors and other small businesses.'),
   'es':dict(home='Inicio',short='Respuesta corta',toc='En esta página',more='Sigue leyendo',by='Por',upd='actualizado el',cta='Hablemos',ctah='¿Quieres una página que te traiga clientes?',ctal='/es#contacto',bio='Fundador de DenDigital en North Plainfield, New Jersey. Hace páginas web y SEO para contratistas y otros negocios pequeños.')}
base=re.findall(r'<style>.*?</style>',tpl[:tpl.index('</head>')],re.S)
fonts=re.search(r'<link href="https://fonts.googleapis[^>]*>',tpl)[0]
graph=json.loads(re.search(r'ld\+json">(.*?)</script>',tpl,re.S)[1])['@graph'][:3]
CSS='''<style>
.b-hero{background:var(--navy);color:var(--paper);padding:72px 0 64px;background-image:linear-gradient(var(--line) 1px,transparent 1px),linear-gradient(90deg,var(--line) 1px,transparent 1px);background-size:44px 44px}
.b-hero h1{font-size:clamp(32px,4.6vw,52px);line-height:1.08;max-width:19em;text-wrap:balance}
.b-hero p{color:#C7CFD8;font-size:18px;max-width:36em;margin:20px 0 0}.b-hero .meta{font-size:15px;color:#AAB6C2}
.crumb{font-size:14px;margin-bottom:22px;color:#AAB6C2}.crumb a{color:var(--yellow)}
.post{display:grid;grid-template-columns:minmax(0,720px) 260px;gap:72px;padding-top:56px;padding-bottom:90px;align-items:start}
.post article{font-size:17.5px;line-height:1.7}.post article h2{font-size:29px;line-height:1.2;margin:46px 0 14px;scroll-margin-top:96px}.post article h3{font-size:20px;margin:28px 0 8px}
.post article p{margin:0 0 18px}.post article li{margin-bottom:9px}.post article ul,.post article ol{padding-left:24px;margin:0 0 20px}.post article a{color:var(--red);text-decoration:underline;text-underline-offset:3px}
.post article>img{width:100%;height:auto;display:block;margin-bottom:34px}
.short{background:#fff;border:2px solid var(--navy);box-shadow:8px 8px 0 var(--yellow);padding:24px 26px;margin:0 8px 40px 0}.short b{font-family:'Space Grotesk';font-size:18px;display:block;margin-bottom:6px}.short p{margin:0!important}
.post aside{position:sticky;top:100px;font-size:15px}.post aside b{font-family:'Space Grotesk';font-size:17px;display:block;margin-bottom:12px}.post aside a.t{display:block;padding:9px 0;border-top:1px solid rgba(11,30,51,.15)}.post aside a.t:hover{color:var(--red)}.post aside .btn-primary{margin-top:26px}
.faq-item{border-bottom:1px solid rgba(11,30,51,.15);padding:18px 0}.faq-item summary{font-family:'Space Grotesk';font-weight:600;font-size:18px;cursor:pointer}.faq-item p{margin:12px 0 0!important}
.by{display:flex;gap:18px;align-items:center;margin-top:52px;padding-top:28px;border-top:2px solid var(--navy)}.by img{width:78px;height:92px;object-fit:cover;clip-path:polygon(50% 0%,100% 15%,100% 85%,50% 100%,0% 85%,0% 15%)}.by p{margin:4px 0 0!important;font-size:15px;color:var(--steel)}.by b{font-family:'Space Grotesk';font-size:18px}
.list{padding:64px 0 96px;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(320px,100%),1fr));gap:28px}.list a{background:#fff;border:1px solid rgba(11,30,51,.14);display:flex;flex-direction:column;transition:transform .2s,box-shadow .2s}.list a:hover{transform:translateY(-4px);box-shadow:0 10px 0 var(--yellow)}
.list img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}.list div{padding:24px}.list h2{font-size:22px;line-height:1.22}.list p{color:var(--steel);font-size:15.5px;margin:12px 0 0}.list time{font-size:14px;color:var(--steel);display:block;margin-top:16px}
.more{background:#EFEBE1}.more .list{padding:28px 0 80px}.more h2.h{font-size:30px;padding-top:64px}
@media(max-width:980px){.post{grid-template-columns:minmax(0,1fr);gap:30px;padding-top:36px}.post aside b,.post aside a.t{display:none}.post aside{position:static}.post aside .btn-primary{margin-top:0}}
</style>'''
def inline(t):
    t=esc(t,quote=False);t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    return re.sub(r'\[(.+?)\]\((.+?)\)',lambda m:f'<a href="{m[2]}"'+(' target="_blank" rel="noopener"' if m[2].startswith('http') else '')+f'>{m[1]}</a>',t)
plain=lambda t:re.sub(r'\*\*|\[(.+?)\]\(.+?\)',lambda m:m[1] or '',t)
slug=lambda t:re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower()).strip('-')
def render(md):
    out,toc,faq,q=[],[],[],None;infaq=False
    for b in re.split(r'\n\s*\n',md.strip()):
        b=b.strip()
        if b.startswith('## '):
            h=b[3:];infaq=h.lower().startswith(('common questions','preguntas comunes'));toc.append((slug(h),h));out.append(f'<h2 id="{slug(h)}">{inline(h)}</h2>')
        elif b.startswith('### ') and infaq: q=b[4:]
        elif b.startswith('### '): out.append(f'<h3>{inline(b[4:])}</h3>')
        elif q: faq.append((q,plain(b)));out.append(f'<details class="faq-item"><summary>{inline(q)}</summary><p>{inline(b)}</p></details>');q=None
        elif re.match(r'(- |\d+\. )',b):
            tag='ul' if b[0]=='-' else 'ol';out.append(f'<{tag}>'+''.join(f'<li>{inline(re.sub(r"^(- |[0-9]+[.] )","",l))}</li>' for l in b.split('\n'))+f'</{tag}>')
        else: out.append(f'<p>{inline(" ".join(b.split(chr(10))))}</p>')
    return '\n'.join(out),toc,faq
def page(path,title,desc,body,extra,img='/images/hero-dennis.jpg',typ='website',noindex=False,lang='en',alt='',cta=True):
    url=B+path;g=json.dumps({"@context":"https://schema.org","@graph":graph+extra},ensure_ascii=False).replace('</','<\\/')
    out=f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="{'noindex' if noindex else 'index, follow, max-image-preview:large'}">
<link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/images/favicon-180.png">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'' if noindex else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="{typ}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{B}{img.lstrip('/')}"><meta name="twitter:card" content="summary_large_image">
{alt}
<link rel="alternate" type="application/rss+xml" title="DenDigital blog" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
{fonts}
{chr(10).join(base)}
{CSS}
<script type="application/ld+json">{g}</script>
<script src="/analytics.js" defer></script>
</head>
<body>
{nav_es if lang=='es' else nav}
<main>
{body}
</main>
{f'<section class="final-cta"><div class="wrap"><h2>{L[lang]["ctah"]}</h2><a class="btn-primary" href="{L[lang]["ctal"]}">{L[lang]["cta"]}</a></div></section>' if cta else ''}
{foot_es if lang=='es' else foot}'''
    os.makedirs(os.path.dirname(path) or '.',exist_ok=True);open(path+'.html','w').write(out)
posts=[]
for f in sorted(glob.glob('content/blog/[!_]*.md')):
    raw=open(f).read();fm,md=re.match(r'---\n(.*?)\n---\n(.*)',raw,re.S).groups()
    m=dict(l.split(': ',1) for l in fm.split('\n') if ': ' in l)
    for k in('title','description','date','keyword','answer','image','alt'):assert m.get(k),f'{f}: missing {k}'
    assert len(m['description'])<=165,f'{f}: description is {len(m["description"])} characters, keep it to 165'
    m['slug']=os.path.basename(f)[:-3];m['html'],m['toc'],m['faq']=render(md);m['updated']=m.get('updated',m['date']);m['words']=len(md.split());m['lang']=m.get('lang','en');assert m['lang'] in L,f;posts.append(m)
kw=[p['keyword'].lower() for p in posts];assert len(kw)==len(set(kw)),'Two posts target the same keyword'
import hashlib
pics={}
for q in posts:
    f=q['image'].lstrip('/');assert os.path.isfile(f),f'{q["slug"]}: {f} is missing';h=hashlib.md5(open(f,'rb').read()).hexdigest()
    assert h not in pics,f'{q["slug"]} and {pics[h]} use the same cover picture. Every post needs its own.';pics[h]=q['slug']
today=datetime.date.today().isoformat();posts=[p for p in posts if p['date']<=today];posts.sort(key=lambda p:(p['date'],p['slug']),reverse=True)
MES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
def nice(d,lang='en'):
    x=datetime.date.fromisoformat(d);return f'{x.day} de {MES[x.month-1]} de {x.year}' if lang=='es' else x.strftime('%B %-d, %Y')
card=lambda p:f'<a href="/blog/{p["slug"]}" lang="{p["lang"]}"><img src="{p["image"]}" alt="" loading="lazy"><div><h2>{esc(p["title"])}</h2><p>{esc(p["description"])}</p><time datetime="{p["date"]}">{nice(p["date"],p["lang"])}</time></div></a>'
for old in glob.glob('blog/*.html'):os.remove(old)
for p in posts:
    l=p['lang'];t=L[l];u=B+'blog/'+p['slug'];crumb=[(t['home'],B if l=='en' else B+'es'),('Blog',B+'blog'),(p['title'],u)]
    x=[{"@type":"BlogPosting","@id":u+"#post","headline":p['title'],"description":p['description'],"image":B+p['image'].lstrip('/'),"datePublished":p['date'],"dateModified":p['updated'],"wordCount":p['words'],"keywords":p['keyword'],"inLanguage":l,"author":{"@id":B+"about-us#dennis"},"publisher":{"@id":B+"#business"},"mainEntityOfPage":u,"isPartOf":{"@id":B+"#website"}},
       {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":k} for i,(n,k) in enumerate(crumb)]}]
    if p['faq']:x.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in p['faq']]})
    others=sorted([o for o in posts if o is not p],key=lambda o:o['lang']!=l)[:3]
    body=f'''<header class="b-hero"><div class="wrap"><div class="crumb"><a href="{"/" if l=="en" else "/es"}">{t["home"]}</a> / <a href="/blog">Blog</a></div><h1>{esc(p['title'])}</h1><p class="meta">{t['by']} Dennis Guerrero, {nice(p['date'],l)}{f", {t['upd']} {nice(p['updated'],l)}" if p['updated']!=p['date'] else ''}</p></div></header>
<div class="wrap post"><article><img src="{p['image']}" alt="{esc(p['alt'])}">
<div class="short"><b>{t['short']}</b><p>{inline(p['answer'])}</p></div>
{p['html']}
<div class="by"><img src="/images/author-dennis-guerrero.jpg" alt="Dennis Guerrero"><div><b>Dennis Guerrero</b><p>{t['bio']}</p></div></div></article>
<aside><b>{t['toc']}</b>{''.join(f'<a class="t" href="#{i}">{esc(h)}</a>' for i,h in p['toc'])}<a class="btn-primary" href="{t['ctal']}">{t['cta']}</a></aside></div>
{f'<section class="more"><div class="wrap"><h2 class="h">{t["more"]}</h2><div class="list">{"".join(map(card,others))}</div></div></section>' if others else ''}'''
    page('blog/'+p['slug'],p.get('seo_title',p['title'])+' | DenDigital',p['description'],body,x,p['image'],'article',lang=l)
page('blog','Web Design & SEO Tips for NJ Small Businesses | DenDigital Blog','Plain answers about websites, SEO, AI search, and social media for contractors and small businesses in New Jersey.',
 f'<header class="b-hero"><div class="wrap"><h1>Straight answers for small business owners.</h1><p>Websites, SEO, AI search, and social media, explained for people who would rather be on the job.</p></div></header><div class="wrap"><div class="list">{"".join(map(card,posts))}</div></div>',
 [{"@type":"Blog","@id":B+"blog","url":B+"blog","name":"DenDigital blog","publisher":{"@id":B+"#business"},"blogPost":[{"@id":B+"blog/"+p['slug']+"#post"} for p in posts]}])
# ---- Spanish page
ESQ=[('¿Hablan español?','Sí. Dennis y Ricky hablan español. Puedes llamar, escribir y revisar tu proyecto en español.'),('¿Cuánto cuesta una página web?','Los proyectos empiezan desde unos $499. El precio final depende del diseño, las páginas, el SEO y las funciones que necesites. Te damos el precio antes de empezar.'),('¿Cuánto tiempo toma?','La mayoría de los proyectos toma de 2 a 4 semanas. Tener listas tus fotos y tus servicios ayuda mucho.'),('¿Mi página puede estar en inglés y en español?','Sí. Podemos hacerla en los dos idiomas, para que cada cliente la lea en el suyo.'),('¿Me ayudan a salir en Google?','Sí. Trabajamos en tu página y en tu perfil de negocio en Google. Nadie puede garantizar el primer lugar, pero sí podemos mejorar lo que Google toma en cuenta.')]
faq=re.search(r'\.faq-section\{.*?(?=</style>)',open('web-design.html').read(),re.S)[0]
eb=open('content/pages/es.html').read().replace('<!--FAQ-->','<style>'+faq+'</style><section class="faq-section"><div class="wrap"><h2 style="max-width:none">Preguntas comunes.</h2><div class="faq-list">'+''.join(f'<details class="faq-item"><summary>{q}</summary><p>{a}</p></details>' for q,a in ESQ)+'</div></div></section>')
ALT=f'<link rel="alternate" hreflang="en" href="{B}"><link rel="alternate" hreflang="es" href="{B}es"><link rel="alternate" hreflang="x-default" href="{B}">'
page('es','Diseño de Páginas Web en New Jersey en Español | DenDigital','Diseño de páginas web, SEO, redes sociales, fotos y video para negocios pequeños en New Jersey. Hablamos español. Proyectos desde unos $499.',eb,
 [{"@type":"WebPage","@id":B+"es","url":B+"es","name":"Diseño de páginas web en New Jersey, en español","inLanguage":"es","isPartOf":{"@id":B+"#website"},"about":{"@id":B+"#business"}},{"@type":"Service","name":"Diseño de páginas web","serviceType":"Diseño de páginas web","url":B+"es","provider":{"@id":B+"#business"},"areaServed":{"@type":"State","name":"New Jersey"},"availableChannel":{"@type":"ServiceChannel","serviceUrl":B+"es","availableLanguage":["es","en"]}},{"@type":"FAQPage","inLanguage":"es","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in ESQ]}],lang='es',alt=ALT,cta=False)
page('404','Page not found | DenDigital','That page is not here.','<header class="b-hero"><div class="wrap"><h1>That page isn’t here.</h1><p>It may have moved. Try the <a href="/" style="color:var(--yellow)">home page</a> or the <a href="/blog" style="color:var(--yellow)">blog</a>.</p></div></header>',[],noindex=True)
P=['','es','about-us','web-design','seo-services','social-media','content-creation','contact-us']
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{B}{p}</loc></url>\n' for p in P)+(f'  <url><loc>{B}blog</loc><lastmod>{max(p["updated"] for p in posts)}</lastmod></url>\n' if posts else '')+''.join(f'  <url><loc>{B}blog/{p["slug"]}</loc><lastmod>{p["updated"]}</lastmod></url>\n' for p in posts)+'</urlset>\n')
rfc=lambda d:format_datetime(datetime.datetime.fromisoformat(d+'T12:00:00+00:00'))
open('feed.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>DenDigital blog</title><link>'+B+'blog</link><description>Websites, SEO and social media for New Jersey small businesses</description>\n'+''.join(f'<item><title>{esc(p["title"])}</title><link>{B}blog/{p["slug"]}</link><guid>{B}blog/{p["slug"]}</guid><pubDate>{rfc(p["date"])}</pubDate><description>{esc(p["description"])}</description></item>\n' for p in posts)+'</channel></rss>\n')
print(f'{len(posts)} posts built')
