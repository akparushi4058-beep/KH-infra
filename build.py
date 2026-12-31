#!/usr/bin/env python3
"""Generate the product and category pages, sitemap and search data from catalog.json.

Run after editing catalog.json (products, photos, specs) or the shared header/footer in index.html:

    python3 build.py

It rewrites the BUILD: sections inside index.html and writes:
  /<product-slug>/index.html, /<category-slug>/index.html, sitemap.xml, robots.txt, llms.txt
"""
import datetime
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE = 'https://www.khgroupindia.com'
BRAND = 'KH Infra Equipment'
PHONE_1, PHONE_1_LABEL = '+918386055533', '+91 83860 55533'
PHONE_2, PHONE_2_LABEL = '+919414076912', '+91 94140 76912'
WA_NUMBER = '918386055533'
EMAIL = 'kanishk.khgroup@gmail.com'
ADDRESS = {
    'streetAddress': 'H1/2200, RIICO Industrial Area, Ramchandrapura',
    'addressLocality': 'Jaipur', 'addressRegion': 'Rajasthan', 'postalCode': '302022', 'addressCountry': 'IN',
}
MAPS_URL = 'https://maps.app.goo.gl/HFTsFfnXqTJ4pwSG7'
INDIAMART_URL = 'https://www.indiamart.com/kh-infra-equipment/'
TODAY = datetime.date.today().isoformat()

esc = html.escape
LAZY = ' loading="lazy"'
ARROWS = ('<button class="m-arrow prev" type="button" aria-label="Previous photo" hidden>‹</button>'
          '<button class="m-arrow next" type="button" aria-label="Next photo">›</button>'
          '<span class="m-count" id="count"></span>')
catalog = json.loads((ROOT / 'catalog.json').read_text())
CATS = {c['id']: c for c in catalog['categories']}
PRODUCTS = catalog['products']
COMPANY = catalog['company']
index = (ROOT / 'index.html').read_text()


def section(name, text=index):
    m = re.search(rf'<!-- BUILD:{name} -->(.*?)<!-- /BUILD:{name} -->', text, re.S)
    return m.group(1)


def replace_section(text, name, content):
    return re.sub(rf'(<!-- BUILD:{name} -->).*?(<!-- /BUILD:{name} -->)',
                  lambda m: m.group(1) + content + m.group(2), text, flags=re.S)


def absolute(url):
    return url if url.startswith('http') else SITE + url


def ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>'


ORG = {
    '@context': 'https://schema.org', '@type': 'LocalBusiness', '@id': SITE + '/#business',
    'name': BRAND, 'url': SITE + '/', 'logo': SITE + '/img/kh-infra-equipment-logo.png',
    'image': SITE + '/products/gw42-expo.jpg',
    'description': 'Construction machinery manufacturer and supplier in Jaipur since 2009: bar bending and cutting machines, '
                   'monkey cranes and hoists, suspended platforms, concrete mixers and compaction equipment, delivered across India.',
    'foundingDate': COMPANY['founded'],
    'founder': {'@type': 'Person', 'name': COMPANY['founder']['name'], 'jobTitle': COMPANY['founder']['title'],
                'alumniOf': 'NIT Nagpur'},
    'telephone': PHONE_1, 'email': EMAIL,
    'address': {'@type': 'PostalAddress', **ADDRESS},
    'hasMap': MAPS_URL, 'areaServed': 'IN',
    'contactPoint': [{'@type': 'ContactPoint', 'telephone': t, 'contactType': 'sales', 'areaServed': 'IN',
                      'availableLanguage': ['en', 'hi']} for t in (PHONE_1, PHONE_2)],
    'sameAs': [INDIAMART_URL],
}

WA_ICON = re.search(r'<svg viewBox="0 0 32 32" fill="currentColor" width="16" height="16">.*?</svg>', index, re.S).group(0)
PHONE_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" width="16" height="16">'
              '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 20 20 0 0 1-8.6-3 19.5 19.5 0 0 1-6-6 20 20 0 0 1-3.1-8.7A2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.3 1.8.6 2.6a2 2 0 0 1-.5 2.1L8 9.6a16 16 0 0 0 6 6l1.2-1.2a2 2 0 0 1 2.1-.5c.8.3 1.7.5 2.6.6a2 2 0 0 1 1.7 2z"/></svg>')
