import {useEffect, useState} from 'react';

// What the bridge (agent/ui_bridge.py) reports, passed through by the dev server's /api.
export type LabEvent = {kind: string; tool?: string; reason?: string; error?: string; newly_solved?: string[]; scoreboard_readable?: boolean};
export type Lab = {
  state: 'idle' | 'running' | 'asking' | 'done' | 'stopped' | 'error';
  model: string;
  models?: {name: string; gb: number | null}[]; // what the model server has; empty when it can't be reached
  scope: {targets: string[]; code: string[]; tests: string[]; ask: string[]};
  run_id: string | null;
  ask: string | null;
  error?: string | null;
  scope_note?: string; // what the bridge said about the last "Add to scope"
  events?: LabEvent[];
  report?: string | null;
};

/** The live lab, or null when there is none (no bridge running, or the page is a static preview): then the screen shows sample data. */
export function useLab(): Lab | null {
  const [lab, setLab] = useState<Lab | null>(null);
  useEffect(() => {
    let off = false;
    const poll = async () => {
      try {
        const s = await (await fetch('./api/status')).json();
        if (!off) setLab(s.alive && Date.now() / 1000 - s.alive < 10 ? s : null); // a bridge silent for 10 s is gone
      } catch {
        if (!off) setLab(null);
      }
    };
    poll();
    const t = setInterval(poll, 1000);
    return () => {
      off = true;
      clearInterval(t);
    };
  }, []);
  return lab;
}

export const send = (what: 'start' | 'answer' | 'stop' | 'forge' | 'scope' | 'bag' | 'hosted', body: object = {}) =>
  fetch(`./api/${what}`, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(body)});

// One past run, as the dev server reads it from runs/<id>/audit.jsonl.
export type PastRun = {id: string; when: string; model: string; task: string; steps: number; solved: string[]; ended: boolean; trained: boolean};

/** Past runs from runs/, or null when the page has no dev server behind it (the static preview). Reloads when `again` changes. */
export function useRuns(again: unknown): PastRun[] | null {
  const [runs, setRuns] = useState<PastRun[] | null>(null);
  useEffect(() => {
    fetch('./api/runs').then((r) => r.json()).then(setRuns, () => setRuns(null));
  }, [again]);
  return runs;
}

// One line of a run's transcript: the model (its private notes, what it said, the tools it called) or a tool's answer.
export type Step = {who: string; text: string; think?: string; calls?: string[]};

/** A run's steps, or null when there is no dev server behind the page. Reloads when `again` changes. */
export function useTranscript(id: string | undefined, again: unknown): Step[] | null {
  const [steps, setSteps] = useState<Step[] | null>(null);
  useEffect(() => {
    if (!id) return setSteps(null);
    fetch(`./api/transcript?id=${id}`).then((r) => r.json()).then(setSteps, () => setSteps(null));
  }, [id, again]);
  return steps;
}

/** Rows in training/data (null each when not built yet), or null without a dev server. */
export function useDataset(again: unknown): {train: number | null; test: number | null} | null {
  const [data, setData] = useState<{train: number | null; test: number | null} | null>(null);
  useEffect(() => {
    fetch('./api/dataset').then((r) => r.json()).then(setData, () => setData(null));
  }, [again]);
  return data;
}

// One benchmark row from eval/history.csv (eval/score.py): recall = share of known bugs the findings mention.
export type Score = {date: string; label: string; run: string; recall: string; findings: string; unmatched: string; verified: string};

/** Benchmark rows, or null without a dev server. Reloads when `again` changes. */
export function useMetrics(again: unknown): Score[] | null {
  const [rows, setRows] = useState<Score[] | null>(null);
  useEffect(() => {
    fetch('./api/metrics').then((r) => r.json()).then(setRows, () => setRows(null));
  }, [again]);
  return rows;
}

// One forged tool from loadouts/forged/ (agent/tools.py): runs in the locked prover with its inputs.
export type Forged = {name: string; what: string; inputs: string[]};

/** Forged tools, or null without a dev server. Reloads when `again` changes. */
export function useForged(again: unknown): Forged[] | null {
  const [tools, setTools] = useState<Forged[] | null>(null);
  useEffect(() => {
    fetch('./api/forged').then((r) => r.json()).then(setTools, () => setTools(null));
  }, [again]);
  return tools;
}

/** Saved bags from loadouts/ (name and tool names), or null without a dev server. Reloads when `again` changes. */
export function useBags(again: unknown): {name: string; tools: string[]}[] | null {
  const [bags, setBags] = useState<{name: string; tools: string[]}[] | null>(null);
  useEffect(() => {
    fetch('./api/bags').then((r) => r.json()).then(setBags, () => setBags(null));
  }, [again]);
  return bags;
}

// One network inside the sandbox and the containers on it (from the compose files). Sealed = no way out to the internet.
export type Net = {name: string; sealed: boolean; members: string[]};

/** The sandbox's networks, or null without a dev server. */
export function useSandbox(again: unknown): Net[] | null {
  const [nets, setNets] = useState<Net[] | null>(null);
  useEffect(() => {
    fetch('./api/sandbox').then((r) => r.json()).then(setNets, () => setNets(null));
  }, [again]);
  return nets;
}

// A hosted model saved from the Character window (agent/model_gateway.py). The screen only learns whether a key is saved.
export type Hosted = {name: string; url: string; hasKey: boolean};

/** Saved hosted models, or null without a dev server. Reloads when `again` changes. */
export function useHosted(again: unknown): Hosted[] | null {
  const [rows, setRows] = useState<Hosted[] | null>(null);
  useEffect(() => {
    fetch('./api/hosted').then((r) => r.json()).then(setRows, () => setRows(null));
  }, [again]);
  return rows;
}
