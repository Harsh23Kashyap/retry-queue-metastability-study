import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

type ArmKey = "fifo" | "backoff" | "backoff_uncapped" | "priority";
interface ArmVals { mean_pending_post: number; pending_tail_mean: number; recovered: boolean; useful_acks_post_mean: number; original_share_50_after_shock: number | null }
interface Unit { seed: number; shock: [number, number, number]; baseline_tail_pending: number; arms: Record<ArmKey, ArmVals> }
type Data = StudyData & { units: Unit[] };

const ARMS: { key: ArmKey; label: string }[] = [
  { key: "fifo", label: "FIFO, fixed retries" },
  { key: "backoff", label: "Capped backoff" },
  { key: "backoff_uncapped", label: "Uncapped backoff" },
  { key: "priority", label: "Separate queues" },
];
const PREFS_KEY = "study-014-prefs";
const SVGNS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const whole = (n: number) => Math.round(n).toLocaleString("en-US");
const oneDp = (n: number) => n.toLocaleString("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const stepRange = (u: Unit) => `steps ${u.shock[0]} to ${u.shock[1] - 1}, +${u.shock[2]} per step`;
const armLabel = (k: ArmKey) => ARMS.find((a) => a.key === k)!.label;

let data: Data;
let playback: Playback | undefined;
let state = { seed: 1, a: "priority" as ArmKey, b: "backoff_uncapped" as ArmKey };

function claimText(id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function unit(): Unit {
  return data.units.find((u) => u.seed === state.seed) ?? data.units[0];
}

function renderStatic(): void {
  $("#finding").textContent = claimText("C1");
  $("#control").textContent = claimText("C3");
  $("#c7").textContent = claimText("C7");
  $("#c6").textContent = claimText("C6");
  $("#c8").textContent = claimText("C8");
  $("#c9").textContent = claimText("C9");
  const list = $("#ext-claims");
  list.replaceChildren(...["C1", "C2", "C3", "C4", "C5"].map((id) => {
    const li = document.createElement("li");
    li.textContent = claimText(id);
    return li;
  }));
  const s = data.units.find((u) => u.seed === 1)!;
  const saved = $("#saved");
  saved.replaceChildren();
  const head = document.createElement("p");
  head.innerHTML = `<span class="seed-id">seed 1</span> <span class="seed-id">${stepRange(s)}</span>`;
  const dl = document.createElement("dl");
  dl.className = "pair-list";
  const rows: [string, string][] = [
    ["No-shock reference", `${oneDp(s.baseline_tail_pending)} pending`],
    ...ARMS.map((a) => [a.label, `${whole(s.arms[a.key].mean_pending_post)} pending after the shock, ${s.arms[a.key].recovered ? "recovered" : "did not recover"}`] as [string, string]),
  ];
  for (const [k, v] of rows) {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v;
    dl.append(dt, dd);
  }
  saved.append(head, dl);
}

function fillSelects(): void {
  const seed = $<HTMLSelectElement>("#seed");
  seed.replaceChildren(...data.units.map((u) => new Option(`seed ${u.seed}: ${stepRange(u)}`, String(u.seed))));
  for (const id of ["#arm-a", "#arm-b"]) {
    $<HTMLSelectElement>(id).replaceChildren(...ARMS.map((a) => new Option(a.label, a.key)));
  }
}

function renderChart(): void {
  const svg = $("#chart") as unknown as SVGSVGElement;
  svg.replaceChildren();
  const left = 150, right = 740, top = 24, rail = 48;
  const lo = Math.log10(10), hi = Math.log10(10000);
  const x = (v: number) => left + ((Math.log10(Math.max(v, 10)) - lo) / (hi - lo)) * (right - left);
  const el = (name: string, attrs: Record<string, string | number>, text?: string) => {
    const e = document.createElementNS(SVGNS, name);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
    if (text !== undefined) e.textContent = text;
    svg.append(e);
    return e;
  };
  const refs = data.units.map((u) => u.baseline_tail_pending);
  el("rect", { x: x(Math.min(...refs)), y: top - 8, width: Math.max(2, x(Math.max(...refs)) - x(Math.min(...refs))), height: rail * 4, class: "ref-band" });
  for (const v of [10, 100, 1000, 10000]) {
    el("line", { x1: x(v), x2: x(v), y1: top - 8, y2: top + rail * 4 - 8, class: "grid" });
    el("text", { x: x(v), y: top + rail * 4 + 8, "text-anchor": "middle", class: "axis" }, v.toLocaleString("en-US"));
  }
  el("text", { x: right, y: top + rail * 4 + 26, "text-anchor": "end", class: "axis" }, "mean pending requests from shock end to step 299 (log)");
  ARMS.forEach((a, i) => {
    const y = top + i * rail + 12;
    el("text", { x: 0, y: y + 4, class: "rail-label" }, a.label);
    el("line", { x1: left, x2: right, y1: y, y2: y, class: "rail" });
    for (const u of data.units) {
      if (u.seed === state.seed) continue;
      const vx = x(u.arms[a.key].mean_pending_post);
      el("line", { x1: vx, x2: vx, y1: y - 10, y2: y + 10, class: "tick" });
    }
    const s = unit();
    const sx = x(s.arms[a.key].mean_pending_post);
    el("line", { x1: sx, x2: sx, y1: y - 16, y2: y + 16, class: "tick-selected" });
  });
  const s = unit();
  $("#chart-desc").textContent = `Selected: seed ${s.seed}. ` + ARMS.map((a) => `${a.label} ${whole(s.arms[a.key].mean_pending_post)}`).join(", ") + `. The pale band spans the no-shock reference across all shocks.`;
}

function renderCase(): void {
  const s = unit();
  $<HTMLSelectElement>("#seed").value = String(s.seed);
  $<HTMLSelectElement>("#arm-a").value = state.a;
  $<HTMLSelectElement>("#arm-b").value = state.b;
  $("#case-title").textContent = `Seed ${s.seed}: shock over ${stepRange(s)}; no-shock reference ${oneDp(s.baseline_tail_pending)} pending`;
  const table = $("#evidence");
  const rows = [
    ["Policy", "Mean pending after the shock", "Mean pending, last 20 steps", "Useful acks per step after the shock", "Share of originals served, 50 steps after the shock", "Recovered"],
    ...ARMS.map((a) => {
      const v = s.arms[a.key];
      return [a.label, whole(v.mean_pending_post), oneDp(v.pending_tail_mean), oneDp(v.useful_acks_post_mean), v.original_share_50_after_shock === null ? "none served" : v.original_share_50_after_shock.toFixed(3), v.recovered ? "yes" : "no"];
    }),
  ];
  table.replaceChildren(...rows.map((r, i) => {
    const tr = document.createElement("tr");
    if (i > 0 && (ARMS[i - 1].key === state.a || ARMS[i - 1].key === state.b)) tr.className = "picked";
    r.forEach((c, j) => {
      const cell = document.createElement(i === 0 || j === 0 ? "th" : "td");
      if (i === 0) cell.setAttribute("scope", "col"); else if (j === 0) cell.setAttribute("scope", "row");
      cell.textContent = c;
      tr.append(cell);
    });
    return tr;
  }));
  const A = s.arms[state.a], B = s.arms[state.b];
  const diff = A.mean_pending_post - B.mean_pending_post;
  $("#compare").textContent = state.a === state.b
    ? "Pick two different policies to compare."
    : `${armLabel(state.a)} minus ${armLabel(state.b)}: ${diff < 0 ? "" : "+"}${whole(diff)} mean pending after the shock on seed ${s.seed}. ${armLabel(state.a)} ${A.recovered ? "recovered" : "did not recover"}; ${armLabel(state.b)} ${B.recovered ? "recovered" : "did not recover"}.`;
  renderChart();
}

function select(seed: number): void {
  state.seed = seed;
  writePrefs(PREFS_KEY, state);
  renderCase();
}

function render(d: StudyData): void {
  data = d as Data;
  if (!Array.isArray(data.units) || data.units.length === 0) throw new Error("no units");
  const saved = readPrefs(PREFS_KEY, state);
  const seeds = new Set(data.units.map((u) => u.seed));
  const armKeys = ARMS.map((a) => a.key);
  state = {
    seed: seeds.has(Number(saved.seed)) ? Number(saved.seed) : 1,
    a: armKeys.includes(saved.a) ? saved.a : "priority",
    b: armKeys.includes(saved.b) ? saved.b : "backoff_uncapped",
  };
  renderStatic();
  fillSelects();
  renderCase();
}

function wire(): void {
  $<HTMLSelectElement>("#seed").addEventListener("change", (e) => select(Number((e.target as HTMLSelectElement).value)));
  $<HTMLSelectElement>("#arm-a").addEventListener("change", (e) => { state.a = (e.target as HTMLSelectElement).value as ArmKey; writePrefs(PREFS_KEY, state); renderCase(); });
  $<HTMLSelectElement>("#arm-b").addEventListener("change", (e) => { state.b = (e.target as HTMLSelectElement).value as ArmKey; writePrefs(PREFS_KEY, state); renderCase(); });
  const play = $("#play"), pause = $("#pause"), ps = $("#playstate");
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; ps.hidden = true; }
  playback = new Playback(data.units.length, 600, (i) => select(data.units[i].seed), (s) => { ps.textContent = s; });
  play.addEventListener("click", () => playback!.play());
  pause.addEventListener("click", () => playback!.pause());
  $("#export").addEventListener("click", () => {
    const s = unit();
    downloadJson(`study-014-seed-${s.seed}-${state.a}-vs-${state.b}.json`, {
      kind: "policy-comparison",
      seed: s.seed,
      shock: s.shock,
      baseline_tail_pending: s.baseline_tail_pending,
      arm_a: state.a,
      arm_b: state.b,
      values: { [state.a]: s.arms[state.a], [state.b]: s.arms[state.b] },
      mean_pending_post_difference: s.arms[state.a].mean_pending_post - s.arms[state.b].mean_pending_post,
    }, data, ["C1", "C2", "C3", "C9"]);
  });
}

let wired = false;
async function start(): Promise<void> {
  status.classList.remove("visually-hidden");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    if (!wired) { wire(); wired = true; }
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("visually-hidden");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
