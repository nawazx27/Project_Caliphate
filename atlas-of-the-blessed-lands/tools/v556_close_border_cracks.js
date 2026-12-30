/* Version 556: closes the cracks between countries in the base map (geo2.json and landlo.json). Natural Earth draws four straight
   borders with a corner that only one side has (Libya's edge at the meeting point with Egypt and Sudan, Algeria's with Morocco and Western
   Sahara, Tanzania's with Uganda and Kenya, Egypt's with Sudan and Bir Tawil). The two sides then did not match, so the
   border was drawn as if it were a coast: a thin solid line, which also stayed when the borders were off. The long edge now
   uses the very lines of the two neighbours, so it is a shared border like every other. No corner of these moves.
   Two more, by Bir Tawil: its south edge takes Sudan's own line (they differed by under 100 m), and the simple map, which had left
   Bir Tawil out, gets it from the lines Egypt and Sudan already have there.
   And three inside Egypt: the edges of the Ḥalāʾib triangle, which the data keeps as a piece of its own; its two sides ran from the same
   corners through slightly different points (up to 412 m apart), so the seam showed as three short lines.
   Safe to run again: it finds nothing the second time.   node tools/v556_close_border_cracks.js [--dry] */
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '..'), DRY = process.argv.includes('--dry');
for(const f of ['geo2.json','landlo.json']){
  const g = JSON.parse(fs.readFileSync(path.join(R, f), 'utf8')), s = g.transform.scale, t = g.transform.translate;
  const A = g.arcs.map(a=>{ let x = 0, y = 0; return a.map(d=>[x += d[0], y += d[1]]); });
  const use = new Map(), walk = (a, n)=>Array.isArray(a) ? a.forEach(b=>walk(b, n)) : use.set(a < 0 ? ~a : a, (use.get(a < 0 ? ~a : a) || []).concat(n));
  g.objects.countries.geometries.forEach(q=>walk(q.arcs, q.properties.n || q.id));
  const nameOf = q=>q.properties.n || q.id, geos = g.objects.countries.geometries;
  const enc = pts=>pts.map((p, i)=>i ? [p[0]-pts[i-1][0], p[1]-pts[i-1][1]] : p); let extra = 0;
  const near = (p, lon, lat)=>Math.hypot(p[0]*s[0]+t[0]-lon, p[1]*s[1]+t[1]-lat) < .012, find = (n, a, b)=>{ for(const [i, u] of use) if(u.length === 1 && u[0] === n){ const X = A[i], p = X[0], q = X[X.length-1]; if(near(p, ...a) && near(q, ...b)) return i; if(near(p, ...b) && near(q, ...a)) return ~i; } return null; };
  const BT = {nw:[33.179,21.996], sw:[33.558,21.711], se:[33.867,21.750], ne:[34.083,21.996], e:[34.325,21.996], m:[33.393,21.996]};
  if(!geos.some(q=>nameOf(q) === 'Bir Tawil')){   /* the simple map */
    const S = [find('Sudan', BT.nw, BT.sw), find('Sudan', BT.sw, BT.se), find('Sudan', BT.se, BT.ne)], top = find('Egypt', BT.e, BT.m), rest = find('Egypt', BT.m, BT.nw), se = find('Sudan', BT.ne, BT.e);
    if([...S, top, rest, se].some(x=>x === null || x < 0)) throw new Error('Bir Tawil: lines not found ' + [...S, top, rest, se]);
    const ne = A[se][0], k = A.length; A.push([ne, A[top][A[top].length-1]]); g.arcs.push(enc(A[k]));   /* the top edge from the triangle's corner westwards */
    const cut = a=>Array.isArray(a[0]) ? a.map(cut) : a.flatMap(x=>x === top ? [~se, k] : x === ~top ? [~k, se] : [x]);
    geos.forEach(q=>{ if(nameOf(q) === 'Egypt') q.arcs = cut(q.arcs); });
    const full = JSON.parse(fs.readFileSync(path.join(R, 'geo2.json'), 'utf8')).objects.countries.geometries.find(q=>nameOf(q) === 'Bir Tawil');
    geos.push(Object.assign({}, full, {type:'Polygon', arcs:[[...S, k, rest]]})); extra++; console.log(f, 'Bir Tawil added');
  } else { const b = find('Bir Tawil', BT.se, BT.sw), u = find('Sudan', BT.sw, BT.se);
    if(b !== null && u !== null){ const put1 = a=>Array.isArray(a[0]) ? a.map(put1) : a.map(x=>x === b ? ~u : x === ~b ? u : x); geos.forEach(q=>{ if(nameOf(q) === 'Bir Tawil') q.arcs = put1(q.arcs); }); extra++; console.log(f, 'Bir Tawil: south edge joined to Sudan'); } }
  { const solo = [...use].filter(([,u])=>u.length === 1).map(([i,u])=>[i, u[0]]), seam = new Map();   /* one country's own seams: the same two corners, both ways */
    const off = (X, Y)=>Math.max(...X.map(p=>Math.min(...Y.slice(1).map((q, i)=>{ const a = Y[i], w = q[0]-a[0], h = q[1]-a[1], u = Math.max(0, Math.min(1, ((p[0]-a[0])*w + (p[1]-a[1])*h)/(w*w + h*h || 1))); return Math.hypot((p[0]-a[0]-u*w)*s[0], (p[1]-a[1]-u*h)*s[1]); })))) * 111;
    solo.forEach(([i, n])=>solo.forEach(([j, m])=>{ if(j <= i || m !== n || seam.has(i) || A[i].length > 12 || A[j].length > 12) return; const X = A[i], Y = A[j]; if(X[0].join() !== Y[Y.length-1].join() || Y[0].join() !== X[X.length-1].join()) return;
      const km = Math.max(off(X, Y), off(Y, X)), len = Math.hypot((X[0][0]-Y[0][0])*s[0], (X[0][1]-Y[0][1])*s[1])*111; if(km < .5 && len > 10){ seam.set(j, ~i); console.log(f, n, 'seam', (X[0][0]*s[0]+t[0]).toFixed(2), (X[0][1]*s[1]+t[1]).toFixed(2), 'closed,', len.toFixed(0), 'km long,', (km*1000).toFixed(0), 'm apart'); extra++; } }));
    const sew = a=>Array.isArray(a[0]) ? a.map(sew) : a.map(x=>seam.has(x) ? seam.get(x) : seam.has(~x) ? ~seam.get(~x) : x); if(seam.size) geos.forEach(q=>{ q.arcs = sew(q.arcs); }); }
  use.clear(); geos.forEach(q=>walk(q.arcs, nameOf(q)));
  const once = [...use].filter(([,n])=>n.length === 1).map(([i,n])=>[i, n[0]]), eq = (a, b)=>a[0] === b[0] && a[1] === b[1], ll = p=>[(p[0]*s[0]+t[0]).toFixed(3), (p[1]*s[1]+t[1]).toFixed(3)].join(' ');
  const swap = new Map();
  for(const [i, n] of once){ const X = A[i]; if(X.length !== 2) continue;
    const [a, b] = X, on = p=>(p[0]-a[0])*(b[1]-a[1]) === (p[1]-a[1])*(b[0]-a[0]) && Math.min(a[0],b[0]) <= p[0] && p[0] <= Math.max(a[0],b[0]) && Math.min(a[1],b[1]) <= p[1] && p[1] <= Math.max(a[1],b[1]);
    /* the neighbours' lines that lie on this edge, chained from a to b */
    const cand = once.filter(([j, m])=>j !== i && m !== n && A[j].every(on)); const chain = []; let at = a;
    while(!eq(at, b)){ const c = cand.find(([j])=>!chain.some(x=>(x < 0 ? ~x : x) === j) && (eq(A[j][0], at) || eq(A[j][A[j].length-1], at))); if(!c) break; const fw = eq(A[c[0]][0], at); chain.push(fw ? c[0] : ~c[0]); at = fw ? A[c[0]][A[c[0]].length-1] : A[c[0]][0]; }
    if(chain.length && eq(at, b)){ swap.set(i, chain); console.log(f, n, ll(a), '→', ll(b), '= the lines of', chain.map(x=>use.get(x < 0 ? ~x : x)[0]).join(' + ')); }
  }
  const put = a=>Array.isArray(a[0]) ? a.map(put) : a.flatMap(x=>{ const c = swap.get(x < 0 ? ~x : x); return !c ? [x] : x >= 0 ? c : c.slice().reverse().map(y=>~y); });
  g.objects.countries.geometries.forEach(q=>{ q.arcs = put(q.arcs); });
  console.log(f, swap.size, 'edges joined'); if(!DRY && (swap.size || extra)) fs.writeFileSync(path.join(R, f), JSON.stringify(g));
}
