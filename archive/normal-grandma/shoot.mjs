import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const { chromium } = createRequire('/root/claude-animation-skills/kit/package.json')('playwright');
const root = path.resolve('site'), mime = { '.html': 'text/html', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); fs.readFile(p, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': mime[path.extname(p)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const [, , q, list] = process.argv; const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const pg = await b.newPage(); pg.setDefaultTimeout(600000);
pg.on('pageerror', (e) => console.log('E:', String(e).slice(0, 500))); pg.on('console', (m) => m.type() === 'error' && console.log('C:', m.text().slice(0, 400)));
fs.mkdirSync('raw', { recursive: true });
for (const n of list.split(',')) { const t = Date.now(); await pg.goto(`http://localhost:${srv.address().port}/index.html?q=${q}`); await pg.waitForFunction('window.ready===1', null, { timeout: 30000 }); const r = await pg.evaluate((n) => window.shot(n), +n); fs.writeFileSync(`raw/${n}.png`, Buffer.from(r.col.split(',')[1], 'base64')); fs.writeFileSync(`raw/${n}d.png`, Buffer.from(r.dep.split(',')[1], 'base64')); fs.writeFileSync(`raw/${n}.json`, JSON.stringify({ focus: r.focus, sepia: r.sepia, mb: r.mb, dof: r.dof })); console.log(n, ((Date.now() - t) / 1000).toFixed(0) + 's'); }
await b.close(); srv.close();
