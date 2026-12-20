import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTexture, createFlagTexture, createGlowTexture, createWoodTexture, FONT, SERIF } from '../core/textures';

export interface BoatVisual {
  root: THREE.Group;
  radar: THREE.Group;
  flag: THREE.Mesh;
  cabinGlowSprites: THREE.Sprite[];
  glass: THREE.Object3D[];
  helm: THREE.Group;
}

function rbox(w: number, h: number, d: number, r: number, mat: THREE.Material) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, Math.min(w, h, d) * 0.42)), mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

function box(w: number, h: number, d: number, mat: THREE.Material) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}

function hullStrip(stations: { z: number; w: number; sheer: number; bottom: number }[], mode: 'upper' | 'lower') {
  const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
  const rows: [number, number][][] = [];
  for (const st of stations) {
    if (mode === 'upper') {
      rows.push([[-st.w, st.sheer], [-st.w * 0.955, 0.1], [st.w * 0.955, 0.1], [st.w, st.sheer]]);
    } else {
      rows.push([[-st.w * 0.955, 0.1], [-st.w * 0.78, st.bottom * 0.62], [-st.w * 0.42, st.bottom], [0, st.bottom * 0.94], [st.w * 0.42, st.bottom], [st.w * 0.78, st.bottom * 0.62], [st.w * 0.955, 0.1]]);
    }
  }
  const cols = rows[0].length;
  for (let i = 0; i < stations.length; i++) {
    for (let c = 0; c < cols; c++) {
      const [x, y] = rows[i][c];
      positions.push(x, y, stations[i].z);
      uvs.push(stations[i].z * 0.16, y * 0.45 + c * 0.04);
    }
  }
  for (let i = 0; i < stations.length - 1; i++) {
    for (let c = 0; c < cols - 1; c++) {
      const a = i * cols + c, b = a + cols;
      indices.push(a, b, a + 1, a + 1, b, b + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  g.setIndex(indices);
  g.computeVertexNormals();
  return g;
}

export function createCanalBoatVisual(): BoatVisual {
  const root = new THREE.Group();
  root.name = 'canal-boat';
  const hullTeal = new THREE.MeshPhysicalMaterial({ color: 0x16525d, metalness: 0.28, roughness: 0.4, clearcoat: 0.75, clearcoatRoughness: 0.16, envMapIntensity: 0.95 });
  const hullRed = new THREE.MeshStandardMaterial({ color: 0x8f3d2e, metalness: 0.18, roughness: 0.58 });
  const cream = new THREE.MeshStandardMaterial({ color: 0xf0e7d2, roughness: 0.62, metalness: 0.04 });
  const creamDark = new THREE.MeshStandardMaterial({ color: 0xd9ceb5, roughness: 0.7 });
  const woodTex = createWoodTexture();
  const woodDeck = new THREE.MeshStandardMaterial({ map: woodTex, color: 0xc8a678, roughness: 0.82, metalness: 0.02 });
  const darkWood = new THREE.MeshStandardMaterial({ color: 0x41281a, roughness: 0.72 });
  const redLacquer = new THREE.MeshStandardMaterial({ color: 0x9e2f24, roughness: 0.5, metalness: 0.08 });
  const slate = new THREE.MeshStandardMaterial({ color: 0x242b30, roughness: 0.74, metalness: 0.15 });
  const glass = new THREE.MeshPhysicalMaterial({ color: 0x0a2334, metalness: 0.55, roughness: 0.06, clearcoat: 1.0, clearcoatRoughness: 0.05, envMapIntensity: 1.65 });
  const gold = new THREE.MeshStandardMaterial({ color: 0xd9a646, roughness: 0.34, metalness: 0.72, envMapIntensity: 1.25 });
  const warm = new THREE.MeshStandardMaterial({ color: 0xffdf9b, emissive: 0xffb14e, emissiveIntensity: 1.9, roughness: 0.5 });
  const lanternMat = new THREE.MeshStandardMaterial({ color: 0xdf3e28, emissive: 0xff5a24, emissiveIntensity: 2.1, roughness: 0.5 });
  const tarpA = new THREE.MeshStandardMaterial({ color: 0x827b5e, roughness: 0.94 });
  const tarpB = new THREE.MeshStandardMaterial({ color: 0x9c6d45, roughness: 0.93 });
  const black = new THREE.MeshStandardMaterial({ color: 0x15181b, roughness: 0.8 });
  const hullStations = [
    { z: -11.1, w: 1.45, sheer: 1.62, bottom: 0.05 },
    { z: -10.55, w: 2.1, sheer: 1.42, bottom: -0.18 },
    { z: -9.4, w: 2.46, sheer: 1.26, bottom: -0.38 },
    { z: -7.0, w: 2.6, sheer: 1.16, bottom: -0.52 },
    { z: -3.5, w: 2.62, sheer: 1.12, bottom: -0.55 },
    { z: 0.2, w: 2.62, sheer: 1.12, bottom: -0.55 },
    { z: 3.5, w: 2.58, sheer: 1.15, bottom: -0.55 },
    { z: 6.3, w: 2.42, sheer: 1.25, bottom: -0.5 },
    { z: 8.3, w: 1.98, sheer: 1.44, bottom: -0.38 },
    { z: 9.6, w: 1.36, sheer: 1.7, bottom: -0.2 },
    { z: 10.45, w: 0.7, sheer: 1.96, bottom: 0.08 },
    { z: 10.95, w: 0.16, sheer: 2.2, bottom: 0.42 },
    { z: 11.25, w: 0.05, sheer: 2.45, bottom: 0.72 },
  ];
  const upper = new THREE.Mesh(hullStrip(hullStations, 'upper'), hullTeal);
  upper.castShadow = true; upper.receiveShadow = true; root.add(upper);
  const lower = new THREE.Mesh(hullStrip(hullStations, 'lower'), hullRed);
  lower.castShadow = true; lower.receiveShadow = true; root.add(lower);
  // waterline cream boot stripe
  {
    const positions: number[] = [], indices: number[] = [];
    hullStations.forEach((st, i) => {
      positions.push(-st.w * 0.952, 0.16, st.z, -st.w * 0.948, 0.27, st.z, st.w * 0.948, 0.27, st.z, st.w * 0.952, 0.16, st.z);
      if (i < hullStations.length - 1) {
        const a = i * 4, b = a + 4;
        indices.push(a, b, a + 1, a + 1, b, b + 1, a + 3, a + 2, b + 3, a + 2, b + 2, b + 3);
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3)); g.setIndex(indices); g.computeVertexNormals();
    const stripe = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0xe6d8bd, roughness: 0.6, side: THREE.DoubleSide }));
    root.add(stripe);
  }
  // deck
  {
    const positions: number[] = [], uvs: number[] = [], indices: number[] = [];
    hullStations.forEach((st, i) => {
      positions.push(-st.w * 0.95, st.sheer - 0.08, st.z, st.w * 0.95, st.sheer - 0.08, st.z);
      uvs.push(0, st.z * 0.17, 1, st.z * 0.17);
      if (i < hullStations.length - 1) { const a = i * 2; indices.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    g.setIndex(indices); g.computeVertexNormals();
    const deck = new THREE.Mesh(g, woodDeck);
    deck.receiveShadow = true; root.add(deck);
  }
  // gunwale tubes + deck railings
  for (const s of [-1, 1]) {
    const pts = hullStations.map((st) => new THREE.Vector3(s * st.w * 1.0, st.sheer + 0.02, st.z));
    const curve = new THREE.CatmullRomCurve3(pts);
    const gun = new THREE.Mesh(new THREE.TubeGeometry(curve, 70, 0.115, 7, false), darkWood);
    gun.castShadow = true; root.add(gun);
    // top rail
    const railPts = hullStations.filter((st) => st.z > -9.4 && st.z < 8.7).map((st) => new THREE.Vector3(s * st.w * 0.9, st.sheer + 0.6, st.z));
    const railCurve = new THREE.CatmullRomCurve3(railPts);
    const rail = new THREE.Mesh(new THREE.TubeGeometry(railCurve, 60, 0.038, 6, false), darkWood);
    root.add(rail);
    // rail posts
    const postGeo = new THREE.CylinderGeometry(0.035, 0.04, 0.62, 6);
    const stationsForPosts = hullStations.filter((st) => st.z > -9.2 && st.z < 8.5);
    const posts = new THREE.InstancedMesh(postGeo, darkWood, stationsForPosts.length * 2);
    let pi = 0; const dm = new THREE.Object3D();
    for (const xScale of [0.8, 1.0]) {
      for (const st of stationsForPosts) {
        dm.position.set(s * st.w * xScale, st.sheer + 0.3, st.z);
        dm.rotation.set(0, 0, 0); dm.scale.set(1, 1, 1); dm.updateMatrix(); posts.setMatrixAt(pi++, dm.matrix);
      }
    }
    posts.count = pi; posts.castShadow = true; root.add(posts);
  }
  // ---------------------------------------------------------- deckhouse
  const houseZ0 = -8.65, houseZ1 = -2.55, houseW = 3.65, houseTop = 3.02, floorBase = 1.04;
  const house = rbox(houseW, houseTop - floorBase, houseZ1 - houseZ0, 0.1, cream);
  house.position.set(0, (houseTop + floorBase) / 2, (houseZ0 + houseZ1) / 2);
  root.add(house);
  const plinth = box(houseW + 0.22, 0.72, houseZ1 - houseZ0 + 0.18, darkWood);
  plinth.position.set(0, 1.22, (houseZ0 + houseZ1) / 2); root.add(plinth);
  // side windows (warm lattice) on deckhouse
  const lattice = canvasTexture(96, 112, (ctx) => {
    const g = ctx.createLinearGradient(0, 0, 96, 112); g.addColorStop(0, '#ffe8a9'); g.addColorStop(0.6, '#f2b65c'); g.addColorStop(1, '#c2763b');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 96, 112);
    ctx.fillStyle = '#3b2418'; ctx.fillRect(0, 0, 96, 8); ctx.fillRect(0, 104, 96, 8); ctx.fillRect(0, 0, 8, 112); ctx.fillRect(88, 0, 8, 112);
    ctx.fillRect(45, 0, 6, 112); ctx.fillRect(0, 38, 96, 5); ctx.fillRect(0, 72, 96, 5);
  });
  const latticeMat = new THREE.MeshStandardMaterial({ map: lattice, emissiveMap: lattice, emissive: 0xffa84c, emissiveIntensity: 0.78, roughness: 0.6 });
  for (const s of [-1, 1]) {
    for (const z of [-7.75, -5.95, -4.15, -3.15]) {
      const win = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 1.12), latticeMat);
      win.position.set(s * (houseW / 2 + 0.015), 2.18, z); win.rotation.y = s * Math.PI / 2; root.add(win);
      const frameT = box(0.035, 0.07, 1.1, darkWood); frameT.position.set(s * (houseW / 2 + 0.025), 2.78, z); root.add(frameT);
      const frameB = frameT.clone(); frameB.position.y = 1.58; root.add(frameB);
    }
    // lifebuoy ring
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.075, 8, 20), new THREE.MeshStandardMaterial({ color: 0xe25528, roughness: 0.6 }));
    ring.position.set(s * (houseW / 2 + 0.07), 2.25, -5.3); ring.rotation.y = Math.PI / 2; root.add(ring);
    // cabin door
    const door = box(0.05, 1.65, 0.72, darkWood); door.position.set(s * (houseW / 2 + 0.01), 2.1, -8.05); root.add(door);
    // beams
    for (const y of [3.0, 1.6]) { const beam = box(0.09, 0.12, houseZ1 - houseZ0 + 0.25, darkWood); beam.position.set(s * (houseW / 2 + 0.02), y, (houseZ0 + houseZ1) / 2); root.add(beam); }
  }
  // roof slab for deckhouse (eave) dark tile
  const eave1 = rbox(houseW + 0.7, 0.14, houseZ1 - houseZ0 + 0.8, 0.05, slate);
  eave1.position.set(0, 3.06, (houseZ0 + houseZ1) / 2); root.add(eave1);
  // rear plaque 枫桥号
  {
    const plaqueTex = canvasTexture(512, 160, (ctx) => {
      ctx.fillStyle = '#2a1a11'; ctx.fillRect(0, 0, 512, 160);
      ctx.strokeStyle = '#d5a446'; ctx.lineWidth = 8; ctx.strokeRect(10, 10, 492, 140);
      ctx.fillStyle = '#f0cf7d'; ctx.font = `700 106px ${SERIF}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('枫 桥 号', 256, 86);
    });
    const plaque = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 0.6), new THREE.MeshStandardMaterial({ map: plaqueTex, roughness: 0.55, emissive: 0x2a1608, emissiveIntensity: 0.4 }));
    plaque.position.set(0, 2.55, houseZ0 - 0.015); plaque.rotation.y = Math.PI; root.add(plaque);
    // warm rear windows
    for (const x of [-1.05, 1.05]) {
      const win = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.0), latticeMat);
      win.position.set(x, 2.05, houseZ0 - 0.014); win.rotation.y = Math.PI; root.add(win);
    }
  }

  // ---------------------------------------------------------- wheelhouse (upper bridge)
  const whW = 3.05, whZ0 = -5.05, whZ1 = -2.25, whBase = 3.12, whTop = 4.62;
  const wheelhouse = rbox(whW, whTop - whBase, whZ1 - whZ0, 0.09, cream);
  wheelhouse.position.set(0, (whTop + whBase) / 2, (whZ0 + whZ1) / 2); root.add(wheelhouse);
  // panoramic windows
  const glassFrameMat = darkWood;
  const glassParts: THREE.Object3D[] = [];
  // front windshield (facing +Z)
  for (const x of [-0.95, 0, 0.95]) {
    const pane = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.82), glass);
    pane.position.set(x, 4.02, whZ1 + 0.012); root.add(pane);
    const border = new THREE.Mesh(new THREE.PlaneGeometry(0.93, 0.89), glassFrameMat);
    border.position.set(x, 4.02, whZ1 + 0.004); root.add(border);
    glassParts.push(pane, border);
  }
  for (const s of [-1, 1]) {
    for (const z of [-4.5, -3.35, -2.65]) {
      const w = z === -2.65 ? 0.55 : 0.92;
      const border = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.08, 0.89), glassFrameMat);
      border.position.set(s * (whW / 2 + 0.004), 4.02, z === -2.65 ? -2.62 : z); border.rotation.y = s * Math.PI / 2; root.add(border);
      const pane = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.82), glass);
      pane.position.set(s * (whW / 2 + 0.012), 4.02, z === -2.65 ? -2.62 : z); pane.rotation.y = s * Math.PI / 2; root.add(pane);
      glassParts.push(border, pane);
    }
  }
  // rear wheelhouse windows
  for (const x of [-0.72, 0.72]) {
    const border = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.76), glassFrameMat);
    border.position.set(x, 4.04, whZ0 - 0.004); border.rotation.y = Math.PI; root.add(border);
    const pane = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.68), glass);
    pane.position.set(x, 4.04, whZ0 - 0.012); pane.rotation.y = Math.PI; root.add(pane);
    glassParts.push(border, pane);
  }
  // wheelhouse roof: upturned Chinese hip roof
  const roofBase = whTop + 0.05;
  const roofEave = rbox(whW + 1.15, 0.16, whZ1 - whZ0 + 1.2, 0.07, slate);
  roofEave.position.set(0, roofBase, (whZ0 + whZ1) / 2); root.add(roofEave);
  {
    const roofGeo = new THREE.ConeGeometry(1, 1, 4, 1, false);
    roofGeo.rotateY(Math.PI / 4);
    const roof = new THREE.Mesh(roofGeo, slate);
    roof.scale.set((whW + 1.3) * 0.72, 1.1, ((whZ1 - whZ0) + 1.35) * 0.72);
    roof.position.set(0, roofBase + 0.08 + 0.55, (whZ0 + whZ1) / 2);
    roof.castShadow = true; root.add(roof);
    // upturned eave tips at four corners
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      const tip = box(0.85, 0.11, 0.11, slate);
      tip.position.set(sx * (whW / 2 + 0.5), roofBase + 0.24, (whZ0 + whZ1) / 2 + sz * ((whZ1 - whZ0) / 2 + 0.48));
      tip.rotation.z = -sx * 0.34;
      root.add(tip);
    }
    const ridge = box(0.14, 0.14, (whZ1 - whZ0) * 0.58, darkWood);
    ridge.position.set(0, roofBase + 1.18, (whZ0 + whZ1) / 2); root.add(ridge);
    const finial = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), gold);
    finial.position.set(0, roofBase + 1.3, (whZ0 + whZ1) / 2); root.add(finial);
    const finialTip = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.34, 6), gold);
    finialTip.position.set(0, roofBase + 1.56, (whZ0 + whZ1) / 2); root.add(finialTip);
  }
  // radar mast above roof
  const radar = new THREE.Group();
  radar.position.set(0, roofBase + 1.38, (whZ0 + whZ1) / 2);
  {
    const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.06, 0.62, 8), darkWood);
    mast.position.y = 0.28; radar.add(mast);
    const bar = rbox(1.05, 0.075, 0.17, 0.03, cream); bar.position.y = 0.6; radar.add(bar);
    const join = box(0.28, 0.1, 0.13, darkWood); join.position.y = 0.55; radar.add(join);
    const light = new THREE.Mesh(new THREE.SphereGeometry(0.055, 8, 6), warm); light.position.y = 0.68; radar.add(light);
  }
  root.add(radar);

  // funnel (behind wheelhouse, rising from deckhouse roof)
  {
    const funnel = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.46, 1.95, 16), cream);
    funnel.position.set(0, 4.0, -6.45); funnel.rotation.x = -0.09; funnel.castShadow = true; root.add(funnel);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.385, 0.415, 0.44, 16), hullTeal);
    band.position.set(0, 4.52, -6.49); band.rotation.x = -0.09; root.add(band);
    const bandGold = new THREE.Mesh(new THREE.CylinderGeometry(0.395, 0.4, 0.08, 16), gold);
    bandGold.position.set(0, 4.74, -6.51); bandGold.rotation.x = -0.09; root.add(bandGold);
    const top = new THREE.Mesh(new THREE.CylinderGeometry(0.29, 0.34, 0.2, 16), black);
    top.position.set(0, 5.0, -6.57); top.rotation.x = -0.09; root.add(top);
    const lip = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.07, 16), black);
    lip.position.set(0, 5.11, -6.58); lip.rotation.x = -0.09; root.add(lip);
    // steam pipe behind funnel
    const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 1.3, 8), gold);
    pipe.position.set(0.42, 4.7, -6.35); root.add(pipe);
  }
  // aft flag pole + flag
  const flag = (() => {
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.032, 0.05, 4.15, 8), darkWood);
    pole.position.set(0, 3.65, -10.35); pole.castShadow = true; root.add(pole);
    const finial = new THREE.Mesh(new THREE.SphereGeometry(0.075, 8, 6), gold); finial.position.set(0, 5.77, -10.35); root.add(finial);
    const tex = createFlagTexture('漕');
    const geo = new THREE.PlaneGeometry(1.15, 0.68, 8, 2);
    const mat = new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.8 });
    const f = new THREE.Mesh(geo, mat);
    f.position.set(-0.64, 5.0, -10.35); f.rotation.y = 0.12; f.castShadow = true; root.add(f);
    return f;
  })();
  // cargo hatches on foredeck
  const hatchDefs: [number, number, number, THREE.Material, number][] = [
    [2.35, 3.0, 2.55, tarpA, 0.0], [5.05, 2.85, 2.45, tarpB, 0.03],
  ];
  for (const [z, w, d, mat, rot] of hatchDefs) {
    const curb = rbox(w + 0.26, 0.26, d + 0.26, 0.06, darkWood);
    curb.position.set(0, 1.17, z); curb.rotation.y = rot; root.add(curb);
    const hatch = rbox(w, 0.42, d, 0.2, mat);
    hatch.position.set(0, 1.42, z); hatch.rotation.y = rot; root.add(hatch);
    // ropes across hatch
    for (const dz of [-d * 0.28, d * 0.28]) {
      const rope = box(w + 0.02, 0.045, 0.075, darkWood);
      rope.position.set(0, 1.645, z + dz); rope.rotation.y = rot; root.add(rope);
    }
    const ropeL = box(0.075, 0.045, d + 0.02, new THREE.MeshStandardMaterial({ color: 0xb7a27c, roughness: 0.9 }));
    ropeL.position.set(0, 1.65, z); ropeL.rotation.y = rot; root.add(ropeL);
  }
  // a few crates & coiled rope near bow
  {
    const crateMat = new THREE.MeshStandardMaterial({ map: woodTex, color: 0xc09a68, roughness: 0.86 });
    const crates: [number, number, number, number][] = [[-1.2, 1.3, 6.55, 0.25], [-1.25, 1.82, 6.5, -0.32], [1.15, 1.3, 7.25, 0.15]];
    for (const [x, y, z, r] of crates) { const c = rbox(0.72, 0.62, 0.72, 0.04, crateMat); c.position.set(x, y + 0.28, z); c.rotation.y = r; root.add(c); }
    const ropeCoil = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.085, 8, 20), new THREE.MeshStandardMaterial({ color: 0xc8b188, roughness: 0.95 }));
    ropeCoil.position.set(0.35, 1.72, 7.9); ropeCoil.rotation.x = Math.PI / 2; root.add(ropeCoil);
    const ropeCoil2 = ropeCoil.clone(); ropeCoil2.scale.setScalar(0.72); ropeCoil2.position.y = 1.8; root.add(ropeCoil2);
  }
  // bollards along gunwales
  {
    const bollGeo = new THREE.CylinderGeometry(0.1, 0.13, 0.42, 10);
    const bollards: [number, number, number][] = [[-1.95, 1.54, 8.2], [1.95, 1.54, 8.2], [-2.35, 1.27, 0.0], [2.35, 1.27, 0.0], [-2.3, 1.28, -1.4], [2.3, 1.28, -1.4], [-1.7, 1.74, -9.9], [1.7, 1.74, -9.9]];
    for (const [x, y, z] of bollards) { const b = new THREE.Mesh(bollGeo, darkWood); b.position.set(x, y + 0.15, z); b.castShadow = true; root.add(b); }
  }
  // warm bow searchlight / jackstaff
  {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 1.1, 8), darkWood);
    post.position.set(0, 2.95, 10.55); root.add(post);
    const lampHouse = rbox(0.34, 0.3, 0.4, 0.06, darkWood); lampHouse.position.set(0, 3.52, 10.62); root.add(lampHouse);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.12, 14), new THREE.MeshStandardMaterial({ color: 0xfff0c0, emissive: 0xffd07a, emissiveIntensity: 2.6 }));
    lens.position.set(0, 3.52, 10.83); root.add(lens);
  }
  // hanging lanterns (hero detail, with glow sprites)
  const sprites: THREE.Sprite[] = [];
  const glowTex = createGlowTexture('rgba(255,170,80,0.95)', 'rgba(255,96,40,0.3)', 128);
  const addLantern = (x: number, y: number, z: number, scale = 1) => {
    const g = new THREE.Group();
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.24, 14, 10), lanternMat);
    ball.scale.set(0.95, 1.13, 0.95); g.add(ball);
    const capT = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.08, 10), gold); capT.position.y = 0.27; g.add(capT);
    const capB = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.13, 0.08, 10), gold); capB.position.y = -0.27; g.add(capB);
    const tassel = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.04, 0.36, 6), gold); tassel.position.y = -0.47; g.add(tassel);
    const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.013, 0.013, 0.36, 5), darkWood); cord.position.y = 0.47; g.add(cord);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xffa657, transparent: true, opacity: 0.72, depthWrite: false, blending: THREE.AdditiveBlending }));
    sp.scale.set(2.1, 2.1, 1); g.add(sp);
    g.position.set(x, y, z); g.scale.setScalar(scale); root.add(g);
    sprites.push(sp);
  };
  addLantern(0, 2.12, 10.9, 0.95); // bow
  addLantern(-1.55, 4.38, -2.12, 0.9);
  addLantern(1.55, 4.38, -2.12, 0.9);
  addLantern(-1.5, 2.92, -8.92, 0.9);
  addLantern(1.5, 2.92, -8.92, 0.9);
  // ---------------------------------------------------------- first-person wheelhouse
  let helm!: THREE.Group;
  {
    const consoleBase = rbox(2.32, 0.46, 0.5, 0.08, darkWood);
    consoleBase.position.set(0, 3.47, -2.53);
    root.add(consoleBase);
    const consoleTop = rbox(2.44, 0.09, 0.66, 0.04, redLacquer);
    consoleTop.position.set(0, 3.73, -2.59);
    root.add(consoleTop);
    // brass compass binnacle + engine telegraph
    const compassBase = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.16, 0.12, 16), darkWood);
    compassBase.position.set(-0.76, 3.82, -2.56); root.add(compassBase);
    const compassDome = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), gold);
    compassDome.position.set(-0.76, 3.88, -2.56); root.add(compassDome);
    const telegraph = rbox(0.2, 0.24, 0.17, 0.05, black);
    telegraph.position.set(0.82, 3.88, -2.56); root.add(telegraph);
    const lever = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.024, 0.25, 8), gold);
    lever.position.set(0.82, 4.07, -2.53); lever.rotation.x = 0.28; root.add(lever);
    const leverKnob = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), gold);
    leverKnob.position.set(0.82, 4.19, -2.49); root.add(leverKnob);
    // ship's wheel
    helm = new THREE.Group();
    const helmMat = new THREE.MeshStandardMaterial({ color: 0x4a2a18, roughness: 0.42, metalness: 0.22, side: THREE.DoubleSide });
    helm.add(new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.034, 10, 32), helmMat));
    const innerRing = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.024, 8, 24), helmMat);
    helm.add(innerRing);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.032, 0.032), helmMat);
      spoke.position.set(Math.cos(a) * 0.215, Math.sin(a) * 0.215, 0);
      spoke.rotation.z = a;
      helm.add(spoke);
      const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.024, 0.16, 8), gold);
      handle.position.set(Math.cos(a) * 0.36, Math.sin(a) * 0.36, 0);
      handle.rotation.z = a - Math.PI / 2;
      helm.add(handle);
      const tip = new THREE.Mesh(new THREE.SphereGeometry(0.038, 8, 6), gold);
      tip.position.set(Math.cos(a) * 0.43, Math.sin(a) * 0.43, 0);
      helm.add(tip);
    }
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.08, 16), gold);
    hub.rotation.x = Math.PI / 2; helm.add(hub);
    helm.position.set(0, 3.9, -3.08);
    helm.rotation.x = -0.3;
    helm.scale.setScalar(0.82);
    root.add(helm);
    // timber framing + ceiling so the bridge feels enclosed
    for (const x of [-0.49, 0.49]) {
      const mullion = box(0.06, 1.3, 0.11, darkWood);
      mullion.position.set(x, 3.97, -2.33); root.add(mullion);
    }
    for (const x of [-1.24, 1.24]) {
      const post = box(0.11, 1.44, 0.14, darkWood);
      post.position.set(x, 4.02, -2.33); root.add(post);
    }
    const header = rbox(2.58, 0.12, 0.18, 0.04, darkWood);
    header.position.set(0, 4.57, -2.34); root.add(header);
    const ceiling = rbox(2.86, 0.08, 2.55, 0.03, new THREE.MeshStandardMaterial({ color: 0xd7ccb4, roughness: 0.78 }));
    ceiling.position.set(0, 4.58, -3.64); root.add(ceiling);
    const sill = rbox(2.72, 0.12, 0.2, 0.04, darkWood);
    sill.position.set(0, 3.34, -2.35); root.add(sill);
  }
  // warm local light to make the boat's cream surfaces feel lit at the aft deck
  const warmLight = new THREE.PointLight(0xffb15c, 22, 16, 2.0);
  warmLight.position.set(0, 3.3, -8.6);
  root.add(warmLight);
  void warm; void creamDark; void redLacquer; void FONT;
  return { root, radar, flag, cabinGlowSprites: sprites, glass: glassParts, helm };
}
