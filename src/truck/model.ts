import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { canvasTexture, createDecalTextTexture, createLiveryTexture, createPlateTexture } from '../core/textures';

export interface WheelVisual {
  holder: THREE.Group;
  spinner: THREE.Group;
  radius: number;
  steer: boolean;
}

export interface TruckVisual {
  root: THREE.Group;
  trailer: THREE.Group;
  wheels: WheelVisual[];
  trailerWheels: WheelVisual[];
  hitchHeight: number;
  glass: THREE.Object3D[];
  steeringWheel: THREE.Object3D;
}

function rbox(w: number, h: number, d: number, r: number, mat: THREE.Material) {
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, Math.min(w, h, d) * 0.45)), mat);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function box(w: number, h: number, d: number, mat: THREE.Material) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function createWheel(radius: number, width: number, mats: { tire: THREE.Material; rim: THREE.Material; hub: THREE.Material }, dual = false) {
  const holder = new THREE.Group();
  const spinner = new THREE.Group();
  holder.add(spinner);
  const tireGeo = new THREE.CylinderGeometry(radius, radius, width, 28, 1, false);
  tireGeo.rotateZ(Math.PI / 2);
  const tire = new THREE.Mesh(tireGeo, mats.tire);
  tire.castShadow = true;
  spinner.add(tire);
  // tread grooves
  for (const dx of [-width * 0.26, width * 0.26]) {
    const groove = new THREE.Mesh(new THREE.TorusGeometry(radius * 0.985, 0.018, 5, 30), mats.hub);
    groove.rotation.y = Math.PI / 2;
    groove.position.x = dx;
    spinner.add(groove);
  }
  // rim face(s)
  const offset = dual ? width * 0.22 : width * 0.13;
  for (const side of dual ? [1, -1] : [1]) {
    const rimGeo = new THREE.CylinderGeometry(radius * 0.6, radius * 0.6, 0.035, 24);
    rimGeo.rotateZ(Math.PI / 2);
    const rim = new THREE.Mesh(rimGeo, mats.rim);
    rim.position.x = side * (width / 2 + 0.008);
    spinner.add(rim);
    const hubGeo = new THREE.CylinderGeometry(radius * 0.2, radius * 0.24, 0.075, 16);
    hubGeo.rotateZ(Math.PI / 2);
    const hub = new THREE.Mesh(hubGeo, mats.hub);
    hub.position.x = side * (width / 2 + 0.02);
    spinner.add(hub);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      const lug = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 0.05, 8), mats.rim);
      lug.rotation.z = Math.PI / 2;
      lug.position.set(side * (width / 2 + 0.055), Math.cos(a) * radius * 0.3, Math.sin(a) * radius * 0.3);
      spinner.add(lug);
    }
  }
  // keep the offset variable referenced for potential asymmetry tuning
  void offset;
  return { holder, spinner };
}

function sideWindowGeometry(x: number, pts: [number, number][]) {
  const positions: number[] = [];
  for (const [z, y] of pts) positions.push(x, y, z);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  if (pts.length === 4) geo.setIndex([0, 1, 2, 0, 2, 3]);
  geo.computeVertexNormals();
  return geo;
}

