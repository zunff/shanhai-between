import type * as THREE from 'three';

export type ModeId = 'truck' | 'ship';

export interface MapMark {
  x: number; // normalized 0..1 in route bounding box
  y: number;
  kind: 'bridge' | 'dock' | 'start' | 'goal' | 'poi';
  label?: string;
  done?: boolean;
}

export interface MapState {
  outline: [number, number][];
  player: [number, number];
  heading: number; // world heading radians (forward = sin, cos)
  marks: MapMark[];
}

export interface HudStage {
  label: string;
  done: boolean;
  current: boolean;
}

export interface HudMeter {
  label: string;
  value: number; // 0..1
  text: string;
  color: string;
}

export interface HudState {
  mode: ModeId;
  speed: number;
  maxSpeed: number;
  unit: string;
  gear: string;
  rpm: number; // 0..1
  elapsed: number;
  chapter: string;
  missionTitle: string;
  routeFrom: string;
  routeTo: string;
  objective: string;
  progress: number; // 0..1
  progressLabel: string;
  hint: string;
  canInteract: boolean;
  stages?: HudStage[];
  meters: HudMeter[];
  map: MapState;
  cameraName?: string;
  firstPerson: boolean;
}

export interface ToastMessage {
  text: string;
  kind?: 'info' | 'good' | 'warn' | 'gold';
  sub?: string;
  duration?: number;
}

export interface RunStat {
  label: string;
  value: string;
}

export interface RunResult {
  mode: ModeId;
  success: boolean;
  title: string;
  subtitle: string;
  grade: string;
  payout: number;
  stats: RunStat[];
  tone?: 'gold' | 'teal' | 'warn';
}

export interface GameHooks {
  onHud(state: HudState): void;
  onToast(t: ToastMessage): void;
  onFinish(result: RunResult): void;
  onFlash(kind: 'damage' | 'good'): void;
  onCue(kind: 'ok' | 'warn' | 'complete' | 'bridge'): void;
}

export interface GameWorld {
  readonly mode: ModeId;
  readonly scene: THREE.Scene;
  readonly camera: THREE.PerspectiveCamera;
  hubMode: boolean;
  start(): void;
  stop(): void;
  reset(): void;
  update(dt: number, elapsed: number, time: number): void;
  handleKey(code: string): void;
  dispose(): void;
}
