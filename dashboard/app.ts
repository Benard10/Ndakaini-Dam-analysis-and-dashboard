import outlook from '../Data/Outputs/Layers/Dashboard/outlook.json';
import forecast from '../Data/Outputs/Layers/Dashboard/forecast.json';
import { setupStory } from './story';
import buffers from '../Data/Outputs/Layers/Dashboard/shorelines.json';
import { reservoirWaves } from './waves';
import { animateStreams } from './currents';
import forest from '../Data/Outputs/Layers/Dashboard/forest.json';
import ml from 'maplibre-gl';
import data from '../Data/Outputs/Layers/Dashboard/data.json';
import wide from '../Data/Outputs/Layers/Dashboard/clear.json';
import region from '../Data/Outputs/Layers/Dashboard/region.json';
import hydro from '../Data/Outputs/Layers/Dashboard/hydro.json';

type InputId =
  | 'outlookToggle'
  | 'forestToggle'
  | 'streams'
  | 'flowLabels'
  | 'line'
  | 'water'
  | 'waves'
  | 'range'
  | 'catchmentPolygon';
type SelectId = 'scenario' | 'base' | 'metric' | 'year' | 'quarter' | 'speed' | 'choosePlot';

function $(id: InputId): HTMLInputElement;
function $(id: SelectId): HTMLSelectElement;
function $(id: string): HTMLElement;
function $(id: string) {
  const element = document.getElementById(id);
  if (!element) throw new Error('Missing dashboard element #' + id);
  return element;
}

// Quarterly records and initial view
const cutoff = data.rows.length;
const run = forecast.example;
const runLabel = 'Run ' + run.number.toLocaleString('en-GB');
$('scenario').options[0].textContent = runLabel;
const isRun = () => $('scenario').value === 'example';
const runRows = run.quarters.map((r, k) => ({
  year: r.year,
  q: r.quarter,
  level: r.level_m,
  area: r.area_km2,
  volume: r.storage_million_m3,
  capacity: r.capacity_pct,
  estimated: false,
  water: run.shorelines[String(k) as keyof typeof run.shorelines],
}));
const summaryRows = () => outlook.filter((r) => r.scenario === $('scenario').value);
const scenarioRows = () => (isRun() ? runRows : summaryRows());
const outlookLabel = () => (isRun() ? runLabel : $('scenario').value + ' median');
const rows = [...data.rows, ...scenarioRows()],
  lastIndex = rows.length - 1,
  P = data.profile as [number, number, number, boolean][];
const keys = ['level', 'area', 'volume', 'capacity'] as const;
const names = ['Water level', 'Surface area', 'Storage', 'Capacity'],
  units = ['m', 'km²', 'Million Cubic Metres', '%'],
  dp = [2, 3, 2, 1];
let i = 67,
  timer = 0,
  ready = false;
const center: [number, number] = [36.83485, -0.8169];
const zoom = () =>
  Math.max(
    11.7,
    Math.min(
      15,
      Math.log2(
        Math.max(
          1,
          Math.min($('map').clientWidth / 4650, ($('map').clientHeight - 48) / 2540) * 78265,
        ),
      ),
    ),
  );
let basinMode = false;
const basinCenter: [number, number] = [36.778, -0.751];
const basinZoom = () =>
  Math.log2(
    Math.max(1, Math.min($('map').clientWidth / 23500, $('map').clientHeight / 22600) * 78265),
  );
const fc = (v: unknown) => v as import('geojson').FeatureCollection;
const feature = (geometry: unknown) => ({
  type: 'Feature' as const,
  properties: {},
  geometry: geometry as import('geojson').Geometry,
});
const section: [[number, number], [number, number]] = [
  [36.8465, -0.812],
  [36.8465, -0.8265],
];
// Start with the local satellite image alone, even before MapLibre fires load.
$('base').value = 'Satellite';