export function createTruckVisual(): TruckVisual {
  const root = new THREE.Group();
  root.name = 'tractor';

  const paint = new THREE.MeshPhysicalMaterial({
    color: 0x13608f, metalness: 0.58, roughness: 0.28, clearcoat: 1.0, clearcoatRoughness: 0.1, envMapIntensity: 1.15,
  });
  const paintDeep = new THREE.MeshPhysicalMaterial({
    color: 0x0d3c5c, metalness: 0.5, roughness: 0.32, clearcoat: 0.85, clearcoatRoughness: 0.16, envMapIntensity: 1.0,
  });
  const cream = new THREE.MeshStandardMaterial({ color: 0xefe6d2, metalness: 0.25, roughness: 0.42 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x171c22, metalness: 0.35, roughness: 0.5 });
  const darkSoft = new THREE.MeshStandardMaterial({ color: 0x0d1014, metalness: 0.1, roughness: 0.82 });
  const chrome = new THREE.MeshStandardMaterial({ color: 0xd9dee2, metalness: 1.0, roughness: 0.14, envMapIntensity: 1.35 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x6c747c, metalness: 0.85, roughness: 0.38 });
  const glass = new THREE.MeshPhysicalMaterial({
    color: 0x08141d, metalness: 0.55, roughness: 0.06, clearcoat: 1.0, clearcoatRoughness: 0.04, envMapIntensity: 1.6,
  });
  const orange = new THREE.MeshStandardMaterial({ color: 0xe8682a, roughness: 0.45, metalness: 0.2 });
  const amber = new THREE.MeshStandardMaterial({ color: 0xffa02e, emissive: 0xff8a1a, emissiveIntensity: 1.6, roughness: 0.3 });
  const headlight = new THREE.MeshStandardMaterial({ color: 0xfff4d8, emissive: 0xffe2a6, emissiveIntensity: 2.4, roughness: 0.2 });
  const tailRed = new THREE.MeshStandardMaterial({ color: 0xff3326, emissive: 0xff1a12, emissiveIntensity: 2.1, roughness: 0.3 });
  const tailAmber = new THREE.MeshStandardMaterial({ color: 0xffa22e, emissive: 0xff8c1a, emissiveIntensity: 1.5, roughness: 0.3 });
  const rubber: THREE.MeshStandardMaterial = new THREE.MeshStandardMaterial({ color: 0x111316, roughness: 0.88, metalness: 0.05 });
  const rim = new THREE.MeshStandardMaterial({ color: 0xcdd2d6, metalness: 0.92, roughness: 0.24 });
  const hub = new THREE.MeshStandardMaterial({ color: 0x2a2f35, metalness: 0.75, roughness: 0.4 });
  const whiteBody = new THREE.MeshStandardMaterial({ color: 0xf0ece2, metalness: 0.12, roughness: 0.46 });

  // ------------------------------------------------------------------ CAB
  const cabW = 2.46;
  const cabLen = 3.58;
  const shape = new THREE.Shape();
  const prof: [number, number][] = [
    // [z, y]
    [0.78, 0.92], [0.72, 1.36], [0.75, 3.12], [0.93, 3.4],
    [2.74, 3.34], [3.1, 3.14], [3.435, 2.48], [3.5, 1.6],
    [3.5, 1.02], [3.4, 0.9], [2.75, 0.86], [1.1, 0.86],
  ];
  shape.moveTo(-prof[0][0], prof[0][1]);
  for (let i = 1; i < prof.length; i++) shape.lineTo(-prof[i][0], prof[i][1]);
  shape.closePath();
  const cabGeo = new THREE.ExtrudeGeometry(shape, {
    depth: cabW, bevelEnabled: true, bevelThickness: 0.055, bevelSize: 0.055, bevelSegments: 3, steps: 1, curveSegments: 4,
  });
  cabGeo.rotateY(Math.PI / 2);
  cabGeo.translate(-(cabW / 2 + 0.055), 0, 0);
  const cab = new THREE.Mesh(cabGeo, paint);
  cab.castShadow = true;
  cab.receiveShadow = true;
  root.add(cab);
  void cabLen;

  const sideX = cabW / 2 + 0.062;
  const glassParts: THREE.Object3D[] = [];
  // windshield: raked front face between (z=3.435,y=2.48) and (z=3.1,y=3.14)
  {
    const tilt = Math.atan2(0.335, 0.66);
    const trim = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 0.82), dark);
    trim.position.set(0, 2.83, 3.287);
    trim.rotation.x = -tilt;
    root.add(trim);
    glassParts.push(trim);
    const ws = new THREE.Mesh(new THREE.PlaneGeometry(2.17, 0.68), glass);
    ws.position.set(0, 2.835, 3.317);
    ws.rotation.x = -tilt;
    root.add(ws);
    glassParts.push(ws);
    // wiper arms
    for (const x of [-0.55, 0.45]) {
      const arm = box(0.5, 0.028, 0.035, darkSoft);
      arm.position.set(x, 2.55, 3.44);
      arm.rotation.z = 0.2;
      root.add(arm);
      glassParts.push(arm);
    }
  }
  // side windows & doors on both flanks
  for (const s of [1, -1]) {
    const x = s * (sideX + 0.006);
    const winPts: [number, number][] = [[2.93, 2.3], [2.78, 3.02], [1.27, 3.02], [1.2, 2.3]];
    const win = new THREE.Mesh(sideWindowGeometry(x, winPts), glass);
    win.material = glass.clone();
    (win.material as THREE.Material).side = THREE.DoubleSide;
    root.add(win);
    glassParts.push(win);
    const gasketPts: [number, number][] = [[3.0, 2.24], [2.83, 3.08], [1.2, 3.08], [1.12, 2.24]];
    const gasket = new THREE.Mesh(sideWindowGeometry(s * (sideX + 0.002), gasketPts), darkSoft);
    gasket.material = darkSoft.clone();
    (gasket.material as THREE.Material).side = THREE.DoubleSide;
    root.add(gasket);
    glassParts.push(gasket);
    // door seams
    const seamV = box(0.02, 1.82, 0.028, dark);
    seamV.position.set(s * (sideX + 0.004), 2.12, 1.16);
    root.add(seamV);
    const seamH = box(0.02, 0.026, 2.42, dark);
    seamH.position.set(s * (sideX + 0.004), 2.22, 2.2);
    root.add(seamH);
    const handle = box(0.035, 0.075, 0.26, chrome);
    handle.position.set(s * (sideX + 0.025), 2.26, 1.28);
    root.add(handle);
    // cream accent stripe along lower cab
    const stripe = box(0.028, 0.19, 2.55, cream);
    stripe.position.set(s * (sideX - 0.004), 1.3, 2.05);
    root.add(stripe);
    const stripeOrange = box(0.03, 0.055, 2.56, orange);
    stripeOrange.position.set(s * (sideX - 0.003), 1.45, 2.05);
    root.add(stripeOrange);
    // brand lettering on door
    const decal = new THREE.Mesh(
      new THREE.PlaneGeometry(0.98, 0.24),
      new THREE.MeshBasicMaterial({
        map: createDecalTextTexture('SHANHAI', '#f2ead8'), transparent: true, alphaTest: 0.15, depthWrite: false,
        polygonOffset: true, polygonOffsetFactor: -2, toneMapped: false,
      }),
    );
    decal.position.set(s * (sideX + 0.012), 1.96, 1.83);
    decal.rotation.y = s * Math.PI / 2;
    root.add(decal);
    // steps under the door
    for (let k = 0; k < 2; k++) {
      const step = box(0.34, 0.06, 0.48, dark);
      step.position.set(s * 1.2, 0.52 - k * 0.24, 1.95);
      root.add(step);
    }
    // mirror arm & housing
    const arm = box(0.3, 0.055, 0.07, dark);
    arm.position.set(s * 1.38, 3.0, 3.02);
    root.add(arm);
    const housing = rbox(0.14, 0.48, 0.25, 0.05, dark);
    housing.position.set(s * 1.53, 2.87, 3.0);
    root.add(housing);
    const mirrorFace = box(0.105, 0.37, 0.015, glass);
    mirrorFace.position.set(s * 1.523, 2.87, 2.868);
    root.add(mirrorFace);
    const mirrorLow = rbox(0.12, 0.16, 0.2, 0.04, dark);
    mirrorLow.position.set(s * 1.48, 2.42, 3.03);
    root.add(mirrorLow);
  }

  // front fascia
  {
    const grille = box(1.74, 1.02, 0.11, darkSoft);
    grille.position.set(0, 1.9, 3.505);
    root.add(grille);
    for (let i = 0; i < 4; i++) {
      const bar = box(1.56, 0.05, 0.05, chrome);
      bar.position.set(0, 1.56 + i * 0.22, 3.575);
      root.add(bar);
    }
    const badge = box(0.2, 0.2, 0.035, orange);
    badge.position.set(0, 2.24, 3.575);
    badge.rotation.z = Math.PI / 4;
    root.add(badge);
    // headlamp housings
    for (const s of [1, -1]) {
      const housing = rbox(0.52, 0.32, 0.12, 0.06, dark);
      housing.position.set(s * 0.9, 1.23, 3.48);
      root.add(housing);
      const lamp = rbox(0.4, 0.2, 0.06, 0.04, headlight);
      lamp.position.set(s * 0.9, 1.24, 3.545);
      root.add(lamp);
      const indicator = box(0.4, 0.045, 0.05, amber);
      indicator.position.set(s * 0.9, 1.08, 3.53);
      root.add(indicator);
    }
    const bumper = rbox(2.56, 0.36, 0.34, 0.1, dark);
    bumper.position.set(0, 0.88, 3.48);
    root.add(bumper);
    const lowerLip = box(1.7, 0.075, 0.28, chrome);
    lowerLip.position.set(0, 0.67, 3.48);
    root.add(lowerLip);
    const plate = new THREE.Mesh(
      new THREE.PlaneGeometry(0.56, 0.175),
      new THREE.MeshStandardMaterial({ map: createPlateTexture('鲁B·8K521', '', '#f2c230'), roughness: 0.55 }),
    );
    plate.position.set(0, 0.93, 3.665);
    root.add(plate);
    // roof light bar + marker lamps
    const visor = rbox(2.35, 0.13, 0.42, 0.05, paintDeep);
    visor.position.set(0, 3.38, 2.87);
    root.add(visor);
    for (let i = -2; i <= 2; i++) {
      const mark = box(0.12, 0.055, 0.055, amber);
      mark.position.set(i * 0.36, 3.44, 3.0);
      root.add(mark);
    }
  }

  // roof spoiler / deflector
  {
    const spoiler = rbox(2.25, 0.38, 1.45, 0.15, paint);
    spoiler.position.set(0, 3.56, 1.62);
    spoiler.rotation.x = 0.1;
    root.add(spoiler);
    const stripe = box(2.0, 0.035, 0.84, cream);
    stripe.position.set(0, 3.77, 1.8);
    stripe.rotation.x = 0.1;
    root.add(stripe);
    // air horns
    for (const s of [1, -1]) {
      const horn = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.075, 0.38, 12), chrome);
      horn.rotation.x = Math.PI / 2;
      horn.position.set(s * 0.55, 3.86, 2.2);
      horn.castShadow = true;
      root.add(horn);
    }
    const beaconBase = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.05, 16), dark);
    beaconBase.position.set(0.45, 3.86, 1.15);
    root.add(beaconBase);
    const beacon = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.085, 0.12, 16), amber);
    beacon.position.set(0.45, 3.94, 1.15);
    root.add(beacon);
    const antenna = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.018, 0.9, 6), dark);
    antenna.position.set(-0.9, 3.95, 1.2);
    root.add(antenna);
  }

  // chassis, tanks, stacks
  {
    for (const x of [-0.42, 0.42]) {
      const rail = box(0.15, 0.26, 5.5, dark);
      rail.position.set(x, 0.92, 0.2);
      root.add(rail);
    }
    // fifth wheel
    const plateFW = new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.7, 0.11, 28), steel);
    plateFW.position.set(0, 1.27, -1.05);
    plateFW.castShadow = true;
    root.add(plateFW);
    const neck = box(0.36, 0.16, 1.3, dark);
    neck.position.set(0, 1.08, -0.9);
    root.add(neck);
    // fuel tanks + straps
    for (const s of [1, -1]) {
      const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 1.55, 24), chrome);
      tank.rotation.x = Math.PI / 2;
      tank.position.set(s * 0.95, 0.72, 0.05);
      tank.castShadow = true;
      root.add(tank);
      for (const dz of [-0.45, 0.45]) {
        const strap = new THREE.Mesh(new THREE.CylinderGeometry(0.372, 0.372, 0.08, 24, 1, true), dark);
        strap.rotation.x = Math.PI / 2;
        strap.position.set(s * 0.95, 0.72, 0.05 + dz);
        root.add(strap);
      }
      const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.07, 12), dark);
      cap.position.set(s * 0.95, 1.09, 0.36);
      root.add(cap);
      // exhaust stack
      const stack = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.085, 2.1, 14), chrome);
      stack.position.set(s * 1.03, 2.15, 0.58);
      stack.castShadow = true;
      root.add(stack);
      const heat = new THREE.Mesh(new THREE.CylinderGeometry(0.099, 0.099, 0.75, 14, 1, true), dark);
      heat.position.set(s * 1.03, 1.72, 0.58);
      root.add(heat);
    }
    // rear fenders over tractor bogie
    const fender = rbox(2.42, 0.08, 2.55, 0.035, dark);
    fender.position.set(0, 1.18, -1.58);
    root.add(fender);
    for (const s of [1, -1]) {
      const flap = box(0.56, 0.7, 0.045, darkSoft);
      flap.position.set(s * 1.09, 0.56, -2.72);
      root.add(flap);
      const reflect = box(0.44, 0.065, 0.05, cream);
      reflect.position.set(s * 1.09, 0.78, -2.725);
      root.add(reflect);
    }
  }

  // wheels (tractor)
  const wheels: WheelVisual[] = [];
  const addWheel = (x: number, z: number, radius: number, width: number, steer: boolean, dual = false) => {
    const w = createWheel(radius, width, { tire: rubber, rim, hub }, dual);
    w.holder.position.set(x, radius, z);
    root.add(w.holder);
    wheels.push({ holder: w.holder, spinner: w.spinner, radius, steer });
  };
  for (const s of [1, -1]) {
    addWheel(s * 1.09, 1.8, 0.52, 0.34, true, false);
    addWheel(s * 1.07, -1.0, 0.52, 0.56, false, true);
    addWheel(s * 1.07, -2.1, 0.52, 0.56, false, true);
  }

  // ------------------------------------------------------------------ TRAILER
  const trailer = new THREE.Group();
  trailer.name = 'trailer';
  const trailerWheels: WheelVisual[] = [];
  {
    // main box
    const body = rbox(2.55, 2.78, 13.2, 0.05, whiteBody);
    body.position.set(0, 1.5, -5.6);
    trailer.add(body);
    // roof ribs
    for (let i = 0; i < 7; i++) {
      const rib = box(2.3, 0.026, 0.09, new THREE.MeshStandardMaterial({ color: 0xd9d4c8, roughness: 0.6, metalness: 0.3 }));
      rib.position.set(0, 2.905, -1.0 - i * 1.6);
      rib.castShadow = false;
      trailer.add(rib);
    }
    // livery panels
    const liveryMat = new THREE.MeshStandardMaterial({ map: createLiveryTexture(), roughness: 0.5, metalness: 0.05 });
    for (const s of [1, -1]) {
      const panel = new THREE.Mesh(new THREE.PlaneGeometry(13.0, 2.54), liveryMat);
      panel.position.set(s * 1.282, 1.58, -5.6);
      panel.rotation.y = s * Math.PI / 2;
      trailer.add(panel);
    }
    // lower chassis rails
    for (const x of [-0.44, 0.44]) {
      const rail = box(0.15, 0.22, 13.0, dark);
      rail.position.set(x, -0.03, -5.6);
      trailer.add(rail);
    }
    // fifth wheel coupling plate
    const coupler = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.4, 0.08, 20), steel);
    coupler.position.set(0, -0.12, 0);
    trailer.add(coupler);
    // landing gear
    for (const s of [1, -1]) {
      const leg = box(0.11, 0.92, 0.11, dark);
      leg.position.set(s * 0.82, -0.5, -2.9);
      trailer.add(leg);
      const foot = box(0.24, 0.055, 0.24, steel);
      foot.position.set(s * 0.82, -0.975, -2.9);
      trailer.add(foot);
      const brace = box(0.06, 0.06, 0.7, dark);
      brace.position.set(s * 0.82, -0.28, -2.62);
      brace.rotation.x = 0.6;
      trailer.add(brace);
    }
    // side underrun guard rails
    for (const s of [1, -1]) {
      for (const y of [-0.15, -0.44]) {
        const rail = box(0.055, 0.105, 4.0, chrome);
        rail.position.set(s * 1.23, y, -6.35);
        trailer.add(rail);
      }
      for (const z of [-4.6, -6.35, -8.1]) {
        const post = box(0.06, 0.55, 0.08, steel);
        post.position.set(s * 1.19, -0.31, z);
        trailer.add(post);
      }
      // rear mudguards
      const guard = box(0.62, 0.065, 3.25, darkSoft);
      guard.position.set(s * 1.08, -0.39, -10.0);
      trailer.add(guard);
      const flap = box(0.56, 0.62, 0.045, darkSoft);
      flap.position.set(s * 1.08, -0.62, -12.02);
      trailer.add(flap);
      const flapTrim = box(0.48, 0.06, 0.05, orange);
      flapTrim.position.set(s * 1.08, -0.42, -12.025);
      trailer.add(flapTrim);
    }
    // rear doors
    const rearZ = -12.212;
    for (const s of [1, -1]) {
      const door = rbox(1.16, 2.45, 0.045, 0.02, new THREE.MeshStandardMaterial({ color: 0xe8e2d5, roughness: 0.5, metalness: 0.05 }));
      door.position.set(s * 0.59, 1.53, rearZ);
      trailer.add(door);
      for (const dx of [-0.3, 0.3]) {
        const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.024, 2.4, 8), chrome);
        rod.position.set(s * 0.59 + dx, 1.53, rearZ - 0.055);
        trailer.add(rod);
        const bracket = box(0.12, 0.075, 0.06, steel);
        bracket.position.set(s * 0.59 + dx, 2.45, rearZ - 0.05);
        trailer.add(bracket);
      }
      const handle = box(0.3, 0.055, 0.055, chrome);
      handle.position.set(s * 0.59 + 0.45, 1.25, rearZ - 0.07);
      trailer.add(handle);
      // lights
      const tl = rbox(0.3, 0.14, 0.055, 0.025, tailRed);
      tl.position.set(s * 0.9, 0.72, rearZ - 0.01);
      trailer.add(tl);
      const ta = rbox(0.14, 0.1, 0.055, 0.02, tailAmber);
      ta.position.set(s * 1.18, 0.78, rearZ - 0.01);
      trailer.add(ta);
    }
    const seam = box(0.035, 2.43, 0.05, darkSoft);
    seam.position.set(0, 1.53, rearZ - 0.02);
    trailer.add(seam);
    const underrun = box(2.42, 0.16, 0.14, dark);
    underrun.position.set(0, 0.42, rearZ - 0.03);
    trailer.add(underrun);
    const rearPlate = new THREE.Mesh(
      new THREE.PlaneGeometry(0.52, 0.165),
      new THREE.MeshStandardMaterial({ map: createPlateTexture('鲁B·8K5挂', '', '#f2c230'), roughness: 0.55 }),
    );
    rearPlate.position.set(0, 0.64, rearZ - 0.09);
    rearPlate.rotation.y = Math.PI;
    trailer.add(rearPlate);
    // rear brand strip
    const rearBrandTex = canvasTexture(1024, 180, (ctx) => {
      ctx.clearRect(0, 0, 1024, 180);
      ctx.fillStyle = '#13344e';
      ctx.font = '900 104px "Arial Black", "Microsoft YaHei", sans-serif';
      ctx.textBaseline = 'middle';
      ctx.fillText('SHANHAI', 40, 92);
      ctx.fillStyle = '#e8682a';
      ctx.font = '900 82px "Microsoft YaHei", sans-serif';
      ctx.fillText('山海物流', 600, 96);
    });
    const rearBrand = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 0.39), new THREE.MeshStandardMaterial({
      map: rearBrandTex, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2,
    }));
    rearBrand.position.set(0, 2.32, rearZ - 0.03);
    rearBrand.rotation.y = Math.PI;
    trailer.add(rearBrand);
    // wheels: 3 axles
    for (const s of [1, -1]) {
      for (const z of [-8.95, -10.05, -11.15]) {
        const w = createWheel(0.5, 0.58, { tire: rubber, rim, hub }, true);
        w.holder.position.set(s * 1.08, -0.86, z);
        trailer.add(w.holder);
        trailerWheels.push({ holder: w.holder, spinner: w.spinner, radius: 0.5, steer: false });
      }
    }
  }

  // ---------------------------------------------------------- first-person cockpit
  let steeringWheel!: THREE.Group;
  {
    const dashMat = new THREE.MeshStandardMaterial({ color: 0x151b21, roughness: 0.58, metalness: 0.15 });
    const dashTopMat = new THREE.MeshStandardMaterial({ color: 0x1d2731, roughness: 0.52, metalness: 0.22 });
    const dash = rbox(2.12, 0.2, 0.62, 0.07, dashMat);
    dash.position.set(0, 2.34, 2.98);
    root.add(dash);
    const dashTop = rbox(2.08, 0.075, 0.68, 0.04, dashTopMat);
    dashTop.position.set(0, 2.445, 2.97);
    root.add(dashTop);
    // instrument binnacle + amber cluster strip in front of the (left-hand) driver
    const binnacle = rbox(0.48, 0.2, 0.3, 0.06, dark);
    binnacle.position.set(0.58, 2.56, 2.67);
    root.add(binnacle);
    // steering column and wheel (rotates visually with steering input)
    const column = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.055, 0.56, 10), dark);
    column.position.set(0.58, 2.39, 2.84);
    column.rotation.x = Math.PI / 2 - 0.42;
    root.add(column);
    const wheelMat = new THREE.MeshStandardMaterial({ color: 0x171c21, roughness: 0.5, metalness: 0.12, side: THREE.DoubleSide });
    steeringWheel = new THREE.Group();
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.225, 0.034, 10, 30), wheelMat);
    steeringWheel.add(rim);
    for (const a of [0, Math.PI, -Math.PI / 2]) {
      const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.036, 0.028), wheelMat);
      spoke.position.set(Math.cos(a) * 0.1, Math.sin(a) * 0.1, 0);
      spoke.rotation.z = a;
      steeringWheel.add(spoke);
    }
    const hubCap = new THREE.Mesh(new THREE.CylinderGeometry(0.066, 0.066, 0.05, 18), chrome);
    hubCap.rotation.x = Math.PI / 2;
    steeringWheel.add(hubCap);
    steeringWheel.position.set(0.58, 2.49, 2.58);
    steeringWheel.rotation.x = -0.42;
    root.add(steeringWheel);
    // A-pillars and roof header frame the windscreen
    for (const s of [1, -1]) {
      const pillar = box(0.11, 0.96, 0.12, darkSoft);
      pillar.position.set(s * 1.065, 3.0, 3.12);
      pillar.rotation.x = -0.46;
      root.add(pillar);
    }
    const header = rbox(2.2, 0.12, 0.16, 0.04, darkSoft);
    header.position.set(0, 3.29, 2.84);
    root.add(header);
  }

  root.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) {
      const mat = (o as THREE.Mesh).material as THREE.Material;
      if (!mat.transparent) { o.castShadow = true; o.receiveShadow = true; }
    }
  });
  trailer.traverse((o) => {
    if ((o as THREE.Mesh).isMesh) {
      const mat = (o as THREE.Mesh).material as THREE.Material;
      if (!mat.transparent) { o.castShadow = true; o.receiveShadow = true; }
    }
  });

  return { root, trailer, wheels, trailerWheels, hitchHeight: 1.36, glass: glassParts, steeringWheel };
}
