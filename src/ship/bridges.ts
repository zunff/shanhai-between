import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTexture, createGlowTexture, createStoneTexture } from '../core/textures';
import type { Polyline } from '../core/utils';

export interface BridgeSpec {
  id: string;
  name: string;
  sub: string;
  s: number;
  opening: number;
  archRise: number;
  type: 'stone' | 'gallery' | 'arch';
}

interface Frame { point: THREE.Vector3; tangent: THREE.Vector3; normal: THREE.Vector3; theta: number; }

export interface BridgesContext {
  route: Polyline;
  scene: THREE.Scene;
  halfWidth: (s: number) => number;
  bridges: BridgeSpec[];
  dockS: number;
}

const SKY_Y_TOP = (x: number, spanHalf: number) => 3.12 + 4.92 * Math.cos((Math.PI * x) / (2 * spanHalf));

function makeArchGeometry(opening: number, archRise: number, spanHalf: number, depth: number) {
  const springY = 0.82;
  const shape = new THREE.Shape();
  shape.moveTo(-spanHalf, -1.5);
  shape.lineTo(spanHalf, -1.5);
  shape.lineTo(spanHalf, SKY_Y_TOP(spanHalf, spanHalf));
  const N = 48;
  for (let i = 1; i <= N; i++) {
    const x = spanHalf - (i / N) * 2 * spanHalf;
    shape.lineTo(x, SKY_Y_TOP(x, spanHalf));
  }
  shape.closePath();
  const hole = new THREE.Path();
  hole.moveTo(-opening, 0.16);
  hole.lineTo(-opening, springY);
  const HN = 26;
  for (let i = 1; i <= HN; i++) {
    const a = Math.PI - (i / HN) * Math.PI;
    hole.lineTo(opening * Math.cos(a), springY + archRise * Math.sin(a));
  }
  hole.lineTo(opening, 0.16);
  hole.closePath();
  shape.holes.push(hole);
  const geo = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, steps: 1, curveSegments: 24 });
  geo.translate(0, 0, -depth / 2);
  return geo;
}

