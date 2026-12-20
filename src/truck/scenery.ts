import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTexture, createBillboardTexture, createCorrugatedTexture, createDirectionSign, createGlowTexture, createSpeedSign, createWarehouseSign, createWoodTexture } from '../core/textures';
import type { Polyline } from '../core/utils';
import { createGableRoofGeometry } from '../core/utils';
import { clamp, createGlowSprite, easeInOut, mulberry32 } from './sceneryUtil';

interface Frame { point: THREE.Vector3; tangent: THREE.Vector3; normal: THREE.Vector3; theta: number; }

function addShadows(obj: THREE.Object3D, cast = true, receive = true) {
  obj.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh) {
      const mat = m.material as THREE.Material;
      if (!(mat as any).transparent) { m.castShadow = cast; m.receiveShadow = receive; }
    }
  });
}

export interface SceneryContext {
  route: Polyline;
  dropS: number;
  dropPoint: THREE.Vector3;
  scene: THREE.Scene;
  keepouts: { x: number; z: number; r: number }[];
  terrainH: (x: number, z: number) => number;
}

function latticeWindowTexture(lit: boolean) {
  return canvasTexture(128, 160, (ctx) => {
    ctx.fillStyle = lit ? '#f4c56d' : '#6f8fa3';
    ctx.fillRect(0, 0, 128, 160);
    if (lit) {
      const g = ctx.createRadialGradient(64, 88, 6, 64, 80, 100);
      g.addColorStop(0, '#fff0be'); g.addColorStop(0.55, '#f3bf63'); g.addColorStop(1, '#b76f36');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 160);
    } else {
      const g = ctx.createLinearGradient(0, 0, 128, 160);
      g.addColorStop(0, '#93b7c8'); g.addColorStop(0.5, '#4d7189'); g.addColorStop(1, '#2c4659');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 160);
      ctx.fillStyle = 'rgba(255,255,255,0.22)';
      ctx.beginPath(); ctx.moveTo(10, 128); ctx.lineTo(86, 14); ctx.lineTo(110, 14); ctx.lineTo(36, 150); ctx.closePath(); ctx.fill();
    }
    // wooden lattice
    ctx.fillStyle = '#3c2619';
    ctx.fillRect(0, 0, 128, 10); ctx.fillRect(0, 150, 128, 10); ctx.fillRect(0, 0, 10, 160); ctx.fillRect(118, 0, 10, 160);
    ctx.fillRect(60, 0, 8, 160); ctx.fillRect(0, 48, 128, 7); ctx.fillRect(0, 104, 128, 7);
    ctx.strokeStyle = 'rgba(35,20,12,0.75)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(14, 120); ctx.lineTo(52, 52); ctx.moveTo(68, 120); ctx.lineTo(112, 52); ctx.stroke();
  }, { anisotropy: 8 });
}

interface HousePalette {
  wall: THREE.Material;
  lower: THREE.Material;
  roof: THREE.Material;
}

