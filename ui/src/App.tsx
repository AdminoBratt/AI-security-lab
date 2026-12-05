import {useEffect, useState} from 'react';
import {Text} from '@astryxdesign/core/Text';
import {Heading} from '@astryxdesign/core/Heading';
import {Badge} from '@astryxdesign/core/Badge';
import {StatusDot} from '@astryxdesign/core/StatusDot';
import {ProgressBar} from '@astryxdesign/core/ProgressBar';
import {Selector} from '@astryxdesign/core/Selector';
import {Kbd} from '@astryxdesign/core/Kbd';
import {ParticleGalaxy} from './ParticleGalaxy';
import {GradientOrb} from './GradientOrb';
import {Window} from './Window';
import {BUILT, MENU, MODELS, SLOTS, TOOLS, type Slot} from './data';

const GALAXY: [string, string, string] = ['#6a3fe0', '#2fc8a6', '#c04fd8']; // arcane violet, spectral teal, rift magenta
const RUNES = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ';
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

type WinId = 'character' | 'bag';
const START = {character: {x: 120, y: 90}, bag: {x: 700, y: 120}};

export default function App() {
  const [open, setOpen] = useState<WinId[]>([]); // last = in front
  const [pos, setPos] = useState(START);
  const [equipped, setEquipped] = useState(() => new Set(['find_paths', 'sqli_test', 'browse', 'run_python', 'check_scoreboard', 'report_finding', 'web-breach brief']));
  const [model, setModel] = useState('qwen3:4b');

  const toggle = (id: WinId) => setOpen((o) => (o.at(-1) === id ? o.filter((w) => w !== id) : [...o.filter((w) => w !== id), id]));
  const front = (id: WinId) => setOpen((o) => [...o.filter((w) => w !== id), id]);
  const close = (id: WinId) => setOpen((o) => o.filter((w) => w !== id));

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey || (e.target as HTMLElement).closest('input, textarea, [role="listbox"]')) return;
      if (e.key === 'Escape') setOpen((o) => o.slice(0, -1));
      const item = MENU.find((m) => m.key === e.key.toUpperCase() && BUILT.has(m.id));
      if (item) toggle(item.id as WinId);
    };
    addEventListener('keydown', onKey);
    return () => removeEventListener('keydown', onKey);
  }, []);

  const budget = MODELS.find((m) => m.name === model)!.budget;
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

  const windows = {
    character: (
      <Window key="character" title="Character" hotkey="C" width={640} pos={pos.character} z={10 + open.indexOf('character')}
        onMove={(p) => setPos((o) => ({...o, character: p}))} onFocus={() => front('character')} onClose={() => close('character')}>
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
          <Selector label="Model" value={model} onChange={(v: string) => setModel(v)} options={MODELS.map((m) => ({value: m.name, label: `${m.name} · budget ${m.budget}`}))} />
          <Text type="supporting" color="secondary">Weights: base model, no adapter yet. Temperature 0.2.</Text>
        </div>
      </Window>
    ),
    bag: (
      <Window key="bag" title="Bag" hotkey="B" width={460} pos={pos.bag} z={10 + open.indexOf('bag')}
        onMove={(p) => setPos((o) => ({...o, bag: p}))} onFocus={() => front('bag')} onClose={() => close('bag')}>
        <Text type="supporting" color="secondary">Click a tool to equip or unequip it.</Text>
        <ul className="bag-grid">
          {TOOLS.map((t) => {
            const Figure = SLOTS[t.slot];
            return (
              <li key={t.name}>
                <button type="button" className="bag-cell" aria-pressed={equipped.has(t.name)} onClick={() => flip(t.name)} title={`${t.name} (${t.slot}): ${t.what}`}>
                  <Figure className="bag-figure" label={t.slot} />
                  <span className="bag-name">{t.name}</span>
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
      </Window>
    ),
  };

  return (
    <main className="hud">
      <ParticleGalaxy colors={GALAXY} still={still} />
      <div className="arena" aria-label="Arena">
        <div className="arena-agent">
          <svg className="runes" viewBox="0 0 200 200" aria-hidden="true">
            <path id="ring" d="M100,100 m-88,0 a88,88 0 1,1 176,0 a88,88 0 1,1 -176,0" fill="none" />
            <text><textPath href="#ring" textLength="550" lengthAdjust="spacing">{RUNES.repeat(2)}</textPath></text>
          </svg>
          <div className="arena-orb"><GradientOrb hue={-30} still={still} /></div>
        </div>
        <Text type="label" color="secondary">Socket empty</Text>
        <Text type="supporting" color="secondary">Plug in a drop-in to give the agent something to attack.</Text>
      </div>

      <header className="topbar">
        <Heading level={1}>Agent Lab</Heading>
        <span className="chip"><StatusDot variant="neutral" label="Sandbox offline" /><Text type="label">Sandbox offline</Text></span>
        <span className="chip"><StatusDot variant="success" label="Scope guard on" /><Text type="label">Scope guard on</Text></span>
        <span className="chip"><Text type="label" color="secondary">Socket</Text><Text type="label">empty</Text></span>
        <span className="chip"><Text type="label" color="secondary">Model</Text><Text type="label">{model}</Text></span>
        <span className="chip"><Text type="label" color="secondary">Run</Text><Text type="label">idle</Text></span>
        <Badge variant="warning" label="Sample data" />
      </header>

      <nav className="menu" aria-label="Windows">
        {MENU.map(({id, label, key, Icon}) => {
          const built = BUILT.has(id);
          return (
            <button key={id} type="button" className="menu-item" aria-disabled={!built} aria-pressed={built ? open.includes(id as WinId) : undefined}
              onClick={() => built && toggle(id as WinId)} title={built ? `${label} (${key})` : `${label}: built in a later step`}>
              <Icon className="menu-figure" label={label} />
              <Text type="label">{label}</Text>
              {built ? <Kbd keys={key} /> : <Text type="supporting" color="secondary">later</Text>}
            </button>
          );
        })}
      </nav>

      {open.map((id) => windows[id])}
    </main>
  );
}
