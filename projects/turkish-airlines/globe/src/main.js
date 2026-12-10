import * as THREE from 'three';
import ThreeGlobe from 'three-globe';
import { IST, CITIES } from './cities.js';

const FPS = 30;
const q = new URLSearchParams(location.search);
const VARIANT = q.get('v') || 'A';
const W = innerWidth, H = innerHeight;
const RED = '#c90119';

// ---- timing (seconds). Same numbers as the shot list and sound/soundtrack.py
const T_IST = 5.0, T_FIRST = 5.3, T_LAST = 13.7;
const rad = (d) => d * Math.PI / 180;
function angDist(a, b) {
  const s = Math.sin(rad(b.lat - a.lat) / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(rad(b.lng - a.lng) / 2) ** 2;
  return 2 * Math.asin(Math.sqrt(s));            // radians
}
// near first, east before west: the routes spread out "city by city"
const routes = CITIES.map((c) => ({ c, d: angDist(IST, c) }))
  .sort((a, b) => (a.d * 57.3 - 0.25 * (a.c.lng - IST.lng)) - (b.d * 57.3 - 0.25 * (b.c.lng - IST.lng)))
  .map((r, i, all) => ({
    // drawn from the destination end so a dash gap can grow the line out of Istanbul
    startLat: r.c.lat, startLng: r.c.lng, endLat: IST.lat, endLng: IST.lng, name: r.c.name,
    lat: r.c.lat, lng: r.c.lng,
    t0: T_FIRST + (T_LAST - T_FIRST) * Math.pow(i / (all.length - 1), 0.6),
    dur: 0.7 + 0.9 * r.d / Math.PI,
  }));
const ease = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const prog = (r, t) => ease((t - r.t0) / r.dur);

// ---- scene
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.setClearColor(new THREE.Color('#040817'));
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 1, 10000);
scene.add(new THREE.AmbientLight(0xffffff, 1));

const globe = new ThreeGlobe({ animateIn: false })
  .globeImageUrl('tex/earth-night-grade.jpg')
  .globeMaterial(new THREE.MeshBasicMaterial({ color: new THREE.Color(1, 1, 1) }))
  .showAtmosphere(true).atmosphereColor('#3d6dff').atmosphereAltitude(0.16)
  .arcsData(routes).arcColor(() => ['#ff8a96', RED]).arcStroke(0.42)
  .arcAltitudeAutoScale(0.2).arcCurveResolution(96)
  .arcDashLength(1).arcDashGap(2).arcDashAnimateTime(0).arcsTransitionDuration(0)
  .pointsData([]).pointColor(() => '#ff3b52').pointAltitude(0.004).pointRadius((d) => d.r)
  .pointsMerge(false).pointsTransitionDuration(0);
scene.add(globe);

// ---- camera keyframes: [t, camLat, camLng, alt, lookBlend(0 = look at surface point, 1 = globe center), lookLat, lookLng]
const KEYS = {
  A: [[0, 20, 24, 1.15, 0, 47, 28], [5, 23, 28, 1.05, 0, 47, 29], [13, 26, 20, 5.2, 1, 0, 0], [15, 26, 14, 5.6, 1, 0, 0]],
  B: [[0, 28, 62, 5.6, 1, 0, 0], [15, 26, 2, 5.0, 1, 0, 0]],
}[VARIANT];
function camAt(t) {
  let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
  const a = KEYS[i], b = KEYS[i + 1];
  let u = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0])));
  u = VARIANT === 'B' ? u : u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2;   // B: steady spin
  return a.map((v, k) => v + (b[k] - v) * u);
}
function setCamera(t) {
  const [, la, ln, alt, blend, lla, lln] = camAt(t);
  const p = globe.getCoords(la, ln, alt); camera.position.set(p.x, p.y, p.z);
  const s = globe.getCoords(lla, lln, 0);
  const look = new THREE.Vector3(s.x, s.y, s.z).multiplyScalar(1 - blend);
  camera.up.set(0, 1, 0); camera.lookAt(look);
}

window.setFrame = async (f) => {
  const t = f / FPS;
  setCamera(t);
  globe.arcDashInitialGap((r) => 1 - prog(r, t));
  const pts = routes.filter((r) => prog(r, t) >= 1).map((r) => ({ lat: r.lat, lng: r.lng, r: 0.2 }));
  if (t >= T_IST) pts.push({ lat: IST.lat, lng: IST.lng, r: 0.32 + 0.3 * Math.max(0, 1 - (t - T_IST) / 0.5) });
  globe.pointsData(pts);
  await new Promise((r) => setTimeout(r, 40));     // three-globe digests changes after a short debounce
  renderer.render(scene, camera);
};
globe.onGlobeReady(() => setTimeout(() => { window.ready = true; }, 300));
window.ROUTES = routes.map((r) => [r.name, +r.t0.toFixed(2), +(r.t0 + r.dur).toFixed(2)]);
