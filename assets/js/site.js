/* Site behaviour: the page types itself in like a shell command, and the
 * prompt at the bottom is live. Navigation is real links (tabs at the top,
 * and typed commands that open the matching page). Everything is
 * progressive enhancement: with JavaScript off the whole page is readable. */
(function () {
  'use strict';

  var DATA = {"pubs": [{"id": "hada2025hybrid", "y": 2025, "v": "ACM TOSN", "t": "A Hybrid Approach for Localisation of Sensor Nodes in Remote Locations", "j": "ACM Transactions on Sensor Networks", "doi": "10.1145/3715914", "u": "https://doi.org/10.1145/3715914", "type": "article", "key": "journal", "a": "Accurate localisation of nodes in a wireless sensor network (WSN) is imperative for several important applications. In this paper, we propose a hybrid technique for node localisation in large WSN deployments coupling Random Forest machine learning and multilateration."}, {"id": "hada2024dynamic", "y": 2024, "v": "ACM TECS", "t": "Dynamic Cluster Head Selection in Wireless Sensor Networks", "j": "ACM Transactions on Embedded Computing Systems", "doi": "10.1145/3696452", "u": "https://doi.org/10.1145/3696452", "type": "article", "key": "journal", "a": "Dynamic cluster head selection algorithm designed for resource-constrained sensor networks to optimize residual energy utilization and extend network longevity."}, {"id": "hada2023priority", "y": 2023, "v": "IEEE ICAC3N", "t": "Priority Aware Task Scheduling Algorithm for Asymmetric Multi-Core Edge Processors", "j": "IEEE International Conference on Advances in Computing, Communication Control and Networking", "doi": "10.1109/ICAC3N60023.2023.10541334", "u": "https://doi.org/10.1109/ICAC3N60023.2023.10541334", "type": "inproceedings", "key": "booktitle", "a": "Priority aware scheduler for asymmetric multi-core edge processors in Linux, matching task priority with core computing performance for high-priority latency reduction."}], "res": [{"id": "hm-fgl", "t": "Hybrid 3D localisation", "d": "A hybrid localisation algorithm combining particle swarm optimisation with factor graph optimisation for three-dimensional wireless sensor network localisation. In development.", "tags": "PSO, factor graphs, 3D"}, {"id": "metaheuristics", "t": "Metaheuristics for localisation", "d": "Comparative study of metaheuristic optimisers applied to sensor node localisation, covering PSO, SSA, ACO, MVO, CMA-ES and differential evolution.", "tags": "benchmarking, metaheuristics"}, {"id": "wifi-rssi", "t": "WiFi RSSI fingerprinting", "d": "Indoor positioning from WiFi RSSI fingerprints for assisted-living settings, aimed at elderly and Alzheimer's care.", "tags": "assisted living, RSSI"}, {"id": "lorawan-mac", "t": "MAC-layer traffic classification", "d": "Machine learning applied to MAC-layer traffic classification in LoRaWAN networks.", "tags": "LoRaWAN, MAC layer"}, {"id": "federated-edge", "t": "Learning on edge clusters", "d": "Federated learning across Raspberry Pi clusters for Hindi NLP and hate-speech detection, evaluating FedAvg and FedProx under non-IID data.", "tags": "FedAvg, FedProx, non-IID"}, {"id": "camera-3d", "t": "3D indoor localisation with cameras", "d": "Integrating camera input with radio-based estimation to improve three-dimensional indoor position accuracy.", "tags": "sensor fusion, computer vision"}, {"id": "wildfire", "t": "AI-assisted wildfire detection", "d": "Continuing the Melghat Tiger Reserve line of work on early wildfire detection using sensing and machine learning.", "tags": "environmental sensing, Melghat"}]};
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var out = document.getElementById('out');
  var live = document.getElementById('live');
  var inp = document.getElementById('in');
  var psEl = document.getElementById('ps');
  var main = document.getElementById('main');
  var ttl = document.getElementById('ttl');
  var cwd = '~', hist = [], hi = -1, busy = false, skip = false, queue = [];

  var PAGE = location.pathname.split('/').pop() || 'index.html';
  var NAV = { whoami: 'index.html', home: 'index.html', about: 'about.html', research: 'research.html',
              publications: 'publications.html', cv: 'resume.html', skills: 'skills.html', contact: 'contact.html' };
  var FILES = { 'about.md': 'about', 'research.md': 'research', 'publications.md': 'publications',
                'cv.txt': 'cv', 'skills.json': 'skills', 'contact.txt': 'contact' };
  var CMDS = ['help', 'whoami', 'home', 'about', 'research', 'publications', 'cv', 'skills', 'contact',
              'ls', 'cat', 'cd', 'pwd', 'tree', 'open', 'pub', 'bibtex', 'neofetch', 'history', 'theme',
              'clear', 'date', 'echo', 'sudo', 'exit', 'crt'];
  var SOCIAL = {
    scholar: 'https://scholar.google.com/citations?user=U71yWh8AAAAJ',
    orcid: 'https://orcid.org/0000-0002-2780-7125',
    github: 'https://github.com/rupendra248',
    linkedin: 'https://www.linkedin.com/in/rupendra-hada/',
    cv: 'assets/resume/Rupendra_CV.pdf'
  };

  /*-------------------------------------------------------------
   * Theme: amber (default), green, light
   *-----------------------------------------------------------*/

  var THEMES = ['amber', 'green', 'light'];
  function curTheme() {
    return root.classList.contains('th-green') ? 1 : root.classList.contains('th-light') ? 2 : 0;
  }
  function setTheme(n) {
    root.classList.remove('th-amber', 'th-green', 'th-light');
    root.classList.add('th-' + THEMES[n]);
    try { localStorage.setItem('th', THEMES[n]); } catch (e) {}
    document.dispatchEvent(new CustomEvent('themechange'));
  }

  /*-------------------------------------------------------------
   * Output helpers
   *-----------------------------------------------------------*/

  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, skip || reduce ? 0 : ms); }); }
  function put(html, cls) {
    var d = document.createElement('div');
    d.className = 'ln ' + (cls || '');
    d.innerHTML = html;
    live.appendChild(d);
    out.scrollTop = out.scrollHeight;
    return d;
  }
  function L(h, c) { return { h: h, c: c || '' }; }
  var GAP = { gap: 1 };
  function cmd(c, label) { return '<a data-cmd="' + c + '" tabindex="0">' + (label || c) + '</a>'; }
  function ext(u, t) { return '<a href="' + u + '" target="_blank" rel="noopener">' + (t || u) + '</a>'; }
  function KV(rows) {
    return L('<dl class="kv">' + rows.map(function (r) { return '<dt>' + r[0] + '</dt><dd>' + r[1] + '</dd>'; }).join('') + '</dl>');
  }

  async function print(items) {
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (it.spin) {
        var d = put('<span class="d">' + it.spin + ' ...</span>');
        await sleep(380);
        d.innerHTML = '<span class="d">' + it.spin + ' ...</span> <span class="g">done</span>';
        await sleep(60);
        continue;
      }
      if (it.gap) { put('', 'gap'); continue; }
      put(it.h, it.c);
      await sleep(it.h.length > 180 ? 50 : 30);
    }
  }

  /*-------------------------------------------------------------
   * Commands that print in place
   *-----------------------------------------------------------*/

  function bib(p) {
    return [L('@' + p.type + '{' + p.id + ',\n  title = {' + p.t + '},\n  author = {Hada, Rupendra Pratap Singh and Srivastava, Abhishek},\n  ' + p.key + ' = {' + p.j + '},\n  year = {' + p.y + '}\n}')];
  }
  function listDir(d) {
    if (d === '~') {
      return Object.keys(FILES).map(function (f) { return '<span>' + f + '</span>'; })
        .concat(['<span class="a b">research/</span>', '<span class="a b">publications/</span>']);
    }
    if (d === '~/research') return DATA.res.map(function (r) { return '<span>' + r.id + '.md</span>'; });
    if (d === '~/publications') return DATA.pubs.map(function (p) { return '<span>' + p.id + '.bib</span>'; });
    return null;
  }
  function resolve(p) {
    if (!p || p === '~' || p === '/' || p === '..') return '~';
    p = p.replace(/^~\/?/, '').replace(/\/$/, '');
    return p ? '~/' + p : '~';
  }

  var C = {};
  C.help = function () {
    return [
      L('<span class="b">Commands</span> <span class="d">(click any, or type it)</span>'),
      KV([[cmd('about'), 'biography and interests'], [cmd('research'), 'ongoing projects and doctoral work'],
          [cmd('publications'), 'peer-reviewed papers'], [cmd('cv'), 'appointments, education, teaching, service'],
          [cmd('skills'), 'technical stack'], [cmd('contact'), 'email and where to find me'],
          [cmd('home'), 'back to the start'], [cmd('ls'), 'list files, then <span class="a">cat</span> any of them'],
          [cmd('neofetch'), 'system card'], [cmd('theme'), 'switch amber, green, light'], [cmd('crt'), 'toggle scanlines and glow'], [cmd('clear'), 'clear this output']]),
      L('<span class="d">Also: cat &lt;file&gt;, cd &lt;dir&gt;, tree, pub &lt;n&gt;, bibtex &lt;n&gt;, open scholar|orcid|github|linkedin|cv. The tabs at the top open the same pages.</span>')
    ];
  };
  C.neofetch = function () {
    return [L('<pre class="art">  ____  _   _        <span class="a">rupendra</span>@<span class="a">home</span>\n |  _ \\| | | |       ----------------\n | |_) | |_| |       <span class="a">role</span>      Assistant Professor\n |  _ &lt;|  _  |       <span class="a">next</span>      Postdoc, UFRJ, Brazil\n |_| \\_\\_| |_|       <span class="a">degree</span>    PhD, IIT Indore, 2025\n                     <span class="a">focus</span>     WSN, edge ML, scheduling\n                     <span class="a">kernel</span>    Linux CFS, big.LITTLE\n                     <span class="a">location</span>  Gurugram, India\n                     <span class="a">shell</span>     zsh 5.9</pre>')];
  };
  C.date = function () { return [L(new Date().toString())]; };
  C.pwd = function () { return [L(cwd === '~' ? '/home/rupendra' : '/home/rupendra/' + cwd.slice(2))]; };
  C.echo = function (a) { return [L(esc(a.join(' ')))]; };
  C.history = function () {
    return hist.length ? hist.map(function (h, i) { return L('<span class="d">' + String(i + 1).padStart(3) + '</span>  ' + esc(h)); }) : [L('<span class="d">(empty)</span>')];
  };
  C.exit = function () { return [L('<span class="e">logout refused:</span> there is no escape. Try ' + cmd('help') + '.')]; };
  C.sudo = function (a) {
    if (a[0] === 'hire-me') return [{ spin: 'authenticating' }, L('<span class="g">permission granted.</span> Drafting an offer letter...'), L('Please write to <b>roodra248@gmail.com</b>. ' + cmd('contact'))];
    return [L('<span class="e">rupendra is not in the sudoers file.</span> This incident will be reported. Try <span class="a">sudo hire-me</span>.')];
  };
  C.clear = function () { live.innerHTML = ''; return []; };
  C.theme = function (a) {
    var n = a[0] === 'amber' ? 0 : a[0] === 'green' ? 1 : a[0] === 'light' ? 2 : (curTheme() + 1) % 3;
    setTheme(n);
    return [L('theme: <span class="a">' + THEMES[n] + '</span>')];
  };
  C.crt = function (a) {
    var on = a[0] === 'on' ? true : a[0] === 'off' ? false : !root.classList.contains('crt');
    root.classList.toggle('crt', on);
    try { localStorage.setItem('crt', on ? '1' : '0'); } catch (e) {}
    return [L('crt: <span class="a">' + (on ? 'on' : 'off') + '</span>')];
  };
  C.open = function (a) {
    if (!SOCIAL[a[0]]) return [L('usage: open scholar|orcid|github|linkedin|cv')];
    return [L('opening ' + ext(SOCIAL[a[0]]))];
  };
  C.pub = function (a) {
    var p = DATA.pubs[(parseInt(a[0], 10) || 0) - 1];
    if (!p) return [L('usage: pub 1..' + DATA.pubs.length)];
    return [L('<span class="b">' + p.t + '</span>'), L('<span class="d">' + p.j + ', ' + p.y + '</span>'), GAP, L(p.a), GAP, L('doi: ' + ext(p.u, p.doi))];
  };
  C.bibtex = function (a) {
    var p = DATA.pubs[(parseInt(a[0], 10) || 0) - 1];
    return p ? bib(p) : [L('usage: bibtex 1..' + DATA.pubs.length)];
  };
  C.ls = function (a) {
    var d = a[0] ? resolve(a[0]) : cwd, l = listDir(d);
    return l ? [L(l.join('   '))] : [L('<span class="e">ls: cannot access ' + esc(a[0] || '') + ': No such directory</span>')];
  };
  C.cd = function (a) {
    var d = resolve(a[0]);
    if (!listDir(d)) return [L('<span class="e">cd: no such directory: ' + esc(a[0] || '') + '</span>')];
    cwd = d; setPrompt(); return [];
  };
  C.tree = function () {
    var names = Object.keys(FILES).concat(['research/', 'publications/']), o = ['<span class="a b">~</span>'];
    names.forEach(function (f, i) {
      var last = i === names.length - 1, dir = f.slice(-1) === '/';
      o.push((last ? '└── ' : '├── ') + '<span class="' + (dir ? 'a b' : '') + '">' + f + '</span>');
      var kids = f === 'research/' ? DATA.res.map(function (r) { return r.id + '.md'; })
               : f === 'publications/' ? DATA.pubs.map(function (p) { return p.id + '.bib'; }) : [];
      kids.forEach(function (k, j) { o.push((last ? '    ' : '│   ') + (j === kids.length - 1 ? '└── ' : '├── ') + k); });
    });
    return [L(o.join('\n'))];
  };
  C.cat = function (a) {
    if (!a[0]) return [L('usage: cat &lt;file&gt;')];
    var base = a[0].replace(/^~\//, '').replace(/^\.\//, '').split('/').pop();
    if (FILES[base]) return { go: FILES[base], file: base };
    var r = DATA.res.filter(function (x) { return base === x.id + '.md'; })[0];
    if (r) return [L('<span class="b">' + r.t + '</span>'), GAP, L(r.d), L('<span class="d">tags: ' + r.tags + '</span>')];
    var p = DATA.pubs.filter(function (x) { return base === x.id + '.bib'; })[0];
    if (p) return bib(p);
    if (listDir(resolve(a[0]))) return [L('<span class="e">cat: ' + esc(a[0]) + ': Is a directory</span>')];
    return [L('<span class="e">cat: ' + esc(a[0]) + ': No such file</span>')];
  };

  function lev(a, b) {
    var m = [], i, j;
    for (i = 0; i <= a.length; i++) m[i] = [i];
    for (j = 1; j <= b.length; j++) m[0][j] = j;
    for (i = 1; i <= a.length; i++) for (j = 1; j <= b.length; j++)
      m[i][j] = Math.min(m[i - 1][j] + 1, m[i][j - 1] + 1, m[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return m[a.length][b.length];
  }

  /* Page commands open the matching page. */
  async function go(name, label) {
    var target = NAV[name];
    await print([{ spin: 'opening ' + (label || name) }]);
    try { sessionStorage.setItem('replay', '1'); } catch (e) {}
    if (target === PAGE) location.reload(); else location.href = target;
  }

  async function run(raw) {
    var line = raw.trim();
    put('<span class="ps">' + promptHtml() + '</span> ' + esc(raw));
    if (!line) return;
    hist.push(line); hi = hist.length;
    var parts = line.split(/\s+/), name = parts.shift().toLowerCase();
    if (NAV[name]) { await go(name); return; }
    var fn = C[name];
    if (!fn) {
      var sug = CMDS.filter(function (c) { return c.indexOf(name) === 0 || lev(c, name) <= 2; });
      put('<span class="e">command not found:</span> ' + esc(name) +
          (sug.length ? '. Did you mean ' + sug.slice(0, 3).map(function (s) { return cmd(s); }).join(', ') + '?' : '. Try ' + cmd('help') + '.'));
      return;
    }
    var res = fn(parts);
    if (res && res.go) { await go(res.go, res.file); return; }
    await print(res);
    put('', 'gap');
  }
  function enqueue(raw) { queue.push(raw); if (!busy) drain(); }
  async function drain() {
    busy = true;
    while (queue.length) { skip = false; await run(queue.shift()); }
    skip = false; busy = false;
    inp.focus({ preventScroll: true });
  }
  function promptHtml() { return 'rupendra@home:<b>' + cwd + '</b>$'; }
  function setPrompt() {
    psEl.innerHTML = promptHtml();
    ttl.textContent = 'rupendra@home: ' + cwd + ' — ' + PAGE.replace('.html', '');
  }

  /*-------------------------------------------------------------
   * Input
   *-----------------------------------------------------------*/

  function complete() {
    var parts = inp.value.split(/\s+/), last = parts[parts.length - 1], pool;
    if (parts.length === 1) pool = CMDS;
    else {
      var d = listDir(cwd) || [];
      pool = d.map(function (x) { return x.replace(/<[^>]*>/g, ''); });
    }
    var m = pool.filter(function (c) { return c.indexOf(last) === 0; });
    if (m.length === 1) { parts[parts.length - 1] = m[0]; inp.value = parts.join(' ') + (parts.length === 1 ? ' ' : ''); ghost.textContent = ''; }
    else if (m.length > 1) put('<span class="d">' + m.join('   ') + '</span>');
  }
  var ghost = document.getElementById('ghost');
  function suggest() {
    var v = inp.value, parts = v.split(/\s+/), last = parts[parts.length - 1], pool;
    if (!v || (parts.length === 1 && v.slice(-1) === ' ')) { ghost.textContent = ''; return ''; }
    if (parts.length === 1) pool = CMDS;
    else pool = (listDir(cwd) || []).map(function (x) { return x.replace(/<[^>]*>/g, ''); });
    var m = last ? pool.filter(function (c) { return c.indexOf(last) === 0 && c !== last; })[0] : '';
    ghost.innerHTML = m ? '<span style="visibility:hidden">' + esc(v) + '</span>' + esc(m.slice(last.length)) : '';
    return m ? m.slice(last.length) : '';
  }
  inp.addEventListener('input', suggest);
  inp.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' && inp.selectionStart === inp.value.length) { var s = suggest(); if (s) { e.preventDefault(); inp.value += s; suggest(); return; } }
    if (e.key === 'Enter') { var v = inp.value; inp.value = ''; ghost.textContent = ''; if (busy) skip = true; enqueue(v); return; }
    if (e.key === 'Escape') { skip = true; return; }
    if (e.key === 'ArrowUp') { e.preventDefault(); if (hist.length) { hi = Math.max(0, hi - 1); inp.value = hist[hi] || ''; } return; }
    if (e.key === 'ArrowDown') { e.preventDefault(); hi = Math.min(hist.length, hi + 1); inp.value = hist[hi] || ''; return; }
    if (e.key === 'l' && e.ctrlKey) { e.preventDefault(); live.innerHTML = ''; return; }
    if (e.key === 'c' && e.ctrlKey) { queue = []; skip = true; return; }
    if (e.key === 'Tab') { e.preventDefault(); complete(); }
  });
  out.addEventListener('click', function (e) {
    var a = e.target.closest('[data-cmd]');
    if (a) { e.preventDefault(); if (busy) skip = true; enqueue(a.dataset.cmd); return; }
    skip = true;
    if (!window.getSelection().toString() && !e.target.closest('a, button, summary, input, textarea, canvas, pre')) inp.focus();
  });
  out.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target.dataset && e.target.dataset.cmd) enqueue(e.target.dataset.cmd);
  });
  document.addEventListener('keydown', function (e) {
    skip = true;
    if (e.key === '/' && document.activeElement !== inp && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) { e.preventDefault(); inp.focus(); }
  }, true);

  var thm = document.getElementById('thm');
  if (thm) thm.addEventListener('click', function () { enqueue('theme'); });

  /*-------------------------------------------------------------
   * Intro: the page command types itself, then the content prints
   *-----------------------------------------------------------*/

  function markSeen() {
    try {
      var s = JSON.parse(sessionStorage.getItem('seen') || '{}');
      s[PAGE] = 1;
      sessionStorage.setItem('seen', JSON.stringify(s));
      sessionStorage.removeItem('replay');
    } catch (e) {}
  }

  async function intro() {
    window.__t = 1;
    markSeen();
    var cmdEl = document.querySelector('.cmdline .cmd');
    var blocks = [].slice.call(main.children);
    if (cmdEl) {
      var text = cmdEl.textContent;
      cmdEl.textContent = '';
      for (var i = 0; i < text.length && !skip; i++) { cmdEl.textContent += text[i]; await sleep(45); }
      cmdEl.textContent = text;
      await sleep(220);
    }
    var base = Math.min(110, 3000 / Math.max(1, blocks.length));
    for (var j = 0; j < blocks.length && !skip; j++) {
      blocks[j].classList.add('shown');
      out.scrollTop = out.scrollHeight;
      await sleep(Math.max(40, Math.min(base * 1.6, base + blocks[j].textContent.length / 8)));
    }
    blocks.forEach(function (b) { b.classList.add('shown'); });
    root.classList.remove('anim');
    if (skip) out.scrollTop = 0;
  }

  setPrompt();
  (function () {
    var d = new Date(), pad = function (n) { return String(n).padStart(2, '0'); };
    var days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], mons = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    var login = document.getElementById('login');
    if (login) login.textContent = 'Last login: ' + days[d.getDay()] + ' ' + mons[d.getMonth()] + ' ' + d.getDate() + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()) + ' on ttys001';
    var clock = document.getElementById('clock');
    function tick() { var n = new Date(); if (clock) clock.textContent = days[n.getDay()] + ' ' + n.getDate() + ' ' + mons[n.getMonth()] + ' ' + pad(n.getHours()) + ':' + pad(n.getMinutes()); }
    tick(); setInterval(tick, 30000);
  })();
  if (root.classList.contains('anim')) {
    intro().then(function () { inp.focus({ preventScroll: true }); });
  } else {
    window.__t = 1;
    markSeen();
  }

  /*-------------------------------------------------------------
   * BibTeX copy buttons
   *-----------------------------------------------------------*/

  if (navigator.clipboard) {
    document.querySelectorAll('details pre').forEach(function (pre) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'copybtn';
      btn.textContent = 'copy';
      btn.addEventListener('click', function () {
        navigator.clipboard.writeText(pre.textContent).then(function () {
          btn.textContent = 'copied';
          btn.classList.add('is-done');
          setTimeout(function () { btn.textContent = 'copy'; btn.classList.remove('is-done'); }, 1600);
        });
      });
      pre.parentNode.insertBefore(btn, pre);
    });
  }

  /*-------------------------------------------------------------
   * Sensor field: a small live WSN simulation on the home page.
   * Nodes link to neighbours within radio range; packets hop along
   * shortest paths to the sink. Click deploys a node, hovering a
   * node traces its route. Under prefers-reduced-motion the field
   * renders as a still diagram that only redraws on interaction.
   *-----------------------------------------------------------*/

  var canvas = document.getElementById('wsn');
  if (!canvas || !canvas.getContext) return;

  var ctx = canvas.getContext('2d');
  var dpr = Math.min(window.devicePixelRatio || 1, 2);
  var W = 0, H = 0;
  var nodes = [], sink = null, packets = [];
  var hovered = null;
  var running = false, inView = false, rafId = 0, lastT = 0, spawnClock = 0;
  var colors = readColors();

  function readColors() {
    var cs = getComputedStyle(root);
    function v(name) { return cs.getPropertyValue(name).trim(); }
    return { ink: v('--ink'), soft: v('--ink-soft'), muted: v('--ink-muted'), rule: v('--rule'), ruleStrong: v('--rule-strong'), accent: v('--accent') };
  }
  document.addEventListener('themechange', function () { colors = readColors(); if (!running) draw(lastT); });

  function dist(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }
  function makeNode(x, y) { return { x: x, y: y, phase: Math.random() * Math.PI * 2, id: 0, links: [], parent: null, hops: -1, sink: false }; }

  function seed() {
    nodes = []; packets = []; hovered = null;
    var count = Math.max(22, Math.min(56, Math.round((W * H) / 9000)));
    for (var i = 0; i < count; i++) nodes.push(makeNode(12 + Math.random() * (W - 24), 12 + Math.random() * (H - 24)));
    sink = makeNode(W * (0.35 + Math.random() * 0.3), H * (0.35 + Math.random() * 0.3));
    sink.sink = true;
    nodes.push(sink);
    rebuild();
  }

  /* Recompute radio links and, via BFS from the sink, each node's next hop and hop count. */
  function rebuild() {
    var range = Math.sqrt((W * H) / nodes.length) * 1.65;
    nodes.forEach(function (n, i) { n.id = i; n.links = []; n.parent = null; n.hops = -1; });
    for (var i = 0; i < nodes.length; i++) {
      for (var j = i + 1; j < nodes.length; j++) {
        if (dist(nodes[i], nodes[j]) < range) { nodes[i].links.push(nodes[j]); nodes[j].links.push(nodes[i]); }
      }
    }
    sink.hops = 0;
    var queue = [sink];
    while (queue.length) {
      var n = queue.shift();
      n.links.forEach(function (m) { if (m.hops === -1) { m.hops = n.hops + 1; m.parent = n; queue.push(m); } });
    }
    packets = packets.filter(function (p) { return p.node.hops > 0; });
    packets.forEach(function (p) { p.next = p.node.parent; p.t = 0; });
  }

  function spawnPacket() {
    if (packets.length > 7) return;
    var sources = nodes.filter(function (n) { return n.hops > 0; });
    if (!sources.length) return;
    var from = sources[Math.floor(Math.random() * sources.length)];
    packets.push({ node: from, next: from.parent, t: 0 });
  }

  function stepPackets(dt) {
    var speed = 120;
    packets = packets.filter(function (p) {
      if (!p.next) return false;
      p.t += (speed * dt) / Math.max(24, dist(p.node, p.next));
      if (p.t >= 1) { p.node = p.next; p.next = p.node.parent; p.t = 0; if (!p.next) return false; }
      return true;
    });
  }

  function pos(n, t) {
    if (reduce) return n;
    return { x: n.x + Math.sin(t / 1300 + n.phase) * 1.6, y: n.y + Math.cos(t / 1500 + n.phase) * 1.6 };
  }

  function draw(t) {
    if (!W) return;
    ctx.clearRect(0, 0, W, H);
    ctx.lineWidth = 1;
    ctx.strokeStyle = colors.rule;
    ctx.beginPath();
    nodes.forEach(function (n) {
      var a = pos(n, t);
      n.links.forEach(function (m) {
        if (m.id < n.id) return;
        var b = pos(m, t);
        ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y);
      });
    });
    ctx.stroke();

    if (hovered && hovered.hops > 0) {
      ctx.lineWidth = 1.5; ctx.strokeStyle = colors.accent; ctx.beginPath();
      for (var r = hovered; r.parent; r = r.parent) {
        var a1 = pos(r, t), b1 = pos(r.parent, t);
        ctx.moveTo(a1.x, a1.y); ctx.lineTo(b1.x, b1.y);
      }
      ctx.stroke();
    }

    nodes.forEach(function (n) {
      var p = pos(n, t);
      if (n.sink) {
        ctx.fillStyle = colors.accent; ctx.beginPath();
        ctx.moveTo(p.x, p.y - 6); ctx.lineTo(p.x + 6, p.y); ctx.lineTo(p.x, p.y + 6); ctx.lineTo(p.x - 6, p.y);
        ctx.closePath(); ctx.fill();
      } else if (n.hops < 0) {
        ctx.strokeStyle = colors.muted; ctx.beginPath(); ctx.arc(p.x, p.y, 3, 0, Math.PI * 2); ctx.stroke();
      } else {
        ctx.fillStyle = n === hovered ? colors.accent : colors.soft; ctx.beginPath(); ctx.arc(p.x, p.y, 3, 0, Math.PI * 2); ctx.fill();
      }
      if (n === hovered) { ctx.strokeStyle = colors.accent; ctx.beginPath(); ctx.arc(p.x, p.y, 7, 0, Math.PI * 2); ctx.stroke(); }
    });

    ctx.fillStyle = colors.accent;
    packets.forEach(function (p) {
      var a = pos(p.node, t), b = pos(p.next, t);
      ctx.beginPath(); ctx.arc(a.x + (b.x - a.x) * p.t, a.y + (b.y - a.y) * p.t, 2.5, 0, Math.PI * 2); ctx.fill();
    });
  }

  function frame(t) {
    var dt = Math.min(0.05, (t - lastT) / 1000 || 0.016);
    lastT = t; spawnClock += dt;
    if (spawnClock > 0.8) { spawnClock = 0; spawnPacket(); }
    stepPackets(dt); draw(t);
    rafId = requestAnimationFrame(frame);
  }
  function start() { if (running || reduce) return; running = true; lastT = performance.now(); rafId = requestAnimationFrame(frame); }
  function stop() { running = false; cancelAnimationFrame(rafId); }

  var lastW = 0;
  function resize() {
    var w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h || w === lastW) return;
    W = w; H = h; lastW = w;
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    seed(); draw(lastT);
  }
  if ('ResizeObserver' in window) new ResizeObserver(resize).observe(canvas);
  else window.addEventListener('resize', resize);

  canvas.addEventListener('pointermove', function (e) {
    var r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = null, bd = 16;
    nodes.forEach(function (n) { var d = Math.hypot(n.x - x, n.y - y); if (d < bd) { bd = d; best = n; } });
    if (best !== hovered) { hovered = best; canvas.style.cursor = best ? 'pointer' : 'crosshair'; if (!running) draw(lastT); }
  });
  canvas.addEventListener('pointerleave', function () { hovered = null; if (!running) draw(lastT); });
  canvas.addEventListener('click', function (e) {
    var r = canvas.getBoundingClientRect();
    var n = makeNode(e.clientX - r.left, e.clientY - r.top);
    nodes.push(n); rebuild();
    if (n.hops > 0) packets.push({ node: n, next: n.parent, t: 0 });
    if (!running) draw(lastT);
  });

  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { inView = entry.isIntersecting; if (inView && !document.hidden) start(); else stop(); });
    }, { threshold: 0.05 }).observe(canvas);
  } else { inView = true; start(); }
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else if (inView) start(); });
})();
