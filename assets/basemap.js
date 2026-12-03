/* Shared base maps for every Leaflet map on the site.
   Kinds: "sat" (Esri imagery + road overlay, the default), "map" (OpenFreeMap Bright) and
   "light" (OpenFreeMap Positron, a soft gray map that lets colored overlays stand out). The vector
   kinds are drawn with MapLibre, whose libraries load only when first needed.

   Usage:
     var base = CVBase(map, {places: true});           // places: extra place-name labels on satellite
     CVBase.bind(base, toggleContainer, function(kind){ ... });  // buttons with data-b="sat" / "map"
*/
(function () {
  var ESRI = 'https://server.arcgisonline.com/ArcGIS/rest/services/';
  var ML = 'https://unpkg.com/maplibre-gl@4.7.1/dist/maplibre-gl';
  var MLL = 'https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js';
  var STYLES = { map: 'https://tiles.openfreemap.org/styles/bright', light: 'https://tiles.openfreemap.org/styles/positron' };
  var libs = null;

  function load(src, css) {
    return new Promise(function (res, rej) {
      var n = document.createElement(css ? 'link' : 'script');
      if (css) { n.rel = 'stylesheet'; n.href = src; } else { n.src = src; }
      n.onload = res; n.onerror = rej;
      document.head.appendChild(n);
    });
  }
  function maplibre() {
    if (!libs) {
      libs = Promise.all([load(ML + '.css', true), load(ML + '.js')]).then(function () { return load(MLL); });
      libs.catch(function () { libs = null; });
    }
    return libs;
  }

  window.CVBase = function (map, opts) {
    opts = opts || {};
    var satLayers = [
      L.tileLayer(ESRI + 'World_Imagery/MapServer/tile/{z}/{y}/{x}', {maxZoom: 19, attribution: 'Imagery &copy; Esri, Maxar, Earthstar Geographics'}),
      L.tileLayer(ESRI + 'Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}', {maxZoom: 19})
    ];
    if (opts.places) satLayers.push(L.tileLayer(ESRI + 'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}', {maxZoom: 19}));
    var sat = L.layerGroup(satLayers), streets = {}, cur = null;

    function set(kind) {
      if (kind === cur) return Promise.resolve(kind);
      function clear() { Object.keys(streets).forEach(function (k) { map.removeLayer(streets[k]); }); map.removeLayer(sat); }
      if (kind === 'sat') { clear(); sat.addTo(map); cur = 'sat'; return Promise.resolve(cur); }
      return maplibre().then(function () {
        if (!streets[kind]) streets[kind] = L.maplibreGL({
          style: STYLES[kind] || STYLES.map,
          attribution: '&copy; <a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> &copy; OpenMapTiles &copy; OpenStreetMap contributors'
        });
        clear(); streets[kind].addTo(map); cur = kind;
        return cur;
      }).catch(function () { if (!cur) { sat.addTo(map); cur = 'sat'; } return cur; }); // vector map unavailable: fall back to satellite
    }
    var ready = set(opts.start || 'sat');
    return {set: set, get: function () { return cur; }, ready: ready};
  };

  window.CVBase.bind = function (base, box, onChange) {
    if (!box) return;
    var btns = box.querySelectorAll('[data-b]');
    function mark(k) { btns.forEach(function (x) { x.setAttribute('aria-pressed', x.dataset.b === k ? 'true' : 'false'); }); }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        base.set(b.dataset.b).then(function (k) { mark(k); if (onChange) onChange(k); });
      });
    });
    mark(base.get());
    if (base.ready) base.ready.then(function () { mark(base.get()); });
  };
})();
