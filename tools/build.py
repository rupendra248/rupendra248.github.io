#!/usr/bin/env python3
"""Generate the terminal-style pages. Run inside the website repo."""
import json, re, pathlib, sys
from html import escape

ROOT = pathlib.Path('.')
SCRATCH = pathlib.Path(sys.argv[1])

NAV = [('home', 'index.html'), ('about', 'about.html'), ('research', 'research.html'),
       ('publications', 'publications.html'), ('cv', 'resume.html'), ('skills', 'skills.html'),
       ('contact', 'contact.html')]

SCHOLAR = 'https://scholar.google.com/citations?user=U71yWh8AAAAJ'
ORCID = 'https://orcid.org/0000-0002-2780-7125'
EMAIL = 'roodra248@gmail.com'
POSTDOC = 'FAPESP Postdoctoral Fellow'
INSTITUTE = 'COPPE, Federal University of Rio de Janeiro (UFRJ)'
LOCATION = 'Rio de Janeiro, Brazil'
POSTDOC_RESEARCH = ('At COPPE/UFRJ, I work with Prof. Miguel Elias Mitre Campista on the EcoSustain project. '
                    'We study how low-power sensors can compress data before transmission and how that compression '
                    'affects centralised and federated machine learning.')

def load_pubs():
    """Publications fetched by tools/fetch_pubs.py, merged with the hand-written notes."""
    here = pathlib.Path(__file__).parent
    fetched = json.loads((here / 'publications.json').read_text(encoding='utf-8'))
    extra = json.loads((here / 'pub_notes.json').read_text(encoding='utf-8'))
    notes = {doi.lower(): note for doi, note in extra['notes'].items()}
    hidden = {doi.lower() for doi in extra['hide']}
    pubs = []
    for rec in fetched + extra['manual']:
        doi = rec['doi']
        if doi and doi.lower() in hidden:
            continue
        note = dict(rec, **notes.get(doi.lower(), {})) if doi else rec
        pubs.append(dict(id=note['id'], y=rec['year'], date=rec['date'], v=note.get('label', rec['venue']),
                         t=rec['title'], j=rec['venue'], doi=doi, u='https://doi.org/' + doi if doi else None,
                         type=rec['type'], key=rec['key'], authors=rec['authors'], fields=note.get('bib', {}),
                         cites=rec.get('citations') or 0, cited_on=rec.get('citations_date'),
                         a=note.get('summary') or rec.get('abstract', '')))
    ids = [pub['id'] for pub in pubs]
    assert len(ids) == len(set(ids)), 'duplicate BibTeX keys: %s' % ids
    dois = [pub['doi'].lower() for pub in pubs if pub['doi']]
    assert len(dois) == len(set(dois)), 'duplicate DOI'
    return sorted(pubs, key=lambda pub: pub['date'], reverse=True)