// Map sources and drawing order
const map = new ml.Map({
  container: 'map',
  center,
  zoom: zoom(),
  pitch: 0,
  maxPitch: 0,
  dragRotate: false,
  pitchWithRotate: false,
  touchPitch: false,
  minZoom: 5,
  maxZoom: 15,
  maxBounds: [
    [34.01, -1.99],
    [39.99, 0.99],
  ],
  attributionControl: false,
  style: {
    version: 8,
    glyphs: 'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
    sources: {
      regional: {
        type: 'image',
        url: region.image,
        coordinates: [
          [34, 1],
          [40, 1],
          [40, -2],
          [34, -2],
        ],
      },
      land: {
        type: 'image',
        url: hydro.image,
        coordinates: hydro.coords as [
          [number, number],
          [number, number],
          [number, number],
          [number, number],
        ],
      },
      reserve: { type: 'geojson', data: fc(forest) },
      drainage: { type: 'geojson', data: fc(hydro.catch) },
      rivers: { type: 'geojson', data: fc(hydro.streams) },
      exit: { type: 'geojson', data: fc(hydro.down) },
      mouths: { type: 'geojson', data: fc(hydro.points) },

      aerial: {
        type: 'image',
        url: wide.image,
        coordinates: wide.coords as [
          [number, number],
          [number, number],
          [number, number],
          [number, number],
        ],
      },
      boundary: { type: 'geojson', data: feature(data.boundary) },
      water: { type: 'geojson', data: feature(rows[i].water) },
      section: { type: 'geojson', data: feature({ type: 'LineString', coordinates: section }) },
    },
    layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': '#151c22' } },
      {
        id: 'regional',
        layout: { visibility: 'none' },
        type: 'raster',
        source: 'regional',
        paint: { 'raster-brightness-max': 0.79, 'raster-fade-duration': 0 },
      },
      {
        id: 'land',
        layout: { visibility: 'none' },
        type: 'raster',
        source: 'land',
        paint: {
          'raster-opacity': ['interpolate', ['linear'], ['zoom'], 8.7, 0, 10.2, 1],
          'raster-fade-duration': 0,
        },
      },
      {
        id: 'aerial',
        type: 'raster',
        source: 'aerial',
        paint: {
          'raster-opacity': 1,
          'raster-saturation': 0,
          'raster-brightness-max': 1,
          'raster-fade-duration': 0,
        },
      },
      {
        id: 'forestFill',
        layout: { visibility: 'none' },
        type: 'fill',
        source: 'reserve',
        paint: { 'fill-color': '#4ed381', 'fill-opacity': 0.22 },
      },
      {
        id: 'forestEdge',
        layout: { visibility: 'none' },
        type: 'line',
        source: 'reserve',
        paint: { 'line-color': '#8aff9d', 'line-width': 2.1 },
      },
      {
        id: 'basin',
        layout: { visibility: 'none' },
        type: 'fill',
        source: 'drainage',
        paint: { 'fill-color': '#50ceba', 'fill-opacity': 0.14 },
      },
      {
        id: 'divide',
        layout: { visibility: 'none' },
        type: 'line',
        source: 'drainage',
        paint: { 'line-color': '#ffe461', 'line-width': 1.7 },
      },
      {
        id: 'inlets',
        type: 'line',
        source: 'rivers',
        paint: {
          'line-color': '#6ce4ff',
          'line-width': ['interpolate', ['linear'], ['get', 'area'], 0, 1, 6, 2, 25, 3],
        },
      },
      {
        id: 'outlet',
        type: 'line',
        source: 'exit',
        paint: { 'line-color': '#ff9c65', 'line-width': 2.8, 'line-dasharray': [3, 1.5] },
      },
      {
        id: 'margin',
        type: 'fill',
        source: 'boundary',
        paint: { 'fill-color': '#e7bc61', 'fill-opacity': 0.48 },
      },
      {
        id: 'border',
        type: 'line',
        source: 'boundary',
        paint: { 'line-color': '#ffdf58', 'line-width': 1 },
      },
      {
        id: 'water',
        type: 'fill',
        source: 'water',
        paint: { 'fill-color': '#097fa9', 'fill-opacity': 0.93 },
      },
      {
        id: 'edge',
        type: 'line',
        source: 'water',
        paint: { 'line-color': '#8ce8ff', 'line-width': 1.4 },
      },
      {
        id: 'mouths',
        minzoom: 9.4,
        type: 'circle',
        source: 'mouths',
        paint: {
          'circle-color': ['case', ['==', ['get', 'name'], 'Outlet'], '#ff9c65', '#5fe2ff'],
          'circle-radius': 4,
          'circle-stroke-color': '#122432',
          'circle-stroke-width': 1,
        },
      },
      {
        id: 'line',
        minzoom: 10.5,
        type: 'line',
        source: 'section',
        paint: { 'line-color': 'white', 'line-width': 2.4, 'line-dasharray': [3, 2] },
      },
    ],
  },
});
map.touchZoomRotate.disableRotation();
map.keyboard.disableRotation();
map.addControl(new ml.NavigationControl({ showCompass: false }), 'top-left');
map.addControl(new ml.ScaleControl({ unit: 'metric' }), 'top-left');
map.on('click', 'mouths', (e) => {
  const p = e.features?.[0]?.properties;
  if (p)
    new ml.Popup()
      .setLngLat(e.lngLat)
      .setText(
        p.name === 'Outlet'
          ? 'Possible outlet. The exact location has not been confirmed.'
          : p.name.replace('Inlet', 'Inflow') + ' - ' + Number(p.area).toFixed(2) + ' km² upstream',
      )
      .addTo(map);
});
map.on('click', 'inlets', (e) => {
  if (map.queryRenderedFeatures(e.point, { layers: ['mouths'] }).length) return;
  const area = e.features?.[0]?.properties.area;
  if (area != null)
    new ml.Popup()
      .setLngLat(e.lngLat)
      .setText(
        'Area draining to the upstream end of this stream section · ' +
          Number(area).toFixed(2) +
          ' km²',
      )
      .addTo(map);
});
for (const id of ['inlets', 'mouths']) {
  map.on('mouseenter', id, () => {
    map.getCanvas().style.cursor = 'pointer';
  });
  map.on('mouseleave', id, () => {
    map.getCanvas().style.cursor = '';
  });
}
const pins = section.map((ll, j) => {
  const el = document.createElement('div');
  el.className = 'pin';
  el.textContent = j ? 'S' : 'N';
  return new ml.Marker({ element: el }).setLngLat(ll).addTo(map);
});
const credit = document.createElement('span');
credit.className = 'ofmCredit';
credit.hidden = true;
credit.innerHTML =
  '&copy; <a href="https://openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a> &middot; &copy; <a href="https://www.openstreetmap.org/copyright" title="OpenStreetMap contributors" target="_blank" rel="noopener">OpenStreetMap</a>';