export function buildTownAndDepot(ctx: SceneryContext) {
  const { route, dropS, scene, keepouts, terrainH } = ctx;
  const rnd = mulberry32(20261220);
  const whiteTex = canvasTexture(256, 256, (c) => {
    const g = c.createLinearGradient(0, 0, 0, 256); g.addColorStop(0, '#f4efe5'); g.addColorStop(1, '#ded5c3');
    c.fillStyle = g; c.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 38; i++) { c.fillStyle = `rgba(120,112,96,${0.02 + Math.random() * 0.05})`; const w = 10 + Math.random() * 50, h = 3 + Math.random() * 38; c.fillRect(Math.random() * 256, Math.random() * 256, w, h); }
    const d = c.createLinearGradient(0, 170, 0, 256); d.addColorStop(0, 'rgba(80,84,80,0)'); d.addColorStop(1, 'rgba(80,84,80,0.28)');
    c.fillStyle = d; c.fillRect(0, 170, 256, 86);
  }, { wrap: true, repeat: [1, 1] });
  // CanvasTexture with Math.random is fine for cached textures; make walls deterministic enough visually.
  const wallMats = [
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xffffff, roughness: 0.9 }),
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xf2e4cc, roughness: 0.9 }),
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xe7d6b8, roughness: 0.9 }),
    new THREE.MeshStandardMaterial({ map: whiteTex, color: 0xdfe4df, roughness: 0.9 }),
  ];
  const woodMat = new THREE.MeshStandardMaterial({ map: createWoodTexture(), color: 0x9b8068, roughness: 0.82 });
  const darkWood = new THREE.MeshStandardMaterial({ color: 0x3f2a1d, roughness: 0.74, metalness: 0.05 });
  const stoneBase = new THREE.MeshStandardMaterial({ color: 0x8e8b80, roughness: 0.95 });
  const roofMats = [
    new THREE.MeshStandardMaterial({ color: 0x2c3338, roughness: 0.8 }),
    new THREE.MeshStandardMaterial({ color: 0x353b3f, roughness: 0.78 }),
    new THREE.MeshStandardMaterial({ color: 0x403a36, roughness: 0.82 }),
    new THREE.MeshStandardMaterial({ color: 0x4b3a35, roughness: 0.8 }),
  ];
  const litWin = latticeWindowTexture(true);
  const darkWin = latticeWindowTexture(false);
  const winLitMat = new THREE.MeshStandardMaterial({ map: litWin, roughness: 0.65, emissive: 0xffa23c, emissiveMap: litWin, emissiveIntensity: 0.55 });
  const winDarkMat = new THREE.MeshStandardMaterial({ map: darkWin, roughness: 0.28, metalness: 0.25 });
  const winGeo = new THREE.PlaneGeometry(0.95, 1.24);
  const lanternMat = new THREE.MeshStandardMaterial({ color: 0xe0442a, emissive: 0xff5a20, emissiveIntensity: 1.9, roughness: 0.5 });
  const lanternGold = new THREE.MeshStandardMaterial({ color: 0xd4a13a, roughness: 0.45, metalness: 0.5 });
  const lanternGeo = new THREE.SphereGeometry(0.23, 12, 10);
  const capGeo = new THREE.CylinderGeometry(0.11, 0.13, 0.08, 8);
  const tasselGeo = new THREE.CylinderGeometry(0.022, 0.038, 0.34, 6);
  const glowTex = createGlowTexture('rgba(255,150,70,0.95)', 'rgba(255,110,40,0.28)');
  const glowMat = new THREE.SpriteMaterial({ map: glowTex, color: 0xff9a48, transparent: true, opacity: 0.62, depthWrite: false, blending: THREE.AdditiveBlending });
  const sharedLantern = { mat: lanternMat, gold: lanternGold, geo: lanternGeo, cap: capGeo, tassel: tasselGeo };

  const addLantern = (parent: THREE.Object3D, x: number, y: number, z: number, withGlow = true, scale = 1) => {
    const g = new THREE.Group();
    const ball = new THREE.Mesh(sharedLantern.geo, sharedLantern.mat);
    ball.scale.set(0.95, 1.12, 0.95);
    g.add(ball);
    const top = new THREE.Mesh(sharedLantern.cap, sharedLantern.gold); top.position.y = 0.27; g.add(top);
    const bottom = new THREE.Mesh(sharedLantern.cap, sharedLantern.gold); bottom.position.y = -0.27; bottom.scale.setScalar(0.85); g.add(bottom);
    const tassel = new THREE.Mesh(sharedLantern.tassel, sharedLantern.gold); tassel.position.y = -0.47; g.add(tassel);
    const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.32, 5), darkWood); cord.position.y = 0.44; g.add(cord);
    if (withGlow) {
      const sp = new THREE.Sprite(glowMat);
      sp.scale.set(1.9, 1.9, 1);
      g.add(sp);
    }
    g.position.set(x, y, z);
    g.scale.setScalar(scale);
    parent.add(g);
  };

  const createHouse = (opts: {
    width: number; depth: number; floors: number; facing: number; wall: THREE.Material; lower: THREE.Material;
    roof: THREE.Material; balcony: boolean; litRatio: number; lanterns: boolean;
  }) => {
    const { width, depth, floors, facing, wall, lower, roof, balcony, litRatio, lanterns } = opts;
    const g = new THREE.Group();
    const floorH = 2.95;
    const baseH = 0.55;
    const plinth = new THREE.Mesh(new THREE.BoxGeometry(depth + 0.35, baseH + 0.9, width + 0.35), stoneBase);
    plinth.position.y = (baseH - 0.9) / 2;
    plinth.castShadow = true; plinth.receiveShadow = true;
    g.add(plinth);
    const lowerH = floors > 1 ? floorH : floorH + 0.25;
    const lowerBox = new THREE.Mesh(new THREE.BoxGeometry(depth + 0.04, lowerH, width + 0.04), lower);
    lowerBox.position.y = baseH + lowerH / 2;
    lowerBox.castShadow = true; lowerBox.receiveShadow = true;
    g.add(lowerBox);
    let topY = baseH + lowerH;
    if (floors > 1) {
      const upper = new THREE.Mesh(new THREE.BoxGeometry(depth + 0.38, floorH, width + 0.12), wall);
      upper.position.y = topY + floorH / 2;
      upper.castShadow = true; upper.receiveShadow = true;
      g.add(upper);
      topY += floorH;
      // dark timber belt between floors
      const belt = new THREE.Mesh(new THREE.BoxGeometry(depth + 0.46, 0.16, width + 0.2), darkWood);
      belt.position.y = baseH + lowerH + 0.03;
      g.add(belt);
    }
    // roof: ridge runs along local Z (parallel to canal/road)
    const rise = 1.75 + width * 0.055;
    const roofMesh = new THREE.Mesh(createGableRoofGeometry(depth + 1.6, width + 1.4, rise), roof);
    roofMesh.position.y = topY;
    roofMesh.castShadow = true; roofMesh.receiveShadow = true;
    g.add(roofMesh);
    // upturned ridge ends
    const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.14, width + 1.55), darkWood);
    ridge.position.y = topY + rise + 0.04;
    g.add(ridge);
    for (const sz of [-1, 1]) {
      const tip = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.14, 0.62), darkWood);
      tip.position.set(0, topY + rise + 0.18, sz * (width / 2 + 0.84));
      tip.rotation.x = -sz * 0.58;
      g.add(tip);
    }
    // white gable ends at both ends (cover extruded roof caps with a plastered triangle slightly inset)
    const gableShape = new THREE.Shape();
    const gw = depth / 2 + 0.05;
    gableShape.moveTo(-gw, 0); gableShape.lineTo(gw, 0); gableShape.lineTo(0, rise * 0.92); gableShape.closePath();
    const gableGeo = new THREE.ShapeGeometry(gableShape);
    for (const sz of [-1, 1]) {
      const gb = new THREE.Mesh(gableGeo, wall);
      gb.position.set(0, topY + 0.05, sz * (width / 2 + 0.085));
      gb.rotation.y = sz > 0 ? 0 : Math.PI;
      g.add(gb);
    }
    // windows + door on facing side
    const fx = facing * (depth / 2 + 0.03);
    const rotY = facing > 0 ? Math.PI / 2 : -Math.PI / 2;
    const addWindow = (y: number, z: number, w = 0.95, h = 1.24, forceLit?: boolean) => {
      const lit = forceLit ?? rnd() < litRatio;
      const wm = new THREE.Mesh(winGeo, lit ? winLitMat : winDarkMat);
      wm.scale.set(w, h / 1.24, 1);
      wm.position.set(fx + (facing > 0 ? 0.012 : -0.012), y, z);
      wm.rotation.y = rotY;
      g.add(wm);
    };
    // door
    const door = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.05, 0.92), darkWood);
    door.position.set(fx + facing * 0.02, baseH + 1.03, 0.0 + (floors > 1 ? 0 : width * 0.18));
    g.add(door);
    const doorPanel = new THREE.Mesh(new THREE.PlaneGeometry(0.76, 1.86), new THREE.MeshStandardMaterial({ map: createWoodTexture(), color: 0x8a5e41, roughness: 0.72 }));
    doorPanel.position.set(fx + facing * 0.08, baseH + 1.03, door.position.z);
    doorPanel.rotation.y = rotY;
    g.add(doorPanel);
    if (floors > 1) {
      const y1 = baseH + lowerH * 0.55;
      addWindow(y1, -width / 2 + 1.65); addWindow(y1, width / 2 - 1.65, 0.95, 1.24, false);
      const y2 = baseH + lowerH + floorH * 0.52;
      const count = width > 12.5 ? 3 : 2;
      for (let i = 0; i < count; i++) addWindow(y2, count === 3 ? (i - 1) * (width / 3.1) : (i === 0 ? -1 : 1) * width * 0.24);
      if (balcony) {
        const bx = facing * (depth / 2 + 0.6);
        const balY = baseH + lowerH;
        const slab = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.13, width - 1.1), darkWood);
        slab.position.set(bx, balY + 0.07, 0); slab.castShadow = true; g.add(slab);
        const outer = facing * (depth / 2 + 1.12);
        const rail = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, width - 1.1), darkWood);
        rail.position.set(outer, balY + 0.8, 0); g.add(rail);
        for (let z = -width / 2 + 0.72; z <= width / 2 - 0.72; z += 0.68) {
          const p = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.72, 0.045), darkWood);
          p.position.set(outer, balY + 0.43, z); g.add(p);
        }
        for (const sz of [-1, 1]) {
          const side = new THREE.Mesh(new THREE.BoxGeometry(1.05, 0.075, 0.07), darkWood);
          side.position.set(bx, balY + 0.8, sz * (width / 2 - 0.57)); g.add(side);
          for (const dx of [0.35]) {
            const post = new THREE.Mesh(new THREE.BoxGeometry(0.055, 0.72, 0.055), darkWood);
            post.position.set(bx + facing * dx, balY + 0.43, sz * (width / 2 - 0.57)); g.add(post);
          }
        }
        // awning over balcony with two lanterns
        const roofEave = new THREE.Mesh(new THREE.BoxGeometry(1.75, 0.1, width + 0.5), roof);
        roofEave.position.set(facing * (depth / 2 + 0.42), balY + floorH - 0.25, 0);
        roofEave.rotation.z = -facing * 0.28;
        roofEave.castShadow = true;
        g.add(roofEave);
        if (lanterns) {
          addLantern(g, facing * (depth / 2 + 1.12), balY + 2.05, -width / 2 + 1.35, true, 0.98);
          addLantern(g, facing * (depth / 2 + 1.12), balY + 2.05, width / 2 - 1.35, true, 0.98);
        }
      } else if (lanterns) {
        addLantern(g, facing * (depth / 2 + 0.55), baseH + lowerH + 0.72, -width / 2 + 1.5, true, 0.9);
        addLantern(g, facing * (depth / 2 + 0.55), baseH + lowerH + 0.72, width / 2 - 1.5, true, 0.9);
      }
    } else {
      const y1 = baseH + lowerH * 0.55;
      addWindow(y1, -width / 2 + 1.7); addWindow(y1, width / 2 - 1.7, 0.95, 1.24, rnd() < 0.4);
      // small awning
      const awning = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.09, width - 1.4), roof);
      awning.position.set(facing * (depth / 2 + 0.46), baseH + lowerH - 0.18, 0);
      awning.rotation.z = -facing * 0.26;
      awning.castShadow = true;
      g.add(awning);
      if (lanterns) {
        addLantern(g, facing * (depth / 2 + 0.9), baseH + lowerH - 0.42, -width / 2 + 1.55, true, 0.88);
        addLantern(g, facing * (depth / 2 + 0.9), baseH + lowerH - 0.42, width / 2 - 1.55, true, 0.88);
      }
    }
    return g;
  };

  // ----------------------------------------------------------- houses along both banks
  const townStart = Math.max(60, dropS - 148);
  const townEnd = dropS + 64;
  let idx = 0;
  for (const side of [1, -1] as const) {
    for (let s = townStart + (side > 0 ? 6 : 0); s < townEnd; s += 14.4) {
      idx++;
      if (rnd() < 0.13) continue;
      // keep the destination depot frontage clear on the right bank
      if (side > 0 && s > dropS - 42 && s < dropS + 38) continue;
      if (side < 0 && s > dropS - 105 && s < dropS - 82) continue;
      const width = 9.6 + rnd() * 3.9;
      const depth = 6.4 + rnd() * 2.0;
      const floors = rnd() < 0.72 ? 2 : 1;
      const rowGap = rnd() * 0.9;
      const lateral = side * (7.4 + depth / 2 + rowGap);
      const f = route.frameAt(s);
      const cx = f.point.x + f.normal.x * lateral, cz = f.point.z + f.normal.z * lateral;
      const base = terrainH(cx, cz) - 0.05;
      const lower = rnd() < 0.36 ? woodMat : (rnd() < 0.5 ? stoneBase : wallMats[1]);
      const g = createHouse({
        width, depth, floors, facing: -side,
        wall: wallMats[Math.floor(rnd() * wallMats.length)],
        lower,
        roof: roofMats[Math.floor(rnd() * roofMats.length)],
        balcony: floors === 2 && rnd() < 0.62,
        litRatio: 0.46, lanterns: rnd() < 0.72,
      });
      g.position.set(cx, base, cz);
      g.rotation.y = f.theta + (rnd() - 0.5) * 0.045;
      scene.add(g);
      keepouts.push({ x: cx, z: cz, r: Math.max(width, depth) * 0.66 + 1.6 });
      // second row, taller and slightly set back
      if (rnd() < 0.64) {
        const depth2 = depth + 1.0 + rnd() * 1.2;
        const width2 = width + 1.6 + rnd() * 2;
        const lat2 = side * (Math.abs(lateral) + depth / 2 + 3.2 + depth2 / 2);
        const cx2 = f.point.x + f.normal.x * lat2, cz2 = f.point.z + f.normal.z * lat2;
        const g2 = createHouse({
          width: width2, depth: depth2, floors: 2, facing: -side,
          wall: wallMats[Math.floor(rnd() * wallMats.length)], lower: rnd() < 0.5 ? stoneBase : woodMat,
          roof: roofMats[Math.floor(rnd() * roofMats.length)], balcony: rnd() < 0.3, litRatio: 0.34, lanterns: false,
        });
        g2.position.set(cx2, terrainH(cx2, cz2) + 0.25, cz2);
        g2.rotation.y = f.theta + (rnd() - 0.5) * 0.08;
        scene.add(g2);
        keepouts.push({ x: cx2, z: cz2, r: Math.max(width2, depth2) * 0.68 + 1.6 });
      }
    }
  }

  // willows along the town stretch
  const willowLeafMats = [
    new THREE.MeshStandardMaterial({ color: 0x6f9645, roughness: 0.92 }),
    new THREE.MeshStandardMaterial({ color: 0x86a651, roughness: 0.92 }),
    new THREE.MeshStandardMaterial({ color: 0x5e8843, roughness: 0.92 }),
  ];
  const trunkW = new THREE.MeshStandardMaterial({ color: 0x52402e, roughness: 0.95 });
  const blobGeo = new THREE.IcosahedronGeometry(1, 1);
  for (let s = townStart + 4; s < townEnd; s += 17.5) {
    const side = rnd() < 0.5 ? 1 : -1;
    if (side > 0 && s > dropS - 38 && s < dropS + 36) continue;
    const f = route.frameAt(s);
    const lat = side * (7.6 + rnd() * 0.8);
    const cx = f.point.x + f.normal.x * lat, cz = f.point.z + f.normal.z * lat;
    const base = terrainH(cx, cz) + 0.05;
    const g = new THREE.Group();
    const sc = 0.9 + rnd() * 0.45;
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.15 * sc, 0.24 * sc, 3.6 * sc, 7), trunkW);
    trunk.position.set(0, 1.8 * sc, 0); trunk.rotation.z = side * 0.12; trunk.castShadow = true; g.add(trunk);
    for (let b = 0; b < 6; b++) {
      const a = (b / 6) * Math.PI * 2 + rnd();
      const blob = new THREE.Mesh(blobGeo, willowLeafMats[b % willowLeafMats.length]);
      const rr = b === 0 ? 0 : 0.75 * sc;
      blob.position.set(Math.cos(a) * rr * 1.05, (3.6 + rnd() * 0.8) * sc - (b === 0 ? -0.5 : 0), Math.sin(a) * rr * 0.9);
      blob.scale.set((b === 0 ? 1.35 : 1.0) * sc, (b === 0 ? 0.95 : 1.15) * sc, (b === 0 ? 1.3 : 1.0) * sc);
      blob.rotation.set(rnd(), rnd(), rnd()); blob.castShadow = true; g.add(blob);
    }
    g.position.set(cx, base, cz); g.rotation.y = f.theta + rnd() * 2;
    scene.add(g);
    keepouts.push({ x: cx, z: cz, r: 2.6 });
  }

  // ----------------------------------------------------------- destination depot (云岭配送中心)
  const depotF = route.frameAt(dropS);
  const depot = new THREE.Group();
  depot.position.copy(depotF.point);
  depot.position.y = terrainH(depotF.point.x, depotF.point.z) + 0.24;
  depot.rotation.y = depotF.theta;
  scene.add(depot);
  const concrete = new THREE.MeshStandardMaterial({ color: 0x9a988f, roughness: 0.94 });
  const darkMetal = new THREE.MeshStandardMaterial({ color: 0x222a30, roughness: 0.55, metalness: 0.4 });
  const creamTrim = new THREE.MeshStandardMaterial({ color: 0xefe6d2, roughness: 0.6, metalness: 0.1 });
  const brickRed = new THREE.MeshStandardMaterial({ color: 0xa84a31, roughness: 0.7, metalness: 0.05 });
  const orangeMat = new THREE.MeshStandardMaterial({ color: 0xe8682a, roughness: 0.5, metalness: 0.1 });
  const warmLamp = new THREE.MeshStandardMaterial({ color: 0xffe8bd, emissive: 0xffb14f, emissiveIntensity: 2.8, roughness: 0.4 });
  // local +Z forward, local -X = right side of travel
  const yardSlab = new THREE.Mesh(new THREE.BoxGeometry(27, 0.24, 56), concrete);
  yardSlab.position.set(-18.4, 0.11, 0); yardSlab.receiveShadow = true; depot.add(yardSlab);
  const kerb = new THREE.Mesh(new THREE.BoxGeometry(0.35, 0.3, 56), new THREE.MeshStandardMaterial({ color: 0xb3afa1, roughness: 0.9 }));
  kerb.position.set(-5.15, 0.15, 0); depot.add(kerb);
  // bay markings painted on the yard edge / road
  const paint = new THREE.MeshStandardMaterial({ color: 0xf2c14e, roughness: 0.62 });
  for (const z of [-9, 9]) {
    const line = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.02, 0.16), paint);
    line.position.set(-6.0, 0.13, z); depot.add(line);
  }
  const depotWallTex = createCorrugatedTexture('#cdb99b');
  const depotWall = new THREE.MeshStandardMaterial({ map: depotWallTex, roughness: 0.72, metalness: 0.12 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(18, 7.7, 29), depotWall);
  body.position.set(-23.2, 0.24 + 3.85, 0);
  body.castShadow = true; body.receiveShadow = true; depot.add(body);
  // brick-red wainscot
  const wainscot = new THREE.Mesh(new THREE.BoxGeometry(18.12, 2.0, 29.12), brickRed);
  wainscot.position.set(-23.2, 0.24 + 1.0, 0); depot.add(wainscot);
  const band = new THREE.Mesh(new THREE.BoxGeometry(18.2, 0.34, 29.2), orangeMat);
  band.position.set(-23.2, 0.24 + 6.4, 0); depot.add(band);
  // gable roof, ridge along Z
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x3b3c3e, roughness: 0.78, metalness: 0.15 });
  const roof = new THREE.Mesh(createGableRoofGeometry(20.4, 31.4, 4.0), roofMat);
  roof.position.set(-23.2, 0.24 + 7.7, 0); roof.castShadow = true; depot.add(roof);
  const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.18, 31.6), darkMetal);
  ridge.position.set(-23.2, 0.24 + 11.74, 0); depot.add(ridge);
  // gable triangle plaster on approach end
  {
    const tri = new THREE.Shape(); const hw = 9.1; tri.moveTo(-hw, 0); tri.lineTo(hw, 0); tri.lineTo(0, 3.7); tri.closePath();
    const tg = new THREE.ShapeGeometry(tri);
    const gb = new THREE.Mesh(tg, depotWall);
    gb.position.set(-23.2, 0.24 + 7.72, -14.56); gb.rotation.y = Math.PI; depot.add(gb);
  }
  // front (approach-facing, local -Z) sign
  const signMat = new THREE.MeshStandardMaterial({ map: createWarehouseSign('云岭配送中心', 'YUNLING DEPOT  ·  山海物流', 'YL-01'), roughness: 0.55, metalness: 0.08 });
  const signFront = new THREE.Mesh(new THREE.PlaneGeometry(14.2, 3.3), signMat);
  signFront.position.set(-23.2, 0.24 + 5.05, -14.6);
  signFront.rotation.y = Math.PI;
  depot.add(signFront);
  // road-facing wall: loading doors, canopy, lamps
  const doorTex = canvasTexture(128, 256, (ctx) => {
    ctx.fillStyle = '#51626e'; ctx.fillRect(0, 0, 128, 256);
    for (let y = 2; y < 256; y += 13) { ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.fillRect(0, y, 128, 3); ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.fillRect(0, y + 3, 128, 2); }
    ctx.fillStyle = 'rgba(255,180,90,0.20)'; ctx.fillRect(16, 110, 96, 12);
  }, { anisotropy: 8 });
  const doorMat = new THREE.MeshStandardMaterial({ map: doorTex, roughness: 0.55, metalness: 0.35, emissive: 0xffa64d, emissiveIntensity: 0.12 });
  for (const z of [-8.2, 0, 8.2]) {
    const door = new THREE.Mesh(new THREE.PlaneGeometry(5.8, 5.2), doorMat);
    door.position.set(-23.2 + 9.03, 0.24 + 2.75, z);
    door.rotation.y = Math.PI / 2;
    depot.add(door);
    const frameL = new THREE.Mesh(new THREE.BoxGeometry(0.12, 5.45, 0.22), creamTrim);
    frameL.position.set(-23.2 + 9.1, 0.24 + 2.85, z - 3.0); depot.add(frameL);
    const frameR = frameL.clone(); frameR.position.z = z + 3.0; depot.add(frameR);
    const frameT = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.26, 6.25), creamTrim);
    frameT.position.set(-23.2 + 9.1, 0.24 + 5.5, z); depot.add(frameT);
    const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.14, 1.8), warmLamp);
    lamp.position.set(-23.2 + 10.95, 0.24 + 5.5, z); depot.add(lamp);
    const hood = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.13, 6.4), darkMetal);
    hood.position.set(-23.2 + 10.25, 0.24 + 6.42, z); hood.castShadow = true; depot.add(hood);
  }
  for (const z of [-12.2, 12.2]) {
    const col = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.15, 6.15, 10), darkMetal);
    col.position.set(-23.2 + 11.1, 0.24 + 3.1, z); col.castShadow = true; depot.add(col);
  }
  // approach-side gable wall windows / office glow
  const officeMat = new THREE.MeshStandardMaterial({ color: 0xffcf85, emissive: 0xffad55, emissiveIntensity: 1.25, roughness: 0.35 });
  for (const xoff of [-5.8, -2.9]) {
    const win = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 1.25), officeMat);
    win.position.set(-23.2 + xoff, 0.24 + 5.95, -14.57);
    win.rotation.y = Math.PI;
    depot.add(win);
  }
  // rooftop vents
  for (const z of [-8, 7]) {
    const vent = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.1, 3.4), new THREE.MeshStandardMaterial({ color: 0x9aa3a8, roughness: 0.5, metalness: 0.45 }));
    vent.position.set(-23.2, 0.24 + 11.1, z); vent.castShadow = true; depot.add(vent);
  }
  // yard props: crates & pallet stacks
  const crateMat = new THREE.MeshStandardMaterial({ map: createWoodTexture(), color: 0xc7a778, roughness: 0.85 });
  const cratePos: [number, number, number, number][] = [[-11.5, 0.24, -13, 0.4], [-12.4, 0.24, -11.6, -0.2], [-11.9, 0.88, -12.3, 0.16], [-10.5, 0.24, 14.6, 0.2], [-11.4, 0.24, 15.6, -0.35], [-11.2, 0.88, 15.1, 0.55]];
  for (const [x, y, z, r] of cratePos) {
    const c = new THREE.Mesh(new THREE.BoxGeometry(1.15, 1.15, 1.15), crateMat);
    c.position.set(x, y + 0.58, z); c.rotation.y = r; c.castShadow = true; depot.add(c);
  }
  const lampLight = new THREE.PointLight(0xffb45a, 75, 44, 1.8);
  lampLight.position.set(-11.5, 6.0, 0);
  depot.add(lampLight);
  addShadows(depot);
  keepouts.push({ x: depot.position.x - depotF.normal.x * 0, z: depot.position.z, r: 27 });
  // keepout for the actual shifted depot box
  keepouts.push({ x: depotF.point.x + depotF.normal.x * 20, z: depotF.point.z + depotF.normal.z * 20, r: 30 });

  // ----------------------------------------------------------- delivery zone markers
  const dropCenter = depotF.point.clone().addScaledVector(depotF.normal, 1.85);
  dropCenter.y = terrainH(depotF.point.x, depotF.point.z) + 0.24;
  const dropRing = new THREE.Mesh(new THREE.RingGeometry(1.95, 2.22, 56), new THREE.MeshBasicMaterial({ color: 0xffcf6a, transparent: true, opacity: 0.86, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
  dropRing.rotation.x = -Math.PI / 2; dropRing.rotation.z = 0;
  dropRing.position.set(dropCenter.x, dropCenter.y + 0.035, dropCenter.z);
  dropRing.renderOrder = 4;
  scene.add(dropRing);
  const dropBeam = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.38, 16, 12, 1, true), new THREE.MeshBasicMaterial({ color: 0xffcf6a, transparent: true, opacity: 0.13, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false }));
  dropBeam.position.set(dropCenter.x, dropCenter.y + 8.03, dropCenter.z);
  scene.add(dropBeam);
  return { dropRing, dropBeam, dropCenter };
}

