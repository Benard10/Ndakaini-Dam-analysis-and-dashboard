import data from '../Data/Outputs/Dashboard/data.json';
import { historyMarkup, storyProfile } from './charts';
import { setupStory } from './story';

import hydro from '../Data/Outputs/Dashboard/hydro.json';
import forest from '../Data/Outputs/Dashboard/forest.json';

// Populate the live figures before Story copies them into its quarterly panel.
const overlap = forest.features[0].properties;
document.getElementById('forestShare')!.textContent =
  `Forest reserve within the catchment · ${overlap.overlap_km2.toFixed(2)} km² (${overlap.share.toFixed(1)}%)`;
const latest = hydro.flow.at(-1)!;
const metrics: [number | null, string][] = [
  [hydro.total, 'km²'], [hydro.area, 'km²'],
  [latest.Inflow_m3s, 'm³/s'], [latest.Outflow_m3s, 'm³/s'],
  [latest.Runoff_anomaly_pct, '%'], [latest.Storage_deficit_pct, '%'],
  [latest.Rain_mm, 'mm'], [latest.Runoff_mm, 'mm'],
];
document.querySelectorAll('#hydroStats b').forEach((node, i) => {
  const [value, unit] = metrics[i];
  node.textContent = value == null ? 'No data' : value.toFixed(2) + (unit === '%' ? '' : ' ') + unit;
});

export const trendSVG =
  '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="185" viewBox="0 0 600 185" font-family="Segoe UI, sans-serif" font-size="12" fill="#d6dce4"><rect width="600" height="185" fill="#18181c"/>' +
  historyMarkup(0, 600, 185, data.rows.length - 1, data.rows) +
  '</svg>';

const loading = document.getElementById('analysisLoading')!;
const loadError = document.getElementById('analysisError')!;
let analysis: typeof import('./app') | undefined;

setupStory(
  storyProfile(),
  'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(trendSVG),
  async (reading, explore) => {
    if (reading) {
      loading.hidden = true;
      document.body.classList.remove('loadingAnalysis');
      analysis?.setAnalysisVisible(false, false);
      return;
    }
    if (!analysis) {
      document.body.classList.add('loadingAnalysis');
      loading.hidden = false;
      loadError.hidden = true;
      loading.classList.remove('failed');
      try {
        analysis = await import('./app');
      } catch {
        loading.classList.add('failed');
        loadError.hidden = false;
        return;
      }
      if (document.body.classList.contains('reading')) return;
      loading.hidden = true;
      document.body.classList.remove('loadingAnalysis');
    }
    analysis.setAnalysisVisible(true, explore);
  },
);

// Keep the tooltip outside the chart and sticky story panels to avoid clipping.
const hint = document.createElement('div');
hint.className = 'controlHint';
hint.hidden = true;
hint.setAttribute('aria-hidden', 'true');
document.body.append(hint);
const timeline = document.querySelector<HTMLInputElement>('#range')!;
const hintTargets = document.querySelectorAll<HTMLElement>(
  '#steps button, #earlier, #later, #prev, #next, #range',
);
function hideHint() {
  hint.hidden = true;
}
function showHint(control: HTMLElement) {
  const step = control.dataset.step;
  const name = control.getAttribute('aria-valuetext') || control.getAttribute('aria-label');
  if (!name || control.matches(':disabled')) return hideHint();
  hint.textContent = step === undefined ? name : (Number(step) + 1) + ' · ' + name;
  hint.hidden = false;
  const rect = control.getBoundingClientRect();
  const fraction = control === timeline ? timeline.valueAsNumber / Number(timeline.max) : 0.5;
  const x = rect.left + rect.width * fraction - hint.offsetWidth / 2;
  hint.style.left = Math.max(6, Math.min(innerWidth - hint.offsetWidth - 6, x)) + 'px';
  hint.style.top = (rect.top > hint.offsetHeight + 8
    ? rect.top - hint.offsetHeight - 6 : rect.bottom + 6) + 'px';
}
hintTargets.forEach(control => {
  control.onpointerenter = e => { if (e.pointerType !== 'touch') showHint(control); };
  control.onpointerleave = hideHint;
  control.onfocus = () => { if (control.matches(':focus-visible')) showHint(control); };
  control.onblur = hideHint;
  if (control !== timeline) control.addEventListener('click', hideHint);
});
timeline.addEventListener('input', () => showHint(timeline));
timeline.addEventListener('change', () => { if (!timeline.matches(':focus-visible')) hideHint(); });
window.addEventListener('resize', hideHint);
document.addEventListener('scroll', hideHint, true);
document.addEventListener('keydown', e => { if (e.key === 'Escape') hideHint(); });
new MutationObserver(() => {
  if (!hint.hidden && timeline.matches(':hover, :focus-visible')) showHint(timeline);
}).observe(timeline, { attributes: true, attributeFilter: ['aria-valuetext'] });

document.querySelectorAll('.layerOptions input').forEach(input => input.setAttribute('role', 'switch'));
for (const group of document.querySelectorAll('#modes, #tabs, .partNav, #steps')) {
  const buttons = Array.from(group.querySelectorAll('button'));
  group.addEventListener('keydown', event => {
    if (!(event instanceof KeyboardEvent) || event.altKey || event.ctrlKey || event.metaKey) return;
    const index = buttons.indexOf(event.target as HTMLButtonElement);
    if (index < 0) return;
    const last = buttons.length - 1;
    const next = { ArrowLeft: Math.max(0, index - 1), ArrowRight: Math.min(last, index + 1),
      Home: 0, End: last }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    buttons[next].focus({ preventScroll: true });
  });
}
