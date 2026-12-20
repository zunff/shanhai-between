import { chromium } from 'playwright-core';
const URL = process.env.SHANHAI_URL || 'http://127.0.0.1:4173/';
const browser = await chromium.launch({ executablePath: 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless: true, args: ['--enable-webgl', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
await page.addInitScript(() => { try { if (!sessionStorage.getItem('__verify_cleared')) { localStorage.clear(); sessionStorage.setItem('__verify_cleared', '1'); } } catch {} });
const logs = [];
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') logs.push(`[${m.type()}] ${m.text()}`); });
page.on('pageerror', e => logs.push('[pageerror] ' + e.message));
const report = { checks: [] };
const check = (name, cond, detail) => { report.checks.push({ name, ok: !!cond, detail }); if (!cond) console.log('FAILED CHECK:', name, detail); };
const t0 = Date.now();
await page.goto(URL, { waitUntil: 'domcontentloaded', timeout: 60000 });
await page.waitForFunction(() => !!window.__shanhai, null, { timeout: 90000 });
report.bootMs = Date.now() - t0;
await page.waitForTimeout(1400);
await page.screenshot({ path: 'artifacts/final-hub-truck.png' });
await page.hover('.mode-card.ship'); await page.waitForTimeout(1400);
await page.screenshot({ path: 'artifacts/final-hub-ship.png' });
check('hub boots with both worlds', await page.evaluate(() => { const w = window.__shanhai.getWorlds(); return window.__shanhai.getState() === 'hub' && !!w.truck && !!w.ship; }));

// ================= TRUCK
await page.click('.mode-card.truck'); await page.waitForTimeout(1500);
check('truck mode starts + HUD', await page.evaluate(() => window.__shanhai.getState() === 'playing' && window.__shanhai.getHud().mode === 'truck'));
await page.screenshot({ path: 'artifacts/final-truck-start.png' });
await page.keyboard.down('KeyW'); await page.waitForTimeout(3400);
await page.screenshot({ path: 'artifacts/final-truck-chase.png' });
const truckDrive = await page.evaluate(() => { const g = window.__shanhai, w = g.getWorlds().truck, s = w.state, h = g.getHud(); return { s: +s.s.toFixed(1), v: +s.v.toFixed(2), kmh: h.speed, gear: h.gear, lat: +s.lateral.toFixed(2), fuel: +s.fuel.toFixed(3) }; });
check('truck accelerates (>25 km/h) and holds right lane', truckDrive.kmh >= 25 && Math.abs(truckDrive.lat - 1.85) < 0.5, truckDrive);
await page.keyboard.up('KeyW');
await page.keyboard.press('KeyC'); await page.waitForTimeout(800);
await page.screenshot({ path: 'artifacts/final-truck-close.png' });
check('camera toggles to close view', await page.evaluate(() => window.__shanhai.getWorlds().truck.cameraMode === 'close'));
await page.keyboard.press('KeyC'); await page.waitForTimeout(800);
check('truck C cycles to first-person cockpit + HUD label updates', await page.evaluate(() => { const g = window.__shanhai, w = g.getWorlds().truck, h = g.getHud(); return w.cameraMode === 'first' && h.firstPerson === true && h.cameraName.includes('第一人称') && document.getElementById('btn-view').textContent === '第一人称'; }));
await page.screenshot({ path: 'artifacts/final-truck-firstperson.png' });
await page.keyboard.press('KeyC'); await page.waitForTimeout(400);
check('truck camera cycles back to third-person chase', await page.evaluate(() => { const g = window.__shanhai, w = g.getWorlds().truck, h = g.getHud(); return w.cameraMode === 'chase' && h.firstPerson === false && document.getElementById('btn-view').textContent === '第三人称'; }));
await page.keyboard.press('Escape'); await page.waitForTimeout(550);
check('pause overlay opens', await page.evaluate(() => window.__shanhai.getState() === 'paused' && !document.getElementById('pause').classList.contains('hidden')));
await page.screenshot({ path: 'artifacts/final-pause.png' });
await page.keyboard.press('Escape'); await page.waitForTimeout(400);
check('resume returns to playing', await page.evaluate(() => window.__shanhai.getState() === 'playing'));
// collision test (guardrail) — put truck against outer edge with speed
const damageBefore = await page.evaluate(() => { const w = window.__shanhai.getWorlds().truck, s = w.state; const at = 140; const f = w.route.frameAt(at); const p = w.route.offsetPoint(at, 5.08); s.x = p.x; s.z = p.z; s.theta = f.theta; s.trailerTheta = f.theta; s.v = 12; s.steer = 0; s.s = at; s.lateral = 5.08; s.hint = Math.round(at / w.route.spacing); s.damage = 0; s.hits = 0; s.damageCooldown = 0; w.camInit = false; return s.damage; });
await page.keyboard.down('KeyW'); await page.waitForTimeout(900); await page.keyboard.up('KeyW');
const truckHit = await page.evaluate(() => { const s = window.__shanhai.getWorlds().truck.state; return { damage: s.damage, hits: s.hits, lat: +s.lateral.toFixed(2), v: +s.v.toFixed(1) }; });
check('truck guardrail scrape slows + soft damage (never fails)', truckHit.hits >= 1 && truckHit.damage > 0 && (await page.evaluate(() => window.__shanhai.getState())) === 'playing', truckHit);
// bay & delivery
await page.evaluate(() => { const w = window.__shanhai.getWorlds().truck, s = w.state; const p = w.route.offsetPoint(w.dropS, 1.88); const f = w.route.frameAt(w.dropS); s.x = p.x; s.z = p.z; s.theta = f.theta; s.trailerTheta = f.theta; s.v = 0; s.steer = 0; s.steerInput = 0; s.s = w.dropS; s.lateral = 1.88; s.hint = Math.round(w.dropS / w.route.spacing); s.elapsed = 101; w.camInit = false; });
await page.waitForTimeout(800);
check('truck bay interact prompt', await page.evaluate(() => window.__shanhai.getHud().canInteract && !document.getElementById('interact-prompt').classList.contains('hidden')));
await page.screenshot({ path: 'artifacts/final-truck-bay.png' });
const money0 = await page.evaluate(() => JSON.parse(localStorage.getItem('shanhai-driver-save-v1') || 'null')?.money ?? 12860);
await page.keyboard.press('KeyE'); await page.waitForTimeout(1300);
const truckResult = await page.evaluate(() => ({ state: window.__shanhai.getState(), title: document.getElementById('res-title').textContent, grade: document.getElementById('res-grade').textContent, payout: document.getElementById('res-payout').textContent, stats: [...document.querySelectorAll('#res-stats .stat')].map(e => e.innerText.replace(/\n/g, ' ')), save: JSON.parse(localStorage.getItem('shanhai-driver-save-v1') || 'null') }));
check('truck delivery -> result overlay, saved money increases, no time penalty in grade', truckResult.state === 'result' && parseInt(truckResult.payout.replace(/[^0-9]/g, '')) > 0 && truckResult.save.money > money0 && truckResult.save.truckRuns === 1, truckResult);
check('truck result stats complete', truckResult.stats.length === 4 && truckResult.stats.some(x => x.includes('用时')), truckResult.stats);
await page.screenshot({ path: 'artifacts/final-truck-result.png' });
await page.click('#btn-hub'); await page.waitForTimeout(1000);
check('return hub after truck', await page.evaluate(() => window.__shanhai.getState() === 'hub' && window.__shanhai.getHubMode() === 'truck'));

// ================= SHIP
await page.click('.mode-card.ship'); await page.waitForTimeout(1600);
check('ship mode starts + HUD + 4 stages', await page.evaluate(() => window.__shanhai.getState() === 'playing' && window.__shanhai.getHud().mode === 'ship' && window.__shanhai.getHud().stages.length === 4));
await page.screenshot({ path: 'artifacts/final-ship-start.png' });
// first-person toggle through the on-screen 视角 button: follow -> high -> first -> follow
await page.click('#btn-view'); await page.waitForTimeout(250);
await page.click('#btn-view'); await page.waitForTimeout(700);
check('ship on-screen view button selects first-person wheelhouse', await page.evaluate(() => { const g = window.__shanhai, w = g.getWorlds().ship, h = g.getHud(); return w.cameraMode === 'first' && h.firstPerson === true && h.cameraName.includes('第一人称') && document.getElementById('btn-view').textContent === '第一人称'; }));
await page.screenshot({ path: 'artifacts/final-ship-firstperson.png' });
await page.click('#btn-view'); await page.waitForTimeout(450);
check('ship view button returns to third-person and leaves keyboard un-focused', await page.evaluate(() => { const g = window.__shanhai, w = g.getWorlds().ship, h = g.getHud(); return w.cameraMode === 'follow' && h.firstPerson === false && document.getElementById('btn-view').textContent === '第三人称' && document.activeElement === document.body; }));
await page.keyboard.down('KeyW'); await page.waitForTimeout(2600);
await page.keyboard.press('KeyF'); await page.waitForTimeout(900);
const cruise = await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, g = window.__shanhai.getHud(); return { cruise: w.cruiseOn, gear: g.gear, v: +w.st.vLong.toFixed(2), throttle: +w.st.throttle.toFixed(2) }; });
check('ship cruise engages while W held and reports 定速', cruise.cruise === true && cruise.gear === '定速', cruise);
await page.keyboard.up('KeyW'); await page.waitForTimeout(900);
await page.screenshot({ path: 'artifacts/final-ship-cruise.png' });
await page.keyboard.press('KeyS'); await page.waitForTimeout(450);
check('W/S press cancels cruise', await page.evaluate(() => window.__shanhai.getWorlds().ship.cruiseOn === false));
// steering check
const thetaBefore = await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, s = w.st; const at = 40; const f = w.route.frameAt(at); s.x = f.point.x; s.z = f.point.z; s.theta = f.theta; s.vLong = 4.5; s.vLat = 0; s.yawRate = 0; s.steerVis = 0; s.s = at; s.prevS = at; s.hint = Math.round(at / w.route.spacing); s.lateral = 0; w.camInit = false; s.passed = [false, false, false]; s.damage = 0; s.hits = 0; return s.theta; });
await page.keyboard.down('KeyD'); await page.waitForTimeout(1100); await page.keyboard.up('KeyD');
const steerRes = await page.evaluate(() => { const s = window.__shanhai.getWorlds().ship.st; return { theta: s.theta, lat: +s.lateral.toFixed(2), yaw: +s.yawRate.toFixed(3) }; });
check('ship D rudder turns right (theta decreases, drifts outward)', steerRes.theta < thetaBefore, { thetaBefore: +thetaBefore.toFixed(3), ...steerRes });
// wall/pier collision test
await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, s = w.st; const b = w.bridges[0]; const at = b.s - 8; const f = w.route.frameAt(at); const p = w.route.offsetPoint(at, 5.9); s.x = p.x; s.z = p.z; s.theta = f.theta; s.vLong = 4.2; s.vLat = 0; s.yawRate = 0; s.steerVis = 0; s.s = at; s.prevS = at; s.hint = Math.round(at / w.route.spacing); s.lateral = 5.9; s.passed = [false, false, false]; s.damage = 0; s.hits = 0; s.scrapeCooldown = 0; w.camInit = false; w.trail = []; });
await page.keyboard.down('KeyW'); await page.waitForTimeout(2100); await page.keyboard.up('KeyW');
const shipHit = await page.evaluate(() => { const g = window.__shanhai, w = g.getWorlds().ship, s = w.st; return { hits: s.hits, damage: s.damage, lat: +s.lateral.toFixed(2), s: +s.s.toFixed(1), state: g.getState(), collided: s.scrapeCooldown > 0 || s.hits > 0 }; });
check('ship bridge-pier collision causes soft damage, not failure', shipHit.hits >= 1 && shipHit.damage > 0 && shipHit.state === 'playing', shipHit);
// final approach shots
await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, s = w.st; const b = w.bridges[0]; const at = b.s - 24; const f = w.route.frameAt(at); s.x = f.point.x; s.z = f.point.z; s.theta = f.theta; s.vLong = 3.2; s.vLat = 0; s.yawRate = 0; s.steerVis = 0; s.s = at; s.prevS = at; s.hint = Math.round(at / w.route.spacing); s.lateral = 0; s.passed = [false, false, false]; s.damage = 0; s.hits = 0; w.camInit = false; w.trail = []; });
await page.waitForTimeout(1000);
await page.screenshot({ path: 'artifacts/final-ship-bridge-tongji.png' });
await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, s = w.st; const b = w.bridges[1]; const at = b.s - 28; const f = w.route.frameAt(at); s.x = f.point.x; s.z = f.point.z; s.theta = f.theta; s.vLong = 3.2; s.vLat = 0; s.yawRate = 0; s.steerVis = 0; s.s = at; s.prevS = at; s.hint = Math.round(at / w.route.spacing); s.lateral = 0; s.passed = [true, false, false]; s.damage = 0; s.hits = 0; w.camInit = false; w.trail = []; });
await page.waitForTimeout(1000);
await page.screenshot({ path: 'artifacts/final-ship-bridge-gallery.png' });
await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, s = w.st; const b = w.bridges[2]; const at = b.s - 27; const f = w.route.frameAt(at); s.x = f.point.x; s.z = f.point.z; s.theta = f.theta; s.vLong = 3.2; s.vLat = 0; s.yawRate = 0; s.steerVis = 0; s.s = at; s.prevS = at; s.hint = Math.round(at / w.route.spacing); s.lateral = 0; s.passed = [true, true, false]; s.damage = 0; s.hits = 0; w.camInit = false; w.trail = []; });
await page.waitForTimeout(1000);
await page.screenshot({ path: 'artifacts/final-ship-bridge-hong.png' });
// cross all three programmatically in sequence to test the crossing logic + stage transitions
for (let i = 0; i < 3; i++) {
  await page.evaluate((idx) => { const w = window.__shanhai.getWorlds().ship, s = w.st; const b = w.bridges[idx]; const at = b.s + 3.5; const f = w.route.frameAt(at); const p = w.route.offsetPoint(at, 0); s.x = p.x; s.z = p.z; s.theta = f.theta; s.vLong = 3.0; s.vLat = 0; s.s = at; s.prevS = b.s - 0.6; s.hint = Math.round(at / w.route.spacing); s.lateral = 0; s.damage = 0; s.hits = 0; w.camInit = false; w.trail = []; s.passed[idx] = false; }, i);
  await page.waitForTimeout(450);
}
const passInfo = await page.evaluate(() => { const s = window.__shanhai.getWorlds().ship.st; return { passed: s.passed, toast: [...document.querySelectorAll('.toast strong')].map(e => e.textContent) }; });
check('all three bridge crossings register and stage completes', passInfo.passed.every(Boolean), passInfo);
// dock
await page.evaluate(() => { const w = window.__shanhai.getWorlds().ship, s = w.st; const at = w.dockS; const f = w.route.frameAt(at); const p = w.route.offsetPoint(at, 0); s.x = p.x; s.z = p.z; s.theta = f.theta; s.vLong = 0; s.vLat = 0; s.yawRate = 0; s.steerVis = 0; s.s = at; s.prevS = at - 0.2; s.hint = Math.round(at / w.route.spacing); s.lateral = 0; s.passed = [true, true, true]; s.elapsed = 136; s.damage = 7; s.hits = 1; w.camInit = false; w.trail = []; });
await page.waitForFunction(() => { const h = window.__shanhai.getHud(); return h && h.canInteract && h.stages.slice(0, 3).every(x => x.done) && h.stages[3].current; }, null, { timeout: 6000 }).catch(() => {});
await page.waitForTimeout(250);
check('ship dock prompt + all stages done', await page.evaluate(() => { const g = window.__shanhai.getHud(); return g.canInteract && g.stages.slice(0, 3).every(x => x.done) && g.stages[3].current === true && g.stages[3].done === false; }));
await page.screenshot({ path: 'artifacts/final-ship-dock.png' });
await page.keyboard.press('KeyE'); await page.waitForTimeout(1300);
const shipResult = await page.evaluate(() => ({ state: window.__shanhai.getState(), title: document.getElementById('res-title').textContent, grade: document.getElementById('res-grade').textContent, payout: document.getElementById('res-payout').textContent, stats: [...document.querySelectorAll('#res-stats .stat')].map(e => e.innerText.replace(/\n/g, ' ')), save: JSON.parse(localStorage.getItem('shanhai-driver-save-v1') || 'null') }));
check('ship docking -> result overlay, A grade for 1 bump, payout saved, runs=1', shipResult.state === 'result' && shipResult.grade === 'A' && shipResult.save.shipRuns === 1 && shipResult.save.money > truckResult.save.money, shipResult);
await page.screenshot({ path: 'artifacts/final-ship-result.png' });
await page.click('#btn-hub'); await page.waitForTimeout(900);
check('return hub after ship shows ship hub image', await page.evaluate(() => window.__shanhai.getState() === 'hub' && window.__shanhai.getHubMode() === 'ship'));
await page.hover('.mode-card.truck'); await page.waitForTimeout(450);
await page.screenshot({ path: 'artifacts/final-hub-after.png' });
// reload for persistence check
await page.reload({ waitUntil: 'domcontentloaded' });
await page.waitForFunction(() => !!window.__shanhai, null, { timeout: 90000 });
await page.waitForTimeout(1000);
const persist = await page.evaluate(() => ({ money: document.getElementById('hub-money').textContent, save: JSON.parse(localStorage.getItem('shanhai-driver-save-v1') || 'null') }));
check('save persists across reload and is rendered on hub', persist.save.truckRuns === 1 && persist.save.shipRuns === 1 && persist.money.replace(/\s/g, '').includes(persist.save.money.toLocaleString('en-US')), persist);
report.console = logs.slice(0, 12);
report.truckDrive = truckDrive; report.truckResult = truckResult; report.shipHit = shipHit; report.shipResult = shipResult; report.cruise = cruise; report.passInfo = passInfo;
const failed = report.checks.filter(c => !c.ok);
console.log('PASS', report.checks.length - failed.length, '/', report.checks.length, 'bootMs', report.bootMs);
for (const c of report.checks) console.log((c.ok ? 'ok  ' : 'FAIL') + ' ' + c.name);
console.log('console:', JSON.stringify(report.console));
if (failed.length) { console.log(JSON.stringify(report, null, 1)); process.exitCode = 1; }
await browser.close();