HEADER, FOOTER = section('HEADER'), section('FOOTER')
FAB = re.search(r'<!-- WHATSAPP FAB -->.*?</a>', index, re.S).group(0)
GA = re.search(r'<!-- Google Analytics \(GA4\) -->.*?</script>\s*<script>.*?</script>', index, re.S).group(0)


def short_client(name):
    return name.split(' (')[0] if name.startswith('L&T') else name


def trust_strip():
    chips = ''.join(f'<span>{esc(short_client(c))}</span>' for c in COMPANY['clients'])
    return (f'<h2>Trusted by leading contractors</h2>'
            f'<div class="trust-names">{chips}</div>'
            f'<p>…and most of the top contractors of Rajasthan, since {COMPANY["founded"]}. <a href="/about/">About us</a></p>')


def trust_line():
    names = ', '.join(short_client(c) for c in COMPANY['clients'][:6])
    return (f'<p class="pd-trust"><b>Trusted by</b> {esc(names)} and top contractors across Rajasthan. '
            f'Manufacturing and servicing machines in Jaipur since {COMPANY["founded"]}. <a href="/about/">About us</a></p>')


def head(title, description, path, image, schema):
    url = SITE + path
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}" />
<link rel="canonical" href="{url}" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(description)}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{url}" />
<meta property="og:image" content="{absolute(image)}" />
<meta property="og:site_name" content="{BRAND}" />
<link rel="icon" href="/favicon.ico" sizes="48x48" />
<link rel="icon" type="image/png" href="/favicon-192.png" sizes="192x192" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
{GA}
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="/styles.css" />
{schema}
<script defer src="/analytics.js"></script>
</head>'''


def crumbs(items):
    """items: [(label, path or None)] → visible breadcrumb + schema"""
    parts = []
    for i, (label, path) in enumerate(items):
        if i:
            parts.append('<span aria-hidden="true">›</span>')
        parts.append(f'<a href="{path}">{esc(label)}</a>' if path else f'<span>{esc(label)}</span>')
    schema = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': label, 'item': SITE + (path or '')}
        for i, (label, path) in enumerate(items) if path is not None or i == len(items) - 1]}
    return f'<nav class="crumbs" aria-label="Breadcrumb">{"".join(parts)}</nav>', schema


def card(p):
    img = p['images'][0]
    return f'''
    <a class="p" href="/{p['slug']}/" data-slug="{p['slug']}">
      <div class="ph">
        <span class="tr">↗</span>
        <img class="fill" src="{img}" alt="" aria-hidden="true" loading="lazy" />
        <img src="{img}" alt="{esc(p['name'])}" loading="lazy" />
      </div>
      <div class="info"><div class="row"><div class="name">{esc(p['name'])}</div></div></div>
    </a>'''


def wa_link(text):
    from urllib.parse import quote
    return f'https://wa.me/{WA_NUMBER}?text={quote(text)}'


def faqs(p):
    name = p['name']
    return [
        (f'What is the price of the {name}?',
         f'The price depends on the model, configuration and delivery location. WhatsApp or call us on {PHONE_1_LABEL} '
         f'and we will share today\'s price.'),
        (f'Do you deliver the {name} outside Jaipur?',
         'Yes. We dispatch the same day from our facility in Jaipur to sites across Rajasthan, including '
         + ', '.join(c['name'] for c in catalog.get('cities', [])) +
         ', and across India. Freight is charged on actuals.'),
        (f'What else is the {name} called?', 'It is also known as ' + ', '.join(p['aliases']) + '.'),
        ('Can I see the machine before buying?',
         'Yes. Visit us at H1/2200, RIICO Industrial Area, Ramchandrapura, Jaipur 302022. Call ahead so we can have the '
         'machine ready, or ask on WhatsApp for photos and videos.'),
    ]


def short_specs(p, n=2):
    return ', '.join(f'{k} {v}' for k, v in list(p['specs'].items())[:n] if '~' not in v)


def delivery_block(p):
    cities = catalog.get('cities', [])
    if not cities:
        return ''
    rows = ('<tr><th>Jaipur</th><td>Our factory, RIICO Ramchandrapura</td><td>Visit us or same-day dispatch</td></tr>'
            + ''.join(f'<tr><th><a href="/{c["slug"]}/">{esc(c["name"])}</a></th><td>~{c["km"]} km from Jaipur</td>'
                      f'<td>Same-day dispatch</td></tr>' for c in cities))
    return (f'<h2>Delivery across Rajasthan</h2>'
            f'<p class="pd-deliv-text">We make the {esc(p["name"])} at our factory in Jaipur and deliver it to sites across '
            f'Rajasthan and India. Freight is charged on actuals. Our technician can visit your site, or guide your operator '
            f'over a video call.</p>'
            f'<table class="pd-deliv">{rows}</table>')


def product_page(p):
    cat = CATS[p['cat']]
    path = f"/{p['slug']}/"
    alias = next((a for a in p['aliases'] if a.isascii() and a.lower() not in p['name'].lower()), '')
    title = f"{p['name']} ({alias}) | {BRAND}, Jaipur" if alias else f"{p['name']} | {BRAND}, Jaipur"
    description = (f"{p['name']}: {short_specs(p)}. {p['desc'].split('. ')[0].rstrip('.')}. "
                   f"Also called {', '.join(a for a in p['aliases'][:3] if a.isascii())}. Delivery across India. "
                   f"Call {PHONE_1_LABEL}.")
    crumb_html, crumb_schema = crumbs([('Home', '/'), (cat['title'], f"/{cat['slug']}/"), (p['name'], None)])
    crumb_schema['itemListElement'][-1]['item'] = SITE + path
    product_schema = {
        '@context': 'https://schema.org', '@type': 'Product', 'name': p['name'], 'url': SITE + path,
        'image': [absolute(i) for i in p['images']], 'description': p['desc'],
        'brand': {'@type': 'Brand', 'name': BRAND}, 'category': cat['title'],
        'seller': {'@id': SITE + '/#business'},
    }
    videos = p.get('videos', [])
    video_schemas = [{
        '@context': 'https://schema.org', '@type': 'VideoObject', 'name': v['title'], 'description': p['desc'],
        'thumbnailUrl': absolute(v['poster']), 'contentUrl': absolute(v['src']), 'uploadDate': v['uploaded'],
    } for v in videos]
    faq_list = faqs(p)
    images = ''.join(
        f'<a href="{img}" target="_blank" rel="noopener"><img src="{img}" alt="{esc(p["name"])} – photo {i + 1}"'
        f'{"" if i == 0 else LAZY} /></a>' for i, img in enumerate(p['images'])) + ''.join(
        f'<video src="{v["src"]}" poster="{v["poster"]}" controls playsinline preload="none" title="{esc(v["title"])}"></video>'
        for v in videos)
    media_count = len(p['images']) + len(videos)
    thumbs = (''.join(f'<button type="button" class="{"on" if i == 0 else ""}" aria-label="Photo {i + 1}">'
                      f'<img src="{img}" alt="" loading="lazy" /></button>' for i, img in enumerate(p['images']))
              + ''.join(f'<button type="button" class="vid" aria-label="Video"><img src="{v["poster"]}" alt="" loading="lazy" /></button>'
                        for v in videos)) if media_count > 1 else ''
    specs = ''.join(f'<dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in p['specs'].items())
    related = [q for q in PRODUCTS if q['cat'] == p['cat'] and q is not p][:4]
    wa = wa_link(f"Hi {BRAND}, I'm interested in the {p['name']}. Please share price and availability.\n{SITE}{path}")
    return f'''{head(title, description, path, p['images'][0], ld(product_schema) + ld(crumb_schema) + ''.join(ld(v) for v in video_schemas))}
