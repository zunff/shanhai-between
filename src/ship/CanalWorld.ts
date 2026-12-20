import * as THREE from 'three';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { Input } from '../core/input';
import { SkySystem, SHIP_SKY } from '../core/sky';
import {
  createCobbleTexture, createCorrugatedTexture, createFoamTexture, createGlowTexture, createStoneTexture, createWoodTexture,
} from '../core/textures';
import type { GameAudio } from '../core/audio';
import type { GameHooks, GameWorld, HudState, MapMark, ModeId, RunResult } from '../core/types';
import { clamp, damp, formatTime, lerp, mulberry32, Polyline, smoothstep, valueNoise2, wrapAngle } from '../core/utils';
import { buildBridges, type BridgeSpec } from './bridges';
import { createCanalBoatVisual, type BoatVisual } from './model';
import { buildCanalTown, type TownHandle } from './town';

const K = (Math.PI * 2) / 230;
const CANAL_START_Z = 70;
const CANAL_END_Z = -650;
const QUAY_Y = 2.02;
const BOAT_HALF_LEN = 11.25;
const MAX_SHIP_SPEED = 6.9; // m/s ≈ 24.8 km/h — a relaxed cruise, never a crawl
const START_S = 18;

function canalX(z: number) {
  return 26 * Math.sin((z - CANAL_START_Z) * K);
}

type CameraMode = 'follow' | 'high' | 'first';

const WATER_SHADER = {
  name: 'CanalWaterShader',
  uniforms: {
    color: { value: null as THREE.Color | null },
    tDiffuse: { value: null as THREE.Texture | null },
    textureMatrix: { value: null as THREE.Matrix4 | null },
    uTime: { value: 0 },
    uDeep: { value: new THREE.Color('#062c39') },
    uShallow: { value: new THREE.Color('#0e5961') },
    uSunColor: { value: new THREE.Color('#ffe3ad') },
    uFogColor: { value: new THREE.Color('#d3ddcb') },
    uSunDir: { value: new THREE.Vector3(0.62, 0.4, -0.42) },
  },
  vertexShader: /* glsl */ `
    uniform mat4 textureMatrix;
    varying vec4 vUv;
    varying vec3 vWorldPos;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      vUv = textureMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float uTime;
    uniform vec3 color;
    uniform vec3 uDeep;
    uniform vec3 uShallow;
    uniform vec3 uSunColor;
    uniform vec3 uSunDir;
    uniform vec3 uFogColor;
    varying vec4 vUv;
    varying vec3 vWorldPos;
    float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float noise(vec2 p) {
      vec2 i = floor(p), f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
    }
    void main() {
      vec2 uv = vUv.xy / vUv.w;
      vec2 p = vWorldPos.xz;
      float t = uTime;
      vec2 rip = vec2(noise(p * 1.7 + vec2(t * 0.24, 0.0)), noise(p * 1.7 + vec2(4.1, t * 0.21))) - 0.5;
      vec2 off = vec2(
        sin(p.y * 1.15 + p.x * 0.32 + t * 1.2) + 0.5 * sin(p.y * 2.6 - p.x * 0.8 + t * 1.75),
        sin(p.x * 1.05 + p.y * 0.28 - t * 1.0) + 0.5 * sin((p.x + p.y) * 2.0 + t * 1.45)
      );
      off = off * 0.0018 + rip * 0.0034;
      vec3 refl = texture2D(tDiffuse, clamp(uv + off, vec2(0.002), vec2(0.998))).rgb;
      vec3 V = normalize(cameraPosition - vWorldPos);
      float fres = pow(1.0 - clamp(V.y, 0.0, 1.0), 3.0);
      float reflMix = clamp(0.065 + fres * 0.84, 0.0, 0.93);
      vec3 base = mix(uDeep, uShallow, 0.42 + 0.3 * sin(p.x * 0.31 + p.y * 0.16 + t * 0.35) + 0.12 * sin(p.y * 0.7 - p.x * 0.2 - t * 0.5));
      base = mix(base, color, 0.05);
      vec3 col = mix(base, refl, reflMix);
      col += refl * fres * 0.14;
      vec3 N = normalize(vec3((rip.x + off.x * 9.0) * 1.1, 1.0, (rip.y + off.y * 9.0) * 1.1));
      float spec = pow(max(dot(reflect(-normalize(uSunDir), N), V), 0.0), 230.0);
      float broad = pow(max(dot(reflect(-normalize(uSunDir), N), V), 0.0), 16.0);
      col += uSunColor * (spec * 1.0 + broad * 0.045);
      float dist = length(cameraPosition - vWorldPos);
      float fogF = 1.0 - exp(-pow(dist * 0.00155, 2.0));
      col = mix(col, uFogColor, fogF * 0.85);
      gl_FragColor = vec4(col, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
  `,
};

interface TrailSample {
  x: number; z: number; age: number; life: number; width: number; strength: number;
}

export class CanalWorld implements GameWorld {
  readonly mode: ModeId = 'ship';
  readonly scene = new THREE.Scene();
  readonly camera: THREE.PerspectiveCamera;
  hubMode = true;
  private renderer: THREE.WebGLRenderer;
  private hooks: GameHooks;
  private input: Input;
  private audio: GameAudio | null;
  private sky: SkySystem;
  private route!: Polyline;
  private L = 0;
  private bridges: BridgeSpec[] = [];
  private dockS = 0;
  private town!: TownHandle;
  private boat!: BoatVisual;
  private water!: Reflector;
  private wakeMesh!: THREE.Mesh;
  private wakeMat!: THREE.ShaderMaterial;
  private wakePos!: THREE.BufferAttribute;
  private wakeAlpha!: THREE.BufferAttribute;
  private wakeUv!: THREE.BufferAttribute;
  private trail: TrailSample[] = [];
  private wakeTimer = 0;
  private wakeMax = 56;
  private foam!: THREE.Sprite[];
  private foamTex: THREE.Texture;
  private dockRing!: THREE.Mesh;
  private dockBeam!: THREE.Mesh;
  private mapOutline: [number, number][] = [];
  private mapMarks: MapMark[] = [];
  private mapMinX = 0; private mapMaxX = 1; private mapMinZ = 0; private mapMaxZ = 1;
  private cameraMode: CameraMode = 'follow';
  private camPos = new THREE.Vector3();
  private camLook = new THREE.Vector3();
  private camInit = false;
  private hubCamInit = false;
  private hubTime = 0;
  private time = 0;
  private finished = false;
  private cruiseOn = false;
  private startToastShown = false;
  private allBridgesToastShown = false;
  private nearBridgeHintShown = 0;
  private townStart = 34;
  private clock = 0;
  private lastRoll = 0;
  private lastPitch = 0;

