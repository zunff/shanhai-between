import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTexture, createCobbleTexture, createGlowTexture, createStoneTexture, createWoodTexture } from '../core/textures';
import { createGableRoofGeometry } from '../core/utils';
import type { Polyline } from '../core/utils';
import { mulberry32 } from '../core/utils';

interface Frame { point: THREE.Vector3; tangent: THREE.Vector3; normal: THREE.Vector3; theta: number; }

export interface TownContext {
  route: Polyline;
  scene: THREE.Scene;
  halfWidth: (s: number) => number;
  bridgeS: number[];
  dockS: number;
  townStart: number;
  townEnd: number;
  baseUrl: string;
}

export interface TownHandle {
  update(dt: number, time: number): void;
}

function latticeTexture(lit: boolean) {
  return canvasTexture(128, 160, (ctx) => {
    if (lit) {
      const g = ctx.createRadialGradient(64, 90, 5, 64, 82, 110);
      g.addColorStop(0, '#fff3ca'); g.addColorStop(0.45, '#f5c66d'); g.addColorStop(1, '#a96238');
      ctx.fillStyle = g;
    } else {
      const g = ctx.createLinearGradient(0, 0, 128, 160);
      g.addColorStop(0, '#a4c2cf'); g.addColorStop(0.5, '#5b7f95'); g.addColorStop(1, '#314b5c');
      ctx.fillStyle = g;
    }
    ctx.fillRect(0, 0, 128, 160);
    if (!lit) {
      ctx.fillStyle = 'rgba(255,255,255,0.22)';
      ctx.beginPath(); ctx.moveTo(10, 128); ctx.lineTo(86, 14); ctx.lineTo(108, 14); ctx.lineTo(34, 148); ctx.closePath(); ctx.fill();
    }
    ctx.fillStyle = '#3a2418';
    ctx.fillRect(0, 0, 128, 10); ctx.fillRect(0, 150, 128, 10); ctx.fillRect(0, 0, 10, 160); ctx.fillRect(118, 0, 10, 160);
    ctx.fillRect(60, 0, 8, 160); ctx.fillRect(0, 49, 128, 7); ctx.fillRect(0, 104, 128, 7);
    ctx.strokeStyle = 'rgba(32,18,10,0.72)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(14, 120); ctx.lineTo(52, 52); ctx.moveTo(68, 120); ctx.lineTo(112, 52); ctx.stroke();
  }, { anisotropy: 8 });
}

