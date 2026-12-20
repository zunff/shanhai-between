import * as THREE from 'three';

export interface SkyOptions {
  topColor: string;
  horizonColor: string;
  bottomColor: string;
  sunColor: string;
  cloudColor: string;
  sunDir: [number, number, number];
  sunLightColor: string;
  sunIntensity: number;
  hemiSky: string;
  hemiGround: string;
  hemiIntensity: number;
  fogColor: string;
  fogDensity: number;
  exposure: number;
  cloudAmount: number;
  cloudSpeed?: number;
  envIntensity?: number;
  skyRadius?: number;
}

const SKY_VERTEX = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = normalize(position);
  vec4 mv = viewMatrix * vec4(position + cameraPosition, 1.0);
  gl_Position = projectionMatrix * mv;
}
`;

const SKY_FRAGMENT = /* glsl */ `
precision highp float;
uniform vec3 uTop;
uniform vec3 uHorizon;
uniform vec3 uBottom;
uniform vec3 uSunColor;
uniform vec3 uCloudColor;
uniform vec3 uSunDir;
uniform float uTime;
uniform float uCloudAmount;
uniform float uCloudSpeed;
varying vec3 vDir;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.52;
  mat2 rot = mat2(0.86, 0.5, -0.5, 0.86);
  for (int i = 0; i < 5; i++) { v += a * noise(p); p = rot * p * 2.03 + vec2(11.7, 5.3); a *= 0.5; }
  return v;
}
void main() {
  vec3 d = normalize(vDir);
  float h = d.y;
  vec3 col = mix(uHorizon, uTop, pow(clamp(h, 0.0, 1.0), 0.48));
  col = mix(col, uBottom, smoothstep(0.0, -0.22, h));
  vec3 sd3 = normalize(uSunDir);
  float sd = max(dot(d, sd3), 0.0);
  float horizonBand = 1.0 - smoothstep(-0.02, 0.42, abs(h));
  // warm scattering near sun and horizon
  col += uSunColor * pow(sd, 5.0) * 0.22 * (0.4 + 0.6 * horizonBand);
  col = mix(col, uSunColor * 1.08, pow(sd, 16.0) * 0.18 * horizonBand);
  // clouds projected on a high dome
  if (h > 0.015) {
    vec2 cuv = d.xz / (h + 0.16) * 0.82 + vec2(uTime * uCloudSpeed, uTime * uCloudSpeed * 0.35);
    float base = fbm(cuv * 1.35);
    float detail = fbm(cuv * 3.1 + base * 1.7 + 4.2);
    float cl = smoothstep(0.49, 0.74, base * 0.72 + detail * 0.42);
    cl *= smoothstep(0.015, 0.17, h) * (1.0 - smoothstep(0.55, 0.95, h) * 0.45);
    float lit = pow(sd, 3.0) * 0.75 + 0.35;
    vec3 cloudCol = mix(uCloudColor * 0.78, uCloudColor * 1.25, lit);
    cloudCol += uSunColor * pow(sd, 28.0) * 0.8;
    col = mix(col, cloudCol, cl * uCloudAmount);
  }
  // sun disc + halo
  col += uSunColor * (pow(sd, 2600.0) * 15.0 + pow(sd, 190.0) * 1.25 + pow(sd, 38.0) * 0.25);
  // subtle dither to avoid banding
  float n = hash(gl_FragCoord.xy + fract(uTime) * 13.0) - 0.5;
  col += n * (1.0 / 255.0);
  gl_FragColor = vec4(max(col, 0.0), 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}
`;

export class SkySystem {
  readonly sunDir = new THREE.Vector3();
  readonly sunLight: THREE.DirectionalLight;
  readonly hemiLight: THREE.HemisphereLight;
  readonly mesh: THREE.Mesh;
  readonly material: THREE.ShaderMaterial;
  readonly target = new THREE.Vector3();
  private envRT: THREE.WebGLRenderTarget | null = null;

  constructor(public renderer: THREE.WebGLRenderer, public scene: THREE.Scene, public options: SkyOptions) {
    this.sunDir.set(...options.sunDir).normalize();
    this.material = new THREE.ShaderMaterial({
      uniforms: {
        uTop: { value: new THREE.Color(options.topColor) },
        uHorizon: { value: new THREE.Color(options.horizonColor) },
        uBottom: { value: new THREE.Color(options.bottomColor) },
        uSunColor: { value: new THREE.Color(options.sunColor) },
        uCloudColor: { value: new THREE.Color(options.cloudColor) },
        uSunDir: { value: this.sunDir.clone() },
        uTime: { value: 0 },
        uCloudAmount: { value: options.cloudAmount },
        uCloudSpeed: { value: options.cloudSpeed ?? 0.006 },
      },
      vertexShader: SKY_VERTEX,
      fragmentShader: SKY_FRAGMENT,
      side: THREE.BackSide,
      depthWrite: false,
      depthTest: false,
      fog: false,
      toneMapped: true,
    });
    const radius = options.skyRadius ?? 900;
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 28), this.material);
    this.mesh.scale.setScalar(radius);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = -1000;
    this.mesh.name = 'sky';
    scene.add(this.mesh);

    scene.fog = new THREE.FogExp2(new THREE.Color(options.fogColor), options.fogDensity);
    scene.background = new THREE.Color(options.bottomColor);

    this.hemiLight = new THREE.HemisphereLight(options.hemiSky, options.hemiGround, options.hemiIntensity);
    scene.add(this.hemiLight);

    this.sunLight = new THREE.DirectionalLight(options.sunLightColor, options.sunIntensity);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.set(2048, 2048);
    const sc = this.sunLight.shadow.camera;
    sc.left = -75; sc.right = 75; sc.top = 75; sc.bottom = -75; sc.near = 1; sc.far = 360;
    this.sunLight.shadow.bias = -0.00025;
    this.sunLight.shadow.normalBias = 0.06;
    scene.add(this.sunLight);
    scene.add(this.sunLight.target);
    this.target.set(0, 0, 0);

    this.generateEnvironment();
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = options.exposure;
  }

  private generateEnvironment() {
    try {
      const envScene = new THREE.Scene();
      const mat = this.material.clone();
      mat.uniforms = THREE.UniformsUtils.clone(this.material.uniforms);
      mat.uniforms.uTime.value = 3.1;
      const dome = new THREE.Mesh(new THREE.SphereGeometry(48, 32, 20), mat);
      envScene.add(dome);
      // warm ground bounce below horizon so metallic surfaces have something to reflect
      const ground = new THREE.Mesh(
        new THREE.CircleGeometry(46, 24),
        new THREE.MeshBasicMaterial({ color: new THREE.Color(this.options.hemiGround).multiplyScalar(0.75), side: THREE.DoubleSide }),
      );
      ground.rotation.x = -Math.PI / 2;
      ground.position.y = -2.5;
      envScene.add(ground);
      const pmrem = new THREE.PMREMGenerator(this.renderer);
      const rt = pmrem.fromScene(envScene, 0.035);
      this.scene.environment = rt.texture;
      this.scene.environmentIntensity = this.options.envIntensity ?? 0.62;
      this.envRT = rt;
      pmrem.dispose();
      dome.geometry.dispose();
      mat.dispose();
      ground.geometry.dispose();
      (ground.material as THREE.Material).dispose();
    } catch (err) {
      console.warn('Sky environment generation failed', err);
    }
  }

  update(dt: number, _elapsed: number, time: number, camera: THREE.Camera, focus: THREE.Vector3) {
    this.material.uniforms.uTime.value = time;
    this.mesh.position.copy(camera.position);
    this.target.lerp(focus, 0.2);
    this.sunLight.target.position.copy(this.target);
    this.sunLight.position.copy(this.target).addScaledVector(this.sunDir, 160);
    this.sunLight.target.updateMatrixWorld();
    this.renderer.toneMappingExposure = this.options.exposure;
  }

  dispose() {
    this.mesh.geometry.dispose();
    this.material.dispose();
    this.envRT?.dispose();
  }
}

/** shared warm golden-hour palette for the truck chapter */
export const TRUCK_SKY: SkyOptions = {
  topColor: '#1d3f7a',
  horizonColor: '#ffbf85',
  bottomColor: '#b77f63',
  sunColor: '#ffd08a',
  cloudColor: '#ffe3c4',
  sunDir: [-0.52, 0.215, -0.82],
  sunLightColor: '#ffd2a1',
  sunIntensity: 3.6,
  hemiSky: '#9fb9e8',
  hemiGround: '#5d5142',
  hemiIntensity: 1.05,
  fogColor: '#e0aa82',
  fogDensity: 0.00175,
  exposure: 1.02,
  cloudAmount: 0.62,
  envIntensity: 0.72,
};

/** clear Jiangnan afternoon palette for the canal chapter */
export const SHIP_SKY: SkyOptions = {
  topColor: '#275fa8',
  horizonColor: '#f6d7a8',
  bottomColor: '#93a99c',
  sunColor: '#ffe2a6',
  cloudColor: '#ffeed8',
  sunDir: [0.62, 0.39, -0.24],
  sunLightColor: '#ffe6c0',
  sunIntensity: 3.85,
  hemiSky: '#b6d6f1',
  hemiGround: '#6e644c',
  hemiIntensity: 0.95,
  fogColor: '#d3ddcb',
  fogDensity: 0.00145,
  exposure: 0.97,
  cloudAmount: 0.32,
  envIntensity: 0.7,
};