  private st = {
    x: 0, z: 0, theta: 0, vLong: 0, vLat: 0, yawRate: 0, steerVis: 0, throttle: 0,
    s: START_S, lateral: 0, hint: 0, prevS: START_S, elapsed: 0, hits: 0, damage: 0,
    shake: 0, heave: 0, rollW: 0, pitchW: 0, passed: [false, false, false], atDock: false,
    canInteract: false, scraping: false, scrapeCooldown: 0, rpmNorm: 0.2, gear: 'N',
    longAccel: 0, wakeStrength: 0,
  };

  constructor(renderer: THREE.WebGLRenderer, hooks: GameHooks, input: Input, audio: GameAudio | null = null) {
    this.renderer = renderer;
    this.hooks = hooks;
    this.input = input;
    this.audio = audio;
    this.camera = new THREE.PerspectiveCamera(54, 16 / 9, 0.3, 2400);
    this.camera.position.set(6, 8, 80);
    this.buildRoute();
    this.sky = new SkySystem(renderer, this.scene, SHIP_SKY);
    this.buildTerrain();
    this.buildQuay();
    this.buildWater();
    this.dockS = this.L - 22;
    const defs: { id: string; name: string; sub: string; z: number; opening: number; archRise: number; type: BridgeSpec['type'] }[] = [
      { id: 'tongji', name: '通济桥', sub: 'TONGJI STONE ARCH', z: -45, opening: 7.35, archRise: 5.85, type: 'stone' },
      { id: 'gallery', name: '烟雨廊桥', sub: 'YANYU GALLERY BRIDGE', z: -275, opening: 6.85, archRise: 5.80, type: 'gallery' },
      { id: 'hongqiao', name: '虹桥', sub: 'RED ARCH FOOTBRIDGE', z: -505, opening: 7.85, archRise: 0, type: 'arch' },
    ];
    this.bridges = defs.map((d) => ({ ...d, s: this.route.nearest(0, d.z).s }));
    const br = buildBridges({ route: this.route, scene: this.scene, halfWidth: (s) => this.hw(s), bridges: this.bridges, dockS: this.dockS });
    this.dockRing = br.dockRing; this.dockBeam = br.dockBeam;
    this.townStart = 34;
    this.town = buildCanalTown({
      route: this.route, scene: this.scene, halfWidth: (s) => this.hw(s), bridgeS: this.bridges.map((b) => b.s),
      dockS: this.dockS, townStart: this.townStart, townEnd: this.L - 12, baseUrl: import.meta.env.BASE_URL,
    });
    this.boat = createCanalBoatVisual();
    this.scene.add(this.boat.root);
    this.foamTex = createFoamTexture();
    this.buildWake();
    this.buildFoam();
    this.buildMap();
    this.resetState(this.bridges[0].s - 28);
    this.hubMode = true;
    this.wakeMesh.visible = false;
  }

  // ------------------------------------------------------------------ ROUTE / WORLD
  private buildRoute() {
    const pts: THREE.Vector3[] = [];
    for (let z = CANAL_START_Z; z >= CANAL_END_Z; z -= 9) pts.push(new THREE.Vector3(canalX(z), 0, z));
    const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal', 0.5);
    this.route = Polyline.fromCurve(curve, 840);
    this.L = this.route.length;
    this.mapMinX = this.route.minX; this.mapMaxX = this.route.maxX;
    this.mapMinZ = this.route.minZ; this.mapMaxZ = this.route.maxZ;
  }

  private hw(s: number) {
    const L = this.L;
    return 11.25
      + 3.5 * Math.exp(-Math.pow((s - 20) / 24, 2))
      + 4.6 * Math.exp(-Math.pow((s - (L - 20)) / 30, 2))
      + 0.8 * Math.exp(-Math.pow((s - 0.52 * L) / 65, 2))
      + 0.22 * Math.sin(s * 0.052 + 0.5);
  }

