import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const engine = require('../public/deepsearch-engine.js');

test('decomposeTopic creates custom Tree-of-Thought angles and sub-queries', () => {
  const quick = engine.decomposeTopic('Rust Async Runtime Work-Stealing Scheduler', 'quick');
  assert.equal(quick.angles.length, 3);
  assert.ok(quick.sub_queries.length >= 3);
  assert.ok(quick.sub_queries.every((q) => q.query.includes('Rust Async Runtime')));

  const exh = engine.decomposeTopic('Quantum LDPC Codes', 'exhaustive');
  assert.equal(exh.angles.length, 8);
  assert.equal(exh.domain_focus, 'scientific');
});

test('detectCycles catches mutual circular citations and verifies clean DAGs', () => {
  const cyclicNodes = [
    { node_id: 'a', node_type: 'claim', label: 'Claim A' },
    { node_id: 'b', node_type: 'claim', label: 'Claim B' },
  ];
  const cyclicEdges = [
    { source_id: 'a', target_id: 'b', relation: 'cites' },
    { source_id: 'b', target_id: 'a', relation: 'cites' },
  ];
  const cycles = engine.detectCycles(cyclicNodes, cyclicEdges);
  assert.equal(cycles.length, 1);
  assert.equal(cycles[0].cycle_type, 'circular_reporting');

  const dagEdges = [{ source_id: 'a', target_id: 'b', relation: 'supports' }];
  assert.equal(engine.detectCycles(cyclicNodes, dagEdges).length, 0);
});

test('runLocalSynthesis produces grounded dossier, citation graph, and Markdown/JSON/BibTeX exports', () => {
  const topic = 'Post-Quantum Lattice Signatures ML-DSA Verification';
  const report = engine.runLocalSynthesis(topic, 'deep', 5);
  assert.equal(report.topic, topic);
  assert.equal(report.sources.length, 5);
  assert.ok(report.evidence_graph.total_nodes > 5);
  assert.equal(report.evidence_graph.circular_cycles.length, 0);
  assert.ok(!JSON.stringify(report).includes('research.archive.org'));

  const trace = engine.traceNodeLineage(report.evidence_graph, 'insight_1');
  assert.equal(trace.is_grounded, true);
  assert.ok(trace.root_sources.length >= 1);

  const md = engine.exportMarkdown(report);
  assert.ok(md.includes(topic));
  assert.ok(md.includes('## References'));

  const parsedJson = JSON.parse(engine.exportJson(report));
  assert.equal(parsedJson.topic, topic);

  const bib = engine.exportBibtex(report);
  assert.ok(bib.includes('@article{') || bib.includes('@misc{'));
  assert.ok(bib.includes('title = {'));
});
