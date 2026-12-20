/**
 * GameAudio — fully synthesized Web Audio soundscape for the driver game.
 * No external assets or network. Every public method is a safe no-op before
 * unlock(), after dispose(), or when Web Audio is unavailable; nothing throws.
 *
 * Signal flow: voices -> mode bus -> master GainNode -> DynamicsCompressor -> destination.
 */

export type AudioMode = 'hub' | 'truck' | 'ship' | null;

type NoiseColor = 'pink' | 'white' | 'brown';
type Note = [freq: number, at: number, dur: number, level?: number, wave?: OscillatorType];
type HornTone = [type: OscillatorType, freq: number, level: number];

const MASTER_LEVEL = 0.5;
const MODE_FADE = 0.55;

const clamp = (v: number, lo: number, hi: number): number => (Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : lo);
const clamp01 = (v: number): number => clamp(v, 0, 1);
const nowMs = (): number => (typeof performance !== 'undefined' && typeof performance.now === 'function' ? performance.now() : Date.now());

function audioContextCtor(): typeof AudioContext | undefined {
  if (typeof window === 'undefined') return undefined;
  const w = window as unknown as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext };
  return w.AudioContext ?? w.webkitAudioContext;
}

function closeCtx(ctx: AudioContext): void {
  try {
    const p = ctx.close();
    if (p && typeof p.catch === 'function') p.catch(() => { /* ignore */ });
  } catch { /* ignore */ }
}

/** Hold the parameter at its current value at `now` so new automation starts without a jump. */
function holdParam(p: AudioParam, now: number): void {
  try {
    if (typeof p.cancelAndHoldAtTime === 'function') { p.cancelAndHoldAtTime(now); return; }
  } catch { /* fall through */ }
  try { p.cancelScheduledValues(now); p.setValueAtTime(p.value, now); } catch { /* ignore */ }
}

function fadeParam(p: AudioParam, target: number, now: number, seconds: number): void {
  holdParam(p, now);
  p.linearRampToValueAtTime(target, now + Math.max(0.01, seconds));
}

/** Per-frame parameter glide via setTargetAtTime (no zipper noise). */
function glide(p: AudioParam, value: number, now: number, tau: number): void {
  holdParam(p, now);
  p.setTargetAtTime(value, now, Math.max(0.01, tau));
}

/** Seamless looping noise buffer: the tail is cross-faded into the head. */
function buildNoise(ctx: AudioContext, seconds: number, color: NoiseColor): AudioBuffer {
  const sr = ctx.sampleRate;
  const total = Math.max(64, Math.floor(seconds * sr));
  const fade = Math.min(Math.floor(sr * 0.2), Math.floor(total / 3));
  const len = total - fade;
  const buffer = ctx.createBuffer(color === 'brown' ? 1 : 2, len, sr);
  for (let ch = 0; ch < buffer.numberOfChannels; ch++) {
    const raw = new Float32Array(total);
    let b0 = 0, b1 = 0, b2 = 0, brown = 0;
    for (let i = 0; i < total; i++) {
      const w = Math.random() * 2 - 1;
      if (color === 'pink') {
        b0 = 0.99765 * b0 + w * 0.099046; b1 = 0.963 * b1 + w * 0.2965164; b2 = 0.57 * b2 + w * 1.0526913;
        raw[i] = (b0 + b1 + b2 + w * 0.1848) * 0.25;
      } else if (color === 'brown') {
        brown = (brown + 0.02 * w) / 1.02; raw[i] = brown * 3.2;
      } else raw[i] = w * 0.7;
    }
    const out = buffer.getChannelData(ch);
    for (let i = 0; i < len; i++) {
      if (i < fade) {
        const t = (i / fade) * Math.PI * 0.5;
        out[i] = raw[i] * Math.sin(t) + raw[len + i] * Math.cos(t);
      } else out[i] = raw[i];
    }
  }
  return buffer;
}

interface OneShot { sources: AudioScheduledSourceNode[]; cleanup: () => void; }

interface Blast { tones: HornTone[]; cutoff: number; peak: number; attack: number; hold: number; release: number; bend: number; bendTime: number; }

