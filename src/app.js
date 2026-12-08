(() => {
  const root = document.documentElement;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  let paused = false;
  const moving = () => !paused && !reduce.matches && !document.hidden;

  /* ── the STOP key: freezes every animation on the page ── */
  const key = document.getElementById('stopkey');
  const keyLbl = document.getElementById('stoplbl');
  key.addEventListener('click', () => {
    paused = !paused;
    root.classList.toggle('paused', paused);
    key.setAttribute('aria-pressed', String(paused));
    keyLbl.textContent = paused ? 'Play' : 'Stop';
    kick();
  });

  /* ── scenes that are off screen stop animating ── */
  let mapOn = true;
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        e.target.classList.toggle('off', !e.isIntersecting);
        if (e.target.id === 'mapwin') { mapOn = e.isIntersecting; kick(); }
      }
    }, { rootMargin: '80px' });
    document.querySelectorAll('.anim').forEach((el) => io.observe(el));
  }

  /* ── job timers ── */
  const timers = [...document.querySelectorAll('[data-timer]')].map((el) => ({ el, s: Number(el.dataset.timer) || 0, h: el.dataset.fmt === 'h' }));
  const two = (n) => String(n).padStart(2, '0');
  const fmt = (s, h) => h ? `${two(Math.floor(s / 3600))}:${two(Math.floor(s / 60) % 60)}:${two(s % 60)}` : `${Math.floor(s / 60)}:${two(s % 60)}`;
  setInterval(() => {
    if (!moving()) return;
    for (const t of timers) { t.s += 1; t.el.textContent = fmt(t.s, t.h); }
  }, 1000);

  /* ── the example-job ticker in the hero ── */
  const jobs = [
    ['PC BODY', 'Make a 30-second explainer about how black holes form, with captions.'],
    ['PHONE BODY', 'Turn on Do Not Disturb until 7 am and lower the brightness.'],
    ['PC BODY', 'Cut the silences out of this podcast and write the show notes.'],
    ['PHONE BODY', 'Find the cheapest USB-C charger in the shopping app and show me the top three.'],
    ['PC BODY', 'Call me when the render is done.'],
    ['PHONE BODY', 'Reply to Amma for me and remind me at 17:00 to call her.'],
  ];
  const who = document.getElementById('tk-who');
  const task = document.getElementById('tk-task');
  let ji = 0;
  setInterval(() => {
    if (!moving()) return;
    ji = (ji + 1) % jobs.length;
    task.classList.add('out');
    setTimeout(() => {
      who.textContent = jobs[ji][0];
      task.textContent = jobs[ji][1];
      task.classList.remove('out');
      timers[0].s = 0;
    }, 260);
  }, 5200);

  /* ── the Map: Pepa in the middle, helpers flying to the sectors they work in ── */
  const cv = document.getElementById('map');
  const ctx = cv.getContext('2d');
  const SECT = ['PROJECTS', 'STUDIO', 'RESEARCH', 'SKILLS', 'MEMORY', 'FILES', 'WEB', 'SYSTEM'];
  const HELP = [
    { id: 'A', col: '#2dd4bf', route: [2, 6, 2, 4], off: 0.0, per: 5.2, rr: 0.58 },
    { id: 'B', col: '#60a5fa', route: [0, 4, 0, 5], off: 1.7, per: 6.4, rr: 0.68 },
    { id: 'C', col: '#f472b6', route: [1, 7, 1, 0], off: 3.1, per: 7.6, rr: 0.62 },
  ];
  const MONO = '"JetBrains Mono", ui-monospace, monospace';
  let w = 0, h = 0, dpr = 1, sim = 2.4, last = 0, raf = 0;
  const ang = (k) => (-90 + k * 45) * Math.PI / 180;

  function hex(x, y, r, rot = 0) {
    ctx.beginPath();
    for (let i = 0; i < 6; i++) {
      const a = rot + Math.PI / 3 * i - Math.PI / 2;
      ctx[i ? 'lineTo' : 'moveTo'](x + r * Math.cos(a), y + r * Math.sin(a));
    }
    ctx.closePath();
  }

  /* where a helper is at time t: it works in one sector, then flies through the core to the next */
  function place(hl, t, cx, cy, R) {
    const n = hl.route.length;
    const T = (t + hl.off) / hl.per;
    const i = Math.floor(T) % n;
    const f = T - Math.floor(T);
    const a = ang(hl.route[i]), b = ang(hl.route[(i + 1) % n]);
    const r = R * hl.rr, fly = 0.28;
    if (f < 1 - fly) {
      const wob = Math.sin(t * 2 + hl.off * 3) * 3;
      return { x: cx + (r + wob) * Math.cos(a), y: cy + (r + wob) * Math.sin(a), s: hl.route[i] };
    }
    let u = (f - (1 - fly)) / fly;
    u = u * u * (3 - 2 * u);
    const x0 = cx + r * Math.cos(a), y0 = cy + r * Math.sin(a);
    const x1 = cx + r * Math.cos(b), y1 = cy + r * Math.sin(b);
    const mx = cx + (x0 + x1 - 2 * cx) * 0.15, my = cy + (y0 + y1 - 2 * cy) * 0.15;
    const v = 1 - u;
    return { x: v * v * x0 + 2 * v * u * mx + u * u * x1, y: v * v * y0 + 2 * v * u * my + u * u * y1, s: -1 };
  }

  function draw() {
    if (!w || !h) return;
    const t = sim;
    const fs = w < 420 ? 9 : 10.5;
    const cx = w / 2, cy = h / 2 + 2;
    const R = Math.max(46, Math.min(w / 2 - (fs * 6.4), h / 2 - 30));
    const r0 = R * 0.26;
    const hs = Math.max(8, R * 0.075);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const pos = HELP.map((hl) => place(hl, t, cx, cy, R));
    const busy = new Set(pos.filter((p) => p.s >= 0).map((p) => p.s));

    for (let k = 0; k < 8; k++) {
      const a0 = ang(k) - Math.PI / 8, a1 = ang(k) + Math.PI / 8, on = busy.has(k);
      ctx.beginPath();
      ctx.arc(cx, cy, R, a0 + 0.03, a1 - 0.03);
      ctx.arc(cx, cy, r0 * 1.25, a1 - 0.1, a0 + 0.1, true);
      ctx.closePath();
      ctx.fillStyle = on ? 'rgba(111,214,238,.11)' : 'rgba(111,214,238,.035)';
      ctx.fill();
      ctx.strokeStyle = 'rgba(111,214,238,.24)';
      ctx.lineWidth = 1;
      ctx.stroke();
      if (on) {
        ctx.beginPath();
        ctx.arc(cx, cy, R + 4, a0 + 0.07, a1 - 0.07);
        ctx.strokeStyle = '#6fd6ee';
        ctx.lineWidth = 2.5;
        ctx.stroke();
      }
      const c = Math.cos(ang(k)), s = Math.sin(ang(k));
      ctx.font = `700 ${fs}px ${MONO}`;
      ctx.fillStyle = on ? '#e2f1f3' : '#93b8be';
      ctx.textAlign = c > 0.3 ? 'left' : c < -0.3 ? 'right' : 'center';
      ctx.textBaseline = s < -0.3 ? 'bottom' : s > 0.3 ? 'top' : 'middle';
      ctx.fillText(SECT[k], cx + (R + 11) * c, cy + (R + 11) * s);
    }

    ctx.setLineDash([3, 5]);
    ctx.beginPath();
    ctx.arc(cx, cy, R * 0.63, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(111,214,238,.2)';
    ctx.lineWidth = 1;
    ctx.stroke();
    ctx.setLineDash([]);

    pos.forEach((p, i) => {
      const hl = HELP[i];
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.lineTo(p.x, p.y);
      ctx.strokeStyle = hl.col + '77';
      ctx.lineWidth = 1;
      ctx.stroke();
      if (p.s >= 0) {
        const q = (t * 0.8 + i * 0.37) % 1;
        ctx.beginPath();
        ctx.arc(p.x, p.y, hs + q * hs * 1.8, 0, Math.PI * 2);
        ctx.strokeStyle = hl.col;
        ctx.globalAlpha = (1 - q) * 0.75;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }
      hex(p.x, p.y, hs);
      ctx.fillStyle = hl.col;
      ctx.fill();
      ctx.strokeStyle = '#0a1213';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = '#0a1213';
      ctx.font = `700 ${Math.round(hs)}px ${MONO}`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(hl.id, p.x, p.y + 0.5);
    });

    const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r0 * 1.6);
    g.addColorStop(0, 'rgba(255,122,26,.5)');
    g.addColorStop(1, 'rgba(255,122,26,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(cx, cy, r0 * 1.6, 0, Math.PI * 2);
    ctx.fill();
    const pulse = (t * 0.5) % 1;
    ctx.beginPath();
    ctx.arc(cx, cy, r0 * 0.6 + pulse * r0, 0, Math.PI * 2);
    ctx.strokeStyle = `rgba(255,178,30,${0.55 * (1 - pulse)})`;
    ctx.lineWidth = 1;
    ctx.stroke();
    hex(cx, cy, r0 * 0.66, t * 0.15);
    ctx.fillStyle = '#0f2328';
    ctx.fill();
    ctx.strokeStyle = '#6fd6ee';
    ctx.lineWidth = 1.5;
    ctx.stroke();
    hex(cx, cy, r0 * 0.36);
    ctx.fillStyle = '#ff7a1a';
    ctx.fill();
    ctx.fillStyle = '#ffb21e';
    ctx.font = `700 ${fs}px ${MONO}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText('PEPA', cx, cy + r0 * 0.74 + 2);
  }

  function frame(now) {
    raf = 0;
    sim += Math.min(0.05, (now - last) / 1000);
    last = now;
    draw();
    kick();
  }
  function kick() {
    if (!raf && moving() && mapOn) { last = performance.now(); raf = requestAnimationFrame(frame); }
  }
  function size() {
    const r = cv.getBoundingClientRect();
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    w = r.width; h = r.height;
    cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
    draw();
  }
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(cv); else window.addEventListener('resize', size);
  size();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  document.addEventListener('visibilitychange', kick);
  reduce.addEventListener('change', kick);
  kick();
})();