<body class="has-sticky-cta">
{HEADER}
<main class="container pd">
  {crumb_html}
  <div class="pd-grid">
    <div class="pd-gallery">
      <div class="pd-stage">
        <div class="pd-track" id="track">{images}</div>
        {ARROWS if media_count > 1 else ''}
      </div>
      <div class="pd-thumbs" id="thumbs">{thumbs}</div>
    </div>
    <div>
      <a class="pd-cat" href="/{cat['slug']}/">{esc(cat['label'])}</a>
      <h1>{esc(p['name'])}</h1>
      <p class="pd-aka"><b>Also known as:</b> {esc(', '.join(p['aliases']))}</p>
      <p class="pd-text">{esc(p['desc'])}</p>
      <h2>Specifications</h2>
      <dl class="pd-specs">{specs}</dl>
      {trust_line()}
      <div class="pd-cta pd-cta-sticky">
        <a class="btn wa" href="{esc(wa)}" target="_blank" rel="noopener">{WA_ICON} WhatsApp</a>
        <a class="btn primary" href="tel:{PHONE_1}">{PHONE_ICON} Call</a>
      </div>
      <h2>Questions</h2>
      <div class="pd-faq">{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq_list)}</div>
      {delivery_block(p)}
    </div>
  </div>
</main>
{f"""<section class="related"><div class="container">
  <h2>More {esc(cat['label'].lower())} machines</h2>
  <div class="grid">{''.join(card(q) for q in related)}</div>
</div></section>""" if related else ''}
{FOOTER}
{FAB}
<script>
// Gallery: arrows and thumbnails jump between photos, and follow the photo when swiping
const track = document.getElementById('track'), thumbs = [...document.querySelectorAll('#thumbs button')];
const prev = document.querySelector('.m-arrow.prev'), next = document.querySelector('.m-arrow.next'), count = document.getElementById('count');
const n = track.children.length, at = () => Math.round(track.scrollLeft / track.clientWidth);
const goTo = i => track.scrollTo({{ left: i * track.clientWidth, behavior: 'smooth' }});
thumbs.forEach((b, i) => b.addEventListener('click', () => goTo(i)));
prev && prev.addEventListener('click', () => goTo(at() - 1));
next && next.addEventListener('click', () => goTo(at() + 1));
function sync() {{
  const i = at();
  thumbs.forEach((b, k) => b.classList.toggle('on', k === i));
  if (prev) {{ prev.hidden = i === 0; next.hidden = i === n - 1; count.textContent = `${{i + 1}} / ${{n}}`; }}
}}
track.addEventListener('scroll', () => {{ track.querySelectorAll('video').forEach(v => v.pause()); requestAnimationFrame(sync); }}, {{ passive: true }});
sync();
</script>
</body>
</html>
'''


def category_page(c):
    items = [p for p in PRODUCTS if p['cat'] == c['id']]
    path = f"/{c['slug']}/"
    title = f"{c['title']} in Jaipur | {BRAND}"
    description = f"{c['intro']} {len(items)} models. Delivery across India. Call {PHONE_1_LABEL}."
    crumb_html, crumb_schema = crumbs([('Home', '/'), (c['title'], None)])
    crumb_schema['itemListElement'][-1]['item'] = SITE + path
    list_schema = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': c['title'],
                   'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': f"{SITE}/{p['slug']}/",
                                        'name': p['name']} for i, p in enumerate(items)]}
    others = ''.join(f'<a href="/{o["slug"]}/">{esc(o["title"])}</a>' for o in catalog['categories'] if o is not c)
    return f'''{head(title, description, path, c['icon'], ld(list_schema) + ld(crumb_schema))}
