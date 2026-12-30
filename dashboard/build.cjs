const fs = require('node:fs');
const es = require('esbuild');

const options = {
  entryPoints: ['main.ts'],
  bundle: true,
  target: 'es2022',
};

// Story needs the latest catchment readings without downloading the full terrain layer.
const hydro = require('../Data/Outputs/Dashboard/hydro.json');
const forest = require('../Data/Outputs/Dashboard/forest.json');
const overlap = forest.features[0].properties;
const forestShare =
  'Forest reserve within the catchment · ' +
  overlap.overlap_km2.toFixed(2) +
  ' km² (' +
  overlap.share.toFixed(1) +
  '%)';
const flow = hydro.flow.at(-1);
const fmt = (value, unit) =>
  value == null ? 'No data' : value.toFixed(2) + (unit === '%' ? '' : ' ') + unit;
const stats = [
  ['Drainage area', fmt(hydro.total, 'km²')],
  ['Contributing land', fmt(hydro.area, 'km²')],
  ['Estimated inflow', fmt(flow.Inflow_m3s, 'm³/s')],
  ['Measured outflow', fmt(flow.Outflow_m3s, 'm³/s')],
  ['Runoff vs usual level', fmt(flow.Runoff_anomaly_pct, '%')],
  ['Shortfall from full capacity', fmt(flow.Storage_deficit_pct, '%')],
  ['Rainfall', fmt(flow.Rain_mm, 'mm')],
  ['Runoff', fmt(flow.Runoff_mm, 'mm')],
]
  .map(([name, value]) => '<div><small>' + name + '</small><b>' + value + '</b></div>')
  .join('');

const logo = fs.readFileSync('dam.svg', 'utf8').trim();
const template = fs
  .readFileSync('index.html', 'utf8')
  .replace('<div id="forestShare"></div>', '<div id="forestShare">' + forestShare + '</div>')
  .replace('<div id="hydroStats"></div>', '<div id="hydroStats">' + stats + '</div>')
  .replace('/*THEME*/', () => fs.readFileSync('theme.css', 'utf8') + '\n' + require('./icons.cjs'))
  .replace('/*LIB*/', () =>
    fs.readFileSync('node_modules/maplibre-gl/dist/maplibre-gl.css', 'utf8'),
  )
  .replace('<!--DAM_LOGO-->', logo.replace('<svg ', '<svg aria-hidden="true" '))
  .replace(
    'href="dam.svg"',
    'href="data:image/svg+xml;base64,' + Buffer.from(logo).toString('base64') + '"',
  );

// Keep a standalone copy for offline use, including all imagery.
const js = es.buildSync({ ...options, write: false }).outputFiles[0].text;
const offline = template
  .replace('/*APP*/', () => js.replace(/<\/script/gi, '<\\/script'))
  .replace(
    /story-(dam|forest|basin|low|high)\.jpg/g,
    (file) => 'data:image/jpeg;base64,' + fs.readFileSync(file).toString('base64'),
  );

if (!process.argv.includes('--hosted-only')) fs.writeFileSync('Ndakaini_Offline.html', offline);

// The hosted story loads the map module only when a reader opens Analysis.
// Resolve each hosted layer from the notebook outputs on page load.
// The standalone build above still embeds the same JSON for offline use.
const liveLayers = {
  name: 'dashboard-layers',
  setup(build) {
    build.onLoad({ filter: /[\\/]Outputs[\\/]Dashboard[\\/][^\\/]+\.json$/ }, ({ path }) => {
      const file = require('node:path').basename(path);
      return {
        loader: 'js',
        contents: `
          const url = new URL('../../Data/Outputs/Dashboard/${file}', import.meta.url);
          const response = await fetch(url, { cache: 'no-cache' });
          if (!response.ok) throw new Error('Cannot load ${file}: ' + response.status);
          export default await response.json();
        `,
      };
    });
  },
};
async function buildHosted() {
await es.build({
  ...options,
  plugins: [liveLayers],
  outdir: 'web',
  format: 'esm',
  splitting: true,
  chunkNames: '[name]',
  minify: true,
});
const hosted = template
  .replace(
    '</head>',
    `  <link rel="preload" as="image" href="story-dam.jpg" />
    <link rel="modulepreload" href="web/main.js" />
    <link rel="modulepreload" href="web/chunk.js" />
  </head>`,
  )
  .replace(
    '/*APP*/',
    `if (location.protocol === 'file:') {
        location.replace('Ndakaini_Offline.html');
      } else {
        import('./web/main.js').catch(error => {
          console.error(error);
          const message = document.createElement('p');
          message.setAttribute('role', 'alert');
          message.textContent = 'Could not load the dashboard data. Check Data/Outputs/Dashboard and reload.';
          document.body.replaceChildren(message);
        });
      }`,
  );
fs.writeFileSync('Ndakaini_Dashboard.html', hosted);
fs.writeFileSync(
  '../index.html',
  hosted.replace('<head>', '<head>\n    <base href="./dashboard/" />'),
);
}
buildHosted().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
require('./sync-readme.cjs');
