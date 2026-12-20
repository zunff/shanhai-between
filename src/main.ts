import './style.css';
import * as THREE from 'three';
import { Input } from './core/input';
import { GameAudio } from './core/audio';
import { TruckWorld } from './truck/TruckWorld';
import { CanalWorld } from './ship/CanalWorld';
import type { GameHooks, GameWorld, HudState, ModeId, RunResult, ToastMessage } from './core/types';
import { clamp, formatMoney, formatTime } from './core/utils';

// ----------------------------------------------------------------------------- DOM helpers
const $id = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const wait = (ms = 30) => new Promise<void>((resolve) => setTimeout(resolve, ms));
const nextFrame = () => new Promise<void>((resolve) => requestAnimationFrame(() => resolve()));

// ----------------------------------------------------------------------------- persistence
interface SaveData { money: number; truckRuns: number; shipRuns: number; bestTruck: number; bestShip: number; muted: boolean; }
const SAVE_KEY = 'shanhai-driver-save-v1';
const defaultSave = (): SaveData => ({ money: 12860, truckRuns: 0, shipRuns: 0, bestTruck: 0, bestShip: 0, muted: false });
function loadSave(): SaveData {
  try {
    const raw = localStorage.getItem(SAVE_KEY);
    if (!raw) return defaultSave();
    const p = JSON.parse(raw);
    const d = defaultSave();
    return {
      money: Number.isFinite(p.money) ? Number(p.money) : d.money,
      truckRuns: Number.isFinite(p.truckRuns) ? Number(p.truckRuns) : 0,
      shipRuns: Number.isFinite(p.shipRuns) ? Number(p.shipRuns) : 0,
      bestTruck: Number.isFinite(p.bestTruck) ? Number(p.bestTruck) : 0,
      bestShip: Number.isFinite(p.bestShip) ? Number(p.bestShip) : 0,
      muted: Boolean(p.muted),
    };
  } catch { return defaultSave(); }
}
const save = loadSave();
function persist() {
  try { localStorage.setItem(SAVE_KEY, JSON.stringify(save)); } catch { /* private mode */ }
}

// ----------------------------------------------------------------------------- boot / globals
type AppState = 'loading' | 'hub' | 'playing' | 'paused' | 'result';
let state: AppState = 'loading';
let activeMode: ModeId = 'truck';
let hubActive: ModeId = 'truck';
let worlds: Record<ModeId, GameWorld> | null = null;
let activeWorld: GameWorld | null = null;
let pendingResult: RunResult | null = null;
let resultShown = false;
let lastHud: HudState | null = null;
let resultTimer = 0;
let lastPauseTime = 0;

const canvas = $id<HTMLCanvasElement>('scene');
const loadingEl = $id('loading');
const loadingStatus = $id('loading-status');
const hubEl = $id('hub');
const gameEl = $id('game');
const pauseOverlay = $id('pause');
const resultOverlay = $id('result');
const toastZone = $id('toast-zone');
const fatalEl = $id('fatal');
const input = new Input();
const audio = new GameAudio();
audio.setMuted(save.muted);

let renderer: THREE.WebGLRenderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', alpha: false, stencil: false });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
} catch (err) {
  showFatal('这台设备的浏览器无法创建 WebGL 画面。请用较新的 Edge / Chrome 打开，并确认硬件加速已开启。\n\n' + (err instanceof Error ? err.message : String(err)));
  throw err;
}

function showFatal(message: string) {
  if (!fatalEl) return;
  fatalEl.textContent = message;
  fatalEl.classList.remove('hidden');
}
function setLoading(text: string) { loadingStatus.textContent = text; }

// ----------------------------------------------------------------------------- HUD DOM refs
const hudEls = {
  chapter: $id('hud-chapter'), timer: $id('hud-timer'), mission: $id('hud-mission'), from: $id('hud-from'), to: $id('hud-to'),
  objective: $id('hud-objective'), progressFill: $id('hud-progress-fill'), progressLabel: $id('hud-progress-label'),
  stages: $id('hud-stages'), meters: $id('hud-meters'), hint: $id('hud-hint'), prompt: $id('interact-prompt'), promptText: $id('interact-text'),
  controls: $id('controls-card'), minimapTitle: $id('minimap-title'), flashDamage: $id('flash-damage'), flashGood: $id('flash-good'),
  viewBtn: $id('btn-view'),
};
const gaugeCanvas = $id<HTMLCanvasElement>('gauge');
const gaugeCtx = gaugeCanvas.getContext('2d')!;
const mapCanvas = $id<HTMLCanvasElement>('minimap');
const mapCtx = mapCanvas.getContext('2d')!;
let controlsMode = '';
let stagesSignature = '';
let metersSignature = '';
let lastMapShape = '';
let hudClassMode = '';

