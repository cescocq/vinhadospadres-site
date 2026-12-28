"""Portuguese Visit & Events page + PT links to it (idempotent).
Run from repo root: python3 build/mk_visit_pt.py   (then seo_launch.py)
- builds site/visit-events-pt.html from site/visit-events.html (PT chrome taken from wines-pt.html)
- adds 'Visitas & Eventos' to PT nav, menu and footer, and the contextual links that the EN pages have
- adds hreflang pt-PT to the EN page and the sitemap entry
"""
import re, glob, json, html, urllib.parse
S = 'site/'
NAV_LI = '<li><a href="visit-events-pt.html">Visitas &amp; Eventos</a></li>'
MENU_LI = '<li><a href="visit-events-pt.html"><b>Visitas &amp; Eventos</b> <span>Provas · refeições · casamentos</span></a></li>'
FOOT_A = '<a href="visit-events-pt.html">Visitas e eventos</a>'
GAL_NAV = '<li><a href="https://www.instagram.com/vinhadospadres/" target="_blank" rel="noopener">Galeria</a></li>'
GAL_MENU_RE = r'(<li><a href="https://www\.instagram\.com/vinhadospadres/" target="_blank" rel="noopener"><b>Galeria</b> <span>Instagram</span></a></li>)'
VLINK = ('\n<p class="vlink" style="text-align:center;margin:36px 0 0;font-size:18px"><a class="wl" href="visit-events-pt.html">'
         'Prove os nossos vinhos na propriedade: prova de vinhos e visita às vinhas →</a></p>')

def pt_chrome(h):
    # pages with data-en/data-pt nav (index-pt, history-pt)
    for c in ('contact-pt.html', 'contact.html'):
        nav_c = f'<li><a href="{c}" data-en="Contact" data-pt="Contacto">'
        menu_c = f'<li><a href="{c}"><b data-en="Contact" data-pt="Contacto">'
        v = c.replace('contact', 'visit-events')
        lab = 'Visitas &amp; Eventos' if c.endswith('-pt.html') else 'Visit &amp; Events'
        if nav_c in h and f'href="{v}" data-en=' not in h:
            h = h.replace(nav_c, f'<li><a href="{v}" data-en="Visit &amp; Events" data-pt="Visitas &amp; Eventos">{lab}</a></li>' + nav_c, 1)
        if menu_c in h and f'<li><a href="{v}"><b data-en=' not in h:
            sub = 'Provas · refeições · casamentos' if c.endswith('-pt.html') else 'Tastings · dining · weddings'
            h = h.replace(menu_c, f'<li><a href="{v}"><b data-en="Visit &amp; Events" data-pt="Visitas &amp; Eventos">{lab}</b> <span>{sub}</span></a></li>' + menu_c, 1)
    if 'href="visit-events-pt.html">Visitas &amp; Eventos</a></li>' not in h:
        h = h.replace(GAL_NAV, GAL_NAV + NAV_LI, 1)
    if '<b>Visitas &amp; Eventos</b>' not in h:
        h = re.sub(GAL_MENU_RE, lambda m: m.group(1) + MENU_LI, h, count=1)
    foot = h.split('<footer class="sfoot">', 1)
    if len(foot) == 2 and 'visit-events-pt.html' not in foot[1].split('</footer>')[0]:
        h = re.sub(r'(<footer class="sfoot">.*?)(<a href="contact-pt\.html">)', lambda m: m.group(1) + FOOT_A + m.group(2), h, count=1, flags=re.S)
    return h

# 1) chrome + contextual links on every PT page
for f in sorted(glob.glob(S + '*-pt.html')):
    if f.endswith('visit-events-pt.html'): continue
    h = open(f, encoding='utf-8').read(); o = h
    h = pt_chrome(h)
    page = f.split('/')[-1]
    if page.startswith('qdvdp-') and 'class="vlink"' not in h:
        h = h.replace('</article>', '</article>' + VLINK, 1)
    if page == 'amphora-wine-pt.html' and 'Prove-os na propriedade' not in h:
        a = 'nenhum vinho de talha (ânfora) em Portugal teve pontuação ou posição mais alta.</p>\n\n<h2>amphora wine day 2026</h2>'
        assert a in h
        h = h.replace(a, a.replace('mais alta.</p>', 'mais alta. <a class="wl" href="visit-events-pt.html">Prove-os na propriedade: prova de vinhos e visita às vinhas →</a></p>'), 1)
    if page == 'contact-pt.html' and 'visit-events-pt.html" style' not in h:
        h = h.replace('<p class="copy">Copyright', '<p class="copy"><a href="visit-events-pt.html" style="color:inherit">Provas de vinhos, visitas às vinhas e eventos privados →</a></p><p class="copy">Copyright', 1)
    if h != o: open(f, 'w', encoding='utf-8').write(h); print('updated', page)

