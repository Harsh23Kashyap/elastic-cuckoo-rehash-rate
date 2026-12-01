import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Arm { failures: number; resizing_failures: number; resizing_inserts: number }
interface Seed { seed: number; fixed: Arm; adaptive: Arm }

const PREFS_KEY = "ecpt-study-prefs";
const SCALE = 8192;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

function seedsOf(data: StudyData): Seed[] {
  const seeds = data.seeds as Seed[] | undefined;
  if (!Array.isArray(seeds) || seeds.length === 0) throw new Error("no seed rows");
  return seeds;
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function resizeRule(s: Seed): SVGSVGElement {
  const w = 600, rowH = 64, h = rowH + 50;
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, class: "rule", role: "img", "aria-label": `Seed ${s.seed}: fixed rule resize ${s.fixed.resizing_inserts} inserts with ${s.fixed.failures} failures, ${s.fixed.resizing_failures} inside the window; adaptive rule resize ${s.adaptive.resizing_inserts} inserts with ${s.adaptive.failures} failures, ${s.adaptive.resizing_failures} inside the window` }) as SVGSVGElement;
  const maxFail = 420;
  (["fixed", "adaptive"] as const).forEach((arm, i) => {
    const a = s[arm];
    const y = 8 + i * rowH;
    const cls = arm === "fixed" ? "mark-fixed" : "mark-adaptive";
    root.appendChild(svg("rect", { x: 0, y, width: w, height: 14, class: "track" }));
    root.appendChild(svg("rect", { x: 0, y, width: Math.max(2, (a.resizing_inserts / SCALE) * w), height: 14, class: cls }));
    const fy = y + 22;
    root.appendChild(svg("rect", { x: 0, y: fy, width: (a.failures / maxFail) * w, height: 10, class: "fail-outline" }));
    root.appendChild(svg("rect", { x: 0, y: fy, width: (a.resizing_failures / maxFail) * w, height: 10, class: cls }));
  });
  return root;
}

function ruleBlock(s: Seed): HTMLElement {
  const wrap = el("div", { class: "rule-block" });
  wrap.appendChild(el("p", { class: "rule-label" }, `Seed ${s.seed}`));
  wrap.appendChild(resizeRule(s));
  const legend = el("dl", { class: "legend" });
  for (const arm of ["fixed", "adaptive"] as const) {
    const a = s[arm];
    legend.appendChild(el("dt", {}, arm === "fixed" ? "Fixed one-step rule" : "Adaptive rule"));
    legend.appendChild(el("dd", { class: "num" }, `resize ${a.resizing_inserts} inserts; ${a.failures} failures, ${a.resizing_failures} inside the window`));
  }
  wrap.appendChild(legend);
  return wrap;
}

function evidenceSheet(s: Seed, label: string): HTMLElement {
  const box = el("div", { class: "sheet" });
  box.appendChild(el("h3", {}, `${label}: seed ${s.seed}`));
  const table = el("table");
  table.appendChild(el("caption", {}, `Both arms on seed ${s.seed}, from results/extension/rows.jsonl`));
  const head = el("tr");
  ["Arm", "Failures", "Inside resize window", "Resize length, inserts"].forEach((t) => head.appendChild(el("th", { scope: "col" }, t)));
  const thead = el("thead"); thead.appendChild(head); table.appendChild(thead);
  const body = el("tbody");
  for (const arm of ["fixed", "adaptive"] as const) {
    const a = s[arm];
    const tr = el("tr");
    tr.appendChild(el("th", { scope: "row" }, arm === "fixed" ? "Fixed one-step (control)" : "Adaptive"));
    [a.failures, a.resizing_failures, a.resizing_inserts].forEach((v) => tr.appendChild(el("td", { class: "num" }, String(v))));
    body.appendChild(tr);
  }
  table.appendChild(body);
  const region = el("div", { class: "scroll-region", role: "region", "aria-label": `Seed ${s.seed} table`, tabindex: "0" });
  region.appendChild(table);
  box.appendChild(region);
  box.appendChild(ruleBlock(s));
  return box;
}

