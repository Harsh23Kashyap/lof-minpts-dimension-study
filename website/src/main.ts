import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Geometry = "torus" | "cube";
type Dim = "d2" | "d4" | "d8";
interface Sample { q99_excess: number[]; sd_log_kdist: number; sd_log_kdist_predicted: number; median_in_degree_top1pct: number }
interface Case { seed: number; record_index: number; torus: Record<Dim, Sample>; cube: Record<Dim, Sample> }
interface Bench { seeds: number[]; minpts_grid: number[]; n_points: number; cases: Case[]; sources: { file: string; sha256: string }[] }
interface Prefs { seed: number; geometry: Geometry; minpts: number; compare: number | null }

const DIMS: Dim[] = ["d2", "d4", "d8"];
const DIM_N: Record<Dim, number> = { d2: 2, d4: 4, d8: 8 };
const PREFS_KEY = "lof-bench-prefs";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const example = document.querySelector<HTMLElement>("#example")!;

const fmt = (v: number) => v.toFixed(3);
const median = (xs: number[]) => { const s = [...xs].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
const geometryName = (g: Geometry) => (g === "torus" ? "torus, no border" : "unit cube, border kept");
const glyph = (g: Geometry) => `<svg class="notch-glyph${g === "cube" ? " cube" : ""}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="#glyph-${g}"/></svg>`;

function piece(fill: number, geometry: Geometry): string {
  // A square pattern piece filled from the bottom to the share given; torus pieces carry the edge notches.
  const top = 14 + (1 - fill) * 92;
  const edge = geometry === "torus"
    ? `<rect x="8" y="8" width="104" height="104" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="6 4"/>
       <path d="M52 8 l8 10 l8 -10 M52 112 l8 -10 l8 10 M8 44 l10 8 l-10 8 M8 60 l10 8 l-10 8 M112 44 l-10 8 l10 8 M112 60 l-10 8 l10 8" fill="none" stroke="currentColor" stroke-width="1.5"/>`
    : `<rect x="8" y="8" width="104" height="104" fill="none" stroke="currentColor" stroke-width="4"/>`;
  return `<svg viewBox="0 0 120 120" aria-hidden="true" focusable="false"><rect x="14" y="${top.toFixed(1)}" width="92" height="${(106 - top).toFixed(1)}" fill="currentColor" opacity="0.28"/>${edge}</svg>`;
}

function renderExample(bench: Bench): void {
  const c = bench.cases[0];
  const i = bench.minpts_grid.indexOf(10);
  const e2 = c.torus.d2.q99_excess[i];
  const e8 = c.torus.d8.q99_excess[i];
  const scale = Math.max(e2, e8);
  example.innerHTML = `
    <div class="pieces">
      <div class="piece">${piece(e2 / scale, "torus")}<span class="piece-label">2-d sample</span><span class="piece-value">${fmt(e2)}</span></div>
      <div class="piece">${piece(e8 / scale, "torus")}<span class="piece-label">8-d sample</span><span class="piece-value">${fmt(e8)}</span></div>
    </div>
    <figcaption id="example-caption">Seed ${c.seed}, torus, MinPts 10: each piece is one sample of ${bench.n_points.toLocaleString("en-US")} points, filled to its excess. Notches mark edges that join, so there is no border.</figcaption>`;
  example.hidden = false;
}

function chart(bench: Bench, p: Prefs): string {
  const W = 640, H = 360, L = 64, R = 24, T = 20, B = 44;
  const lo = Math.log10(0.01), hi = Math.log10(2);
  const y = (v: number) => T + (hi - Math.log10(v)) / (hi - lo) * (H - T - B);
  const xs: Record<Dim, number> = { d2: L + 60, d4: L + (W - L - R) / 2, d8: W - R - 60 };
  const off: Record<Geometry, number> = { torus: -28, cube: 28 };
  const k = bench.minpts_grid.indexOf(p.minpts);
  const parts: string[] = [];
  for (const t of [0.01, 0.03, 0.1, 0.3, 1]) parts.push(`<line x1="${L}" x2="${W - R}" y1="${y(t)}" y2="${y(t)}"/><text x="${L - 8}" y="${y(t) + 4}" text-anchor="end">${t}</text>`);
  for (const d of DIMS) parts.push(`<text x="${xs[d]}" y="${H - 14}" text-anchor="middle">d = ${DIM_N[d]}</text>`);
  const marks: string[] = [];
  for (const g of ["cube", "torus"] as Geometry[]) {
    const faded = g === p.geometry ? "" : " faded";
    for (const d of DIMS) {
      const vals = bench.cases.map((c) => c[g][d].q99_excess[k]);
      const x = xs[d] + off[g];
      vals.forEach((v, j) => marks.push(`<circle class="dot-${g}${faded}" cx="${x + (j - 4) * 3}" cy="${y(v).toFixed(1)}" r="3.5"/>`));
      marks.push(`<line class="median ${g}${faded}${faded ? "" : " on"}" x1="${x - 18}" x2="${x + 18}" y1="${y(median(vals)).toFixed(1)}" y2="${y(median(vals)).toFixed(1)}"/>`);
    }
  }
  const med2 = median(bench.cases.map((c) => c.torus.d2.q99_excess[k]));
  const guide = DIMS.map((d) => `${xs[d] + off.torus},${y(med2 * 2 / DIM_N[d]).toFixed(1)}`).join(" ");
  marks.push(`<polyline class="guide" points="${guide}"/>`);
  const line = (seed: number, cls: string) => {
    const c = bench.cases.find((x) => x.seed === seed)!;
    const pts = DIMS.map((d) => `${xs[d] + off[p.geometry]},${y(c[p.geometry][d].q99_excess[k]).toFixed(1)}`).join(" ");
    return `<polyline class="seed-line ${p.geometry} ${cls}" points="${pts}"/>`;
  };
  if (p.compare !== null) marks.push(line(p.compare, "compare"));
  marks.push(line(p.seed, "chosen"));
  const meds = (g: Geometry) => DIMS.map((d) => fmt(median(bench.cases.map((c) => c[g][d].q99_excess[k])))).join(", ");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-title chart-desc">
    <title id="chart-title">Excess at MinPts ${p.minpts} against dimension, 9 seeds per dimension</title>
    <desc id="chart-desc">Torus medians at d = 2, 4 and 8: ${meds("torus")}. Cube medians: ${meds("cube")}. Log scale from 0.01 to 2.</desc>
    <g class="ax">${parts.join("")}</g>${marks.join("")}</svg>`;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    render(await loadData());
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    example.hidden = true;
    errorBox.hidden = false;
  }
}

function render(data: StudyData): void {
  const bench = data.bench as Bench;
  if (!bench || !Array.isArray(bench.cases) || bench.cases.length === 0) throw new Error("no bench data");
  renderExample(bench);
  const grid = bench.minpts_grid;
  const saved = readPrefs<Prefs>(PREFS_KEY, { seed: bench.seeds[0], geometry: "torus", minpts: 10, compare: null });
  const p: Prefs = {
    seed: bench.seeds.includes(saved.seed) ? saved.seed : bench.seeds[0],
    geometry: saved.geometry === "cube" ? "cube" : "torus",
    minpts: grid.includes(saved.minpts) ? saved.minpts : 10,
    compare: saved.compare !== null && bench.seeds.includes(saved.compare) ? saved.compare : null,
  };
  app.innerHTML = `
    <div class="bench-grid">
      <div class="controls">
        <fieldset><legend>Seed</legend><div class="seed-buttons">${bench.seeds.map((s) => `<button type="button" data-seed="${s}" aria-pressed="false">${s}</button>`).join("")}</div></fieldset>
        <fieldset><legend>Geometry</legend><div class="geometry-buttons">
          <button type="button" data-geometry="torus" aria-pressed="false">${glyph("torus")}Torus, no border</button>
          <button type="button" data-geometry="cube" aria-pressed="false">${glyph("cube")}Unit cube, border kept</button></div></fieldset>
        <div><label for="minpts">MinPts</label><br><select id="minpts">${grid.map((m) => `<option value="${m}">${m}</option>`).join("")}</select></div>
        <div class="play-row"><button type="button" id="play">Step through MinPts</button><button type="button" id="pause" disabled>Pause</button><span id="playstate" aria-live="polite">Step-through not started</span></div>
        <div><label for="compare">Compare with</label><br><select id="compare"><option value="">No second seed</option>${bench.seeds.map((s) => `<option value="${s}">Seed ${s}</option>`).join("")}</select></div>
      </div>
      <div class="sheet-column">
        <section class="sheet" aria-labelledby="case-title">
          <h3 id="case-title"></h3>
          <p id="case-minpts"></p>
          <div class="scroll-region" role="region" aria-label="Excess by dimension" tabindex="0"><table id="case-table"></table></div>
          <dl class="pair-list facts" id="case-facts"></dl>
          <p class="sources" id="case-sources"></p>
          <figure class="chart-figure">
            <div class="scroll-region" role="region" aria-label="Chart of excess against dimension" tabindex="0" id="chart"></div>
            <figcaption>Excess against dimension, log scale, at the chosen MinPts. Dots are samples; short rules are medians of 9.</figcaption>
            <ul class="legend">
              <li>${glyph("torus")}Torus</li>
              <li>${glyph("cube")}Cube</li>
              <li><span class="swatch"></span>Chosen seed</li>
              <li><span class="swatch dash"></span>Compare seed</li>
              <li><span class="swatch dot"></span>1/d from the 2-d torus median</li>
            </ul>
          </figure>
          <div class="export-row"><button type="button" id="export" class="primary">Download this case</button><p>JSON with the data hash, claim ids and sources</p></div>
        </section>
      </div>
    </div>`;

  const minptsSel = app.querySelector<HTMLSelectElement>("#minpts")!;
  const compareSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;

  const update = () => {
    const k = grid.indexOf(p.minpts);
    const c = bench.cases.find((x) => x.seed === p.seed)!;
    const cmp = p.compare !== null ? bench.cases.find((x) => x.seed === p.compare)! : null;
    app.querySelectorAll<HTMLButtonElement>("[data-seed]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === p.seed)));
    app.querySelectorAll<HTMLButtonElement>("[data-geometry]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.geometry === p.geometry)));
    minptsSel.value = String(p.minpts);
    compareSel.value = p.compare === null ? "" : String(p.compare);
    app.querySelector("#case-title")!.textContent = `Seed ${p.seed}, ${geometryName(p.geometry)}`;
    app.querySelector("#case-minpts")!.textContent = `MinPts ${p.minpts}, ${bench.n_points.toLocaleString("en-US")} points per sample`;
    const head = `<tr><th scope="col">Dimension</th><th scope="col">Seed ${p.seed}</th>${cmp ? `<th scope="col" id="compare-title">Seed ${cmp.seed}</th>` : ""}<th scope="col">Median of 9</th></tr>`;
    const rows = DIMS.map((d) => `<tr><th scope="row">d = ${DIM_N[d]}</th><td class="num">${fmt(c[p.geometry][d].q99_excess[k])}</td>${cmp ? `<td class="num">${fmt(cmp[p.geometry][d].q99_excess[k])}</td>` : ""}<td class="num">${fmt(median(bench.cases.map((x) => x[p.geometry][d].q99_excess[k])))}</td></tr>`).join("");
    app.querySelector("#case-table")!.innerHTML = `<caption class="sr-only">Excess for the chosen seed${cmp ? ", the compare seed" : ""} and the median of 9 seeds</caption><thead>${head}</thead><tbody>${rows}</tbody>`;
    const e2 = c[p.geometry].d2.q99_excess[k], e8 = c[p.geometry].d8.q99_excess[k];
    app.querySelector("#case-facts")!.innerHTML = `
      <dt>8-d over 2-d, this seed</dt><dd>${fmt(e8 / e2)} (${e8 < e2 ? "8-d below 2-d" : "8-d at or above 2-d"})</dd>
      <dt>Log k-distance spread at MinPts 10, measured and Gamma model</dt><dd>2-d ${fmt(c[p.geometry].d2.sd_log_kdist)} and ${fmt(c[p.geometry].d2.sd_log_kdist_predicted)}; 8-d ${fmt(c[p.geometry].d8.sd_log_kdist)} and ${fmt(c[p.geometry].d8.sd_log_kdist_predicted)}</dd>`;
    app.querySelector("#case-sources")!.innerHTML = `Source: <code>raw-${p.geometry}-d2.json</code>, d4 and d8 in <code>results/extension</code>, record ${c.record_index}`;
    app.querySelector("#chart")!.innerHTML = chart(bench, p);
    writePrefs(PREFS_KEY, p);
  };

  const pb = new Playback(grid.length, 700, (i) => { p.minpts = grid[i]; update(); }, (s) => {
    playState.textContent = s === "playing" ? "Step-through playing" : s === "paused" ? "Step-through paused" : "Step-through finished";
    playBtn.disabled = s === "playing";
    pauseBtn.disabled = s !== "playing";
  });
  const motionPath = () => { const r = reducedMotion.matches; playBtn.hidden = r; pauseBtn.hidden = r; if (r) playState.textContent = "Reduced motion is on: use the MinPts picker"; };
  motionPath();
  reducedMotion.addEventListener("change", motionPath);

  app.querySelectorAll<HTMLButtonElement>("[data-seed]").forEach((b) => b.addEventListener("click", () => { p.seed = Number(b.dataset.seed); update(); }));
  app.querySelectorAll<HTMLButtonElement>("[data-geometry]").forEach((b) => b.addEventListener("click", () => { p.geometry = b.dataset.geometry === "cube" ? "cube" : "torus"; update(); }));
  minptsSel.addEventListener("change", () => { pb.pause(); p.minpts = Number(minptsSel.value); update(); });
  compareSel.addEventListener("change", () => { p.compare = compareSel.value === "" ? null : Number(compareSel.value); update(); });
  playBtn.addEventListener("click", () => {
    const k = grid.indexOf(p.minpts);
    pb.jump(k >= grid.length - 1 ? 0 : k);
    pb.play();
  });
  pauseBtn.addEventListener("click", () => pb.pause());
  app.querySelector("#export")!.addEventListener("click", () => {
    const k = grid.indexOf(p.minpts);
    const c = bench.cases.find((x) => x.seed === p.seed)!;
    const values = (cs: Case) => Object.fromEntries(DIMS.map((d) => [d, cs[p.geometry][d].q99_excess[k]]));
    const cmp = p.compare !== null ? bench.cases.find((x) => x.seed === p.compare)! : null;
    const files = DIMS.map((d) => `results/extension/raw-${p.geometry}-${d}.json`);
    downloadJson(`lof-case-seed${p.seed}-${p.geometry}-minpts${p.minpts}.json`, {
      seed: p.seed, geometry: p.geometry, minpts: p.minpts, n_points: bench.n_points,
      q99_excess: values(c), ratio_d8_over_d2: c[p.geometry].d8.q99_excess[k] / c[p.geometry].d2.q99_excess[k],
      compare: cmp ? { seed: cmp.seed, q99_excess: values(cmp) } : null,
      sources: bench.sources.filter((s) => files.includes(s.file)),
    }, data, data.bench_claim_ids as string[]);
  });

  update();
  app.hidden = false;
  app.setAttribute("data-ready", "");
  status.setAttribute("aria-busy", "false");
  status.textContent = "Example and bench read from the saved results";
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
