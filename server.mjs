// Serves the town, and passes questions to DeepSeek with the owner's key so visitors never need (or see) one.
// Run: node server.mjs    The key and limits live in .env, which is read again whenever it changes and is never served.
import {createServer} from 'node:http';
import {readFile, stat} from 'node:fs/promises';
import {readFileSync, statSync} from 'node:fs';
import {extname, join} from 'node:path';
import {gzipSync} from 'node:zlib';
import {fileURLToPath} from 'node:url';

const ROOT = fileURLToPath(new URL('.', import.meta.url)), HOST = process.env.HOST || '127.0.0.1', PORT = +process.env.PORT || 3000;
const API = process.env.DEEPSEEK_URL || 'https://api.deepseek.com/chat/completions', MODEL = 'deepseek-flash';

// ---------- settings: .env, or the host's own settings page ----------
let seen = 0, file = {};
function setting(name, usual) {
  let at = 0;
  try { at = statSync(ROOT + '.env').mtimeMs } catch {}
  if (at !== seen) { seen = at; file = {}; if (at) for (const l of readFileSync(ROOT + '.env', 'utf8').split('\n')) { const m = /^\s*([A-Z_]+)\s*=\s*(.*?)\s*$/.exec(l); if (m) file[m[1]] = m[2].replace(/^(["'])(.*)\1$/, '$2') } }
  return process.env[name] || file[name] || usual;
}

// ---------- the town's files: only these, so nothing else in the folder can be fetched ----------
const FILES = new Set(['index.html', 'world.js', 'town.js', 'notes.js', 'obsidian.js', 'people.js', 'shops.js']), FOLDERS = new Set(['world', 'lib', 'covers']);
const TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.gz': 'application/octet-stream'};
const zipped = new Map();
async function serve(req, res, path) {
  let name; try { name = decodeURIComponent(path).slice(1) || 'index.html' } catch { name = '' }
  const parts = name.split('/'), ok = parts.length === 1 ? FILES.has(name) : FOLDERS.has(parts[0]) && parts.every(p => /^[\w-][\w.-]*$/.test(p)), type = TYPES[extname(name)];
  const at = ok && type && await stat(join(ROOT, name)).catch(() => null);
  if (!at || !at.isFile()) return res.writeHead(404, {'content-type': 'text/plain'}).end('Not found');
  const text = /text|json/.test(type), zip = text && /\bgzip\b/.test(req.headers['accept-encoding'] || ''), tag = `"${at.size.toString(36)}-${Math.round(at.mtimeMs).toString(36)}${zip ? 'z' : ''}"`;
  const head = {'content-type': type, etag: tag, 'cache-control': 'no-cache', 'x-content-type-options': 'nosniff', ...(text ? {vary: 'accept-encoding'} : {})};
  if (req.headers['if-none-match'] === tag) return res.writeHead(304, head).end();
  let body = zip && zipped.get(name + tag);
  if (!body) { body = await readFile(join(ROOT, name)); if (zip) zipped.set(name + tag, body = gzipSync(body)) }
  res.writeHead(200, {...head, 'content-length': body.length, ...(zip ? {'content-encoding': 'gzip'} : {})}).end(req.method === 'HEAD' ? undefined : body);
}

// ---------- questions and quizzes ----------
let today = '', total = 0, people = new Map();
/** Counts a question against this visitor's and the whole town's daily allowance. Says why if it is over. */
function allow(who) {
  const d = new Date().toISOString().slice(0, 10), now = Date.now();
  if (d !== today) { today = d; total = 0; people = new Map() }
  const p = people.get(who) || {n: 0, last: []};
  p.last = p.last.filter(t => now - t < 60e3);
  if (p.last.length >= +setting('PER_MINUTE', 10)) return 'slow';
  if (p.n >= +setting('PER_PERSON', 60) || total >= +setting('PER_DAY', 1000)) return 'done';
  p.n++; p.last.push(now); total++; people.set(who, p);
}
const visitor = req => (setting('TRUST_PROXY') === '1' && req.headers['x-forwarded-for']?.split(',').at(-1).trim()) || req.socket.remoteAddress;
const reply = (res, status, body, head = {}) => res.writeHead(status, {'content-type': 'application/json', 'cache-control': 'no-store', ...head}).end(JSON.stringify(body));
async function read(req, most) { const all = []; let n = 0; for await (const c of req) { if ((n += c.length) > most) throw Error('big'); all.push(c) } return JSON.parse(Buffer.concat(all)) }
const good = m => Array.isArray(m) && m.length > 0 && m.length <= 20 && m.every(x => ['system', 'user', 'assistant'].includes(x?.role) && typeof x.content === 'string') && m.reduce((n, x) => n + x.content.length, 0) <= 40000;

async function chat(req, res, cors) {
  const key = setting('DEEPSEEK_API_KEY'), stop = new AbortController; let ask;
  if (!key) return reply(res, 503, {why: 'off'}, cors);
  if (!/^application\/json/.test(req.headers['content-type'] || '')) return reply(res, 415, {why: 'bad'}, cors);
  try { ask = await read(req, 200e3) } catch { return reply(res, 400, {why: 'bad'}, {...cors, connection: 'close'}) }
  if (!good(ask?.messages)) return reply(res, 400, {why: 'bad'}, cors);
  const no = allow(visitor(req)); if (no) return reply(res, 429, {why: no}, cors);
  res.on('close', () => stop.abort()); const slow = setTimeout(() => stop.abort(), 90e3), stream = !!ask.stream;
  try {
    const r = await fetch(API, {method: 'POST', signal: stop.signal, headers: {'content-type': 'application/json', authorization: 'Bearer ' + key}, body: JSON.stringify({model: MODEL, messages: ask.messages.map(({role, content}) => ({role, content})), max_tokens: Math.max(1, Math.min(2500, Math.floor(ask.max) || 1500)), thinking: {type: 'disabled'}, stream, ...(stream ? {} : {response_format: {type: 'json_object'}})})});
    if (!r.ok) { console.error(`DeepSeek said ${r.status}: ${{401: 'the key in .env was not accepted', 402: 'the DeepSeek account is out of credit', 429: 'too many questions at once'}[r.status] || 'try again later'}`); return reply(res, r.status === 429 ? 429 : 503, {why: r.status === 429 ? 'slow' : 'off'}, cors) }
    res.writeHead(200, {'content-type': stream ? 'text/event-stream' : 'application/json', 'cache-control': 'no-store', 'x-accel-buffering': 'no', ...cors});
    for await (const c of r.body) res.write(c);
    res.end();
  } catch (e) { if (res.headersSent || res.destroyed) res.destroy(); else { console.error('DeepSeek could not be reached:', e.message); reply(res, 503, {why: 'off'}, cors) } } finally { clearTimeout(slow) }
}

// ---------- one door for everything ----------
export const server = createServer((req, res) => {
  const path = (req.url || '/').split('?')[0], from = req.headers.origin, app = from === 'lantern://town', cors = app ? {'access-control-allow-origin': from, vary: 'origin'} : {};
  (async () => {
    if (path.startsWith('/api/')) {
      let own = !from || app; try { own ||= new URL(from).host === req.headers.host } catch {}
      if (!own) return reply(res, 403, {why: 'bad'});      // other websites may not spend this key
      if (req.method === 'OPTIONS') return res.writeHead(204, {...cors, 'access-control-allow-headers': 'content-type', 'access-control-allow-methods': 'POST'}).end();
      if (path === '/api/ready' && req.method === 'GET') return reply(res, 200, {ai: !!setting('DEEPSEEK_API_KEY')}, cors);
      if (path === '/api/chat' && req.method === 'POST') return await chat(req, res, cors);
      return reply(res, 404, {why: 'bad'}, cors);
    }
    if (req.method !== 'GET' && req.method !== 'HEAD') return res.writeHead(405).end();
    await serve(req, res, path);
  })().catch(e => { console.error(e); res.headersSent ? res.destroy() : res.writeHead(500).end() });
});
server.listen(PORT, HOST, () => console.log(`Lantern Row is at http://localhost:${PORT}\n${setting('DEEPSEEK_API_KEY') ? 'The people answer with the key in .env.' : 'No DeepSeek key in .env yet, so visitors are asked for their own.'}`));