# 2) visit-events-pt.html
en = open(S + 'visit-events.html', encoding='utf-8').read()
wpt = open(S + 'wines-pt.html', encoding='utf-8').read()
chrome = wpt[wpt.find('<body'):wpt.find('<main')]
chrome = chrome.replace(' aria-current="page"', '')
chrome = chrome.replace('<a href="visit-events-pt.html">', '<a href="visit-events-pt.html" aria-current="page">')
foot_pt = re.search(r'<footer class="sfoot">.*?</footer>', wpt, re.S).group(0)
h = en[:en.find('<body')] + chrome + en[en.find('<main'):]
h = re.sub(r'<footer class="sfoot">.*?</footer>', lambda m: foot_pt, h, count=1, flags=re.S)
h = h.replace('<html lang="en">', '<html lang="pt-PT">', 1)
h = h.replace('<link rel="alternate" hreflang="pt-PT" href="https://www.vinhadospadres.com/visit-events-pt">', '')

WA_EN = re.search(r'https://wa\.me/351915168845\?text=[^"]+', h).group(0)
WA_PT = 'https://wa.me/351915168845?text=' + urllib.parse.quote('Olá, gostaria de reservar uma Prova & Visita na Vinha dos Padres. Nome completo: … Data: … Número de pessoas: …', safe='')
R = [
 (WA_EN, WA_PT),
 ('<h1><span class="nw">wine tastings,</span> <span class="nw">vineyard tours</span> <span class="nw">&amp; private events</span></h1>',
  '<h1><span class="nw">provas de vinhos,</span> <span class="nw">visitas às vinhas</span> <span class="nw">e eventos privados</span></h1>'),
 ("Walk the centenary bush vines, hear the estate's story since 1605, taste our acclaimed altitude amphora (talha) wines, and learn how they are made inside the Serra de São Mamede Natural Park, just outside Portalegre.",
  'Percorra as vinhas centenárias em vaso, conheça a história da propriedade desde 1605, prove os nossos premiados vinhos de talha de altitude e descubra como são feitos, no Parque Natural da Serra de São Mamede, às portas de Portalegre.'),
 ('aria-label="Recognition"', 'aria-label="Distinções"'),
 ('<b><span class="nw">Best talha wine</span><br><span class="nw">in Portugal · 94 pts</span></b><span>Our first ever red, ',
  '<b><span class="nw">Melhor vinho</span> <span class="nw">de talha</span><br><span class="nw">de Portugal</span> <span class="nw">· 94 pts</span></b><span>O nosso primeiro tinto, '),
 (', was ranked #32 in James Suckling’s Top 100 Wines of Portugal 2025. No talha wine scored or ranked higher.',
  ', ficou em 32.º lugar no Top 100 Wines of Portugal 2025 de James Suckling. Nenhum vinho de talha teve pontuação ou classificação mais alta.'),
 ('<b>94 pts</b><span>Robert Parker’s Wine Advocate, for ', '<b>94 pts</b><span>Wine Advocate de Robert Parker, para o '),
 ('<b>95 pts</b><span>Jamie Goode, Wineanorak, for ', '<b>95 pts</b><span>Jamie Goode, Wineanorak, para o '),
 ('<b>Producer of the Year 2025</b><span>Prémios Alentejo 2025, bestowed to us by Mais Alentejo magazine, in our launch year · ',
  '<b>Produtor do Ano 2025</b><span>Prémios Alentejo 2025, atribuído pela revista Mais Alentejo, no nosso ano de lançamento · '),
 ('>all recognition</a>', '>todas as distinções</a>'),
 ('alt="Centenary bush vines at Vinha dos Padres in the morning mist, Reguengo"', 'alt="Vinhas centenárias em vaso da Vinha dos Padres na neblina da manhã, Reguengo"'),
 ('<h2>tasting &amp; tour</h2>', '<h2>prova &amp; visita</h2>'),
 ('<li>A tour of the property, among centenary bush vines at 497–566 m</li>', '<li>Uma visita à propriedade, entre vinhas centenárias em vaso a 497–566 m</li>'),
 ('<li>The <a href="history.html">history of Vinha dos Padres</a> since 1605</li>', '<li>A <a href="history-pt.html">história da Vinha dos Padres</a> desde 1605</li>'),
 ('<li>The talhas: how we ferment and age every wine in clay (<a href="amphora-wine.html">amphora wine</a>)</li>',
  '<li>As talhas: como fermentamos e estagiamos cada vinho em barro (<a href="amphora-wine-pt.html">vinho de talha</a>)</li>'),
 ('<li>A tasting of our current vintages, accompanied by an assortment of cold cuts, cheeses, bread and estate olives</li>',
  '<li>Uma prova das nossas colheitas atuais, acompanhada por uma seleção de enchidos, queijos, pão e azeitonas da propriedade</li>'),
 ('<dt>Duration</dt><dd>2 hours</dd>', '<dt>Duração</dt><dd>2 horas</dd>'),
 ('<dt>Price</dt><dd>€45 per person</dd>', '<dt>Preço</dt><dd>45 € por pessoa</dd>'),
 ('<dt>Guests</dt><dd>Min. 2 people</dd>', '<dt>Pessoas</dt><dd>Mín. 2 pessoas</dd>'),
 ('<dt>Languages</dt><dd>English, Portuguese, Italian, French and Spanish</dd>', '<dt>Idiomas</dt><dd>Inglês, português, italiano, francês e espanhol</dd>'),
 ('<dt>Reviews</dt>', '<dt>Avaliações</dt>'),
 ('★ 5.0 on Google · 17 reviews', '★ 5,0 no Google · 17 avaliações'),
 ('<dt>Where</dt>', '<dt>Onde</dt>'),
 ('Book on WhatsApp</a>', 'Reservar por WhatsApp</a>'),
 ('<span class="alt">or use our <a href="contact.html" data-ev="contact_tasting">contact form</a></span>',
  '<span class="alt">ou use o nosso <a href="contact-pt.html" data-ev="contact_tasting">formulário de contacto</a></span>'),
 ('alt="A candlelit private dinner in the grotto at Vinha dos Padres"', 'alt="Um jantar privado à luz das velas na gruta da Vinha dos Padres"'),
 ('<h2>private dining</h2><p>Lunches or dinners at the estate for private groups in our grotto or on the outdoor terrace, paired with our talha wines. Each one is planned with you.</p>',
  '<h2>refeições privadas</h2><p>Almoços ou jantares na propriedade para grupos privados, na nossa gruta ou no terraço exterior, acompanhados pelos nossos vinhos de talha. Cada um é planeado consigo.</p>'),
 ('<p class="mail">Get in touch via our <a href="contact.html" data-ev="contact_private_dining">contact form</a>. Let us know your date and number of guests.</p>',
  '<p class="mail">Contacte-nos através do nosso <a href="contact-pt.html" data-ev="contact_private_dining">formulário de contacto</a>. Indique-nos a data e o número de pessoas.</p>'),
 ('alt="Wedding tables set outdoors among trees at golden hour"', 'alt="Mesas de casamento ao ar livre entre as árvores ao fim da tarde"'),
 ('<h2>weddings &amp; events</h2><p>Weddings and celebrations among the vines at the estate.</p>',
  '<h2>casamentos e eventos</h2><p>Casamentos e celebrações entre as vinhas da propriedade.</p>'),
 ('<p class="mail">Get in touch via our <a href="contact.html" data-ev="contact_weddings">contact form</a>. Let us know your date and ideal event.</p>',
  '<p class="mail">Contacte-nos através do nosso <a href="contact-pt.html" data-ev="contact_weddings">formulário de contacto</a>. Indique-nos a data e o evento que imagina.</p>'),
 ('<h2 class="gt">getting there</h2>', '<h2 class="gt">como chegar</h2>'),
 ('<p class="near">In the Serra de São Mamede Natural Park, short drive from Portalegre, Marvão and Castelo de Vide.</p>',
  '<p class="near">No Parque Natural da Serra de São Mamede, a poucos minutos de carro de Portalegre, Marvão e Castelo de Vide.</p>'),
 ('<p>Parking on site.</p>', '<p>Estacionamento no local.</p>'),
 ('<h2>frequently asked questions</h2>', '<h2>perguntas frequentes</h2>'),
 ('<summary>Do I need to book a visit?</summary><p>Yes. Visits to Vinha dos Padres must be booked in advance, for a minimum of 2 people. Book a Tasting &amp; Tour on WhatsApp; for private dining and weddings, get in touch via our <a href="contact.html" data-ev="contact_faq">contact form</a>.</p>',
  '<summary>É preciso reservar a visita?</summary><p>Sim. As visitas à Vinha dos Padres têm de ser reservadas com antecedência, para um mínimo de 2 pessoas. Reserve a Prova &amp; Visita por WhatsApp; para refeições privadas e casamentos, contacte-nos através do nosso <a href="contact-pt.html" data-ev="contact_faq">formulário de contacto</a>.</p>'),
 ('<summary>What does the Tasting &amp; Tour include?</summary><p>A tour of the property, the history of the estate since 1605 and its centenary vines, how we make our wines in talhas, and a tasting of our current vintages accompanied by an assortment of cold cuts, cheeses, bread and estate olives.</p>',
  '<summary>O que inclui a Prova &amp; Visita?</summary><p>Uma visita à propriedade, a história da Vinha dos Padres desde 1605 e das suas vinhas centenárias, como fazemos os nossos vinhos em talhas, e uma prova das colheitas atuais acompanhada por uma seleção de enchidos, queijos, pão e azeitonas da propriedade.</p>'),
 ('<summary>How long does the visit last and how much does it cost?</summary><p>The Tasting &amp; Tour lasts about 2 hours and costs €45 per person.</p>',
  '<summary>Quanto tempo dura a visita e quanto custa?</summary><p>A Prova &amp; Visita dura cerca de 2 horas e custa 45 € por pessoa.</p>'),
 ('<summary>In which languages are visits held?</summary><p>English, Portuguese, Italian, French and Spanish.</p>',
  '<summary>Em que idiomas são feitas as visitas?</summary><p>Inglês, português, italiano, francês e espanhol.</p>'),
 ('<summary>Where does the visit take place?</summary><p>At the estate: Rua da Igreja 36, 7300-405 Reguengo, Portalegre, in the Serra de São Mamede Natural Park. There is parking on site.</p>',
  '<summary>Onde decorre a visita?</summary><p>Na propriedade: Rua da Igreja 36, 7300-405 Reguengo, Portalegre, no Parque Natural da Serra de São Mamede. Há estacionamento no local.</p>'),
 ('<summary>Can I buy wine at the estate?</summary><p>Yes. You can buy our wines at the estate during your visit.</p>',
  '<summary>Posso comprar vinho na propriedade?</summary><p>Sim. Pode comprar os nossos vinhos na propriedade durante a visita.</p>'),
 ('<summary>Can I host a private dinner or a wedding at the estate?</summary><p>Yes. Get in touch via our <a href="contact.html" data-ev="contact_faq">contact form</a> with your date, number of guests and what you have in mind, and we will plan it with you.</p>',
  '<summary>Posso organizar um jantar privado ou um casamento na propriedade?</summary><p>Sim. Contacte-nos através do nosso <a href="contact-pt.html" data-ev="contact_faq">formulário de contacto</a> com a data, o número de pessoas e o que tem em mente, e planeamos tudo consigo.</p>'),
 # head
 ('<link rel="alternate" hreflang="en" href="https://www.vinhadospadres.com/visit-events"><link rel="alternate" hreflang="x-default" href="https://www.vinhadospadres.com/visit-events"><link rel="canonical" href="https://www.vinhadospadres.com/visit-events">',
  '<link rel="alternate" hreflang="en" href="https://www.vinhadospadres.com/visit-events"><link rel="alternate" hreflang="pt-PT" href="https://www.vinhadospadres.com/visit-events-pt"><link rel="alternate" hreflang="x-default" href="https://www.vinhadospadres.com/visit-events"><link rel="canonical" href="https://www.vinhadospadres.com/visit-events-pt">'),
 ('<meta property="og:url" content="https://www.vinhadospadres.com/visit-events">', '<meta property="og:url" content="https://www.vinhadospadres.com/visit-events-pt"><meta property="og:locale" content="pt_PT">'),
 ('content="Wine tasting &amp; vineyard tour at Vinha dos Padres: centenary bush vines in the morning mist, Reguengo"',
  'content="Prova de vinhos e visita às vinhas na Vinha dos Padres: vinhas centenárias em vaso na neblina da manhã, Reguengo"'),
]
for a, b in R:
    assert h.count(a) >= 1, a[:80]
    h = h.replace(a, b)