// ----------------------------------------------------------------------------- gauge drawing
const DISPLAY_FONT = '"Bahnschrift", "DIN Alternate", "Segoe UI", "Microsoft YaHei", sans-serif';
function roundRectPath(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y); ctx.arcTo(x + w, y, x + w, y + h, rr); ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr); ctx.arcTo(x, y, x + w, y, rr); ctx.closePath();
}

function drawGauge(s: HudState) {
  const ctx = gaugeCtx, W = gaugeCanvas.width, H = gaugeCanvas.height;
  ctx.clearRect(0, 0, W, H);
  const cx = 260, cy = 183, R = 122;
  const accent = s.mode === 'truck' ? '#f4b45f' : '#8ce5d4';
  const accent2 = s.mode === 'truck' ? '#ff8a54' : '#f2c57d';
  const start = (150 * Math.PI) / 180, sweep = (240 * Math.PI) / 180;
  const ratio = clamp(s.speed / s.maxSpeed, 0, 1);
  // dial body
  ctx.save();
  const body = ctx.createLinearGradient(0, cy - R - 20, 0, cy + R + 24);
  body.addColorStop(0, 'rgba(16, 25, 34, 0.80)');
  body.addColorStop(1, 'rgba(7, 12, 18, 0.72)');
  ctx.beginPath(); ctx.arc(cx, cy, R + 17, 0, Math.PI * 2); ctx.fillStyle = body; ctx.fill();
  ctx.lineWidth = 1.5; ctx.strokeStyle = 'rgba(255,255,255,0.16)'; ctx.stroke();
  ctx.beginPath(); ctx.arc(cx, cy, R + 12.5, Math.PI * 1.08, Math.PI * 1.55); ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 1; ctx.stroke();
  // rpm inner arc
  ctx.lineCap = 'round';
  ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 3.5;
  ctx.beginPath(); ctx.arc(cx, cy, R - 19, start, start + sweep); ctx.stroke();
  if (s.rpm > 0.02) {
    ctx.strokeStyle = accent; ctx.globalAlpha = 0.55;
    ctx.beginPath(); ctx.arc(cx, cy, R - 19, start, start + sweep * clamp(s.rpm, 0, 1)); ctx.stroke();
    ctx.globalAlpha = 1;
  }
  // tick marks
  const tickCount = 24;
  for (let i = 0; i <= tickCount; i++) {
    const t = i / tickCount; const a = start + sweep * t; const major = i % 6 === 0;
    const r0 = R - 32, r1 = R - (major ? 45 : 38);
    ctx.strokeStyle = major ? 'rgba(255,255,255,0.62)' : 'rgba(255,255,255,0.26)';
    ctx.lineWidth = major ? 2.2 : 1.2;
    ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); ctx.stroke();
  }
  // progress arc track
  ctx.lineCap = 'round';
  ctx.strokeStyle = 'rgba(255,255,255,0.13)'; ctx.lineWidth = 11;
  ctx.beginPath(); ctx.arc(cx, cy, R, start, start + sweep); ctx.stroke();
  if (ratio > 0.004) {
    const g = ctx.createLinearGradient(cx - R, cy + R * 0.6, cx + R, cy - R * 0.6);
    g.addColorStop(0, accent); g.addColorStop(1, accent2);
    ctx.strokeStyle = g; ctx.lineWidth = 11;
    ctx.beginPath(); ctx.arc(cx, cy, R, start, start + sweep * ratio); ctx.stroke();
    // soft glow beneath active head
    const ha = start + sweep * ratio;
    const hx = cx + Math.cos(ha) * R, hy = cy + Math.sin(ha) * R;
    const gg = ctx.createRadialGradient(hx, hy, 0, hx, hy, 24);
    gg.addColorStop(0, s.mode === 'truck' ? 'rgba(255,190,110,0.42)' : 'rgba(140,229,212,0.42)');
    gg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(hx, hy, 24, 0, Math.PI * 2); ctx.fill();
  }
  // scale labels outside the dial
  const divisions = 4;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  for (let i = 0; i <= divisions; i++) {
    const t = i / divisions; const a = start + sweep * t;
    const lr = R + 31;
    const lx = cx + Math.cos(a) * lr, ly = cy + Math.sin(a) * lr;
    ctx.font = `600 17px ${DISPLAY_FONT}`;
    ctx.fillStyle = 'rgba(4, 9, 13, 0.72)';
    ctx.fillText(String(Math.round((s.maxSpeed * i) / divisions)), lx + 1.5, ly + 1.5);
    ctx.fillStyle = 'rgba(246, 240, 228, 0.84)';
    ctx.fillText(String(Math.round((s.maxSpeed * i) / divisions)), lx, ly);
  }
  // speed digits
  ctx.font = `600 11px ${DISPLAY_FONT}`;
  ctx.fillStyle = s.mode === 'truck' ? 'rgba(244,180,95,0.82)' : 'rgba(140,229,212,0.82)';
  ctx.fillText(s.mode === 'truck' ? 'HIGHWAY HAUL' : 'CANAL CRUISE', cx, 116);
  ctx.font = `700 84px ${DISPLAY_FONT}`;
  ctx.fillStyle = 'rgba(0,0,0,0.36)';
  ctx.fillText(String(s.speed).padStart(2, '0'), cx + 2, cy + 21);
  const digitGrad = ctx.createLinearGradient(0, cy - 38, 0, cy + 42);
  digitGrad.addColorStop(0, '#ffffff'); digitGrad.addColorStop(1, '#e8ddca');
  ctx.fillStyle = digitGrad;
  ctx.fillText(String(s.speed).padStart(2, '0'), cx, cy + 18);
  ctx.font = `600 14px ${DISPLAY_FONT}`;
  ctx.fillStyle = 'rgba(240, 232, 216, 0.66)';
  ctx.fillText(s.unit, cx, cy + 55);
  // gear / cruise pill
  const pillW = 92, pillH = 28, pillX = cx - pillW / 2, pillY = 270;
  ctx.fillStyle = 'rgba(255,255,255,0.075)'; roundRectPath(ctx, pillX, pillY, pillW, pillH, 14); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 1; ctx.stroke();
  ctx.font = `700 14px ${DISPLAY_FONT}`; ctx.fillStyle = accent; ctx.textBaseline = 'middle';
  ctx.fillText(`${s.gear}`, cx, pillY + pillH / 2 + 1);
  ctx.restore();
}