const HORNS: Record<'truck' | 'ship', Blast> = {
  truck: { tones: [['sawtooth', 330, 0.22], ['sawtooth', 415, 0.18], ['triangle', 82.5, 0.24]], cutoff: 1500, peak: 0.55, attack: 0.03, hold: 0.55, release: 0.35, bend: 0.93, bendTime: 0.085 },
  ship: { tones: [['sawtooth', 73.42, 0.3], ['sawtooth', 110, 0.2], ['triangle', 36.71, 0.35]], cutoff: 480, peak: 0.6, attack: 0.09, hold: 1.05, release: 0.6, bend: 1.035, bendTime: 0.3 },
};

interface Rig {
  ctx: AudioContext; master: GainNode; fx: GainNode; hubBus: GainNode; truckBus: GainNode; shipBus: GainNode;
  tr: {
    saw: OscillatorNode; sub: OscillatorNode; harm: OscillatorNode; filter: BiquadFilterNode; gain: GainNode; lfo: OscillatorNode;
    windFilter: BiquadFilterNode; windGain: GainNode; rumbleGain: GainNode; rattleGain: GainNode; rattleLfo: OscillatorNode;
  };
  sh: {
    saw: OscillatorNode; sub: OscillatorNode; harm: OscillatorNode; filter: BiquadFilterNode; gain: GainNode; lfo: OscillatorNode;
    waterGain: GainNode; scrapeGain: GainNode;
  };
  sources: AudioScheduledSourceNode[]; nodes: AudioNode[]; oneShots: Set<OneShot>;
}

/** Short-lived voice builder: tracks its nodes so a one-shot can clean up after itself. */
class Shot {
  readonly nodes: AudioNode[] = [];
  readonly sources: AudioScheduledSourceNode[] = [];
  readonly t0: number;
  constructor(private readonly ctx: AudioContext) { this.t0 = ctx.currentTime + 0.012; }
  private keep<T extends AudioNode>(n: T): T { this.nodes.push(n); return n; }
  gain(value: number): GainNode { const g = this.ctx.createGain(); g.gain.value = value; return this.keep(g); }
  filter(type: BiquadFilterType, frequency: number, q: number): BiquadFilterNode {
    const f = this.ctx.createBiquadFilter(); f.type = type; f.frequency.value = frequency; f.Q.value = q; return this.keep(f);
  }
  osc(type: OscillatorType, frequency: number): OscillatorNode {
    const o = this.ctx.createOscillator(); o.type = type; o.frequency.value = frequency; this.sources.push(o); return this.keep(o);
  }
}

export class GameAudio {
  private disposed = false;
  private mutedState = false;
  private mode: AudioMode = null;
  private rig: Rig | null = null;
  private unlockPromise: Promise<void> | null = null;
  // Control state is smoothed in JS even before the context exists.
  private truck = { rpm: 0, throttle: 0, speed: 0, offRoad: 0 };
  private ship = { rpm: 0, throttle: 0, speed: 0, scrape: 0 };
  private lastTruckAt = 0; private lastShipAt = 0;
  private lastTruckSched = -1e9; private lastShipSched = -1e9;

  constructor() {
    const t = nowMs();
    this.lastTruckAt = t;
    this.lastShipAt = t;
  }

  /** Call from a user gesture. Creates/resumes the AudioContext lazily; safe to call repeatedly. */
  async unlock(): Promise<void> {
    try {
      if (this.disposed) return;
      let rig = this.rig;
      if (rig && rig.ctx.state === 'closed') { this.destroyRig(rig); this.rig = null; rig = null; }
      if (rig) {
        if (rig.ctx.state !== 'running') { try { await rig.ctx.resume(); } catch { /* retry on next gesture */ } }
        return;
      }
      let task = this.unlockPromise;
      if (!task) {
        task = this.createAndResume().catch(() => { /* never reject */ });
        this.unlockPromise = task;
        task.finally(() => { if (this.unlockPromise === task) this.unlockPromise = null; }).catch(() => {});
      }
      await task;
    } catch { /* never throw */ }
  }

  private async createAndResume(): Promise<void> {
    if (this.disposed) return;
    let rig = this.rig;
    if (!rig) {
      const Ctor = audioContextCtor();
      if (!Ctor) return;
      const ctx = new Ctor();
      try { rig = this.buildRig(ctx); } catch { closeCtx(ctx); return; }
      if (this.disposed) { this.destroyRig(rig); closeCtx(rig.ctx); return; }
      this.rig = rig;
      this.applyTruck(rig); this.applyShip(rig); this.applyMode(0.65); this.applyMute(0.08);
    }
    if (rig.ctx.state !== 'running') {
      try { await rig.ctx.resume(); } catch { /* stays suspended; next gesture retries */ }
    }
  }

