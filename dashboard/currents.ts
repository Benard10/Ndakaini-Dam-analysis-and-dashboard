import type { Map as MapLibreMap } from 'maplibre-gl';
type Route = { geometry: { coordinates: number[][] } };
export function animateStreams(
  map: MapLibreMap,
  streams: Route[],
  outlet: Route,
  control: HTMLButtonElement,
  visible: HTMLInputElement,
) {
  const canvas = document.createElement('canvas');
  canvas.id = 'currentArrows';
  canvas.setAttribute('aria-hidden', 'true');
  canvas.style.cssText = 'position:absolute;top:0;left:0;pointer-events:none';
  map.getContainer().append(canvas);
  const ctx = canvas.getContext('2d')!;
  const routes = [...streams, outlet].map((f) => f.geometry.coordinates);
  const starts = new Map(routes.map((r, k) => [r[0].join(','), k]));
  const next = routes.map((r) => starts.get(r.at(-1)!.join(',')));
  type Vertex = { x: number; y: number; d: number };
  let paths: Vertex[][] = [],
    remaining: number[] = [];
  let playing = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  let offset = 0,
    last = 0,
    frame = 0,
    w = 0,
    h = 0;
  // Screen-space motion is illustrative, independent of measured discharge.
  const spacing = 104;
  const speed = 10; // CSS pixels per second
  const heads = new Set(next);
  const tailLength = 16;
  function project() {
    // Match the rendered map, even while the surrounding panel is resizing.
    const base = map.getCanvas();
    w = base.clientWidth;
    h = base.clientHeight;
    canvas.style.width = w + 'px';
    canvas.style.height = h + 'px';
    if (!w || !h) return refresh();
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    if (canvas.width !== Math.round(w * ratio) || canvas.height !== Math.round(h * ratio)) {
      canvas.width = Math.round(w * ratio);
      canvas.height = Math.round(h * ratio);
    }
    ctx.setTransform(canvas.width / w, 0, 0, canvas.height / h, 0, 0);
    paths = routes.map((r) => {
      const points: Vertex[] = [];
      for (const coord of r) {
        const { x, y } = map.project(coord as [number, number]),
          prev = points.at(-1);
        points.push({ x, y, d: prev ? prev.d + Math.hypot(x - prev.x, y - prev.y) : 0 });
      }
      return points;
    });
    // Synchronize highlights across tributary junctions using distance to shore.
    remaining = paths.map((_, k) => {
      let d = 0;
      for (let j: number | undefined = k; j !== undefined; j = next[j]) d += paths[j].at(-1)!.d;
      return d;
    });
    refresh();
  }
  function draw() {
    ctx.clearRect(0, 0, w, h);
    if (!visible.checked || map.getZoom() < 9.4 || !w || !h) return;
    const size = 0.74 + 0.26 * Math.min(1, Math.max(0, (map.getZoom() - 10) / 2));
    paths.forEach((pts, k) => {
      const out = k === streams.length;
      const length = pts.at(-1)!.d;
      ctx.fillStyle = out ? '#fff1c9' : '#e4fcff';
      // Sample a tapered trail along the actual bends. The leading edge is
      // brightest, so direction stays legible without rotating arrowheads.
      const phase = (offset + (out ? 0 : remaining[k])) % spacing;
      let j = 1;
      for (let front = phase; front < length + tailLength; front += spacing) {
        for (let lag = tailLength; lag >= 0; lag -= 2) {
          const pos = front - lag;
          if (pos < 0 || pos >= length) continue;
          while (j < pts.length - 1 && pts[j].d <= pos) j++;
          const a = pts[j - 1],
            b = pts[j];
          if (b.d <= a.d) continue;
          const u = (pos - a.d) / (b.d - a.d),
            x = a.x + (b.x - a.x) * u,
            y = a.y + (b.y - a.y) * u;
          if (x < -3 || y < -3 || x > w + 3 || y > h + 3) continue;
          const strength = 1 - lag / tailLength;
          const fadeIn = heads.has(k) ? 1 : Math.min(1, pos / 10);
          const fadeOut = next[k] === undefined ? Math.min(1, (length - pos) / 10) : 1;
          ctx.globalAlpha = strength * fadeIn * fadeOut * 0.76;
          ctx.beginPath();
          ctx.arc(x, y, size * (1 + strength * 1.05), 0, 2 * Math.PI);
          ctx.fill();
        }
      }
    });
    ctx.globalAlpha = 1;
  }
  function tick(t: number) {
    const elapsed = Math.max(0, Math.min(50, t - last));
    offset = (offset + (elapsed * speed) / 1000) % spacing;
    last = t;
    draw();
    frame = requestAnimationFrame(tick);
  }
  function refresh() {
    cancelAnimationFrame(frame);
    control.disabled = !visible.checked;
    control.textContent = playing ? 'Pause flow' : 'Animate flow';
    control.setAttribute('aria-pressed', String(playing));
    draw();
    if (playing && visible.checked && !document.hidden && map.getZoom() >= 9.4 && w && h) {
      last = performance.now();
      frame = requestAnimationFrame(tick);
    }
  }
  control.onclick = () => {
    playing = !playing;
    refresh();
  };
  visible.addEventListener('change', refresh);
  document.addEventListener('visibilitychange', refresh);
  // Camera events can precede the actual WebGL frame. Reproject only once
  // per rendered camera change, including when playback is paused.
  let dirty = true;
  function invalidate() {
    dirty = true;
  }
  map.on('move', invalidate);
  map.on('resize', invalidate);
  map.on('render', () => {
    if (!dirty) return;
    dirty = false;
    project();
  });
  map.on('remove', () => {
    cancelAnimationFrame(frame);
    document.removeEventListener('visibilitychange', refresh);
  });
  map.triggerRepaint();
}
