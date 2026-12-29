const fs = require('node:fs');
const path = require('node:path');

// The project guide is canonical. Rebase local links for the dashboard folder.
const guide = fs.readFileSync(path.join(__dirname, '..', 'README.md'), 'utf8');
const rebase = (target) =>
  target.startsWith('dashboard/') ? target.slice('dashboard/'.length) || './' : '../' + target;
const local = guide
  .replace(/\]\((?![a-z]+:|#|\/)([^)]+)\)/gi, (_, target) => '](' + rebase(target) + ')')
  .replace(/(\b(?:src|href)=")(?![a-z]+:|#|\/)([^"]+)"/gi, (_, prefix, target) =>
    prefix + rebase(target) + '"'
  );
fs.writeFileSync(path.join(__dirname, 'README.md'), local);