export function buildCanalTown(ctx: TownContext): TownHandle {
  const { route, scene, halfWidth, bridgeS, dockS, townStart, townEnd, baseUrl } = ctx;
  const rnd = mulberry32(881992);
  const L = route.length;
  const GROUND = 2.02;
  const whiteTex = canvasTexture(256, 256, (c) => {
    const g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#f6f1e7'); g.addColorStop(1, '#dfd5c3');
    c.fillStyle = g; c.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 42; i++) {
      c.fillStyle = `rgba(${rnd() > 0.5 ? '126,118,102' : '88,94,92'},${0.02 + rnd() * 0.05})`;
      c.fillRect(rnd() * 256, rnd() * 256, 8 + rnd() * 46, 3 + rnd() * 44);
    }
    const d = c.createLinearGradient(0, 168, 0, 256); d.addColorStop(0, 'rgba(84,90,84,0)'); d.addColorStop(1, 'rgba(84,90,84,0.30)');
    c.fillStyle = d; c.fillRect(0, 168, 256, 88);
  }, { wrap: true });
  const wallMats = [
    new THREE.MeshStandardMaterial({ map: whiteTex, roughness: 0.9 }),
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xf2e5ce, roughness: 0.9 }),
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xe7d8bd, roughness: 0.88 }),
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xe1e6e2, roughness: 0.9 }),
  ];
  const woodTex = createWoodTexture();
  const woodMat = new THREE.MeshStandardMaterial({ map: woodTex, color: 0xa08468, roughness: 0.82 });
  const darkWood = new THREE.MeshStandardMaterial({ color: 0x3c2619, roughness: 0.76 });
  const stoneBase = new THREE.MeshStandardMaterial({ color: 0x8e8a7f, roughness: 0.95 });
  const roofMats = [
    new THREE.MeshStandardMaterial({ color: 0x2c3338, roughness: 0.8 }),
    new THREE.MeshStandardMaterial({ color: 0x383d40, roughness: 0.78 }),
    new THREE.MeshStandardMaterial({ color: 0x433b36, roughness: 0.82 }),
    new THREE.MeshStandardMaterial({ color: 0x303a41, roughness: 0.75 }),
  ];
  const windowLitTex = latticeTexture(true);
  const windowDarkTex = latticeTexture(false);
  const winLitMat = new THREE.MeshStandardMaterial({ map: windowLitTex, emissiveMap: windowLitTex, emissive: 0xffb158, emissiveIntensity: 0.62, roughness: 0.65 });
  const winDarkMat = new THREE.MeshStandardMaterial({ map: windowDarkTex, roughness: 0.25, metalness: 0.25, envMapIntensity: 1.1 });
  const lanternMat = new THREE.MeshStandardMaterial({ color: 0xdb3f26, emissive: 0xff5a20, emissiveIntensity: 2.2, roughness: 0.46 });
  const winGeo = new THREE.PlaneGeometry(1, 1);
  const lampGeo = new THREE.SphereGeometry(1, 10, 8);
  const litMats: THREE.Matrix4[] = [];
  const darkMats: THREE.Matrix4[] = [];
  const lanternMats: THREE.Matrix4[] = [];
  const glowPositions: number[] = [];
  const dummy = new THREE.Object3D();
  const q = new THREE.Quaternion(), pos = new THREE.Vector3(), scl = new THREE.Vector3();

  const addWindowInstance = (house: THREE.Object3D, local: THREE.Vector3, rotY: number, w: number, h: number, lit: boolean) => {
    house.updateMatrix();
    dummy.position.copy(local); dummy.rotation.set(0, rotY, 0); dummy.scale.set(w, h, 1); dummy.updateMatrix();
    const m = house.matrix.clone().multiply(dummy.matrix);
    if (lit) litMats.push(m); else darkMats.push(m);
  };
  const addLanternInstance = (house: THREE.Object3D, local: THREE.Vector3, scale = 0.21) => {
    house.updateMatrix();
    dummy.position.copy(local); dummy.rotation.set(0, 0, 0); dummy.scale.setScalar(scale); dummy.updateMatrix();
    lanternMats.push(house.matrix.clone().multiply(dummy.matrix));
    const wp = local.clone().applyMatrix4(house.matrix);
    glowPositions.push(wp.x, wp.y - 0.02, wp.z);
  };

  // -------------------------------------------------------- front-row houses on both banks
  let built = 0;
  interface HouseOpts {
    width: number; depth: number; floors: number; facing: number; wall: THREE.Material; lower: THREE.Material; roof: THREE.Material;
    balcony: boolean; litRatio: number; lanterns: boolean; simple?: boolean;
  }
  const makeHouse = (o: HouseOpts) => {
    const g = new THREE.Group();
    const floorH = 2.9, baseH = 0.45;
    const plinth = new THREE.Mesh(new THREE.BoxGeometry(o.depth + 0.4, baseH + 0.8, o.width + 0.4), stoneBase);
    plinth.position.y = (baseH - 0.8) / 2; plinth.receiveShadow = true; g.add(plinth);
    const lowerH = o.floors > 1 ? floorH : floorH + 0.2;
    const lower = new THREE.Mesh(new THREE.BoxGeometry(o.depth + 0.04, lowerH, o.width + 0.04), o.lower);
    lower.position.y = baseH + lowerH / 2; lower.castShadow = true; lower.receiveShadow = true; g.add(lower);
    let topY = baseH + lowerH;
    if (o.floors > 1) {
      const upper = new THREE.Mesh(new THREE.BoxGeometry(o.depth + 0.36, floorH, o.width + 0.1), o.wall);
      upper.position.y = topY + floorH / 2; upper.castShadow = true; upper.receiveShadow = true; g.add(upper);
      topY += floorH;
      const belt = new THREE.Mesh(new THREE.BoxGeometry(o.depth + 0.46, 0.16, o.width + 0.2), darkWood);
      belt.position.y = baseH + lowerH + 0.02; g.add(belt);
    }
    const rise = 1.7 + o.width * 0.06;
    const roof = new THREE.Mesh(createGableRoofGeometry(o.depth + 1.65, o.width + 1.45, rise), o.roof);
    roof.position.y = topY; roof.castShadow = true; roof.receiveShadow = true; g.add(roof);
    const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.14, o.width + 1.55), darkWood);
    ridge.position.y = topY + rise + 0.04; g.add(ridge);
    for (const sz of [-1, 1]) {
      const tip = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.15, 0.67), darkWood);
      tip.position.set(0, topY + rise + 0.2, sz * (o.width / 2 + 0.84)); tip.rotation.x = -sz * 0.62; g.add(tip);
    }
    // plastered white gable ends
    const gs = new THREE.Shape(); const gw = o.depth / 2 + 0.05;
    gs.moveTo(-gw, 0); gs.lineTo(gw, 0); gs.lineTo(0, rise * 0.92); gs.closePath();
    const gg = new THREE.ShapeGeometry(gs);
    for (const sz of [-1, 1]) {
      const gb = new THREE.Mesh(gg, o.wall);
      gb.position.set(0, topY + 0.05, sz * (o.width / 2 + 0.08)); gb.rotation.y = sz > 0 ? 0 : Math.PI; g.add(gb);
    }
    // horse-head wall caps on the gable ends (抽象马头墙)
    for (const sz of [-1, 1]) {
      for (let k = -1; k <= 1; k++) {
        const cap = new THREE.Mesh(new THREE.BoxGeometry(k === 0 ? o.depth * 0.6 : o.depth * 0.42, 0.16, 0.34), o.roof);
        const hh = k === 0 ? rise * 0.9 : rise * 0.55;
        cap.position.set(k * o.depth * 0.24, topY + hh + 0.35, sz * (o.width / 2 + 0.1));
        g.add(cap);
      }
    }
    g.userData.opts = o;
    return g;
  };
  const decorateHouse = (g: THREE.Group, o: HouseOpts) => {
    const floorH = 2.9, baseH = 0.45, lowerH = o.floors > 1 ? floorH : floorH + 0.2;
    const fx = o.facing * (o.depth / 2 + 0.035);
    const rotY = o.facing > 0 ? Math.PI / 2 : -Math.PI / 2;
    const addWin = (y: number, z: number, w = 0.92, h = 1.18, force?: boolean) => {
      const lit = force ?? rnd() < o.litRatio;
      addWindowInstance(g, new THREE.Vector3(fx + o.facing * 0.015, y, z), rotY, w, h, lit);
    };
    // door
    const doorZ = o.floors > 1 ? 0 : o.width * 0.12;
    const door = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.95), new THREE.MeshStandardMaterial({ map: woodTex, color: 0x7d593e, roughness: 0.72 }));
    door.position.set(fx + o.facing * 0.03, baseH + 0.98, doorZ); door.rotation.y = rotY; g.add(door);
    if (o.floors > 1) {
      const y1 = baseH + lowerH * 0.56;
      addWin(y1, -o.width / 2 + 1.7); addWin(y1, o.width / 2 - 1.7, 0.92, 1.18, false);
      const y2 = baseH + lowerH + floorH * 0.52;
      addWin(y2, -o.width * 0.26); addWin(y2, o.width * 0.26); addWin(y2, 0, 0.86, 1.12);
      if (o.balcony) {
        const balY = baseH + lowerH;
        const bx = o.facing * (o.depth / 2 + 0.55), outer = o.facing * (o.depth / 2 + 1.07);
        const slab = new THREE.Mesh(new THREE.BoxGeometry(1.12, 0.12, o.width - 1.25), darkWood);
        slab.position.set(bx, balY + 0.07, 0); slab.castShadow = true; g.add(slab);
        const rail = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.075, o.width - 1.25), darkWood);
        rail.position.set(outer, balY + 0.82, 0); g.add(rail);
        for (let z = -o.width / 2 + 0.82; z <= o.width / 2 - 0.82; z += 0.78) {
          const p = new THREE.Mesh(new THREE.BoxGeometry(0.048, 0.74, 0.048), darkWood);
          p.position.set(outer, balY + 0.44, z); g.add(p);
        }
        for (const sz of [-1, 1]) {
          const side = new THREE.Mesh(new THREE.BoxGeometry(1.02, 0.07, 0.065), darkWood);
          side.position.set(bx, balY + 0.82, sz * (o.width / 2 - 0.64)); g.add(side);
        }
        const awning = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.09, o.width + 0.5), o.roof);
        awning.position.set(o.facing * (o.depth / 2 + 0.46), balY + floorH - 0.2, 0); awning.rotation.z = -o.facing * 0.3; awning.castShadow = true; g.add(awning);
        if (o.lanterns) {
          addLanternInstance(g, new THREE.Vector3(o.facing * (o.depth / 2 + 1.02), balY + 2.0, -o.width / 2 + 1.5));
          addLanternInstance(g, new THREE.Vector3(o.facing * (o.depth / 2 + 1.02), balY + 2.0, o.width / 2 - 1.5));
        }
      } else if (o.lanterns) {
        addLanternInstance(g, new THREE.Vector3(o.facing * (o.depth / 2 + 0.62), baseH + lowerH + 0.5, -o.width / 2 + 1.65));
        addLanternInstance(g, new THREE.Vector3(o.facing * (o.depth / 2 + 0.62), baseH + lowerH + 0.5, o.width / 2 - 1.65));
      }
    } else {
      const y1 = baseH + lowerH * 0.56;
      addWin(y1, -o.width / 2 + 1.8); addWin(y1, o.width / 2 - 1.8, 0.92, 1.18, rnd() < 0.35);
      const awning = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.085, o.width - 1.5), o.roof);
      awning.position.set(o.facing * (o.depth / 2 + 0.46), baseH + lowerH - 0.15, 0); awning.rotation.z = -o.facing * 0.27; awning.castShadow = true; g.add(awning);
      if (o.lanterns) {
        addLanternInstance(g, new THREE.Vector3(o.facing * (o.depth / 2 + 0.9), baseH + lowerH - 0.48, -o.width / 2 + 1.7), 0.19);
        addLanternInstance(g, new THREE.Vector3(o.facing * (o.depth / 2 + 0.9), baseH + lowerH - 0.48, o.width / 2 - 1.7), 0.19);
      }
    }
  };

  for (const side of [1, -1] as const) {
    for (let s = townStart + (side > 0 ? 0 : 9) + rnd() * 4; s < townEnd; s += 23.5) {
      if (bridgeS.some((bs) => Math.abs(s - bs) < 11.5)) continue;
      if (rnd() < 0.1) continue;
      const width = 9.8 + rnd() * 3.0;
      const depth = 6.2 + rnd() * 1.3;
      const floors = rnd() < 0.74 ? 2 : 1;
      const f = route.frameAt(s);
      const hw = halfWidth(s);
      const lateral = side * (hw + 2.9 + depth / 2 + rnd() * 0.55);
      const cx = f.point.x + f.normal.x * lateral, cz = f.point.z + f.normal.z * lateral;
      const lower = rnd() < 0.38 ? woodMat : (rnd() < 0.55 ? stoneBase : wallMats[1]);
      const o: HouseOpts = {
        width, depth, floors, facing: side, wall: wallMats[Math.floor(rnd() * wallMats.length)], lower,
        roof: roofMats[Math.floor(rnd() * roofMats.length)], balcony: floors === 2 && rnd() < 0.62, litRatio: 0.5, lanterns: rnd() < 0.76,
      };
      const g = makeHouse(o);
      g.position.set(cx, GROUND, cz);
      g.rotation.y = f.theta + (rnd() - 0.5) * 0.035;
      scene.add(g);
      decorateHouse(g, o);
      built++;
    }
  }
  // -------------------------------------------------------- back-row silhouette houses (simpler, sparse)
  for (const side of [1, -1] as const) {
    for (let s = townStart + 14 + (side > 0 ? 6 : 0); s < townEnd; s += 37) {
      if (bridgeS.some((bs) => Math.abs(s - bs) < 14)) continue;
      if (rnd() < 0.25) continue;
      const width = 11 + rnd() * 3.5, depth = 7.4 + rnd() * 1.8, floors = 2;
      const f = route.frameAt(s);
      const hw = halfWidth(s);
      const lateral = side * (hw + 2.9 + 8.0 + 4.4 + depth / 2 + rnd() * 2.4);
      const cx = f.point.x + f.normal.x * lateral, cz = f.point.z + f.normal.z * lateral;
      const o: HouseOpts = {
        width, depth, floors, facing: side, wall: wallMats[Math.floor(rnd() * wallMats.length)],
        lower: rnd() < 0.5 ? stoneBase : wallMats[1], roof: roofMats[Math.floor(rnd() * roofMats.length)],
        balcony: false, litRatio: 0.3, lanterns: false, simple: true,
      };
      const g = makeHouse(o);
      g.position.set(cx, GROUND + 0.15, cz);
      g.rotation.y = f.theta + (rnd() - 0.5) * 0.07;
      scene.add(g);
      // a couple of windows only
      const fx = o.facing * (o.depth / 2 + 0.2);
      const rotY = o.facing > 0 ? Math.PI / 2 : -Math.PI / 2;
      addWindowInstance(g, new THREE.Vector3(fx, 5.35, -width * 0.24), rotY, 0.92, 1.18, rnd() < 0.55);
      addWindowInstance(g, new THREE.Vector3(fx, 5.35, width * 0.24), rotY, 0.92, 1.18, rnd() < 0.35);
      built++;
    }
  }
  void built;
  // commit instanced windows and lanterns
  {
    const lit = new THREE.InstancedMesh(winGeo, winLitMat, Math.max(1, litMats.length));
    litMats.forEach((m, i) => lit.setMatrixAt(i, m)); lit.count = litMats.length; lit.instanceMatrix.needsUpdate = true; scene.add(lit);
    const dark = new THREE.InstancedMesh(winGeo, winDarkMat, Math.max(1, darkMats.length));
    darkMats.forEach((m, i) => dark.setMatrixAt(i, m)); dark.count = darkMats.length; dark.instanceMatrix.needsUpdate = true; scene.add(dark);
    const lamps = new THREE.InstancedMesh(lampGeo, lanternMat, Math.max(1, lanternMats.length));
    lanternMats.forEach((m, i) => lamps.setMatrixAt(i, m)); lamps.count = lanternMats.length; lamps.instanceMatrix.needsUpdate = true; lamps.castShadow = true; scene.add(lamps);
  }
  // glowing halos for lanterns (single Points draw call)
  {
    const glowGeo = new THREE.BufferGeometry();
    glowGeo.setAttribute('position', new THREE.Float32BufferAttribute(glowPositions, 3));
    const isRendererMax = Math.max(1, glowPositions.length / 3);
    const glowTex = createGlowTexture('rgba(255,190,110,1)', 'rgba(255,120,50,0.26)');
    const glowMat = new THREE.PointsMaterial({
      map: glowTex, color: 0xffa85c, size: 2.6, sizeAttenuation: true, transparent: true, opacity: 0.55,
      depthWrite: false, blending: THREE.AdditiveBlending,
    });
    const pts = new THREE.Points(glowGeo, glowMat);
    pts.frustumCulled = false;
    scene.add(pts);
    void isRendererMax;
  }
  // warm fill lights at a few spots along the canal (cheap, no shadows)
  for (const s of [townStart + 26, (townStart + townEnd) * 0.5, dockS - 4]) {
    const f = route.frameAt(s);
    const pl = new THREE.PointLight(0xffb765, 55, 46, 1.8);
    pl.position.set(f.point.x, 6.6, f.point.z);
    scene.add(pl);
  }
  // -------------------------------------------------------- pagoda landmark near the dock
  {
    const f = route.frameAt(Math.max(30, L - 66));
    const lat = -(halfWidth(L - 66) + 25);
    const g = new THREE.Group();
    g.position.set(f.point.x + f.normal.x * lat, GROUND + 0.2, f.point.z + f.normal.z * lat);
    const pagodaWall = new THREE.MeshStandardMaterial({ color: 0xf0e6d2, roughness: 0.86 });
    const pagodaRoof = new THREE.MeshStandardMaterial({ color: 0x2c3439, roughness: 0.75 });
    const pagodaTrim = new THREE.MeshStandardMaterial({ color: 0xb4472e, roughness: 0.6 });
    const gold = new THREE.MeshStandardMaterial({ color: 0xd8a63c, roughness: 0.35, metalness: 0.7, emissive: 0x553300, emissiveIntensity: 0.25 });
    let y = 1.2;
    for (let t = 0; t < 6; t++) {
      const r = 3.05 - t * 0.33;
      const h = t === 0 ? 3.4 : 2.45;
      const body = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.92, r, h, 8, 1, false), pagodaWall);
      body.position.y = y + h / 2; body.rotation.y = Math.PI / 8; body.castShadow = true; g.add(body);
      const belt = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.03, r * 1.03, 0.24, 8), pagodaTrim);
      belt.position.y = y + h - 0.2; belt.rotation.y = Math.PI / 8; g.add(belt);
      const eave = new THREE.Mesh(new THREE.ConeGeometry(r * 1.72, 1.08, 8, 1, true), pagodaRoof);
      eave.position.y = y + h + 0.32; eave.rotation.y = Math.PI / 8; eave.castShadow = true; g.add(eave);
      const eaveUnder = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.02, r * 1.26, 0.22, 8), pagodaRoof);
      eaveUnder.position.y = y + h + 0.02; eaveUnder.rotation.y = Math.PI / 8; g.add(eaveUnder);
      // lit windows on 4 sides
      for (let k = 0; k < 4; k++) {
        const a = (k * Math.PI) / 2 + Math.PI / 4;
        const w = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 1.05), new THREE.MeshStandardMaterial({ color: 0xffd58a, emissive: 0xffa24a, emissiveIntensity: 1.5, roughness: 0.5 }));
        w.position.set(Math.sin(a) * r * 0.93, y + h * 0.52, Math.cos(a) * r * 0.93);
        w.rotation.y = a; g.add(w);
      }
      y += h + 0.75;
    }
    const spire = new THREE.Mesh(new THREE.ConeGeometry(0.5, 4.4, 8), gold);
    spire.position.y = y + 2.2; spire.castShadow = true; g.add(spire);
    const orb = new THREE.Mesh(new THREE.SphereGeometry(0.42, 12, 10), gold);
    orb.position.y = y + 1.4; g.add(orb);
    scene.add(g);
    const pl = new THREE.PointLight(0xffb765, 40, 40, 1.8);
    pl.position.set(g.position.x, 7.5, g.position.z); scene.add(pl);
  }
  // -------------------------------------------------------- willows on the quay (instanced)
  const willowData: { x: number; z: number; y: number; sc: number; rot: number }[] = [];
  for (const side of [1, -1] as const) {
    for (let s = townStart + 10 + (side > 0 ? 7 : 0); s < townEnd - 2; s += 37) {
      if (bridgeS.some((bs) => Math.abs(s - bs) < 9)) continue;
      const f = route.frameAt(s);
      const lat = side * (halfWidth(s) + 1.15);
      willowData.push({ x: f.point.x + f.normal.x * lat, z: f.point.z + f.normal.z * lat, y: GROUND + 0.06, sc: 0.95 + rnd() * 0.35, rot: rnd() * 6.28 });
    }
  }
  {
    const n = willowData.length;
    const trunkGeo = new THREE.CylinderGeometry(0.16, 0.27, 1, 7);
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x54402e, roughness: 0.95 });
    const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, n);
    const blobGeo = new THREE.IcosahedronGeometry(1, 1);
    const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92 });
    const blobs = new THREE.InstancedMesh(blobGeo, leafMat, n * 6);
    trunks.castShadow = true; blobs.castShadow = true; blobs.receiveShadow = false;
    const greens = ['#719747', '#87a854', '#648a45', '#94ad5d'].map((c) => new THREE.Color(c));
    let bi = 0;
    willowData.forEach((w, i) => {
      dummy.position.set(w.x, w.y + 1.9 * w.sc, w.z); dummy.scale.set(0.9 * w.sc, 3.8 * w.sc, 0.9 * w.sc); dummy.rotation.set(0, w.rot, 0.08); dummy.updateMatrix();
      trunks.setMatrixAt(i, dummy.matrix);
      for (let b = 0; b < 6; b++) {
        const a = (b / 6) * Math.PI * 2 + w.rot + rnd() * 0.7;
        const rr = b === 0 ? 0 : (1.1 + rnd() * 0.35) * w.sc;
        const bs = (b === 0 ? 1.7 : 1.28 + rnd() * 0.3) * w.sc;
        dummy.position.set(w.x + Math.cos(a) * rr, w.y + (b === 0 ? 5.8 : 4.6 + rnd() * 1.0) * w.sc, w.z + Math.sin(a) * rr);
        dummy.scale.set(bs, bs * (0.82 + rnd() * 0.2), bs);
        dummy.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); dummy.updateMatrix();
        blobs.setMatrixAt(bi, dummy.matrix);
        blobs.setColorAt(bi, greens[Math.floor(rnd() * greens.length)].clone().multiplyScalar(0.88 + rnd() * 0.24));
        bi++;
      }
    });
    blobs.count = bi;
    trunks.instanceMatrix.needsUpdate = true; blobs.instanceMatrix.needsUpdate = true;
    if (blobs.instanceColor) blobs.instanceColor.needsUpdate = true;
    scene.add(trunks, blobs);
  }
  // -------------------------------------------------------- moored sampans (Blender GLB, loaded async)
  const moored: { obj: THREE.Object3D; phase: number; baseY: number; baseRot: number }[] = [];
  const moorSpots: { s: number; side: 1 | -1 }[] = [
    { s: townStart + 26, side: -1 }, { s: townStart + 58, side: 1 }, { s: townStart + 105, side: -1 },
    { s: townStart + 151, side: 1 }, { s: townStart + 205, side: -1 }, { s: townStart + 262, side: 1 },
    { s: townStart + 318, side: -1 }, { s: townStart + 376, side: 1 },
  ];
  try {
    const loader = new GLTFLoader();
    loader.load(
      `${baseUrl}models/sampan.glb`,
      (gltf) => {
        const template = gltf.scene;
        template.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
        moorSpots.forEach((spot, i) => {
          if (spot.s > L - 10 || bridgeS.some((bs) => Math.abs(spot.s - bs) < 6)) return;
          const obj = template.clone(true);
          const f = route.frameAt(spot.s);
          const lat = spot.side * (halfWidth(spot.s) - 1.25);
          obj.position.set(f.point.x + f.normal.x * lat, 0.02, f.point.z + f.normal.z * lat);
          const rot = f.theta + Math.PI + spot.side * (0.05 + (i % 3) * 0.04);
          obj.rotation.y = rot;
          scene.add(obj);
          moored.push({ obj, phase: i * 1.37, baseY: 0.02, baseRot: rot });
        });
      },
      undefined,
      () => { /* prop is optional */ },
    );
  } catch { /* ignore */ }
  void dockS; void createCobbleTexture; void createStoneTexture; void RoundedBoxGeometry;
  void q; void pos; void scl;
  return {
    update(_dt: number, time: number) {
      for (const m of moored) {
        m.obj.position.y = m.baseY + Math.sin(time * 1.35 + m.phase) * 0.045;
        m.obj.rotation.z = Math.sin(time * 1.05 + m.phase * 1.3) * 0.035;
        m.obj.rotation.x = Math.sin(time * 0.9 + m.phase) * 0.018;
        m.obj.rotation.y = m.baseRot + Math.sin(time * 0.42 + m.phase) * 0.025;
      }
    },
  };
}