  /** Crossfade the ambient beds (0.55 s). Invalid values fall back to silence. */
  setMode(mode: AudioMode): void {
    try {
      if (this.disposed) return;
      this.mode = mode === 'hub' || mode === 'truck' || mode === 'ship' ? mode : null;
      this.applyMode(MODE_FADE);
    } catch { /* never throw */ }
  }

  private applyMode(seconds: number): void {
    const r = this.rig;
    if (!r) return;
    const now = r.ctx.currentTime;
    fadeParam(r.hubBus.gain, this.mode === 'hub' ? 1 : 0, now, seconds);
    fadeParam(r.truckBus.gain, this.mode === 'truck' ? 1 : 0, now, seconds);
    fadeParam(r.shipBus.gain, this.mode === 'ship' ? 1 : 0, now, seconds);
  }

  /** Per-frame truck telemetry; internally smoothed and scheduled at ~25 Hz. */
  updateTruck(rpmNorm: number, throttle: number, speedKmh: number, offRoad: boolean): void {
    try {
      if (this.disposed) return;
      const s = this.truck;
      const now = nowMs();
      const a = 1 - Math.exp(-clamp((now - this.lastTruckAt) / 1000, 0.001, 0.1) / 0.12);
      this.lastTruckAt = now;
      s.rpm += (clamp01(rpmNorm) - s.rpm) * a; s.throttle += (clamp01(throttle) - s.throttle) * a;
      s.speed += (clamp(speedKmh, 0, 400) - s.speed) * a; s.offRoad += ((offRoad ? 1 : 0) - s.offRoad) * a;
      const r = this.rig;
      if (!r || now - this.lastTruckSched < 40) return;
      this.lastTruckSched = now;
      this.applyTruck(r);
    } catch { /* never throw */ }
  }

  private applyTruck(r: Rig): void {
    const s = this.truck, t = r.ctx.currentTime, tr = r.tr;
    const f = 38 + 97 * s.rpm; // firing frequency: 38..135 Hz (idle ~ 38 Hz, 6-cyl feel)
    glide(tr.saw.frequency, f, t, 0.06); glide(tr.sub.frequency, f * 0.5, t, 0.06); glide(tr.harm.frequency, f * 2, t, 0.06);
    glide(tr.lfo.frequency, f * 0.5, t, 0.08);
    glide(tr.filter.frequency, 300 + 920 * s.rpm + 120 * s.throttle, t, 0.09);
    glide(tr.gain.gain, 0.27 + 0.11 * s.throttle + 0.05 * s.rpm, t, 0.07);
    const sp = clamp01(s.speed / 110);
    glide(tr.windFilter.frequency, 480 + 950 * sp, t, 0.15); glide(tr.windGain.gain, 0.85 * Math.pow(sp, 1.35), t, 0.15);
    glide(tr.rumbleGain.gain, 0.55 * s.offRoad, t, 0.12);
    glide(tr.rattleGain.gain, 0.11 + 0.10 * s.rpm + 0.07 * s.offRoad, t, 0.1);
    glide(tr.rattleLfo.frequency, 7 + 22 * s.rpm, t, 0.1);
  }

  /** Per-frame ship telemetry; internally smoothed and scheduled at ~25 Hz. */
  updateShip(rpmNorm: number, throttle: number, speedKn: number, scraping: boolean): void {
    try {
      if (this.disposed) return;
      const s = this.ship;
      const now = nowMs();
      const a = 1 - Math.exp(-clamp((now - this.lastShipAt) / 1000, 0.001, 0.1) / 0.14);
      this.lastShipAt = now;
      s.rpm += (clamp01(rpmNorm) - s.rpm) * a; s.throttle += (clamp01(throttle) - s.throttle) * a;
      s.speed += (clamp(speedKn, 0, 100) - s.speed) * a; s.scrape += ((scraping ? 1 : 0) - s.scrape) * a;
      const r = this.rig;
      if (!r || now - this.lastShipSched < 40) return;
      this.lastShipSched = now;
      this.applyShip(r);
    } catch { /* never throw */ }
  }

