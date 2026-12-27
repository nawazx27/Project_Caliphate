/* Version 545 (Nawaz, on a screenshot of V5 at Fiji: "The caliphate land here is cut off"). The map sheet ended at 180 degrees, which runs through Fiji (and the tip
   of Siberia): Fiji's eastern islands lay at the far left edge of the world. The sheet now runs from 169.3 W round to 169.3 W (190.7 E); this tool moves the base map's
   land west of that line 360 degrees east and joins what 180 degrees had cut (geo2.json, landlo.json). 360 degrees is a whole number of the files' own grid steps, so no
   point of a coast moves. A piece that lies across 169.3 W (St Lawrence Island, Antarctica) is there twice, once at each end of the sheet. Run once. */
const fs = require('fs'), path = require('path'), pc = require('../node_modules/polygon-clipping'); const P = path.join(__dirname, '..'), CUT = -169.3;
for(const f of ['geo2.json', 'landlo.json']){
  const t = JSON.parse(fs.readFileSync(path.join(P, f))), [sx, ] = t.transform.scale, [tx] = t.transform.translate, W = Math.round(360/sx), C = (CUT - tx)/sx;
  if(Math.abs(W*sx - 360) > 1e-6) throw 'grid'; if(t.v545) throw 'already done';
  const abs = i => { let x = 0, y = 0; const a = t.arcs[i < 0 ? ~i : i].map(p => [x += p[0], y += p[1]]); return i < 0 ? a.reverse() : a; };
  const put = pts => { let x = 0, y = 0; return pts.map(p => { const d = [p[0]-x, p[1]-y]; x = p[0]; y = p[1]; return d; }); };
  const add = r => t.arcs.push(put(r)) - 1, ext = r => r.reduce((b, p) => [Math.min(b[0], p[0]), Math.max(b[1], p[0])], [1e9, -1e9]);
  for(const g of t.objects.countries.geometries){
    if(!g.arcs) continue; const polys = g.type === 'Polygon' ? [g.arcs] : g.arcs, keep = [], moved = [], east = []; let n = 0;
    for(const p of polys){
      if(p.some(r => r.length > 1)){ keep.push(p); continue; }
      const R = p.map(r => abs(r[0])), b = ext(R[0]);
      if(g.properties.n === 'Antarctica' && (b[0] < 1 || b[1] > W - 1)){ east.push(R); continue; }
      if(b[1] < C){ moved.push(R.map(r => r.map(q => [q[0] + W, q[1]]))); n++; } else { keep.push(p); if(b[0] < C){ moved.push(R.map(r => r.map(q => [q[0] + W, q[1]]))); n++; } }
    }
    if(east.length){ const U = pc.union(...east.map(r => [r])), H = Math.round((-164 - tx)/sx), box = [[[-9, -9], [H, -9], [H, 1e7], [-9, 1e7], [-9, -9]]];
      const strip = pc.intersection(U, [box]).map(p => p.map(r => r.map(q => [Math.round(q[0]) + W, Math.round(q[1])]))); moved.push(...pc.union(U, strip)); n += strip.length; }
    if(!n) continue;
    /* join across 180: single pieces that end on it, and Russia's mainland (whose outline is many arcs) */
    let seam = moved.filter(R => ext(R[0])[0] <= W), rest = moved.filter(R => ext(R[0])[0] > W);
    const ends = keep.filter(p => p.every(r => r.length === 1) && ext(abs(p[0][0]))[1] >= W); 
    const big = keep.find(p => p.some(r => r.length > 1 && r.some(i => ext(abs(i))[1] >= W)));
    if(big){ const j = seam.reduce((m, R, i) => ext(R[0])[1] - ext(R[0])[0] > ext(seam[m][0])[1] - ext(seam[m][0])[0] ? i : m, 0), B = seam.splice(j, 1)[0][0].slice(0, -1);
      const ai = big[0].findIndex(i => ext(abs(i))[1] >= W), A = abs(big[0][ai]);
      const on = A.map((q, i) => q[0] >= W ? i : -1).filter(i => i >= 0), a0 = on[0], a1 = on[on.length-1]; if(on.length !== a1 - a0 + 1) throw 'seam A';
      const same = (p, q) => p[0] === q[0] && Math.abs(p[1] - q[1]) <= 6, bi = B.findIndex(q => same(q, A[a0])), bj = B.findIndex(q => same(q, A[a1])); if(bi < 0 || bj < 0) throw 'ends ' + JSON.stringify([A[a0], A[a1], B.filter(q => q[0] <= W)]);
      /* walk B from A's first seam point to its last the way that leaves the seam */
      const walk = d => { const o = []; for(let i = bi; ; i = (i + d + B.length) % B.length){ o.push(B[i]); if(i === bj) return o; } }, w1 = walk(1), w2 = walk(-1), w = w1.length > w2.length ? w1 : w2;
      const k = big[0][ai], N = A.slice(0, a0).concat(w, A.slice(a1 + 1)); t.arcs[k < 0 ? ~k : k] = put(k < 0 ? N.reverse() : N); console.log(f, g.properties.n, 'mainland joined,', w.length, 'points in'); }
    const E = ends.map(p => p.map(r => abs(r[0]))), U = seam.length ? (E.length ? pc.union(...E.map(r => [r]), ...seam.map(r => [r])) : seam) : [];
    const out = keep.filter(p => !(seam.length && ends.includes(p))).concat([...U, ...rest].map(R => R.map(r => { const q = r.map(v => [Math.round(v[0]), Math.round(v[1])]); return [add(q)]; })));
    console.log(f, g.properties.n, 'moved', n, '| pieces', polys.length, '->', out.length, '| joined', seam.length, 'to', E.length, '->', U.length);
    g.type = 'MultiPolygon'; g.arcs = out;
  }
  t.v545 = 'land west of 169.3 W is stored 360 degrees further east'; if(t.bbox){ t.bbox[2] = 190.7; }
  fs.writeFileSync(path.join(P, f), JSON.stringify(t));
}