PUBS = load_pubs()
MIN_CITES = 5   # a paper's own count is shown only from this many citations; the total counts all
RES = [
    dict(id='hm-fgl', t='Hybrid 3D localisation', d='A hybrid localisation algorithm combining particle swarm optimisation with factor graph optimisation for three-dimensional wireless sensor network localisation. In development.', tags='PSO, factor graphs, 3D'),
    dict(id='metaheuristics', t='Metaheuristics for localisation', d='Comparative study of metaheuristic optimisers applied to sensor node localisation, covering PSO, SSA, ACO, MVO, CMA-ES and differential evolution.', tags='benchmarking, metaheuristics'),
    dict(id='wifi-rssi', t='WiFi RSSI fingerprinting', d="Indoor positioning from WiFi RSSI fingerprints for assisted-living settings, aimed at elderly and Alzheimer's care.", tags='assisted living, RSSI'),
    dict(id='lorawan-mac', t='MAC-layer traffic classification', d='Machine learning applied to MAC-layer traffic classification in LoRaWAN networks.', tags='LoRaWAN, MAC layer'),
    dict(id='federated-edge', t='Learning on edge clusters', d='Federated learning across Raspberry Pi clusters for Hindi NLP and hate-speech detection, evaluating FedAvg and FedProx under non-IID data.', tags='FedAvg, FedProx, non-IID'),
    dict(id='camera-3d', t='3D indoor localisation with cameras', d='Integrating camera input with radio-based estimation to improve three-dimensional indoor position accuracy.', tags='sensor fusion, computer vision'),
    dict(id='wildfire', t='AI-assisted wildfire detection', d='Continuing the Melghat Tiger Reserve line of work on early wildfire detection using sensing and machine learning.', tags='environmental sensing, Melghat'),
]
# Keep captions with the study they illustrate. Heights refer to the original 1600px images.
WORKS = [
    ('10.1145/3715914', 'work1', [
        (332, 'Successive rounds turn newly located sensors into reference points.'),
        (646, 'A forest sensor network reports a fire to a base station.'),
        (687, 'Outdoor test field with sensor positions marked.')]),
    ('10.1145/3665867', 'work2', [
        (1216, 'Six sensor clusters send data through a common base station.'),
        (899, 'Cluster formation, head selection and data transmission in one round.'),
        (874, 'Sensor prototype with radio, GPS module and Arduino board.')]),
    ('10.13052/jwe1540-9589.2224', 'work4', [
        (720, 'Anchor nodes and an unknown node in the field trial.'),
        (868, 'Some unknown nodes lie outside the radio range of all anchors.'),
        (187, 'Signal strength data passes through a random forest and iterative multilateration.')]),
    ('10.13052/jwe1540-9589.2262', None, []),
    ('10.1007/978-3-031-50385-6_1', None, []),
]


def display_authors(pub):
    return [' '.join(reversed(name.split(', ', 1))) for name in pub['authors']]


def bibtex(pub):
    authors = ' and '.join(pub['authors'])
    return (f"@{pub['type']}{{{pub['id']},\n"
            f"  title = {{{pub['t']}}},\n"
            f"  author = {{{authors}}},\n"
            f"  {pub['key']} = {{{pub['j']}}},\n"
            f"  year = {{{pub['y']}}}"
            + ''.join(f",\n  {key} = {{{value}}}" for key, value in pub['fields'].items())
            + (f",\n  doi = {{{pub['doi']}}}" if pub['doi'] else '')
            + "\n}")


def author_line(pub):
    return ', '.join('<strong>%s</strong>' % escape(name) if name == 'Rupendra Pratap Singh Hada'
                     else escape(name) for name in display_authors(pub))


def venue(pub):
    fields = pub['fields']
    text = pub['j']
    if fields.get('volume'):
        text += ' ' + fields['volume']
    if fields.get('number'):
        text += '(' + fields['number'] + ')'
    if fields.get('pages'):
        text += ', ' + fields['pages'].replace('--', '–')
    return escape(text)


def pub_title(pub):
    """Escaped title, linked to the DOI when there is one."""
    return a(pub['u'], escape(pub['t'])) if pub['u'] else escape(pub['t'])

SOCIALS = [('scholar', SCHOLAR), ('orcid', ORCID), ('github', 'https://github.com/rupendra248'),
           ('linkedin', 'https://www.linkedin.com/in/rupendra-hada/'), ('x', 'https://twitter.com/hadaofficial/'),
           ('telegram', 'https://t.me/roodra248'), ('instagram', 'https://www.instagram.com/hada.official/'),
           ('facebook', 'https://www.facebook.com/roodra186/')]


def a(u, t=None, ext=True):
    r = ' target="_blank" rel="noopener"' if ext else ''
    return '<a href="%s"%s>%s</a>' % (u, r, t or u)


def chips(items):
    return '<div class="chips">' + ''.join('<span>%s</span>' % i for i in items) + '</div>'


def kv(rows):
    return '<dl class="kv">' + ''.join('<dt>%s</dt><dd>%s</dd>' % r for r in rows) + '</dl>'


def p(t, cls=''):
    return '<p%s>%s</p>' % (' class="%s"' % cls if cls else '', t)


def h2(t):
    return '<h2 class="hd">%s</h2>' % t


def h1(t, small=''):
    return '<h1 class="t1">%s%s</h1>' % ('<small>%s</small>' % small if small else '', t)


def lede(t):
    return '<p class="lede">%s</p>' % t