const sourceSummary = document.querySelector('main>details>summary')!;
sourceSummary.prepend(credit);
// Load the online context only after the local satellite and model are ready.
function addContext() {
  map.addSource('ofm', { type: 'vector', url: 'https://tiles.openfreemap.org/planet' });
  map.addLayer(
    {
      id: 'roads',
      type: 'line',
      source: 'ofm',
      'source-layer': 'transportation',
      minzoom: 9,
      filter: ['in', 'class', 'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'minor'],
      paint: {
        'line-color': '#ffe9ac',
        'line-opacity': 0.68,
        'line-width': ['interpolate', ['linear'], ['zoom'], 9, 0.4, 15, 1.8],
      },
    },
    'forestFill',
  );
  map.addLayer(
    {
      id: 'places',
      type: 'symbol',
      source: 'ofm',
      'source-layer': 'place',
      filter: ['in', 'class', 'city', 'town', 'village', 'hamlet', 'suburb'],
      layout: {
        'text-field': ['get', 'name'],
        'text-font': ['Noto Sans Regular'],
        'text-size': 12,
        'text-padding': 12,
      },
      paint: { 'text-color': '#fff', 'text-halo-color': '#172127', 'text-halo-width': 1.6 },
    },
    'forestFill',
  );
}
map.on('error', (e) => {
  if (('sourceId' in e && e.sourceId === 'ofm') || /openfreemap|glyph/i.test(e.error.message)) {
    credit.title = 'Satellite imagery is available, but online map details could not be loaded.';
    return;
  }
  $('warn').textContent = 'Map layer error: ' + e.error.message;
});
const updateWaves = reservoirWaves(map, $('waves'), $('water'));
animateStreams(
  map,
  hydro.streams.features,
  hydro.down.features[0],
  document.querySelector<HTMLButtonElement>('#motion')!,
  $('streams'),
);
const flowNames = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
flowNames.classList.add('flowNames');
flowNames.setAttribute('aria-label', 'Estimated inflow and outflow paths');
$('map').append(flowNames);

// Stream and place labels
function positionFlows() {
  const w = $('map').clientWidth,
    h = $('map').clientHeight;
  if (map.getZoom() < 9 || !w || !h || !$('streams').checked || !$('flowLabels').checked) {
    flowNames.innerHTML = '';
    return;
  }
  const pts = hydro.points.features.map((f) =>
    map.project(f.geometry.coordinates as [number, number]),
  );
  const compact = pts[1].x - pts[2].x < 56;
  const positions = [
    [-1, -1],
    [1, -1],
    [-1, -1],
    [-1, 1],
    [1, 1],
    [1, 1],
  ];
  const placed: number[][] = [];
  let lines = '',
    tags = '';
  for (const j of compact ? [5, 2] : [5, 0, 3, 1, 2, 4]) {
    const pt = pts[j],
      out = j === 5;
    if (pt.x < 0 || pt.x > w || pt.y < 0 || pt.y > h) continue;
    const name = out ? 'Outflow' : compact ? '5 inflows' : 'Inflow ' + (j + 1);
    const color = out ? '#ffab77' : '#81e5ff';
    const [dx, dy] = positions[j];
    const width = compact && !out ? 75 : 68;
    const minY = 46,
      maxY = h - (basinMode ? 16 : w < 641 ? 62 : 53);
    let best = Infinity,
      x = 0,
      y = 0;
    for (const side of [dx, -dx])
      for (const offset of [dy * 20, 0, -dy * 20, dy * 42, -dy * 42, dy * 64, -dy * 64]) {
        const u = Math.max(
          width / 2 + 4,
          Math.min(w - width / 2 - 4, pt.x + side * (width / 2 + 13)),
        );
        const v = Math.max(minY, Math.min(maxY, pt.y + offset));
        const score =
          Math.hypot(u - pt.x, v - pt.y) +
          (offset === dy * 20 ? 0 : 9) +
          (side === dx ? 0 : 15) +
          (placed.some(([a, b]) => Math.abs(a - u) < width + 6 && Math.abs(b - v) < 26)
            ? 1000
            : 0) +
          (pts.some((p) => Math.abs(p.x - u) < width / 2 + 6 && Math.abs(p.y - v) < 16) ? 500 : 0) +
          (u < width / 2 + 98 && v < 148 ? 400 : 0);
        if (score < best) {
          best = score;
          x = u;
          y = v;
        }
      }
    placed.push([x, y]);
    const sources = compact && !out ? pts.slice(0, 5) : [pt];
    for (const p of sources)
      lines +=
        '<path d="M' +
        p.x +
        ' ' +
        p.y +
        'L' +
        x +
        ' ' +
        y +
        '" stroke="' +
        color +
        '" stroke-width="1.2"/>';
    tags +=
      '<g transform="translate(' +
      x +
      ' ' +
      y +
      ')"><rect x="' +
      -width / 2 +
      '" y="-11" width="' +
      width +
      '" height="22" rx="6" fill="#10161c" fill-opacity=".94" stroke="' +
      color +
      '" stroke-opacity=".8"/><text text-anchor="middle" y="4" fill="' +
      color +
      '">' +
      name +
      '</text></g>';
  }
  flowNames.innerHTML = lines + tags;
}
map.on('move', positionFlows);
map.on('resize', positionFlows);
$('flowLabels').onchange = positionFlows;

const forestLabel = document.createElement('span');
forestLabel.className = 'reserveLabel';
forestLabel.hidden = true;
forestLabel.textContent = 'Aberdare Forest Reserve';
$('map').append(forestLabel);
const damLabel = document.createElement('span');
damLabel.className = 'reserveLabel damLabel';
damLabel.textContent = 'Ndakaini Dam';
$('map').append(damLabel);
function placeNames() {
  const w = $('map').clientWidth,
    h = $('map').clientHeight;
  const z = map.getZoom();
  pins.forEach((p) => (p.getElement().hidden = z < 10.5 || basinMode || !$('line').checked));
  const anchors: [[number, number], ...[number, number][]] = [
    [36.8097, -0.53629],
    [36.756, -0.733],
    [36.77, -0.773],
    [36.68611, -0.25199],
    [36.5359, -0.07484],
  ];
  const a = anchors
    .map((ll) => map.project(ll))
    .find((p) => p.x > 80 && p.x < w - 80 && p.y > 55 && p.y < h - 48);
  forestLabel.hidden = !a || !$('forestToggle').checked || !$('flowLabels').checked;
  if (a) {
    forestLabel.style.left = a.x + 'px';
    forestLabel.style.top = a.y + 'px';
  }
  const pt = map.project(center);
  damLabel.hidden = basinMode || z > 9.4 || !$('flowLabels').checked;
  damLabel.style.left = Math.min(w - 61, pt.x + 74) + 'px';
  damLabel.style.top = pt.y + 'px';
  $('source').textContent =
    z < 10
      ? 'ESA WorldCover 2021'
      : $('base').value === 'Terrain'
        ? 'GEM-15 DTM / 15 m'
        : 'Sentinel-2 / 28 Jan 2023';
}
map.on('move', placeNames);
map.on('resize', placeNames);
$('flowLabels').addEventListener('change', placeNames);

// Layer visibility and camera controls
function layers() {
  positionFlows();
  $('source').textContent =
    $('base').value === 'Terrain' ? 'GEM-15 DTM / 15 m' : 'Sentinel-2 · 28 Jan 2023';
  placeNames();
  if (!ready) return;
  const showOutlook = !basinMode && $('outlookToggle').checked;
  map.setLayoutProperty('outlook', 'visibility', showOutlook ? 'visible' : 'none');
  $('outlookKey').hidden = !showOutlook;
  $('outlookKey').textContent = `Q1 2027 · ${outlookLabel()} · ${rows[cutoff].level.toFixed(2)} m`;
  const context = !basinMode && $('base').value === 'Satellite';
  credit.hidden = !context;
  if (context && !map.getSource('ofm')) addContext();
  if (map.getLayer('roads'))
    for (const id of ['roads', 'places'])
      map.setLayoutProperty(id, 'visibility', context ? 'visible' : 'none');
  map.setLayoutProperty(
    'land',
    'visibility',
    !basinMode && $('base').value !== 'Terrain' && $('base').value !== 'Terrain + satellite'
      ? 'none'
      : 'visible',
  );
  for (const id of ['forestFill', 'forestEdge'])
    map.setLayoutProperty(id, 'visibility', $('forestToggle').checked ? 'visible' : 'none');
  for (const id of ['basin', 'divide'])
    map.setLayoutProperty(id, 'visibility', $('catchmentPolygon').checked ? 'visible' : 'none');
  for (const id of ['inlets', 'outlet', 'mouths'])
    map.setLayoutProperty(id, 'visibility', $('streams').checked ? 'visible' : 'none');
  for (const id of ['margin', 'border', 'water', 'edge'])
    map.setLayoutProperty(id, 'visibility', $('water').checked ? 'visible' : 'none');
  map.setLayoutProperty('line', 'visibility', !basinMode && $('line').checked ? 'visible' : 'none');
  pins.forEach(
    (p) => (p.getElement().hidden = map.getZoom() < 10.5 || basinMode || !$('line').checked),
  );
  const mode = basinMode ? 'Terrain' : $('base').value === 'Plain' ? 'Satellite' : $('base').value;
  map.setLayoutProperty('aerial', 'visibility', mode === 'Terrain' ? 'none' : 'visible');

  for (const [prop, amount] of Object.entries(
    mode === 'Satellite'
      ? { opacity: 1, saturation: 0, 'brightness-max': 1 }
      : { opacity: 0.48, saturation: -0.35, 'brightness-max': 0.88 },
  ))
    map.setPaintProperty(
      'aerial',
      'raster-' + prop,
      prop === 'opacity' ? ['interpolate', ['linear'], ['zoom'], 9.5, 0, 11.6, amount] : amount,
    );
}
map.on('load', () => {
  map.addSource('outlook', { type: 'geojson', data: feature(rows[cutoff].water) });
  map.addLayer({
    id: 'outlook',
    type: 'line',
    source: 'outlook',
    layout: { visibility: 'none' },
    paint: { 'line-color': '#ff93e6', 'line-width': 2.8, 'line-dasharray': [3, 2] },
  });
  ready = true;
  layers();
  render(i);
  // Reveal the wider satellite mosaic underneath only after the first local image render.
  map.setLayoutProperty('regional', 'visibility', 'visible');
});
for (const id of ['line', 'water', 'base', 'streams', 'outlookToggle', 'forestToggle'])
  $(id).onchange = layers;
const fullBounds: ml.LngLatBoundsLike = [
  [36.425, -0.853],
  [36.88, 0.022],
];
const fitOptions = () => ({ padding: { top: 52, bottom: 54, left: 44, right: 44 }, duration: 0 });
function fitView() {
  map.resize();
  map.setMinZoom(5);
  const limit = map.cameraForBounds(fullBounds, fitOptions())?.zoom ?? 6;
  map.setMinZoom(Math.max(5, limit - 0.06));
  if (basinMode) map.jumpTo({ center: basinCenter, zoom: basinZoom() });
  else map.jumpTo({ center, zoom: zoom() });
  placeNames();
}
const overlap = forest.features[0].properties;
$('forestShare').textContent =
  'Forest reserve within the catchment · ' +
  overlap.overlap_km2.toFixed(2) +
  ' km² (' +
  overlap.share.toFixed(1) +
  '%)';
$('home').onclick = fitView;

// Cross-section and history charts
const path = (d: string, color: string, width = 1, fill = 'none', dash = '') =>
  '<path d="' +
  d +
  '" stroke="' +
  color +
  '" stroke-width="' +
  width +
  '" fill="' +
  fill +
  '" stroke-dasharray="' +
  dash +
  '"/>';
const label = (x: number, y: number, t: string | number, anchor = 'middle') =>
  '<text x="' + x + '" y="' + y + '" text-anchor="' + anchor + '">' + t + '</text>';
const dot = (x: number, y: number, r: number, c: string, f = c) =>
  '<circle cx="' +
  x +
  '" cy="' +
  y +
  '" r="' +
  r +
  '" fill="' +
  f +
  '" stroke="' +
  c +
  '" stroke-width="2"/>';
function profile(l: number) {
  if (!$('profile').clientHeight) return;
  const w = $('profile').clientWidth,
    h = $('profile').clientHeight;
  $('profile').innerHTML = profileMarkup(l, w, h, rows[i]);
}
function profileMarkup(l: number, w: number, h: number, record: (typeof rows)[number]) {
  const X = (d: number) => 44 + ((w - 60) * d) / P.at(-1)![0],
    Y = (v: number) => h - 21 - ((v - 1970) * (h - 44)) / 120;
  const curve = (k: 1 | 2) => 'M' + P.map((p) => [X(p[0]), Y(p[k])].join(',')).join(' ');
  const ch = P.filter((p) => p[3]),
    a = X(ch[0][0]),
    b = X(ch.at(-1)![0]);
  let s = '';
  for (let v = 1980; v <= 2080; v += h < 145 ? 40 : 20)
    s += label(38, Y(v) + 4, v, 'end') + path('M44 ' + Y(v) + 'H' + (w - 16), '#35353b');
  for (let d = 0; d <= 1600; d += w < 400 ? 800 : 400) s += label(X(d), h - 4, d);
  s += path(curve(1) + 'V' + (h - 21) + 'H44Z', 'none', 0, '#423b30');
  s +=
    '<clipPath id="channel"><path d="' +
    curve(1) +
    'V0H44Z"/></clipPath><rect clip-path="url(#channel)" x="' +
    a +
    '" y="' +
    Y(l) +
    '" width="' +
    (b - a) +
    '" height="' +
    h +
    '" fill="#228eb3"/>';
  s +=
    path(curve(1), '#d7b575', 1.7) +
    path(curve(2), '#aeb8c4', 1.4, 'none', '2 4') +
    path('M44 ' + Y(2041) + 'H' + (w - 16), '#7ab7c9', 1, 'none', '5 4') +
    label((a + b) / 2 + 7, Y(2041) - 5, w < 345 ? 'Full 2,041 m' : 'Full supply 2,041 m', 'start');
  const mid = (a + b) / 2,
    top = Y(l),
    cx = Math.min(w - 132, Math.max(132, mid));
  const reading =
    l.toFixed(2) +
    ' m  /  ' +
    record.volume.toFixed(2) +
    ' Million Cubic Metres  /  ' +
    record.capacity.toFixed(1) +
    '%';
  s += path('M' + cx + ' 17L' + mid + ' ' + top, '#8aeaff', 1.3);
  s += dot(mid, top, 3, '#b2f4ff', '#006888');
  s +=
    '<g id="waterReading"><title>Estimated water elevation, storage and percentage of capacity for ' +
    record.year +
    ' Q' +
    record.q +
    '</title><rect x="' +
    (cx - 130) +
    '" y="0.5" width="260" height="17" rx="5" fill="#103642" stroke="#357a8b"/><text x="' +
    cx +
    '" y="12.5" text-anchor="middle" fill="#a8efff" font-size="10" font-weight="600">' +
    reading +
    '</text></g>';
  return s;
}
// Keep the story at its published quarter even when Analysis changes dates.
function storyProfile() {
  const record = rows.find((r) => r.year === 2026 && r.q === 4)!;
  const svg =
    '<svg xmlns="http://www.w3.org/2000/svg" width="460" height="190" viewBox="0 0 460 190" font-family="Segoe UI, sans-serif" font-size="11" fill="#d6dce4"><rect width="460" height="190" fill="#18181c"/>' +
    profileMarkup(record.level, 460, 190, record) +
    '</svg>';
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}
function historyPlot() {
  if (!$('history').clientWidth || !$('history').clientHeight) return;
  $('history').innerHTML = historyMarkup(
    Number($('metric').value),
    $('history').clientWidth,
    $('history').clientHeight,
    i,
  );
}
function historyMarkup(j: number, w: number, h: number, i: number, historical = false) {
  const series = historical ? data.rows : rows;
  const tail = historical || isRun() ? [] : summaryRows();
  const bandValues = (p: 5 | 25 | 75 | 95) => tail.map((r) => r[`${keys[j]}${p}` as const]);
  const v = series.map((r) => r[keys[j]]),
    lo = Math.min(...v, ...bandValues(5)),
    hi = Math.max(...v, ...bandValues(95));
  const bottom = h - 21,
    span = h - 31;
  const X = (k: number) => 55 + (k * (w - 77)) / (series.length - 1),
    Y = (k: number) => bottom - (span * (v[k] - lo)) / (hi - lo);
  let s = '';
  for (const q of [0, 0.5, 1])
    s +=
      path('M55 ' + (bottom - span * q) + 'H' + (w - 22), '#35353b') +
      label(48, bottom + 4 - span * q, (lo + q * (hi - lo)).toFixed(j === 1 ? 2 : 1), 'end');
  const segment = (start: number, end: number) =>
    'M' +
    v
      .slice(start, end)
      .map((_, k) => X(k + start) + ',' + Y(k + start))
      .join(' ');
  const curve = segment(0, cutoff);
  s += path(curve + 'V' + (bottom + 4) + 'H55Z', 'none', 0, '#353120') + path(curve, '#ffe260', 2);
  if (tail.length) {
    const edge = (p: 5 | 25 | 75 | 95) =>
      bandValues(p).map((n, k) => X(cutoff + k) + ',' + (bottom - (span * (n - lo)) / (hi - lo)));
    for (const [a, b, color] of [
      [5, 95, '#183c51'],
      [25, 75, '#286985'],
    ] as const)
      s += path('M' + edge(a).concat(edge(b).reverse()).join(' ') + 'Z', 'none', 0, color);
  }
  if (!historical) {
    s += path(segment(cutoff - 1, series.length), '#62dcf1', 1.7);
    s += path('M' + X(cutoff) + ' 3V' + bottom, '#88bac4', 1);
  }
  series.forEach((r, k) => {
    if (
      historical
        ? k % 12 === 0
        : (k % (w < 560 ? 24 : 16) === 0 && k < lastIndex - 12) || k === lastIndex
    )
      s += label(X(k), h - 4, r.year);
    if (k >= cutoff) {
      s += dot(X(k), Y(k), k === cutoff ? 3 : 1.4, '#62dcf1', '#62dcf1');
      return;
    }
    s += dot(
      X(k),
      Y(k),
      r.estimated ? 3.5 : 1.5,
      r.estimated ? '#ffa86a' : '#ffe260',
      r.estimated ? '#19191d' : '#ffe260',
    );
  });
  return (
    s +
    path('M' + X(i) + ' 3V' + (bottom + 4), '#fff6c8', 1.5) +
    dot(X(i), Y(i), 5, '#fff6c8', 'white')
  );
}
// Only the water geometry moves between dates. Readings always show the selected record.
type Shore = { type: string; coordinates: unknown };
const shores = buffers as unknown as [number, Shore][];
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let tween = 0,
  shown = rows[i].water as Shore;
function surface(shape: Shore) {
  if (shown === shape && tween) return;
  shown = shape;
  updateWaves(shape);
  if (ready) (map.getSource('water') as ml.GeoJSONSource).setData(feature(shape));
}
function transition(from: number, duration: number) {
  cancelAnimationFrame(tween);
  tween = 0;
  const a = rows[from],
    b = rows[i];
  if (!ready || !duration || reduced.matches || Math.abs(i - from) !== 1 || a.area === b.area) {
    surface(b.water);
    return;
  }
  const start = performance.now();
  let last = -Infinity;
  const water = $('profile').querySelector('rect[clip-path]');
  const marker = $('waterReading')?.previousElementSibling;
  const lead = marker?.previousElementSibling;
  const mid = marker?.getAttribute('cx'),
    cx = $('waterReading')?.querySelector('text')?.getAttribute('x');
  function step(now: number) {
    const t = Math.max(0, (now - start) / duration);
    if (t >= 1) {
      tween = 0;
      surface(b.water);
      profile(b.level);
      return;
    }
    if (now - last >= 30) {
      last = now;
      const f = t * t * (3 - 2 * t),
        area = a.area + (b.area - a.area) * f;
      let lo = 0,
        hi = shores.length - 1;
      while (lo < hi) {
        const m = (lo + hi) >> 1;
        if (shores[m][0] < area) lo = m + 1;
        else hi = m;
      }
      if (lo && area - shores[lo - 1][0] < shores[lo][0] - area) lo--;
      surface(shores[lo][1]);
      const h = $('profile').clientHeight;
      const y = String(h - 21 - ((a.level + (b.level - a.level) * f - 1970) * (h - 44)) / 120);
      water?.setAttribute('y', y);
      marker?.setAttribute('cy', y);
      if (cx && mid) lead?.setAttribute('d', 'M' + cx + ' 17L' + mid + ' ' + y);
    }
    tween = requestAnimationFrame(step);
  }
  step(start);
}

// Quarterly readings and playback
function render(k: number, duration = 0) {
  const from = i;
  i = Math.max(0, Math.min(lastIndex, k));
  const r = rows[i];
  $('year').value = String(r.year);
  $('quarter').value = 'Q' + r.q;
  $('range').value = String(i);
  $('date').textContent = r.year + ' · Q' + r.q;
  const future = i >= cutoff;
  $('status').textContent = future ? outlookLabel() : r.estimated ? 'Gap filled' : 'From imagery';
  $('status').classList.toggle('est', r.estimated);
  $('status').classList.toggle('future', future);
  $('scenario').hidden = !future;
  $('export').textContent = future && !basinMode ? '↓ Outlook CSV' : '↓ Export CSV';
  $('stats').innerHTML = keys
    .map((key, j) => {
      const delta = i ? r[key] - rows[i - 1][key] : 0;
      return (
        '<div class="stat"><small>' +
        names[j] +
        '</small><strong>' +
        r[key].toFixed(dp[j]) +
        ' <span>' +
        units[j] +
        '</span></strong><small title="Change from previous quarter">' +
        (i ? (delta > 0 ? '+' : '') + delta.toFixed(dp[j]) + (j === 3 ? ' pp' : '') : '\u2014') +
        '</small></div>'
      );
    })
    .join('');
  const year = rows.filter((v) => v.year === r.year),
    levels = year.map((v) => v.level);
  $('summary').textContent = r.year + ' overview';
  $('count').textContent = future
    ? outlookLabel()
    : 'Gaps filled · ' + year.filter((v) => v.estimated).length;
  $('details').innerHTML = [
    ['Lowest level', Math.min(...levels).toFixed(2) + ' m'],
    ['Highest level', Math.max(...levels).toFixed(2) + ' m'],
    [
      'Average storage',
      (year.reduce((a, v) => a + v.volume, 0) / 4).toFixed(2) +
        ' <span class="longUnit">Million Cubic Metres</span>',
    ],
    ['Average % full', (year.reduce((a, v) => a + v.capacity, 0) / 4).toFixed(1) + '%'],
  ]
    .map(([a, b]) => '<div><small>' + a + '</small><b>' + b + '</b></div>')
    .join('');
  profile(r.level);
  historyPlot();
  drawDock();
  transition(from, duration);
}
$('range').max = String(lastIndex);
$('scenario').onchange = () => {
  rows.splice(cutoff, rows.length - cutoff, ...scenarioRows());
  if (ready) {
    (map.getSource('outlook') as ml.GeoJSONSource).setData(feature(rows[cutoff].water));
    layers();
  }
  render(i);
};
$('year').innerHTML = Array.from(new Set(rows.map((r) => r.year)))
  .map((y) => '<option>' + y + '</option>')
  .join('');
$('metric').innerHTML = names
  .map((n, k) => '<option value="' + k + '">' + n + ' (' + units[k] + ')</option>')
  .join('');
$('metric').onchange = historyPlot;
$('year').onchange = $('quarter').onchange = () =>
  render((+$('year').value - 2010) * 4 + Number($('quarter').value[1]) - 1);
$('range').oninput = () => render(+$('range').value);
$('prev').onclick = () => render(i - 1, 320);
$('next').onclick = () => render(i + 1, 320);
$('history').onclick = (e) =>
  render(
    Math.round(
      ((e.clientX - $('history').getBoundingClientRect().left - 55) * lastIndex) /
        ($('history').clientWidth - 77),
    ),
  );
// Keep one timeline running while Analysis is visible, including expanded mode.
function syncPlayback() {
  window.clearInterval(timer);
  timer = 0;
  const interval = Number($('speed').value);
  if (!interval || document.hidden || document.body.classList.contains('reading')) {
    if (tween) render(i);
    return;
  }
  timer = window.setInterval(() => {
    render((i + 1) % rows.length, interval * 0.82);
  }, interval);
}

if (reduced.matches) $('speed').value = '0';
$('speed').onchange = syncPlayback;
document.addEventListener('visibilitychange', syncPlayback);
$('export').onclick = () => {
  const a = document.createElement('a');
  const exportingFuture = !basinMode && i >= cutoff;
  const runCsv = [
    'Year,Quarter,Run,Level_m,Area_km2,Storage_million_m3,Capacity_pct',
    ...run.quarters.map((r) =>
      [r.year, r.quarter, r.run, r.level_m, r.area_km2, r.storage_million_m3, r.capacity_pct].join(','),
    ),
  ].join('\n');
  const scenarioCsv = [
    'Year,Quarter,Path,Type,Level_m,Area_km2,Storage_million_m3,Capacity_pct,P05_level_m,P25_level_m,P75_level_m,P95_level_m,P05_capacity_pct,P25_capacity_pct,P75_capacity_pct,P95_capacity_pct,Below30_simulated_pct',
    ...summaryRows().map((r) =>
      [
        r.year,
        r.q,
        r.scenario,
        r.kind,
        r.level,
        r.area,
        r.volume,
        r.capacity,
        r.level5,
        r.level25,
        r.level75,
        r.level95,
        r.capacity5,
        r.capacity25,
        r.capacity75,
        r.capacity95,
        r.below30_pct,
      ].join(','),
    ),
  ].join('\n');
  a.href = URL.createObjectURL(
    new Blob(
      [
        basinMode
          ? hydro.csv
          : exportingFuture
            ? (isRun() ? runCsv : scenarioCsv)
            : data.csv.replaceAll('M' + 'CM', 'Million Cubic Metres'),
      ],
      {
        type: 'text/csv',
      },
    ),
  );
  a.download = exportingFuture
    ? 'Ndakaini_' + (isRun() ? 'Run_' + run.number : $('scenario').value) + '_2027_2036.csv'
    : basinMode
      ? 'Catchment_flows.csv'
      : 'Ndakaini_quarterly.csv';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
};

// Responsive charts and expanded map
let oldWidth = 0,
  oldHeight = 0;
function resizePanels() {
  const { clientWidth: w, clientHeight: h } = $('map');
  if (w && h && (oldWidth !== w || oldHeight !== h)) {
    oldWidth = w;
    oldHeight = h;
    fitView();
  }
  if ($('profile').clientHeight) profile(rows[i].level);
  historyPlot();
  drawDock();
}
for (const id of ['mapTab', 'sectionTab'])
  $(id).onclick = () => {
    const section = id === 'sectionTab';

    document.querySelector('.grid')!.classList.toggle('section', section);
    $('sectionTab').classList.toggle('active', section);
    $('mapTab').classList.toggle('active', !section);
    resizePanels();
  };
const observer = new ResizeObserver(resizePanels);
for (const id of ['map', 'history', 'profile']) observer.observe($(id));
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') document.querySelector<HTMLDetailsElement>('main>details')!.open = false;
});
const dock = $('dock');
const slots = ['trendSlot', 'profileSlot', 'transport'];
const movers = [
  document.querySelector('main>article')!,
  document.querySelector('.right article')!,
  document.querySelector('.playback')!,
];
const anchors = movers.map((node) => {
  const mark = document.createComment('return');
  node.before(mark);
  return mark;
});
function drawDock() {
  if (dock.hidden) return;
  const r = rows[i],
    values = rows.map((_, k) => hydro.flow[k]?.Inflow_m3s ?? null);
  $('when').textContent =
    r.year + ' Q' + r.q + ' / ' + r.level.toFixed(2) + ' m' + (r.estimated ? ' *' : '');
  if (i >= cutoff) $('when').textContent += ' · ' + outlookLabel();
  $('when').title =
    i >= cutoff
      ? $('status').textContent!
      : r.estimated
        ? 'I estimated the water surface area from nearby quarters.'
        : 'I estimated storage and water level from satellite imagery.';
  $('flowValue').textContent = values[i] == null ? 'No data' : values[i]!.toFixed(2) + ' m\u00b3/s';
  const svg = $('flowGraph'),
    w = svg.clientWidth,
    h = svg.clientHeight;
  if (!w || !h) return;
  const top = Math.ceil(Math.max(...values.map((v) => v ?? 0))),
    bottom = h - 21;
  const X = (k: number) => 34 + (k * (w - 52)) / lastIndex,
    Y = (v: number) => bottom - ((bottom - 11) * v) / top;
  let s = '';
  for (const t of [0, 0.5, 1])
    s +=
      path('M34 ' + Y(top * t) + 'H' + (w - 18), '#36373d') +
      label(27, Y(top * t) + 3, (t * top).toFixed(1), 'end');
  values.forEach((v, k) => {
    if (k % 24 === 0) s += label(X(k), h - 4, rows[k].year);
    if (v != null)
      s += path(
        'M' + X(k) + ' ' + bottom + 'V' + Y(v),
        i === k ? '#ffe461' : '#55bcd9',
        Math.max(2, (w - 52) / 90),
      );
  });
  const gap = values.findIndex((v) => v == null);
  if (gap >= 0) s += label((X(gap) + X(lastIndex)) / 2, Y(top * 0.56), 'No data');
  svg.innerHTML = s + path('M' + X(i) + ' 3V' + (bottom + 4), '#ffe461', 1.5);
}
$('flowGraph').onclick = (e) =>
  render(
    Math.round(
      ((e.clientX - $('flowGraph').getBoundingClientRect().left - 34) * lastIndex) /
        ($('flowGraph').clientWidth - 52),
    ),
  );
