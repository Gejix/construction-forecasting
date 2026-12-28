// Run with Node.js 20 or newer from the repository root.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const read = path => fs.readFileSync(path, 'utf8');
const page = read('docs/index.html');
const sample = JSON.parse(page.match(/id="sample">(.+?)<\/script>/s)[1]);
const model = read('web/model.js').trim();
assert.ok(page.includes(model), 'Rebuild the browser demo first');
const ctx = vm.createContext({sample});
vm.runInContext(model, ctx);

const csv = read('predictions.csv').trim().split(/\r?\n/).slice(1);
assert.equal(sample.reports.length, 90);
let err=0;
for (const [i,report] of sample.reports.entries()) {
  const {days, low, high} = ctx.predict(report.x,sample);
  const [project,date,,estimate,lower,upper] = csv[i].split(',');
  assert.equal(project,report.id);
  assert.equal(date,report.date);
  assert.ok(Math.abs(days-Number(estimate)) <= 0.05001);
  assert.equal(low,Number(lower));
  assert.equal(high,Number(upper));
  err += Math.abs(days-report.y);
}
assert.equal((err/sample.reports.length).toFixed(2),'9.66');
console.log('Browser model checks passed.');