# remaining EN wine names + internal links in main
i, j = h.find('<main'), h.find('</main>')
main = h[i:j]
main = re.sub(r'href="((?:qdvdp-[^"]+|recognition|history|amphora-wine|contact|wines|code|index))\.html"', r'href="\1-pt.html"', main)
main = main.replace('Quinta da Vinha dos Padres 2022 red 3M12M', 'Quinta da Vinha dos Padres 2022 tinto 3M12M').replace('Quinta da Vinha dos Padres 2022 white 3M12M', 'Quinta da Vinha dos Padres 2022 branco 3M12M').replace('Quinta da Vinha dos Padres 2023 white 3M3M', 'Quinta da Vinha dos Padres 2023 branco 3M3M')
main = main.replace('</a> and <a', '</a> e para o <a')
h = h[:i] + main + h[j:]
# JSON-LD
def ld_fix(m):
    d = json.loads(m.group(1))
    t = d.get('@type')
    if t == 'Winery':
        o = d['makesOffer']; o['name'] = 'Prova & Visita'; o['url'] = 'https://www.vinhadospadres.com/visit-events-pt#tasting'
        o['itemOffered'] = {'@type': 'Service', 'name': 'Prova de vinhos e visita às vinhas',
            'description': 'Visita de 2 horas à propriedade, à sua história desde 1605 e às vinhas centenárias em vaso, a como os vinhos são feitos em talhas, e prova das colheitas atuais com enchidos, queijos, pão e azeitonas da propriedade. Mínimo 2 pessoas. Em inglês, português, italiano, francês e espanhol.'}
    elif t == 'FAQPage':
        qa = re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>', main)
        d['mainEntity'] = [{'@type': 'Question', 'name': html.unescape(re.sub('<[^>]+>', '', q)), 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub('<[^>]+>', '', a))}} for q, a in qa]
    elif t == 'BreadcrumbList':
        d['itemListElement'][0]['item'] = 'https://www.vinhadospadres.com/index-pt'
        d['itemListElement'][1].update(name='Visitas e eventos', item='https://www.vinhadospadres.com/visit-events-pt')
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
h = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld_fix, h, flags=re.S)
open(S + 'visit-events-pt.html', 'w', encoding='utf-8').write(h); print('built visit-events-pt.html')