// ----------------------------------------------------------------------------- minimap drawing
function drawMinimap(s: HudState) {
  const ctx = mapCtx, W = mapCanvas.width, H = mapCanvas.height;
  ctx.clearRect(0, 0, W, H);
  const accent = s.mode === 'truck' ? '#f4b45f' : '#8ce5d4';
  const pad = 26;
  const px = (u: number) => pad + u * (W - pad * 2);
  const py = (v: number) => pad + v * (H - pad * 2);
  ctx.save();
  // faint radar rings
  ctx.strokeStyle = 'rgba(255,255,255,0.055)'; ctx.lineWidth = 1;
  for (const r of [0.19, 0.31, 0.43]) { ctx.beginPath(); ctx.arc(W / 2, H / 2, W * r, 0, Math.PI * 2); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(W / 2, 12); ctx.lineTo(W / 2, H - 12); ctx.moveTo(12, H / 2); ctx.lineTo(W - 12, H / 2); ctx.stroke();
  const pts = s.map.outline;
  if (pts.length > 1) {
    // outline glow
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(4, 9, 14, 0.7)'; ctx.lineWidth = 10; ctx.beginPath();
    pts.forEach((p, i) => { const x = px(p[0]), y = py(p[1]); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.lineWidth = 3.2; ctx.beginPath();
    pts.forEach((p, i) => { const x = px(p[0]), y = py(p[1]); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }); ctx.stroke();
    // travelled portion
    const doneCount = Math.max(2, Math.floor(pts.length * clamp(s.progress, 0, 1)));
    ctx.strokeStyle = accent; ctx.lineWidth = 4.2; ctx.shadowColor = accent; ctx.shadowBlur = 12; ctx.beginPath();
    for (let i = 0; i < doneCount; i++) { const p = pts[i]; const x = px(p[0]), y = py(p[1]); if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y); }
    ctx.stroke(); ctx.shadowBlur = 0;
  }
  // markers
  let bridgeNo = 0;
  for (const m of s.map.marks) {
    if (m.kind === 'start') continue;
    const x = px(m.x), y = py(m.y);
    if (m.kind === 'bridge') {
      bridgeNo++;
      ctx.beginPath(); ctx.arc(x, y, 12, 0, Math.PI * 2);
      ctx.fillStyle = m.done ? accent : 'rgba(10,17,24,0.92)'; ctx.fill();
      ctx.lineWidth = 2.4; ctx.strokeStyle = m.done ? 'rgba(8,13,18,0.8)' : 'rgba(255,255,255,0.72)'; ctx.stroke();
      ctx.fillStyle = m.done ? '#0b1218' : '#f2ecdf'; ctx.font = `700 15px ${DISPLAY_FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(m.done ? '✓' : String(bridgeNo), x, y + 1);
    } else if (m.kind === 'dock' || m.kind === 'goal') {
      ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4);
      const sz = 11; ctx.fillStyle = m.done ? accent : '#f6efe2'; ctx.strokeStyle = 'rgba(8,13,18,0.8)'; ctx.lineWidth = 2.6;
      ctx.fillRect(-sz / 2 - 1, -sz / 2 - 1, sz + 2, sz + 2); ctx.strokeRect(-sz / 2 - 1, -sz / 2 - 1, sz + 2, sz + 2);
      ctx.restore();
      if (m.done) { ctx.beginPath(); ctx.arc(x, y, 18 + Math.sin(performance.now() / 350) * 2, 0, Math.PI * 2); ctx.strokeStyle = accent; ctx.lineWidth = 1.6; ctx.globalAlpha = 0.6; ctx.stroke(); ctx.globalAlpha = 1; }
    }
  }
  // player arrow
  const x = px(s.map.player[0]), y = py(s.map.player[1]);
  ctx.beginPath(); ctx.arc(x, y, 16, 0, Math.PI * 2); ctx.fillStyle = accent; ctx.globalAlpha = 0.16; ctx.fill(); ctx.globalAlpha = 1;
  ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI - s.map.heading);
  ctx.beginPath(); ctx.moveTo(0, -12); ctx.lineTo(8.5, 9); ctx.lineTo(0, 4.5); ctx.lineTo(-8.5, 9); ctx.closePath();
  ctx.fillStyle = '#ffffff'; ctx.fill(); ctx.strokeStyle = 'rgba(7,12,17,0.85)'; ctx.lineWidth = 2; ctx.stroke();
  ctx.restore();
  ctx.restore();
}

// ----------------------------------------------------------------------------- HUD update
function setHud(s: HudState) {
  lastHud = s;
  if (hudClassMode !== s.mode) {
    hudClassMode = s.mode;
    if (state === 'playing' || state === 'paused' || state === 'result') document.body.dataset.mode = s.mode;
    controlsMode = '';
  }
  hudEls.chapter.textContent = s.chapter;
  hudEls.timer.textContent = formatTime(s.elapsed);
  hudEls.mission.textContent = s.missionTitle;
  hudEls.from.textContent = s.routeFrom; hudEls.to.textContent = s.routeTo;
  hudEls.objective.textContent = s.objective;
  hudEls.progressLabel.textContent = s.progressLabel;
  hudEls.progressFill.style.width = `${clamp(s.progress, 0, 1) * 100}%`;
  hudEls.hint.textContent = s.hint;
  hudEls.prompt.classList.toggle('hidden', !s.canInteract);
  hudEls.promptText.textContent = s.mode === 'truck' ? '靠台卸货' : '系缆靠泊';
  hudEls.minimapTitle.textContent = s.mode === 'truck' ? '山海干线' : '运河水道';
  hudEls.viewBtn.textContent = s.firstPerson ? '第一人称' : '第三人称';
  hudEls.viewBtn.title = `当前：${s.cameraName ?? (s.firstPerson ? '第一人称' : '第三人称')} · 点击或按 C 切换`;
  // meters
  const mSig = s.mode + '|' + s.meters.map((m) => m.label + m.color).join('|');
  if (mSig !== metersSignature) {
    metersSignature = mSig;
    hudEls.meters.innerHTML = s.meters.map((m) => `<div class="meter"><label>${m.label}</label><div class="bar"><i style="background:${m.color};box-shadow:0 0 8px ${m.color}"></i></div><em>${m.text}</em></div>`).join('');
  }
  Array.from(hudEls.meters.querySelectorAll<HTMLElement>('.meter')).forEach((el, i) => {
    const m = s.meters[i]; if (!m) return;
    const fill = el.querySelector<HTMLElement>('.bar i'); const em = el.querySelector<HTMLElement>('em');
    if (fill) fill.style.width = `${clamp(m.value, 0, 1) * 100}%`;
    if (em) em.textContent = m.text;
  });
  // stages (canal)
  if (s.stages && s.mode === 'ship') {
    hudEls.stages.classList.remove('hidden');
    const sig = s.stages.map((x) => `${x.label}:${x.done ? 1 : 0}:${x.current ? 1 : 0}`).join('|');
    if (sig !== stagesSignature) {
      stagesSignature = sig;
      hudEls.stages.innerHTML = s.stages.map((st) => `<div class="stage ${st.done ? 'done' : ''} ${st.current ? 'current' : ''}"><span class="dot">${st.done ? '✓' : ''}</span><span>${st.label}</span></div>`).join('');
    }
  } else {
    hudEls.stages.classList.add('hidden');
  }
  // controls card
  if (controlsMode !== s.mode) {
    controlsMode = s.mode;
    if (s.mode === 'truck') {
      hudEls.controls.innerHTML = `
        <div class="control-row"><kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd><span>油门 · 转向 · 刹车</span></div>
        <div class="control-row"><kbd>Space</kbd><span>手刹</span><kbd>E</kbd><span>靠台卸货</span></div>
        <div class="control-row"><kbd>H</kbd><span>鸣笛</span><kbd>C</kbd><span>切换视角</span><kbd>Esc</kbd><span>暂停</span></div>`;
    } else {
      hudEls.controls.innerHTML = `
        <div class="control-row"><kbd>W</kbd><kbd>S</kbd><span>进车 · 倒车</span><kbd>A</kbd><kbd>D</kbd><span>转舵</span></div>
        <div class="control-row"><kbd>F</kbd><span>定速巡航</span><kbd>E</kbd><span>系缆靠泊</span><kbd>H</kbd><span>鸣笛</span></div>
        <div class="control-row"><kbd>C</kbd><span>切换视角</span><kbd>Esc</kbd><span>暂停</span></div>`;
    }
  }
  drawGauge(s);
  drawMinimap(s);
}

// ----------------------------------------------------------------------------- toasts / flashes
function addToast(t: ToastMessage) {
  if (resultShown) return;
  const el = document.createElement('div');
  el.className = `toast ${t.kind ?? 'info'}`;
  const body = document.createElement('div'); body.className = 't-body';
  const strong = document.createElement('strong'); strong.textContent = t.text; body.appendChild(strong);
  if (t.sub) { const sp = document.createElement('span'); sp.textContent = t.sub; body.appendChild(sp); }
  el.appendChild(body);
  toastZone.appendChild(el);
  while (toastZone.children.length > 3) toastZone.removeChild(toastZone.firstElementChild!);
  window.setTimeout(() => {
    el.classList.add('out');
    window.setTimeout(() => el.remove(), 360);
  }, t.duration ?? 3000);
}
function clearToasts() { toastZone.innerHTML = ''; }
function triggerFlash(kind: 'damage' | 'good') {
  const el = kind === 'damage' ? hudEls.flashDamage : hudEls.flashGood;
  el.classList.remove('show');
  // restart CSS animation
  void el.offsetWidth;
  el.classList.add('show');
}

// ----------------------------------------------------------------------------- sound UI / wallet
function syncSoundUI() {
  for (const id of ['sound-hub', 'btn-sound']) {
    const b = document.getElementById(id);
    if (!b) continue;
    b.classList.toggle('muted', save.muted);
    b.textContent = save.muted ? '♪' : '♪';
    b.setAttribute('aria-label', save.muted ? '开启声音' : '关闭声音');
    b.setAttribute('title', save.muted ? '声音已关闭' : '声音开启');
  }
}
function toggleSound() {
  save.muted = !save.muted; audio.setMuted(save.muted); persist(); syncSoundUI();
  if (!save.muted) { void audio.unlock(); syncAudioMode(); audio.click(); }
}
function syncAudioMode() {
  if (state === 'hub') audio.setMode('hub');
  else if (state === 'playing') audio.setMode(activeMode);
  else if (state === 'paused' || state === 'result') audio.setMode('hub');
}
function updateHubMoney() { $id('hub-money').textContent = formatMoney(save.money); }

// ----------------------------------------------------------------------------- hooks
function handleFinish(result: RunResult) {
  if (state !== 'playing') return;
  state = 'result';
  pendingResult = result;
  resultShown = false;
  input.clear();
  clearToasts();
  audio.setMode('hub');
  if (result.success) {
    save.money += result.payout;
    if (result.mode === 'truck') { save.truckRuns++; const e = lastHud?.elapsed ?? 0; if (e > 0 && (!save.bestTruck || e < save.bestTruck)) save.bestTruck = e; }
    else { save.shipRuns++; const e = lastHud?.elapsed ?? 0; if (e > 0 && (!save.bestShip || e < save.bestShip)) save.bestShip = e; }
    persist(); updateHubMoney();
  }
  window.clearTimeout(resultTimer);
  resultTimer = window.setTimeout(() => {
    if (state === 'result' && pendingResult === result) showResult(result);
  }, 420);
}

const hooks: GameHooks = {
  onHud: (s) => setHud(s),
  onToast: (t) => { if (state === 'playing') addToast(t); },
  onFinish: (r) => handleFinish(r),
  onFlash: (k) => triggerFlash(k),
  onCue: (k) => audio.setSfx(k),
};

function showResult(result: RunResult) {
  resultShown = true;
  const modal = $id('result-modal');
  modal.classList.toggle('fail', !result.success);
  modal.dataset.tone = result.tone ?? 'gold';
  $id('res-chapter').textContent = result.mode === 'truck' ? '公路篇 · 冷链专线 SH-0427' : '运河篇 · 枫桥号午后航班';
  $id('res-title').textContent = result.title;
  $id('res-subtitle').textContent = result.subtitle;
  $id('res-grade').textContent = result.grade;
  $id('res-stats').innerHTML = result.stats.map((s) => `<div class="stat"><span>${s.label}</span><strong>${s.value}</strong></div>`).join('');
  $id('res-payout').textContent = result.success ? `+ ${formatMoney(result.payout)}` : formatMoney(0);
  $id('res-payout-label').textContent = result.success ? '本程运费' : '本程运费';
  $id('res-payout-note').textContent = result.success ? '已存入营运账户' : '这趟不计运费，歇一歇再出发';
  const again = $id<HTMLButtonElement>('btn-again');
  again.innerHTML = result.success ? '再跑一趟 <span>Enter</span>' : '重新出发 <span>Enter</span>';
  resultOverlay.classList.remove('hidden');
  again.focus({ preventScroll: true });
}

// ----------------------------------------------------------------------------- navigation
function updateHubCards() {
  document.querySelectorAll<HTMLElement>('.mode-card').forEach((c) => c.classList.toggle('active', c.dataset.mode === hubActive));
}
function setHubBackground(mode: ModeId) {
  if (state !== 'hub') return;
  hubActive = mode;
  document.body.dataset.mode = mode;
  updateHubCards();
}

function startMode(mode: ModeId, fromUser = true) {
  if (!worlds) return;
  if (fromUser) { void audio.unlock(); audio.click(); }
  window.clearTimeout(resultTimer);
  activeMode = mode; hubActive = mode;
  document.body.dataset.mode = mode;
  activeWorld = worlds[mode];
  const other = worlds[mode === 'truck' ? 'ship' : 'truck'];
  if (other.hubMode) { other.stop(); other.hubMode = true; }
  activeWorld.hubMode = false;
  state = 'playing';
  resultShown = false; pendingResult = null;
  resultOverlay.classList.add('hidden'); pauseOverlay.classList.add('hidden');
  hubEl.classList.add('hidden'); gameEl.classList.remove('hidden');
  lastHud = null; hudClassMode = ''; stagesSignature = ''; metersSignature = '';
  clearToasts(); input.clear();
  lastPauseTime = 0;
  activeWorld.start();
  void audio.unlock();
  audio.setMode(mode);
  (document.activeElement as HTMLElement | null)?.blur?.();
  lastFrame = performance.now();
}

function restartActive() {
  if (!activeWorld) return;
  window.clearTimeout(resultTimer);
  resultOverlay.classList.add('hidden'); pauseOverlay.classList.add('hidden');
  resultShown = false; pendingResult = null; state = 'playing';
  lastHud = null; hudClassMode = ''; stagesSignature = ''; metersSignature = '';
  clearToasts(); input.clear();
  document.body.dataset.mode = activeMode;
  activeWorld.hubMode = false;
  activeWorld.reset();
  audio.setMode(activeMode);
  (document.activeElement as HTMLElement | null)?.blur?.();
  lastFrame = performance.now();
  void audio.unlock();
}

function pauseGame() {
  if (state !== 'playing') return;
  state = 'paused'; lastPauseTime = performance.now();
  input.clear(); clearToasts();
  audio.setMode('hub');
  const tips = $id('pause-tips');
  tips.innerHTML = activeMode === 'truck'
    ? 'W 油门 · S 刹车/倒车 · A D 转向 · Space 手刹 · C 循环 第三人称追尾 / 第三人称近景 / 第一人称驾驶室 · H 鸣笛'
    : 'W 进车 · S 倒车/减速 · A D 转舵 · F 开启/取消定速巡航 · C 循环 第三人称追尾 / 第三人称全景 / 第一人称驾驶舱 · H 鸣笛';
  pauseOverlay.classList.remove('hidden');
  $id<HTMLButtonElement>('btn-resume').focus({ preventScroll: true });
}

function resumeGame() {
  if (state !== 'paused') return;
  state = 'playing'; pauseOverlay.classList.add('hidden'); input.clear();
  audio.setMode(activeMode);
  lastFrame = performance.now();
  (document.activeElement as HTMLElement | null)?.blur?.();
  void audio.click();
}

function returnHub() {
  if (!worlds) return;
  window.clearTimeout(resultTimer);
  const last = activeWorld;
  if (last) { last.stop(); last.hubMode = true; activeWorld = null; }
  state = 'hub';
  resultShown = false; pendingResult = null;
  pauseOverlay.classList.add('hidden'); resultOverlay.classList.add('hidden'); gameEl.classList.add('hidden'); hubEl.classList.remove('hidden');
  hubActive = activeMode;
  document.body.dataset.mode = hubActive;
  updateHubCards(); updateHubMoney(); clearToasts(); input.clear();
  audio.setMode('hub');
  (document.activeElement as HTMLElement | null)?.blur?.();
  lastFrame = performance.now();
  void audio.unlock();
}

// ----------------------------------------------------------------------------- bind UI
document.querySelectorAll<HTMLButtonElement>('.mode-card').forEach((card) => {
  const mode = card.dataset.mode as ModeId;
  card.addEventListener('mouseenter', () => setHubBackground(mode));
  card.addEventListener('focus', () => setHubBackground(mode));
  card.addEventListener('click', () => startMode(mode));
});
$id('btn-pause').addEventListener('click', pauseGame);
$id('btn-resume').addEventListener('click', resumeGame);
$id('btn-restart').addEventListener('click', restartActive);
$id('btn-quit').addEventListener('click', returnHub);
$id('btn-again').addEventListener('click', restartActive);
$id('btn-hub').addEventListener('click', returnHub);
$id('sound-hub').addEventListener('click', () => { toggleSound(); $id('sound-hub').blur(); });
$id('btn-sound').addEventListener('click', () => { toggleSound(); $id('btn-sound').blur(); });
$id('btn-view').addEventListener('click', () => {
  if (state === 'playing' && activeWorld) { activeWorld.handleKey('KeyC'); void audio.unlock(); }
  (document.activeElement as HTMLElement | null)?.blur?.();
});

const unlockOnce = () => {
  void audio.unlock().then(() => { audio.setMuted(save.muted); syncAudioMode(); });
};
window.addEventListener('pointerdown', unlockOnce, { passive: true });

const GAME_KEYS = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'KeyE', 'KeyH', 'KeyC', 'KeyF', 'Enter', 'ShiftLeft', 'ShiftRight']);
const BLOCK_DEFAULT = new Set(['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space']);
window.addEventListener('keydown', (e) => {
  if (e.repeat) return;
  const target = e.target as HTMLElement | null;
  const onButton = target?.tagName === 'BUTTON';
  if (state === 'playing' && activeWorld) {
    if (e.code === 'Escape' || e.code === 'KeyP') { e.preventDefault(); pauseGame(); return; }
    if (GAME_KEYS.has(e.code)) {
      if (BLOCK_DEFAULT.has(e.code)) e.preventDefault();
      activeWorld.handleKey(e.code);
    }
  } else if (state === 'paused') {
    if (e.code === 'Escape' || e.code === 'KeyP') { e.preventDefault(); resumeGame(); }
  } else if (state === 'result') {
    if (!resultShown) return;
    if (e.code === 'Escape') { e.preventDefault(); returnHub(); }
    else if ((e.code === 'Enter' || e.code === 'KeyR') && !onButton) { e.preventDefault(); restartActive(); }
  } else if (state === 'hub') {
    if (e.code === 'Digit1') startMode('truck');
    else if (e.code === 'Digit2') startMode('ship');
  }
});
window.addEventListener('resize', () => {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h);
  if (worlds) for (const world of Object.values(worlds)) { world.camera.aspect = w / h; world.camera.updateProjectionMatrix(); }
});
document.addEventListener('visibilitychange', () => { if (document.hidden && state === 'playing') pauseGame(); });

// ----------------------------------------------------------------------------- main loop
let lastFrame = performance.now();
let clockElapsed = 0;
let booted = false;

function loop(now: number) {
  requestAnimationFrame(loop);
  const dtRaw = (now - lastFrame) / 1000;
  lastFrame = now;
  const dt = clamp(dtRaw, 0, 0.06);
  clockElapsed += dt;
  const time = now / 1000;
  if (!booted || !worlds) return;
  try {
    if (state === 'hub' || state === 'loading') {
      const w = worlds[hubActive];
      w.hubMode = true;
      w.update(dt, clockElapsed, time);
      renderer.render(w.scene, w.camera);
    } else if (state === 'playing' || state === 'result') {
      const w = activeWorld;
      if (!w) return;
      // keep simulation time flowing at a relaxed pace even on slower machines
      w.update(dt, clockElapsed, time);
      renderer.render(w.scene, w.camera);
    }
    // paused: leave the last rendered frame on screen, blurred by the modal backdrop
  } catch (err) {
    console.error(err);
    if (state === 'hub' || state === 'playing') showFatal('渲染遇到了意外错误：\n' + (err instanceof Error ? err.message : String(err)));
  }
}

async function boot() {
  try {
    setLoading('正在整备山海干线的重卡与挂车…');
    await nextFrame(); await wait(40);
    const truck = new TruckWorld(renderer, hooks, input, audio);
    worlds = { truck, ship: null as unknown as GameWorld };
    setLoading('正在引水入运河，点亮两岸灯火…');
    await nextFrame(); await wait(40);
    const ship = new CanalWorld(renderer, hooks, input, audio);
    worlds = { truck, ship };
    window.addEventListener('resize', () => {
      for (const w of [truck, ship]) { w.camera.aspect = window.innerWidth / window.innerHeight; w.camera.updateProjectionMatrix(); }
    });
    hubActive = 'truck'; activeMode = 'truck';
    document.body.dataset.mode = 'truck';
    updateHubMoney(); syncSoundUI(); updateHubCards();
    state = 'hub';
    // warm up both hub scenes before lifting the curtain
    setLoading('正在点亮暮色、灯影与水面…');
    await nextFrame();
    const now = performance.now() / 1000;
    truck.hubMode = true; ship.hubMode = true;
    renderer.compile(truck.scene, truck.camera);
    truck.update(0.016, 0, now);
    renderer.render(truck.scene, truck.camera);
    ship.update(0.016, 0, now);
    renderer.render(ship.scene, ship.camera);
    truck.update(0.016, 0, now);
    renderer.render(truck.scene, truck.camera);
    booted = true;
    lastFrame = performance.now();
    loadingEl.classList.add('done');
    window.setTimeout(() => loadingEl.remove(), 900);
    (window as any).__shanhai = {
      getState: () => state, getMode: () => activeMode, getHubMode: () => hubActive, getWorlds: () => worlds, getHud: () => lastHud,
      startMode, restartActive, pauseGame, resumeGame, returnHub, audio,
    };
  } catch (err) {
    console.error(err);
    setLoading('启动失败');
    showFatal('场景构建时出现错误：\n' + (err instanceof Error ? `${err.message}\n${err.stack ?? ''}` : String(err)));
  }
}

requestAnimationFrame(loop);
void boot();

window.addEventListener('beforeunload', () => { try { audio.dispose(); } catch { /* noop */ } });
