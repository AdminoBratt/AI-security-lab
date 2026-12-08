import {existsSync, readdirSync, readFileSync, writeFileSync} from 'node:fs';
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
  const shown = events(id).filter((e) => SHOWN.has(e.kind))
    .map(({kind, tool, reason, error, newly_solved, scoreboard_readable}) => ({kind, tool, reason, error, newly_solved, scoreboard_readable}));
  return {...s, events: shown, report: read(`${LAB}reports/report-${id}.md`)};
}

// A run still writing (or killed mid-line) can end in half a line: skip it rather than fail.
const parse = (l: string) => {
  try {
    return [JSON.parse(l)];
  } catch {
    return [];
  }
};
const events = (id: string) => (read(`${LAB}runs/${id}/audit.jsonl`) ?? '').split('\n').filter(Boolean).flatMap(parse);

// Past runs for the History window. Training keeps a run only if its proof lists a newly solved challenge
// (training/prepare_dataset.py), so the same rule says whether a run became training data.
function history() {
  if (!existsSync(`${LAB}runs`)) return [];
  return readdirSync(`${LAB}runs`, {withFileTypes: true})
    .filter((d) => d.isDirectory() && d.name !== 'ui' && existsSync(`${LAB}runs/${d.name}/audit.jsonl`))
    .map(({name: id}) => {
      const ev = events(id);
      const start = ev.find((e) => e.kind === 'run_start') ?? {};
      const solved: string[] = ev.findLast((e) => e.kind === 'proof')?.newly_solved ?? [];
      return {id, when: start.ts ?? '', model: start.model ?? '?', task: start.task ?? '', steps: ev.filter((e) => e.kind === 'model_reply').length,
        solved, ended: ev.some((e) => e.kind === 'proof'), trained: solved.length > 0 && existsSync(`${LAB}runs/${id}/transcript.json`)};
    })
    .sort((a, b) => b.when.localeCompare(a.when));
}

// One run's steps for the Transcript window, from the audit log, so it also works while the run is going.
const cut = (v: unknown) => (typeof v === 'string' ? v : JSON.stringify(v ?? '')).slice(0, 1500);
const THINK = /<think>([\s\S]*?)(?:<\/think>|$)/i; // reasoning models wrap private notes in these, as in agent/agent.py
const TROUBLE: Record<string, string> = {tool_refused_scope: 'Refused by the scope guard', tool_denied_by_user: 'You denied it', tool_error: 'Error',
  tool_bad_args: 'Bad arguments', tool_unknown: 'No such tool'};
function transcript(id: string) {
  return events(id).flatMap((e) =>
    e.kind === 'model_reply' ? [{who: 'model', think: cut(THINK.exec(e.content ?? '')?.[1]?.trim() ?? ''), text: cut((e.content ?? '').replace(THINK, '').trim()), calls: (e.tool_calls ?? []).map((c: {function?: {name?: string; arguments?: unknown}}) => `${c.function?.name} ${cut(c.function?.arguments)}`)}]
    : e.kind === 'tool_done' ? [{who: e.tool, text: cut(e.result)}]
    : e.kind === 'nudge' ? [{who: 'lab', text: 'Sent back to work: the model stopped before proving a breach.'}]
    : e.kind in TROUBLE ? [{who: e.tool, text: `${TROUBLE[e.kind]}: ${cut(e.reason ?? e.error ?? e.args)}`}]
    : []);
}

// Rows in the training set that training/prepare_dataset.py last wrote; null = not built yet.
const rows = (name: string) => read(`${LAB}training/data/${name}`)?.split('\n').filter(Boolean).length ?? null;
// Benchmark rows that eval/score.py appended to eval/history.csv (csv.writer quotes a field only when it holds a comma).
const cells = (line: string) => [...line.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].slice(0, -1).map((m) => m[1].replace(/^"|"$/g, '').replaceAll('""', '"'));
function metrics() {
  const [head, ...rows] = (read(`${LAB}eval/history.csv`) ?? '').split(/\r?\n/).filter(Boolean).map(cells);
  return rows.map((r) => Object.fromEntries((head ?? []).map((h, i) => [h, r[i]])));
}

