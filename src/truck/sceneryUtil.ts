export { clamp, easeInOut, mulberry32 } from '../core/utils';
import * as THREE from 'three';

/** Tiny helper kept for future sprite effects; returns a THREE.Sprite. */
export function createGlowSprite(map: THREE.Texture, color: number, scale: number, opacity = 0.7) {
  const mat = new THREE.SpriteMaterial({ map, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending });
  const sp = new THREE.Sprite(mat);
  sp.scale.setScalar(scale);
  return sp;
}