<body>
{HEADER}
<main class="container cat-page">
  {crumb_html}
  <h1>{esc(c['title'])}</h1>
  <p class="intro-text">{esc(c['intro'])}</p>
  <p class="aka">Also searched as: {esc(', '.join(c['aliases']))}</p>
  <div class="grid">{''.join(card(p) for p in items)}</div>
  <div class="cat-links">{others}</div>
</main>
<section class="about" style="padding: 40px 0 0"><div class="container">
  <p>Need a price or delivery date? WhatsApp or call <a href="tel:{PHONE_1}">{PHONE_1_LABEL}</a> or
  <a href="tel:{PHONE_2}">{PHONE_2_LABEL}</a>. We deliver across India from Jaipur.</p>
</div></section>
{FOOTER}
{FAB}
</body>
</html>
'''


def about_page():
    c, f = COMPANY, COMPANY['founder']
    path = '/about/'
    years = datetime.date.today().year - int(c['founded'])
    title = f'About Us | {BRAND}, Jaipur – Since {c["founded"]}'
    description = (f'{BRAND} has manufactured, supplied and serviced construction machinery in Jaipur since {c["founded"]}. '
                   f'Founded by {f["name"]}, {f["education"]}. Trusted by L&T and top contractors of Rajasthan.')
    crumb_html, crumb_schema = crumbs([('Home', '/'), ('About us', None)])
    crumb_schema['itemListElement'][-1]['item'] = SITE + path
    about_schema = {'@context': 'https://schema.org', '@type': 'AboutPage', 'url': SITE + path, 'name': title,
                    'about': {'@id': SITE + '/#business'}}
    cats = ', '.join(f'<a href="/{x["slug"]}/">{esc(x["title"].lower())}</a>' for x in catalog['categories'][:5])
    expos = ', '.join(f'{esc(e["name"])} ({esc(e["city"])})' for e in c['expos'])
    return f'''{head(title, description, path, '/products/gw42-expo.jpg', ld(about_schema) + ld(crumb_schema))}