function addPanel(
  scene: THREE.Scene, route: Polyline, terrainH: (x: number, z: number) => number,
  s: number, lateral: number, width: number, height: number, tex: THREE.Texture,
  yCenter: number, opts: { transparent?: boolean; posts?: number; postH?: number; tilt?: number; back?: boolean } = {},
) {
  const f = route.frameAt(s);
  const p = f.point.clone().addScaledVector(f.normal, lateral);
  const ground = terrainH(p.x, p.z);
  const g = new THREE.Group();
  g.position.set(p.x, ground, p.z);
  g.rotation.y = f.theta + Math.PI;
  const postMat = new THREE.MeshStandardMaterial({ color: 0x4a5055, roughness: 0.55, metalness: 0.55 });
  const nPosts = opts.posts ?? 1;
  for (let i = 0; i < nPosts; i++) {
    const px = nPosts === 1 ? 0 : (i === 0 ? -width * 0.33 : width * 0.33);
    const ph = (opts.postH ?? yCenter + height / 2) - 0.08;
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.075, ph, 8), postMat);
    post.position.set(px, ph / 2, -0.07);
    post.castShadow = true;
    g.add(post);
  }
  const mat = new THREE.MeshStandardMaterial({
    map: tex, roughness: opts.transparent ? 0.5 : 0.68, metalness: opts.transparent ? 0.15 : 0.1,
    transparent: opts.transparent ?? false, alphaTest: opts.transparent ? 0.35 : 0, side: opts.back ? THREE.DoubleSide : THREE.FrontSide,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(width, height), mat);
  panel.position.set(0, yCenter, 0);
  panel.castShadow = true;
  g.add(panel);
  scene.add(g);
  return g;
}

