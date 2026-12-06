import {existsSync, readFileSync, writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import type {IncomingMessage, ServerResponse} from 'node:http';
import react from '@vitejs/plugin-react';
import {defineConfig, type Plugin} from 'vite';

// The lab's mailbox to the bridge (agent/ui_bridge.py), which runs inside the sealed toolbox.
const LAB = fileURLToPath(new URL('..', import.meta.url));
const BOX = `${LAB}runs/ui/`;
const SHOWN = new Set(['tool_start', 'tool_denied_by_user', 'tool_refused_scope', 'tool_bad_args', 'tool_error', 'tool_unknown', 'proof']);

const read = (path: string) => (existsSync(path) ? readFileSync(path, 'utf8') : null);

function status() {
  const raw = read(`${BOX}status.json`);
  if (!raw) return {state: 'offline'};
  const s = JSON.parse(raw);
  const id = /^[\w-]+$/.test(s.run_id ?? '') ? s.run_id : null; // never a path from the file into the filesystem
  if (!id) return s;
  const events = (read(`${LAB}runs/${id}/audit.jsonl`) ?? '').split('\n').filter(Boolean).map((l) => JSON.parse(l))
    .filter((e) => SHOWN.has(e.kind))
    .map(({kind, tool, reason, error, newly_solved, scoreboard_readable}) => ({kind, tool, reason, error, newly_solved, scoreboard_readable}));
  return {...s, events, report: read(`${LAB}reports/report-${id}.md`)};
}

function api(req: IncomingMessage, res: ServerResponse) {
  const send = (code: number, body: unknown) => {
    res.statusCode = code;
    res.setHeader('content-type', 'application/json');
    res.end(JSON.stringify(body));
  };
  if (req.method === 'GET' && req.url === '/status') return send(200, status());
  // Only this page may press the buttons: another website open in the browser can't (no foreign Origin, JSON only).
  const origin = req.headers.origin;
  if (req.method !== 'POST' || (origin && new URL(origin).host !== req.headers.host) || req.headers['content-type'] !== 'application/json')
    return send(403, {error: 'refused'});
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    try {
      const msg = JSON.parse(body || '{}');
      if (req.url === '/start') writeFileSync(`${BOX}start.json`, JSON.stringify({tools: msg.tools, task: msg.task, model: msg.model}));
      else if (req.url === '/answer') writeFileSync(`${BOX}answer.json`, JSON.stringify({allow: msg.allow === true}));
      else if (req.url === '/stop') writeFileSync(`${BOX}stop`, '');
      else return send(404, {error: 'unknown'});
      send(200, {ok: true});
    } catch (e) {
      send(400, {error: String(e)});
    }
  });
}

const labApi = (): Plugin => ({
  name: 'lab-api',
  configureServer: (server) => void server.middlewares.use('/api', api),
  configurePreviewServer: (server) => void server.middlewares.use('/api', api),
});

// Relative paths so the built page opens from any folder.
export default defineConfig({plugins: [react(), labApi()], base: './'});