<body>
{HEADER}
<main class="container about-page">
  {crumb_html}
  <h1>About {BRAND}</h1>
  <p class="lead">Since {c["founded"]}, {BRAND} has manufactured, supplied, assembled, customised and serviced construction
  machinery from our facility in RIICO Industrial Area, Ramchandrapura, Jaipur. Most of Rajasthan's top contractors are our
  regular customers, and we deliver machines to sites across India.</p>
  <div class="facts">
    <div><b>{c["founded"]}</b><span>Established in Jaipur</span></div>
    <div><b>{years}+ yrs</b><span>Building and servicing machines</span></div>
    <div><b>30+ yrs</b><span>Founder's industry experience</span></div>
  </div>

  <h2>Trusted by leading contractors</h2>
  <ul class="clients">{''.join(f'<li>{esc(x)}</li>' for x in c['clients'])}</ul>
  <p>…and most of the top contractors of Rajasthan, who buy from us again and again.</p>

  <h2>What we do</h2>
  <ul class="svc">{''.join(f'<li>{esc(x)}</li>' for x in c['services'])}</ul>
  <p>We build machines to suit each customer's site and job, and look after them after delivery. Our range covers {cats}
  and more. <a href="/#catalog">See all machines</a>.</p>

  <h2>Our founder</h2>
  <div class="founder">
    <div class="av">{''.join(w[0] for w in f["name"].split())}</div>
    <div><b>{esc(f["name"])}</b><p>{esc(f["title"])} · {esc(f["education"])} · {esc(f["experience"])}</p></div>
  </div>

  <h2>Exhibitions</h2>
  <p>You can meet us at construction and industry exhibitions in Jaipur, including {expos}.</p>

  <h2>Visit or contact us</h2>
  <p>H1/2200, RIICO Industrial Area, Ramchandrapura, Jaipur, Rajasthan 302022.<br />
  Call or WhatsApp <a href="tel:{PHONE_1}">{PHONE_1_LABEL}</a> or <a href="tel:{PHONE_2}">{PHONE_2_LABEL}</a> ·
  <a href="mailto:{EMAIL}">{EMAIL}</a> · <a href="{MAPS_URL}" target="_blank" rel="noopener">Get directions</a></p>
</main>
{FOOTER}
{FAB}
</body>
</html>
'''


CITIES = catalog.get('cities', [])
BY_SLUG = {p['slug']: p for p in PRODUCTS}


def city_faqs(ct):
    city = ct['name']
    return [
        (f'Do you deliver construction machines to {city}?',
         f'Yes. We deliver every machine in our range to {city}, from bar bending and cutting machines to monkey hoists, '
         f'suspended platforms, concrete mixers and compactors.'),
        (f'How fast can a machine be dispatched to {city}?',
         f'Machines in stock are dispatched from our Jaipur facility the same day you confirm the order. {city} is about '
         f'{ct["km"]} km from Jaipur by road; we confirm the expected arrival date when we book the transport.'),
        (f'What are the freight charges to {city}?',
         'Freight is charged on actuals, depending on the machine, its weight and the transporter. We share the freight '
         'amount with the quotation, before you pay.'),
        (f'Who installs and services the machine in {city}?',
         f'We can send our technician from Jaipur to your site in {city} for installation, training or repairs. For quicker '
         f'help we also guide your operator over a video call.'),
        (f'What is the price of a machine delivered to {city}?',
         f'Prices depend on the model and configuration, plus freight to {city}. WhatsApp or call {PHONE_1_LABEL} '
         f'and we will share today\'s price with the freight amount.'),
    ]


def city_page(ct):
    city, path = ct['name'], f"/{ct['slug']}/"
    title = f'Construction Machinery in {city} – Bar Bending Machine, Monkey Hoist, Mixer | {BRAND}'
    description = (f'Bar bending and cutting machines, monkey hoists, suspended platforms, concrete mixers and compactors '
                   f'delivered to {city}. Same-day dispatch from Jaipur, technician visits and video-call support. '
                   f'Call {PHONE_1_LABEL}.')
    crumb_html, crumb_schema = crumbs([('Home', '/'), (f'Delivery to {city}', None)])
    crumb_schema['itemListElement'][-1]['item'] = SITE + path
    faq_list = city_faqs(ct)
    service_schema = {
        '@context': 'https://schema.org', '@type': 'Service', 'name': f'Construction machinery supply in {city}',
        'serviceType': 'Construction machinery supply, delivery and service', 'url': SITE + path,
        'provider': {'@id': SITE + '/#business'},
        'areaServed': {'@type': 'City', 'name': city,
                       'containedInPlace': {'@type': 'State', 'name': 'Rajasthan'}},
    }
    faq_schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq_list]}
    picks = [BY_SLUG[s] for s in ct['picks']]
    groups = ''.join(
        f'<h3><a href="/{c["slug"]}/">{esc(c["title"])}</a></h3>'
        f'<div class="grid">{"".join(card(p) for p in PRODUCTS if p["cat"] == c["id"])}</div>'
        for c in catalog['categories'] if any(p['cat'] == c['id'] for p in PRODUCTS))
    others = ''.join(f'<a href="/{o["slug"]}/">{esc(o["name"])}</a>' for o in CITIES if o is not ct)
    wa = wa_link(f"Hi {BRAND}, I need a machine delivered to {city}. Please share price, freight and availability.\n{SITE}{path}")
    return f'''{head(title, description, path, picks[0]['images'][0], ld(service_schema) + ld(faq_schema) + ld(crumb_schema))}