  private buildTerrain() {
    const W = 340, D = 800, SX = 130, SZ = 250;
    const cx = 0, cz = -280;
    const geo = new THREE.PlaneGeometry(W, D, SX, SZ);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position as THREE.BufferAttribute;
    const colors = new Float32Array(pos.count * 3);
    const cTrench = new THREE.Color('#263c39'), cStreet = new THREE.Color('#a09a8b'), cCourt = new THREE.Color('#8d8b80'), cGrass = new THREE.Color('#7c8d62'), cGrass2 = new THREE.Color('#98a074'), cDark = new THREE.Color('#586e54');
    const tmp = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i) + cx, z = pos.getZ(i) + cz;
      const nr = this.route.nearest(x, z);
      const hw = this.hw(clamp(nr.s, 0, this.L));
      const d = Math.abs(nr.lateral);
      const valid = nr.s > 0.5 && nr.s < this.L - 0.5;
      const inside = valid && d < hw + 0.9;
      pos.setY(i, inside ? -3.0 : QUAY_Y);
      const n1 = valueNoise2(x * 0.06 + 4.1, z * 0.06 + 2.2);
      const n2 = valueNoise2(x * 0.17 + 11, z * 0.17 + 5);
      if (inside) tmp.copy(cTrench);
      else if (valid && d < hw + 5.4) tmp.copy(cStreet).lerp(cCourt, smoothstep(0.3, 0.8, n1));
      else tmp.copy(cGrass).lerp(cGrass2, smoothstep(0.35, 0.8, n1)).lerp(cDark, smoothstep(0.55, 0.9, n2) * 0.55);
      tmp.offsetHSL(0, 0, (n2 - 0.5) * 0.035);
      colors[i * 3] = tmp.r; colors[i * 3 + 1] = tmp.g; colors[i * 3 + 2] = tmp.b;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0.0, envMapIntensity: 0.3 }));
    mesh.position.set(cx, 0, cz);
    mesh.receiveShadow = true; mesh.name = 'canal-ground';
    this.scene.add(mesh);
    // far ground skirt below everything to catch any edge views
    const skirt = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1800), new THREE.MeshStandardMaterial({ color: 0x7e8d6d, roughness: 1 }));
    skirt.rotation.x = -Math.PI / 2; skirt.position.set(0, -3.4, -300); skirt.receiveShadow = false; this.scene.add(skirt);
  }

  private buildQuay() {
    const L = this.L;
    const stoneTex = createStoneTexture(['#7d8078', '#8d8d82', '#6c736b', '#99978a', '#5f6a61'], true);
    stoneTex.repeat.set(1, 1);
    const wallMat = new THREE.MeshStandardMaterial({ map: stoneTex, roughness: 0.92, metalness: 0, side: THREE.DoubleSide, envMapIntensity: 0.35 });
    const cobbleTex = createCobbleTexture();
    cobbleTex.repeat.set(1, 1);
    const capMat = new THREE.MeshStandardMaterial({ map: cobbleTex, color: 0xc9c0ab, roughness: 0.9, metalness: 0 });
    const trimMat = new THREE.MeshStandardMaterial({ color: 0xa7a393, roughness: 0.86 });
    const step = 2.0;
    const n = Math.floor(L / step);
    const wallPos: number[] = [], wallUv: number[] = [], wallIdx: number[] = [];
    const capPos: number[] = [], capUv: number[] = [], capIdx: number[] = [];
    const trimPos: number[] = [], trimIdx: number[] = [];
    for (const side of [-1, 1]) {
      const base = wallPos.length / 3;
      for (let i = 0; i <= n; i++) {
        const s = Math.min(L, i * step);
        const f: any = this.route.frameAt(s);
        const hw = this.hw(s);
        const inner = side * hw;
        const outer = side * (hw + 1.95);
        const nx = f.normal.x, nz = f.normal.z, px = f.point.x, pz = f.point.z;
        // wall face
        wallPos.push(px + nx * inner, -3.04, pz + nz * inner, px + nx * inner, QUAY_Y + 0.06, pz + nz * inner);
        wallUv.push(s * 0.2, 0, s * 0.2, 1.0);
        // cap
        capPos.push(px + nx * inner, QUAY_Y + 0.07, pz + nz * inner, px + nx * outer, QUAY_Y + 0.07, pz + nz * outer);
        capUv.push(0, s * 0.42, 1.15, s * 0.42);
        // trim strip at top inner edge (vertical lip)
        trimPos.push(px + nx * inner, QUAY_Y + 0.06, pz + nz * inner, px + nx * inner - nx * side * 0.02, QUAY_Y + 0.24, pz + nz * inner - nz * side * 0.02);
        if (i < n) {
          const a = base + i * 2;
          wallIdx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
          capIdx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
        }
      }
    }
    const mk = (pos: number[], idx: number[], uv: number[] | null) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setIndex(idx); g.computeVertexNormals(); return g;
    };
    const wall = new THREE.Mesh(mk(wallPos, wallIdx, wallUv), wallMat); wall.receiveShadow = true; this.scene.add(wall);
    const cap = new THREE.Mesh(mk(capPos, capIdx, capUv), capMat); cap.receiveShadow = true; this.scene.add(cap);
    const trim = new THREE.Mesh(mk(trimPos, trimIdx, null), trimMat); trim.material = new THREE.MeshStandardMaterial({ color: 0x9a9789, roughness: 0.86, side: THREE.DoubleSide }); this.scene.add(trim);

    // timber edge railing along the quay (interrupted at bridges)
    const railMat = new THREE.MeshStandardMaterial({ color: 0x4c3221, roughness: 0.72, side: THREE.DoubleSide });
    const postMat = new THREE.MeshStandardMaterial({ color: 0x3b281b, roughness: 0.76 });
    const bridgeS = this.bridges.map((b) => b.s);
    const isBridgeGap = (s: number) => bridgeS.some((bs) => Math.abs(s - bs) < 4.7);
    for (const side of [-1, 1]) {
      for (const [y0, y1, w] of [[QUAY_Y + 0.74, QUAY_Y + 0.84, 0.085], [QUAY_Y + 0.36, QUAY_Y + 0.44, 0.065]] as const) {
        let runStart = -1;
        for (let i = 0; i <= n + 1; i++) {
          const s = i * step;
          const gap = i > n || isBridgeGap(s);
          if (gap) {
            if (runStart >= 0 && s - step - runStart >= 4) {
              this.buildRailRibbon(side, runStart, Math.min(L, s - step), y0, y1, w, railMat);
            }
            runStart = -1;
          } else if (runStart < 0) runStart = s;
        }
      }
      // posts
      const posts: number[] = [];
      for (let s = 2; s < L - 2; s += 3.2) if (!isBridgeGap(s)) posts.push(s);
      const inst = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.055, 0.07, 0.98, 6), postMat, posts.length);
      const dm = new THREE.Object3D();
      posts.forEach((s, i) => {
        const f: any = this.route.frameAt(s);
        const lat = side * (this.hw(s) + 0.48);
        dm.position.set(f.point.x + f.normal.x * lat, QUAY_Y + 0.5, f.point.z + f.normal.z * lat);
        dm.rotation.set(0, 0, 0); dm.scale.set(1, 1, 1); dm.updateMatrix(); inst.setMatrixAt(i, dm.matrix);
      });
      inst.castShadow = true; inst.receiveShadow = true; this.scene.add(inst);
    }
  }

  private buildRailRibbon(side: number, s0: number, s1: number, y0: number, y1: number, width: number, mat: THREE.Material) {
    const step = 2.0;
    const positions: number[] = [], indices: number[] = [];
    let count = 0;
    for (let s = s0; s <= s1 + 0.01; s += step) {
      const cs = Math.min(s, s1);
      const f: any = this.route.frameAt(cs);
      const lat = side * (this.hw(cs) + 0.48);
      const cx = f.point.x + f.normal.x * lat, cz = f.point.z + f.normal.z * lat;
      const tx = f.tangent.x * width / 2, tz = f.tangent.z * width / 2;
      positions.push(cx - tx, y0, cz - tz, cx - tx, y1, cz - tz, cx + tx, y0, cz + tz, cx + tx, y1, cz + tz);
      if (count > 0) { const a = (count - 1) * 4, b = count * 4; indices.push(a, a + 1, b, a + 1, b + 1, b, a + 2, b + 2, a + 3, a + 3, b + 2, b + 3); }
      count++;
      if (cs >= s1 - 0.005) break;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3)); g.setIndex(indices); g.computeVertexNormals();
    this.scene.add(new THREE.Mesh(g, mat));
  }

  private buildWater() {
    const geo = new THREE.PlaneGeometry(900, 1250);
    const shader = {
      ...WATER_SHADER,
      uniforms: THREE.UniformsUtils.clone(WATER_SHADER.uniforms as any),
    };
    (shader.uniforms.uSunDir.value as THREE.Vector3).copy(this.sky.sunDir);
    const water = new Reflector(geo, {
      clipBias: 0.003, textureWidth: 1024, textureHeight: 1024, color: 0x889999,
      shader: shader as any, multisample: 0,
    } as any);
    water.rotation.x = -Math.PI / 2;
    water.position.set(0, 0.0, -270);
    water.name = 'canal-water';
    this.water = water;
    this.scene.add(water);
  }

  // ------------------------------------------------------------------ WAKE / FOAM
  private buildWake() {
    const geo = new THREE.BufferGeometry();
    const positions = new Float32Array(this.wakeMax * 2 * 3);
    const alphas = new Float32Array(this.wakeMax * 2);
    const uvs = new Float32Array(this.wakeMax * 2 * 2);
    const idx: number[] = [];
    for (let i = 0; i < this.wakeMax - 1; i++) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    this.wakePos = new THREE.BufferAttribute(positions, 3).setUsage(THREE.DynamicDrawUsage);
    this.wakeAlpha = new THREE.BufferAttribute(alphas, 1).setUsage(THREE.DynamicDrawUsage);
    this.wakeUv = new THREE.BufferAttribute(uvs, 2).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('position', this.wakePos);
    geo.setAttribute('aAlpha', this.wakeAlpha);
    geo.setAttribute('uv', this.wakeUv);
    geo.setIndex(idx);
    geo.setDrawRange(0, 0);
    this.wakeMat = new THREE.ShaderMaterial({
      uniforms: { uTime: { value: 0 } },
      vertexShader: /* glsl */ `
        attribute float aAlpha;
        varying float vAlpha; varying vec2 vUv;
        void main() { vAlpha = aAlpha; vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
      `,
      fragmentShader: /* glsl */ `
        uniform float uTime; varying float vAlpha; varying vec2 vUv;
        float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
        float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }
        void main() {
          float edge = smoothstep(0.0, 0.3, vUv.x) * smoothstep(1.0, 0.7, vUv.x);
          float n = noise(vUv * vec2(11.0, 5.0) + vec2(0.0, uTime * 0.35)) * 0.65 + noise(vUv * vec2(27.0, 9.0) - vec2(0.0, uTime * 0.22)) * 0.35;
          float foam = smoothstep(0.32, 0.72, n + (0.5 - abs(vUv.x - 0.5)) * 0.25);
          float a = vAlpha * edge * (0.35 + foam * 0.75);
          if (a < 0.008) discard;
          gl_FragColor = vec4(mix(vec3(0.78, 0.9, 0.92), vec3(1.0), foam), a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }
      `,
      transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: true,
    });
    this.wakeMesh = new THREE.Mesh(geo, this.wakeMat);
    this.wakeMesh.frustumCulled = false;
    this.wakeMesh.renderOrder = 8;
    this.scene.add(this.wakeMesh);
  }

  private buildFoam() {
    this.foam = [];
    for (let i = 0; i < 4; i++) {
      const mat = new THREE.SpriteMaterial({ map: this.foamTex, color: 0xf2fbff, transparent: true, opacity: 0, depthWrite: false });
      const sp = new THREE.Sprite(mat);
      sp.scale.set(4, 3, 1);
      this.scene.add(sp);
      this.foam.push(sp);
    }
  }

  private updateWake(dt: number, time: number) {
    const st = this.st;
    const speedNorm = clamp(Math.abs(st.vLong) / MAX_SHIP_SPEED, 0, 1);
    st.wakeStrength = damp(st.wakeStrength, speedNorm, 2.0, dt);
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    if (this.hubMode) { this.wakeMesh.visible = false; this.foam.forEach((f) => ((f.material as THREE.SpriteMaterial).opacity = 0)); return; }
    this.wakeMesh.visible = true;
    this.wakeTimer -= dt;
    if (st.wakeStrength > 0.07 && this.wakeTimer <= 0 && this.wakeMax > 4) {
      this.wakeTimer = 0.085;
      this.trail.push({
        x: st.x - F.x * (BOAT_HALF_LEN - 0.8), z: st.z - F.z * (BOAT_HALF_LEN - 0.8), age: 0, life: 5.5,
        width: 1.25 + speedNorm * 0.6, strength: Math.min(1, st.wakeStrength * 1.25),
      });
      if (this.trail.length > this.wakeMax - 1) this.trail.shift();
    }
    for (const t of this.trail) t.age += dt;
    this.trail = this.trail.filter((t) => t.age < t.life);
    const n = this.trail.length;
    const pos = this.wakePos.array as Float32Array, al = this.wakeAlpha.array as Float32Array, uv = this.wakeUv.array as Float32Array;
    for (let i = 0; i < n; i++) {
      const t = this.trail[i];
      const prev = this.trail[Math.max(0, i - 1)], next = this.trail[Math.min(n - 1, i + 1)];
      let dx = next.x - prev.x, dz = next.z - prev.z;
      const dl = Math.hypot(dx, dz) || 1; dx /= dl; dz /= dl;
      const px = -dz, pz = dx;
      const ageN = t.age / t.life;
      const halfW = t.width * (1 + ageN * 2.2);
      const fade = (1 - ageN) * (1 - ageN) * 0.52 * t.strength;
      const o = i * 6;
      pos[o] = t.x - px * halfW; pos[o + 1] = 0.045; pos[o + 2] = t.z - pz * halfW;
      pos[o + 3] = t.x + px * halfW; pos[o + 4] = 0.045; pos[o + 5] = t.z + pz * halfW;
      al[i * 2] = fade; al[i * 2 + 1] = fade;
      const u = i * 4;
      uv[u] = 0; uv[u + 1] = ageN * 5.0; uv[u + 2] = 1; uv[u + 3] = ageN * 5.0;
    }
    this.wakePos.needsUpdate = true; this.wakeAlpha.needsUpdate = true; this.wakeUv.needsUpdate = true;
    (this.wakeMesh.geometry as THREE.BufferGeometry).setDrawRange(0, Math.max(0, (n - 1) * 6));
    this.wakeMat.uniforms.uTime.value = time;
    // bow/stern foam sprites
    const strength = st.wakeStrength;
    this.foam.forEach((sp, i) => {
      const mat = sp.material as THREE.SpriteMaterial;
      const side = i % 2 === 0 ? -1 : 1;
      const F2 = F, R = new THREE.Vector3(-Math.cos(st.theta), 0, Math.sin(st.theta));
      if (i < 2) {
        // bow waves on either side of the stem
        const fwd = BOAT_HALF_LEN - 1.3 - (i === 0 ? 0 : 0.8);
        sp.position.set(st.x + F2.x * fwd + R.x * side * 1.15, 0.1 + Math.sin(time * 4 + i) * 0.03, st.z + F2.z * fwd + R.z * side * 1.15);
        const sc = (2.2 + strength * 3.2) * (1 + 0.07 * Math.sin(time * 5 + i * 2.2));
        sp.scale.set(sc * 1.3, sc * 0.55, 1);
        mat.opacity = strength * 0.62;
        mat.rotation = side * 0.55 + Math.sin(time * 2 + i) * 0.06;
      } else {
        // churn right behind the stern
        const back = BOAT_HALF_LEN - 0.6 + (i - 2) * 1.2;
        sp.position.set(st.x - F2.x * back + R.x * (i === 2 ? -0.5 : 0.5), 0.08, st.z - F2.z * back + R.z * (i === 2 ? -0.5 : 0.5));
        const sc = (3.0 + strength * 3.8) * (1 + 0.08 * Math.sin(time * 4.2 + i));
        sp.scale.set(sc * 1.45, sc * 0.62, 1);
        mat.opacity = strength * 0.5;
        mat.rotation = Math.sin(time * 1.5 + i) * 0.15;
      }
    });
  }

  // ------------------------------------------------------------------ MAP
  private buildMap() {
    const pad = 0.08;
    for (let i = 0; i <= 160; i++) {
      const p = this.route.points[Math.min(this.route.points.length - 1, Math.floor((i / 160) * (this.route.points.length - 1)))];
      this.mapOutline.push([(p.x - this.mapMinX) / (this.mapMaxX - this.mapMinX) * (1 - pad * 2) + pad, (p.z - this.mapMinZ) / (this.mapMaxZ - this.mapMinZ) * (1 - pad * 2) + pad]);
    }
    this.refreshMapMarks();
  }

  private refreshMapMarks() {
    const pad = 0.08;
    const toMap = (x: number, z: number): [number, number] => [(x - this.mapMinX) / (this.mapMaxX - this.mapMinX) * (1 - pad * 2) + pad, (z - this.mapMinZ) / (this.mapMaxZ - this.mapMinZ) * (1 - pad * 2) + pad];
    const marks: MapMark[] = this.bridges.map((b, i) => {
      const f: any = this.route.frameAt(b.s);
      const [mx, my] = toMap(f.point.x, f.point.z);
      return { x: mx, y: my, kind: 'bridge', label: b.name, done: this.st.passed[i] };
    });
    const df: any = this.route.frameAt(this.dockS);
    const [dx, dy] = toMap(df.point.x, df.point.z);
    marks.push({ x: dx, y: dy, kind: 'dock', label: '枫桥码头', done: this.finished });
    this.mapMarks = marks;
  }

  // ------------------------------------------------------------------ STATE
  private resetState(startS: number) {
    const f: any = this.route.frameAt(startS);
    const st = this.st;
    st.x = f.point.x; st.z = f.point.z; st.theta = f.theta;
    st.vLong = 0; st.vLat = 0; st.yawRate = 0; st.steerVis = 0; st.throttle = 0;
    st.s = startS; st.lateral = 0; st.prevS = startS; st.hint = Math.round(startS / this.route.spacing);
    st.elapsed = 0; st.hits = 0; st.damage = 0; st.shake = 0; st.heave = 0; st.rollW = 0; st.pitchW = 0;
    st.passed = [false, false, false]; st.atDock = false; st.canInteract = false;
    st.scraping = false; st.scrapeCooldown = 0; st.rpmNorm = 0.2; st.gear = 'N'; st.longAccel = 0; st.wakeStrength = 0;
    this.finished = false; this.cruiseOn = false; this.trail = []; this.wakeTimer = 0; this.wakeStrengthReset();
    this.camInit = false; this.hubCamInit = false; this.allBridgesToastShown = false; this.nearBridgeHintShown = 0;
    this.dockRing.visible = true; this.dockBeam.visible = true;
    this.refreshMapMarks();
    if (!this.hubMode) this.syncBoat(0, 0);
  }
  private wakeStrengthReset() { this.st.wakeStrength = 0; }

  start() {
    this.hubMode = false;
    this.cameraMode = 'follow';
    this.resetState(START_S);
    this.clock = 0;
    this.audio?.setMode('ship');
    if (!this.startToastShown) {
      this.startToastShown = true;
      const km = ((this.dockS - START_S) * this.route.spacing / 1000).toFixed(2);
      this.hooks.onToast({ text: '枫桥号 · 午后航班解缆', sub: `穿过三座古桥，靠泊枫桥码头 · 全程约 ${km} km`, kind: 'gold', duration: 4300 });
    }
  }

  stop() {
    this.hubMode = true;
    this.cameraMode = 'follow';
    this.input.clear();
    this.resetState(this.bridges[0].s - 28);
    this.wakeMesh.visible = false;
    this.foam.forEach((f) => ((f.material as THREE.SpriteMaterial).opacity = 0));
    this.audio?.setMode('hub');
  }

  reset() { this.start(); }

  // ------------------------------------------------------------------ PHYSICS
  private simulate(dt: number, _time: number) {
    const st = this.st;
    if (dt <= 0) return;
    st.elapsed += dt;
    st.scrapeCooldown = Math.max(0, st.scrapeCooldown - dt);
    let throttle = (this.input.down('KeyW', 'ArrowUp') ? 1 : 0) - (this.input.down('KeyS', 'ArrowDown') ? 1 : 0);
    if (this.cruiseOn) throttle = 0.62;
    st.throttle = damp(st.throttle, throttle, 3.2, dt);
    let thrust = 0;
    if (throttle > 0.05) {
      if (st.vLong < -0.2) st.vLong = Math.min(0, st.vLong + 2.4 * dt);
      else thrust = 1.68 * throttle * (1 - 0.15 * clamp(st.vLong / MAX_SHIP_SPEED, 0, 1));
    } else if (throttle < -0.05) {
      if (st.vLong > 0.35) st.vLong = Math.max(0, st.vLong - 2.6 * dt);
      else thrust = -1.12 * throttle;
    }
    st.vLong += thrust * dt;
    const drag = 0.028 * st.vLong + 0.031 * st.vLong * Math.abs(st.vLong);
    st.vLong -= drag * dt;
    if (Math.abs(throttle) < 0.05) st.vLong *= Math.exp(-0.25 * dt);
    st.vLong = clamp(st.vLong, -2.9, MAX_SHIP_SPEED);
    st.longAccel = damp(st.longAccel, thrust - drag, 3.0, dt);

    const steerInput = (this.input.down('KeyD', 'ArrowRight') ? 1 : 0) - (this.input.down('KeyA', 'ArrowLeft') ? 1 : 0);
    st.steerVis = damp(st.steerVis, steerInput, 2.7, dt);
    const speedFactor = clamp(Math.abs(st.vLong) / 3.1, 0.1, 1);
    const dirSign = st.vLong >= 0 ? 1 : -1;
    const targetYaw = -st.steerVis * 0.245 * speedFactor * dirSign;
    st.yawRate = damp(st.yawRate, targetYaw, 1.35, dt);
    st.theta += st.yawRate * dt;
    st.vLat += st.yawRate * st.vLong * 0.075 * dt;
    st.vLat *= Math.exp(-2.4 * dt);
    st.vLat = clamp(st.vLat, -0.85, 0.85);

    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const R = new THREE.Vector3(-Math.cos(st.theta), 0, Math.sin(st.theta));
    st.x += (F.x * st.vLong + R.x * st.vLat) * dt;
    st.z += (F.z * st.vLong + R.z * st.vLat) * dt;

    // hull points (local x to the right, z forward)
    const hullPts: [number, number][] = [
      [0, 11.1], [1.0, 9.9], [-1.0, 9.9], [2.25, 7.2], [-2.25, 7.2], [2.72, 3.0], [-2.72, 3.0],
      [2.75, -1.0], [-2.75, -1.0], [2.6, -6.0], [-2.6, -6.0], [2.2, -9.3], [-2.2, -9.3], [0, -11.15],
    ];
    const centerNr = this.route.nearest(st.x, st.z, st.hint, 55);
    st.hint = centerNr.index;
    let pushX = 0, pushZ = 0, torque = 0, contact = false;
    for (const [lx, lz] of hullPts) {
      const px = st.x + R.x * lx + F.x * lz;
      const pz = st.z + R.z * lx + F.z * lz;
      const nrp = this.route.nearest(px, pz, st.hint, 28);
      let limit = this.hw(clamp(nrp.s, 0, this.L)) - 0.32;
      for (const b of this.bridges) {
        if (Math.abs(nrp.s - b.s) < 2.65) limit = Math.min(limit, b.opening);
      }
      if (Math.abs(nrp.lateral) > limit) {
        const sign = Math.sign(nrp.lateral);
        const over = Math.abs(nrp.lateral) - limit;
        const fx = -nrp.normal.x * sign, fz = -nrp.normal.z * sign;
        pushX += fx * over; pushZ += fz * over;
        const rx = R.x * lx + F.x * lz, rz = R.z * lx + F.z * lz;
        torque += (rz * fx - rx * fz) * over;
        contact = true;
      }
      if (nrp.s > this.L - 1.2) {
        const over = nrp.s - (this.L - 1.2);
        pushX -= nrp.tangent.x * over; pushZ -= nrp.tangent.z * over; contact = true;
      } else if (nrp.s < 1.0) {
        const over = 1.0 - nrp.s;
        pushX += nrp.tangent.x * over; pushZ += nrp.tangent.z * over; contact = true;
      }
    }
    st.scraping = contact;
    if (contact) {
      const pl = Math.hypot(pushX, pushZ);
      if (pl > 1.2) { pushX *= 1.2 / pl; pushZ *= 1.2 / pl; }
      st.x += pushX; st.z += pushZ;
      st.theta += clamp(torque * 0.016, -0.028, 0.028);
      st.vLong *= Math.exp(-2.6 * dt); st.vLat *= 0.55; st.yawRate *= 0.82;
      st.shake = Math.max(st.shake, 0.3 + Math.min(0.5, Math.abs(st.vLong) * 0.06));
      if (st.scrapeCooldown <= 0 && Math.abs(st.vLong) > 0.12) {
        this.applyBump(4 + Math.min(4, Math.round(Math.abs(st.vLong))), '轻轻擦到了河埠 / 桥墩，稳住舵再走');
      }
    }

    // nearest + bridge crossings
    const nr = this.route.nearest(st.x, st.z, st.hint, 40);
    st.hint = nr.index;
    let s = nr.s;
    // keep the ship inside the end walls
    if (s < 4.5) { s = 4.5; const p = this.route.offsetPoint(s, clamp(nr.lateral, -2, 2)); st.x = p.x; st.z = p.z; }
    if (s > this.L - 2.5) { s = this.L - 2.5; const p = this.route.offsetPoint(s, 0); st.x = p.x; st.z = p.z; }
    st.s = s; st.lateral = nr.lateral;
    for (let i = 0; i < this.bridges.length; i++) {
      const b = this.bridges[i];
      if (!st.passed[i] && st.prevS < b.s && st.s >= b.s) {
        st.passed[i] = true;
        this.hooks.onCue('bridge');
        this.hooks.onFlash('good');
        this.hooks.onToast({ text: `穿过 ${b.name}`, sub: '桥影与灯笼落进水里，继续向前。', kind: 'good', duration: 2800 });
        this.refreshMapMarks();
        if (st.passed.every(Boolean) && !this.allBridgesToastShown) {
          this.allBridgesToastShown = true;
          this.hooks.onToast({ text: '三座古桥都已穿过', sub: '前方就是枫桥码头 · 循着金色光圈靠岸', kind: 'gold', duration: 3800 });
        }
      }
    }
    st.prevS = st.s;
    st.atDock = Math.abs(st.s - this.dockS) <= 10.5 && Math.abs(st.lateral) <= this.hw(this.dockS) - 2.6;
    st.canInteract = st.atDock && Math.abs(st.vLong) < 0.58 && Math.abs(st.vLat) < 0.45 && !this.finished;
    st.rpmNorm = clamp(0.2 + Math.abs(st.throttle) * 0.42 + clamp(Math.abs(st.vLong) / MAX_SHIP_SPEED, 0, 1) * 0.3, 0, 1);
    st.gear = this.cruiseOn ? '定速' : throttle > 0.05 ? '进车' : throttle < -0.05 ? '倒车' : '空挡';
  }

  private applyBump(amount: number, message: string) {
    if (this.finished) return;
    const st = this.st;
    st.hits += 1;
    st.damage = Math.min(100, st.damage + amount);
    st.scrapeCooldown = 1.45;
    this.hooks.onFlash('damage');
    this.hooks.onCue('warn');
    const health = Math.max(0, 100 - st.damage);
    this.hooks.onToast({ text: message, sub: `船体完好 ${health}% · 不赶时间，慢一点也没关系`, kind: 'warn', duration: 2300 });
  }

  // ------------------------------------------------------------------ VISUAL SYNC
  private syncBoat(dt: number, time: number) {
    const st = this.st;
    const speedNorm = clamp(Math.abs(st.vLong) / MAX_SHIP_SPEED, 0, 1);
    const heave = Math.sin(time * 1.25) * 0.055 + Math.sin(time * 2.05 + 1.2) * 0.022 + speedNorm * Math.sin(time * 3.1) * 0.012;
    const rollWave = Math.sin(time * 0.95 + 0.4) * 0.017 + Math.sin(time * 1.7 + 2.0) * 0.007;
    const roll = rollWave - st.steerVis * clamp(st.vLong / 5.5, -1, 1) * 0.052 + st.yawRate * -0.02;
    const pitch = Math.sin(time * 0.85 + 1.7) * 0.011 - st.longAccel * 0.009;
    this.boat.root.position.set(st.x, heave, st.z);
    this.boat.root.rotation.set(pitch, st.theta, roll, 'YXZ');
    this.lastRoll = roll;
    this.lastPitch = pitch;
    this.boat.radar.rotation.y += dt * 2.1;
    this.boat.flag.rotation.y = 0.14 + Math.sin(time * 2.6) * 0.1;
    this.boat.flag.rotation.x = Math.sin(time * 4.1 + 0.7) * 0.06;
    this.boat.helm.rotation.z = st.steerVis * 4.6;
    const fp = this.cameraMode === 'first' && !this.hubMode;
    for (const g of this.boat.glass) g.visible = !fp;
    void wrapAngle; void speedNorm;
  }

  private updateCamera(dt: number) {
    const st = this.st;
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const R = new THREE.Vector3(-Math.cos(st.theta), 0, Math.sin(st.theta));
    const pos = new THREE.Vector3(st.x, 0, st.z);
    const speedNorm = clamp(Math.abs(st.vLong) / MAX_SHIP_SPEED, 0, 1);
    if (this.cameraMode === 'first') {
      // view from the helm inside the wheelhouse, aligned with the swaying boat
      this.boat.root.updateMatrixWorld(true);
      const eye = new THREE.Vector3(0, 4.13, -4.25).applyMatrix4(this.boat.root.matrixWorld);
      const target = new THREE.Vector3(0, 2.55, 28).applyMatrix4(this.boat.root.matrixWorld);
      if (st.shake > 0.002) {
        eye.x += Math.sin(this.time * 57) * st.shake * 0.11;
        eye.y += Math.sin(this.time * 71) * st.shake * 0.08;
        st.shake = Math.max(0, st.shake - dt * 1.9);
      }
      this.camera.position.copy(eye);
      this.camera.up.set(0, 1, 0);
      this.camera.lookAt(target);
      this.camera.rotateZ(this.lastRoll * 0.8 + st.steerVis * 0.012);
      this.camera.fov = damp(this.camera.fov, 66 + speedNorm * 4, 5, dt);
      this.camera.updateProjectionMatrix();
      this.camInit = false;
      return;
    }
    let desired: THREE.Vector3, look: THREE.Vector3, fovTarget: number;
    if (this.cameraMode === 'follow') {
      desired = pos.clone().addScaledVector(F, -(25.5 + speedNorm * 2.5));
      desired.y = 13.9 + speedNorm * 0.5;
      look = pos.clone().addScaledVector(F, 14.5);
      look.y = 0.75;
      fovTarget = 53;
    } else {
      desired = pos.clone().addScaledVector(F, -33);
      desired.y = 24;
      look = pos.clone().addScaledVector(F, 12);
      look.y = 1.0;
      fovTarget = 50;
    }
    if (st.shake > 0.002) {
      desired.x += Math.sin(timeNow(this.time) * 57) * st.shake * 0.28;
      desired.y += Math.sin(timeNow(this.time) * 71) * st.shake * 0.22;
      look.x += Math.sin(timeNow(this.time) * 43) * st.shake * 0.12;
      st.shake = Math.max(0, st.shake - dt * 1.9);
    }
    if (!this.camInit) { this.camPos.copy(desired); this.camLook.copy(look); this.camInit = true; }
    this.camPos.lerp(desired, 1 - Math.exp(-2.3 * dt));
    this.camLook.lerp(look, 1 - Math.exp(-3.6 * dt));
    this.camera.position.copy(this.camPos);
    this.camera.lookAt(this.camLook);
    this.camera.fov = damp(this.camera.fov, fovTarget, 2.2, dt);
    this.camera.updateProjectionMatrix();
  }

  private updateHubCamera(dt: number) {
    const st = this.st;
    const F = new THREE.Vector3(Math.sin(st.theta), 0, Math.cos(st.theta));
    const R = new THREE.Vector3(-Math.cos(st.theta), 0, Math.sin(st.theta));
    const pos = new THREE.Vector3(st.x, 0, st.z);
    const sway = Math.sin(this.hubTime * 0.1);
    const desired = pos.clone().addScaledVector(F, -21.5 - sway * 1.2).addScaledVector(R, 6.2 + sway * 1.6);
    desired.y = 5.1 + Math.sin(this.hubTime * 0.07) * 0.25;
    const look = pos.clone().addScaledVector(F, 17.5 + sway * 2.0);
    look.y = 2.35;
    if (!this.hubCamInit) {
      this.camera.position.copy(desired); this.camera.fov = 47; this.hubCamInit = true;
      this.camPos.copy(desired); this.camLook.copy(look);
    } else {
      this.camera.position.lerp(desired, 1 - Math.exp(-2.0 * dt));
      this.camera.fov = damp(this.camera.fov, 47, 2.5, dt);
    }
    this.camLook.lerp(look, 1 - Math.exp(-3.0 * dt));
    this.camera.lookAt(this.camLook);
    this.camera.updateProjectionMatrix();
  }

  // ------------------------------------------------------------------ ENVIRONMENT
  private updateEnvironment(dt: number, time: number) {
    const st = this.st;
    const focus = new THREE.Vector3(st.x, 1.5, st.z);
    this.sky.update(dt, time, time, this.camera, focus);
    const mat = this.water.material as THREE.ShaderMaterial;
    if (mat.uniforms?.uTime) mat.uniforms.uTime.value = time;
    this.town.update(dt, time);
    const pulse = 1 + Math.sin(time * 2.4) * 0.055;
    this.dockRing.scale.setScalar(pulse);
    (this.dockRing.material as THREE.MeshBasicMaterial).opacity = 0.68 + Math.sin(time * 2.4) * 0.2;
    (this.dockBeam.material as THREE.MeshBasicMaterial).opacity = 0.08 + Math.sin(time * 1.9) * 0.03;
  }

  /** aim the camera at the next bridge or the dock while cruising */
  private updateAudio() {
    const st = this.st;
    this.audio?.updateShip(st.rpmNorm, Math.max(0, st.throttle), Math.abs(st.vLong) * 3.6, st.scraping && Math.abs(st.vLong) > 0.3);
  }

  update(dt: number, _elapsed: number, time: number) {
    this.time = time;
    const step = Math.min(Math.max(dt, 0), 0.045);
    if (this.hubMode) {
      this.hubTime += step;
      this.syncBoat(0, time);
      this.updateHubCamera(Math.max(step, 0.0001));
      this.updateEnvironment(step, time);
      return;
    }
    this.clock += step;
    if (!this.finished) this.simulate(step, time);
    this.syncBoat(step, time);
    this.updateWake(step, time);
    this.updateCamera(Math.max(step, 0.0001));
    this.updateEnvironment(step, time);
    if (!this.finished) {
      this.updateAudio();
      this.pushHud();
    }
  }

  // ------------------------------------------------------------------ HUD / RESULT
  private pushHud() {
    const st = this.st;
    const speedKmh = Math.abs(st.vLong) * 3.6;
    const health = Math.max(0, 100 - st.damage);
    const nextIdx = st.passed.findIndex((p) => !p);
    let objective: string, hint: string;
    if (st.canInteract) {
      objective = '已停稳 · 等待系缆'; hint = '按 E 靠泊，今日航班圆满';
    } else if (st.atDock) {
      objective = '在金色光圈内停稳'; hint = '轻点 S 或松开油门，等船慢下来再按 E';
    } else if (nextIdx >= 0) {
      const b = this.bridges[nextIdx];
      const dist = Math.max(0, b.s - st.s);
      objective = `驶向 ${b.name}`;
      if (dist < 55) hint = '对准桥洞中线，松开一点油门，稳稳穿过去';
      else if (dist < 150) hint = '前方古桥 · 循着灯笼与桥洞慢行';
      else hint = '沿着河道慢行 · 两岸的白墙黛瓦与垂柳都在往后退';
    } else {
      const dist = Math.max(0, this.dockS - st.s);
      objective = '靠泊 枫桥码头';
      hint = dist > 65 ? '湖面尽头有座塔 · 顺着河道继续向前' : '驶入金色光圈，轻点 S 减速停稳';
    }
    if (this.cruiseOn) hint = `定速巡航中 · 用 A / D 掌舵，按 S 或 W 取消 · ${hint}`;
    if (st.scraping) hint = '擦到岸边了 · 往河道中间带一点方向';
    const progress = clamp(st.s / this.dockS, 0, 1);
    const remaining = Math.max(0, this.dockS - st.s);
    const stages = [
      { label: '穿过 通济桥', done: st.passed[0], current: !st.passed[0] },
      { label: '穿过 烟雨廊桥', done: st.passed[1], current: st.passed[0] && !st.passed[1] },
      { label: '穿过 虹桥', done: st.passed[2], current: st.passed[1] && !st.passed[2] },
      { label: '靠泊 枫桥码头', done: this.finished, current: st.passed[2] && !this.finished },
    ];
    const pad = 0.08;
    const nx = (st.x - this.mapMinX) / (this.mapMaxX - this.mapMinX) * (1 - pad * 2) + pad;
    const ny = (st.z - this.mapMinZ) / (this.mapMaxZ - this.mapMinZ) * (1 - pad * 2) + pad;
    this.hooks.onHud({
      mode: 'ship', speed: Math.round(speedKmh), maxSpeed: 28, unit: 'km/h', gear: st.gear, rpm: st.rpmNorm, elapsed: st.elapsed,
      chapter: '运河篇 · 第 01 航', missionTitle: '枫桥号 · 午后航班',
      routeFrom: '柳浪渡口', routeTo: '枫桥码头',
      objective, progress, progressLabel: `${Math.round(progress * 100)}% · ${(remaining / 1000).toFixed(2)} km 剩余`,
      hint, canInteract: st.canInteract, stages,
      meters: [
        { label: '船体', value: health / 100, text: `${Math.round(health)}%`, color: health > 55 ? '#6fd9c2' : '#ff9b6b' },
        { label: '航程', value: progress, text: `${Math.round(progress * 100)}%`, color: '#e8b96a' },
      ],
      map: { outline: this.mapOutline, player: [nx, ny], heading: st.theta, marks: this.mapMarks },
      cameraName: this.cameraMode === 'follow' ? '第三人称 · 追尾' : this.cameraMode === 'high' ? '第三人称 · 高位全景' : '第一人称 · 驾驶舱',
      firstPerson: this.cameraMode === 'first',
    } as HudState);
  }

  private applyCruiseToggle() {
    const st = this.st;
    if (!this.cruiseOn) {
      if (st.vLong < 0.8) {
        this.hooks.onToast({ text: '先把船开起来，再开启定速', kind: 'info', duration: 1800 });
        return;
      }
      this.cruiseOn = true;
      this.hooks.onToast({ text: '定速巡航已开启', sub: '用 A / D 掌舵；按 S 或 W 取消', kind: 'info', duration: 2000 });
    } else {
      this.cruiseOn = false;
      this.hooks.onToast({ text: '定速巡航已关闭', kind: 'info', duration: 1400 });
    }
  }

  handleKey(code: string) {
    if (this.hubMode) return;
    if (this.cruiseOn && (code === 'KeyW' || code === 'KeyS' || code === 'ArrowUp' || code === 'ArrowDown')) {
      this.cruiseOn = false;
      this.hooks.onToast({ text: '定速巡航已关闭', kind: 'info', duration: 1400 });
      return;
    }
    if (code === 'KeyC') {
      const order: CameraMode[] = ['follow', 'high', 'first'];
      this.cameraMode = order[(order.indexOf(this.cameraMode) + 1) % order.length];
      this.camInit = false;
      const names: Record<CameraMode, string> = { follow: '第三人称 · 追尾', high: '第三人称 · 高位全景', first: '第一人称 · 驾驶舱' };
      this.hooks.onToast({ text: names[this.cameraMode], kind: 'info', duration: 1400 });
    } else if (code === 'KeyH') {
      this.audio?.horn('ship');
    } else if (code === 'KeyF') {
      if (!this.finished) this.applyCruiseToggle();
    } else if (code === 'KeyE' || code === 'Enter') {
      if (this.st.canInteract) this.dock();
    }
  }

  private dock() {
    if (this.finished) return;
    this.finished = true;
    const st = this.st;
    st.vLong = 0; st.vLat = 0; st.yawRate = 0; st.throttle = 0; st.canInteract = false; st.atDock = true;
    this.cruiseOn = false;
    this.input.clear();
    this.dockRing.visible = false; this.dockBeam.visible = false;
    this.refreshMapMarks();
    this.hooks.onCue('complete');
    this.hooks.onFlash('good');
    this.audio?.setSfx('complete');
    this.audio?.updateShip(0.2, 0, 0, false);
    this.hooks.onFinish(this.buildResult());
  }

  private buildResult(): RunResult {
    const st = this.st;
    const health = Math.max(0, 100 - st.damage);
    const km = Math.max(0.01, (st.s - START_S) * this.route.spacing / 1000);
    const avg = st.elapsed > 0 ? km / (st.elapsed / 3600) : 0;
    const hits = st.hits;
    const grade = hits === 0 ? 'S' : hits <= 2 ? 'A' : hits <= 5 ? 'B' : 'C';
    const bonus = grade === 'S' ? 420 : grade === 'A' ? 260 : grade === 'B' ? 110 : 0;
    const payout = 1280 + Math.round(health * 4) + bonus;
    const titles: Record<string, [string, string]> = {
      S: ['丝滑靠泊', '不疾不徐，三座古桥与两岸灯火都刚刚好。'],
      A: ['从容抵达', '一路稳稳当当，枫桥码头的晚风正好。'],
      B: ['平安靠岸', '有几次小小擦碰，船身依旧稳稳到家。'],
      C: ['摇摇晃晃到家', '磕磕碰碰也到了，歇一歇，明天再出航。'],
    };
    const [title, subtitle] = titles[grade];
    return {
      mode: 'ship', success: true, title, subtitle, grade, payout, tone: grade === 'S' ? 'teal' : 'gold',
      stats: [
        { label: '用时', value: formatTime(st.elapsed) },
        { label: '平均时速', value: `${avg.toFixed(1)} km/h` },
        { label: '航程', value: `${km.toFixed(2)} km` },
        { label: '船体完好', value: `${health}%` },
      ],
    };
  }

  dispose() {
    this.sky.dispose();
    this.input.clear();
  }
}

function timeNow(t: number) { return t; }