  private applyShip(r: Rig): void {
    const s = this.ship, t = r.ctx.currentTime, sh = r.sh;
    const f = 16 + 30 * s.rpm; // slow marine diesel: 16..46 Hz
    glide(sh.saw.frequency, f, t, 0.08); glide(sh.sub.frequency, f * 0.5, t, 0.08); glide(sh.harm.frequency, f * 2, t, 0.08);
    glide(sh.lfo.frequency, f * 0.5, t, 0.1);
    glide(sh.filter.frequency, 120 + 330 * s.rpm + 80 * s.throttle, t, 0.1);
    glide(sh.gain.gain, 0.34 + 0.10 * s.throttle + 0.06 * s.rpm, t, 0.08);
    const sp = clamp01(s.speed / 22);
    glide(sh.waterGain.gain, 0.26 + 0.16 * sp, t, 0.2);
    glide(sh.scrapeGain.gain, 0.55 * s.scrape, t, 0.07);
  }

  /** Truck: dual-tone air horn. Ship: deep low blast. */
  horn(kind: 'truck' | 'ship' = 'truck'): void {
    try {
      const r = this.rig;
      if (!r || this.disposed || r.ctx.state !== 'running') return;
      this.blast(r, kind === 'ship' ? HORNS.ship : HORNS.truck);
    } catch { /* never throw */ }
  }

  /** One-shot horn: pitched tones -> lowpass -> attack/hold/release envelope -> fx bus. */
  private blast(r: Rig, b: Blast): void {
    const s = new Shot(r.ctx), t = s.t0;
    const env = s.gain(0.0001), lp = s.filter('lowpass', b.cutoff, 0.65);
    env.connect(r.fx); lp.connect(env);
    for (const [type, freq, level] of b.tones) {
      const o = s.osc(type, freq);
      if (b.bend !== 1) { o.frequency.setValueAtTime(freq * b.bend, t); o.frequency.exponentialRampToValueAtTime(freq, t + b.bendTime); }
      const g = s.gain(level); o.connect(g); g.connect(lp);
      o.start(t); o.stop(t + b.hold + b.release + 0.1);
    }
    env.gain.setValueAtTime(0.0001, t); env.gain.exponentialRampToValueAtTime(b.peak, t + b.attack);
    env.gain.setValueAtTime(b.peak, t + b.hold); env.gain.exponentialRampToValueAtTime(0.0001, t + b.hold + b.release);
    this.commitShot(s);
  }