<body class="has-sticky-cta">
{HEADER}
<main class="container about-page city-page">
  {crumb_html}
  <h1>Construction machinery delivered to {esc(city)}</h1>
  <p class="lead">{BRAND} supplies contractors in {esc(city)} ({ct['hindi']}) with bar bending and cutting machines, monkey
  hoists, suspended platforms, concrete mixers, compactors and every other machine we make, dispatched from our
  facility in Jaipur. More than 10 contractors in {esc(city)} already work with our machines.</p>
  <div class="facts">
    <div><b>Same day</b><span>Dispatch from Jaipur</span></div>
    <div><b>~{ct['km']} km</b><span>Jaipur to {esc(city)} by road</span></div>
    <div><b>10+</b><span>Contractors in {esc(city)}</span></div>
  </div>
  <div class="pd-cta pd-cta-sticky city-cta">
    <a class="btn wa" href="{esc(wa)}" target="_blank" rel="noopener">{WA_ICON} WhatsApp for {esc(city)} price</a>
    <a class="btn primary" href="tel:{PHONE_1}">{PHONE_ICON} Call</a>
  </div>

  <h2>Machines for {esc(city)} sites</h2>
  <p>{esc(ct['work'])} {esc(ct['fit'])}</p>
  <div class="grid">{''.join(card(p) for p in picks)}</div>

  <h2>How delivery to {esc(city)} works</h2>
  <ol class="steps">
    <li><b>Tell us the machine and your site.</b> WhatsApp or call with the model and your site location in or around {esc(city)}.</li>
    <li><b>Get the price with freight.</b> We quote the machine price and the freight to your site. Freight is charged on actuals.</li>
    <li><b>Same-day dispatch.</b> Once you confirm, machines in stock leave our Jaipur facility the same day, and we share the transport details.</li>
    <li><b>Installation and training.</b> Our technician can come from Jaipur to your {esc(city)} site, or guide your operator over a video call.</li>
  </ol>

  <h2>Service and spares in {esc(city)}</h2>
  <p>We make and assemble our machines in Jaipur, so spares and know-how come straight from the factory. If a machine
  needs attention, we first troubleshoot with your operator over a video call; if it needs hands on, we send a
  technician to your site in {esc(city)}.</p>

  <h2>Every machine we deliver to {esc(city)}</h2>
  {groups}

  <h2>Questions from {esc(city)} contractors</h2>
  <div class="pd-faq">{''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq_list)}</div>

  <h2>We also deliver to</h2>
  <div class="cat-links">{others}<a href="/#catalog">Across India</a></div>