function parapetRibbon(x0: number, x1: number, zCenter: number, thickness: number, yBot: (x: number) => number, yTop: (x: number) => number, step = 0.8) {
  const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
  const n = Math.max(2, Math.ceil((x1 - x0) / step));
  const zL = zCenter - thickness / 2, zR = zCenter + thickness / 2;
  // vertices per station: outer-bottom, outer-top, inner-top, inner-bottom
  for (let i = 0; i <= n; i++) {
    const x = x0 + (i / n) * (x1 - x0);
    const yb = yBot(x), yt = yTop(x);
    positions.push(x, yb, zL, x, yt, zL, x, yt, zR, x, yb, zR);
    uvs.push(x * 0.3, 0, x * 0.3, 1, x * 0.3, 1, x * 0.3, 0);
    if (i < n) {
      const a = i * 4, b = a + 4;
      indices.push(a, b, a + 1, a + 1, b, b + 1);       // outer face
      indices.push(a + 2, b + 2, a + 3, a + 3, b + 2, b + 3); // inner face
      indices.push(a + 1, b + 1, a + 2, a + 2, b + 1, b + 2); // top
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

function bridgePlaque(name: string, sub = '') {
  return canvasTexture(512, 192, (ctx) => {
    const g = ctx.createLinearGradient(0, 0, 0, 192);
    g.addColorStop(0, '#1e2b33'); g.addColorStop(1, '#0f191f');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 512, 192);
    ctx.strokeStyle = '#c99a4a'; ctx.lineWidth = 7; ctx.strokeRect(9, 9, 494, 174);
    ctx.strokeStyle = 'rgba(201,154,74,0.4)'; ctx.lineWidth = 2; ctx.strokeRect(19, 19, 474, 154);
    ctx.fillStyle = '#f1d38c'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = `700 ${sub ? 82 : 100}px "KaiTi", "STKaiti", "Microsoft YaHei", serif`;
    ctx.fillText(name, 256, sub ? 80 : 100);
    if (sub) { ctx.fillStyle = '#b8a987'; ctx.font = '600 24px "Georgia", serif'; ctx.fillText(sub, 256, 154); }
  });
}

export function buildBridges(ctx: BridgesContext) {
  const { route, scene, halfWidth, bridges, dockS } = ctx;
  const stoneTex = createStoneTexture(['#8b8d84', '#9a998d', '#7b8077', '#a6a294', '#6e746c'], true);
  stoneTex.repeat.set(0.16, 0.16);
  const stoneMat = new THREE.MeshStandardMaterial({ map: stoneTex, roughness: 0.92, metalness: 0.0 });
  const trimMat = new THREE.MeshStandardMaterial({ color: 0xa19e91, roughness: 0.9 });
  const postMat = new THREE.MeshStandardMaterial({ color: 0xa9a698, roughness: 0.86 });
  const darkWood = new THREE.MeshStandardMaterial({ color: 0x452b1c, roughness: 0.72 });
  const redLacquer = new THREE.MeshStandardMaterial({ color: 0xa43727, roughness: 0.5, metalness: 0.06 });
  const slate = new THREE.MeshStandardMaterial({ color: 0x252c31, roughness: 0.74, metalness: 0.14 });
  const lanternMat = new THREE.MeshStandardMaterial({ color: 0xdb3e27, emissive: 0xff5b26, emissiveIntensity: 2.25, roughness: 0.48 });
  const lanternGeo = new THREE.SphereGeometry(1, 10, 8);
  const glowTex = createGlowTexture('rgba(255,190,110,1)', 'rgba(255,110,50,0.28)', 128);
  const lanternPostMat = new THREE.MeshStandardMaterial({ color: 0x2b211a, roughness: 0.7 });

  const addLanterns = (group: THREE.Group, pts: { x: number; y: number; z: number; s: number }[], withPost = true) => {
    const mesh = new THREE.InstancedMesh(lanternGeo, lanternMat, pts.length);
    const dm = new THREE.Object3D();
    const glowPositions: number[] = [];
    pts.forEach((p, i) => {
      dm.position.set(p.x, p.y, p.z); dm.rotation.set(0, 0, 0); dm.scale.set(p.s, p.s * 1.12, p.s); dm.updateMatrix();
      mesh.setMatrixAt(i, dm.matrix);
      glowPositions.push(p.x, p.y, p.z);
      if (withPost) {
        const post = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 0.58, 6), lanternPostMat);
        post.position.set(p.x, p.y + p.s * 1.12 + 0.24, p.z); group.add(post);
        const cap = new THREE.Mesh(new THREE.CylinderGeometry(p.s * 0.5, p.s * 0.62, p.s * 0.36, 8), lanternPostMat);
        cap.position.set(p.x, p.y + p.s * 1.1, p.z); group.add(cap);
      }
    });
    mesh.instanceMatrix.needsUpdate = true;
    group.add(mesh);
    const gg = new THREE.BufferGeometry();
    gg.setAttribute('position', new THREE.Float32BufferAttribute(glowPositions, 3));
    const ptsObj = new THREE.Points(gg, new THREE.PointsMaterial({
      map: glowTex, color: 0xffb066, size: 2.9, sizeAttenuation: true, transparent: true, opacity: 0.58,
      depthWrite: false, blending: THREE.AdditiveBlending,
    }));
    ptsObj.frustumCulled = false;
    group.add(ptsObj);
  };

  for (const b of bridges) {
    const f: Frame = route.frameAt(b.s) as Frame;
    const group = new THREE.Group();
    group.position.set(f.point.x, 0, f.point.z);
    group.rotation.y = f.theta;
    scene.add(group);
    const spanHalf = halfWidth(b.s) + 6.8;
    const depth = 4.1;
    if (b.type === 'stone' || b.type === 'gallery') {
      const off = 0;
      const geo = makeArchGeometry(b.opening, b.archRise, spanHalf, depth);
      geo.translate(0, off, 0);
      const mesh = new THREE.Mesh(geo, stoneMat);
      mesh.castShadow = true; mesh.receiveShadow = true;
      group.add(mesh);
      // stone parapets along both edges of deck
      const pH = 0.78;
      for (const zs of [-1, 1]) {
        const zc = zs * (depth / 2 - 0.14);
        const yb = (x: number) => SKY_Y_TOP(x, spanHalf) + off - 0.06;
        const yt = (x: number) => SKY_Y_TOP(x, spanHalf) + off + pH;
        const par = new THREE.Mesh(parapetRibbon(-spanHalf + 0.35, spanHalf - 0.35, zc, 0.3, yb, yt, 0.8), trimMat);
        par.castShadow = true; par.receiveShadow = true;
        group.add(par);
      }
      // posts + finials on parapets
      const postXs: number[] = [];
      for (let x = -spanHalf + 1.3; x <= spanHalf - 1.3; x += 3.1) postXs.push(x);
      const postGeo = new THREE.BoxGeometry(0.34, 1.05, 0.42);
      const finGeo = new THREE.SphereGeometry(0.18, 8, 6);
      const posts = new THREE.InstancedMesh(postGeo, postMat, postXs.length * 2);
      const fins = new THREE.InstancedMesh(finGeo, postMat, postXs.length * 2);
      const dm = new THREE.Object3D();
      let pi = 0;
      for (const zs of [-1, 1]) {
        for (const x of postXs) {
          const y = SKY_Y_TOP(x, spanHalf) + off + pH + 0.42;
          dm.position.set(x, y, zs * (depth / 2 - 0.14)); dm.scale.set(1, 1, 1); dm.rotation.set(0, 0, 0); dm.updateMatrix(); posts.setMatrixAt(pi, dm.matrix);
          dm.position.set(x, y + 0.68, zs * (depth / 2 - 0.14)); dm.scale.set(1, 1, 1); dm.updateMatrix(); fins.setMatrixAt(pi, dm.matrix);
          pi++;
        }
      }
      posts.count = pi; fins.count = pi; posts.castShadow = true; fins.castShadow = true;
      group.add(posts, fins);
      // bridge name plaque facing approaching boats
      const plaqueTex = bridgePlaque(b.name, b.sub);
      const plaque = new THREE.Mesh(new THREE.PlaneGeometry(2.35, 0.88), new THREE.MeshStandardMaterial({ map: plaqueTex, roughness: 0.6, metalness: 0.1 }));
      plaque.position.set(0, SKY_Y_TOP(0, spanHalf) + off + 0.36, -(depth / 2 + 0.016));
      plaque.rotation.y = Math.PI;
      group.add(plaque);
      // lanterns at parapet
      const lpts: { x: number; y: number; z: number; s: number }[] = [];
      for (const x of [-spanHalf * 0.58, 0, spanHalf * 0.58]) {
        for (const zs of [-1, 1]) {
          lpts.push({ x, y: SKY_Y_TOP(x, spanHalf) + off + pH + 1.02, z: zs * (depth / 2 - 0.14), s: 0.21 });
        }
      }
      addLanterns(group, lpts, true);
      if (b.type === 'gallery') {
        const roofBase = SKY_Y_TOP(0, spanHalf) + off + 2.72;
        const colXs: number[] = [];
        for (let x = -spanHalf + 3.0; x <= spanHalf - 3.0 + 0.01; x += 4.0) colXs.push(x);
        const cols = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.14, 0.17, 1, 10), redLacquer, colXs.length * 2);
        let ci = 0;
        for (const zs of [-1, 1]) for (const x of colXs) {
          const yb = SKY_Y_TOP(x, spanHalf) + off + 0.02;
          dm.position.set(x, (yb + roofBase) / 2, zs * 1.12);
          dm.scale.set(1, roofBase - yb, 1); dm.rotation.set(0, 0, 0); dm.updateMatrix(); cols.setMatrixAt(ci++, dm.matrix);
        }
        cols.count = ci; cols.castShadow = true; group.add(cols);
        // longitudinal beams + tie beams
        const length = 2 * (spanHalf - 2.6);
        for (const zs of [-1, 1]) {
          const beam = new THREE.Mesh(new THREE.BoxGeometry(length, 0.26, 0.24), darkWood);
          beam.position.set(0, roofBase - 0.12, zs * 1.12); group.add(beam);
          const beamLow = new THREE.Mesh(new THREE.BoxGeometry(length, 0.18, 0.18), darkWood);
          beamLow.position.set(0, roofBase - 0.62, zs * 1.12); group.add(beamLow);
        }
        for (const x of colXs) {
          const tie = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.22, 2.5), darkWood);
          tie.position.set(x, roofBase - 0.12, 0); group.add(tie);
        }
        // tiled gable roof along the deck, ridge along local X
        const roofGeo = new THREE.ExtrudeGeometry((() => {
          const sh = new THREE.Shape();
          sh.moveTo(-2.65, 0); sh.lineTo(2.65, 0); sh.lineTo(0, 1.72); sh.closePath();
          return sh;
        })(), { depth: length + 1.4, bevelEnabled: false, steps: 1 });
        roofGeo.translate(0, 0, -(length + 1.4) / 2);
        roofGeo.rotateY(Math.PI / 2);
        const roof = new THREE.Mesh(roofGeo, slate);
        roof.position.set(0, roofBase + 0.08, 0); roof.castShadow = true; group.add(roof);
        const ridge = new THREE.Mesh(new THREE.BoxGeometry(length + 1.8, 0.2, 0.22), darkWood);
        ridge.position.set(0, roofBase + 0.08 + 1.75, 0); group.add(ridge);
        for (const sx of [-1, 1]) {
          const tip = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.17, 0.24), darkWood);
          tip.position.set(sx * (length / 2 + 0.85), roofBase + 1.94, 0); tip.rotation.z = sx * 0.56; group.add(tip);
          const tip2 = tip.clone(); tip2.position.set(sx * (length / 2 + 0.42), roofBase + 2.05, 0); group.add(tip2);
        }
        // hanging red lanterns under the eave
        const gp: { x: number; y: number; z: number; s: number }[] = [];
        for (let i = 0; i < colXs.length - 1; i++) {
          const x = (colXs[i] + colXs[i + 1]) / 2;
          for (const zs of [-1, 1]) gp.push({ x, y: roofBase - 0.72, z: zs * 1.62, s: 0.255 });
        }
        addLanterns(group, gp, false);
        // roof-top name plaque facing approaching boat
        const pl = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.86), new THREE.MeshStandardMaterial({ map: bridgePlaque('烟雨廊桥', 'GALLERY BRIDGE'), roughness: 0.6 }));
        pl.position.set(0, roofBase - 0.38, -1.62); pl.rotation.y = Math.PI; group.add(pl);
      }
    } else {
      // red steel tied-arch footbridge
      const deckUnder = 7.12;
      const abutW = spanHalf - b.opening;
      const abutTex = createStoneTexture(['#b0ac9e', '#a39f94', '#c0bbac'], false);
      abutTex.repeat.set(2.4, 1.15);
      const abutMat = new THREE.MeshStandardMaterial({ map: abutTex, roughness: 0.88 });
      for (const sx of [-1, 1]) {
        const abut = new THREE.Mesh(new RoundedBoxGeometry(abutW + 0.3, 8.9, 3.5, 2, 0.12), abutMat);
        abut.position.set(sx * (b.opening + abutW / 2), deckUnder - 4.45, 0); abut.castShadow = true; abut.receiveShadow = true; group.add(abut);
        // abutment cap
        const cap = new THREE.Mesh(new THREE.BoxGeometry(abutW + 0.7, 0.28, 3.85), trimMat);
        cap.position.set(sx * (b.opening + abutW / 2), deckUnder + 0.02, 0); group.add(cap);
      }
      const deck = new THREE.Mesh(new RoundedBoxGeometry(2 * spanHalf + 1.0, 0.36, 3.8, 2, 0.08), new THREE.MeshStandardMaterial({ color: 0xc9c1b0, roughness: 0.82 }));
      deck.position.set(0, deckUnder - 0.18, 0); deck.castShadow = true; deck.receiveShadow = true; group.add(deck);
      const steelRed = new THREE.MeshStandardMaterial({ color: 0xb63a28, roughness: 0.42, metalness: 0.32, envMapIntensity: 0.9 });
      const steelDark = new THREE.MeshStandardMaterial({ color: 0x7d2d23, roughness: 0.48, metalness: 0.35 });
      const xs = spanHalf - 1.4;
      const yEnd = deckUnder + 0.22, yCtrl = 13.15;
      const archY = (x: number) => {
        const t = (x + xs) / (2 * xs);
        return (1 - t) * (1 - t) * yEnd + 2 * t * (1 - t) * yCtrl + t * t * yEnd;
      };
      for (const zs of [-1.55, 1.55]) {
        const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-xs, yEnd, zs), new THREE.Vector3(0, yCtrl, zs), new THREE.Vector3(xs, yEnd, zs));
        const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.21, 10, false), steelRed);
        tube.castShadow = true; group.add(tube);
        // lower chord under deck edge
        const chord = new THREE.Mesh(new THREE.BoxGeometry(2 * xs + 0.8, 0.28, 0.28), steelDark);
        chord.position.set(0, deckUnder + 0.02, zs); group.add(chord);
      }
      // hangers
      const hxList: number[] = [];
      for (let x = -xs + 1.8; x <= xs - 1.8; x += 2.65) hxList.push(x);
      const hangers = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.036, 0.036, 1, 6), steelDark, hxList.length * 2);
      const dm = new THREE.Object3D();
      let hi = 0;
      for (const zs of [-1.55, 1.55]) for (const x of hxList) {
        const top = archY(x), bot = deckUnder + 0.05;
        dm.position.set(x, (top + bot) / 2, zs); dm.scale.set(1, Math.max(0.1, top - bot), 1); dm.rotation.set(0, 0, 0); dm.updateMatrix();
        hangers.setMatrixAt(hi++, dm.matrix);
      }
      hangers.count = hi; group.add(hangers);
      // cross braces between the two arches
      for (const x of [0, -xs * 0.55, xs * 0.55]) {
        const brace = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 3.1, 8), steelRed);
        brace.rotation.x = Math.PI / 2; brace.position.set(x, archY(x), 0); group.add(brace);
      }
      // deck railings
      for (const zs of [-1, 1]) {
        for (const y of [deckUnder + 0.72, deckUnder + 0.36]) {
          const rail = new THREE.Mesh(new THREE.BoxGeometry(2 * spanHalf, 0.065, 0.065), steelRed);
          rail.position.set(0, y, zs * 1.74); group.add(rail);
        }
        const balusters: number[] = [];
        for (let x = -spanHalf + 0.7; x <= spanHalf - 0.7; x += 1.65) balusters.push(x);
        const bal = new THREE.InstancedMesh(new THREE.BoxGeometry(0.055, 0.85, 0.055), steelRed, balusters.length);
        balusters.forEach((x, i) => { dm.position.set(x, deckUnder + 0.42, zs * 1.74); dm.scale.set(1, 1, 1); dm.rotation.set(0, 0, 0); dm.updateMatrix(); bal.setMatrixAt(i, dm.matrix); });
        bal.count = balusters.length; group.add(bal);
      }
      // bridge plaque
      const plaque = new THREE.Mesh(new THREE.PlaneGeometry(2.35, 0.88), new THREE.MeshStandardMaterial({ map: bridgePlaque(b.name, b.sub), roughness: 0.6 }));
      plaque.position.set(0, deckUnder + 1.55, -1.98); plaque.rotation.y = Math.PI; group.add(plaque);
      // lanterns at both ends of deck
      const lpts: { x: number; y: number; z: number; s: number }[] = [];
      for (const sx of [-1, 1]) for (const zs of [-1, 1]) lpts.push({ x: sx * (spanHalf - 1.0), y: deckUnder + 1.05, z: zs * 1.74, s: 0.22 });
      addLanterns(group, lpts, false);
    }
  }

  // -------------------------------------------------------- dock target marker at end basin
  const df = route.frameAt(dockS);
  const ringMat = new THREE.MeshBasicMaterial({ color: 0xffd07a, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false, toneMapped: false });
  const dockRing = new THREE.Mesh(new THREE.RingGeometry(3.25, 3.62, 64), ringMat);
  dockRing.rotation.x = -Math.PI / 2;
  dockRing.position.set(df.point.x, 0.055, df.point.z);
  dockRing.renderOrder = 5;
  scene.add(dockRing);
  const dockBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.55, 18, 14, 1, true), new THREE.MeshBasicMaterial({ color: 0xffd58a, transparent: true, opacity: 0.11, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }));
  dockBeam.position.set(df.point.x, 9.05, df.point.z);
  scene.add(dockBeam);
  return { dockRing, dockBeam };
}
