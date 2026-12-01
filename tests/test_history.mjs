import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const Engine = require('../public/deepsearch-engine.js');

function sampleReport() {
  return Engine.runLocalSynthesis('Byzantine Fault Tolerance Quorum Consensus in Multi-Agent Swarms', 'deep', 5);
}

test('buildHistoryRecord compacts a real synthesis report', () => {
  const out = Engine.buildHistoryRecord(sampleReport());
  assert.equal(out.isValid, true);
  const r = out.record;
  assert.ok(r.topic.length > 10 && r.topic.length <= 120);
  assert.ok(r.sources >= 2 && r.sources <= 8);
  assert.ok(['Robust', 'Mixed', 'Disputed'].includes(r.verdict));
  assert.ok(typeof r.at === 'string' && r.at.length >= 10);
  assert.equal(JSON.stringify(r).length < 600, true, 'record must stay compact for localStorage');
});

test('buildHistoryRecord rejects invalid reports without throwing', () => {
  for (const bad of [null, {}, { topic: '  ' }, { topic: 'x' }, { topic: 'x', metrics: 42 }]) {
    assert.equal(Engine.buildHistoryRecord(bad).isValid, false);
  }
});

test('appendHistory dedups, caps, and tolerates junk', () => {
  const a = { id: 'a', topic: 'alpha' };
  const b = { id: 'b', topic: 'beta' };
  let list = Engine.appendHistory(null, a);
  assert.deepEqual(list, [a]);
  list = Engine.appendHistory(list, b);
  assert.deepEqual(list.map((r) => r.id), ['b', 'a']);
  list = Engine.appendHistory(list, { id: 'a', topic: 'alpha2' });
  assert.deepEqual(list.map((r) => r.topic), ['alpha2', 'beta']);
  let capped = [];
  for (let i = 0; i < 25; i++) capped = Engine.appendHistory(capped, { id: `r${i}`, topic: `t${i}` });
  assert.equal(capped.length, 20);
  assert.equal(capped[0].id, 'r24');
  assert.deepEqual(Engine.appendHistory('junk', null), []);
});
