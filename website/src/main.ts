import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface SeedRow {
  seed: number; maml_correct: number; mamlpp_correct: number; n: number;
  maml_correct_text: string; mamlpp_correct_text: string; maml_pct_text: string; mamlpp_pct_text: string;
  diff_pp: number; diff_text: string; rates_moved: boolean;
}
interface Summary { n_seeds: number; mean_diff_pp: number; mean_text: string; ci95_pp: [number, number]; ci_text: [string, string]; verdict: string; margin_pp: number }
interface Prefs { theme: "system" | "light" | "dark"; seed: number; compare: number }

const PREFS_KEY = "how-to-train-maml-prefs";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const themeSelect = document.querySelector<HTMLSelectElement>("#theme")!;

let prefs: Prefs = sanitize(readPrefs<Prefs>(PREFS_KEY, { theme: "system", seed: 1, compare: 0 }));
let playback: Playback | undefined;

function sanitize(p: Prefs): Prefs {
  const theme = p.theme === "light" || p.theme === "dark" ? p.theme : "system";
  const seed = Number.isInteger(p.seed) && p.seed >= 1 && p.seed <= 5 ? p.seed : 1;
  const compare = Number.isInteger(p.compare) && p.compare >= 0 && p.compare <= 5 && p.compare !== seed ? p.compare : 0;
  return { theme, seed, compare };
}

function applyTheme(): void {
  if (prefs.theme === "system") document.documentElement.removeAttribute("data-theme");
  else document.documentElement.setAttribute("data-theme", prefs.theme);
  themeSelect.value = prefs.theme;
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function drawStrip(host: HTMLElement, seeds: SeedRow[], s: Summary, selected: number): void {
  const W = 560, rowH = 36, top = 16, left = 76, right = 112;
  const H = top + rowH * (seeds.length + 1) + 44;
  const lo = -0.5, hi = 4;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "strip-title" });
  root.append(svg("title", { id: "strip-title" }, `MAML++ minus MAML per seed: ${seeds.map((r) => `seed ${r.seed} ${r.diff_text}`).join(", ")}; mean ${s.mean_text}, 95% interval ${s.ci_text[0]} to ${s.ci_text[1]}`));
  const axisY = top + rowH * (seeds.length + 1);
  for (const t of [0, 1, 2, 3, 4]) {
    root.append(svg("line", { x1: x(t), x2: x(t), y1: top - 8, y2: axisY, class: t === 0 ? "zero" : "grid" }));
    root.append(svg("text", { x: x(t), y: axisY + 18, class: "tick", "text-anchor": "middle" }, String(t)));
  }
  root.append(svg("line", { x1: x(s.margin_pp), x2: x(s.margin_pp), y1: top - 8, y2: axisY, class: "margin" }));
  root.append(svg("text", { x: x(s.margin_pp) + 6, y: top - 2, class: "tick" }, "2.0 margin"));
  root.append(svg("text", { x: left, y: axisY + 38, class: "tick" }, "points, MAML++ minus MAML"));
  seeds.forEach((r, i) => {
    const y = top + rowH * i + rowH / 2;
    const on = r.seed === selected;
    const g = svg("g", { class: on ? "pair on" : "pair", "data-row": r.seed });
    g.append(svg("text", { x: 8, y: y + 5, class: "rowlabel" }, `Seed ${r.seed}`));
    g.append(svg("line", { x1: x(0), x2: x(r.diff_pp), y1: y, y2: y, class: "join" }));
    g.append(svg("line", { x1: x(0), x2: x(0), y1: y - 8, y2: y + 8, class: "base-stroke" }));
    g.append(svg("line", { x1: x(r.diff_pp), x2: x(r.diff_pp), y1: y - 10, y2: y + 10, class: "pp-stroke" }));
    g.append(svg("text", { x: W - right + 12, y: y + 5, class: "value" }, r.diff_text));
    root.append(g);
  });
  const my = top + rowH * seeds.length + rowH / 2;
  root.append(svg("text", { x: 8, y: my + 5, class: "rowlabel strong" }, "Mean"));
  root.append(svg("line", { x1: x(s.ci95_pp[0]), x2: x(s.ci95_pp[1]), y1: my, y2: my, class: "interval" }));
  for (const v of s.ci95_pp) root.append(svg("line", { x1: x(v), x2: x(v), y1: my - 6, y2: my + 6, class: "interval" }));
  root.append(svg("circle", { cx: x(s.mean_diff_pp), cy: my, r: 6, class: "mean" }));
  root.append(svg("text", { x: W - right + 12, y: my + 5, class: "value strong" }, s.mean_text));
  host.replaceChildren(root);
}

