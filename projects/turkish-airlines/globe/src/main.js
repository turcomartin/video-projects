// Card v2: stylized bright globe, real Turkish Airlines network, continent by continent.
import * as THREE from 'three';
import ThreeGlobe from 'three-globe';
import { feature } from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import DEST from './destinations.json';

const FPS = 30;
const W = innerWidth, H = innerHeight;
const RED = '#c90119';
const IST = { lat: 41.2753, lng: 28.7519 };            // Istanbul Airport (IST)
// Same times as src/theme.ts and sound/soundtrack.py
const T = { SPACE: 1.2, EU: 2, AS: 4, AF: 6, AM: 8, FULL: 10 };
const NEXT = { EU: 'AS', AS: 'AF', AF: 'AM', AM: 'FULL' };
const HERO = { EU: ['London', 'Paris', 'Rome'], AS: ['Dubai', 'Tokyo', 'Singapore', 'Sydney'], AF: ['Cairo', 'Lagos', 'Nairobi', 'Cape Town'], AM: ['New York City', 'Mexico City', 'Los Angeles', 'São Paulo'] };
const SHOWN = { 'New York City': 'New York' };
const GROUP = { EU: 'EU', AS: 'AS', OC: 'AS', AF: 'AF', NA: 'AM', SA: 'AM' };

const rad = (d) => d * Math.PI / 180;
const angDist = (a, b) => 2 * Math.asin(Math.sqrt(Math.sin(rad(b.lat - a.lat) / 2) ** 2 +
  Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(rad(b.lng - a.lng) / 2) ** 2));
const ease = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);

// a route = points on the great circle, raised by a low sine profile: it never dips under the surface,
// and it stays close to the globe, so routes near the edge of the globe do not loop into knots
function greatCircle(a, b, dist, lift = 1) {
  const v = (p) => [Math.cos(rad(p.lat)) * Math.cos(rad(p.lng)), Math.cos(rad(p.lat)) * Math.sin(rad(p.lng)), Math.sin(rad(p.lat))];
  const A = v(a), B = v(b), h = (0.02 + 0.1 * dist / Math.PI) * lift, n = 160, out = [];
  for (let k = 0; k <= n; k++) {
    const s = k / n, w1 = Math.sin((1 - s) * dist) / Math.sin(dist), w2 = Math.sin(s * dist) / Math.sin(dist);
    const x = w1 * A[0] + w2 * B[0], y = w1 * A[1] + w2 * B[1], z = w1 * A[2] + w2 * B[2];
    out.push([Math.asin(z) * 180 / Math.PI, Math.atan2(y, x) * 180 / Math.PI, 0.008 + h * Math.sin(Math.PI * s)]);
  }
  return out;
}

