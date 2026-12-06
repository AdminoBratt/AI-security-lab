import {useEffect, useState} from 'react';

// What the bridge (agent/ui_bridge.py) reports, passed through by the dev server's /api.
export type LabEvent = {kind: string; tool?: string; reason?: string; error?: string; newly_solved?: string[]; scoreboard_readable?: boolean};
export type Lab = {
  state: 'idle' | 'running' | 'asking' | 'done' | 'stopped' | 'error';
  model: string;
  scope: {targets: string[]; code: string[]; tests: string[]; ask: string[]};
  run_id: string | null;
  ask: string | null;
  error?: string | null;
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

export const send = (what: 'start' | 'answer' | 'stop', body: object = {}) =>
  fetch(`./api/${what}`, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(body)});