function chart(seeds: Seed[]): HTMLElement {
  const w = 640, rowH = 40, left = 80, right = 40, h = seeds.length * rowH + 40;
  const max = 450;
  const x = (v: number) => left + (v / max) * (w - left - right);
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, class: "chart", role: "img", "aria-labelledby": "chart-desc" });
  [0, 100, 200, 300, 400].forEach((t) => {
    root.appendChild(svg("line", { x1: x(t), x2: x(t), y1: 8, y2: h - 24, class: "grid" }));
  });
  seeds.forEach((s, i) => {
    const y = 24 + i * rowH;
    root.appendChild(svg("line", { x1: x(s.adaptive.failures), x2: x(s.fixed.failures), y1: y, y2: y, class: "pair-line" }));
    root.appendChild(svg("circle", { cx: x(s.fixed.failures), cy: y, r: 6, class: "dot-fixed" }));
    root.appendChild(svg("circle", { cx: x(s.adaptive.failures), cy: y, r: 6, class: "dot-adaptive" }));
  });
  const fig = el("figure", { class: "chart-fig" });
  const region = el("div", { class: "scroll-region", role: "region", "aria-label": "Failure chart", tabindex: "0" });
  region.appendChild(root);
  fig.appendChild(region);
  const list = el("ul", { class: "chart-rows", id: "chart-desc" });
  seeds.forEach((s) => list.appendChild(el("li", { class: "num" }, `Seed ${s.seed}: fixed ${s.fixed.failures}, adaptive ${s.adaptive.failures}, difference ${s.fixed.failures - s.adaptive.failures}`)));
  fig.appendChild(list);
  fig.appendChild(el("figcaption", {}, "Grey dot: fixed one-step rule (control). Magenta dot: adaptive rule. Axis starts at zero failures. Each trial is 13516 inserts."));
  return fig;
}

function render(data: StudyData): void {
  const seeds = seedsOf(data);
  const prefs = readPrefs(PREFS_KEY, { seed: seeds[0].seed, compare: seeds[seeds.length - 1].seed });
  let current = seeds.find((s) => s.seed === prefs.seed) ?? seeds[0];
  let other = seeds.find((s) => s.seed === prefs.compare) ?? seeds[seeds.length - 1];

  document.querySelector("#lead-rule")!.replaceChildren(ruleBlock(seeds[0]));
  document.querySelector("#chart")!.replaceChildren(chart(seeds));

  app.replaceChildren();
  const pick = el("fieldset", { class: "seed-pick" });
  pick.appendChild(el("legend", {}, "Evaluation seed"));
  const buttons = seeds.map((s) => {
    const b = el("button", { type: "button", "data-seed": String(s.seed), "aria-pressed": "false" }, String(s.seed));
    b.addEventListener("click", () => { current = s; update(); });
    pick.appendChild(b);
    return b;
  });
  app.appendChild(pick);

  const cmpLabel = el("label", { for: "compare" }, "Compare with seed");
  const select = el("select", { id: "compare" });
  seeds.forEach((s) => select.appendChild(el("option", { value: String(s.seed) }, String(s.seed))));
  select.addEventListener("change", () => { other = seeds.find((s) => String(s.seed) === select.value) ?? other; update(); });
  const controls = el("div", { class: "controls" });
  controls.append(cmpLabel, select);

  const play = el("button", { type: "button", id: "play", class: "text-btn" }, "Step through all seeds");
  const pause = el("button", { type: "button", id: "pause", class: "text-btn" }, "Pause");
  const playState = el("span", { id: "playstate", class: "muted" }, "paused");
  const exportBtn = el("button", { type: "button", id: "export", class: "primary" }, "Export this comparison");
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playState.hidden = true; }
  controls.append(play, pause, playState, exportBtn);
  app.appendChild(controls);

  const result = el("div", { id: "result", class: "stack-grid", "aria-live": "polite" });
  app.appendChild(result);

  const playback = new Playback(seeds.length, 1200, (i) => { current = seeds[i]; update(); }, (s) => { playState.textContent = s; });
  play.addEventListener("click", () => playback.play());
  pause.addEventListener("click", () => playback.pause());

  exportBtn.addEventListener("click", () => {
    downloadJson(`ecpt-seed-${current.seed}-vs-${other.seed}.json`, { selected: current, compared: other }, data, ["C1", "C3", "C15"]);
  });

  function update(): void {
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.seed === String(current.seed))));
    select.value = String(other.seed);
    result.replaceChildren(evidenceSheet(current, "Selected"), evidenceSheet(other, "Compared"));
    writePrefs(PREFS_KEY, { seed: current.seed, compare: other.seed });
  }
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
