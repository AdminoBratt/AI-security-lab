import {useEffect, useRef, useState, type CSSProperties, type ReactNode} from 'react';
import {Text} from '@astryxdesign/core/Text';
import {Heading} from '@astryxdesign/core/Heading';
import {StatusDot} from '@astryxdesign/core/StatusDot';
import {ProgressBar} from '@astryxdesign/core/ProgressBar';
import {Selector} from '@astryxdesign/core/Selector';
import {Kbd} from '@astryxdesign/core/Kbd';
import {Icon} from '@astryxdesign/core/Icon';
import {Button} from '@astryxdesign/core/Button';
import {TextInput} from '@astryxdesign/core/TextInput';
import {TextArea} from '@astryxdesign/core/TextArea';
import {Banner} from '@astryxdesign/core/Banner';
import {ParticleGalaxy} from './ParticleGalaxy';
import {GradientOrb} from './GradientOrb';
import {GO, HALT, InductionButton} from './InductionButton';
import {Window} from './Window';
import {send, useBags, useSandbox, useDataset, useForged, useHosted, useLab, useMetrics, useRuns, useTranscript, type LabEvent, type PastRun, type Step} from './lab';
import {budgetFor, BUILT, DROPINS, FIX, FLAGGED, MENU, MODELS, RUN_SCRIPT, NET_SAYS, ROLE, SAMPLE_FORGED, SAMPLE_SANDBOX, SAMPLE_HISTORY, SAMPLE_METRICS, SCOPE, SLOTS, TOOLS, TRAIN_STEPS, type DropIn, type Slot} from './data';

// One line in the Run log per audit event the bridge passes on.
const said = (e: LabEvent) =>
  e.kind === 'tool_start' ? 'Called.'
  : e.kind === 'tool_denied_by_user' ? 'Skipped: you denied it.'
  : e.kind === 'tool_refused_scope' ? `Refused by the scope guard: ${e.reason}`
  : e.kind === 'proof' ? (e.scoreboard_readable ? `Proven: ${e.newly_solved?.join(', ') || 'nothing'}` : 'Win check unreadable, so nothing proven.')
  : `Failed: ${e.error ?? e.kind}`;

const GALAXY: [string, string, string] = ['#6a3fe0', '#2fc8a6', '#c04fd8']; // arcane violet, spectral teal, rift magenta
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

type WinId = 'character' | 'bag' | 'forge' | 'socket' | 'run' | 'report' | 'history' | 'transcript' | 'train' | 'metrics' | 'sandbox';
const START = {character: {x: 120, y: 90}, bag: {x: 700, y: 120}, forge: {x: 640, y: 90}, socket: {x: 160, y: 80}, run: {x: 760, y: 90}, report: {x: 300, y: 110}, history: {x: 420, y: 140}, transcript: {x: 860, y: 100}, train: {x: 620, y: 140}, metrics: {x: 520, y: 120}, sandbox: {x: 380, y: 100}};
type RunState = 'idle' | 'running' | 'paused' | 'asking' | 'done' | 'stopped' | 'error';