$('choosePlot').onchange = () => {
  document.querySelector('.plots')!.setAttribute('data-view', $('choosePlot').value);
  resizePanels();
};
$('fold').onclick = () => {
  const hidden = document.body.classList.toggle('folded');
  $('fold').textContent = hidden ? 'Show charts' : 'Hide charts';
  resizePanels();
};
observer.observe($('flowGraph'));

// Layers panel and keyboard navigation
const panel = $('layerPanel'),
  tab = $('layersTab');
function showLayers(open: boolean) {
  panel.hidden = !open;
  tab.setAttribute('aria-expanded', String(open));
  if (!open && panel.contains(document.activeElement)) tab.focus({ preventScroll: true });
}
tab.onclick = () => showLayers(!!panel.hidden);
function outsidePanel(e: Event) {
  if (!panel.hidden && !panel.contains(e.target as Node) && !tab.contains(e.target as Node))
    showLayers(false);
}
document.addEventListener('pointerdown', outsidePanel);
document.addEventListener('focusin', outsidePanel);
for (const id of ['expand', 'home', 'basinToggle'])
  $(id).addEventListener('click', () => showLayers(false));
// Follow the view defaults until the user explicitly sets the overlay.
let polygonPreference: boolean | undefined;
$('catchmentPolygon').onchange = () => {
  polygonPreference = $('catchmentPolygon').checked;
  layers();
};
function setBasin(on: boolean) {
  $('catchmentPolygon').checked = polygonPreference ?? on;
  basinMode = on;
  document.body.classList.toggle('basinMode', on);
  $('basinToggle').textContent = on ? 'Reservoir' : 'Catchment';
  $('basinToggle').setAttribute('aria-pressed', String(on));
  $('home').textContent = on ? 'Fit basin' : 'Fit dam';
  layers();
  fitView();
}
$('basinToggle').onclick = () => setBasin(!basinMode);
function expandMap() {
  const expanded = document.querySelector('.grid')!.classList.toggle('expanded');
  document.body.classList.toggle('fullMap', expanded);
  document.body.classList.remove('folded');
  $('fold').textContent = 'Hide charts';
  if (expanded) $('map').append(credit);
  else sourceSummary.prepend(credit);
  dock.hidden = !expanded;
  if (!expanded && basinMode) setBasin(false);
  movers.forEach((node, k) => (expanded ? $(slots[k]).append(node) : anchors[k].after(node)));
  $('expand').textContent = expanded ? 'Restore' : 'Expand';
  $('expand').setAttribute('aria-pressed', String(expanded));
  resizePanels();
}
$('expand').onclick = expandMap;
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape') return;
  if (!panel.hidden) showLayers(false);
  else if (document.querySelector('.grid.expanded')) expandMap();
});
layers();
render(i);