def foot():
    links = ' · '.join(a(u, n) for n, u in SOCIALS)
    return ('<div class="foot"><div>$ ls ~/links</div><div>%s</div>'
            '<div style="margin-top:.6rem">&copy; Rupendra Pratap Singh Hada · Set in IBM Plex · type <span class="a">help</span> for commands</div></div>' % links)


def fig(img, w, h, alt, num, lazy=True):
    return ('<figure><div class="plate"><img src="%s" width="%d" height="%d" decoding="async"%s alt="%s"></div>'
            '<figcaption><span class="fn">Fig. %d</span> &mdash; %s</figcaption></figure>'
            % (img, w, h, ' loading="lazy"' if lazy else '', alt, num, alt))


# ---------- page contents ----------

def home():
    b = ['<header class="profile"><div>' + h1('Rupendra Pratap<br>Singh Hada', 'Dr.') +
         p(f'<strong class="g">{POSTDOC}</strong> · COPPE/UFRJ<br>'
           'Federal University of Rio de Janeiro, Brazil<br>'
           'PhD in Computer Science · IIT Indore, 2025') +
         '</div><img src="assets/img/dpnew.webp" width="800" height="939" alt="Rupendra Pratap Singh Hada"></header>',
         lede('I study how wireless sensors can find their position without GPS, share data on limited battery power and learn together at the edge.'),
         '<p class="actions"><a class="btn" href="publications.html">Publications</a>'
         '<a class="btn" href="research.html">Research</a>'
         '<a class="btn" href="assets/resume/Rupendra_CV.pdf" download>CV (PDF)</a></p>',
         p('%s · %s · <a href="mailto:%s">Email</a>' % (a(SCHOLAR, 'Google Scholar'), a(ORCID, 'ORCID'), EMAIL)),
         h2('Latest publications')]
    for pub in PUBS[:2]:
        b.append(p('<span class="g">%s</span> · %s · %s' % (pub['y'], escape(pub['v']), pub_title(pub))))
    b.extend([p('<a href="publications.html">All %d publications &rarr;</a>' % len(PUBS)),
              h2('Explore a sensor network'),
              '<figure class="simulation"><div class="plate"><canvas id="wsn" role="img" aria-label="Sensor network with a diamond marking the sink"></canvas></div>'
              '<figcaption>Packets travel from sensor to sensor towards the sink ◆. Hover over a sensor or tap it to trace a route. Select an empty spot to add a sensor. Hollow circles have no route to the sink.</figcaption>'
              '<div class="controls"><button type="button" id="pause" class="btn">Pause</button>'
              '<button type="button" id="add-node" class="btn">Add sensor</button>'
              '<button type="button" id="reset" class="btn">Reset</button>'
              '<label>Radio range <input type="range" id="range" min="50" max="150" value="100" step="5"></label>'
              '<output id="network-stats" aria-live="polite"></output></div></figure>',
              h2('Current research'),
              p(POSTDOC_RESEARCH),
              p('<a href="research.html">Projects and field studies &rarr;</a>'),
              foot()])
    return b