export function buildSignsAndBillboard(ctx: SceneryContext) {
  const { route, dropS, scene, terrainH } = ctx;
  // speed limits
  addPanel(scene, route, terrainH, 88, 7.1, 0.95, 0.95, createSpeedSign('80'), 2.65, { transparent: true });
  addPanel(scene, route, terrainH, dropS - 205, 7.1, 0.95, 0.95, createSpeedSign('60'), 2.55, { transparent: true });
  // green direction signs
  const dir1 = createDirectionSign([
    { text: '↑  云岭  YUNLING', size: 74, align: 'left' },
    { text: '海港  HARBOR', size: 44, align: 'left' },
  ], { w: 680, h: 300, bg: '#0e6b4b' });
  addPanel(scene, route, terrainH, 318, 7.4, 2.9, 1.28, dir1, 3.25, { posts: 2, postH: 3.85 });
  const dir2 = createDirectionSign([
    { text: '云岭 YUNLING', size: 70, align: 'left' },
    { text: '1 km', size: 96, align: 'left' },
  ], { w: 600, h: 300, bg: '#0e6b4b' });
  addPanel(scene, route, terrainH, dropS - 300, 7.4, 2.75, 1.38, dir2, 3.05, { posts: 2, postH: 3.7 });
  // large brand billboard
  const bill = addPanel(scene, route, terrainH, 232, 11.8, 8.4, 4.2, createBillboardTexture(), 5.6, { posts: 2, postH: 7.7 });
  // billboard frame details
  const frameMat = new THREE.MeshStandardMaterial({ color: 0x1a222b, roughness: 0.5, metalness: 0.5 });
  for (const dy of [-2.1, 2.1]) {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(8.55, 0.12, 0.16), frameMat);
    bar.position.set(0, 5.6 + dy, -0.08); bill.add(bar);
  }
  // a second, smaller hoarding on the left near the approach
  const smallTex = canvasTexture(1024, 420, (ctx) => {
    const g = ctx.createLinearGradient(0, 0, 1024, 420); g.addColorStop(0, '#173f5a'); g.addColorStop(1, '#0e2a40'); ctx.fillStyle = g; ctx.fillRect(0, 0, 1024, 420);
    ctx.fillStyle = '#e8682a'; ctx.fillRect(0, 0, 26, 420);
    ctx.fillStyle = '#f5efe3'; ctx.font = '900 130px "Microsoft YaHei", sans-serif'; ctx.textBaseline = 'middle'; ctx.fillText('云岭 · 暮色集市', 70, 160);
    ctx.fillStyle = '#f2b48a'; ctx.font = '700 56px "Microsoft YaHei", sans-serif'; ctx.fillText('本周末  17:00 — 22:00  ·  老街河埠头', 76, 288);
    ctx.fillStyle = '#8fb3c8'; ctx.font = '600 32px "Arial", sans-serif'; ctx.fillText('YUNLING DUSK MARKET  ·  OLD CANAL WHARF', 80, 366);
  });
  addPanel(scene, route, terrainH, dropS - 118, -10.6, 6.6, 2.8, smallTex, 4.2, { posts: 2, postH: 5.6 });
}

