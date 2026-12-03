/* Carmel Valley condo and townhome map: a port of the pacifichighlandsranchhomes.com neighborhood map
   (the standard for every neighborhood map on Sez Sezer's sites).
   Markup:  <div class="phr-map" data-preset="all|condo|town|sfr" data-controls="1"></div>
            data-focus="The Lakes" highlights one community and zooms to it with its neighbors.
   Data:    /data/map.json (tools/build_map_data.py: Sez Sezer's My Maps boundaries and content-brain facts,
            last-12-months sales and median HOA per community).
   Look:    a soft light base map (Satellite on request), everything outside the area faded, each community its own
            shade (violets for condos, ambers for townhomes, greens for detached homes), names on the map once
            zoomed in, and a card with the facts and an "Ask Sez" button on tap.
   Loads Leaflet itself when the map nears the screen; needs /assets/basemap.js. */
(function () {
  var PRESETS = { all: 'All', condo: 'Condos', town: 'Townhomes', sfr: 'Detached homes', gated: 'Gated' };
  var TNAME = { condo: 'Condos', town: 'Townhomes', sfr: 'Detached homes' };
  var SHADES = {
    condo: ['#7a5af0', '#8f73f2', '#6847d9', '#a08cf5', '#7552e6', '#9580f0'],
    sfr: ['#0f9f6e', '#22b07d', '#0b8a68', '#3cbf8a', '#13976f', '#2aa77a', '#0a7f62', '#48c493'],
    town: ['#e08a12', '#f0a030', '#d27b0c', '#f5b04a', '#e6951f', '#c9740a', '#f2a63e', '#dc8418']
  };
  var FOCUS = '#0064e0', LABEL_ZOOM = 15;
  var LOCK = '<svg class="pm-lock" viewBox="0 0 12 14" aria-hidden="true"><path d="M3 6V4.2a3 3 0 0 1 6 0V6" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="1.5" y="6" width="9" height="7" rx="1.6" fill="currentColor"/></svg>';
  var PHONE = '+18584366585', EMAIL = 'sez@carmelvalley.com';

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function money(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
  var touch = window.matchMedia('(pointer: coarse)').matches;

  function ask(c) {
    var msg = 'Hi Sez, I have a question about ' + c.name + ' in Carmel Valley: ';
    return touch ? 'sms:' + PHONE + '?&body=' + encodeURIComponent(msg)
      : 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(c.name + ', Carmel Valley') + '&body=' + encodeURIComponent(msg);
  }

  function card(c, f) {
    var facts = [];
    if (c.years) facts.push(['Built', esc(c.years)]);
    if (c.builder) facts.push(['Builder', esc(c.builder)]);
    if (c.homes) facts.push(['Homes', c.homes.toLocaleString('en-US')]);
    // a median from 3+ sales; with 1 or 2 sales, the prices themselves
    if (f && f.ttm) facts.push(['Last 12 months', f.ttm[0] > 2 ? f.ttm[0] + ' sales, median ' + money(f.ttm[1])
      : f.ttm[0] === 1 ? '1 sale, ' + money(f.ttm[2]) : '2 sales, ' + money(f.ttm[2]) + ' and ' + money(f.ttm[3])]);
    else facts.push(['Last 12 months', 'No sales recorded']);
    if (f && f.hoa) facts.push(['HOA', 'about ' + money(f.hoa) + ' a month']);
    if (c.elementary) facts.push(['Elementary', esc(c.elementary)]);
    var tags = '<span class="pm-tag ' + c.type + '">' + TNAME[c.type] + '</span>' +
      (c.gated ? '<span class="pm-tag gated">' + LOCK + 'Gated</span>' : '');
    var see = c.url ? '<a class="pm-btn" href="' + esc(c.url) + '"><span class="lg">' + (c.own ? 'See the ' + esc(c.name) + ' guide' : 'See ' + esc(c.name) + ' homes') + '</span><span class="sm">' + (c.own ? 'See the guide' : 'See homes') + '</span></a>' : '';
    return '<div class="pm-card"><div class="pm-tags">' + tags + '</div><h3>' + esc(c.name) + '</h3>' +
      '<dl>' + facts.map(function (x) { return '<div><dt>' + x[0] + '</dt><dd>' + x[1] + '</dd></div>'; }).join('') + '</dl>' +
      '<div class="pm-acts">' + see + '<a class="pm-btn ghost" href="' + ask(c) + '"><span class="lg">Ask Sez about ' + esc(c.name) + '</span><span class="sm">Ask Sez</span></a></div></div>';
  }

  // convex hull of every community point: the area that stays bright while the rest fades
  function hull(pts) {
    pts = pts.slice().sort(function (a, b) { return a[1] - b[1] || a[0] - b[0]; });
    function cross(o, a, b) { return (a[1] - o[1]) * (b[0] - o[0]) - (a[0] - o[0]) * (b[1] - o[1]); }
    var lo = [], up = [];
    pts.forEach(function (p) { while (lo.length > 1 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); });
    pts.slice().reverse().forEach(function (p) { while (up.length > 1 && cross(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); });
    return lo.slice(0, -1).concat(up.slice(0, -1));
  }
  function grow(ring, k) { // push the hull out a little so edge neighborhoods aren't clipped by the fade
    var cy = 0, cx = 0; ring.forEach(function (p) { cy += p[0]; cx += p[1]; }); cy /= ring.length; cx /= ring.length;
    return ring.map(function (p) { return [cy + (p[0] - cy) * k, cx + (p[1] - cx) * k]; });
  }

  function init(el, data, cards) {
    var map = L.map(el.querySelector('.pm-canvas'), { scrollWheelZoom: false, attributionControl: true, zoomSnap: 0.25, dragging: !touch, tap: false });
    var base = window.CVBase ? CVBase(map, { places: false, start: 'light' }) : null;
    if (!base) L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap' }).addTo(map);
    var focusName = el.dataset.focus || '';
    var pts = [];
    data.communities.forEach(function (c) { (c.rings || []).forEach(function (r) { r.forEach(function (p) { pts.push(p); }); }); });
    if (pts.length > 2) {
      var world = [[85, -180], [85, 180], [-85, 180], [-85, -180]];
      L.polygon([world, grow(hull(pts), 1.06)], { stroke: false, fillColor: '#f4f6f8', fillOpacity: 0.62, interactive: false }).addTo(map);
    }

    var layers = [], n = {}, active = null;
    function style(x, hover) {
      var c = x.c, isFocus = focusName && c.name === focusName;
      if (isFocus) return { color: FOCUS, weight: 3, dashArray: null, fillColor: FOCUS, fillOpacity: hover ? 0.6 : 0.5 };
      if (x.dim && !hover && x !== active) return { color: '#ffffff', weight: 1, opacity: 0.5, dashArray: c.gated ? '5 4' : null, fillColor: x.shade, fillOpacity: 0.12 };
      return { color: c.gated ? '#1c2b33' : '#ffffff', weight: c.gated ? 2 : 1.5, opacity: 1, dashArray: c.gated ? '5 4' : null,
        fillColor: x.shade, fillOpacity: (x === active || hover) ? 0.85 : (focusName ? 0.3 : 0.62) };
    }
    data.communities.forEach(function (c) {
      if (!c.rings || !c.rings.length) return;
      var pal = SHADES[c.type] || SHADES.town, x = { c: c, shade: pal[n[c.type] = ((n[c.type] || 0) + 1) % pal.length] };
      x.layer = L.polygon(c.rings, style(x));
      x.layer.on('mouseover', function () { x.layer.setStyle(style(x, true)); if (x.item) x.item.classList.add('hl'); });
      x.layer.on('mouseout', function () { x.layer.setStyle(style(x)); if (x.item) x.item.classList.remove('hl'); });
      x.layer.on('click', function (e) { openCard(x, e.latlng); });
      var at = c.center || x.layer.getBounds().getCenter();
      x.label = L.marker(at, { interactive: false, keyboard: false,
        icon: L.divIcon({ className: 'pm-label' + (c.name === focusName ? ' focus' : ''), html: '<span>' + (c.gated ? LOCK : '') + esc(c.name) + '</span>', iconSize: null }) });
      layers.push(x);
    });

    function pin(kind, title) {
      var svg = kind === 'school'
        ? '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3 1 7.5 10 12l7-3.5V13h1.6V7.5z" fill="#fff"/><path d="M5 10.3v3.2c1.3 1.3 3 2 5 2s3.7-.7 5-2v-3.2L10 13z" fill="#fff"/></svg>'
        : kind === 'park'
          ? '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 2 5 9h3l-4 6h5v3h2v-3h5l-4-6h3z" fill="#fff"/></svg>'
          : '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 8h12l-1-4H5zM4 9v8h5v-5h2v5h5V9z" fill="#fff"/></svg>';
      return L.divIcon({ className: 'pm-pin pm-' + kind, html: svg, iconSize: [26, 26], iconAnchor: [13, 13], popupAnchor: [0, -12] });
    }
    data.schools.forEach(function (s) {
      L.marker([s.lat, s.lng], { icon: pin('school'), title: s.name, alt: s.name, riseOnHover: true })
        .bindPopup('<div class="pm-card mini"><div class="pm-tags"><span class="pm-tag school">School</span></div><h3>' + esc(s.name) + '</h3><p>' + esc(s.district) + (s.grades ? ', grades ' + esc(s.grades) : '') + '</p></div>', { className: 'pm-popup', maxWidth: 280 })
        .bindTooltip(esc(s.name), { direction: 'top', offset: [0, -12], className: 'pm-tip' }).addTo(map);
    });
    data.places.forEach(function (p) {
      var k = p.kind === 'park' ? 'park' : 'shop';
      L.marker([p.lat, p.lng], { icon: pin(k), title: p.name, alt: p.name, riseOnHover: true })
        .bindPopup('<div class="pm-card mini"><div class="pm-tags"><span class="pm-tag ' + k + '">' + (k === 'park' ? 'Park' : 'Shopping') + '</span></div><h3>' + esc(p.name) + '</h3></div>', { className: 'pm-popup', maxWidth: 280 })
        .bindTooltip(esc(p.name), { direction: 'top', offset: [0, -12], className: 'pm-tip' }).addTo(map);
    });

    // the card: a popup beside the neighborhood on wide screens, a sheet across the bottom of the map on phones
    var sheet = el.querySelector('.pm-sheet'), popup = L.popup({ className: 'pm-popup', maxWidth: 300, minWidth: 240, autoPan: false });
    // Leaflet's auto-pan is skipped while the map is still moving, so it's off and we check the card ourselves and nudge the map until it fits (64px at the top clears the Map/Satellite buttons)
    // a zoom that ends after the card opens can push it out again: re-check at the end of any move in the card's first 1.5s (not later, so it never fights the visitor's own dragging)
    var fitUntil = 0;
    map.on('moveend', function () { if (Date.now() < fitUntil) fitPopup(); });
    function fitPopup() {
      var pe = popup.getElement(); if (!pe || !map.hasLayer(popup)) return;
      // work in map coordinates (anchor point + card size), not screen rects, so a running zoom can't skew it
      var pt = map.latLngToContainerPoint(popup.getLatLng()), size = map.getSize(),
          h = pe.offsetHeight + 20, w = pe.offsetWidth, top = pt.y - h, left = pt.x - w / 2, dx = 0, dy = 0;
      if (top < 64) dy = top - 64; else if (pt.y > size.y - 16) dy = Math.min(pt.y - (size.y - 16), top - 64);
      if (left < 16) dx = left - 16; else if (left + w > size.x - 16) dx = left + w - (size.x - 16);
      if (Math.abs(dx) > 1 || Math.abs(dy) > 1) map.panBy([dx, dy]);
    }
    function narrow() { return el.querySelector('.pm-canvas').clientWidth < 600; }
    function setActive(x) {
      var prev = active; active = x;
      if (prev && prev !== x) prev.layer.setStyle(style(prev));
      if (x) x.layer.setStyle(style(x));
      mark(x);
    }
    function closeCard() { map.closePopup(popup); if (sheet) { sheet.classList.remove('on'); sheet.innerHTML = ''; } setActive(null); }
    function openCard(x, at) {
      setActive(x);
      var html = card(x.c, cards[x.c.name]);
      if (narrow() && sheet) {
        map.closePopup(popup);
        sheet.innerHTML = '<button type="button" class="pm-sheet-x" aria-label="Close">&times;</button>' + html;
        sheet.classList.add('on');
        sheet.querySelector('.pm-sheet-x').addEventListener('click', closeCard);
        // keep the neighborhood visible in the space above the sheet
        requestAnimationFrame(function () {
          var p = map.project(x.c.center || x.layer.getBounds().getCenter()), h = map.getSize().y, free = h - sheet.offsetHeight - 16;
          p.y += h / 2 - Math.max(free / 2, 60);
          map.panTo(map.unproject(p));
        });
      } else {
        if (sheet) sheet.classList.remove('on');
        popup.setLatLng(at || x.c.center || x.layer.getBounds().getCenter()).setContent(html).openOn(map);
        fitUntil = Date.now() + 1500; fitPopup();
      }
    }
    popup.on('remove', function () { if (!sheet || !sheet.classList.contains('on')) setActive(null); });
    map.on('click', function (e) { if (sheet && sheet.classList.contains('on') && e.originalEvent && e.originalEvent.target === el.querySelector('.leaflet-container')) closeCard(); });

    var state = { preset: el.dataset.preset || 'all', school: el.dataset.school || '', q: '' };
    function short(n) { return n >= 1e6 ? '$' + (n / 1e6).toFixed(n >= 1e7 ? 1 : 2).replace(/\.?0+$/, '') + 'M' : '$' + Math.round(n / 1e3) + 'K'; }
    // the list beside the map (or under it on phones): every neighborhood, synced with the map both ways
    var list = el.querySelector('.pm-items'), none = el.querySelector('.pm-none'), search = el.querySelector('.pm-search input');
    function mark(x) { layers.forEach(function (y) { if (y.item) y.item.classList.toggle('on', y === x); }); }
    function pick(x) {
      closeCard();
      map.fitBounds(x.layer.getBounds(), { maxZoom: 16, padding: [60, 60] });
      // open the card once the zoom has finished (or after 700ms if the map didn't need to move)
      var done = false;
      function go() { if (done) return; done = true; openCard(x, x.c.center || x.layer.getBounds().getCenter()); }
      map.once('moveend', go); setTimeout(go, 700);
      if (window.innerWidth < 1000) el.querySelector('.pm-stage').scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    if (list) {
      layers.slice().sort(function (a, b) { return a.c.name.localeCompare(b.c.name); }).forEach(function (x) {
        var c = x.c, f = cards[c.name], li = document.createElement('li'), b = document.createElement('button');
        b.type = 'button'; b.className = 'pm-item';
        var meta = [TNAME[c.type]];
        if (c.builder) meta.push(esc(c.builder)); if (c.years) meta.push(esc(c.years)); else if (c.homes) meta.push(c.homes + ' homes');
        b.innerHTML = '<i class="sw" style="background:' + x.shade + '"></i><span class="t"><b>' + esc(c.name) + (c.gated ? ' ' + LOCK : '') + '</b><small>' + meta.join(' &middot; ') + '</small></span>' +
          (f && f.ttm && f.ttm[0] > 2 ? '<span class="pr" title="Median sale, last 12 months">' + short(f.ttm[1]) + '</span>' : '');
        b.addEventListener('mouseenter', function () { if (map.hasLayer(x.layer)) { x.layer.setStyle(style(x, true)); x.layer.bringToFront(); } });
        b.addEventListener('mouseleave', function () { x.layer.setStyle(style(x)); });
        b.addEventListener('focus', function () { if (map.hasLayer(x.layer)) x.layer.setStyle(style(x, true)); });
        b.addEventListener('blur', function () { x.layer.setStyle(style(x)); });
        b.addEventListener('click', function () { pick(x); });
        li.appendChild(b); list.appendChild(li); x.item = b; x.li = li;
      });
    }
    function matches(c) { return !state.q || c.name.toLowerCase().indexOf(state.q) > -1 || (c.builder || '').toLowerCase().indexOf(state.q) > -1; }
    function refreshList() {
      if (!list) return;
      var vis = 0;
      layers.forEach(function (x) {
        var on = ok(x.c) && matches(x.c); x.li.hidden = !on; if (on) vis++;
        x.dim = !!state.q && !matches(x.c); x.layer.setStyle(style(x));
      });
      if (none) none.hidden = vis > 0;
      var lc = el.querySelector('.pm-list-count'); if (lc) lc.textContent = vis + ' of ' + layers.filter(function (x) { return ok(x.c); }).length;
    }
    if (search) {
      search.addEventListener('input', function () { state.q = search.value.trim().toLowerCase(); refreshList(); });
      search.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter') return; e.preventDefault();
        // best match first: name starts with the text, then a word in the name does, then anything containing it
        function rank(x) { var n = x.c.name.toLowerCase(); return n.indexOf(state.q) === 0 ? 0 : (' ' + n).indexOf(' ' + state.q) > -1 ? 1 : 2; }
        var first = layers.filter(function (x) { return !x.li.hidden; }).sort(function (a, b) { return rank(a) - rank(b) || a.c.name.localeCompare(b.c.name); })[0];
        if (first) pick(first);
      });
    }
    var count = el.querySelector('.pm-count');
    function ok(c) {
      var y = true;
      if (state.preset === 'gated') y = !!c.gated;
      else if (state.preset !== 'all') y = c.type === state.preset;
      if (state.school) y = y && c.elementary === state.school;
      return y;
    }
    function labels() {
      var on = map.getZoom() >= LABEL_ZOOM;
      layers.forEach(function (x) {
        var show = (on || x.c.name === focusName) && map.hasLayer(x.layer);
        if (show) x.label.addTo(map); else map.removeLayer(x.label);
        // zoomed out, the name appears on hover instead
        if (show) x.layer.unbindTooltip(); else if (!x.layer.getTooltip()) x.layer.bindTooltip(esc(x.c.name), { sticky: true, className: 'pm-tip' });
      });
    }
    function show(fit) {
      var shown = [];
      layers.forEach(function (x) { if (ok(x.c)) { x.layer.addTo(map); shown.push(x.layer); } else map.removeLayer(x.layer); });
      if (count) count.textContent = shown.length + ' communit' + (shown.length === 1 ? 'y' : 'ies') + ' shown';
      map.invalidateSize();
      if (fit !== false) {
        var f = focusName && layers.filter(function (x) { return x.c.name === focusName; })[0];
        if (f) { map.fitBounds(f.layer.getBounds().pad(1.6), { maxZoom: 16 }); f.layer.bringToFront(); }
        else if (shown.length) map.fitBounds(L.featureGroup(shown).getBounds(), { padding: [24, 24], maxZoom: 16 });
        else map.setView([32.945, -117.22], 13);
      }
      el.querySelectorAll('[data-p]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.p === state.preset ? 'true' : 'false'); });
      var sel = el.querySelector('.pm-school-sel'); if (sel) sel.value = state.school;
      labels(); refreshList();
    }
    // filter buttons show how many neighborhoods each one has
    el.querySelectorAll('[data-p]').forEach(function (b) {
      var k = b.dataset.p, total = layers.filter(function (x) { return k === 'all' || (k === 'gated' ? x.c.gated : x.c.type === k); }).length;
      if (!total) { b.hidden = true; return; }
      var cnt = b.querySelector('.n'); if (cnt) cnt.textContent = total;
      b.addEventListener('click', function () { state.preset = k; closeCard(); show(); });
    });
    var sel = el.querySelector('.pm-school-sel');
    if (sel) sel.addEventListener('change', function () { state.school = sel.value; closeCard(); show(); });
    if (base) CVBase.bind(base, el.querySelector('.pm-base'));
    map.on('zoomend', labels);

    // phones: one finger scrolls the page, two fingers move the map; a hint explains it
    if (touch) {
      var hint = el.querySelector('.pm-hint'), cv = el.querySelector('.pm-canvas'), t;
      // (Leaflet's pinch handler already pans when two fingers move together, so dragging simply stays off)
      cv.addEventListener('touchmove', function (e) {
        if (el.classList.contains('is-full') || !hint) return;
        if (e.touches.length === 1) { hint.classList.add('on'); clearTimeout(t); t = setTimeout(function () { hint.classList.remove('on'); }, 1200); }
        else hint.classList.remove('on');
      }, { passive: true });
    }
    // full screen
    var fs = el.querySelector('.pm-full');
    if (fs) fs.addEventListener('click', function () {
      var on = !el.classList.contains('is-full');
      el.classList.toggle('is-full', on); document.documentElement.classList.toggle('pm-lock-scroll', on);
      fs.setAttribute('aria-pressed', on ? 'true' : 'false'); fs.textContent = on ? 'Close full screen' : 'Full screen';
      if (on) map.dragging.enable(); else if (touch) map.dragging.disable();
      setTimeout(function () { map.invalidateSize(); show(); }, 60);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if (sheet && sheet.classList.contains('on')) closeCard(); else if (el.classList.contains('is-full')) fs.click();
    });

    map.setView([32.945, -117.22], 13);
    show();
    if (document.readyState !== 'complete') window.addEventListener('load', function () { show(); });
    // other parts of the page (e.g. "Show on map" buttons) can open a community: CVMap.pick('The Lakes')
    window.CVMap = { pick: function (name) {
      var x = layers.filter(function (y) { return y.c.name === name; })[0]; if (!x) return;
      if (!map.hasLayer(x.layer)) { state.preset = 'all'; state.school = ''; show(false); }
      pick(x);
    } };
  }

  function build(el, data) {
    var controls = el.dataset.controls === '1';
    var html = '';
    if (controls) {
      html += '<div class="pm-controls" role="group" aria-label="Filter communities">';
      Object.keys(PRESETS).forEach(function (k) { html += '<button type="button" data-p="' + k + '">' + PRESETS[k] + ' <span class="n"></span></button>'; });
      html += '<label class="pm-school-label">Elementary school <select class="pm-school-sel"><option value="">Any school</option>' +
        (data ? data.communities.map(function (c) { return c.elementary; }).filter(function (v, i, a) { return v && a.indexOf(v) === i; }).sort()
          .map(function (v) { return '<option>' + esc(v) + '</option>'; }).join('') : '') + '</select></label></div>';
    }
    if (controls) html += '<div class="pm-body"><aside class="pm-list" aria-label="Community list"><div class="pm-search">' +
      '<input type="search" placeholder="Find a community" aria-label="Find a community" autocomplete="off"><span class="pm-list-count"></span></div>' +
      '<ul class="pm-items"></ul><p class="pm-none" hidden>No community matches that name.</p></aside>';
    html += '<div class="pm-stage"><div class="pm-canvas" role="region" aria-label="Map of Carmel Valley condo and townhome communities"></div>' +
      '<div class="pm-hint" aria-hidden="true">Use two fingers to move the map</div>' +
      '<div class="pm-sheet" role="dialog" aria-label="Community details"></div>' +
      '<div class="pm-overlay"><span class="pm-base" role="group" aria-label="Map style"><button type="button" data-b="light">Map</button><button type="button" data-b="sat">Satellite</button></span>' +
      '<button type="button" class="pm-full" aria-pressed="false">Full screen</button></div></div>' + (controls ? '</div>' : '') +
      '<div class="pm-foot"><div class="pm-key">' +
      (el.dataset.focus ? '<span><i class="k focus"></i>' + esc(el.dataset.focus) + '</span>' : '') +
      (el.dataset.focus ? '' : '<span><i class="k condo"></i>Condos</span><span><i class="k town"></i>Townhomes</span><span><i class="k sfr"></i>Detached homes</span>') +
      '<span><i class="k pin school"></i>School</span><span><i class="k pin park"></i>Park</span><span><i class="k pin shop"></i>Shopping</span>' +
      '</div><span class="pm-count"></span></div>' +
      '<p class="pm-tipline">Tap a community for its sales over the last 12 months, HOA dues and elementary school. Zoom in to see every name.</p>';
    el.innerHTML = html;
  }

  var LEAFLET = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min';
  function load(src, css, sri) {
    return new Promise(function (res, rej) {
      var n = document.createElement(css ? 'link' : 'script');
      if (css) { n.rel = 'stylesheet'; n.href = src; } else { n.src = src; }
      n.integrity = sri; n.crossOrigin = 'anonymous'; n.referrerPolicy = 'no-referrer';
      n.onload = res; n.onerror = rej; document.head.appendChild(n);
    });
  }
  // draw the map frames at once (so the page doesn't jump), but load Leaflet and the data only when a visitor scrolls within ~1000px of one
  function start() {
    var els = document.querySelectorAll('.phr-map');
    if (!els.length) return;
    els.forEach(function (el) { build(el, null); });
    var booted = false;
    function boot() {
      if (booted) return; booted = true;
      Promise.all([
        fetch('/data/map.json').then(function (r) { return r.json(); }),
        window.L ? null : Promise.all([load(LEAFLET + '.css', true, 'sha384-c6Rcwz4e4CITMbu/NBmnNS8yN2sC3cUElMEMfP3vqqKFp7GOYaaBBCqmaWBjmkjb'),
                                       load(LEAFLET + '.js', false, 'sha384-NElt3Op+9NBMCYaef5HxeJmU4Xeard/Lku8ek6hoPTvYkQPh3zLIrJP7KiRocsxO')])
      ]).then(function (d) {
        els.forEach(function (el) { build(el, d[0]); init(el, d[0], d[0].cards || {}); });
      }).catch(function () { els.forEach(function (el) { el.querySelector('.pm-canvas').textContent = 'The map could not load. Every community is listed below.'; }); });
    }
    window.CVMapBoot = boot;
    if (!('IntersectionObserver' in window)) return boot();
    var io = new IntersectionObserver(function (entries) {
      if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); boot(); }
    }, { rootMargin: '1000px 0px' });
    els.forEach(function (el) { io.observe(el); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
