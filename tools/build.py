#!/usr/bin/env python3
"""Generate the terminal-style pages. Run inside the website repo."""
import json, re, pathlib, sys

ROOT = pathlib.Path('.')
SCRATCH = pathlib.Path(sys.argv[1])

NAV = [('home', 'index.html'), ('about', 'about.html'), ('research', 'research.html'),
       ('publications', 'publications.html'), ('cv', 'resume.html'), ('skills', 'skills.html'),
       ('contact', 'contact.html')]

SCHOLAR = 'https://scholar.google.com/citations?user=U71yWh8AAAAJ'
ORCID = 'https://orcid.org/0000-0002-2780-7125'
EMAIL = 'roodra248@gmail.com'

PUBS = [
    dict(id='hada2025hybrid', y=2025, v='ACM TOSN', t='A Hybrid Approach for Localisation of Sensor Nodes in Remote Locations',
         j='ACM Transactions on Sensor Networks', doi='10.1145/3715914', u='https://doi.org/10.1145/3715914', type='article', key='journal',
         a='Accurate localisation of nodes in a wireless sensor network (WSN) is imperative for several important applications. In this paper, we propose a hybrid technique for node localisation in large WSN deployments coupling Random Forest machine learning and multilateration.'),
    dict(id='hada2024dynamic', y=2024, v='ACM TECS', t='Dynamic Cluster Head Selection in Wireless Sensor Networks',
         j='ACM Transactions on Embedded Computing Systems', doi='10.1145/3696452', u='https://doi.org/10.1145/3696452', type='article', key='journal',
         a='Dynamic cluster head selection algorithm designed for resource-constrained sensor networks to optimize residual energy utilization and extend network longevity.'),
    dict(id='hada2023priority', y=2023, v='IEEE ICAC3N', t='Priority Aware Task Scheduling Algorithm for Asymmetric Multi-Core Edge Processors',
         j='IEEE International Conference on Advances in Computing, Communication Control and Networking', doi='10.1109/ICAC3N60023.2023.10541334',
         u='https://doi.org/10.1109/ICAC3N60023.2023.10541334', type='inproceedings', key='booktitle',
         a='Priority aware scheduler for asymmetric multi-core edge processors in Linux, matching task priority with core computing performance for high-priority latency reduction.'),
]
RES = [
    dict(id='hm-fgl', t='Hybrid 3D localisation', d='A hybrid localisation algorithm combining particle swarm optimisation with factor graph optimisation for three-dimensional wireless sensor network localisation. In development.', tags='PSO, factor graphs, 3D'),
    dict(id='metaheuristics', t='Metaheuristics for localisation', d='Comparative study of metaheuristic optimisers applied to sensor node localisation, covering PSO, SSA, ACO, MVO, CMA-ES and differential evolution.', tags='benchmarking, metaheuristics'),
    dict(id='wifi-rssi', t='WiFi RSSI fingerprinting', d="Indoor positioning from WiFi RSSI fingerprints for assisted-living settings, aimed at elderly and Alzheimer's care.", tags='assisted living, RSSI'),
    dict(id='lorawan-mac', t='MAC-layer traffic classification', d='Machine learning applied to MAC-layer traffic classification in LoRaWAN networks.', tags='LoRaWAN, MAC layer'),
    dict(id='federated-edge', t='Learning on edge clusters', d='Federated learning across Raspberry Pi clusters for Hindi NLP and hate-speech detection, evaluating FedAvg and FedProx under non-IID data.', tags='FedAvg, FedProx, non-IID'),
    dict(id='camera-3d', t='3D indoor localisation with cameras', d='Integrating camera input with radio-based estimation to improve three-dimensional indoor position accuracy.', tags='sensor fusion, computer vision'),
    dict(id='wildfire', t='AI-assisted wildfire detection', d='Continuing the Melghat Tiger Reserve line of work on early wildfire detection using sensing and machine learning.', tags='environmental sensing, Melghat'),
]
WORKS = [
    dict(meta='ACM TECS 2024', t='Dynamic cluster head selection in wireless sensor networks',
         paras=[('Objective', 'Improve energy efficiency and network lifetime in wireless sensor networks through a dynamic cluster head selection algorithm driven by residual energy, distance and node density.'),
                ('Contribution', 'An adaptive cluster head rotation strategy that reduces energy drain over continuous sensing rounds, evaluated across large-scale simulated topologies.'),
                ('Result', 'Extends network longevity by more than 24% against traditional LEACH protocols and mitigates premature node failure.')],
         with_='With Prof. Abhishek Srivastava, IIT Indore', dir='work1',
         figs=[(1, 332, 'Iterative localisation across deployment rounds.'), (2, 646, 'Network topology and cluster formation.'), (3, 687, 'Field deployment site, annotated.')], fig0=1),
    dict(meta='Linux · Edge', t='Task scheduling for asymmetric multi-core edge processors',
         paras=[('Objective', 'Optimise task allocation in Linux on asymmetric multi-core edge devices such as big.LITTLE architectures, matching task priority to core performance.'),
                ('Contribution', 'A priority-aware task dispatch mechanism resolving sub-optimal Linux CFS assignment on heterogeneous cores.'),
                ('Result', 'Up to 16% reduction in task execution time for critical real-time edge workloads.')],
         with_='With Prof. Abhishek Srivastava, IIT Indore', dir='work2',
         figs=[(1, 1216, 'Cluster architecture and base station topology.'), (2, 899, 'Scheduling behaviour across heterogeneous cores.'), (3, 874, 'Prototype hardware: XBee, GPS and Arduino testbed.')], fig0=4),
    dict(meta='ACM TOSN 2025', t='A hybrid approach for localisation of sensor nodes in remote locations',
         paras=[('Objective', 'Estimate node positions accurately in large-scale remote WSN deployments without GPS receivers.'),
                ('Method', 'Loosely couples random forest machine learning with multilateration over RSSI signals, achieving both high initial accuracy and iterative multi-hop coverage.'),
                ('Validation', 'Demonstrated on simulated datasets and prototyped on physical sensor hardware.')],
         with_='With Uttkarsh Aggarwal and Prof. Abhishek Srivastava', dir='work4',
         figs=[(1, 720, 'Localisation error across node densities.'), (2, 868, 'Multilateration geometry over a multi-hop network.'), (3, 187, 'Two-phase pipeline: random forest, then iterative multilateration.')], fig0=7),
]
BIB_IND = lambda p: ("@%s{%s,\n  title = {%s},\n  author = {Hada, Rupendra Pratap Singh and Srivastava, Abhishek},\n  %s = {%s},\n  year = {%d}\n}"
                     % (p['type'], p['id'], p['t'], p['key'], p['j'], p['y']))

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
            '<div style="margin-top:.6rem">&copy; Rupendra Pratap Singh Hada · Set in IBM Plex Mono · type <span class="a">help</span> for commands</div></div>' % links)