function pairTick(r: SeedRow): SVGElement {
  // Same 44% to 54% window for every card so two seeds can be compared by eye.
  const W = 240, lo = 44, hi = 54;
  const x = (pct: number) => 8 + ((pct - lo) / (hi - lo)) * (W - 16);
  const a = (100 * r.maml_correct) / r.n, b = (100 * r.mamlpp_correct) / r.n;
  const root = svg("svg", { viewBox: `0 0 ${W} 28`, class: "pairtick", "aria-hidden": "true" });
  root.append(svg("line", { x1: 8, x2: W - 8, y1: 14, y2: 14, class: "grid" }));
  root.append(svg("line", { x1: x(a), x2: x(b), y1: 14, y2: 14, class: "join" }));
  root.append(svg("line", { x1: x(a), x2: x(a), y1: 6, y2: 22, class: "base-stroke" }));
  root.append(svg("line", { x1: x(b), x2: x(b), y1: 4, y2: 24, class: "pp-stroke" }));
  return root;
}

function card(r: SeedRow, role: string): HTMLElement {
  const box = el("article", "seed-card");
  box.append(el("h3", undefined, `${role}: seed ${r.seed}`));
  box.append(pairTick(r));
  const dl = el("dl", "pair-list");
  const add = (k: string, v: string) => { dl.append(el("dt", undefined, k)); dl.append(el("dd", "fig", v)); };
  add("MAML", `${r.maml_correct_text} of 2,400 (${r.maml_pct_text}%)`);
  add("MAML++", `${r.mamlpp_correct_text} of 2,400 (${r.mamlpp_pct_text}%)`);
  add("Gap", `${r.diff_text} points`);
  add("Inner rates", r.rates_moved ? "moved from 0.1 by more than 0.005" : "did not move past 0.005");
  box.append(dl);
  return box;
}

function render(data: StudyData): void {
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  const seeds = data.seeds as SeedRow[];
  const summary = data.summary as Summary;
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    const c = claims.get(node.dataset.claim!);
    node.textContent = c ? c.text : "";
  });
  document.querySelector("#verdict")!.textContent = summary.verdict;
  const evidence = document.querySelector<HTMLOListElement>("#evidence")!;
  evidence.replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("span", "label", `${c.id}, ${c.label}`), document.createTextNode(` ${c.text}`));
    return li;
  }));

  const stripHost = document.querySelector<HTMLElement>("#strip")!;
  stripHost.setAttribute("role", "region");
  stripHost.setAttribute("aria-label", "Paired difference chart, scrolls sideways on narrow screens");
  stripHost.tabIndex = 0;
  stripHost.classList.add("scroll-region");

  const seedBox = document.querySelector<HTMLElement>("#seeds")!;
  const compare = document.querySelector<HTMLSelectElement>("#compare")!;
  const cards = document.querySelector<HTMLElement>("#cards")!;

  const show = () => {
    seedBox.querySelectorAll<HTMLButtonElement>("button").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === prefs.seed)));
    compare.replaceChildren(el("option", undefined, "No second seed"), ...seeds.filter((r) => r.seed !== prefs.seed).map((r) => el("option", undefined, `Seed ${r.seed}`)));
    compare.options[0].value = "0";
    for (const o of [...compare.options].slice(1)) o.value = o.textContent!.replace("Seed ", "");
    compare.value = String(prefs.compare);
    const main = seeds.find((r) => r.seed === prefs.seed)!;
    const other = seeds.find((r) => r.seed === prefs.compare);
    cards.replaceChildren(card(main, "Selected"), ...(other ? [card(other, "Compared")] : []));
    drawStrip(stripHost, seeds, summary, prefs.seed);
    writePrefs(PREFS_KEY, prefs);
  };
  const choose = (seed: number) => { prefs = sanitize({ ...prefs, seed, compare: prefs.compare === seed ? 0 : prefs.compare }); show(); };

  seedBox.replaceChildren(...seeds.map((r) => {
    const b = el("button", "seed-button", `Seed ${r.seed}`);
    b.type = "button";
    b.dataset.seed = String(r.seed);
    b.addEventListener("click", () => { playback?.pause(); choose(r.seed); });
    return b;
  }));
  compare.addEventListener("change", () => { prefs = sanitize({ ...prefs, compare: Number(compare.value) }); show(); });

  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const syncMotion = () => { play.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playback = new Playback(seeds.length, 900, (i) => choose(seeds[i].seed), (state) => {
    playState.textContent = state;
    play.textContent = state === "playing" ? "Pause" : "Step through seeds";
  });
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") { playback!.pause(); return; }
    if (playState.textContent === "done") playback!.reset();
    playback!.play();
  });

  document.querySelector("#export")!.addEventListener("click", () => {
    const picked = seeds.filter((r) => r.seed === prefs.seed || r.seed === prefs.compare);
    downloadJson(`maml-seed-record-seed${prefs.seed}.json`, {
      kind: "seed-record",
      setting: "Omniglot 20-way 1-shot, 60 outer iterations, test split",
      verdict: summary.verdict,
      seeds: picked.map(({ seed, maml_correct, mamlpp_correct, n, diff_text, rates_moved }) => ({ seed, maml_correct, mamlpp_correct, n, diff_text, rates_moved })),
    }, data, ["C3", "C5", "C6"]);
  });
  show();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.seeds) || typeof data.summary !== "object" || data.summary === null) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

applyTheme();
themeSelect.addEventListener("change", () => { prefs = sanitize({ ...prefs, theme: themeSelect.value as Prefs["theme"] }); applyTheme(); writePrefs(PREFS_KEY, prefs); });
document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
