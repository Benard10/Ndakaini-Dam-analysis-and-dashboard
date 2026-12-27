const fs = require('node:fs');
const es = require('esbuild');

const js = es.buildSync({
  entryPoints: ['app.ts'],
  bundle: true,
  write: false,
  target: 'es2022',
}).outputFiles[0].text;

const logo = fs.readFileSync('dam.svg', 'utf8').trim();
const html = fs
  .readFileSync('index.html', 'utf8')
  .replace('/*THEME*/', () => fs.readFileSync('theme.css', 'utf8'))
  .replace('/*LIB*/', () =>
    fs.readFileSync('node_modules/maplibre-gl/dist/maplibre-gl.css', 'utf8'),
  )
  .replace('/*APP*/', () => js.replace(/<\/script/gi, '<\\/script'))
  .replace('<!--DAM_LOGO-->', logo.replace('<svg ', '<svg aria-hidden="true" '))
  .replace(
    'href="dam.svg"',
    'href="data:image/svg+xml;base64,' + Buffer.from(logo).toString('base64') + '"',
  )
  .replace(
    /story-(dam|forest|basin|history|profile|low|high)\.jpg/g,
    (file) => 'data:image/jpeg;base64,' + fs.readFileSync(file).toString('base64'),
  );

fs.writeFileSync('Ndakaini_Dashboard.html', html);
require('./sync-readme.cjs');
