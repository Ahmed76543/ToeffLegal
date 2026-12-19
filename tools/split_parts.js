// Teile-Quelle (tools/parts.js) in eine JSON-Datei pro Modell aufteilen: toeffcheck/data/<id>.json
// Aufruf: node tools/split_parts.js   (aus dem Projektordner)
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'toeffcheck/index.html'), 'utf8');
const a = html.indexOf('const MODELS=['), b = html.indexOf('\n];', a) + 3;
const src = html.slice(a, b) + '\n' + fs.readFileSync(path.join(__dirname, 'parts.js'), 'utf8') + '\n;globalThis.out={MODELS,PARTS};';
const ctx = {}; vm.createContext(ctx); vm.runInContext(src, ctx);
const { MODELS, PARTS } = ctx.out;
const dir = path.join(root, 'toeffcheck/data'); fs.mkdirSync(dir, { recursive: true });
let total = 0;
for (const m of MODELS) {
  const list = PARTS.filter(p => p.fit.includes(m.id)).map(p => ({ ...p, fit: [m.id] }));
  fs.writeFileSync(path.join(dir, m.id + '.json'), JSON.stringify(list));
  total += list.length;
  console.log(m.id.padEnd(9), String(list.length).padStart(4), 'Teile', (fs.statSync(path.join(dir, m.id + '.json')).size / 1024).toFixed(0) + ' KB');
}
console.log('Teile gesamt (pro Modell gezählt):', total, ' Einträge in der Quelle:', PARTS.length);
