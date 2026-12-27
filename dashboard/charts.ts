import data from '../Data/Outputs/Layers/Dashboard/data.json';
import type outlook from '../Data/Outputs/Layers/Dashboard/outlook.json';

type RecordReading = Omit<(typeof data.rows)[number], 'water'>;
const P = data.profile as [number, number, number, boolean][];
const cutoff = data.rows.length;
export const keys = ['level', 'area', 'volume', 'capacity'] as const;

export const path = (d: string, color: string, width = 1, fill = 'none', dash = '') =>
  '<path d="' +
  d +
  '" stroke="' +
  color +
  '" stroke-width="' +
  width +
  '" fill="' +
  fill +
  '" stroke-dasharray="' +
  dash +
  '"/>';
export const label = (x: number, y: number, t: string | number, anchor = 'middle') =>
  '<text x="' + x + '" y="' + y + '" text-anchor="' + anchor + '">' + t + '</text>';
const dot = (x: number, y: number, r: number, c: string, f = c) =>
  '<circle cx="' +
  x +
  '" cy="' +
  y +
  '" r="' +
  r +
  '" fill="' +
  f +
  '" stroke="' +
  c +
  '" stroke-width="2"/>';
export function profileMarkup(l: number, w: number, h: number, record: RecordReading) {
  const X = (d: number) => 44 + ((w - 60) * d) / P.at(-1)![0],
    Y = (v: number) => h - 21 - ((v - 1970) * (h - 44)) / 120;
  const curve = (k: 1 | 2) => 'M' + P.map((p) => [X(p[0]), Y(p[k])].join(',')).join(' ');
  const ch = P.filter((p) => p[3]),
    a = X(ch[0][0]),
    b = X(ch.at(-1)![0]);
  let s = '';
  for (let v = 1980; v <= 2080; v += h < 145 ? 40 : 20)
    s += label(38, Y(v) + 4, v, 'end') + path('M44 ' + Y(v) + 'H' + (w - 16), '#35353b');
  for (let d = 0; d <= 1600; d += w < 400 ? 800 : 400) s += label(X(d), h - 4, d);
  s += path(curve(1) + 'V' + (h - 21) + 'H44Z', 'none', 0, '#423b30');
  s +=
    '<clipPath id="channel"><path d="' +
    curve(1) +
    'V0H44Z"/></clipPath><rect clip-path="url(#channel)" x="' +
    a +
    '" y="' +
    Y(l) +
    '" width="' +
    (b - a) +
    '" height="' +
    h +
    '" fill="#228eb3"/>';
  s +=
    path(curve(1), '#d7b575', 1.7) +
    path(curve(2), '#aeb8c4', 1.4, 'none', '2 4') +
    path('M44 ' + Y(2041) + 'H' + (w - 16), '#7ab7c9', 1, 'none', '5 4') +
    label((a + b) / 2 + 7, Y(2041) - 5, w < 345 ? 'Full 2,041 m' : 'Full supply 2,041 m', 'start');
  const mid = (a + b) / 2,
    top = Y(l),
    cx = Math.min(w - 132, Math.max(132, mid));
  const reading =
    l.toFixed(2) +
    ' m  /  ' +
    record.volume.toFixed(2) +
    ' Million Cubic Metres  /  ' +
    record.capacity.toFixed(1) +
    '%';
  s += path('M' + cx + ' 17L' + mid + ' ' + top, '#8aeaff', 1.3);
  s += dot(mid, top, 3, '#b2f4ff', '#006888');
  s +=
    '<g id="waterReading"><title>Estimated water elevation, storage and percentage of capacity for ' +
    record.year +
    ' Q' +
    record.q +
    '</title><rect x="' +
    (cx - 130) +
    '" y="0.5" width="260" height="17" rx="5" fill="#103642" stroke="#357a8b"/><text x="' +
    cx +
    '" y="12.5" text-anchor="middle" fill="#a8efff" font-size="10" font-weight="600">' +
    reading +
    '</text></g>';
  return s;
}
// Keep the story at its published quarter even when Analysis changes dates.
export function storyProfile() {
  const record = data.rows.find((r) => r.year === 2026 && r.q === 4)!;
  const svg =
    '<svg xmlns="http://www.w3.org/2000/svg" width="460" height="190" viewBox="0 0 460 190" font-family="Segoe UI, sans-serif" font-size="11" fill="#d6dce4"><rect width="460" height="190" fill="#18181c"/>' +
    profileMarkup(record.level, 460, 190, record) +
    '</svg>';
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
}
export function historyMarkup(
  j: number,
  w: number,
  h: number,
  i: number,
  series: RecordReading[],
  tail: (typeof outlook)[number][] = [],
) {
  const historical = series.length === cutoff;
  const lastIndex = series.length - 1;
  const bandValues = (p: 5 | 25 | 75 | 95) => tail.map((r) => r[`${keys[j]}${p}` as const]);
  const v = series.map((r) => r[keys[j]]),
    lo = Math.min(...v, ...bandValues(5)),
    hi = Math.max(...v, ...bandValues(95));
  const bottom = h - 21,
    span = h - 31;
  const X = (k: number) => 55 + (k * (w - 77)) / (series.length - 1),
    Y = (k: number) => bottom - (span * (v[k] - lo)) / (hi - lo);
  let s = '';
  for (const q of [0, 0.5, 1])
    s +=
      path('M55 ' + (bottom - span * q) + 'H' + (w - 22), '#35353b') +
      label(48, bottom + 4 - span * q, (lo + q * (hi - lo)).toFixed(j === 1 ? 2 : 1), 'end');
  const segment = (start: number, end: number) =>
    'M' +
    v
      .slice(start, end)
      .map((_, k) => X(k + start) + ',' + Y(k + start))
      .join(' ');
  const curve = segment(0, cutoff);
  s += path(curve + 'V' + (bottom + 4) + 'H55Z', 'none', 0, '#353120') + path(curve, '#ffe260', 2);
  if (tail.length) {
    const edge = (p: 5 | 25 | 75 | 95) =>
      bandValues(p).map((n, k) => X(cutoff + k) + ',' + (bottom - (span * (n - lo)) / (hi - lo)));
    for (const [a, b, color] of [
      [5, 95, '#183c51'],
      [25, 75, '#286985'],
    ] as const)
      s += path('M' + edge(a).concat(edge(b).reverse()).join(' ') + 'Z', 'none', 0, color);
  }
  if (!historical) {
    s += path(segment(cutoff - 1, series.length), '#62dcf1', 1.7);
    s += path('M' + X(cutoff) + ' 3V' + bottom, '#88bac4', 1);
  }
  series.forEach((r, k) => {
    if (
      historical
        ? k % 12 === 0
        : (k % (w < 560 ? 24 : 16) === 0 && k < lastIndex - 12) || k === lastIndex
    )
      s += label(X(k), h - 4, r.year);
    if (k >= cutoff) {
      s += dot(X(k), Y(k), k === cutoff ? 3 : 1.4, '#62dcf1', '#62dcf1');
      return;
    }
    s += dot(
      X(k),
      Y(k),
      r.estimated ? 3.5 : 1.5,
      r.estimated ? '#ffa86a' : '#ffe260',
      r.estimated ? '#19191d' : '#ffe260',
    );
  });
  return (
    s +
    path('M' + X(i) + ' 3V' + (bottom + 4), '#fff6c8', 1.5) +
    dot(X(i), Y(i), 5, '#fff6c8', 'white')
  );
}