  /** Soft UI click. */
  click(): void {
    try {
      const r = this.rig;
      if (!r || this.disposed || r.ctx.state !== 'running') return;
      const s = new Shot(r.ctx), t = s.t0;
      const o = s.osc('triangle', 880), g = s.gain(0.0001);
      o.connect(g); g.connect(r.fx);
      o.frequency.setValueAtTime(880, t); o.frequency.exponentialRampToValueAtTime(560, t + 0.045);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.14, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.065);
      o.start(t); o.stop(t + 0.085);
      this.commitShot(s);
    } catch { /* never throw */ }
  }

  /** Short musical stingers for objectives, warnings, completion and bridges. */
  setSfx(kind: 'ok' | 'warn' | 'complete' | 'bridge'): void {
    try {
      const r = this.rig;
      if (!r || this.disposed || r.ctx.state !== 'running') return;
      if (kind === 'ok') this.playNotes(r, [[523.25, 0, 0.24, 0.9], [783.99, 0.085, 0.32, 1]], 'triangle', 0.11);
      else if (kind === 'warn') this.playNotes(r, [[329.63, 0, 0.14, 1, 'square'], [329.63, 0.19, 0.18, 1, 'square']], 'square', 0.07, 800);
      else if (kind === 'complete') this.playNotes(r, [[523.25, 0, 0.3, 0.8], [659.25, 0.09, 0.32, 0.8], [783.99, 0.18, 0.36, 0.9], [1046.5, 0.29, 0.55, 1]], 'triangle', 0.11);
      else if (kind === 'bridge') this.playNotes(r, [[98, 0, 0.42, 1.5, 'sine'], [146.83, 0, 0.3, 0.6, 'triangle'], [440, 0.1, 0.28, 0.7, 'triangle'], [587.33, 0.2, 0.45, 0.8, 'triangle']], 'triangle', 0.1, 1600);
    } catch { /* never throw */ }
  }

  private playNotes(r: Rig, notes: Note[], type: OscillatorType, level: number, lowpass?: number): void {
    const s = new Shot(r.ctx);
    let out: AudioNode = r.fx;
    if (lowpass !== undefined) { const lp = s.filter('lowpass', lowpass, 0.7); lp.connect(r.fx); out = lp; }
    for (const [freq, at, dur, mul = 1, wave] of notes) {
      const o = s.osc(wave ?? type, freq), g = s.gain(0.0001), t = s.t0 + at;
      o.connect(g); g.connect(out);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(0.0002, level * mul), t + 0.012);
      g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
      o.start(t); o.stop(t + dur + 0.03);
    }
    this.commitShot(s);
  }

  private commitShot(s: Shot): void {
    const r = this.rig;
    if (!r) { for (const src of s.sources) { try { src.stop(); } catch { /* ignore */ } } return; }
    const entry: OneShot = { sources: s.sources, cleanup: () => { for (const n of s.nodes) { try { n.disconnect(); } catch { /* ignore */ } } } };
    r.oneShots.add(entry);
    const owner = s.sources[0];
    if (!owner) { entry.cleanup(); r.oneShots.delete(entry); return; }
    owner.onended = () => { entry.cleanup(); r.oneShots.delete(entry); };
  }

  setMuted(muted: boolean): void {
    try {
      if (this.disposed) return;
      this.mutedState = !!muted;
      this.applyMute(0.12);
    } catch { /* never throw */ }
  }

  get muted(): boolean { return this.mutedState; }

  private applyMute(seconds: number): void {
    const r = this.rig;
    if (r) fadeParam(r.master.gain, this.mutedState ? 0 : MASTER_LEVEL, r.ctx.currentTime, seconds);
  }

  /** Stop all sources, disconnect every node and close the context. Idempotent. */
  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    const r = this.rig;
    this.rig = null;
    this.unlockPromise = null;
    if (!r) return;
    this.destroyRig(r);
    closeCtx(r.ctx);
  }

  private destroyRig(r: Rig): void {
    for (const shot of Array.from(r.oneShots)) {
      for (const src of shot.sources) { try { src.onended = null; src.stop(); } catch { /* ignore */ } }
      shot.cleanup();
    }
    r.oneShots.clear();
    for (const src of r.sources) { try { src.onended = null; src.stop(); } catch { /* ignore */ } }
    for (const n of r.nodes) { try { n.disconnect(); } catch { /* ignore */ } }
    r.sources.length = 0; r.nodes.length = 0;
  }

  /** Build the persistent synthesis graph and start all looping sources. */
  private buildRig(ctx: AudioContext): Rig {
    const now = ctx.currentTime;
    const nodes: AudioNode[] = [], sources: AudioScheduledSourceNode[] = [];
    const keep = <T extends AudioNode>(n: T): T => { nodes.push(n); return n; };
    const gain = (v: number): GainNode => { const g = ctx.createGain(); g.gain.value = v; return keep(g); };
    const filt = (type: BiquadFilterType, f: number, q: number): BiquadFilterNode => {
      const n = ctx.createBiquadFilter(); n.type = type; n.frequency.value = f; n.Q.value = q; return keep(n);
    };
    const osc = (type: OscillatorType, f: number): OscillatorNode => {
      const o = ctx.createOscillator(); o.type = type; o.frequency.value = f; o.start(now); sources.push(o); return keep(o);
    };
    const noise = (buf: AudioBuffer, offset = 0): AudioBufferSourceNode => {
      const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.loopEnd = buf.duration;
      s.start(now, offset % buf.duration); sources.push(s); return keep(s);
    };
    const chain = (...p: AudioNode[]): void => { for (let i = 0; i + 1 < p.length; i++) p[i].connect(p[i + 1]); };
    const mod = (src: OscillatorNode, depth: number, target: AudioParam): void => { const d = gain(depth); src.connect(d); d.connect(target); };

    // Master chain: master -> compressor -> destination (fx is a dry bus for one-shots).
    const master = gain(this.mutedState ? 0 : MASTER_LEVEL);
    const comp = keep(ctx.createDynamicsCompressor());
    comp.threshold.value = -16; comp.knee.value = 24; comp.ratio.value = 4; comp.attack.value = 0.005; comp.release.value = 0.25;
    chain(master, comp, ctx.destination);
    const fx = gain(1), hubBus = gain(0), truckBus = gain(0), shipBus = gain(0);
    chain(fx, master); chain(hubBus, master); chain(truckBus, master); chain(shipBus, master);

    // Seamless noise beds shared by all ambiences.
    const pink = buildNoise(ctx, 4.2, 'pink'), white = buildNoise(ctx, 2.8, 'white'), brown = buildNoise(ctx, 3.6, 'brown');

    // Hub: soft wind with slow gain/filter drift + airy high layer.
    const hubFilter = filt('bandpass', 470, 0.55), hubGain = gain(0.55);
    chain(noise(pink, 0), hubFilter, hubGain, hubBus);
    mod(osc('sine', 0.063), 0.14, hubGain.gain); mod(osc('sine', 0.041), 130, hubFilter.frequency);
    chain(noise(pink, 1.9), filt('bandpass', 1450, 0.75), gain(0.18), hubBus);

    // Truck: saw/sub/harmonic diesel through lowpass, chug LFO, wind, rumble, rattle.
    const trSaw = osc('sawtooth', 42), trSub = osc('triangle', 21), trHarm = osc('sawtooth', 84);
    const trFilter = filt('lowpass', 320, 0.8), trGain = gain(0.28), trLfo = osc('triangle', 21);
    chain(trSaw, gain(0.45), trFilter); chain(trSub, gain(0.5), trFilter); chain(trHarm, gain(0.16), trFilter);
    chain(trFilter, trGain, truckBus); mod(trLfo, 0.07, trGain.gain);
    const trWindFilter = filt('bandpass', 520, 0.6), trWindGain = gain(0), trRumbleGain = gain(0);
    chain(noise(pink, 0.8), trWindFilter, filt('highpass', 300, 0.5), trWindGain, truckBus);
    chain(noise(brown, 0), filt('highpass', 28, 0.5), filt('lowpass', 105, 0.7), trRumbleGain, truckBus);
    const trRattleGain = gain(0.12), trRattleLfo = osc('sawtooth', 9);
    chain(noise(white, 0.4), filt('bandpass', 1650, 2.2), filt('highpass', 600, 0.5), trRattleGain, truckBus);
    mod(trRattleLfo, 0.09, trRattleGain.gain);

    // Ship: slow low diesel with strong chug LFO, lapping water, scraping noise.
    const shSaw = osc('sawtooth', 22), shSub = osc('triangle', 11), shHarm = osc('triangle', 44);
    const shFilter = filt('lowpass', 170, 0.9), shChug = gain(0.5), shGain = gain(0.34), shLfo = osc('triangle', 11);
    chain(shSaw, gain(0.4), shFilter); chain(shSub, gain(0.5), shFilter); chain(shHarm, gain(0.18), shFilter);
    chain(shFilter, shChug, shGain, shipBus); mod(shLfo, 0.42, shChug.gain);
    const shWaterGain = gain(0.28), shWaterFilter = filt('lowpass', 620, 0.7), shScrapeGain = gain(0);
    chain(noise(pink, 1.4), shWaterFilter, filt('highpass', 110, 0.5), shWaterGain, shipBus);
    mod(osc('sine', 0.115), 0.08, shWaterGain.gain); mod(osc('sine', 0.073), 150, shWaterFilter.frequency);
    chain(noise(white, 1.1), filt('bandpass', 1400, 0.85), filt('highpass', 650, 0.5), shScrapeGain, shipBus);

    return {
      ctx, master, fx, hubBus, truckBus, shipBus,
      tr: { saw: trSaw, sub: trSub, harm: trHarm, filter: trFilter, gain: trGain, lfo: trLfo, windFilter: trWindFilter, windGain: trWindGain, rumbleGain: trRumbleGain, rattleGain: trRattleGain, rattleLfo: trRattleLfo },
      sh: { saw: shSaw, sub: shSub, harm: shHarm, filter: shFilter, gain: shGain, lfo: shLfo, waterGain: shWaterGain, scrapeGain: shScrapeGain },
      sources, nodes, oneShots: new Set<OneShot>(),
    };
  }
}

export default GameAudio;
