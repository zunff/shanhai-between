import * as THREE from 'three';

export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smoothstep = (e0: number, e1: number, x: number) => {
  const t = clamp((x - e0) / (e1 - e0), 0, 1);
  return t * t * (3 - 2 * t);
};
export const damp = (current: number, target: number, lambda: number, dt: number) =>
  lerp(current, target, 1 - Math.exp(-lambda * dt));
export const wrapAngle = (a: number) => {
  while (a > Math.PI) a -= Math.PI * 2;
  while (a < -Math.PI) a += Math.PI * 2;
  return a;
};
export const dampAngle = (current: number, target: number, lambda: number, dt: number) =>
  current + wrapAngle(target - current) * (1 - Math.exp(-lambda * dt));
export const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

export function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function hash2(x: number, z: number) {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453123;
  return s - Math.floor(s);
}

/** Smooth value noise in [0,1], used for terrain/palette variation. */
export function valueNoise2(x: number, z: number) {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const u = fx * fx * (3 - 2 * fx);
  const v = fz * fz * (3 - 2 * fz);
  const a = hash2(ix, iz);
  const b = hash2(ix + 1, iz);
  const c = hash2(ix, iz + 1);
  const d = hash2(ix + 1, iz + 1);
  return lerp(lerp(a, b, u), lerp(c, d, u), v);
}

