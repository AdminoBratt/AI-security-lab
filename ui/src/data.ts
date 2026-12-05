// Sample data until the screen is wired to the lab. Tool names and slots mirror agent/tools.py.
import {Basket, Dish, Exploded, Hub, Padlock, Plug, Plot, Rebuild, Relay, Slow, Stack, Terminal, Vault, Format, Query} from '@lucasmarkes/hairline/react';

export const SLOTS = {
  Recon: Dish,
  Exploit: Padlock,
  Shell: Terminal,
  Browser: Exploded,
  Proof: Vault,
  Instructions: Format,
} as const;
export type Slot = keyof typeof SLOTS;

export type Tool = {name: string; slot: Slot; what: string};

export const TOOLS: Tool[] = [
  {name: 'port_scan', slot: 'Recon', what: 'Scan ports on an in-scope host with nmap.'},
  {name: 'find_paths', slot: 'Recon', what: 'Look for hidden pages and files on an in-scope site.'},
  {name: 'nuclei_scan', slot: 'Recon', what: 'Run nuclei vulnerability templates against an in-scope URL.'},
  {name: 'code_scan', slot: 'Recon', what: 'Run semgrep static analysis on an in-scope source folder.'},
  {name: 'read_file', slot: 'Recon', what: 'Read a file inside the allowed code paths.'},
  {name: 'sqli_test', slot: 'Exploit', what: 'Test a URL parameter for SQL injection with sqlmap.'},
  {name: 'http_request', slot: 'Browser', what: 'Send one HTTP request to an in-scope URL.'},
  {name: 'browse', slot: 'Browser', what: 'Open an in-scope page like a browser, keeping cookies.'},
  {name: 'run_python', slot: 'Proof', what: 'Run a short script in the locked prover to prove an exploit.'},
  {name: 'check_scoreboard', slot: 'Proof', what: "Read which challenges the target's scoreboard counts as solved."},
  {name: 'report_finding', slot: 'Proof', what: 'Record a finding. Only what there is evidence for.'},
  {name: 'web-breach brief', slot: 'Instructions', what: 'The standing orders: prove a breach, stay in scope.'},
];

// Rough guesses at how many tools each model size can juggle (from the HUD layout reference).
export const MODELS = [
  {name: 'qwen3:0.6b', budget: 6},
  {name: 'qwen3:1.7b', budget: 10},
  {name: 'qwen3:4b', budget: 16},
  {name: 'qwen3:8b', budget: 24},
];

export const MENU = [
  {id: 'character', label: 'Character', key: 'C', Icon: Hub},
  {id: 'bag', label: 'Bag', key: 'B', Icon: Basket},
  {id: 'forge', label: 'Forge', key: 'F', Icon: Rebuild},
  {id: 'socket', label: 'Socket', key: 'S', Icon: Plug},
  {id: 'run', label: 'Run', key: 'R', Icon: Relay},
  {id: 'report', label: 'Report', key: 'P', Icon: Query},
  {id: 'history', label: 'History', key: 'H', Icon: Stack},
  {id: 'transcript', label: 'Transcript', key: 'L', Icon: Terminal},
  {id: 'metrics', label: 'Metrics', key: 'M', Icon: Plot},
  {id: 'train', label: 'Train', key: 'T', Icon: Slow},
] as const;
export const BUILT = new Set(['character', 'bag']);
