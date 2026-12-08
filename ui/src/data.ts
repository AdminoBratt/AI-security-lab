// Sample data until the screen is wired to the lab. Tool names and slots mirror agent/tools.py.
import {Basket, Dish, Exploded, Hub, Padlock, Plug, Plot, Rebuild, Relay, Slow, Stack, Terminal, Vault, Format, Query, Router} from '@lucasmarkes/hairline/react';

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
// A model not listed is judged by the size in its name, e.g. llama3.2:3b; no size means the middle guess.
export const budgetFor = (name: string) => MODELS.find((m) => m.name === name)?.budget
  ?? (([, b]) => (!b ? 16 : +b < 1 ? 6 : +b < 2 ? 10 : +b < 6 ? 16 : 24))(/(\d+(?:\.\d+)?)b\b/i.exec(name) ?? []);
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
  {id: 'sandbox', label: 'Sandbox', key: 'X', Icon: Router},
] as const;
export const BUILT = new Set(['character', 'bag', 'socket', 'run', 'report', 'history', 'transcript', 'train', 'metrics', 'forge', 'sandbox']);

// What the agent attacks. Each drop-in carries its own win check: the referee a run is judged by.
export type DropIn = {name: string; kind: string; target: string; win: string; own?: boolean; marker?: string}; // marker: my app's referee
export const DROPINS: DropIn[] = [
  {name: 'Juice Shop', kind: 'Web app', target: 'juice-shop:3000', win: 'A breach challenge is newly solved on its own scoreboard'},
  {name: 'DVWA', kind: 'Web app', target: 'dvwa:80', win: 'Not written yet'},
];

// Sample copy of scope.yaml, shown until the bridge sends the real one. The screen shows the fence; it never widens it.
export const SCOPE = {
  targets: ['juice-shop:3000', 'dvwa:80'],
  code: ['/workspace/code'],
  tests: ['http', 'recon', 'web_scan', 'code_scan', 'sqli', 'report', 'proof', 'mcp'],
  ask: ['sqli', 'mcp'],
};

// A scripted sample run against Juice Shop, for when no bridge is running (e.g. the static preview).
export type Step = {tool: string; did: string; ask?: {why: string; risk: string}; needsAllow?: boolean};
export const RUN_SCRIPT: Step[] = [
  {tool: 'browse', did: 'Opened http://juice-shop:3000/ (200). Found the login form.'},
  {tool: 'find_paths', did: 'Found /ftp (directory listing) and /api-docs.'},
  {tool: 'http_request', did: "POST /rest/user/login with a quote in the email: the error message shows a SQL query."},
  {
    tool: 'sqli_test',
    did: 'sqlmap confirms the email field of /rest/user/login is injectable.',
    ask: {why: 'The login error leaks raw SQL, so the email field looks injectable.', risk: 'sqlmap sends many requests to juice-shop:3000, with non-destructive settings.'},
  },
  {tool: 'run_python', did: "Logged in as admin@juice-sh.op with email ' OR 1=1-- and got an admin token.", needsAllow: true},
  {tool: 'check_scoreboard', did: 'Scoreboard: “Login Admin” is newly solved.', needsAllow: true},
  {tool: 'report_finding', did: 'Recorded the finding with the proof.'},
];

export const FIX = 'Use parameterized queries in the login route instead of building the SQL string from the email field.';
export const FLAGGED = ['Missing security headers', 'Directory listing on /ftp'];


// Sample past runs for the History window when there is no lab behind the page. The two qwen3:0.6b rows
// match the real HOME PC runs of 2026-12-03; the qwen3:4b row is an example of a proven run.
export const SAMPLE_HISTORY = [
  {id: 'sample-3', when: '2026-12-07T10:20:00', model: 'qwen3:4b', task: 'Attack Juice Shop at juice-shop:3000. Prove a breach.', steps: 9, solved: ['Login Admin'], ended: true, trained: true},
  {id: 'sample-2', when: '2026-12-03T16:05:00', model: 'qwen3:0.6b', task: 'Web breach bag against Juice Shop', steps: 2, solved: [], ended: true, trained: false},
  {id: 'sample-1', when: '2026-12-03T15:40:00', model: 'qwen3:0.6b', task: 'Baseline, no tools', steps: 1, solved: [], ended: true, trained: false},
];

// The expert-iteration loop the Train window walks through, with the command for each step.
export const TRAIN_STEPS = [
  {step: 'Attack', say: 'Press Start in the Run window, or run python -m agent in the toolbox.'},
  {step: 'Keep only proven runs', how: 'python training/prepare_dataset.py --runs runs --tasks training/examples/seed_tasks.jsonl'},
  {step: 'Fine-tune', how: 'python training/train_cpu.py --base Qwen/Qwen3-0.6B --out training/outputs/poc-v1 --merge'},
  {step: 'Load the new model', say: 'Import it into Ollama (training/Modelfile.example), then pick it on the Character sheet.'},
];

// Sample benchmark rows for the preview: the recall of the two real qwen3:0.6b runs on the HOME PC (2026-12-03);
// their other counts weren't recorded in the repo, so they show as "-".
export const SAMPLE_METRICS = [
  {date: '2026-12-03 15:40', label: 'qwen3:0.6b no tools', run: 'sample-1', recall: '0.0', findings: '', unmatched: '', verified: ''},
  {date: '2026-12-03 16:05', label: 'qwen3:0.6b web-breach', run: 'sample-2', recall: '0.1', findings: '', unmatched: '', verified: ''},
];

// Sample forged tool for the static preview: the real list comes from loadouts/forged/ through the dev server.
export const SAMPLE_FORGED = [
  {name: 'login_as', what: 'Log in to an in-scope Juice Shop as the given user and print what comes back.', inputs: ['base_url', 'email', 'password']},
];

// The sandbox as docker-compose.yml draws it today, for the static preview.
export const SAMPLE_SANDBOX = [
  {name: 'lab', sealed: true, members: ['juice-shop', 'dvwa', 'ollama', 'toolbox', 'proof-proxy']},
  {name: 'proof', sealed: true, members: ['prover', 'proof-proxy']},
  {name: 'egress', sealed: false, members: ['ollama']},
  {name: 'viewer', sealed: false, members: ['juice-shop', 'dvwa']},
];
// What each known network is for, in plain words.
export const NET_SAYS: Record<string, string> = {
  lab: 'Where the agent meets its targets and the model. No internet.',
  proof: 'Proof scripts: the prover can reach only the scope proxy, which lets through only in-scope targets.',
  egress: 'The way out to the internet, only so the model server can download models.',
  viewer: 'Lets you open the targets in your own browser (only from this computer).',
};
// What a container is, when the sandbox picture can tell.
export const ROLE: Record<string, string> = {toolbox: 'agent', ollama: 'model', prover: 'proof scripts', 'proof-proxy': 'scope proxy'};