export function formatTime(seconds: number) {
  const s = Math.max(0, Math.floor(seconds));
  const m = Math.floor(s / 60);
  return `${String(m).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}

export function formatMoney(n: number) {
  return '¥ ' + Math.round(n).toLocaleString('en-US');
}

export function makeCanvas(w: number, h: number) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d')!;
  return { canvas, ctx };
}

export interface CanvasTextureOptions {
  repeat?: [number, number];
  srgb?: boolean;
  anisotropy?: number;
  wrap?: boolean;
}

export function canvasTexture(
  w: number,
  h: number,
  draw: (ctx: CanvasRenderingContext2D, canvas: HTMLCanvasElement) => void,
  opts: CanvasTextureOptions = {},
) {
  const { canvas, ctx } = makeCanvas(w, h);
  draw(ctx, canvas);
  const tex = new THREE.CanvasTexture(canvas);
  const srgb = opts.srgb !== false;
  tex.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  if (opts.wrap) {
    tex.wrapS = THREE.RepeatWrapping;
    tex.wrapT = THREE.RepeatWrapping;
  }
  if (opts.repeat) tex.repeat.set(opts.repeat[0], opts.repeat[1]);
  tex.anisotropy = opts.anisotropy ?? 8;
  tex.needsUpdate = true;
  return tex;
}

export function roundedRect(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  r: number,
) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}

export function disposeObject(root: THREE.Object3D) {
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (mesh.geometry) mesh.geometry.dispose();
    const mat = (mesh as any).material as THREE.Material | THREE.Material[] | undefined;
    if (Array.isArray(mat)) mat.forEach((m) => m.dispose());
    else if (mat) mat.dispose();
  });
}

/** Sample a curve as a route polyline with tangents/right-normals and arc-length lookup. */
export class Polyline {
  points: THREE.Vector3[] = [];
  tangents: THREE.Vector3[] = [];
  /** right-hand vector of travel direction: for heading north (0,0,-1) this points +X */
  normals: THREE.Vector3[] = [];
  length = 0;
  spacing = 1;
  minX = 0;
  maxX = 1;
  minZ = 0;
  maxZ = 1;

  static fromCurve(curve: THREE.Curve<THREE.Vector3>, count: number) {
    const pl = new Polyline();
    pl.points = curve.getSpacedPoints(count);
    pl.spacing = curve.getLength() / count;
    pl.length = curve.getLength();
    for (let i = 0; i < pl.points.length; i++) {
      const a = pl.points[Math.max(0, i - 1)];
      const b = pl.points[Math.min(pl.points.length - 1, i + 1)];
      const t = new THREE.Vector3().subVectors(b, a);
      t.y = 0;
      t.normalize();
      pl.tangents.push(t);
      pl.normals.push(new THREE.Vector3(-t.z, 0, t.x));
    }
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    for (const p of pl.points) {
      minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
      minZ = Math.min(minZ, p.z); maxZ = Math.max(maxZ, p.z);
    }
    pl.minX = minX; pl.maxX = maxX; pl.minZ = minZ; pl.maxZ = maxZ;
    return pl;
  }

  indexAt(s: number) {
    const f = clamp(s / this.spacing, 0, this.points.length - 1);
    const i = Math.floor(f);
    return { i: Math.min(i, this.points.length - 2), f: f - i };
  }

  frameAt(s: number, out?: { point: THREE.Vector3; tangent: THREE.Vector3; normal: THREE.Vector3; theta: number }) {
    const { i, f } = this.indexAt(s);
    const a = this.points[i];
    const b = this.points[i + 1] ?? a;
    const ta = this.tangents[i];
    const tb = this.tangents[i + 1] ?? ta;
    const na = this.normals[i];
    const nb = this.normals[i + 1] ?? na;
    const point = out?.point ?? new THREE.Vector3();
    const tangent = out?.tangent ?? new THREE.Vector3();
    const normal = out?.normal ?? new THREE.Vector3();
    point.lerpVectors(a, b, f);
    tangent.lerpVectors(ta, tb, f).normalize();
    normal.lerpVectors(na, nb, f).normalize();
    const result = out ?? { point, tangent, normal, theta: 0 };
    result.theta = Math.atan2(tangent.x, tangent.z);
    return result;
  }

  /** horizontal offset position at arc length s; positive = right side of travel */
  offsetPoint(s: number, lateral: number, target = new THREE.Vector3()) {
    const f = this.frameAt(s);
    return target.copy(f.point).addScaledVector(f.normal, lateral);
  }

  nearest(x: number, z: number, hintIndex?: number, windowSize?: number) {
    let i0 = 0, i1 = this.points.length - 1;
    if (hintIndex !== undefined && windowSize !== undefined) {
      i0 = Math.max(0, hintIndex - windowSize);
      i1 = Math.min(this.points.length - 1, hintIndex + windowSize);
    }
    let best = i0;
    let bestD = Infinity;
    for (let i = i0; i <= i1; i++) {
      const p = this.points[i];
      const dx = p.x - x, dz = p.z - z;
      const d = dx * dx + dz * dz;
      if (d < bestD) { bestD = d; best = i; }
    }
    // refine projection on the two adjacent segments
    const ref = (ia: number, ib: number) => {
      const a = this.points[ia], b = this.points[ib];
      const abx = b.x - a.x, abz = b.z - a.z;
      const len2 = abx * abx + abz * abz || 1e-6;
      const t = clamp(((x - a.x) * abx + (z - a.z) * abz) / len2, 0, 1);
      const px = a.x + abx * t, pz = a.z + abz * t;
      const dx = x - px, dz = z - pz;
      return { d2: dx * dx + dz * dz, px, pz, t, ia, ib };
    };
    const c1 = ref(Math.max(0, best - 1), best);
    const c2 = ref(best, Math.min(this.points.length - 1, best + 1));
    const c = c1.d2 <= c2.d2 ? c1 : c2;
    const s = (c.ia + c.t) * this.spacing;
    const normal = this.tangents[c.ia];
    const lateral = (x - c.px) * -normal.z + (z - c.pz) * normal.x;
    const tangent = this.tangents[c.ia].clone().lerp(this.tangents[c.ib], c.t).normalize();
    return {
      index: best, s, lateral, x: c.px, z: c.pz, tangent,
      normal: new THREE.Vector3(-tangent.z, 0, tangent.x),
    };
  }

  /**
   * Build a ribbon that follows the path between s0..s1, offset laterally, lying on the XZ plane.
   * heightFn / lateralFn allow custom profiles.
   */
  buildRibbon(
    s0: number, s1: number, step: number,
    edges: (s: number) => { left: number; right: number; y: number | ((lateral: number) => number) }[],
    uvScale: [number, number] = [1, 1],
  ) {
    const spans: { s: number }[] = [];
    for (let s = s0; s < s1 - 1e-4; s += step) spans.push({ s });
    spans.push({ s: s1 });
    // edges returns a list of lateral bands for each s; for simplicity same band count each call
    const firstBands = edges(s0);
    const bandCount = firstBands.length;
    const positions: number[] = [];
    const uvs: number[] = [];
    const indices: number[] = [];
    let vertexBase = 0;
    const f: any = { point: new THREE.Vector3(), tangent: new THREE.Vector3(), normal: new THREE.Vector3(), theta: 0 };
    for (let b = 0; b < bandCount; b++) {
      for (let j = 0; j < spans.length; j++) {
        const s = spans[j].s;
        this.frameAt(s, f);
        const bands = edges(s);
        const band = bands[b];
        const dl = band.left, dr = band.right;
        const yl = typeof band.y === 'function' ? band.y(dl) : band.y;
        const yr = typeof band.y === 'function' ? band.y(dr) : band.y;
        positions.push(
          f.point.x + f.normal.x * dl, yl, f.point.z + f.normal.z * dl,
          f.point.x + f.normal.x * dr, yr, f.point.z + f.normal.z * dr,
        );
        uvs.push(0, s * uvScale[1], (dr - dl) * uvScale[0], s * uvScale[1]);
        if (j < spans.length - 1) {
          const a = vertexBase + j * 2, c = a + 1, d = a + 2, e = a + 3;
          indices.push(a, d, c, c, d, e);
        }
      }
      vertexBase += spans.length * 2;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    return geo;
  }
}

/** build a quad mesh from 4 corner points (counter-clockwise when viewed from the front) */
export function makeQuad(a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, material: THREE.Material) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([
    a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z, d.x, d.y, d.z,
  ], 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
  geo.setIndex([0, 1, 2, 0, 2, 3]);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, material);
  return mesh;
}

/** Simple prism roof (ridge along local Z), centered at the bottom plane y=0. */
export function createGableRoofGeometry(width: number, depth: number, rise: number) {
  const shape = new THREE.Shape();
  shape.moveTo(-width / 2, 0);
  shape.lineTo(width / 2, 0);
  shape.lineTo(0, rise);
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, steps: 1 });
  geo.translate(0, 0, -depth / 2);
  return geo;
}
