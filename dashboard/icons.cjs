// Original 16-unit line icons. Generate CSS masks at build time so changing
// a button's text doesn't remove its icon. No runtime font or image requests.
const icons = [
  ['#storyMode', 'M8 4Q5 2 1 3v10q4-1 7 1 3-2 7-1V3q-4-1-7 1v10'],
  ['#analysisMode, #sectionTab', 'M2 2v12h12M4 10l3-4 3 2 4-5'],
  ['#export', 'M8 1v9m-4-4 4 4 4-4M2 10v4h12v-4'],
  ['#mapTab, .mapBase label', 'M1.5 4 6 2l4 2 4.5-2v10L10 14l-4-2-4.5 2ZM6 2v10m4-8v10'],
  ['#layersTab', 'M1 5l7-3.5L15 5l-7 3.5ZM1 8l7 3.5L15 8M1 11l7 3.5 7-3.5'],
  ['#closeLayers', 'M3.5 3.5l9 9m0-9-9 9'],
  ['#expand', 'M2 6V2h4m4 0h4v4m0 4v4h-4m-4 0H2v-4'],
  ['#expand[aria-pressed=true]', 'M6 2v4H2m8-4v4h4M2 10h4v4m8-4h-4v4'],
  ['#home', 'M8 1v3m0 8v3M1 8h3m8 0h3M13 8a5 5 0 1 1-10 0 5 5 0 1 1 10 0M9 8a1 1 0 1 1-2 0 1 1 0 1 1 2 0'],
  ['#basinToggle, .layerOptions label:has(#catchmentPolygon)', 'M2 6l4-4 4 1 4 5-2 5-5 1-5-3ZM6 5l3 4 2-2M9 9l-2 5'],
  ['#motion', 'M4 2.5 13 8l-9 5.5Z'],
  ['#motion[aria-pressed=true]', 'M5 3v10m6-10v10'],
  ['#earlier, #prev', 'M10.5 2.5 5 8l5.5 5.5'],
  ['#later, #next', 'M5.5 2.5 11 8l-5.5 5.5'],
  ['#fold', 'M3 6l5 5 5-5'],
  ['.folded #fold', 'M3 10l5-5 5 5'],
  ['.layerOptions label:has(#water)', 'M8 1.5C6 5 3 7.5 3 10a5 5 0 0 0 10 0c0-2.5-3-5-5-8.5ZM5.5 10q0 2 2 2.5'],
  ['.layerOptions label:has(#waves)', 'M1 5q2-2 4 0t4 0 4 0l2-.5M1 9q2-2 4 0t4 0 4 0l2-.5M1 13q2-2 4 0t4 0 4 0l2-.5'],
  ['.layerOptions label:has(#outlookToggle)', 'M2 5l2-2m3-1 3 .5m2 1.5 2 3m0 3-2 3m-3 1-3-.5M4 12l-2-2m0-2V7'],
  ['.layerOptions label:has(#forestToggle)', 'M8 1 3.5 7H6l-4 5h12l-4-5h2.5ZM8 12v3'],
  ['.layerOptions label:has(#streams)', 'M2 1q0 4 4 5t3 5l-1 4M13 2q0 4-4 6M5 2l1 4'],
  ['.layerOptions label:has(#flowLabels)', 'M2 2h6l7 7-6 6-7-7ZM6 5a1 1 0 1 1-2 0 1 1 0 1 1 2 0'],
  ['.layerOptions label:has(#line)', 'M1 3v10h14M2 5l4 6h4l4-8M5 6h6'],
  ['main > details > summary', 'M14.5 8a6.5 6.5 0 1 1-13 0 6.5 6.5 0 1 1 13 0M8 7v4m0-7v.4'],
];
module.exports = icons.map(([selectors, path]) => {
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" fill="none" stroke="black" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"><path d="' + path + '"/></svg>';
  const rules = selectors.split(', ').map(s => s + '::before').join(', ');
  return rules + ' { --glyph: url("data:image/svg+xml,' + encodeURIComponent(svg) + '"); }';
}).join('\n');
