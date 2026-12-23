// Run with: node tests/test_model.js
const assert = require('assert'), fs = require('fs'), path = require('path');
const { run, economy, DEFAULTS } = require('../site/model.js');
const D = JSON.parse(fs.readFileSync(path.join(__dirname, '../site/data.json')));
const near = (a, b, e, m) => assert(Math.abs(a - b) < e, `${m}: ${a} is not near ${b}`);
const go = p => run(D, { ...DEFAULTS, ...p });
const base = go({});
near(base.s.cost, .1940, .0005, 'default cut in job cost');
near(go({ take: 1e-9 }).s.cost, 0, 1e-6, 'no take-up changes nothing');
assert(go({ review: .6 }).s.cost < base.s.cost, 'more review means a smaller saving');
assert(go({ loss: 500 }).s.used < base.s.used, 'costly mistakes mean less work handed over');
near(go({ compute: 0, eta: 1 }).s.hours, 1, .001, 'with free AI and demand of 1, hours hold level');
for (const j of base.jobs) assert(j.used >= 0 && j.used <= 1.001 && j.P > 0 && j.P <= 1.0001, j.name);
const bots = go({ partial: true, robots: true, years: 24, drop: .066, learn: .04, take: .6 });
const y = economy(bots, .7);
near(bots.jobs.reduce((s, j) => s + j.emp * j.after, 0) / bots.s.emp, 1, 1e-9, 'spending the savings keeps total hours level');
near(y.real, 1.363, .005, 'fast-robot output in 2050');
console.log('all model tests passed');