// Story figures for Q4 2026
const flow = hydro.flow[67];
const fmt = (v: number | null, u: string) =>
  v == null ? 'No data' : v.toFixed(2) + (u === '%' ? '' : ' ') + u;
$('hydroStats').innerHTML = [
  ['Drainage area', hydro.total.toFixed(2) + ' km²'],
  ['Contributing land', hydro.area.toFixed(2) + ' km²'],
  ['Estimated inflow', fmt(flow.Inflow_m3s, 'm³/s')],
  ['Measured outflow', fmt(flow.Outflow_m3s, 'm³/s')],
  ['Runoff vs usual level', fmt(flow.Runoff_anomaly_pct, '%')],
  ['Shortfall from full capacity', fmt(flow.Storage_deficit_pct, '%')],
  ['Rainfall', fmt(flow.Rain_mm, 'mm')],
  ['Runoff', fmt(flow.Runoff_mm, 'mm')],
]
  .map(([name, value]) => '<div><small>' + name + '</small><b>' + value + '</b></div>')
  .join('');

const trendSVG =
  '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="185" viewBox="0 0 600 185" font-family="Segoe UI, sans-serif" font-size="12" fill="#d6dce4"><rect width="600" height="185" fill="#18181c"/>' +
  historyMarkup(0, 600, 185, 67, true) +
  '</svg>';
setupStory(
  storyProfile(),
  'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(trendSVG),
  (on) => {
    syncPlayback();
    if (!on) requestAnimationFrame(resizePanels);
  },
);

$('explore').addEventListener('click', () => render(cutoff));