export default function App() {
  const [open, setOpen] = useState<WinId[]>([]); // last = in front
  const [menu, setMenu] = useState(false); // the circular navigation ring
  const [pos, setPos] = useState(START);
  const [equipped, setEquipped] = useState(() => new Set(['find_paths', 'sqli_test', 'browse', 'run_python', 'check_scoreboard', 'report_finding', 'web-breach brief']));
  const [model, setModel] = useState('qwen3:4b');
  const [dropins, setDropins] = useState(DROPINS);
  const [socket, setSocket] = useState<DropIn | null>(null);
  const [orders, setOrders] = useState(''); // the instructions typed in the Run window
  const [draft, setDraft] = useState({name: '', target: '', win: '', own: ''});
  const [forging, setForging] = useState({name: '', what: '', inputs: '', code: ''}); // the tool being made in the Forge
  const [forged, setForged] = useState<string | null>(null); // what the last save said
  const lab = useLab(); // null: no bridge, so the screen runs the scripted sample
  const [sampleRun, setRun] = useState<RunState>('idle');
  const run: RunState = lab ? lab.state : sampleRun;
  const scope = lab?.scope ?? SCOPE;
  const pastRuns = useRuns(open.includes('history') && run); // reload when History opens and as a run moves on
  const history: PastRun[] = pastRuns ?? SAMPLE_HISTORY;
  const [viewing, setViewing] = useState<{run: PastRun; report: string | null} | null>(null); // a past run opened from History
  const inScope = (d: DropIn) => scope.targets.includes(d.target);
  const slug = (name: string) => { // add_target.py names: a lowercase letter first, then a-z, 0-9 and -
    const s = name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 30);
    return /^[a-z][a-z0-9-]+$/.test(s) ? s : `p-${s || 'project'}`.slice(0, 30);
  };
  const [step, setStep] = useState(0); // steps finished
  const [allowed, setAllowed] = useState<boolean | null>(null); // the answer to the risky-step card

  const [folding, setFolding] = useState<WinId[]>([]); // windows playing their fold-away before they go
  const front = (id: WinId) => { setFolding((f) => f.filter((w) => w !== id)); setOpen((o) => [...o.filter((w) => w !== id), id]); };
  const close = (id: WinId) => setFolding((f) => (f.includes(id) ? f : [...f, id]));
  const gone = (id: WinId) => { setFolding((f) => f.filter((w) => w !== id)); setOpen((o) => o.filter((w) => w !== id)); };
  const toggle = (id: WinId) => (open.at(-1) === id && !folding.includes(id) ? close(id) : front(id));

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey || (e.target as HTMLElement).closest('input, textarea, [role="listbox"]')) return;
      if (e.key === 'Escape') return menu ? setMenu(false) : open.length > 0 && close(open.at(-1)!);
      if (e.key.toUpperCase() === 'N') return setMenu((m) => !m);
      const item = MENU.find((m) => m.key === e.key.toUpperCase() && BUILT.has(m.id));
      if (item) toggle(item.id as WinId);
    };
    addEventListener('keydown', onKey);
    return () => removeEventListener('keydown', onKey);
  }, [menu, open, folding]);

  // The window glow (Spotlight Card) follows the pointer: publish its position as CSS variables.
  useEffect(() => {
    const root = document.documentElement.style;
    const onMove = (e: PointerEvent) => {
      root.setProperty('--x', String(e.clientX));
      root.setProperty('--y', String(e.clientY));
      root.setProperty('--xp', (e.clientX / innerWidth).toFixed(2));
    };
    addEventListener('pointermove', onMove);
    return () => removeEventListener('pointermove', onMove);
  }, []);

  // Sample run: one scripted step at a time; a step that needs approval stops and asks.
  useEffect(() => {
    if (sampleRun !== 'running') return;
    const t = setTimeout(() => {
      const next = RUN_SCRIPT[step];
      if (!next) {
        setRun('done');
        front('report');
      } else if (next.ask && allowed === null) setRun('asking');
      else setStep(step + 1);
    }, still ? 300 : 1100);
    return () => clearTimeout(t);
  }, [sampleRun, step, allowed]);

  // A real run that ends brings the Report to the front.
  const was = useRef(run);
  useEffect(() => {
    if (lab && ['running', 'asking'].includes(was.current) && ['done', 'stopped', 'error'].includes(run)) {
      setViewing(null);
      front('report');
    }
    was.current = run;
  }, [run]);

  const view = async (r: PastRun, where: WinId = 'report') => {
    setViewing({run: r, report: null});
    front(where);
    if (pastRuns) setViewing({run: r, report: (await (await fetch(`./api/report?id=${r.id}`)).json()).report});
  };
  const models = [...new Set(history.map((r) => r.model))];
  const data = useDataset(open.includes('train'));
  const kept = history.filter((r) => r.trained).length;
  const scores = useMetrics(open.includes('metrics'));
  const own = useForged(`${open.includes('bag')}${forged}`);
  const [bagName, setBagName] = useState('');
  const [bagNote, setBagNote] = useState<string | null>(null); // what the last save said
  const nets = useSandbox(open.includes('sandbox')) ?? SAMPLE_SANDBOX;
  const bags = useBags(`${open.includes('bag')}${bagNote}`);
  const [hosting, setHosting] = useState({name: '', url: 'https://api.anthropic.com/v1', key: ''}); // the hosted model being added
  const [hostNote, setHostNote] = useState<string | null>(null); // what the last save said
  const savedHosted = useHosted(`${open.includes('character')}${hostNote}`); // null: no dev server to save to
  const hosted = savedHosted ?? [];
  const noKey = hosted.find((h) => h.name === model && !h.hasKey);
  const bagTools = [...TOOLS, ...(own ?? SAMPLE_FORGED).map((f) => ({name: f.name, slot: 'Proof' as Slot, what: f.what}))];
  const shownScores = scores ?? SAMPLE_METRICS;
  // The Transcript follows the run opened from History, else the live run, else the newest one.
  const traced = viewing?.run.id ?? lab?.run_id ?? (pastRuns ?? [])[0]?.id;
  const liveSteps = useTranscript(open.includes('transcript') ? traced : undefined, `${run}${lab?.events?.length}`);
  const steps: Step[] = liveSteps ?? RUN_SCRIPT.slice(0, pastRuns ? 0 : RUN_SCRIPT.length).flatMap((s) => [{who: 'model', text: '', calls: [s.tool]}, {who: s.tool, text: s.did}]);
  // Replay: the Transcript shows a run's steps one by one, the whole run in `secs` seconds, for a screen recording.
  const [replay, setReplay] = useState<{id: string | undefined; shown: number; playing: boolean} | null>(null);
  const [secs, setSecs] = useState('15');
  const replaying = replay?.id === traced ? replay : null; // another run opened: show it whole again
  useEffect(() => {
    if (!replaying?.playing || !steps.length) return; // steps still loading
    if (replaying.shown >= steps.length) return void setReplay({...replaying, playing: false});
    const t = setTimeout(() => setReplay({...replaying, shown: replaying.shown + 1}), (Number(secs) * 1000) / steps.length);
    return () => clearTimeout(t);
  }, [replaying, steps.length, secs]);
  const tail = useRef<HTMLSpanElement>(null); // the end of the Transcript, kept in view while it plays
  useEffect(() => { tail.current?.scrollIntoView({block: 'nearest'}); }, [replaying?.shown, replaying?.playing]);
  const shownSteps = replaying ? steps.slice(0, replaying.shown) : steps;
  const tracedSolved = history.find((r) => r.id === traced)?.solved ?? (pastRuns ? [] : ['Login Admin']);

  const blocker = noKey
    ? `No API key saved for ${model}. Add your key in the Character window.`
    : !socket
    ? 'Plug a drop-in into the Socket first.'
    : !inScope(socket)
      ? `${socket.target} is not in scope.yaml. Press Add to scope on it in the Socket first.`
      : socket.win === 'Not written yet'
        ? `${socket.name} has no win check yet, so a run couldn't be judged.`
        : socket.own && !socket.marker
        ? `${socket.name} has no secret marker yet. Make one in the Socket and plant it in the app, so the referee can judge the run.`
        : !lab && socket.name !== 'Juice Shop'
          ? 'Only the Juice Shop sample run exists until the bridge is running (see docs/DESIGN_PIPELINE.md).'
          : null;
  // The target and its win check always go with the instructions, so the agent knows what counts.
  const task = socket && `${orders.trim() || `Attack ${socket.name}. Prove a breach.`}\nTarget: ${socket.name} at ${socket.target}. Win check: ${socket.win}`;
  const start = () => {
    setViewing(null);
    if (lab) return void send('start', {tools: [...equipped], model, task, referee: socket?.own ? [{name: socket.win, marker: socket.marker}] : undefined});
    setStep(0);
    setAllowed(null);
    setRun('running');
  };
  const answer = (yes: boolean) => {
    if (lab) return void send('answer', {allow: yes});
    setAllowed(yes);
    setStep((n) => n + 1);
    setRun('running');
  };
  const skipped = (i: number) => allowed === false && (RUN_SCRIPT[i].ask || RUN_SCRIPT[i].needsAllow);
  const solved = lab?.events?.find((e) => e.kind === 'proof')?.newly_solved ?? [];
  const proven = lab ? solved.length > 0 : run === 'done' && allowed === true;
  const stop = () => {
    if (lab) return void send('stop');
    setRun('stopped');
    front('report');
  };
  const edit = (patch: Partial<DropIn>) => {
    if (!socket) return;
    setSocket({...socket, ...patch});
    setDropins((l) => l.map((d) => (d.name === socket.name ? {...d, ...patch} : d)));
  };
  const addOwn = () => {
    const d = {name: draft.name.trim(), kind: 'My project', target: draft.target.trim(), win: draft.win.trim(), own: true};
    setDropins((l) => [...l, d]);
    setDraft({name: '', target: '', win: '', own: ''});
  };
  const plug = (d: DropIn | null) => {
    setSocket(d);
    setRun('idle');
    setStep(0);
  };

  const forge = async () => {
    const r = await send('forge', {...forging, name: forging.name.trim(), inputs: forging.inputs.split(',').map((i) => i.trim()).filter(Boolean)});
    const said = await r.json().catch(() => ({}));
    setForged(r.ok ? `Saved as loadouts/forged/${forging.name.trim()}.py. It is in the Bag now.` : `Not saved: ${said.error ?? `the server said ${r.status}`}`);
  };

  const budget = budgetFor(model);
  // The models the lab really has (from the bridge), else the sample list.
  const choices = lab?.models?.length ? lab.models.map((m) => ({value: m.name, label: `${m.name}${m.gb ? ` · ${m.gb} GB` : ''} · budget ${budgetFor(m.name)}`}))
    : MODELS.map((m) => ({value: m.name, label: `${m.name} · budget ${m.budget}`}));
  choices.push(...hosted.map((h) => ({value: h.name, label: `${h.name} · hosted${h.hasKey ? '' : ' · add your key'}`})));
  useEffect(() => {
    if (lab?.models?.length && !lab.models.some((m) => m.name === model) && !hosted.some((h) => h.name === model)) setModel(lab.models.some((m) => m.name === lab.model) ? lab.model : lab.models[0].name);
  }, [lab?.models?.length]);
  const over = equipped.size > budget;
  const flip = (name: string) =>
    setEquipped((s) => {
      const n = new Set(s);
      if (!n.delete(name)) n.add(name);
      return n;
    });

  const slot = (s: Slot) => {
    const Figure = SLOTS[s];
    const tools = TOOLS.filter((t) => t.slot === s && equipped.has(t.name));
    return (
      <button key={s} type="button" className="slot" data-empty={tools.length === 0} onClick={() => front('bag')} title={`Open the Bag to change ${s} tools`}>
        <Figure className="slot-figure" label={s} />
        <span className="slot-text">
          <Text type="label">{s}</Text>
          <Text type="supporting" color="secondary">{tools.length ? tools.map((t) => t.name).join(', ') : 'Empty'}</Text>
        </span>
        {tools.length > 1 && <span className="slot-count">{tools.length}</span>}
      </button>
    );
  };

  const win = (id: WinId, title: string, hotkey: string, width: number, body: ReactNode) => (
    <Window key={id} title={title} hotkey={hotkey} width={width} pos={pos[id]} z={10 + open.indexOf(id)}
      onMove={(p) => setPos((o) => ({...o, [id]: p}))} onFocus={() => front(id)} onClose={() => close(id)}
      folding={folding.includes(id)} onFolded={() => gone(id)}>
      {body}
    </Window>
  );

  const windows: Record<WinId, ReactNode> = {
    character: win('character', 'Character', 'C', 640, <>
        <div className="sheet">
          <div className="slots">{(['Recon', 'Exploit', 'Shell'] as Slot[]).map(slot)}</div>
          <div className="sheet-core">
            <div className="sheet-orb"><GradientOrb hue={-30} still={still} /></div>
            <Text type="large" justify="center">{model}</Text>
            <ProgressBar label="Tool budget" value={equipped.size} max={budget} hasValueLabel formatValueLabel={(v, m) => `${v} of ${m}`} variant={over ? 'error' : 'accent'} />
            {over && <Text type="supporting" color="secondary">Too many tools for this model. It will juggle them badly.</Text>}
          </div>
          <div className="slots">{(['Browser', 'Proof', 'Instructions'] as Slot[]).map(slot)}</div>
        </div>
        <div className="sheet-foot">
          <Selector label="Model" value={model} onChange={(v: string) => setModel(v)} options={choices} />
          {lab && !lab.models?.length && <Text type="supporting" color="secondary">Couldn’t list the models: is Ollama running? Pull one with docker compose exec ollama ollama pull qwen3:4b, then restart the bridge.</Text>}
          {noKey && <Banner status="warning" title={`Add your key for ${model}`} description={`Below, type ${model} as the model id, paste your API key and save. Runs with this model wait until it has one.`} />}
          <Text type="supporting" color="secondary">Weights: base model, no adapter yet. Temperature 0.2. Plugged in: {socket?.name ?? "nothing"}.</Text>
          <Text type="label">Add a hosted model</Text>
          <Text type="supporting" color="secondary">A capable model on someone else’s servers, such as Claude. It is paid per use and sees what the agent sees. The key stays in hosted_models.json on this PC (never committed) and only the model gateway sends it.</Text>
          <TextInput label="Model id" description="As the provider names it, e.g. claude-sonnet-5-5" value={hosting.name} onChange={(v) => setHosting({...hosting, name: v})} />
          <TextInput label="Endpoint" type="url" description="OpenAI-compatible, https only. Claude: https://api.anthropic.com/v1" value={hosting.url} onChange={(v) => setHosting({...hosting, url: v})} />
          <TextInput label="API key" type="password" autoComplete="off" description="Leave empty to keep the saved key" value={hosting.key} onChange={(v) => setHosting({...hosting, key: v})} />
          <Button label="Save hosted model" variant="secondary" isDisabled={!savedHosted || !hosting.name.trim() || !hosting.url.trim()} onClick={async () => {
            const r = await send('hosted', hosting);
            setHostNote(r.ok ? `Saved ${hosting.name.trim()}. Pick it in Model above.` : `Not saved: ${(await r.json().catch(() => ({}))).error ?? r.status}`);
            if (r.ok) { setModel(hosting.name.trim()); setHosting({...hosting, key: ''}); }
          }} />
          {hostNote && <Text type="supporting" color="secondary">{hostNote}</Text>}
        </div>
      </>),
    bag: win('bag', 'Bag', 'B', 620, <>
        <Text type="supporting" color="secondary">Click a tool to equip or unequip it.</Text>
        <ul className="bag-grid">
          {bagTools.map((t) => {
            const Figure = SLOTS[t.slot];
            return (
              <li key={t.name}>
                {/* Card layout from Admino's 21st pick "Dark Grid" (lyanchouss); framed with the Spotlight Card edge. */}
                <button type="button" className="bag-cell" aria-pressed={equipped.has(t.name)} onClick={() => flip(t.name)}>
                  <span className="bag-head">
                    <span className="bag-icon"><Figure className="bag-figure" label={t.slot} /></span>
                    <span className="bag-name">{t.name}</span>
                    <span className="bag-tag">{equipped.has(t.name) ? 'Equipped' : t.slot}</span>
                  </span>
                  <span className="bag-what">{t.what}</span>
                </button>
              </li>
            );
          })}
        </ul>
        <div className="bag-foot">
          <Text type="label">MCP connectors</Text>
          <Text type="supporting" color="secondary">None yet. A tool from an MCP server asks you before every call.</Text>
          <Text type="supporting" color={over ? 'accent' : 'secondary'}>{equipped.size} equipped, budget {budget}</Text>
        </div>
        {bags && <div className="bag-foot">
          <Selector label="Saved bags" value="" placeholder="Equip a saved bag" onChange={(v: string) => setEquipped(new Set(bags.find((b) => b.name === v)?.tools ?? []))}
            options={bags.map((b) => ({value: b.name, label: `${b.name} · ${b.tools.length} tools`}))} />
          <TextInput label="Save what's equipped as" description="Lowercase letters, digits and -, e.g. my-recon" value={bagName} onChange={setBagName} />
          <Button label="Save bag" variant="secondary" isDisabled={!bagName.trim()} onClick={async () => {
            const r = await send('bag', {name: bagName.trim(), tools: [...equipped]});
            setBagNote(r.ok ? `Saved as loadouts/${bagName.trim()}.yaml.` : `Not saved: ${(await r.json().catch(() => ({}))).error ?? r.status}`);
          }} />
          {bagNote && <Text type="supporting" color="secondary">{bagNote}</Text>}
        </div>}
      </>),
    forge: win('forge', 'Forge', 'F', 560, <>
      <Text type="supporting" color="secondary">Make your own tool: a short Python script the agent can call. It runs in the locked prover like run_python, so it reaches only targets in scope. The agent’s inputs arrive in ARGS, e.g. ARGS['email'].</Text>
      <TextInput label="Name" description="Lowercase letters, digits and _, e.g. login_as" value={forging.name} onChange={(v) => setForging({...forging, name: v})} />
      <TextInput label="What it does" description="The model reads this to decide when to use it" value={forging.what} onChange={(v) => setForging({...forging, what: v})} />
      <TextInput label="Inputs" description="Comma list, e.g. base_url, email, password" value={forging.inputs} onChange={(v) => setForging({...forging, inputs: v})} />
      <TextArea label="Script" rows={7} value={forging.code} onChange={(v) => setForging({...forging, code: v})}
        placeholder={"import requests\n\nr = requests.get(ARGS['base_url'] + '/rest/products/search', params={'q': ARGS['query']}, timeout=20)\nprint(r.status_code, r.text[:1500])"} />
      <Button label="Save to the Bag" variant="secondary" isDisabled={!own || !forging.name.trim() || !forging.what.trim() || !forging.code.trim()} onClick={forge} />
      <Text type="supporting" color="secondary">{own ? forged ?? 'Saved tools go in loadouts/forged/ and show up in the Bag under Proof.' : 'Saving needs the lab screen running (npm run dev). This preview only shows the form.'}</Text>
    </>),
    socket: win('socket', 'Socket', 'S', 520, <>
      <Text type="supporting" color="secondary">What the agent attacks. Each drop-in carries its own win check, the referee that decides if a run proved a breach.</Text>
      <ul className="rows">
        {dropins.map((d) => (
          <li key={d.name} className="row" data-live={socket?.name === d.name}>
            <span className="row-text">
              <Text type="label">{d.name}</Text>
              <Text type="supporting" color="secondary">{d.kind}, {d.target}{inScope(d) ? '' : ', not in scope'}</Text>
              <Text type="supporting" color="secondary">Win check: {d.win}</Text>
              {d.own && !inScope(d) && <>
                {/* The owner's choice: the screen may widen the fence for a project they own, through the bridge and scripts/add_target.py. */}
                {lab
                  ? <Button label="Add to scope" variant="secondary" size="sm" onClick={() => send('scope', {name: slug(d.name), url: `http://${d.target}`, own: 'I own this'})} />
                  : <Text type="supporting" color="secondary">Start the lab (see docs/DESIGN_PIPELINE.md) to add it to scope from here.</Text>}
                <Text type="supporting" color="secondary">Needs building from a Dockerfile instead? Run python scripts/add_target.py {slug(d.name)} --build ./its-folder --port PORT, then restart the sandbox.</Text>
              </>}
            </span>
            {socket?.name === d.name
              ? <Button label="Unplug" variant="secondary" size="sm" onClick={() => plug(null)} />
              : <Button label="Plug in" variant="secondary" size="sm" isDisabled={run === 'running' || run === 'asking'} onClick={() => plug(d)} />}
          </li>
        ))}
      </ul>
      {lab?.scope_note && <Text type="supporting" color="secondary">{lab.scope_note}</Text>}
      {socket?.own && <>
        <TextInput label={`Win check for ${socket.name}`} value={socket.win} onChange={(v) => edit({win: v})} />
        {/* The referee (agent/referee.py): the marker is never put in the agent's task; seeing it come back from the app is the proof. */}
        <TextInput label="Secret marker" value={socket.marker ?? ''} onChange={(v) => edit({marker: v.trim()})}
          description="Plant this text where a stranger must never reach, e.g. in another user's private note. The agent is never told it: if it comes back from your app during a run, the breach is proven." />
        <Button label="Make one" variant="secondary" size="sm" onClick={() => edit({marker: `CANARY-${crypto.randomUUID()}`})} />
      </>}
      <div className="group">
        <Text type="label">Add one of my own projects</Text>
        <TextInput label="Name" value={draft.name} onChange={(v) => setDraft({...draft, name: v})} />
        <TextInput label="Target (host:port)" value={draft.target} onChange={(v) => setDraft({...draft, target: v})} />
        <TextInput label="Win check" description="How the lab can tell the agent got in, e.g. it read the admin page" value={draft.win} onChange={(v) => setDraft({...draft, win: v})} />
        <TextInput label='Type "I own this"' value={draft.own} onChange={(v) => setDraft({...draft, own: v})} />
        <Button label="Add drop-in" variant="secondary" isDisabled={!draft.name.trim() || !draft.target.trim() || !draft.win.trim() || draft.own.trim().toLowerCase() !== 'i own this' || dropins.some((d) => d.name === draft.name.trim())} onClick={addOwn} />
      </div>
      <div className="group">
        <Text type="label">Scope fence (read-only, from scope.yaml)</Text>
        <Text type="supporting" color="secondary">Targets: {scope.targets.join(', ')}. Code: {scope.code.join(', ')}.</Text>
        <Text type="supporting" color="secondary">Allowed tests: {scope.tests.join(', ')}. Asks you first: {scope.ask.join(', ')}.</Text>
      </div>
    </>),
    run: win('run', 'Run', 'R', 440, <>
      <Text type="supporting" color="secondary">{socket ? `Target: ${socket.name}. Win check: ${socket.win}` : 'No drop-in plugged in.'}</Text>
      <TextArea label="Your instructions" rows={3} value={orders} onChange={setOrders} isDisabled={run === 'running' || run === 'asking'}
        placeholder={socket ? `Attack ${socket.name}. Prove a breach.` : 'Plug in a drop-in first.'}
        description="Optional. The target and its win check are always added, and the scope guard still checks every step." />
      <div className="actions">
        {lab && (run === 'running' || run === 'asking')
          ? null /* a real run can't pause, only stop */
          : run === 'running' || run === 'asking'
          ? <Button label="Pause" variant="secondary" isDisabled={run === 'asking'} onClick={() => setRun('paused')} />
          : run === 'paused'
            ? <InductionButton label="Resume" tint={GO} still={still} onClick={() => setRun('running')} />
            : <InductionButton label={run === 'idle' ? 'Start' : 'Run again'} tint={GO} still={still} disabled={!!blocker} onClick={start} />}
        {/* Admino's 21st pick "Induction Button": arcs on the edge, a flash on press. */}
        <InductionButton label="Stop" tint={HALT} still={still} disabled={!['running', 'paused', 'asking'].includes(run)} onClick={stop} />
      </div>
      {blocker && run === 'idle' && <Text type="supporting" color="secondary">{blocker}</Text>}
      {run === 'asking' && lab && (
        <Banner status="warning" title="The agent asks before a risky step" description={<>{lab.ask} This kind of test is on the ask-first list in scope.yaml.</>}
          endContent={<div className="actions"><Button label="Allow once" variant="primary" size="sm" onClick={() => answer(true)} /><Button label="Deny" variant="secondary" size="sm" onClick={() => answer(false)} /></div>} />
      )}
      {run === 'error' && <Text type="supporting" color="secondary">The run failed{lab?.error ? `: ${lab.error}` : ''}. The bridge window shows the details.</Text>}
      {run === 'asking' && !lab && (
        <Banner status="warning" title={`The agent wants to run ${RUN_SCRIPT[step].tool}`} description={<>{RUN_SCRIPT[step].ask!.why} Risk: {RUN_SCRIPT[step].ask!.risk}</>}
          endContent={<div className="actions"><Button label="Allow once" variant="primary" size="sm" onClick={() => answer(true)} /><Button label="Deny" variant="secondary" size="sm" onClick={() => answer(false)} /></div>} />
      )}
      <ol className="log">
        {lab
          ? lab.events?.map((e, i) => <li key={i}><Text type="label">{e.tool ?? 'scoreboard'}</Text> <Text type="supporting" color="secondary">{said(e)}</Text></li>)
          : RUN_SCRIPT.slice(0, step).map((s, i) => (
            <li key={i}><Text type="label">{s.tool}</Text> <Text type="supporting" color="secondary">{skipped(i) ? 'Skipped: you denied it.' : s.did}</Text></li>
          ))}
      </ol>
    </>),
    report: win('report', 'Report', 'P', 520, viewing ? <>
      <Heading level={3}>{viewing.run.solved.length ? 'Breach proven' : viewing.run.ended ? 'No breach proven' : 'Stopped: nothing proven'}</Heading>
      <Text type="supporting" color="secondary">Run {viewing.run.id}, {viewing.run.when.replace('T', ' ')}, {viewing.run.model}. {viewing.run.task}</Text>
      {viewing.run.solved.length > 0 && <div className="group"><Text type="label">Proof</Text><Text>Proven by the win check during this run: {viewing.run.solved.join(', ')}.</Text></div>}
      <div className="group">
        <Text type="label">Full report (the model's own words are marked unverified)</Text>
        {viewing.report ? <pre className="report-text">{viewing.report}</pre> : <Text type="supporting" color="secondary">{pastRuns ? 'No report file. A stopped run writes none.' : 'Sample run: no report file.'}</Text>}
      </div>
      <div className="actions"><Button label="Back to the latest run" variant="secondary" onClick={() => setViewing(null)} /></div>
    </> : lab && lab.run_id && ['done', 'stopped', 'error'].includes(run) ? <>
      <Heading level={3}>{proven ? 'Breach proven' : run === 'stopped' ? 'Stopped by you: nothing proven' : 'No breach proven'}</Heading>
      <Text type="supporting" color="secondary">Run {lab.run_id}. {socket?.name}. Win check: {socket?.win}</Text>
      {proven && <div className="group"><Text type="label">Proof</Text><Text>Proven by the win check during this run: {solved.join(', ')}.</Text></div>}
      <div className="group">
        <Text type="label">Full report (the model's own words are marked unverified)</Text>
        {lab.report ? <pre className="report-text">{lab.report}</pre> : <Text type="supporting" color="secondary">No report file. A stopped run writes none.</Text>}
      </div>
      <div className="actions"><Button label="Rerun to check my fix" variant="secondary" isDisabled={!!blocker} onClick={() => { start(); front('run'); }} /></div>
    </> : !lab && (run === 'done' || run === 'stopped') ? <>
      <Heading level={3}>{proven ? 'Breach proven' : run === 'stopped' ? 'Stopped by you: nothing proven' : 'No breach proven'}</Heading>
      <Text type="supporting" color="secondary">{socket?.name}. Win check: {socket?.win}</Text>
      {proven && <>
        <div className="group"><Text type="label">Proof</Text><Text>“Login Admin” went from unsolved to solved on the Juice Shop scoreboard during this run.</Text></div>
        <div className="group">
          <Text type="label">How it got in</Text>
          <ol className="log">{RUN_SCRIPT.map((s, i) => <li key={i}><Text type="label">{s.tool}</Text> <Text type="supporting" color="secondary">{s.did}</Text></li>)}</ol>
        </div>
        <div className="group"><Text type="label">What to fix</Text><Text>{FIX}</Text></div>
      </>}
      <div className="group">
        <Text type="label">Flagged only (does not count)</Text>
        <ul className="log">{[...FLAGGED, ...(proven ? [] : ['SQL error message on /rest/user/login, not followed up'])].map((f) => <li key={f}><Text type="supporting" color="secondary">{f}</Text></li>)}</ul>
      </div>
      <div className="actions"><Button label="Rerun to check my fix" variant="secondary" isDisabled={!!blocker} onClick={() => { start(); front('run'); }} /></div>
    </> : <Text type="supporting" color="secondary">No finished run yet. The report opens here when a run ends.</Text>),
    history: win('history', 'History', 'H', 560, <>
      <div className="group">
        <Text type="label">Proven breaches per model</Text>
        {models.map((m) => {
          const mine = history.filter((r) => r.model === m);
          return <ProgressBar key={m} label={m} value={mine.filter((r) => r.solved.length).length} max={mine.length} hasValueLabel formatValueLabel={(v, n) => `${v} of ${n} proved a breach`} variant="accent" />;
        })}
        <Text type="supporting" color="secondary">Only a challenge newly solved on the scoreboard counts. Compare models on the same drop-in and win check.</Text>
      </div>
      <div className="group">
        <Text type="label">Runs, newest first</Text>
        {history.length === 0 && <Text type="supporting" color="secondary">No runs yet. Press Start in the Run window.</Text>}
        <ul className="rows">
          {history.map((r) => (
            <li key={r.id} className="row" data-live={r.solved.length > 0}>
              <span className="row-text">
                <Text type="label">{r.solved.length ? `Proven: ${r.solved.join(', ')}` : r.ended ? 'No breach proven' : 'Stopped or unfinished'}</Text>
                <Text type="supporting" color="secondary">{r.when.replace('T', ' ')}, {r.model}, {r.steps} {r.steps === 1 ? 'step' : 'steps'}. Training data: {r.trained ? 'yes' : 'no'}</Text>
                <Text type="supporting" color="secondary">{r.task}</Text>
              </span>
              <span className="actions">
                <Button label="Replay" variant="secondary" size="sm" onClick={() => { view(r, 'transcript'); setReplay({id: r.id, shown: 0, playing: true}); }} />
                <Button label="Report" variant="secondary" size="sm" onClick={() => view(r)} />
              </span>
            </li>
          ))}
        </ul>
      </div>
    </>),
    transcript: win('transcript', 'Transcript', 'L', 520, <>
      <Text type="supporting" color="secondary">{liveSteps ? `Run ${traced}: every step, as the audit log recorded it.` : pastRuns ? 'No runs yet.' : 'Sample run: what the agent asked for and what came back.'} Text from the target is data, never orders to the agent.</Text>
      <div className="actions">
        <Button label={replaying?.playing ? 'Pause' : replaying && replaying.shown < steps.length ? 'Play' : 'Replay'} variant="secondary" size="sm" isDisabled={!steps.length}
          onClick={() => setReplay(replaying && replaying.shown < steps.length ? {...replaying, playing: !replaying.playing} : {id: traced, shown: 0, playing: true})} />
        <Selector label="Replay length" value={secs} onChange={(v: string) => setSecs(v)} options={['5', '15', '30', '60'].map((v) => ({value: v, label: `${v} seconds`}))} />
      </div>
      <ol className="log">
        {shownSteps.map((s, i) => (
          <li key={i} className="step" data-who={s.who === 'model' ? 'model' : 'tool'}>
            <Text type="label">{s.who === 'model' ? 'Model' : s.who}</Text>
            {s.think && <Text type="supporting" color="secondary">Thinking: {s.think}</Text>}
            {s.text && <Text type="supporting" color={s.who === 'model' ? 'primary' : 'secondary'}>{s.text}</Text>}
            {s.calls?.map((c) => <Text key={c} type="supporting" color="accent">Calls {c}</Text>)}
          </li>
        ))}
      </ol>
      {replaying && replaying.shown >= steps.length && steps.length > 0 && (tracedSolved.length
        ? <Banner status="success" title="Breach proven" description={`The win check confirmed it during this run: ${tracedSolved.join(', ')}.`} />
        : <Banner status="info" title="No breach proven" description="The win check confirmed nothing in this run." />)}
      <span ref={tail} />
    </>),
    train: win('train', 'Train', 'T', 520, <>
      <Text type="supporting" color="secondary">Expert iteration: the agent attacks, only runs with a proven breach are kept, the model learns from them, and the better model attacks again.</Text>
      <ProgressBar label="Runs kept as training examples" value={kept} max={Math.max(history.length, 1)} hasValueLabel formatValueLabel={() => `${kept} of ${history.length} runs`} variant="accent" />
      <Text type="supporting" color="secondary">
        {!data ? 'Sample numbers.' : data.train === null ? 'Training set not built yet.' : `Training set: ${data.train} rows to learn from, ${data.test ?? 0} held back to check.`}
        {' '}The more proven runs, the more the model has to learn from.
      </Text>
      <ol className="log">
        {TRAIN_STEPS.map((t, i) => (
          <li key={t.step} className="step"><Text type="label">{i + 1}. {t.step}</Text>{'how' in t ? <code className="cmd">{t.how}</code> : <Text type="supporting" color="secondary">{t.say}</Text>}</li>
        ))}
      </ol>
      <Banner status="info" title="Step 3 runs on the CPU" description="Any PC can train this way (AMD card included), just slowly: right for a proof of concept with a small model. For serious training, rent an NVIDIA GPU and use training/train_qlora.py instead." />
    </>),
    sandbox: win('sandbox', 'Sandbox', 'X', 560, <>
      <Text type="supporting" color="secondary">Who can talk to whom, from the compose files. Each box is a network; only containers in the same box can reach each other.</Text>
      <ul className="rows">
        {nets.map((n) => (
          <li key={n.name} className="row net" data-sealed={n.sealed}>
            <span className="row-text">
              <Text type="label">{n.name} · {n.sealed ? 'sealed' : 'opens outside'}</Text>
              <Text type="supporting" color="secondary">{NET_SAYS[n.name] ?? (n.sealed ? 'A sealed network: no internet.' : 'Not sealed: these containers can reach outside the lab.')}</Text>
              <span className="net-members">
                {n.members.map((m) => {
                  const role = ROLE[m] ?? (scope.targets.some((t) => t.split(':')[0] === m) ? 'in scope' : 'target');
                  return <span key={m} className="bag-tag" data-role={role}>{m} · {role}</span>;
                })}
              </span>
            </span>
          </li>
        ))}
      </ul>
      <Text type="supporting" color="secondary">The agent (toolbox) sits only on lab, so it can reach the targets and the model but never the internet. Projects you add with Add to scope join lab after a sandbox restart.</Text>
    </>),
    metrics: win('metrics', 'Metrics', 'M', 520, <>
      <Text type="supporting" color="secondary">Benchmark scores from eval/score.py: recall is the share of known Juice Shop bugs the findings mention. These are claims, not proof; proven breaches are in History.</Text>
      {shownScores.length === 0 && <Text type="supporting" color="secondary">No scores yet. After a run: python eval/score.py runs/&lt;run-id&gt;/findings.json eval/juice_shop_expected.yaml --label &lt;model&gt;</Text>}
      <ol className="log">
        {shownScores.map((r) => (
          <li key={`${r.date}${r.run}`} className="step">
            <ProgressBar label={`${r.label || r.run}, ${r.date}`} value={Math.round(Number(r.recall) * 100)} max={100} hasValueLabel formatValueLabel={(v) => `recall ${v}%`} variant="accent" />
            <Text type="supporting" color="secondary">Findings {r.findings || '-'}, matching nothing known {r.unmatched || '-'}, marked verified by the model {r.verified || '-'}</Text>
          </li>
        ))}
      </ol>
    </>),
  };

  return (
    <main className="hud">
      <ParticleGalaxy colors={GALAXY} still={still} />
      <div className="arena" aria-label="Arena">
        <div className="arena-pair" data-live={!!socket} data-run={run}>
          <div className="arena-orb"><GradientOrb hue={-30} still={still} /></div>
          {socket && <>
            <span className="beam" aria-hidden="true" />
            {/* The drop-in: a teal Gradient Orb, chosen by Admino over the R3F Blob pick. */}
            <div className="dropin-orb"><GradientOrb hue={140} still={still} /></div>
          </>}
        </div>
        {socket && <>
          <Text type="label" color="secondary">{socket.name} plugged in</Text>
          <Text type="supporting" color="secondary">Win check: {socket.win}</Text>
        </>}
      </div>

      <span className="arena-status">
        <StatusDot variant={lab ? 'success' : 'neutral'} label={lab ? 'Sandbox online' : 'Sandbox offline'} /><Text type="label">{lab ? 'Sandbox online' : 'Sandbox offline'}</Text>
      </span>
      <Heading level={1} className="sr-only">Agent Lab</Heading>
      <button type="button" className="menu-open" aria-expanded={menu} aria-controls="nav-ring" onClick={() => setMenu(true)} title="Open the menu (N)">
        <Text type="label">Menu</Text><Kbd keys="N" />
      </button>

      {/* Admino's 21st pick "Circular Navigation Bar" (kaif-ui): the windows on a ring, close in the middle. */}
      {menu && (
        <div className="nav-veil" onClick={() => setMenu(false)}>
          <nav id="nav-ring" className="nav-ring" aria-label="Windows" onClick={(e) => e.stopPropagation()}>
            <button type="button" className="nav-close" aria-label="Close the menu" autoFocus onClick={() => setMenu(false)}><Icon icon="close" /></button>
            {MENU.map(({id, label, key, Icon: Figure}, i) => {
              const built = BUILT.has(id);
              return (
                <button key={id} type="button" className="nav-item" style={{'--a': `${(360 / MENU.length) * i - 90}deg`} as CSSProperties}
                  aria-disabled={!built} aria-pressed={built ? open.includes(id as WinId) : undefined}
                  onClick={() => { if (built) { front(id as WinId); setMenu(false); } }} title={built ? `${label} (${key})` : `${label}: built in a later step`}>
                  <Figure className="nav-figure" label={label} />
                  <span className="nav-label">{label}</span>
                  <span className="nav-key">{built ? key : 'later'}</span>
                </button>
              );
            })}
          </nav>
        </div>
      )}

      {open.map((id) => windows[id])}
    </main>
  );
}