# 3) EN page: hreflang pt
e = open(S + 'visit-events.html', encoding='utf-8').read()
if 'hreflang="pt-PT"' not in e:
    e = e.replace('<link rel="alternate" hreflang="x-default"', '<link rel="alternate" hreflang="pt-PT" href="https://www.vinhadospadres.com/visit-events-pt"><link rel="alternate" hreflang="x-default"', 1)
    open(S + 'visit-events.html', 'w', encoding='utf-8').write(e)
# 4) sitemap
sm = open(S + 'sitemap.xml', encoding='utf-8').read()
if '/visit-events-pt<' not in sm:
    alt = '<xhtml:link rel="alternate" hreflang="en" href="https://www.vinhadospadres.com/visit-events"/><xhtml:link rel="alternate" hreflang="pt-PT" href="https://www.vinhadospadres.com/visit-events-pt"/><xhtml:link rel="alternate" hreflang="x-default" href="https://www.vinhadospadres.com/visit-events"/>'
    old = re.search(r'<url><loc>https://www\.vinhadospadres\.com/visit-events</loc>.*?</url>', sm).group(0)
    lm = re.search(r'<lastmod>[^<]*</lastmod>', old).group(0)
    new = f'<url><loc>https://www.vinhadospadres.com/visit-events</loc>{alt}{lm}</url>\n<url><loc>https://www.vinhadospadres.com/visit-events-pt</loc>{alt}{lm}</url>'
    sm = sm.replace(old, new); open(S + 'sitemap.xml', 'w', encoding='utf-8').write(sm)