export function buildTrees(ctx: SceneryContext) {
  const { route, scene, keepouts, terrainH } = ctx;
  const rnd = mulberry32(87121);
  const L = route.length;
  const conifers: { x: number; y: number; z: number; h: number; r: number; color: THREE.Color }[] = [];
  const broadleaf: { x: number; y: number; z: number; h: number; r: number; color: THREE.Color }[] = [];
  const coniferPalette = ['#2e5338', '#375f3f', '#41694a', '#2b4c3d', '#466b43'].map((c) => new THREE.Color(c));
  const broadPalette = ['#567a3e', '#678947', '#7b974b', '#4f733f', '#9a9a50', '#c49645'].map((c) => new THREE.Color(c));
  let tries = 0;
  const placed: { x: number; z: number; r: number }[] = [];
  while (conifers.length + broadleaf.length < 470 && tries < 1700) {
    tries++;
    let x: number, z: number;
    if (rnd() < 0.68) {
      const s = 8 + rnd() * (L - 16);
      const f = route.frameAt(s);
      const side = rnd() < 0.5 ? 1 : -1;
      const lat = side * (10 + Math.pow(rnd(), 1.45) * 86);
      x = f.point.x + f.normal.x * lat; z = f.point.z + f.normal.z * lat;
    } else {
      x = route.minX - 120 + rnd() * (route.maxX - route.minX + 260);
      z = route.minZ - 150 + rnd() * (route.maxZ - route.minZ + 280);
    }
    const h = terrainH(x, z);
    if (h < -0.5) continue;
    if (h > 52) continue;
    let ok = true;
    for (const k of keepouts) { const dx = k.x - x, dz = k.z - z; if (dx * dx + dz * dz < k.r * k.r) { ok = false; break; } }
    if (!ok) continue;
    const near = route.nearest(x, z);
    if (Math.abs(near.lateral) < 9.3) continue;
    if (near.s < 14 && Math.abs(near.lateral) < 14) continue;
    for (const p of placed) { const dx = p.x - x, dz = p.z - z; if (dx * dx + dz * dz < (p.r + 2.2) * (p.r + 2.2)) { ok = false; break; } }
    if (!ok) continue;
    const isConifer = rnd() < (h > 12 ? 0.68 : 0.42);
    const density = h > 16 ? 1.0 : 0.9;
    if (rnd() > density) continue;
    if (isConifer) {
      const sc = 0.72 + rnd() * 0.72;
      const col = coniferPalette[Math.floor(rnd() * coniferPalette.length)].clone().multiplyScalar(0.82 + rnd() * 0.42);
      conifers.push({ x, y: h - 0.12, z, h: sc * 9.6, r: sc * 2.3, color: col });
      placed.push({ x, z, r: sc * 2.1 });
    } else {
      const sc = 0.75 + rnd() * 0.7;
      const col = broadPalette[Math.floor(rnd() * broadPalette.length)].clone().multiplyScalar(0.82 + rnd() * 0.38);
      broadleaf.push({ x, y: h - 0.12, z, h: sc * 6.8, r: sc * 2.5, color: col });
      placed.push({ x, z, r: sc * 2.3 });
    }
  }
  const dummy = new THREE.Object3D();
  // conifers
  {
    const n = conifers.length;
    const trunkGeo = new THREE.CylinderGeometry(0.15, 0.3, 1, 6);
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x5a4330, roughness: 0.95 });
    const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, n);
    const coneGeo = new THREE.ConeGeometry(1, 1, 8);
    const foliageMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
    const layers = new THREE.InstancedMesh(coneGeo, foliageMat, n * 3);
    trunks.castShadow = true; trunks.receiveShadow = true;
    layers.castShadow = true; layers.receiveShadow = true;
    let li = 0;
    conifers.forEach((t, i) => {
      const s = t.h / 9.6;
      dummy.position.set(t.x, t.y + 1.15 * s, t.z);
      dummy.scale.set(t.r * 0.3, 2.3 * s, t.r * 0.3);
      dummy.rotation.set(0, rnd() * 6, 0);
      dummy.updateMatrix(); trunks.setMatrixAt(i, dummy.matrix);
      for (let l = 0; l < 3; l++) {
        const layerH = (3.4 - l * 0.35) * s;
        const layerR = (2.25 - l * 0.48) * s;
        dummy.position.set(t.x, t.y + 1.9 * s + l * 1.95 * s, t.z);
        dummy.scale.set(layerR, layerH, layerR);
        dummy.rotation.set(0, rnd() * 6.28 + l, 0);
        dummy.updateMatrix();
        layers.setMatrixAt(li, dummy.matrix);
        layers.setColorAt(li, t.color.clone().multiplyScalar(1 - l * 0.06));
        li++;
      }
    });
    layers.count = li;
    trunks.instanceMatrix.needsUpdate = true; layers.instanceMatrix.needsUpdate = true;
    if (layers.instanceColor) layers.instanceColor.needsUpdate = true;
    scene.add(trunks, layers);
  }
  // broadleaf
  {
    const n = broadleaf.length;
    const trunkGeo = new THREE.CylinderGeometry(0.22, 0.42, 1, 7);
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x634b34, roughness: 0.95 });
    const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, n);
    const blobGeo = new THREE.IcosahedronGeometry(1, 1);
    const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92 });
    const blobs = new THREE.InstancedMesh(blobGeo, leafMat, n * 4);
    trunks.castShadow = true; trunks.receiveShadow = true;
    blobs.castShadow = true; blobs.receiveShadow = true;
    let bi = 0;
    broadleaf.forEach((t, i) => {
      const s = t.h / 6.8;
      dummy.position.set(t.x, t.y + 2.2 * s, t.z);
      dummy.scale.set(0.55 * s, 4.4 * s, 0.55 * s);
      dummy.rotation.set(0, rnd() * 6, 0.05 * (rnd() - 0.5));
      dummy.updateMatrix(); trunks.setMatrixAt(i, dummy.matrix);
      for (let l = 0; l < 4; l++) {
        const a = l * 1.6 + rnd() * 0.8;
        const rr = l === 0 ? 0 : (1.25 + rnd() * 0.4) * s;
        const bs = (l === 0 ? 2.05 : 1.5 + rnd() * 0.35) * s;
        dummy.position.set(t.x + Math.cos(a) * rr, t.y + (l === 0 ? 6.3 : 5.0 + rnd() * 1.1) * s, t.z + Math.sin(a) * rr);
        dummy.scale.set(bs, bs * (0.8 + rnd() * 0.22), bs);
        dummy.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3);
        dummy.updateMatrix(); blobs.setMatrixAt(bi, dummy.matrix);
        blobs.setColorAt(bi, t.color.clone().multiplyScalar(0.86 + rnd() * 0.26));
        bi++;
      }
    });
    trunks.instanceMatrix.needsUpdate = true; blobs.instanceMatrix.needsUpdate = true;
    if (blobs.instanceColor) blobs.instanceColor.needsUpdate = true;
    scene.add(trunks, blobs);
  }
}
