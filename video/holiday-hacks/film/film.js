/* Deterministic Orbura evidence-film timeline. The renderer seeks absolute time. */
const SCENES = [
  { id: 'scene1', key: 'CHECK-IN', start: 0, end: 13 },
  { id: 'scene2', key: 'BOUNDARY', start: 13, end: 36.5 },
  { id: 'scene3', key: 'DATASET', start: 36.5, end: 60 },
  { id: 'scene4', key: 'ADAPTION', start: 60, end: 83.5 },
  { id: 'scene5', key: 'PUBLIC EVIDENCE', start: 83.5, end: 104 },
  { id: 'scene6', key: 'OPEN EVIDENCE', start: 104, end: 125.5 },
];
const DURATION = 125.5;
const $ = (id) => document.getElementById(id);
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const smooth = (p) => { p = clamp(p); return p * p * (3 - 2 * p); };
const eo = (p) => { p = clamp(p); return 1 - Math.pow(1 - p, 3); };
const eio = (p) => { p = clamp(p); return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
const lerp = (a, b, p) => a + (b - a) * p;
function opacity(el, p) { if (el) el.style.opacity = String(clamp(p)); }
function enter(el, p, x = 0, y = 42, scale = 1) {
  if (!el) return;
  const q = eo(p);
  el.style.opacity = String(q);
  el.style.transform = `translate(${x * (1 - q)}px, ${y * (1 - q)}px) scale(${scale})`;
}
function stampIn(el, p, baseRot = -9) {
  if (!el) return;
  const q = eio(p);
  const impact = q > .78 ? 1 + Math.sin(((q - .78) / .22) * Math.PI) * .045 : 1;
  el.style.opacity = String(clamp(q * 1.4));
  el.style.transform = `rotate(${baseRot}deg) scale(${lerp(2.2, 1, q) * impact})`;
}
function lineIn(el, p) {
  if (!el) return;
  const q = eo(p);
  el.style.opacity = String(q);
  el.style.transform = `translateY(${(1 - q) * 10}px)`;
}
const els = {
  progress: [...document.querySelectorAll('#progressRail span i')],
  kicker: $('sceneKicker'),
  s1: { phone: $('s1Phone'), phoneImg: document.querySelector('#s1Phone img'), card: $('s1MessageCard'), line: $('s1BoundaryLine'), stamp: $('s1Stamp') },
  s2: { title: $('s2Title'), rail: $('s2RailLine'), packet: $('s2Packet'), forbidden: $('s2Forbidden'), verdict: $('s2Verdict'), nodes: [$('nPatient'), $('nPolicy'), $('nModel'), $('nRecord'), $('nClinician')] },
  s3: { title: $('s3Title'), rows: [$('rowA'), $('rowB'), $('rowC')], panel: $('s3ConstraintPanel'), constraints: [$('c1'), $('c2'), $('c3'), $('c4')], terminal: $('s3Terminal'), lines: [$('v1'), $('v2'), $('v3'), $('v4')], pass: $('s3Pass') },
  s4: { title: $('s4Title'), json: $('s4JsonCard'), a1: $('s4ArrowOne'), a2: $('s4ArrowTwo'), dataset: $('s4DatasetCard'), experiment: $('s4ExperimentCard'), status: $('s4Status'), recipe: $('s4Recipe'), augment: $('s4Augment') },
  s5: { browser: $('s5Browser'), image: $('s5EvidenceImage'), note1: $('s5NoteOne'), note2: $('s5NoteTwo') },
  s6: { metrics: [$('mRows'), $('mZero'), $('mEsc'), $('mModel')], statement: $('s6Statement'), disclosure: $('s6Disclosure'), footer: $('s6Footer') },
};
function resetScene(el) {
  Object.values(el).flat().forEach((node) => {
    if (!node || !node.style) return;
    node.style.opacity = '';
    node.style.transform = '';
  });
}
function sceneState(t) {
  let active = SCENES[SCENES.length - 1];
  for (const scene of SCENES) {
    if (t >= scene.start && t < scene.end) { active = scene; break; }
  }
  SCENES.forEach((scene) => {
    const node = $(scene.id);
    node.classList.toggle('active', scene === active);
    node.style.opacity = scene === active ? '1' : '0';
  });
  els.kicker.textContent = active.key;
  SCENES.forEach((scene, i) => {
    const fill = els.progress[i];
    fill.style.width = `${(t >= scene.end ? 1 : t < scene.start ? 0 : (t - scene.start) / (scene.end - scene.start)) * 100}%`;
  });
  return active;
}
function renderScene1(t) {
  t = 0 + (t - 0) * (15 / 13);
  enter(els.s1.phone, ramp(t, .2, 2.0), -90, 20);
  const scrollP = smooth(ramp(t, 4.0, 13.2));
  const img = els.s1.phoneImg;
  const overflow = Math.max(0, img.getBoundingClientRect().height - 760);
  img.style.transform = `translateY(${-Math.min(130, overflow) * scrollP}px)`;
  enter(els.s1.card, ramp(t, 2.1, 4.0), 60, 36);
  enter(els.s1.line, ramp(t, 5.0, 6.8), 40, 20);
  stampIn(els.s1.stamp, ramp(t, 9.0, 10.3), -8);
}
function renderScene2(t) {
  t = 15 + (t - 13) * (19 / 23.5);
  enter(els.s2.title, ramp(t, 15.2, 16.7), 0, 34);
  els.s2.nodes.forEach((node, i) => enter(node, ramp(t, 17.0 + i * .55, 18.2 + i * .55), 0, 40));
  const railP = smooth(ramp(t, 17.2, 21.2));
  els.s2.rail.style.transform = `scaleX(${railP})`;
  els.s2.rail.style.opacity = String(.15 + .55 * railP);
  const packetP = smooth(ramp(t, 20.2, 27.0));
  const x = lerp(220, 1568, packetP);
  els.s2.packet.style.transform = `translateX(${x - 220}px)`;
  opacity(els.s2.packet, ramp(t, 20.0, 20.5) * (1 - ramp(t, 28.0, 29.0)));
  enter(els.s2.forbidden, ramp(t, 25.0, 26.7), -30, 30);
  enter(els.s2.verdict, ramp(t, 27.5, 29.3), 30, 30);
}
function renderScene3(t) {
  t = 34 + (t - 36.5) * (20 / 23.5);
  enter(els.s3.title, ramp(t, 34.2, 35.7), 0, 34);
  els.s3.rows.forEach((row, i) => enter(row, ramp(t, 36.0 + i * .8, 37.2 + i * .8), -45, 22));
  enter(els.s3.panel, ramp(t, 38.0, 39.2), 55, 20);
  els.s3.constraints.forEach((row, i) => lineIn(row, ramp(t, 39.6 + i * .45, 40.2 + i * .45)));
  enter(els.s3.terminal, ramp(t, 43.0, 44.4), 0, 60);
  els.s3.lines.forEach((line, i) => lineIn(line, ramp(t, 45.0 + i * .7, 45.6 + i * .7)));
  stampIn(els.s3.pass, ramp(t, 49.6, 50.8), -8);
}
function renderScene4(t) {
  t = 54 + (t - 60) * (22 / 23.5);
  enter(els.s4.title, ramp(t, 54.2, 55.8), 0, 34);
  enter(els.s4.json, ramp(t, 56.4, 57.7), -55, 20);
  opacity(els.s4.a1, ramp(t, 58.4, 59.0));
  enter(els.s4.dataset, ramp(t, 59.0, 60.4), 0, 34);
  opacity(els.s4.a2, ramp(t, 61.0, 61.6));
  enter(els.s4.experiment, ramp(t, 61.5, 63.0), 55, 20);
  enter(els.s4.recipe, ramp(t, 64.2, 65.7), 0, 45);
  enter(els.s4.augment, ramp(t, 68.0, 69.0), 0, 18);
  const pulse = .5 + .5 * Math.sin((t - 66) * 3.2);
  els.s4.status.style.boxShadow = `0 0 ${18 + pulse * 16}px rgba(245,158,11,${.15 + pulse * .12})`;
}
function renderScene5(t) {
  t = 76 + (t - 83.5) * (18 / 20.5);
  enter(els.s5.browser, ramp(t, 76.2, 77.8), -70, 26);
  enter(els.s5.note1, ramp(t, 78.2, 79.8), 55, 20);
  enter(els.s5.note2, ramp(t, 81.0, 82.2), 35, 22);
  const img = els.s5.image;
  const renderedHeight = img.naturalWidth ? img.naturalHeight * (430 / img.naturalWidth) : 1800;
  const maxScroll = Math.max(0, renderedHeight - 740);
  const p = smooth(ramp(t, 79.5, 92.4));
  img.style.transform = `translateY(${-maxScroll * p}px)`;
}
function renderScene6(t) {
  t = 94 + (t - 104) * (20 / 21.5);
  els.s6.metrics.forEach((metric, i) => enter(metric, ramp(t, 94.3 + i * .55, 95.5 + i * .55), 0, 45));
  enter(els.s6.statement, ramp(t, 97.2, 98.8), 0, 34);
  enter(els.s6.disclosure, ramp(t, 99.3, 100.6), 50, 18);
  enter(els.s6.footer, ramp(t, 103.0, 104.2), 0, 24);
}
function seekFilm(t) {
  t = clamp(t, 0, DURATION - .001);
  const active = sceneState(t);
  if (active.id === 'scene1') renderScene1(t);
  if (active.id === 'scene2') renderScene2(t);
  if (active.id === 'scene3') renderScene3(t);
  if (active.id === 'scene4') renderScene4(t);
  if (active.id === 'scene5') renderScene5(t);
  if (active.id === 'scene6') renderScene6(t);
}
window.seekFilm = seekFilm;
seekFilm(0);
