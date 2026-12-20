// Teile-Quelle (tools/parts.js) in eine JSON-Datei pro Modell aufteilen: toeffcheck/data/<id>.json
// Aufruf: node tools/split_parts.js   (aus dem Projektordner)
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'toeffcheck/index.html'), 'utf8');
const a = html.indexOf('const MODELS=['), b = html.indexOf('\n];', a) + 3;
const src = html.slice(a, b) + '\n' + fs.readFileSync(path.join(__dirname, 'parts.js'), 'utf8') + '\n;globalThis.out={MODELS,PARTS};';
const ctx = {}; vm.createContext(ctx); vm.runInContext(src, ctx);
const { MODELS, PARTS } = ctx.out;
// Use the same model keys for photos on the category pages and in the store.
const mapping = html.match(/^const SEO=(\{.+\});$/m);
if (!mapping) throw Error('Modellzuordnung fehlt');
const slugs = vm.runInNewContext('('+mapping[1]+')');
const modelsBySlug = Object.fromEntries(Object.entries(slugs).map(([id, slug])=>[slug,id]));
// Older editorial lists can refer to a different bike for the same article.
// Reuse only the photo, never the price or the fitment of that other bike.
const byNumber = Object.create(null);
for(const p of PARTS){
  const id = p.url?.match(/[?&]filter_article_number=(\d+)\b/)?.[1];
  if(!id || !p.img || !/^https:\/\/(?:www\.)?louis-moto\.ch\//.test(p.url))continue;
  const key=p.br.toLowerCase()+'/'+id;
  byNumber[key]=key in byNumber && byNumber[key]!==p.img ? null : p.img;
}
fs.writeFileSync(path.join(root, 'toeffcheck/img/atelier/model-ids.json'), JSON.stringify({models:modelsBySlug,byNumber}));
const dir = path.join(root, 'toeffcheck/data'); fs.mkdirSync(dir, { recursive: true });
let total = 0;
for (const m of MODELS) {
  const list = PARTS.filter(p => p.fit.includes(m.id)).map(p => ({ ...p, fit: [m.id] }));
  fs.writeFileSync(path.join(dir, m.id + '.json'), JSON.stringify(list));
  total += list.length;
  console.log(m.id.padEnd(9), String(list.length).padStart(4), 'Teile', (fs.statSync(path.join(dir, m.id + '.json')).size / 1024).toFixed(0) + ' KB');
}
console.log('Teile gesamt (pro Modell gezählt):', total, ' Einträge in der Quelle:', PARTS.length);