</main>
{FOOTER}
{FAB}
</body>
</html>
'''


def footer_cities():
    links = ''.join(f'<a href="/{c["slug"]}/">{esc(c["name"])}</a>' for c in CITIES)
    return f'\n      <div>\n        <h4>We deliver to</h4>\n        {links}\n      </div>' if CITIES else ''


def build():
    # Homepage: inline the catalogue data, render cards and categories for search engines, add business schema
    cats_html = ''.join(
        f'<a class="cat-item{" on" if c["id"] == "all" else ""}" href="{"/" + c["slug"] + "/" if c.get("slug") else "/#catalog"}" '
        f'data-cat="{c["id"]}"><span class="ic{" photo" if c.get("photo") else ""}"><img src="{c["icon"]}" alt="" loading="lazy" /></span>'
        f'<span class="lb">{esc(c["label"])}</span></a>'
        for c in [{'id': 'all', 'label': 'All', 'icon': '/favicon-192.png'}] + catalog['categories'])
    data = json.dumps(catalog, ensure_ascii=False).replace('</', '<\\/')
    website = {'@context': 'https://schema.org', '@type': 'WebSite', 'name': BRAND, 'url': SITE + '/'}
    global FOOTER
    FOOTER = replace_section(FOOTER, 'CITIES', footer_cities())
    out = replace_section(index, 'CITIES', footer_cities())
    out = replace_section(out, 'SCHEMA', ld(ORG) + ld(website))
    out = replace_section(out, 'TRUST', trust_strip())
    out = replace_section(out, 'CATS', cats_html)
    out = replace_section(out, 'GRID', ''.join(card(p) for p in PRODUCTS))
    out = replace_section(out, 'DATA', f'<script id="catalog-data" type="application/json">{data}</script>')
    (ROOT / 'index.html').write_text(out)

    for p in PRODUCTS:
        (ROOT / p['slug']).mkdir(exist_ok=True)
        (ROOT / p['slug'] / 'index.html').write_text(product_page(p))
    for c in catalog['categories']:
        (ROOT / c['slug']).mkdir(exist_ok=True)
        (ROOT / c['slug'] / 'index.html').write_text(category_page(c))

    for ct in CITIES:
        (ROOT / ct['slug']).mkdir(exist_ok=True)
        (ROOT / ct['slug'] / 'index.html').write_text(city_page(ct))

    (ROOT / 'about').mkdir(exist_ok=True)
    (ROOT / 'about' / 'index.html').write_text(about_page())

    urls = (['/', '/about/'] + [f"/{c['slug']}/" for c in catalog['categories']] + [f"/{p['slug']}/" for p in PRODUCTS]
            + [f"/{c['slug']}/" for c in CITIES])
    (ROOT / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    (ROOT / 'robots.txt').write_text(
        '# Search engines and AI assistants are welcome to read this site\n'
        'User-agent: *\nAllow: /\n\n'
        'User-agent: Googlebot\nAllow: /\n\nUser-agent: Bingbot\nAllow: /\n\n'
        'User-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: ChatGPT-User\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n\n'
        f'Sitemap: {SITE}/sitemap.xml\n')
    lines = [f'# {BRAND}', '',
             f'> Construction machinery manufacturer and supplier in Jaipur, Rajasthan, India, since {COMPANY["founded"]}. '
             f'Manufactures, supplies, assembles, customises and services machines. Founded by {COMPANY["founder"]["name"]} '
             f'({COMPANY["founder"]["education"]}, {COMPANY["founder"]["experience"]}). '
             f'Customers include {", ".join(COMPANY["clients"])} and most top contractors of Rajasthan. Delivers across India. '
             f'Phone/WhatsApp {PHONE_1_LABEL}, {PHONE_2_LABEL}. Email {EMAIL}. '
             f'Address: {ADDRESS["streetAddress"]}, Jaipur, Rajasthan {ADDRESS["postalCode"]}.', '']
    for c in catalog['categories']:
        lines += [f"## {c['title']}", '']
        lines += [f"- [{p['name']}]({SITE}/{p['slug']}/): {p['desc']} Also known as: {', '.join(p['aliases'])}."
                  for p in PRODUCTS if p['cat'] == c['id']]
        lines.append('')
    if CITIES:
        lines += ['## Delivery cities', '']
        lines += [f"- [{c['name']}]({SITE}/{c['slug']}/): Same-day dispatch from Jaipur (about {c['km']} km by road), "
                  f"freight on actuals, technician visits and video-call support. 10+ contractors in {c['name']} use our machines."
                  for c in CITIES]
        lines.append('')
    (ROOT / 'llms.txt').write_text('\n'.join(lines))
    print(f'Built {len(PRODUCTS)} product pages, {len(catalog["categories"])} category pages, {len(CITIES)} city pages, '
          f'{len(urls)} URLs in sitemap.')


if __name__ == '__main__':
    build()