def fig(img, w, h, alt, num, lazy=True):
    return ('<figure><div class="plate"><img src="%s" width="%d" height="%d" decoding="async"%s alt="%s"></div>'
            '<figcaption><span class="fn">Fig. %d</span> &mdash; %s</figcaption></figure>'
            % (img, w, h, ' loading="lazy"' if lazy else '', alt, num, alt))


# ---------- page contents ----------

def home():
    b = [h1('Rupendra Pratap<br>Singh Hada', 'Dr.'),
         p('<strong>Assistant Professor</strong>, School of Computer Science and Engineering, IILM University, Gurugram.<br>'
           'PhD in Computer Science, Indian Institute of Technology Indore, 2021&ndash;2025.<br>'
           '<span class="g">Next:</span> postdoctoral researcher, UFRJ, Brazil.'),
         '<p><a class="btn" href="research.html">Research</a> <a class="btn" href="publications.html">Publications</a> '
         '<a class="btn" href="assets/resume/Rupendra_CV.pdf" download>Curriculum vitae (PDF)</a></p>',
         ('<div class="hero"><pre class="art logo" aria-hidden="true">  ____  _   _\n |  _ \\| | | |\n | |_) | |_| |\n |  _ &lt;|  _  |\n |_| \\_\\_| |_|</pre>'
          '<dl class="kv"><dt>role</dt><dd>Assistant Professor, IILM University</dd><dt>next</dt><dd>Postdoc, UFRJ, Brazil</dd><dt>degree</dt><dd>PhD, IIT Indore, 2025</dd><dt>focus</dt><dd>WSN, edge ML, scheduling</dd><dt>kernel</dt><dd>Linux CFS, big.LITTLE</dd><dt>location</dt><dd>Gurugram, India</dd></dl></div>'),
         h2('Statement'),
         lede('I work on wireless sensor networks that have to function without GPS, without mains power, and without much compute &mdash; and on the scheduling and learning systems that make constrained hardware useful.'),
         p('My doctoral research addressed GPS-free localisation and energy-efficient routing in wireless sensor networks using machine learning and metaheuristic optimisation, with edge computing and IoT security as allied threads. Current work extends this to three-dimensional indoor localisation, metaheuristic optimisers, and federated learning across small edge clusters.'),
         p('%s · %s · %s' % (a(SCHOLAR, 'Google Scholar'), a(ORCID, 'ORCID'), '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL))),
         h2('Simulation'),
         ('<figure><div class="plate"><canvas id="wsn" role="img" aria-label="Live simulation of a wireless sensor network: nodes link to neighbours within radio range and packets hop node to node towards a sink."></canvas></div>'
          '<figcaption><span class="fn">Fig. 1</span> &mdash; A live sensor field, the kind of network my research works on. Packets hop node to node towards the sink &#9670;. Hover a node to trace its route; click anywhere to deploy a new node. Hollow nodes are out of radio range.</figcaption></figure>'),
         h2('Research areas'),
         ('<div class="item"><h3><span class="n">[1]</span>Edge AI &amp; embedded systems</h3><p>Intelligent task scheduling for asymmetric multicore edge processors in Linux, reducing execution time by up to 16% for high-priority workloads.</p><p class="d">Linux kernel · Edge AI · Multicore</p></div>'),
         ('<div class="item"><h3><span class="n">[2]</span>GPS-free localisation</h3><p>Hybrid machine learning and multilateration techniques for node localisation in remote, resource-constrained sensor deployments.</p><p class="d">Localisation · Random forest · RSSI</p></div>'),
         ('<div class="item"><h3><span class="n">[3]</span>Sustainable sensor systems</h3><p>Collaborative research with the Western Norway Research Institute on real-time environmental monitoring and sustainable IoT deployments.</p><p class="d">Environmental IoT · Western Norway</p></div>'),
         h2('Selected publications')]
    for i, pub in enumerate(PUBS[:3]):
        b.append('<div class="item"><h3><span class="n">[%d]</span>%s</h3><p class="d">%d · %s</p><p>%s</p></div>'
                 % (i + 1, a(pub['u'], pub['t']), pub['y'], pub['v'], pub['j']))
    b.append(p('<a href="publications.html">All publications &rarr;</a>'))
    b.append(foot())
    return b


def about():
    return [h1('About'),
            lede('Researcher and teacher in wireless sensing, edge computing and applied machine learning.'),
            ('<figure class="portrait"><div class="plate"><img src="assets/img/dpnew.webp" width="800" height="939" decoding="async" alt="Rupendra Pratap Singh Hada"></div>'
             '<figcaption>portrait.webp</figcaption></figure>'),
            h2('Biography'),
            p('I am an Assistant Professor in the School of Computer Science and Engineering at IILM University, Gurugram, and will shortly join the Federal University of Rio de Janeiro (UFRJ), Brazil, as a postdoctoral researcher. I hold a PhD in Computer Science from the Indian Institute of Technology Indore, awarded for work spanning 2021 to 2025 under the supervision of Prof. Abhishek Srivastava.'),
            p('My doctoral research addressed GPS-free localisation and energy-efficient routing in wireless sensor networks using machine learning and metaheuristic optimisation, with edge computing and IoT security as allied threads. From May to July 2024 I was a visiting researcher at the Western Norway Research Institute, working on indoor and outdoor localisation and environmental sensing with Prof. Rajendra Akerkar.'),
            p('Alongside research I teach undergraduate and postgraduate computer science, supervise student projects, and review for ACM and IEEE venues.'),
            h2('Interests'),
            chips(['Wireless sensor networks', 'Edge computing', 'Machine learning', 'Metaheuristic optimisation', 'Federated learning', 'Linux task scheduling', 'IoT security and blockchain', 'Environmental sensing']),
            h2('Details'),
            kv([('position', 'Assistant Professor, School of CSE, IILM University'),
                ('upcoming', 'Postdoctoral researcher, UFRJ, Brazil'),
                ('doctorate', 'PhD, Computer Science, IIT Indore, 2021&ndash;2025'),
                ('location', 'Gurugram, Haryana, India'),
                ('email', '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)),
                ('profiles', '%s · %s' % (a(SCHOLAR, 'Google Scholar'), a(ORCID, 'ORCID')))]),
            foot()]


def research():
    b = [h1('Research'),
         lede('Localisation without GPS, scheduling on constrained hardware, and learning distributed across small devices.'),
         h2('Ongoing')]
    for i, r in enumerate(RES):
        b.append('<div class="item"><h3><span class="n">[%d]</span>%s</h3><p>%s</p><p class="d">tags: %s</p></div>' % (i + 1, r['t'], r['d'], r['tags']))
    b.append(h2('Doctoral'))
    for w in WORKS:
        b.append('<div class="item"><p class="d" style="padding-left:0">%s</p><h3>%s</h3>%s<p class="d">%s</p></div>'
                 % (w['meta'], w['t'], ''.join('<p><strong>%s.</strong> %s</p>' % x for x in w['paras']), w['with_']))
        figs = ''.join('<figure><div class="plate"><img src="assets/img/research/%s/%d.webp" width="1600" height="%d" decoding="async" loading="lazy" alt="%s"></div>'
                       '<figcaption><span class="fn">Fig. %d</span> &mdash; %s</figcaption></figure>'
                       % (w['dir'], i + 1, h, c, w['fig0'] + i, c) for i, (n, h, c) in enumerate(w['figs']))
        b.append('<div class="gallery" tabindex="0" role="group" aria-label="Figures for %s">%s</div>' % (w['t'], figs))
    b.append(foot())
    return b


def publications():
    b = [h1('Publications'),
         lede('Peer-reviewed work in ACM transactions and IEEE conferences.'),
         p('%s · %s' % (a(SCHOLAR, 'Google Scholar'), a(ORCID, 'ORCID'))),
         h2('Peer reviewed')]
    for i, pub in enumerate(PUBS):
        b.append('<article class="item"><h3><span class="n">[%d]</span>%s</h3><p class="d">%d · %s</p><p>R. P. S. Hada, A. Srivastava</p><p>%s</p><p>doi: %s</p>'
                 '<details><summary>abstract</summary><div>%s</div></details>'
                 '<details><summary>bibtex</summary><pre>%s</pre></details></article>'
                 % (i + 1, a(pub['u'], pub['t']), pub['y'], pub['v'], pub['j'], a(pub['u'], pub['doi']), pub['a'], BIB_IND(pub)))
    b.append(foot())
    return b


def cv():
    return [h1('Curriculum vitae'),
            lede('Appointments, education, teaching and academic service.'),
            '<p><a class="btn" href="assets/resume/Rupendra_CV.pdf" download>Download PDF</a></p>',
            h2('Appointments'),
            kv([('upcoming', 'Postdoctoral researcher, UFRJ, Brazil'),
                ('Apr 2026&ndash;', '<strong>Assistant Professor</strong><br>School of Computer Science &amp; Engineering, IILM University, Gurugram, IN<br><span class="d">Undergraduate and postgraduate teaching, student project supervision, and research in wireless sensing and distributed learning.</span>'),
                ('2025&ndash;2026', '<strong>Assistant Professor</strong><br>K.R. Mangalam University, Gurugram, IN<br><span class="d">Taught core computer science courses and supervised student projects. July 2025 to April 2026.</span>'),
                ('May&ndash;Jul 2024', '<strong>Visiting PhD Researcher</strong><br>Western Norway Research Institute, Sogndal, NO<br><span class="d">Indoor and outdoor localisation and environmental sensing, under Prof. Rajendra Akerkar.</span>'),
                ('2021&ndash;2025', '<strong>PhD Teaching Assistant</strong><br>Indian Institute of Technology Indore, IN<br><span class="d">Lab sessions, coursework and assessment for Advanced Operating Systems, IoT, and Machine Learning.</span>')]),
            h2('Education'),
            kv([('2021&ndash;2025', '<strong>Doctor of Philosophy, Computer Science</strong><br>Indian Institute of Technology Indore, IN<br><span class="d">GPS-free localisation and energy-efficient routing in wireless sensor networks using machine learning and metaheuristic optimisation, with edge computing and IoT security as allied threads. Supervised by Prof. Abhishek Srivastava.</span>'),
                ('2016&ndash;2019', '<strong>Master of Technology (M.Tech), Computer Science and Engineering</strong><br>Shri G. S. Institute of Technology and Science (SGSITS), Indore, IN')]),
            h2('Teaching'),
            kv([('courses', 'Foundation of Data Science (CSE 2575) · Pattern Recognition and Applications · Data Structures · Algorithm Design and Analysis · Introduction to Cloud Computing (CSE 2302)'),
                ('TA, IIT Indore', 'Advanced Operating Systems · Internet of Things · Machine Learning (2021&ndash;2025)')]),
            h2('Service'),
            kv([('reviewer', 'ACM Transactions on Internet of Things · IEEE Sensors Journal'),
                ('committee', 'ACM SenSys Artifact Evaluation Committee, 2024 and 2025'),
                ('Jul 2026', 'Agentic AI Summer School, IILM University, Gurugram. Three-day programme, 1&ndash;3 July 2026; session design and faculty coordination.'),
                ('2023&ndash;2024', 'Departmental events and Symposium 2.0, Computer Science &amp; Engineering, IIT Indore. Coordinated departmental events from July 2023 to December 2024, including Symposium 2.0 in March 2024.')]),
            foot()]


def skills():
    return [h1('Skills'),
            lede('From kernel-level scheduling through radio hardware to distributed learning.'),
            h2('By the numbers'),
            '<div class="tally"><div><b>17</b><span>Research &amp; development projects</span></div><div><b>6</b><span>Publications &amp; preprints</span></div><div><b>196</b><span>Hours of mentorship</span></div><div><b>3</b><span>Academic fellowships</span></div></div>',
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
                ('department', 'School of Computer Science &amp; Engineering,<br>IILM University, Gurugram, Haryana, IN'),
                ('lab', 'POD 1C, 203(7), Ubiquitous Computing Lab,<br>IIT Indore, Simrol, MP 452020, IN')]),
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
                "d.classList.add('anim');setTimeout(function(){if(!window.__t)d.classList.remove('anim')},7000)}}"
                "catch(e){document.documentElement.className='th-amber'}})();</script>")


def build_page(fname, key, command, fn):
    src = (ROOT / fname).read_text(encoding='utf-8')
    head = src[:src.index('</head>')]
    head = re.sub(r"<script>\s*\(function \(\) \{\s*try \{\s*var t = localStorage.*?\}\)\(\);\s*</script>", lambda m: HEAD_SNIPPET, head, flags=re.S)
    head = re.sub(r"<script>\(function\(\)\{try\{var d=document\.documentElement.*?</script>", lambda m: HEAD_SNIPPET, head, flags=re.S)
    assert HEAD_SNIPPET in head, fname
    tabs = ''.join('<a href="%s"%s>%s</a>' % (href, ' aria-current="page"' if href == fname else '', name) for name, href in NAV)
    body = ('<body>\n<a class="skip-link" href="#main">Skip to main content</a>\n<div class="win" id="term">\n'
            '  <div class="bar"><span class="dots"><i></i><i></i><i></i></span><span class="ttl" id="ttl">rupendra@home: ~</span>'
            '<button id="thm" type="button" aria-label="Change colour theme">theme</button></div>\n'
            '  <nav class="tabs" aria-label="Primary">%s</nav>\n'
            '  <div id="out">\n'
            '    <div class="ln d" id="login" aria-hidden="true"></div>\n'
            '    <div class="ln cmdline"><span class="ps">rupendra@home:~$</span> <span class="cmd">%s</span></div>\n'
            '    <main id="main">\n%s\n    </main>\n'
            '    <div id="live" aria-live="polite"></div>\n'
            '  </div>\n'
            '  <label class="row"><span class="ps" id="ps">rupendra@home:~$</span>'
            '<span class="inwrap"><span class="ghost" id="ghost" aria-hidden="true"></span><input id="in" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Terminal command" placeholder="type a command, or help"></span></label>\n'
            '  <div class="status" aria-hidden="true"><span class="sl">&#9679; zsh</span><span class="sm">Tab completes · &uarr;&darr; history · / focuses · any key skips the typing</span><span class="sr"><span>next: UFRJ, Brazil</span><span id="clock"></span></span></div>\n'
            '</div>\n</body>\n</html>\n') % (tabs, command, '\n'.join('      ' + x for x in fn()))
    (ROOT / fname).write_text(head + '</head>\n\n' + body, encoding='utf-8')


for f, k, c, fn in PAGES:
    build_page(f, k, c, fn)

data = {'pubs': PUBS, 'res': [dict(r, tags=r['tags']) for r in RES]}
tpl = (SCRATCH / 'site.js.tpl').read_text(encoding='utf-8')
(ROOT / 'assets/js/site.js').write_text(tpl.replace('/*DATA*/', json.dumps(data, ensure_ascii=False)), encoding='utf-8')
print('built', len(PAGES), 'pages')
