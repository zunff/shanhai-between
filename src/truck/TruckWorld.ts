import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Input } from '../core/input';
import { SkySystem, TRUCK_SKY } from '../core/sky';
import {
  canvasTexture, createAsphaltTexture, createCorrugatedTexture, createWarehouseSign, FONT,
} from '../core/textures';
import type { GameHooks, GameWorld, HudState, MapMark, ModeId, RunResult } from '../core/types';
import { clamp, damp, dampAngle, formatMoney, formatTime, lerp, mulberry32, Polyline, smoothstep, valueNoise2, wrapAngle } from '../core/utils';
import { createTruckVisual, type TruckVisual } from './model';
import type { GameAudio } from '../core/audio';
import { buildSignsAndBillboard, buildTownAndDepot, buildTrees } from './scenery';

type CameraMode = 'chase' | 'close' | 'first';

interface TrafficUnit {
  group: THREE.Group;
  s: number;
  dir: 1 | -1;
  speed: number;
  lane: number;
  radius: number;
  cooldown: number;
  label: string;
}

const ROAD_HALF = 5.0;
const LANE_CENTER = 1.85;
const MAX_FORWARD = 22.2;
const MAX_REVERSE = 6.2;
const WHEELBASE = 3.3;
const TRAILER_WB = 10.05;
const HITCH_Z = -1.05;
const START_S = 22;

const ROUTE_CTRL: [number, number][] = [
  [0, 96], [0, 36], [0, -34], [-6, -104], [-32, -170], [-80, -225],
  [-142, -262], [-206, -300], [-250, -360], [-260, -430], [-230, -495],
  [-170, -535], [-95, -555], [-25, -590], [18, -650], [28, -720],
  [2, -790], [-52, -835], [-122, -852], [-188, -885], [-226, -945], [-250, -1025],
];

export function terrainHeight(x: number, z: number) {
  let h = 2.25 + 1.05 * Math.sin(x * 0.009) * Math.cos(z * 0.007) + 0.62 * Math.sin((x + z) * 0.011) + 0.42 * Math.sin(z * 0.019 + 1.3);
  const west = smoothstep(-30, -440, x);
  h += west * west * 22 * (0.55 + 0.45 * Math.sin(z * 0.004 + x * 0.002));
  const far = smoothstep(-260, -840, x);
  h += far * 44 * (0.6 + 0.4 * Math.sin(z * 0.0033 + 1.2));
  const north = smoothstep(-980, -1500, z);
  h += north * 30 * (0.65 + 0.35 * Math.sin(x * 0.005 + 0.7));
  const coast = 86 + 18 * Math.sin(z * 0.004 + 0.4) + 7 * Math.sin(z * 0.011);
  const sea = smoothstep(0, 52, x - coast);
  h = lerp(h, -6.2, sea);
  return h;
}

function addShadows(obj: THREE.Object3D, cast = true, receive = true) {
  obj.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh) {
      const mat = m.material as THREE.Material;
      if (!(mat as any).transparent) {
        m.castShadow = cast;
        m.receiveShadow = receive;
      }
    }
  });
}

export class TruckWorld implements GameWorld {
  readonly mode: ModeId = 'truck';
  readonly scene = new THREE.Scene();
  readonly camera: THREE.PerspectiveCamera;
  hubMode = true;
  private renderer: THREE.WebGLRenderer;
  private hooks: GameHooks;
  private input: Input;
  private audio: GameAudio | null;
  private sky: SkySystem;
  private route!: Polyline;
  private routeYs: number[] = [];
  private visual: TruckVisual;
  private traffic: TrafficUnit[] = [];
  private treesDone = false;
  private keepouts: { x: number; z: number; r: number }[] = [];
  private rotors: { group: THREE.Group; speed: number }[] = [];
  private hubTime = 0;
  private time = 0;
  private dropS = 0;
  private dropFrame!: { point: THREE.Vector3; tangent: THREE.Vector3; normal: THREE.Vector3; theta: number };
  private dropRing!: THREE.Mesh;
  private dropBeam!: THREE.Mesh;
  private trafficRoot = new THREE.Group();
  private sunSprite?: THREE.Sprite;
  private cameraMode: CameraMode = 'chase';
  private camPos = new THREE.Vector3();
  private camLook = new THREE.Vector3();
  private camInit = false;
  private startToastShown = false;
  private halfwayShown = false;
  private arrivalShown = false;
  private finished = false;
  private resultSent = false;
  private hintState = '';
  private wallCooldown = 0;
  private flashCooldown = 0;
  private mapOutline: [number, number][] = [];
  private mapMarks: MapMark[] = [];
  private mapMinX = 0; private mapMaxX = 1; private mapMinZ = 0; private mapMaxZ = 1;
  private hubGlow: THREE.Sprite[] = [];

  private state = {
    x: 0, z: 0, y: 0, theta: Math.PI, v: 0, steer: 0, steerInput: 0, roll: 0, pitch: 0, bob: 0,
    trailerTheta: Math.PI, s: START_S, lateral: LANE_CENTER, hint: 0, fuel: 0.86, damage: 0,
    elapsed: 0, throttle: 0, offRoad: false, wheelSpin: 0, shake: 0, accelVisual: 0,
    atBay: false, canInteract: false, rpmNorm: 0.18, gear: 'N',
  };

  constructor(renderer: THREE.WebGLRenderer, hooks: GameHooks, input: Input, audio: GameAudio | null = null) {
    this.renderer = renderer;
    this.hooks = hooks;
    this.input = input;
    this.audio = audio;
    this.camera = new THREE.PerspectiveCamera(57, 16 / 9, 0.25, 2600);
    this.camera.position.set(12, 8, 48);
    this.sky = new SkySystem(renderer, this.scene, TRUCK_SKY);
    this.visual = createTruckVisual();
    this.scene.add(this.visual.root);
    this.scene.add(this.visual.trailer);
    this.scene.add(this.trafficRoot);
    this.buildRoute();
    this.buildTerrain();
    this.buildRoad();
    this.buildScenery();
    this.buildTraffic();
    this.resetState(52);
    this.hubMode = true;
    this.trafficRoot.visible = false;
  }

  // ------------------------------------------------------------------ ROUTE / TERRAIN
  private buildRoute() {
    const pts = ROUTE_CTRL.map(([x, z]) => new THREE.Vector3(x, 0, z));
    const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal', 0.5);
    this.route = Polyline.fromCurve(curve, 1500);
    this.dropS = this.route.length - 128;
    const f = this.route.frameAt(this.dropS, { point: new THREE.Vector3(), tangent: new THREE.Vector3(), normal: new THREE.Vector3(), theta: 0 });
    this.dropFrame = f;
    this.mapMinX = this.route.minX; this.mapMaxX = this.route.maxX;
    this.mapMinZ = this.route.minZ; this.mapMaxZ = this.route.maxZ;
    const pad = 0.08;
    for (let i = 0; i <= 150; i++) {
      const p = this.route.points[Math.min(this.route.points.length - 1, Math.floor(i / 150 * (this.route.points.length - 1)))];
      this.mapOutline.push([
        (p.x - this.mapMinX) / (this.mapMaxX - this.mapMinX) * (1 - pad * 2) + pad,
        (p.z - this.mapMinZ) / (this.mapMaxZ - this.mapMinZ) * (1 - pad * 2) + pad,
      ]);
    }
    const toMap = (x: number, z: number): [number, number] => [
      (x - this.mapMinX) / (this.mapMaxX - this.mapMinX) * (1 - pad * 2) + pad,
      (z - this.mapMinZ) / (this.mapMaxZ - this.mapMinZ) * (1 - pad * 2) + pad,
    ];
    const startP = this.route.offsetPoint(START_S, LANE_CENTER);
    const goalP = this.route.offsetPoint(this.dropS, LANE_CENTER);
    this.mapMarks = [
      { x: toMap(startP.x, startP.z)[0], y: toMap(startP.x, startP.z)[1], kind: 'start' },
      { x: toMap(goalP.x, goalP.z)[0], y: toMap(goalP.x, goalP.z)[1], kind: 'goal', label: '云岭' },
    ];
  }

  private roadBaseY(i: number) {
    return this.routeYs[i] ?? 0;
  }

