/* Homepage chapters: one sticky stage holds four photos; the headlines scroll up through it and the
   stage cross-fades to the matching photo when a headline reaches the middle of the screen.
   Same design as pacifichighlandsranchhomes.com and liveincarmelvalley.com, photos only. */
(function () {
  var root = document.getElementById('chapters'); if (!root) return;
  var media = [].slice.call(root.querySelectorAll('.ch-media'));
  var panels = [].slice.call(root.querySelectorAll('.chapter'));
  var dots = [].slice.call(root.querySelectorAll('.ch-dot'));
  var slides = [].slice.call(root.querySelectorAll('.ch-slide'));
  var stage = root.querySelector('.ch-stage');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var active = -1;
  var head = document.querySelector('.masthead');
  function pin() { if (head) root.style.setProperty('--ch-top', head.offsetHeight + 'px'); }
  function load(i) { // photos after the first load only when they're about to show
    var m = media[i], img = m && m.querySelector('img[data-src]'); if (!img) return;
    img.srcset = img.dataset.srcset; img.src = img.dataset.src; img.removeAttribute('data-src');
  }
  function setActive(i) {
    if (i === active) return; active = i; load(i); load(i + 1);
    media.forEach(function (m, j) { m.classList.toggle('on', j === i); });
    dots.forEach(function (d, j) { d.classList.toggle('on', j === i); if (j === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
  }
  function current() {
    var mid = window.innerHeight / 2, best = 0, dist = Infinity;
    panels.forEach(function (p, j) { var r = p.getBoundingClientRect(), d = Math.abs(r.top + r.height / 2 - mid); if (d < dist) { dist = d; best = j; } });
    return best;
  }
  function place() {
    var st = stage.getBoundingClientRect().top;
    slides.forEach(function (sl, j) { sl.style.top = '0'; sl.style.transform = 'translate3d(0,' + (panels[j].getBoundingClientRect().top - st) + 'px,0)'; });
  }
  // the photo starts edge to edge and settles into a rounded frame over the first half-screen of scrolling
  function morph() { var h = panels[0].offsetHeight || 1; root.style.setProperty('--k', Math.min(1, Math.max(0, window.scrollY / (h * 0.5))).toFixed(3)); }
  var ticking = false;
  function onScroll() { morph(); if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; place(); setActive(current()); }); } }
  function go(j) {
    var stageTop = parseFloat(getComputedStyle(stage).top) || 0;
    window.scrollTo({ top: panels[j].getBoundingClientRect().top + window.scrollY - stageTop, behavior: still ? 'auto' : 'smooth' });
  }
  slides.forEach(function (sl, j) { sl.addEventListener('focusin', function () { stage.scrollTop = 0; go(j); place(); setActive(j); }); });
  dots.forEach(function (d) { d.addEventListener('click', function () { go(+d.dataset.ch); }); });
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', function () { pin(); place(); onScroll(); });
  pin(); morph(); place(); setActive(current());
})();
