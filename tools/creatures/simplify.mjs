// Attribute-aware mesh simplification (meshoptimizer, MIT). Called from sdf.py.
import { readFileSync, writeFileSync } from 'node:fs';
import { MeshoptSimplifier as S } from '../../node_modules/meshoptimizer/meshopt_simplifier.js';
const d = process.argv[2];
const rd = (f) => { const b = readFileSync(d + '/' + f); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
const j = JSON.parse(readFileSync(d + '/j', 'utf8'));
await S.ready;
const v = new Float32Array(rd('v')), a = new Float32Array(rd('a')), i = new Uint32Array(rd('i'));
const l = j.lock ? new Uint8Array(rd('l')) : null;
let n;
if (j.flags[0] === 'Sloppy') { const [r] = S.simplifySloppy(i, v, 3, null, j.target, j.err); i.set(r); n = r.length; }
else [n] = S.simplifyWithUpdate(i, v, 3, a, j.na, j.weights, l, j.target, j.err, j.flags);
writeFileSync(d + '/ov', v); writeFileSync(d + '/oa', a); writeFileSync(d + '/oi', i.slice(0, n));