// one wave per continent, nearest city first: the network grows outward from Istanbul
const routes = [];
for (const g of ['EU', 'AS', 'AF', 'AM']) {
  HERO[g].forEach((name, i) => {
    const d = DEST.find((x) => x.city === name); const dist = angDist(IST, d);
    routes.push({ group: g, name: SHOWN[name] || name, lat: d.lat, lng: d.lng, dist,
      startLat: IST.lat, startLng: IST.lng, endLat: d.lat, endLng: d.lng,
      t0: T[g] + 0.15 + 0.25 * i, dur: 0.45 + 0.4 * dist / Math.PI, pts: greatCircle(IST, d, dist, name === 'Sydney' ? 1.7 : 1).reverse() });   // path dashes grow from the last point: last = IST
  });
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
  .pathsData(routes).pathPoints((r) => r.pts).pathPointLat((p) => p[0]).pathPointLng((p) => p[1]).pathPointAlt((p) => p[2])
  .pathResolution(1).pathColor(() => RED).pathStroke(0.5)
  .pathDashLength(1).pathDashGap(2).pathDashAnimateTime(0).pathTransitionDuration(0)
  .pointsData([]).pointColor(() => RED).pointAltitude(0.008).pointRadius((d) => d.r).pointsMerge(false).pointsTransitionDuration(0);
scene.add(globe);

// Istanbul pulse rings (own mesh: deterministic per frame)
const rings = [0, 1, 2].map(() => {
  const m = new THREE.Mesh(new THREE.RingGeometry(0.86, 1, 96), new THREE.MeshBasicMaterial({ color: RED, transparent: true, side: THREE.DoubleSide, depthWrite: false }));
  const p = globe.getCoords(IST.lat, IST.lng, 0.012); m.position.set(p.x, p.y, p.z); m.lookAt(0, 0, 0); globe.add(m); return m;
});

// camera keys: [t, lat, lng, alt]
const KEYS = [
  [1.2, 41.2753, 28.7519, 0.12], [1.55, 41.2753, 28.7519, 0.2], [2.0, 42, 25, 1.1],
  [2.5, 45, 15, 1.5], [3.8, 46, 13, 1.6],
  [4.45, 12, 86, 5.5], [5.8, 10, 90, 5.6],
  [6.45, -5, 24, 4.4], [7.8, -7, 23, 4.5],
  [8.45, 25, -46, 6.3], [9.8, 24, -49, 6.4],
  [10.3, 22, 15, 7.4], [11, 20, 55, 8.0],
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
  const flash = t >= T.FULL ? Math.max(0, 1 - (t - T.FULL) / 0.5) : 0;
  const section = t < T.EU ? 'HOOK' : t < T.AS ? 'EU' : t < T.AF ? 'AS' : t < T.AM ? 'AF' : t < T.FULL ? 'AM' : 'FULL';      // the hit: every route flares once
  // a route whose city is on the far side of the globe would hook over the edge: hide it in that shot
  const cam = camera.position.clone().normalize();
  const facing = (r) => { const c = globe.getCoords(r.lat, r.lng, 0); const d = new THREE.Vector3(c.x, c.y, c.z).normalize().dot(cam);
    return d > (section === 'FULL' ? 0.0 : r.group === section ? 0.12 : 0.45); };   // full shot: the spin brings each city's route in as the city turns to the front
  globe.pathColor((r) => facing(r) ? RED : 'rgba(201,1,25,0)')
    .pathStroke((1.6 + 0.6 * alt) * (1 + 0.8 * flash))
    .pathDashInitialGap((r) => 1 - prog(r, t));
  const pts = routes.filter((r) => prog(r, t) >= 1 && facing(r)).map((r) => ({ lat: r.lat, lng: r.lng, r: 0.1 * alt }));
  pts.push({ lat: IST.lat, lng: IST.lng, r: (t < T.EU ? 0.25 : 0.15) * alt });
  globe.pointsData(pts);
  const scale = Math.max(1.2, alt * 3.2);                        // rings keep a similar screen size
  rings.forEach((m, k) => {
    const s = ((t - k * 0.6) % 1.8 + 1.8) % 1.8 / 1.8;           // a pulse every 0.6 s
    const on = t >= T.SPACE + 0.3 + k * 0.6 && t < T.EU + 1.2 ? 1 : 0;
    m.scale.setScalar(0.2 + s * scale); m.material.opacity = on * (1 - s) * 0.9;
  });
  await new Promise((r) => setTimeout(r, 40));
  renderer.render(scene, camera);
  // screen positions for the city names (drawn in the edit, crisp)
  const proj = (lat, lng) => {
    const c = globe.getCoords(lat, lng, 0.01); const v = new THREE.Vector3(c.x, c.y, c.z);
    const front = v.clone().normalize().dot(camera.position.clone().sub(v)) > 0;
    v.project(camera); return { x: (v.x + 1) / 2, y: (1 - v.y) / 2, front };
  };
  const labels = routes.filter((r) => r.group === section && t >= r.t0 + r.dur).map((r) => ({ name: r.name, age: +(t - r.t0 - r.dur).toFixed(3), ...proj(r.lat, r.lng) }));
  return { t, ist: proj(IST.lat, IST.lng), labels };
};
let ready = false;
globe.onGlobeReady(() => { ready = true; });
setTimeout(() => { window.ready = true; }, 2500);
window.ROUTES = routes.map((r) => [r.group, r.name, +r.t0.toFixed(2)]);