  private buildTerrain() {
    const W = 1500, D = 2080, SX = 220, SZ = 270;
    const geo = new THREE.PlaneGeometry(W, D, SX, SZ);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position as THREE.BufferAttribute;
    const colors = new Float32Array(pos.count * 3);
    const cLow = new THREE.Color('#657d49'), cDry = new THREE.Color('#9a9a60'), cHigh = new THREE.Color('#4f6847'), cHill = new THREE.Color('#3e5745'), cRock = new THREE.Color('#8b8068'), cSand = new THREE.Color('#b6a57c'), cMud = new THREE.Color('#495a52');
    const tmp = new THREE.Color();
    const cx = -150, cz = -520;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i) + cx, z = pos.getZ(i) + cz;
      let h = terrainHeight(x, z);
      // carve a smooth corridor around the road so the terrain never pokes through the asphalt on hillsides
      {
        let coarse = 0, bestD = Infinity;
        const rp = this.route.points;
        for (let k = 0; k < rp.length; k += 8) {
          const dx = rp[k].x - x, dz = rp[k].z - z; const d = dx * dx + dz * dz;
          if (d < bestD) { bestD = d; coarse = k; }
        }
        const nr = this.route.nearest(x, z, coarse, 18);
        const d = Math.abs(nr.lateral);
        if (d < 16) {
          const k = 1 - smoothstep(7.1, 16, d);
          const hc = terrainHeight(nr.x, nr.z) + 0.07;
          h = lerp(h, hc, k);
        }
      }
      pos.setX(i, x); pos.setZ(i, z); pos.setY(i, h);
      const n1 = valueNoise2(x * 0.025 + 3.1, z * 0.025 + 7.7);
      const n2 = valueNoise2(x * 0.07 + 19, z * 0.07 + 11);
      tmp.copy(cLow).lerp(cDry, smoothstep(0.35, 0.8, n1));
      tmp.lerp(cHigh, smoothstep(0.5, 1.0, n2) * 0.45);
      tmp.lerp(cHill, smoothstep(6, 24, h) * 0.75);
      tmp.lerp(cRock, smoothstep(32, 70, h) * 0.55);
      tmp.lerp(cSand, smoothstep(0.8, -0.6, h) * 0.8);
      tmp.lerp(cMud, smoothstep(-0.9, -4.5, h));
      tmp.offsetHSL(0, 0, (n2 - 0.5) * 0.06);
      colors[i * 3] = tmp.r; colors[i * 3 + 1] = tmp.g; colors[i * 3 + 2] = tmp.b;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.96, metalness: 0.0, envMapIntensity: 0.35 });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.name = 'terrain';
    this.scene.add(mesh);
    // sea plane (shader)
    const seaMat = new THREE.ShaderMaterial({
      uniforms: {
        uTime: { value: 0 },
        uDeep: { value: new THREE.Color('#1d4b65') },
        uShallow: { value: new THREE.Color('#3e8b96') },
        uHorizon: { value: new THREE.Color('#f3bd8d') },
        uSun: { value: new THREE.Color('#ffd393') },
        uSunDir: { value: this.sky.sunDir.clone() },
      },
      vertexShader: /* glsl */ `
        varying vec3 vWorld;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorld = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }`,
      fragmentShader: /* glsl */ `
        uniform float uTime; uniform vec3 uDeep; uniform vec3 uShallow; uniform vec3 uHorizon; uniform vec3 uSun; uniform vec3 uSunDir;
        varying vec3 vWorld;
        void main() {
          vec2 p = vWorld.xz;
          float t = uTime;
          float w = sin(p.x * 0.22 + p.y * 0.1 + t * 0.9) * 0.5 + sin(p.y * 0.38 - t * 0.7 + sin(p.x * 0.09) * 1.5) * 0.35 + sin((p.x - p.y) * 0.55 + t * 1.3) * 0.15;
          vec3 V = normalize(cameraPosition - vWorld);
          float fres = pow(1.0 - clamp(V.y, 0.0, 1.0), 2.4);
          vec3 N = normalize(vec3(-0.22 * cos(p.x * 0.22 + p.y * 0.1 + t * 0.9) - 0.13 * cos((p.x - p.y) * 0.55 + t * 1.3), 1.0, -0.11 * cos(p.y * 0.38 - t * 0.7)));
          vec3 col = mix(uDeep, uShallow, smoothstep(-0.7, 0.9, w) * 0.6 + 0.16);
          col = mix(col, uHorizon, clamp(fres * 0.85 + 0.05, 0.0, 0.8));
          float spec = pow(max(dot(reflect(-uSunDir, N), V), 0.0), 120.0);
          float glint = pow(max(dot(reflect(-uSunDir, N), V), 0.0), 900.0) * 4.0;
          col += uSun * (spec * 1.7 + glint);
          gl_FragColor = vec4(col, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
    });
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(1400, 2400, 1, 1), seaMat);
    sea.rotation.x = -Math.PI / 2;
    sea.position.set(310, -1.55, -520);
    sea.name = 'sea';
    sea.userData.seaMat = seaMat;
    this.scene.add(sea);
  }

  private makeStrip(d0: number, d1: number, s0: number, s1: number, dy: number, material: THREE.Material, step = 1.2, uSpan: [number, number] = [0, 1], vScale = 1) {
    const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
    const frames: { p: THREE.Vector3; n: THREE.Vector3; s: number; y: number }[] = [];
    for (let s = s0; ; s += step) {
      const cs = Math.min(s, s1);
      const f = this.route.frameAt(cs);
      const base = terrainHeight(f.point.x, f.point.z) + 0.24;
      frames.push({ p: f.point.clone(), n: f.normal.clone(), s: cs, y: base + dy });
      if (cs >= s1 - 1e-4) break;
    }
    for (let i = 0; i < frames.length; i++) {
      const fr = frames[i];
      positions.push(fr.p.x + fr.n.x * d0, fr.y, fr.p.z + fr.n.z * d0, fr.p.x + fr.n.x * d1, fr.y, fr.p.z + fr.n.z * d1);
      uvs.push(uSpan[0], fr.s * vScale, uSpan[1], fr.s * vScale);
      if (i < frames.length - 1) {
        const a = i * 2;
        indices.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, material);
    mesh.receiveShadow = true;
    return mesh;
  }

  /** vertical ribbon along the route (for guardrails) */
  private makeVerticalRibbon(d: number, s0: number, s1: number, y0: number, y1: number, material: THREE.Material, step = 1.2, width = 0.07) {
    const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
    let count = 0;
    for (let s = s0; s < s1 + step; s += step) {
      const cs = Math.min(s, s1);
      const f = this.route.frameAt(cs);
      const base = terrainHeight(f.point.x, f.point.z) + 0.24;
      const cxp = f.point.x + f.normal.x * d, czp = f.point.z + f.normal.z * d;
      positions.push(
        cxp - f.normal.x * width / 2, base + y0, czp - f.normal.z * width / 2,
        cxp - f.normal.x * width / 2, base + y1, czp - f.normal.z * width / 2,
        cxp + f.normal.x * width / 2, base + y0, czp + f.normal.z * width / 2,
        cxp + f.normal.x * width / 2, base + y1, czp + f.normal.z * width / 2,
      );
      uvs.push(cs * 0.3, 0, cs * 0.3, 1, cs * 0.3, 0, cs * 0.3, 1);
      if (cs >= s1 - 1e-4) { count++; break; }
      count++;
    }
    for (let i = 0; i < count - 1; i++) {
      const a = i * 4, b = a + 4;
      indices.push(a, a + 1, b, a + 1, b + 1, b, a + 2, b + 2, a + 3, a + 3, b + 2, b + 3);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    return new THREE.Mesh(geo, material);
  }

  private buildRoad() {
    const points = this.route.points;
    const tangents = this.route.tangents, normals = this.route.normals;
    const n = points.length;
    this.routeYs = points.map((p) => terrainHeight(p.x, p.z) + 0.24);
    const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
    for (let i = 0; i < n; i++) {
      const p = points[i], nr = normals[i], y = this.routeYs[i];
      positions.push(p.x + nr.x * ROAD_HALF, y, p.z + nr.z * ROAD_HALF, p.x - nr.x * ROAD_HALF, y, p.z - nr.z * ROAD_HALF);
      const s = i * this.route.spacing;
      // right edge u=0, left edge u=1 (asphalt tracks are symmetric)
      uvs.push(0, s / 12, 1, s / 12);
      if (i < n - 1) {
        const a = i * 2;
        indices.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    const asphalt = createAsphaltTexture();
    const roadMat = new THREE.MeshStandardMaterial({ map: asphalt, roughness: 0.9, metalness: 0.02, envMapIntensity: 0.35 });
    const road = new THREE.Mesh(geo, roadMat);
    road.receiveShadow = true;
    road.name = 'road';
    this.scene.add(road);
    const L = this.route.length;
    // gravel shoulders
    const shoulderMat = new THREE.MeshStandardMaterial({ color: 0x8d8168, roughness: 1, metalness: 0 });
    this.scene.add(this.makeStrip(ROAD_HALF - 0.05, ROAD_HALF + 1.7, 0, L, 0.075, shoulderMat, 1.5));
    this.scene.add(this.makeStrip(-ROAD_HALF - 1.7, -ROAD_HALF + 0.05, 0, L, 0.075, shoulderMat, 1.5));
    // edge lines
    const lineMat = new THREE.MeshStandardMaterial({ color: 0xe7e2d5, roughness: 0.62, metalness: 0.0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    this.scene.add(this.makeStrip(3.62, 3.76, 0, L, 0.024, lineMat, 1.4, [0, 1], 0.08));
    this.scene.add(this.makeStrip(-3.76, -3.62, 0, L, 0.024, lineMat, 1.4, [0, 1], 0.08));
    // dashed center line
    for (let s = 2; s < L - 6; s += 15.5) {
      this.scene.add(this.makeStrip(-0.075, 0.075, s, Math.min(s + 6.2, L), 0.026, lineMat, 1.55, [0, 1], 0.08));
    }
    // rumble edge strips (subtle darker white-line pairs at outer lane)
    // guard rails
    const railMat = new THREE.MeshStandardMaterial({ color: 0xc7cdd0, roughness: 0.42, metalness: 0.62, side: THREE.DoubleSide, envMapIntensity: 0.9 });
    const postMat = new THREE.MeshStandardMaterial({ color: 0x5a6165, roughness: 0.6, metalness: 0.5 });
    const railSegments: { d: number; s0: number; s1: number }[] = [
      { d: -5.7, s0: 30, s1: L - 8 },
      { d: 5.7, s0: 92, s1: this.dropS - 34 },
      { d: 5.7, s0: this.dropS + 34, s1: L - 8 },
    ];
    const postGeo = new THREE.BoxGeometry(0.1, 0.82, 0.12);
    let postCount = 0;
    for (const seg of railSegments) postCount += Math.floor((seg.s1 - seg.s0) / 4) + 1;
    const posts = new THREE.InstancedMesh(postGeo, postMat, postCount);
    posts.castShadow = true; posts.receiveShadow = true;
    let pi = 0;
    const dummy = new THREE.Object3D();
    for (const seg of railSegments) {
      const rail = this.makeVerticalRibbon(seg.d, seg.s0, seg.s1, 0.5, 0.78, railMat, 1.2, 0.085);
      rail.castShadow = true;
      this.scene.add(rail);
      const rail2 = this.makeVerticalRibbon(seg.d, seg.s0, seg.s1, 0.68, 0.75, new THREE.MeshStandardMaterial({ color: 0xe6e9ea, roughness: 0.35, metalness: 0.55, side: THREE.DoubleSide }), 1.2, 0.11);
      this.scene.add(rail2);
      for (let s = seg.s0; s <= seg.s1; s += 4) {
        const f = this.route.frameAt(s);
        const base = terrainHeight(f.point.x, f.point.z) + 0.24;
        dummy.position.set(f.point.x + f.normal.x * seg.d, base + 0.36, f.point.z + f.normal.z * seg.d);
        dummy.rotation.set(0, f.theta, 0);
        dummy.scale.set(1, 1, 1);
        dummy.updateMatrix();
        posts.setMatrixAt(pi++, dummy.matrix);
      }
    }
    posts.count = pi;
    posts.instanceMatrix.needsUpdate = true;
    this.scene.add(posts);
    // reflector posts (delineators) on the open bay sections
    const delineatorMat = new THREE.MeshStandardMaterial({ color: 0xf1ede0, roughness: 0.5, metalness: 0.1, emissive: 0x3a2a10, emissiveIntensity: 0.15 });
    for (const s of [68, 80, this.dropS - 26, this.dropS + 26]) {
      const f = this.route.frameAt(s);
      for (const d of [6.35, -6.35]) {
        const p = f.point.clone().addScaledVector(f.normal, d);
        const y = terrainHeight(f.point.x, f.point.z) + 0.24;
        const post = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.95, 0.1), delineatorMat);
        post.position.set(p.x, y + 0.48, p.z); post.rotation.y = f.theta; post.castShadow = true;
        this.scene.add(post);
      }
    }
  }

  // ------------------------------------------------------------------ SCENERY
  private buildScenery() {
    // storage for tree candidates rejection
    this.keepouts = [
      { x: 0, z: 20, r: 14 },
    ];
    this.buildDepotStart();
    const res = buildTownAndDepot({
      route: this.route, dropS: this.dropS, dropPoint: this.dropFrame.point, scene: this.scene,
      keepouts: this.keepouts, terrainH: terrainHeight,
    });
    this.dropRing = res.dropRing;
    this.dropBeam = res.dropBeam;
    this.buildSignsAndBillboard();
    this.buildWindTurbines();
    this.buildTrees();
    this.buildRoadsideLamps();
  }

  private normalizeMap(x: number, z: number): [number, number] {
    return [
      (x - this.mapMinX) / (this.mapMaxX - this.mapMinX) * 0.84 + 0.08,
      (z - this.mapMinZ) / (this.mapMaxZ - this.mapMinZ) * 0.84 + 0.08,
    ];
  }

  private makeSign(text: string, sub: string, w: number, h: number) {
    const tex = canvasTexture(1024, Math.round(1024 * h / w), (ctx, c) => {
      ctx.fillStyle = '#f0eadb'; ctx.fillRect(0, 0, c.width, c.height);
      ctx.strokeStyle = '#1c3a4d'; ctx.lineWidth = 18; ctx.strokeRect(12, 12, c.width - 24, c.height - 24);
      ctx.fillStyle = '#193447'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = `900 ${Math.round(c.height * 0.38)}px ${FONT}`;
      ctx.fillText(text, c.width / 2, c.height * 0.42);
      ctx.font = `700 ${Math.round(c.height * 0.16)}px ${FONT}`;
      ctx.fillStyle = '#b4552c';
      ctx.fillText(sub, c.width / 2, c.height * 0.76);
    }, { anisotropy: 16 });
    return tex;
  }

  private addHoardingSign(routeS: number, lateral: number, width: number, height: number) {
    const f = this.route.frameAt(routeS);
    const p = f.point.clone().addScaledVector(f.normal, lateral);
    const baseY = terrainHeight(f.point.x, f.point.z) + 0.24;
    const group = new THREE.Group();
    group.position.set(p.x, baseY, p.z);
    group.rotation.y = f.theta + Math.PI; // face vehicles coming toward increasing s (i.e. normal of panel points to -tangent)
    // NOTE: with rotation.y = theta + PI, local +Z faces -tangent => readable by approaching driver
    const postMat = new THREE.MeshStandardMaterial({ color: 0x3c4145, roughness: 0.6, metalness: 0.5 });
    for (const dx of [-width / 2 + 0.3, width / 2 - 0.3]) {
      const post = new THREE.Mesh(new THREE.BoxGeometry(0.12, height + 1.2, 0.12), postMat);
      post.position.set(dx, (height + 1.2) / 2, -0.08);
      post.castShadow = true;
      group.add(post);
    }
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(width, height), new THREE.MeshStandardMaterial({ map: this.makeSign('山海物流 · 云岭仓储', 'X', 1024, 512), roughness: 0.7 }));
    panel.position.set(0, 1.1 + height / 2, 0);
    panel.castShadow = true;
    group.add(panel);
    this.scene.add(group);
  }

  private buildDepotStart() {
    const f = this.route.frameAt(62);
    const group = new THREE.Group();
    const lateral = 25;
    const p = f.point.clone().addScaledVector(f.normal, lateral);
    const baseY = terrainHeight(p.x, p.z);
    group.position.set(p.x, baseY, p.z);
    group.rotation.y = f.theta;
    this.scene.add(group);
    this.keepouts.push({ x: p.x, z: p.z, r: 37 });
    const concrete = new THREE.MeshStandardMaterial({ color: 0x8b8d88, roughness: 0.92, metalness: 0 });
    const yard = new THREE.Mesh(new THREE.BoxGeometry(36, 0.28, 60), concrete);
    yard.position.set(2, 0.1, 0);
    yard.receiveShadow = true;
    group.add(yard);
    // painted bay lines
    const paintMat = new THREE.MeshStandardMaterial({ color: 0xe8b63c, roughness: 0.7 });
    for (let z = -22; z <= 24; z += 6.5) {
      const line = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.02, 4.4), paintMat);
      line.position.set(14.5, 0.26, z);
      line.rotation.y = Math.PI / 2;
      group.add(line);
    }
    // warehouse shell
    const wallMat = new THREE.MeshStandardMaterial({ map: createCorrugatedTexture('#2a4e66'), roughness: 0.62, metalness: 0.25 });
    const trimMat = new THREE.MeshStandardMaterial({ color: 0xe7e2d5, roughness: 0.55, metalness: 0.15 });
    const orangeMat = new THREE.MeshStandardMaterial({ color: 0xe8682a, roughness: 0.5, metalness: 0.1 });
    const darkMat = new THREE.MeshStandardMaterial({ color: 0x1c232a, roughness: 0.6, metalness: 0.4 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(17, 10.2, 36), wallMat);
    body.position.set(-2.5, 5.25, 0);
    body.castShadow = true; body.receiveShadow = true;
    group.add(body);
    const plinth = new THREE.Mesh(new THREE.BoxGeometry(17.5, 0.9, 36.5), concrete);
    plinth.position.set(-2.5, 0.58, 0);
    group.add(plinth);
    const roof = new THREE.Mesh(new RoundedBoxGeometry(18.2, 0.5, 37.2, 2, 0.12), trimMat);
    roof.position.set(-2.5, 10.6, 0);
    roof.castShadow = true;
    group.add(roof);
    // roof trim band / orange band
    const band = new THREE.Mesh(new THREE.BoxGeometry(17.15, 0.42, 36.15), orangeMat);
    band.position.set(-2.5, 9.3, 0);
    group.add(band);
    // roof AC / vents
    for (let i = 0; i < 4; i++) {
      const ac = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.9, 3.2), new THREE.MeshStandardMaterial({ color: 0xbfc6c8, roughness: 0.45, metalness: 0.6 }));
      ac.position.set(-6 + (i % 2) * 5, 11.3, -11 + Math.floor(i / 2) * 20);
      ac.castShadow = true;
      group.add(ac);
    }
    // loading doors on +X side (facing road)
    const doorTex = canvasTexture(128, 256, (ctx) => {
      ctx.fillStyle = '#43525d'; ctx.fillRect(0, 0, 128, 256);
      for (let y = 0; y < 256; y += 12) { ctx.fillStyle = 'rgba(0,0,0,0.28)'; ctx.fillRect(0, y, 128, 3); ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.fillRect(0, y + 3, 128, 2); }
    }, { anisotropy: 8 });
    const doorMat = new THREE.MeshStandardMaterial({ map: doorTex, roughness: 0.55, metalness: 0.35 });
    for (const z of [-12.5, -4.2, 4.2, 12.5]) {
      const door = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 5.6), doorMat);
      door.position.set(-2.5 + 8.53, 3.6, z);
      door.rotation.y = Math.PI / 2;
      group.add(door);
      const canopy = new THREE.Mesh(new RoundedBoxGeometry(3.2, 0.24, 6.2, 2, 0.06), darkMat);
      canopy.position.set(-2.5 + 8.5 + 1.3, 7.0, z);
      canopy.castShadow = true;
      group.add(canopy);
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.09, 0.9), new THREE.MeshStandardMaterial({ color: 0xffe6b0, emissive: 0xffb655, emissiveIntensity: 2.0, roughness: 0.4 }));
      lamp.position.set(-2.5 + 8.5 + 2.4, 6.84, z);
      group.add(lamp);
    }
    // glass office strip near the entrance (front end toward -Z)
    const officeTex = canvasTexture(512, 128, (ctx) => {
      ctx.fillStyle = '#1c2d3e'; ctx.fillRect(0, 0, 512, 128);
      for (let x = 0; x < 512; x += 64) {
        ctx.fillStyle = '#2d6a86'; ctx.fillRect(x + 3, 4, 58, 118);
        ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(x + 8, 8, 18, 110);
        ctx.fillStyle = 'rgba(255,210,130,0.45)'; ctx.fillRect(x + 36, 34, 18, 62);
      }
    });
    const office = new THREE.Mesh(new THREE.PlaneGeometry(14, 3.0), new THREE.MeshStandardMaterial({ map: officeTex, roughness: 0.2, metalness: 0.5 }));
    office.position.set(-4.0, 3.7, -18.03);
    office.rotation.y = Math.PI;
    group.add(office);
    // signs
    const signTex = createWarehouseSign('山海物流', 'SHANHAI LOGISTICS  ·  海港冷链仓 HARBOR COLD HUB', 'SH-0427');
    const signRear = new THREE.Mesh(new THREE.PlaneGeometry(13.2, 3.1), new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.55, metalness: 0.1 }));
    signRear.position.set(-2.5, 7.75, -18.08);
    signRear.rotation.y = Math.PI;
    group.add(signRear);
    const signRoad = new THREE.Mesh(new THREE.PlaneGeometry(11.5, 2.7), new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.55, metalness: 0.1 }));
    signRoad.position.set(-2.5 + 8.58, 8.3, 0);
    signRoad.rotation.y = Math.PI / 2;
    group.add(signRoad);
    // yard props: containers & pallets
    const containerCols = [0xb44d2c, 0x1d7c82, 0xc9a342, 0x3f5875];
    const containerPos: [number, number, number, number, number][] = [
      [-11, 0, 22, 0.1, 0], [-11, 0, 15.5, -0.08, 1], [-11, 2.65, 21.6, 0.12, 2], [11.5, 0, 23, Math.PI / 2, 3], [11.2, 0, -22, 0.2, 1],
    ];
    for (const [cx, cy, cz, rot, ci] of containerPos) {
      const c = this.createContainer(containerCols[ci]);
      c.position.set(cx, 0.28 + cy, cz);
      c.rotation.y = rot + Math.PI / 2;
      group.add(c);
    }
    this.addPalletStack(group, 11.5, 0.28, -12, 0.1);
    this.addPalletStack(group, 12.4, 0.28, -10.5, -0.2);
    // warm yard lamp
    const lamp = new THREE.PointLight(0xffb45a, 90, 46, 1.8);
    lamp.position.set(9, 7.5, -6);
    group.add(lamp);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 8, 10), darkMat);
    pole.position.set(13.5, 4.2, 18);
    pole.castShadow = true;
    group.add(pole);
    const head = new THREE.Mesh(new RoundedBoxGeometry(1.2, 0.16, 0.5, 2, 0.05), darkMat);
    head.position.set(13.1, 8.2, 18);
    group.add(head);
    const bulb = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.05, 0.34), new THREE.MeshStandardMaterial({ color: 0xfff0cc, emissive: 0xffc06a, emissiveIntensity: 2.6 }));
    bulb.position.set(13.1, 8.1, 18);
    group.add(bulb);
    addShadows(group);
  }

  private createContainer(color: number) {
    const g = new THREE.Group();
    const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.62, metalness: 0.35 });
    const body = new THREE.Mesh(new RoundedBoxGeometry(2.45, 2.55, 6.05, 2, 0.04), mat);
    body.position.y = 1.3;
    body.castShadow = true; body.receiveShadow = true;
    g.add(body);
    const ribMat = new THREE.MeshStandardMaterial({ color: new THREE.Color(color).multiplyScalar(0.8), roughness: 0.65, metalness: 0.3 });
    for (let z = -2.7; z <= 2.7; z += 0.45) {
      for (const s of [-1, 1]) {
        const rib = new THREE.Mesh(new THREE.BoxGeometry(0.03, 2.2, 0.12), ribMat);
        rib.position.set(s * 1.235, 1.3, z);
        g.add(rib);
      }
    }
    return g;
  }

  private addPalletStack(parent: THREE.Object3D, x: number, y: number, z: number, rot: number) {
    const g = new THREE.Group();
    g.position.set(x, y, z); g.rotation.y = rot;
    const wood = new THREE.MeshStandardMaterial({ color: 0xa98455, roughness: 0.85 });
    const pallet = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.14, 1.0), wood);
    pallet.position.y = 0.07; pallet.castShadow = true; g.add(pallet);
    const boxMat = new THREE.MeshStandardMaterial({ color: 0xc9b184, roughness: 0.8 });
    for (let i = 0; i < 3; i++) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.62, 0.78), boxMat);
      b.position.set((i % 2) * 0.06 - 0.03, 0.47 + i * 0.63, (i % 2) * 0.04);
      b.rotation.y = (i - 1) * 0.1;
      b.castShadow = true; g.add(b);
    }
    parent.add(g);
  }

  private buildWindTurbines() {
    const white = new THREE.MeshStandardMaterial({ color: 0xecece6, roughness: 0.52, metalness: 0.15 });
    const specs: [number, number, number][] = [[-420, -150, 1.0], [-540, -420, 1.15], [-600, -760, 1.25], [-460, -1010, 1.1]];
    for (const [x, z, scale] of specs) {
      const y = terrainHeight(x, z);
      const g = new THREE.Group();
      g.position.set(x, y, z);
      g.scale.setScalar(scale);
      const tower = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 1.65, 52, 12), white);
      tower.position.y = 26;
      tower.castShadow = true;
      g.add(tower);
      const nacelle = new THREE.Mesh(new RoundedBoxGeometry(2.3, 2.0, 4.6, 2, 0.25), white);
      nacelle.position.set(0, 52.4, 0);
      g.add(nacelle);
      const rotor = new THREE.Group();
      rotor.position.set(0, 52.4, 2.7);
      const hub = new THREE.Mesh(new THREE.SphereGeometry(0.65, 12, 10), white);
      rotor.add(hub);
      for (let b = 0; b < 3; b++) {
        const blade = new THREE.Mesh(new RoundedBoxGeometry(0.95, 22, 0.22, 2, 0.1), white);
        blade.geometry.translate(0, 11.4, 0);
        // build each blade fresh because geometry translated in place
        const arm = new THREE.Group();
        arm.rotation.z = (b / 3) * Math.PI * 2;
        arm.add(blade);
        rotor.add(arm);
      }
      g.add(rotor);
      g.rotation.y = 0.5 + z * 0.001;
      this.scene.add(g);
      this.rotors.push({ group: rotor, speed: 0.55 + (x % 7) * 0.03 });
      this.keepouts.push({ x, z, r: 10 });
    }
  }

  private buildRoadsideLamps() { /* lighting ambience handled by sky; lamps at depots */ }

  /** Gable-roof houses, destination depot, can be extended by town builder */
  private buildSignsAndBillboard() {
    buildSignsAndBillboard({ route: this.route, dropS: this.dropS, dropPoint: this.dropFrame.point, scene: this.scene, keepouts: this.keepouts, terrainH: terrainHeight });
  }
  private buildTrees() {
    buildTrees({ route: this.route, dropS: this.dropS, dropPoint: this.dropFrame.point, scene: this.scene, keepouts: this.keepouts, terrainH: terrainHeight });
  }

  private resetState(startS: number = START_S) {
    const f = this.route.frameAt(startS);
    this.state.x = f.point.x + f.normal.x * LANE_CENTER;
    this.state.z = f.point.z + f.normal.z * LANE_CENTER;
    this.state.theta = f.theta;
    this.state.trailerTheta = f.theta;
    this.state.v = 0; this.state.steer = 0; this.state.steerInput = 0; this.state.roll = 0; this.state.pitch = 0; this.state.bob = 0;
    this.state.s = startS; this.state.lateral = LANE_CENTER; this.state.hint = Math.round(startS / this.route.spacing);
    this.state.fuel = 0.86; this.state.damage = 0; this.state.elapsed = 0; this.state.throttle = 0;
    this.state.offRoad = false; this.state.wheelSpin = 0; this.state.shake = 0; this.state.accelVisual = 0;
    this.state.atBay = false; this.state.canInteract = false; this.state.rpmNorm = 0.18; this.state.gear = 'N';
    this.finished = false; this.resultSent = false; this.startToastShown = false; this.halfwayShown = false; this.arrivalShown = false;
    this.camInit = false; this.wallCooldown = 0; this.flashCooldown = 0;
    (this.state as any).hits = 0;
    (this.state as any).damageCooldown = 0;
    (this.state as any).noFuelShown = false;
    for (const t of this.traffic) t.cooldown = 0;
    this.dropRing.visible = true;
    this.dropBeam.visible = true;
    this.visual.root.visible = true;
    this.visual.trailer.visible = true;
    this.syncVisuals(0, 0.016);
    this.hubCamInit = false;
  }

  start() {
    this.hubMode = false;
    this.cameraMode = 'chase';
    this.resetTrafficPositions();
    this.resetState();
    this.trafficRoot.visible = true;
    this.audio?.setMode('truck');
    if (!this.startToastShown) {
      this.startToastShown = true;
      this.hooks.onToast({ text: '冷链专线 SH-0427 发车', sub: '海港冷链仓 → 云岭配送中心 · 全程约 ' + (this.route.length / 1000).toFixed(1) + ' km', kind: 'gold', duration: 4200 });
    }
  }

  stop() {
    this.hubMode = true;
    this.input.clear();
    this.cameraMode = 'chase';
    this.resetState(52);
    this.trafficRoot.visible = false;
    this.audio?.setMode('hub');
  }

  reset() {
    this.start();
  }

  private resetTrafficPositions() {
    const L = this.route.length;
    const sameFrac = [0.17, 0.34, 0.52, 0.71];
    const oppFrac = [0.12, 0.27, 0.42, 0.57, 0.73, 0.9];
    this.traffic.forEach((t, i) => {
      if (t.dir === 1) t.s = sameFrac[i % sameFrac.length] * L;
      else t.s = oppFrac[i % oppFrac.length] * L;
    });
  }

  // ------------------------------------------------------------------ TRAFFIC
  private buildTraffic() {
    const rnd = mulberry32(7301);
    const carColors = [0xbfc7cc, 0x5d6975, 0xb7402e, 0x2a5a7a, 0xd9c9a5, 0x3e8a73, 0x8c8f96];
    const specs: { dir: 1 | -1; speed: number; kind: 'car' | 'van' | 'truck' | 'bus' }[] = [
      { dir: 1, speed: 13.8, kind: 'van' }, { dir: 1, speed: 13.8, kind: 'car' }, { dir: 1, speed: 13.8, kind: 'truck' }, { dir: 1, speed: 13.8, kind: 'car' },
      { dir: -1, speed: 16.5, kind: 'car' }, { dir: -1, speed: 15.2, kind: 'truck' }, { dir: -1, speed: 17.2, kind: 'car' }, { dir: -1, speed: 14.8, kind: 'van' },
      { dir: -1, speed: 16.0, kind: 'bus' }, { dir: -1, speed: 17.6, kind: 'car' },
    ];
    const flags = [0xa62c26, 0x1c6a8a, 0xb98a2a, 0x22624d];
    specs.forEach((sp, i) => {
      let g: THREE.Group, radius = 1.0, label = '小客车';
      if (sp.kind === 'car') { g = this.createTrafficCar(carColors[i % carColors.length], 'car'); radius = 1.05; }
      else if (sp.kind === 'van') { g = this.createTrafficCar(0xe6e1d6, 'van'); radius = 1.22; label = '厢式货车'; }
      else if (sp.kind === 'truck') { g = this.createTrafficTruck(i % 2 ? 0x2f6e8e : 0x9b3c2f, i % 3 === 0); radius = 1.65; label = '货运卡车'; }
      else { g = this.createTrafficBus(0xe9dcc3, flags[i % flags.length]); radius = 1.45; label = '长途大巴'; }
      this.trafficRoot.add(g);
      this.traffic.push({ group: g, s: 0, dir: sp.dir, speed: sp.speed, lane: sp.dir === 1 ? LANE_CENTER : -LANE_CENTER, radius, cooldown: 0, label });
    });
    this.resetTrafficPositions();
    void rnd;
  }

  private createTrafficCar(color: number, kind: 'car' | 'van') {
    const g = new THREE.Group();
    const paint = new THREE.MeshStandardMaterial({ color, roughness: 0.32, metalness: 0.55, envMapIntensity: 0.9 });
    const glass = new THREE.MeshStandardMaterial({ color: 0x0c1822, roughness: 0.1, metalness: 0.7, envMapIntensity: 1.2 });
    const dark = new THREE.MeshStandardMaterial({ color: 0x14171a, roughness: 0.85 });
    const isVan = kind === 'van';
    const L = isVan ? 5.2 : 4.3, W = isVan ? 2.0 : 1.82;
    const body = new THREE.Mesh(new RoundedBoxGeometry(W, isVan ? 1.35 : 0.66, L, 3, 0.18), paint);
    body.position.y = isVan ? 0.92 : 0.62;
    body.castShadow = true; g.add(body);
    if (isVan) {
      const cab = new THREE.Mesh(new RoundedBoxGeometry(W - 0.06, 0.38, 1.25, 2, 0.14), paint);
      cab.position.set(0, 1.68, 1.35); g.add(cab);
      const ws = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.24, 0.55), glass);
      ws.position.set(0, 1.55, 2.05); ws.rotation.x = -0.42; g.add(ws);
      for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.46), glass); sw.position.set(s * (W / 2 + 0.002), 1.6, 1.5); sw.rotation.y = s * Math.PI / 2; g.add(sw); }
    } else {
      const cabin = new THREE.Mesh(new RoundedBoxGeometry(W - 0.28, 0.52, 2.1, 3, 0.16), paint);
      cabin.position.set(0, 1.06, -0.15); g.add(cabin);
      const wsF = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.42, 0.62), glass); wsF.position.set(0, 1.08, 0.92); wsF.rotation.x = -0.92; g.add(wsF);
      const wsR = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.42, 0.54), glass); wsR.position.set(0, 1.08, -1.2); wsR.rotation.x = 0.95; wsR.rotation.y = Math.PI; g.add(wsR);
      for (const s of [-1, 1]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.4), glass); sw.position.set(s * (W / 2 - 0.105), 1.08, -0.18); sw.rotation.y = s * Math.PI / 2; g.add(sw); }
    }
    // lights
    const head = new THREE.MeshStandardMaterial({ color: 0xfff1cf, emissive: 0xffe1a0, emissiveIntensity: 2.1 });
    const tail = new THREE.MeshStandardMaterial({ color: 0xff3a24, emissive: 0xff2212, emissiveIntensity: 1.8 });
    for (const s of [-1, 1]) {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.14, 0.05), head); hl.position.set(s * (W / 2 - 0.32), isVan ? 1.0 : 0.7, L / 2 + 0.015); g.add(hl);
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.12, 0.05), tail); tl.position.set(s * (W / 2 - 0.3), isVan ? 1.0 : 0.7, -L / 2 - 0.015); tl.rotation.y = Math.PI; g.add(tl);
    }
    // wheels
    const wheelGeo = new THREE.CylinderGeometry(isVan ? 0.37 : 0.33, isVan ? 0.37 : 0.33, 0.24, 14);
    wheelGeo.rotateZ(Math.PI / 2);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      const w = new THREE.Mesh(wheelGeo, dark);
      w.position.set(sx * (W / 2 - 0.08), isVan ? 0.37 : 0.33, sz * (L / 2 - (isVan ? 1.0 : 0.82)));
      g.add(w);
    }
    return g;
  }

  private createTrafficTruck(cabColor: number, boxColor: boolean) {
    const g = new THREE.Group();
    const paint = new THREE.MeshStandardMaterial({ color: cabColor, roughness: 0.38, metalness: 0.45, envMapIntensity: 0.8 });
    const boxMat = new THREE.MeshStandardMaterial({ color: boxColor ? 0xe4dfd2 : 0xc9ced2, roughness: 0.6, metalness: 0.1 });
    const glass = new THREE.MeshStandardMaterial({ color: 0x0c1822, roughness: 0.1, metalness: 0.7 });
    const dark = new THREE.MeshStandardMaterial({ color: 0x17191c, roughness: 0.85 });
    const cab = new THREE.Mesh(new RoundedBoxGeometry(2.35, 2.5, 2.25, 3, 0.16), paint);
    cab.position.set(0, 1.95, 3.0); cab.castShadow = true; g.add(cab);
    const ws = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.9), glass); ws.position.set(0, 2.45, 4.14); ws.rotation.x = -0.18; g.add(ws);
    const bumper = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.4, 0.25), dark); bumper.position.set(0, 0.9, 4.06); g.add(bumper);
    const cargo = new THREE.Mesh(new RoundedBoxGeometry(2.5, 2.75, 7.4, 2, 0.05), boxMat);
    cargo.position.set(0, 2.3, -1.15); cargo.castShadow = true; g.add(cargo);
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(2.52, 0.32, 7.42), new THREE.MeshStandardMaterial({ color: 0xd86a2c, roughness: 0.5 }));
    stripe.position.set(0, 1.5, -1.15); g.add(stripe);
    const chassis = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.35, 7.8), dark); chassis.position.set(0, 0.85, 0); g.add(chassis);
    const head = new THREE.MeshStandardMaterial({ color: 0xfff1cf, emissive: 0xffe1a0, emissiveIntensity: 2.2 });
    const tail = new THREE.MeshStandardMaterial({ color: 0xff3a24, emissive: 0xff2212, emissiveIntensity: 2.0 });
    for (const s of [-1, 1]) {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.2, 0.06), head); hl.position.set(s * 0.86, 1.06, 4.13); g.add(hl);
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.14, 0.06), tail); tl.position.set(s * 0.9, 1.05, -4.88); tl.rotation.y = Math.PI; g.add(tl);
    }
    const wheelGeo = new THREE.CylinderGeometry(0.5, 0.5, 0.5, 16); wheelGeo.rotateZ(Math.PI / 2);
    for (const sx of [-1, 1]) for (const z of [3.0, -2.0, -3.05, -4.05]) {
      const w = new THREE.Mesh(wheelGeo, dark); w.position.set(sx * 1.08, 0.5, z); g.add(w);
    }
    return g;
  }

  private createTrafficBus(bodyColor: number, stripeColor: number) {
    const g = new THREE.Group();
    const paint = new THREE.MeshStandardMaterial({ color: bodyColor, roughness: 0.38, metalness: 0.35 });
    const stripe = new THREE.MeshStandardMaterial({ color: stripeColor, roughness: 0.4, metalness: 0.3 });
    const glass = new THREE.MeshStandardMaterial({ color: 0x0c1822, roughness: 0.12, metalness: 0.7, envMapIntensity: 1.1 });
    const dark = new THREE.MeshStandardMaterial({ color: 0x15181b, roughness: 0.85 });
    const body = new THREE.Mesh(new RoundedBoxGeometry(2.5, 3.0, 10.0, 3, 0.22), paint);
    body.position.y = 1.95; body.castShadow = true; g.add(body);
    const band = new THREE.Mesh(new THREE.BoxGeometry(2.53, 0.42, 10.02), stripe); band.position.y = 1.15; g.add(band);
    const windowTex = canvasTexture(1024, 160, (ctx) => {
      ctx.fillStyle = '#0e1b25'; ctx.fillRect(0, 0, 1024, 160);
      for (let i = 0; i < 8; i++) { ctx.fillStyle = '#244b63'; ctx.fillRect(i * 128 + 8, 12, 108, 136); ctx.fillStyle = 'rgba(255,220,160,0.20)'; ctx.fillRect(i * 128 + 78, 12, 38, 136); }
    }, { anisotropy: 8 });
    const wm = new THREE.MeshStandardMaterial({ map: windowTex, roughness: 0.15, metalness: 0.6 });
    for (const s of [-1, 1]) {
      const win = new THREE.Mesh(new THREE.PlaneGeometry(9.0, 1.1), wm);
      win.position.set(s * 1.256, 2.5, -0.1); win.rotation.y = s * Math.PI / 2; g.add(win);
    }
    const front = new THREE.Mesh(new THREE.PlaneGeometry(2.15, 1.0), wm); front.position.set(0, 2.35, 5.01); front.rotation.y = 0; g.add(front);
    const head = new THREE.MeshStandardMaterial({ color: 0xfff1cf, emissive: 0xffe1a0, emissiveIntensity: 2.0 });
    const tail = new THREE.MeshStandardMaterial({ color: 0xff3a24, emissive: 0xff2212, emissiveIntensity: 1.9 });
    for (const s of [-1, 1]) {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.44, 0.18, 0.06), head); hl.position.set(s * 0.86, 1.0, 5.02); g.add(hl);
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.16, 0.06), tail); tl.position.set(s * 0.9, 1.05, -5.02); tl.rotation.y = Math.PI; g.add(tl);
    }
    const wheelGeo = new THREE.CylinderGeometry(0.48, 0.48, 0.42, 16); wheelGeo.rotateZ(Math.PI / 2);
    for (const sx of [-1, 1]) for (const z of [3.3, -3.2]) {
      const w = new THREE.Mesh(wheelGeo, dark); w.position.set(sx * 1.08, 0.48, z); g.add(w);
    }
    return g;
  }

  // ------------------------------------------------------------------ VISUALS
  private syncVisuals(dt: number, _step: number) {
    const st = this.state;
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const baseY = terrainHeight(st.x, st.z) + 0.24;
    // tiny engine idle shiver; keeps the truck alive on the menu screen
    const idle = 0.0045 * Math.sin(this.time * 36) * (0.35 + st.throttle * 0.65);
    this.visual.root.position.set(st.x, baseY + idle, st.z);
    this.visual.root.rotation.set(st.pitch, st.theta, st.roll, 'YXZ');
    // wheels: spin + front steering
    for (const w of this.visual.wheels) {
      w.spinner.rotation.x += (st.v * dt) / w.radius;
      if (w.steer) w.holder.rotation.y = -st.steer;
    }
    for (const w of this.visual.trailerWheels) w.spinner.rotation.x += (st.v * dt) / w.radius;
    // trailer hangs from the fifth wheel
    const hx = st.x + F.x * HITCH_Z, hz = st.z + F.z * HITCH_Z;
    const ftx = Math.sin(st.trailerTheta), ftz = Math.cos(st.trailerTheta);
    void ftx; void ftz;
    this.visual.trailer.position.set(hx, baseY + this.visual.hitchHeight + idle * 0.7, hz);
    this.visual.trailer.rotation.set(st.pitch * 0.35, st.trailerTheta, st.roll * 0.55, 'YXZ');
    const fp = this.cameraMode === 'first' && !this.hubMode;
    for (const g of this.visual.glass) g.visible = !fp;
    this.visual.steeringWheel.rotation.z = st.steer * 8.5;
  }

  private updateTraffic(dt: number) {
    const L = this.route.length;
    for (const t of this.traffic) {
      t.s += t.dir * t.speed * dt;
      if (t.dir === 1 && t.s > L - 14) t.s = 16;
      if (t.dir === -1 && t.s < 14) t.s = L - 16;
      if (t.cooldown > 0) t.cooldown -= dt;
      const f = this.route.frameAt(t.s);
      const x = f.point.x + f.normal.x * t.lane, z = f.point.z + f.normal.z * t.lane;
      t.group.position.set(x, terrainHeight(f.point.x, f.point.z) + 0.245, z);
      t.group.rotation.y = t.dir === 1 ? f.theta : f.theta + Math.PI;
    }
  }

  private updateCamera(dt: number) {
    const st = this.state;
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const R = new THREE.Vector3(-Math.cos(st.theta), 0, Math.sin(st.theta));
    const baseY = terrainHeight(st.x, st.z) + 0.24;
    const pos = new THREE.Vector3(st.x, baseY, st.z);
    const speedNorm = clamp(Math.abs(st.v) / MAX_FORWARD, 0, 1);
    if (this.cameraMode === 'first') {
      // driver's eye inside the cab: LHD seat on the left (+X local), looking over the dash
      const eye = pos.clone().addScaledVector(R, -0.58).addScaledVector(F, 1.72);
      eye.y = baseY + 2.76;
      const vib = 0.0022 + speedNorm * 0.0028 + (st.offRoad ? 0.012 * speedNorm : 0);
      eye.x += Math.sin(this.time * 47) * vib;
      eye.y += Math.sin(this.time * 53 + 1.2) * vib * 0.9 + Math.abs(st.v) * 0.00018 * Math.sin(this.time * 31);
      if (st.shake > 0.001) {
        const sh = st.shake;
        eye.x += Math.sin(this.time * 73) * sh * 0.14;
        eye.y += Math.sin(this.time * 97) * sh * 0.1;
        st.shake = Math.max(0, st.shake - dt * 2.8);
      }
      this.camera.position.copy(eye);
      this.camera.up.set(0, 1, 0);
      const target = eye.clone().addScaledVector(F, 30);
      target.y = baseY + 2.36 - st.pitch * 8;
      this.camera.lookAt(target);
      this.camera.rotateZ(-st.roll * 0.62);
      this.camera.fov = damp(this.camera.fov, 67 + speedNorm * 4.5, 6, dt);
      this.camera.updateProjectionMatrix();
      this.camInit = false;
      return;
    }
    let desiredPos: THREE.Vector3, look: THREE.Vector3;
    if (this.cameraMode === 'chase') {
      desiredPos = pos.clone().addScaledVector(F, -2.45 + speedNorm * 0.2).addScaledVector(R, -st.steerInput * 0.35);
      desiredPos.y += 7.35 + speedNorm * 0.25;
      look = pos.clone().addScaledVector(F, 12.5);
      look.y += 1.0;
    } else {
      desiredPos = pos.clone().addScaledVector(F, -7.2).addScaledVector(R, 5.4);
      desiredPos.y += 4.0;
      look = pos.clone().addScaledVector(F, 4.2);
      look.y += 2.15;
    }
    if (st.shake > 0.001) {
      const s = st.shake;
      desiredPos.x += Math.sin(this.time * 73) * s * 0.32;
      desiredPos.y += Math.sin(this.time * 97) * s * 0.24;
      look.x += Math.sin(this.time * 59) * s * 0.16;
      st.shake = Math.max(0, st.shake - dt * 2.8);
    }
    if (!this.camInit) {
      this.camPos.copy(desiredPos); this.camLook.copy(look); this.camInit = true;
    }
    this.camPos.lerp(desiredPos, 1 - Math.exp(-3.8 * dt));
    this.camLook.lerp(look, 1 - Math.exp(-5.2 * dt));
    this.camera.position.copy(this.camPos);
    this.camera.lookAt(this.camLook);
    const fovTarget = this.cameraMode === 'chase' ? 58 + speedNorm * 6.0 : 46;
    this.camera.fov = damp(this.camera.fov, fovTarget, 3.0, dt);
    this.camera.updateProjectionMatrix();
  }

  private updateHubCamera(dt: number) {
    const st = this.state;
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const R = new THREE.Vector3(-Math.cos(st.theta), 0, Math.sin(st.theta));
    const baseY = terrainHeight(st.x, st.z) + 0.24;
    const pos = new THREE.Vector3(st.x, baseY, st.z);
    const a = 0.52 + 0.22 * Math.sin(this.hubTime * 0.085);
    const radius = 12.6 + Math.sin(this.hubTime * 0.06) * 0.7;
    const desiredPos = pos.clone().addScaledVector(F, Math.cos(a) * radius).addScaledVector(R, Math.sin(a) * radius);
    desiredPos.y += 3.1 + Math.sin(this.hubTime * 0.07) * 0.25;
    const look = pos.clone().addScaledVector(F, 0.9);
    look.y += 2.05;
    if (!this.hubCamInit) {
      this.camera.position.copy(desiredPos);
      this.hubCamInit = true;
      this.camera.fov = 42;
    } else {
      this.camera.position.lerp(desiredPos, 1 - Math.exp(-2.2 * dt));
      this.camera.fov = damp(this.camera.fov, 42, 3.0, dt);
    }
    this.camera.lookAt(look);
    this.camera.updateProjectionMatrix();
  }

  private hubCamInit = false;

  private updateEnvironment(dt: number, time: number) {
    const st = this.state;
    const focus = new THREE.Vector3(st.x, terrainHeight(st.x, st.z) + 1.5, st.z);
    this.sky.update(dt, time, time, this.camera, focus);
    const sea = this.scene.getObjectByName('sea') as THREE.Mesh | undefined;
    const seaMat = sea?.userData.seaMat as THREE.ShaderMaterial | undefined;
    if (seaMat) seaMat.uniforms.uTime.value = time;
    for (const r of this.rotors) r.group.rotation.z += r.speed * dt;
    if (this.dropRing) {
      const pulse = 1 + Math.sin(time * 3.1) * 0.055;
      this.dropRing.scale.setScalar(pulse);
      (this.dropRing.material as THREE.MeshBasicMaterial).opacity = 0.7 + Math.sin(time * 3.1) * 0.18;
      const bm = this.dropBeam.material as THREE.MeshBasicMaterial;
      bm.opacity = 0.09 + Math.sin(time * 2.3) * 0.03;
    }
  }

  // ------------------------------------------------------------------ MAIN LOOP
  update(dt: number, _elapsed: number, time: number) {
    this.time = time;
    const step = Math.min(Math.max(dt, 0), 0.045);
    if (this.hubMode) {
      this.hubTime += step;
      this.syncVisuals(step, step);
      this.updateHubCamera(Math.max(step, 0.0001));
      this.updateEnvironment(step, time);
      return;
    }
    const st = this.state;
    if (!this.finished) {
      this.simulate(step, time);
    }
    this.syncVisuals(step, step);
    if (!this.finished) this.updateTraffic(step);
    this.updateCamera(Math.max(step, 0.0001));
    this.updateEnvironment(step, time);
    if (!this.finished) {
      this.updateAudio();
      this.pushHud();
    }
  }

  private simulate(dt: number, time: number) {
    const st = this.state;
    if (dt <= 0) return;
    st.elapsed += dt;
    const hitCooldown = (st as any).damageCooldown as number;
    (st as any).damageCooldown = Math.max(0, hitCooldown - dt);
    const canDrive = st.fuel > 0;
    const throttle = canDrive && this.input.down('KeyW', 'ArrowUp') ? 1 : 0;
    const brakeDown = this.input.down('KeyS', 'ArrowDown');
    const steerInput = (this.input.down('KeyD', 'ArrowRight') ? 1 : 0) - (this.input.down('KeyA', 'ArrowLeft') ? 1 : 0);
    const handbrake = this.input.down('Space');
    st.throttle = damp(st.throttle, throttle, 6, dt);
    let longAccel = 0;
    if (throttle > 0) {
      if (st.v < -0.3) { st.v = Math.min(0, st.v + 9.5 * dt); longAccel = 9.5; }
      else {
        const ratio = clamp(st.v / MAX_FORWARD, 0, 1);
        const a = 3.15 * (1 - 0.62 * Math.pow(ratio, 1.35));
        st.v += a * throttle * dt;
        longAccel = a * throttle;
      }
    }
    if (brakeDown) {
      if (st.v > 0.4) { st.v = Math.max(0, st.v - 8.8 * dt); longAccel = -8.8; }
      else if (canDrive) {
        const ratio = clamp(-st.v / MAX_REVERSE, 0, 1);
        const a = 2.3 * (1 - 0.7 * ratio);
        st.v -= a * dt;
        longAccel = -a;
      }
    }
    if (throttle === 0 && !brakeDown && !handbrake) {
      const f = 0.38 + 0.018 * Math.abs(st.v);
      if (Math.abs(st.v) <= f * dt) { st.v = 0; longAccel = 0; }
      else { const sgn = Math.sign(st.v); st.v -= sgn * f * dt; longAccel = -sgn * f; }
    }
    if (handbrake) {
      const dec = 11 * dt;
      if (Math.abs(st.v) <= dec) st.v = 0; else st.v -= Math.sign(st.v) * dec;
      longAccel = -Math.sign(st.v || 1) * 11;
    }
    st.v -= st.v * Math.abs(st.v) * 0.00065 * dt;
    st.v = clamp(st.v, -MAX_REVERSE, MAX_FORWARD);
    if (st.fuel <= 0 && throttle === 0 && Math.abs(st.v) < 0.6) { st.v = 0; }

    // steering (speed sensitive, arcade-heavy)
    const kmh = Math.abs(st.v) * 3.6;
    const maxSteer = clamp(0.62 / (1 + 4.2 * Math.pow(Math.max(kmh, 0.01) / 36, 1.55)), 0.036, 0.62);
    st.steer = damp(st.steer, steerInput * maxSteer, steerInput === 0 ? 7.5 : 5.5, dt);
    st.steerInput = damp(st.steerInput, steerInput, 5.0, dt);
    const yawRate = -(st.v / WHEELBASE) * Math.tan(st.steer);
    st.theta += yawRate * dt;

    // trailer kinematics
    const diff = wrapAngle(st.theta - st.trailerTheta);
    if (Math.abs(diff) > 0.92) {
      st.trailerTheta = wrapAngle(st.theta - Math.sign(diff) * 0.92);
    } else {
      st.trailerTheta += (st.v / TRAILER_WB) * Math.sin(diff) * dt;
      const d2 = wrapAngle(st.theta - st.trailerTheta);
      if (Math.abs(d2) > 1.0) st.trailerTheta = wrapAngle(st.theta - Math.sign(d2) * 1.0);
    }

    // integrate
    const fx = Math.sin(st.theta), fz = Math.cos(st.theta);
    st.x += st.v * fx * dt;
    st.z += st.v * fz * dt;

    // road constraint
    let nr = this.route.nearest(st.x, st.z, st.hint, 50);
    st.hint = nr.index;
    const L = this.route.length;
    if (nr.s < 8 || nr.s > L - 8) {
      const cs = clamp(nr.s, 8, L - 8);
      const p = this.route.offsetPoint(cs, clamp(nr.lateral, -4.85, 4.85));
      st.x = p.x; st.z = p.z; st.v *= -0.15;
      nr = this.route.nearest(st.x, st.z, nr.index, 20);
    }
    const shouldClamp = nr.s > 8 && nr.s < L - 8;
    let lateral = nr.lateral;
    if (shouldClamp && Math.abs(lateral) > 4.9) {
      const sign = Math.sign(lateral);
      const over = Math.abs(lateral) - 4.9;
      st.x -= nr.normal.x * sign * over;
      st.z -= nr.normal.z * sign * over;
      lateral = sign * 4.9;
      if (Math.abs(st.v) > 3.5) {
        st.v *= 0.72; st.shake = Math.max(st.shake, 0.55);
        if (((st as any).damageCooldown as number) <= 0) {
          this.applyDamage(4, '擦挂护栏，注意保持车道');
        }
      } else st.v *= 0.9;
      nr = this.route.nearest(st.x, st.z, nr.index, 10);
    }
    st.s = nr.s; st.lateral = lateral;
    st.offRoad = Math.abs(lateral) > 3.95;
    if (st.offRoad) {
      st.v *= Math.exp(-0.5 * dt);
      st.shake = Math.max(st.shake, 0.08 + Math.abs(st.v) * 0.006);
    }
    st.roll = damp(st.roll, -st.steerInput * clamp(st.v / 14, -1, 1) * 0.052, 5.5, dt);
    st.pitch = damp(st.pitch, clamp(-longAccel * 0.0052, -0.03, 0.035), 4.5, dt);

    // fuel + gauges
    if (canDrive) {
      st.fuel = Math.max(0, st.fuel - (0.00018 + st.throttle * 0.00062 + (Math.abs(st.v) / MAX_FORWARD) * 0.00022) * dt);
    }
    const bands = [0, 8, 16, 26, 37, 48, 60, 72, 84];
    let gi = 0;
    const kmhAbs = Math.abs(st.v) * 3.6;
    for (let i = 0; i < bands.length - 1; i++) if (kmhAbs >= bands[i]) gi = i;
    const lo = bands[gi], hi = bands[gi + 1] ?? 88;
    if (Math.abs(st.v) > 0.35) {
      const frac = clamp((kmhAbs - lo) / (hi - lo), 0, 1);
      st.rpmNorm = clamp(0.24 + 0.62 * frac + st.throttle * (st.v > 0 ? 0.08 : 0.16), 0, 1);
      st.gear = st.v < -0.3 ? 'R' : 'D' + (gi + 1);
    } else {
      st.rpmNorm = damp(st.rpmNorm, 0.18 + st.throttle * 0.42, 4, dt);
      st.gear = Math.abs(st.v) > 0.08 ? (st.v < 0 ? 'R' : 'D1') : 'N';
    }

    this.checkTrafficCollisions();

    // destination bay
    const inBay = Math.abs(st.s - this.dropS) <= 6.8 && Math.abs(st.lateral - 1.88) <= 1.42;
    st.atBay = inBay;
    st.canInteract = inBay && Math.abs(st.v) < 0.85 && !this.finished;
    if (st.atBay && Math.abs(st.v) < 2.2 && !this.arrivalShown) {
      this.arrivalShown = true;
    }
    if (!this.halfwayShown && st.s > this.dropS * 0.5) {
      this.halfwayShown = true;
      this.hooks.onToast({ text: '行程过半 · 山色渐深', sub: '不急，按自己的节奏稳稳开', kind: 'info', duration: 3000 });
    }
    if (!this.arrivalShown && st.s > this.dropS - 150) {
      this.arrivalShown = true;
      this.hooks.onToast({ text: '接近云岭镇', sub: '前方 150 m 右侧为配送中心卸货区 · 请提前减速靠右', kind: 'gold', duration: 3800 });
    }
    if (st.fuel <= 0 && !(st as any).noFuelShown) {
      (st as any).noFuelShown = true;
      this.hooks.onToast({ text: '燃油偏低', sub: '靠边停稳歇一会儿，按下「重新出发」即可满油上路', kind: 'warn', duration: 3000 });
      this.audio?.setSfx('warn');
    }
    void time;
  }

  private checkTrafficCollisions() {
    const st = this.state;
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const FT = new THREE.Vector3(Math.sin(st.trailerTheta), 0, Math.cos(st.trailerTheta));
    const H = new THREE.Vector3(st.x + F.x * HITCH_Z, 0, st.z + F.z * HITCH_Z);
    const playerPts: [number, number, number][] = [
      [st.x + F.x * 1.9, st.z + F.z * 1.9, 1.3],
      [st.x - F.x * 1.2, st.z - F.z * 1.2, 1.32],
      [H.x - FT.x * 2.3, H.z - FT.z * 2.3, 1.42],
      [H.x - FT.x * 5.6, H.z - FT.z * 5.6, 1.42],
      [H.x - FT.x * 8.9, H.z - FT.z * 8.9, 1.42],
      [H.x - FT.x * 11.3, H.z - FT.z * 11.3, 1.38],
    ];
    for (const t of this.traffic) {
      if (t.cooldown > 0) continue;
      const isBig = t.label === '货运卡车' || t.label === '长途大巴';
      const isVan = t.label === '厢式货车';
      const halfLen = t.label === '货运卡车' ? 3.4 : t.label === '长途大巴' ? 3.2 : isVan ? 1.5 : 1.2;
      const tr = isBig ? 1.48 : 1.06;
      const offsets = isBig ? [-halfLen, 0, halfLen] : [-halfLen, halfLen];
      let hit = false;
      for (const off of offsets) {
        const f = this.route.frameAt(clamp(t.s + t.dir * off, 1, this.route.length - 1));
        const vx = f.point.x + f.normal.x * t.lane, vz = f.point.z + f.normal.z * t.lane;
        for (const [px, pz, pr] of playerPts) {
          const dx = px - vx, dz = pz - vz;
          const rr = pr + tr;
          if (dx * dx + dz * dz < rr * rr) { hit = true; break; }
        }
        if (hit) break;
      }
      if (!hit) continue;
      t.cooldown = 2.8;
      const impact = Math.abs(st.v) + 2;
      st.v *= 0.55;
      st.shake = Math.max(st.shake, 0.85);
      if (((st as any).damageCooldown as number) <= 0) {
        this.applyDamage(isBig ? 12 : 8, `与${t.label}发生剐蹭，减速慢行`);
        // nudge the truck gently back toward its lane
        const nr = this.route.nearest(st.x, st.z, st.hint, 50);
        const sign = Math.sign(nr.lateral - LANE_CENTER) || 1;
        st.x -= nr.normal.x * sign * 0.35;
        st.z -= nr.normal.z * sign * 0.35;
      }
      void impact;
      if (this.finished) break;
    }
  }

  private applyDamage(amount: number, message: string) {
    const st = this.state;
    if (this.finished) return;
    st.damage = Math.min(100, st.damage + amount);
    (st as any).hits = ((st as any).hits as number) + 1;
    (st as any).damageCooldown = 0.9;
    st.shake = Math.max(st.shake, 0.5);
    this.hooks.onFlash('damage');
    this.hooks.onCue('warn');
    this.hooks.onToast({ text: message, sub: `车况 ${Math.max(0, 100 - Math.round(st.damage))}%`, kind: 'warn', duration: 2400 });
  }

  private failRun(title: string, subtitle: string) {
    if (this.finished) return;
    this.finished = true;
    this.state.v = 0; this.state.throttle = 0; this.state.canInteract = false;
    this.hooks.onFinish(this.buildResult(false, title, subtitle));
  }

  private completeDelivery() {
    if (this.finished) return;
    this.finished = true;
    this.state.v = 0; this.state.throttle = 0; this.state.canInteract = false; this.state.canInteract = false;
    this.input.clear();
    this.dropRing.visible = false;
    this.dropBeam.visible = false;
    this.hooks.onCue('complete');
    this.hooks.onFlash('good');
    this.audio?.setSfx('complete');
    this.hooks.onFinish(this.buildResult(true));
  }

  private buildResult(success: boolean, failTitle = '运输中断', failSubtitle = '本次冷链专线未能完成。'): RunResult {
    const st = this.state;
    const health = Math.max(0, 100 - Math.round(st.damage));
    const distKm = Math.max(0.01, (st.s - START_S) * this.route.spacing / 1000);
    const avg = st.elapsed > 0 ? (distKm / (st.elapsed / 3600)) : 0;
    const stats = [
      { label: '用时', value: formatTime(st.elapsed) },
      { label: '平均时速', value: `${Math.round(avg)} km/h` },
      { label: '送达里程', value: `${distKm.toFixed(2)} km` },
      { label: '车况', value: `${health}%` },
    ];
    if (!success) {
      return { mode: 'truck', success: false, title: failTitle, subtitle: failSubtitle, grade: '—', payout: 0, stats, tone: 'warn' };
    }
    const hits = ((st as any).hits as number) ?? 0;
    const grade = hits === 0 ? 'S' : hits <= 2 ? 'A' : hits <= 5 ? 'B' : 'C';
    const bonus = grade === 'S' ? 520 : grade === 'A' ? 320 : grade === 'B' ? 160 : 40;
    const payout = 1680 + Math.round(health * 4) + bonus;
    const titles: Record<string, [string, string]> = {
      S: ['丝滑抵达', '不疾不徐，冷链专线 SH-0427 稳稳签收。'],
      A: ['从容送达', '一路安然，云岭的暮色刚好落在车窗上。'],
      B: ['平安抵达', '有点小插曲也无妨，货物完整送到了。'],
      C: ['总算到啦', '磕磕碰碰的一程，辛苦了，歇一歇再出发。'],
    };
    const [title, subtitle] = titles[grade];
    return { mode: 'truck', success: true, title, subtitle, grade, payout, stats, tone: 'gold' };
  }

  private interact() {
    if (this.finished || this.hubMode) return;
    if (this.state.canInteract) this.completeDelivery();
  }

  handleKey(code: string) {
    if (this.hubMode) return;
    if (code === 'KeyC') {
      const order: CameraMode[] = ['chase', 'close', 'first'];
      this.cameraMode = order[(order.indexOf(this.cameraMode) + 1) % order.length];
      this.camInit = false;
      const names: Record<CameraMode, string> = { chase: '第三人称 · 追尾', close: '第三人称 · 侧后近景', first: '第一人称 · 驾驶室' };
      this.hooks.onToast({ text: names[this.cameraMode], kind: 'info', duration: 1400 });
    } else if (code === 'KeyH') {
      this.audio?.horn('truck');
    } else if (code === 'KeyE' || code === 'Enter') {
      this.interact();
    }
  }

  private updateAudio() {
    const st = this.state;
    this.audio?.updateTruck(st.rpmNorm, st.throttle, Math.abs(st.v) * 3.6, st.offRoad && Math.abs(st.v) > 0.5);
  }

  private pushHud() {
    const st = this.state;
    const health = Math.max(0, 100 - st.damage);
    const remaining = Math.max(0, this.dropS - st.s);
    const speedKmh = Math.abs(st.v) * 3.6;
    let objective: string, hint: string;
    const inBay = st.atBay;
    if (inBay && st.canInteract) {
      objective = '已停稳 · 等待卸货'; hint = '按 E 靠台卸货，完成本次冷链专线';
    } else if (inBay) {
      objective = '在泊位内停稳车辆'; hint = '轻点 S 刹车停稳，再按 E 卸货';
    } else if (remaining <= 150) {
      objective = '驶入右前方卸货区'; hint = '地面金色光圈为泊位 · 打右方向靠边减速停车';
    } else {
      objective = '沿山海干线前往云岭镇';
      hint = st.offRoad ? '回到车道中央 · 路肩颠簸且会拖慢车速' : '靠右行驶 · 留意前方慢车与对向车流';
    }
    if (st.fuel <= 0) { objective = '燃油耗尽'; hint = '本程已无法继续'; }
    const progress = clamp(st.s / this.dropS, 0, 1);
    this.hooks.onHud({
      mode: 'truck', speed: Math.round(speedKmh), maxSpeed: 80, unit: 'km/h', gear: st.gear, rpm: st.rpmNorm, elapsed: st.elapsed,
      chapter: '公路篇 · 第 01 程', missionTitle: '冷链专线 SH-0427',
      routeFrom: '海港冷链仓', routeTo: '云岭配送中心',
      objective, progress, progressLabel: `${Math.round(progress * 100)}% · ${(remaining / 1000).toFixed(2)} km 剩余`,
      hint, canInteract: st.canInteract,
      meters: [
        { label: '燃油', value: st.fuel, text: `${Math.round(st.fuel * 100)}%`, color: '#f2b14b' },
        { label: '车况', value: health / 100, text: `${Math.round(health)}%`, color: health > 50 ? '#5fd6a2' : '#ff6755' },
      ],
      map: {
        outline: this.mapOutline,
        player: this.normalizeMap(st.x, st.z),
        heading: st.theta,
        marks: this.mapMarks.map((m) => ({ ...m, done: false })),
      },
      cameraName: this.cameraMode === 'chase' ? '第三人称 · 追尾' : this.cameraMode === 'close' ? '第三人称 · 侧后近景' : '第一人称 · 驾驶室',
      firstPerson: this.cameraMode === 'first',
    });
  }

  dispose() {
    this.sky.dispose();
    this.input.clear();
  }
}