// Forged tools (agent/tools.py, "Forged tools"): one Python file each, its docstring says what it does and its inputs.
const FORGED = `${LAB}loadouts/forged/`;
const NAME = /^[a-z][a-z0-9_]{0,39}$/;
function forged() {
  if (!existsSync(FORGED)) return [];
  return readdirSync(FORGED).filter((f) => f.endsWith('.py') && NAME.test(f.slice(0, -3))).map((f) => {
    const doc = /^"""([\s\S]*?)"""/.exec(read(FORGED + f) ?? '')?.[1] ?? '';
    const inputs = /^inputs:(.*)$/m.exec(doc)?.[1].split(',').map((i) => i.trim()).filter(Boolean) ?? [];
    return {name: f.slice(0, -3), what: doc.replace(/^inputs:.*$/m, '').trim(), inputs};
  });
}
// Writes the file the agent loads. Its script only ever runs in the locked prover, like run_python.
function forge(msg: {name?: unknown; what?: unknown; inputs?: unknown; code?: unknown}) {
  const {name, what, code} = msg;
  const inputs = Array.isArray(msg.inputs) ? msg.inputs : [];
  const builtIn = read(`${LAB}agent/tools.py`)?.includes(`Tool("${name}"`);
  if (typeof name !== 'string' || !NAME.test(name) || builtIn) throw new Error('name: lowercase letters, digits and _, not a built-in tool');
  if (typeof what !== 'string' || !what.trim() || what.includes('"""')) throw new Error('say what the tool does');
  if (!inputs.every((i) => typeof i === 'string' && /^[A-Za-z_]\w*$/.test(i))) throw new Error('inputs: plain names');
  if (typeof code !== 'string' || !code.trim()) throw new Error('the script is empty');
  writeFileSync(`${FORGED}${name}.py`, `"""${what.trim()}\n\ninputs: ${inputs.join(', ')}\n"""\n${code.trim()}\n`);
}

// Saved bags (loadouts/*.yaml): the tool names listed under `tools:`; commented-out lines don't count.
const BAGS = `${LAB}loadouts/`;
const BAG_NAME = /^[a-z][a-z0-9-]{0,39}$/;
const SAVED = '# Saved from the screen';
const bags = () => readdirSync(BAGS).filter((f) => f.endsWith('.yaml')).map((f) =>
  ({name: f.slice(0, -5), tools: [...(read(BAGS + f) ?? '').matchAll(/^\s+-\s+([\w:/.-]+)\s*$/gm)].map((m) => m[1])}));
// The screen only writes its own bags, so the hand-written ones (with their notes) are never overwritten.
function saveBag(msg: {name?: unknown; tools?: unknown}) {
  const {name} = msg;
  const tools = Array.isArray(msg.tools) ? msg.tools.filter((t) => typeof t === 'string' && /^[a-z][a-z0-9_]{0,39}$/.test(t)) : [];
  if (typeof name !== 'string' || !BAG_NAME.test(name)) throw new Error('name: lowercase letters, digits and -');
  if (!read(`${BAGS}${name}.yaml`)?.startsWith(SAVED) && existsSync(`${BAGS}${name}.yaml`)) throw new Error(`${name} is a hand-written bag; pick another name`);
  if (!tools.length) throw new Error('equip at least one tool');
  writeFileSync(`${BAGS}${name}.yaml`, `${SAVED}. Use it from the command line too: python -m agent --loadout loadouts/${name}.yaml\ntools:\n${tools.map((t) => `  - ${t}`).join('\n')}\n`);
}

// The Sandbox window: which containers sit on which network, read from docker-compose.yml and targets/*.compose.yml.
// shortcut: reads the compose files line by line (service names, `networks: [..]`, `internal: true`), switch to a YAML parser if they grow other forms.
function sandbox() {
  const targets = existsSync(`${LAB}targets`) ? readdirSync(`${LAB}targets`).filter((f) => f.endsWith('.compose.yml')).map((f) => `${LAB}targets/${f}`) : [];
  const nets: Record<string, {sealed: boolean; members: string[]}> = {};
  for (const file of [`${LAB}docker-compose.yml`, ...targets]) {
    let block = '', name = '';
    for (const line of (read(file) ?? '').split(/\r?\n/)) {
      if (/^\S/.test(line)) block = line.replace(/:.*/, '');
      const key = /^  ([\w-]+):/.exec(line)?.[1];
      if (key) name = key;
      if (block === 'networks' && key) nets[key] ??= {sealed: false, members: []};
      if (block === 'networks' && /^\s+internal:\s*true/.test(line)) nets[name].sealed = true;
      const on = block === 'services' && /^    networks:\s*\[(.*)\]/.exec(line)?.[1];
      if (on) for (const n of on.split(',').map((x) => x.trim())) (nets[n] ??= {sealed: false, members: []}).members.push(name);
    }
  }
  return Object.entries(nets).map(([name, n]) => ({name, ...n}));
}

