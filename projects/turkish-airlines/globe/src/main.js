// Card v2: stylized bright globe, real Turkish Airlines network, continent by continent.
import * as THREE from 'three';
import ThreeGlobe from 'three-globe';
import { feature } from 'topojson-client';
import world from 'world-atlas/countries-110m.json';
import DEST from './destinations.json';

const FPS = 30;
const W = innerWidth, H = innerHeight;
const RED = '#c90119';
const IST = { lat: 41.2753, lng: 28.7519 };            // Istanbul Airport (IST)
// Same times as src/theme.ts and sound/soundtrack.py
const T = { EU: 2, AS: 5, AF: 8, AM: 11, FULL: 14 };
const GROUP = { EU: 'EU', AS: 'AS', OC: 'AS', AF: 'AF', NA: 'AM', SA: 'AM' };

const rad = (d) => d * Math.PI / 180;
const angDist = (a, b) => 2 * Math.asin(Math.sqrt(Math.sin(rad(b.lat - a.lat) / 2) ** 2 +
  Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(rad(b.lng - a.lng) / 2) ** 2));
const ease = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);

// one wave per continent, nearest city first: the network grows outward from Istanbul
const routes = [];
for (const g of ['EU', 'AS', 'AF', 'AM']) {
  const list = DEST.filter((d) => GROUP[d.continent] === g).map((d) => ({ ...d, dist: angDist(IST, d) })).sort((a, b) => a.dist - b.dist);
  list.forEach((d, i) => routes.push({
    group: g, name: d.city, lat: d.lat, lng: d.lng,
    startLat: d.lat, startLng: d.lng, endLat: IST.lat, endLng: IST.lng,  // drawn from the far end: a dash gap grows it out of IST
    t0: T[g] + 0.15 + 2.0 * Math.pow(i / Math.max(1, list.length - 1), 0.8),
    dur: 0.45 + 0.55 * d.dist / Math.PI,
  }));
}
const prog = (r, t) => ease((t - r.t0) / r.dur);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.setClearColor(new THREE.Color('#f2f4f7'));
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 1, 10000);
scene.add(camera);
scene.add(new THREE.AmbientLight(0xffffff, 2.2));
const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(-1, 1.2, 2); camera.add(key);

const countries = feature(world, world.objects.countries).features;
const globe = new ThreeGlobe({ animateIn: false })
  .globeMaterial(new THREE.MeshPhongMaterial({ color: new THREE.Color('#c6d3e0'), shininess: 6 }))
  .showAtmosphere(true).atmosphereColor('#a9c4ff').atmosphereAltitude(0.12)
  .polygonsData(countries).polygonCapColor(() => '#ffffff').polygonSideColor(() => 'rgba(190,200,212,0.9)')
  .polygonStrokeColor(() => '#d9e0e8').polygonAltitude(0.006).polygonsTransitionDuration(0)
  .arcsData(routes).arcStroke(0.5).arcAltitudeAutoScale(0.32).arcCurveResolution(96)
  .arcDashLength(1).arcDashGap(2).arcDashAnimateTime(0).arcsTransitionDuration(0)
  .pointsData([]).pointColor(() => RED).pointAltitude(0.008).pointRadius((d) => d.r).pointsMerge(false).pointsTransitionDuration(0);
scene.add(globe);

// Istanbul pulse rings (own mesh: deterministic per frame)
const rings = [0, 1, 2].map(() => {
  const m = new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 96), new THREE.MeshBasicMaterial({ color: RED, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
  const p = globe.getCoords(IST.lat, IST.lng, 0.012); m.position.set(p.x, p.y, p.z); m.lookAt(0, 0, 0); globe.add(m); return m;
});

// camera keys: [t, lat, lng, alt]
const KEYS = [
  [0, 40, 29, 0.75], [1.7, 40.5, 29, 0.65],
  [2.5, 45, 19, 1.5], [4.6, 46, 17, 1.6],
  [5.5, 33, 62, 3.0], [7.6, 31, 70, 3.2],
  [8.5, 14, 27, 2.9], [10.6, 11, 25, 3.0],
  [11.5, 36, -22, 4.2], [13.7, 36, -28, 4.4],
  [14.35, 28, 6, 6.0], [15, 28, 0, 6.3],
];
function camAt(t) {
  let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
  const a = KEYS[i], b = KEYS[i + 1];
  let u = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0])));
  u = u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2;
  return a.map((v, k) => v + (b[k] - v) * u);
}

window.setFrame = async (f) => {
  const t = f / FPS;
  const [, la, ln, alt] = camAt(t);
  const p = globe.getCoords(la, ln, alt); camera.position.set(p.x, p.y, p.z); camera.up.set(0, 1, 0); camera.lookAt(0, 0, 0);
  const flash = t >= T.FULL ? Math.max(0, 1 - (t - T.FULL) / 0.5) : 0;      // the hit: every route flares once
  globe.arcColor(() => flash > 0 ? `rgba(255,${Math.round(90 * flash)},${Math.round(100 * flash)},1)` : RED)
    .arcStroke(0.12 * alt * (1 + 0.8 * flash))
    .arcDashInitialGap((r) => 1 - prog(r, t));
  const pts = routes.filter((r) => prog(r, t) >= 1).map((r) => ({ lat: r.lat, lng: r.lng, r: 0.07 * alt }));
  pts.push({ lat: IST.lat, lng: IST.lng, r: 0.15 * alt });
  globe.pointsData(pts);
  const scale = Math.max(1.2, alt * 3.2);                        // rings keep a similar screen size
  rings.forEach((m, k) => {
    const s = ((t - k * 0.6) % 1.8 + 1.8) % 1.8 / 1.8;           // a pulse every 0.6 s
    const on = t < T.EU + 0.6 && t >= k * 0.6 ? 1 : 0;
    m.scale.setScalar(0.2 + s * scale); m.material.opacity = on * (1 - s) * 0.9;
  });
  await new Promise((r) => setTimeout(r, 40));
  renderer.render(scene, camera);
};
let ready = false;
globe.onGlobeReady(() => { ready = true; });
setTimeout(() => { window.ready = true; }, 2500);
window.ROUTES = routes.map((r) => [r.group, r.name, +r.t0.toFixed(2)]);
