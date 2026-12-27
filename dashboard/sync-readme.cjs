const fs = require('node:fs');
const path = require('node:path');

// The project guide is canonical. Rebase local links for the dashboard folder.
const guide = fs.readFileSync(path.join(__dirname, '..', 'README.md'), 'utf8');
const local = guide.replace(/\]\((?![a-z]+:|#|\/)([^)]+)\)/gi, (_, target) =>
  target.startsWith('dashboard/') ? '](' + (target.slice('dashboard/'.length) || './') + ')' : '](../' + target + ')'
);
fs.writeFileSync(path.join(__dirname, 'README.md'), local);