print('done')

# 5) index-pt: put the Portuguese text in the HTML itself (the page swaps it in by script, but crawlers and AI tools read the raw HTML)
ip = open(S + 'index-pt.html', encoding='utf-8').read(); o = ip
ip = re.sub(r'data-en="([^"]*)" data-pt="([^"]*)">([^<]*)<',
            lambda m: f'data-en="{m.group(1)}" data-pt="{m.group(2)}">{m.group(2) if m.group(3).strip()==m.group(1).strip() else m.group(3)}<', ip)
wen = open(S + 'wines.html', encoding='utf-8').read(); wpt2 = open(S + 'wines-pt.html', encoding='utf-8').read()
subs_en = re.findall(r'</b> <span>([^<]*)</span></a></li>', wen); subs_pt = re.findall(r'</b> <span>([^<]*)</span></a></li>', wpt2)
for a, b in zip(subs_en, subs_pt):
    ip = ip.replace(f'</b> <span>{a}</span></a></li>', f'</b> <span>{b}</span></a></li>')
ip = ip.replace('</b> <span>Tastings · dining · weddings</span>', '</b> <span>Provas · refeições · casamentos</span>')
if ip != o: open(S + 'index-pt.html', 'w', encoding='utf-8').write(ip); print('index-pt text pre-rendered')