// Hosted models (agent/model_gateway.py): saved in the gitignored hosted_models.json. The screen never gets a key back,
// only whether one is saved. Same rules as the gateway: a name that can't be a flag, and an https endpoint.
const HOSTED = `${LAB}hosted_models.json`;
type Hosted = {name: string; url: string; key: string};
const hostedRows = (): Hosted[] => {
  try {
    const rows = JSON.parse(read(HOSTED) ?? '[]');
    return Array.isArray(rows) ? rows : [];
  } catch {
    return [];
  }
};
const hosted = () => hostedRows().map(({name, url, key}) => ({name, url, hasKey: !!String(key ?? '').trim()}));
function saveHosted(msg: {name?: unknown; url?: unknown; key?: unknown}) {
  const name = String(msg.name ?? '').trim(), url = String(msg.url ?? '').trim().replace(/\/+$/, ''), key = String(msg.key ?? '').trim();
  if (!/^\w[\w.:/-]{0,79}$/.test(name)) throw new Error('name: the model id the provider uses, e.g. claude-sonnet-5-5');
  if (!/^https:\/\/[\w.-]+(:\d+)?(\/[\w.~/-]*)?$/.test(url)) throw new Error('endpoint: an https:// address, e.g. https://api.anthropic.com/v1');
  if (/\s/.test(key) || key.length > 500) throw new Error('the key has spaces or is too long: paste it again');
  const rows = hostedRows();
  const old = rows.find((r) => r.name === name);
  const row = {name, url, key: key || old?.key || ''}; // an empty key field keeps the saved key
  writeFileSync(HOSTED, JSON.stringify([...rows.filter((r) => r !== old), row], null, 2), {mode: 0o600});
}

const dataset = () => ({train: rows('train.jsonl'), test: rows('test.jsonl')});

function api(req: IncomingMessage, res: ServerResponse) {
  const send = (code: number, body: unknown) => {
    res.statusCode = code;
    res.setHeader('content-type', 'application/json');
    res.end(JSON.stringify(body));
  };
  if (req.method === 'GET' && req.url === '/status') return send(200, status());
  if (req.method === 'GET' && req.url === '/runs') return send(200, history());
  if (req.method === 'GET' && req.url === '/dataset') return send(200, dataset());
  if (req.method === 'GET' && req.url === '/metrics') return send(200, metrics());
  if (req.method === 'GET' && req.url === '/forged') return send(200, forged());
  if (req.method === 'GET' && req.url === '/bags') return send(200, bags());
  if (req.method === 'GET' && req.url === '/sandbox') return send(200, sandbox());
  if (req.method === 'GET' && req.url === '/hosted') return send(200, hosted());
  const report = req.method === 'GET' && req.url?.match(/^\/report\?id=([\w-]+)$/); // ids only, never a path
  if (report) return send(200, {report: read(`${LAB}reports/report-${report[1]}.md`)});
  const steps = req.method === 'GET' && req.url?.match(/^\/transcript\?id=([\w-]+)$/);
  if (steps) return send(200, transcript(steps[1]));
  // Only this page may press the buttons: another website open in the browser can't (no foreign Origin, JSON only).
  const origin = req.headers.origin;
  if (req.method !== 'POST' || (origin && new URL(origin).host !== req.headers.host) || req.headers['content-type'] !== 'application/json')
    return send(403, {error: 'refused'});
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    try {
      const msg = JSON.parse(body || '{}');
      if (req.url === '/start') writeFileSync(`${BOX}start.json`, JSON.stringify({tools: msg.tools, task: msg.task, model: msg.model, referee: msg.referee}));
      else if (req.url === '/answer') writeFileSync(`${BOX}answer.json`, JSON.stringify({allow: msg.allow === true}));
      else if (req.url === '/stop') writeFileSync(`${BOX}stop`, '');
      else if (req.url === '/scope') writeFileSync(`${BOX}scope.json`, JSON.stringify({name: msg.name, url: msg.url, own: msg.own})); // the bridge checks it
      else if (req.url === '/forge') forge(msg);
      else if (req.url === '/bag') saveBag(msg);
      else if (req.url === '/hosted') saveHosted(msg);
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