def about():
    return [h1('About'),
            lede(f'{POSTDOC} at COPPE/UFRJ, Brazil.'),
            ('<figure class="portrait"><div class="plate"><img src="assets/img/dpnew.webp" width="800" height="939" decoding="async" alt="Rupendra Pratap Singh Hada"></div>'
             '</figure>'),
            h2('Biography'),
            p(POSTDOC_RESEARCH),
            p('I earned my PhD in Computer Science at the Indian Institute of Technology Indore in 2025 under the supervision of Prof. Abhishek Srivastava.'),
            p('My doctoral research addressed GPS-free localisation and energy-efficient routing in wireless sensor networks using machine learning and metaheuristic optimisation, with edge computing and IoT security as allied threads. From May to July 2024 I was a visiting researcher at the Western Norway Research Institute, working on indoor and outdoor localisation and environmental sensing with Prof. Rajendra Akerkar.'),
            p('Before joining COPPE/UFRJ, I taught undergraduate and postgraduate computer science and supervised student projects as an Assistant Professor at IILM University and K.R. Mangalam University in Gurugram, India. I also review for ACM and IEEE venues.'),
            h2('Interests'),
            chips(['Wireless sensor networks', 'Edge computing', 'Machine learning', 'Metaheuristic optimisation', 'Federated learning', 'Linux task scheduling', 'IoT security and blockchain', 'Environmental sensing']),
            h2('Details'),
            kv([('position', POSTDOC),
                ('affiliation', INSTITUTE),
                ('doctorate', 'PhD, Computer Science, IIT Indore, 2021&ndash;2025'),
                ('location', LOCATION),
                ('email', '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)),
                ('profiles', '%s · %s' % (a(SCHOLAR, 'Google Scholar'), a(ORCID, 'ORCID')))]),
            foot()]


def research():
    b = [h1('Research'),
         lede('Localisation without GPS, scheduling on constrained hardware, and learning distributed across small devices.'),
         h2('EcoSustain postdoctoral research'),
         p(POSTDOC_RESEARCH),
         h2('Ongoing projects')]
    for i, r in enumerate(RES):
        b.append('<div class="item"><h3><span class="n">[%d]</span>%s</h3><p>%s</p><p class="d">tags: %s</p></div>' % (i + 1, r['t'], r['d'], r['tags']))
    b.append(h2('Published research'))
    by_doi = {pub['doi']: pub for pub in PUBS}
    number = 1
    for doi, folder, images in WORKS:
        pub = by_doi[doi]
        b.append('<article class="item"><h3>%s</h3><p class="d">%s · %s</p><p>%s</p><p>%s</p></article>'
                 % (pub_title(pub), escape(pub['v']), pub['y'], author_line(pub), escape(pub['a'])))
        if images:
            figures = ''.join(fig(f'assets/img/research/{folder}/{i+1}.webp', 1600, height, caption, number + i)
                              for i, (height, caption) in enumerate(images))
            b.append('<div class="gallery" tabindex="0" role="group" aria-label="Figures for %s">%s</div>'
                     % (escape(pub['t']), figures))
            number += len(images)
    b.append(foot())
    return b


def publications():
    b = [h1('Publications'),
         lede('Research on wireless sensing, edge computing and machine learning.'),
         p('%s · %s' % (a(SCHOLAR, 'Google Scholar'), a(ORCID, 'ORCID')))]
    counted = sorted(pub['cited_on'] for pub in PUBS if pub['cited_on'])
    if counted:
        y, m, d = (int(x) for x in counted[-1].split('-'))
        month = ('January February March April May June July August September October November December').split()[m - 1]
        b.append('<p class="d">%d citations in total, as counted by %s on %d %s %d.</p>'
                 % (sum(pub['cites'] for pub in PUBS), a('https://openalex.org/', 'OpenAlex'), d, month, y))
    b.append(h2(f'{len(PUBS)} peer-reviewed publications'))
    for i, pub in enumerate(PUBS):
        doi = '<p>doi: %s</p>' % a(pub['u'], escape(pub['doi'])) if pub['doi'] else ''
        summary = '<details><summary>Summary</summary><div>%s</div></details>' % escape(pub['a']) if pub['a'] else ''
        cited = ' · cited %d times' % pub['cites'] if pub['cites'] >= MIN_CITES else ''
        b.append('<article class="item"><h3><span class="n">[%d]</span>%s</h3><p class="d">%d · %s%s</p><p>%s</p><p>%s</p>%s%s'
                 '<details><summary>BibTeX</summary><pre>%s</pre></details></article>'
                 % (i + 1, pub_title(pub), pub['y'], 'Journal article' if pub['type'] == 'article' else 'Conference paper', cited, author_line(pub),
                    venue(pub), doi, summary, escape(bibtex(pub))))
    b.append(foot())
    return b


def cv():
    return [h1('Curriculum vitae'),
            lede('Appointments, education, teaching and academic service.'),
            '<p><a class="btn" href="assets/resume/Rupendra_CV.pdf" download>Download PDF</a></p>',
            '<header class="print-only"><div class="cv-name">Rupendra Pratap Singh Hada</div>'
            f'<p><a href="mailto:{EMAIL}">{EMAIL}</a> &nbsp;·&nbsp; <a href="https://rupendra248.github.io/">rupendra248.github.io</a>'
            f' &nbsp;·&nbsp; {a(ORCID, "ORCID")} &nbsp;·&nbsp; {a(SCHOLAR, "Google Scholar")}</p></header>',
            h2('Current appointment'),
            kv([('2026&ndash;present', f'<strong>{POSTDOC}</strong><br>{INSTITUTE}, Brazil<br><span class="d">EcoSustain project · Data compression and machine learning for low-power sensor networks.</span>')]),
            h2('Previous appointments'),
            kv([('2026', '<strong>Assistant Professor</strong><br>School of Computer Science &amp; Engineering, IILM University, Gurugram, IN<br><span class="d">Taught computer science, supervised student projects and studied wireless sensing and distributed learning.</span>'),
                ('2025&ndash;2026', '<strong>Assistant Professor</strong><br>K.R. Mangalam University, Gurugram, IN<br><span class="d">Taught core computer science courses and supervised student projects.</span>'),
                ('Appointed Jul 2025', '<strong>Honorary Research Associate</strong><br>Indian Institute of Technology Indore, IN'),
                ('May&ndash;Jul 2024', '<strong>Visiting PhD Researcher</strong><br>Western Norway Research Institute, Sogndal, NO<br><span class="d">Indoor and outdoor localisation and environmental sensing, under Prof. Rajendra Akerkar.</span>'),
                ('2021&ndash;2025', '<strong>PhD Teaching Assistant</strong><br>Indian Institute of Technology Indore, IN<br><span class="d">Lab sessions, coursework and assessment for Advanced Operating Systems, IoT, and Machine Learning.</span>')]),
            h2('Education'),
            kv([('2021&ndash;2025', '<strong>Doctor of Philosophy, Computer Science</strong><br>Indian Institute of Technology Indore, IN<br><span class="d">GPS-free localisation and energy-efficient routing in wireless sensor networks using machine learning and metaheuristic optimisation, with edge computing and IoT security as allied threads. Supervised by Prof. Abhishek Srivastava.</span>'),
                ('2016&ndash;2019', '<strong>Master of Technology (M.Tech), Computer Science and Engineering</strong><br>Shri G. S. Institute of Technology and Science (SGSITS), Indore, IN'),
                ('2011&ndash;2015', '<strong>Bachelor of Technology, Computer Science and Engineering</strong><br>Rajiv Gandhi Proudyogiki Vishwavidyalaya, Bhopal, IN')]),
            h2('Research interests'),
            p('My postdoctoral research examines how compressing sensor data affects centralised and federated machine learning. I also study GPS-free localisation, energy-efficient sensor networks and task scheduling on edge devices.'),
            h2('Funded projects'),
            kv([('2021&ndash;2025', '<strong>Defries–Bajpai Foundation Research Grant</strong><br>Doctoral research on energy-efficient wireless sensor networks and embedded systems.'),
                ('2023&ndash;2024', '<strong>INTPART DTRF · Research Council of Norway · Grant 309448</strong><br>Research contributor and visiting researcher on localisation and distributed IoT systems.')]),
            '<section class="cv-papers">' + h2('Publications') +
            ''.join('<article><strong>%s</strong><br>%s · %s · %s<br>%s</article>' %
                    (escape(pub['t']), author_line(pub), venue(pub), pub['y'], a(pub['u'], pub['doi']) if pub['doi'] else '')
                    for pub in PUBS) + '</section>',
            h2('Teaching experience'),
            kv([('courses taught', 'Foundation of Data Science (CSE 2575) · Pattern Recognition and Applications · Data Structures · Algorithm Design and Analysis · Introduction to Cloud Computing (CSE 2302)'),
                ('TA, IIT Indore', 'Advanced Operating Systems · Internet of Things · Machine Learning (2021&ndash;2025)')]),
            p('I supervised eight undergraduate and three postgraduate students on research projects.'),
            h2('Academic service'),
            kv([('reviewer', 'ACM Transactions on Internet of Things · IEEE Sensors Journal · Cluster Computing · The Journal of Supercomputing · Wireless Networks · Discover Artificial Intelligence'),
                ('committee', 'ACM SenSys Artifact Evaluation Committee, 2024 and 2025'),
                ('Jul 2026', 'Agentic AI Summer School, IILM University, Gurugram. I designed sessions and coordinated faculty for the programme on 1&ndash;3 July 2026.'),
                ('2023&ndash;2024', 'Departmental events and Symposium 2.0, Computer Science &amp; Engineering, IIT Indore. Coordinated departmental events from July 2023 to December 2024, including Symposium 2.0 in March 2024.')]),
            h2('Technical skills'),
            p('C, C++, Python, MATLAB, Linux, Contiki, Raspberry Pi, Arduino, LoRaWAN, XBee, scikit-learn and federated learning.'),
            foot()]


def skills():
    return [h1('Skills'),
            lede('From kernel-level scheduling through radio hardware to distributed learning.'),
            h2('By the numbers'),
            f'<div class="tally"><div><b>17</b><span>Research &amp; development projects</span></div><div><b>{len(PUBS)}</b><span><a href="publications.html">Peer-reviewed publications</a></span></div><div><b>196</b><span>Hours of mentorship</span></div><div><b>3</b><span>Academic fellowships</span></div></div>',
            h2('Technical'),
            kv([('languages', chips(['C / C++', 'Python', 'Java', 'MATLAB', 'Bash', 'Git', 'LaTeX'])),
                ('systems', chips(['Linux kernel scheduler (CFS)', 'ARM big.LITTLE', 'Embedded Linux', 'Contiki OS / Cooja', 'Asymmetric multicore'])),
                ('networks', chips(['GPS-free node localisation', 'RSSI signal processing', 'LEACH and dynamic cluster routing', 'Multilateration', 'LoRaWAN', 'ZigBee'])),
                ('learning', chips(['Random forest', 'Scikit-learn', 'K-nearest neighbours', 'Support vector regression', 'Federated learning (FedAvg, FedProx)', 'Non-IID settings', 'Web usage mining'])),
                ('hardware', chips(['NVIDIA Jetson Nano', 'Raspberry Pi clusters', 'Software-defined radio', 'USRP', 'LoRaWAN gateways', 'XBee'])),
                ('optimisation', chips(['Particle swarm (PSO)', 'Salp swarm (SSA)', 'Ant colony (ACO)', 'Multi-verse optimiser (MVO)', 'CMA-ES', 'Differential evolution', 'Cuckoo search']))]),
            foot()]


def contact():
    form = ('<form class="contact" action="https://formspree.io/f/xwppwyra" method="POST">'
            '<label class="field"><span>Name</span><input type="text" name="name" required></label>'
            '<label class="field"><span>Email</span><input type="email" name="email" required></label>'
            '<label class="field"><span>Subject</span><input type="text" name="subject" required></label>'
            '<label class="field"><span>Message</span><textarea name="message" rows="6" required></textarea></label>'
            '<div><button class="btn" type="submit">Send message</button></div></form>')
    return [h1('Contact'),
            lede('For research collaborations, student supervision, or academic enquiries.'),
            h2('Details'),
            kv([('email', '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)),
                ('telephone', '<a href="tel:+918770444377">+91 87704 44377</a>'),
                ('position', POSTDOC),
                ('affiliation', INSTITUTE),
                ('location', LOCATION)]),
            h2('Write'),
            form,
            foot()]


PAGES = [('index.html', 'home', 'whoami', home), ('about.html', 'about', 'cat about.md', about),
         ('research.html', 'research', 'cat research.md', research), ('publications.html', 'publications', 'cat publications.md', publications),
         ('resume.html', 'cv', 'cat cv.txt', cv), ('skills.html', 'skills', 'cat skills.json', skills),
         ('contact.html', 'contact', 'cat contact.txt', contact)]

HEAD_SNIPPET = ("<script>(function(){try{var d=document.documentElement,t=localStorage.getItem('th');"
                "if(t!=='green'&&t!=='light')t='amber';d.className='th-'+t;if(localStorage.getItem('crt')==='1')d.classList.add('crt');"
                "var s=JSON.parse(sessionStorage.getItem('seen')||'{}'),p=location.pathname.split('/').pop()||'index.html';"
                "if(!matchMedia('(prefers-reduced-motion: reduce)').matches&&(sessionStorage.getItem('replay')||!s[p])){"
                "d.classList.add('anim')}}"
                "catch(e){document.documentElement.className='th-amber'}})();</script>")


def publication_schema():
    items = []
    for position, pub in enumerate(PUBS, 1):
        authors = [{'@type': 'Person', 'name': name} for name in display_authors(pub)]
        for author, name in zip(authors, pub['authors']):
            if name == 'Hada, Rupendra Pratap Singh':
                author['@id'] = ORCID
        venue_type = 'Periodical' if pub['type'] == 'article' else 'Book'
        item = {'@type': 'ScholarlyArticle', 'name': pub['t'], 'datePublished': str(pub['y'])}
        if pub['doi']:
            item.update(identifier=pub['doi'], url=pub['u'], sameAs=pub['u'])
        item.update(isPartOf={'@type': venue_type, 'name': pub['j']}, author=authors)
        items.append({'@type': 'ListItem', 'position': position, 'item': item})
    return {
        '@context': 'https://schema.org',
        '@type': 'ItemList',
        'name': 'Publications - Dr. Rupendra Pratap Singh Hada',
        'itemListElement': items,
    }


def build_page(fname, key, command, fn):
    src = (ROOT / fname).read_text(encoding='utf-8')
    head = src[:src.index('</head>')]
    head = re.sub(r"<script>\s*\(function \(\) \{\s*try \{\s*var t = localStorage.*?\}\)\(\);\s*</script>", lambda m: HEAD_SNIPPET, head, flags=re.S)
    head = re.sub(r"<script>\(function\(\)\{try\{var d=document\.documentElement.*?</script>", lambda m: HEAD_SNIPPET, head, flags=re.S)
    assert HEAD_SNIPPET in head, fname
    if key == 'publications':
        schema = json.dumps(publication_schema(), ensure_ascii=False, indent=2).replace('<', '\\u003c')
        head = re.sub(r'(<script type="application/ld\+json">).*?(</script>)',
                      lambda match: f'{match[1]}\n{schema}\n  {match[2]}', head, flags=re.S)
    tabs = ''.join('<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == fname else '', name) for name, href in NAV)
    body = ('<body>\n<a class="skip-link" href="#main">Skip to main content</a>\n<div class="win" id="term">\n'
            '  <div class="bar"><span class="dots"><i></i><i></i><i></i></span><span class="ttl" id="ttl">rupendra@home: ~</span>'
            '<button id="thm" type="button" aria-label="Change colour theme">theme</button></div>\n'
            '  <nav class="tabs" aria-label="Primary">%s</nav>\n'
            '  <div id="out">\n'
            '    <div class="ln d" id="login" aria-hidden="true"></div>\n'
            '    <div class="ln cmdline"><span class="ps">rupendra@home:~$</span> <span class="cmd">%s</span></div>\n'
            '    <main id="main" tabindex="-1">\n%s\n    </main>\n'
            '    <div id="live" aria-live="polite"></div>\n'
            '  </div>\n'
            '  <label class="row" id="prompt"><span class="ps" id="ps">rupendra@home:~$</span>'
            '<span class="inwrap"><span class="ghost" id="ghost" aria-hidden="true"></span><input id="in" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Terminal command" placeholder="type a command, or help"></span></label>\n'
            '  <div class="status"><button type="button" id="toggle-prompt" aria-controls="prompt" aria-expanded="false">Terminal</button><span class="sl" aria-hidden="true">&#9679; zsh</span><span class="sm">&rarr; completes · &uarr;&darr; history · / focuses terminal</span><span class="sr"><span id="clock"></span></span></div>\n'
            '</div>\n</body>\n</html>\n') % (tabs, command, '\n'.join('      ' + x for x in fn()))
    (ROOT / fname).write_text(head + '</head>\n\n' + body, encoding='utf-8')


for f, k, c, fn in PAGES:
    build_page(f, k, c, fn)

data = {'role': POSTDOC, 'location': LOCATION, 'pubs': [dict(pub, t=escape(pub['t']), j=escape(pub['j']), a=escape(pub['a']), bib=bibtex(pub)) for pub in PUBS], 'res': [dict(r, tags=r['tags']) for r in RES]}
tpl = (SCRATCH / 'site.js.tpl').read_text(encoding='utf-8')
(ROOT / 'assets/js/site.js').write_text(tpl.replace('/*DATA*/', json.dumps(data, ensure_ascii=False)), encoding='utf-8')
print('built', len(PAGES), 'pages')
