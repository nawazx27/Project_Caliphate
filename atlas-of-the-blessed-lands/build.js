// Assemble the single-file atlas page.
const fs = require('fs');
let esb; try { esb = require('/opt/npm-tools/node_modules/esbuild'); } catch(e){ try { esb = require('esbuild'); } catch(e2){ esb = null; } }
const MIN = esb && !process.argv.includes('--nomin');
const R = f => fs.readFileSync(f, 'utf8');
const gen = JSON.stringify(JSON.parse(R('src/generated.json')));
const relief = 'data:image/webp;base64,' + fs.readFileSync('relief_full.webp').toString('base64');
const relief2 = 'data:image/webp;base64,' + fs.readFileSync('relief_world.webp').toString('base64');
const relief3 = fs.existsSync('relief_heart.webp') ? 'data:image/webp;base64,' + fs.readFileSync('relief_heart.webp').toString('base64') : '';   /* Version 515: the heartlands' sharp relief */
/* the base maps are TopoJSON whose arcs are already whole-number steps; each arc is packed as text (marker \u0002, see below) */
/* Version 534: the rivers and lakes come from src/water.json (tools/v534_rivers_lakes.py) now, so the base map's own shorter ones, and the arcs only they used, are left out of the page */
const noWater = t => { delete t.objects.rivers; delete t.objects.lakes; const used = new Map(), walk = a => Array.isArray(a) ? a.map(walk) : (i => { const j = i < 0 ? ~i : i; if(!used.has(j)) used.set(j, used.size); const n = used.get(j); return i < 0 ? ~n : n; })(a);
  Object.values(t.objects).forEach(o => (o.geometries || [o]).forEach(g => { if(g.arcs) g.arcs = walk(g.arcs); })); const arcs = []; used.forEach((n, j) => { arcs[n] = t.arcs[j]; }); t.arcs = arcs; return t; };
const baseMap = f => { const t = JSON.parse(R(f)); return t.objects.rivers ? noWater(t) : t; };
const packTopo = f => { const t = baseMap(f); t.arcs = t.arcs.map(arc => '\u0002' + arc.map(([a, b]) => encNum(a) + encNum(b)).join('')); return JSON.stringify(t).replace(/</g, '\\u003c'); };
/* outline data as a JSON block ("<" escaped so no string can close the script tag) */
/* the V2 province shapes are not drawn on the page (since Version 41): it needs only each province's box, to zoom to it from the notes */
const caliphD = JSON.parse(R('src/caliph.json'));
(caliphD.v2.units || []).forEach(u=>{ let x0 = 180, y0 = 90, x1 = -180, y1 = -90; (u.polys || []).forEach(p=>p[0].forEach(([x,y])=>{ x0 = Math.min(x0,x); x1 = Math.max(x1,x); y0 = Math.min(y0,y); y1 = Math.max(y1,y); }));
  if(x1 > x0) u.b = [x0, y0, x1, y1]; delete u.polys; });
/* every list of points (all are at 0.001°) is packed into a short text: whole-number steps from the point before, written like the
   polyline format (5 bits a character, from '?'); the page unpacks it on load (unpackRings in head.js). Lossless; the data is about a
   third the size. Lists that are not exactly at 0.001° are left as they are. */
const isRing = o => Array.isArray(o) && o.length >= 2 && Array.isArray(o[0]) && o[0].length === 2 && typeof o[0][0] === 'number';
const at3 = r => r.every(q => q.length === 2 && q.every(v => Math.abs(v*1000 - Math.round(v*1000)) < 1e-6));
const encNum = v => { v = v < 0 ? ~(v << 1) : v << 1; let t = ''; while(v >= 0x20){ t += String.fromCharCode((0x20 | (v & 0x1f)) + 63); v >>= 5; } return t + String.fromCharCode(v + 63); };
const encRing = r => { let px = 0, py = 0, t = '\u0001'; for(const [x, y] of r){ const ix = Math.round(x*1000), iy = Math.round(y*1000); t += encNum(ix - px) + encNum(iy - py); px = ix; py = iy; } return t; };
const pack = o => Array.isArray(o) ? (isRing(o) && at3(o) ? encRing(o) : o.map(pack)) : (o && typeof o === 'object') ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, pack(v)])) : o;
/* Version 268: the outlines no longer on the page (old V5 'sah', V6 'af', V7 'eu' of Version 267, and the older 'x', 'x3', 'me')
   keep their km2 and state rows for the texts, but their shapes are left out of the page (about 2 MB less to load on a phone);
   the full data stays in src/caliph.json */
const HIDDEN_OUTLINES = ['sas', 'sah', 'af', 'eu', 'x', 'x3', 'me', 'me8', 'ca', 'rom', 'v2', 'me2', 'arb'];   /* Version 521: V2 (arb, the whole-Nile version) removed at the author's request; data kept; V3-V6 renumbered V2-V5 */   /* Version 517: V3 (me2, the heartland) removed at the author's request; data kept; V4-V7 renumbered V3-V6 */   /* Version 326: V6 (v2, the Super Caliphate) removed at the author's request; data kept */   /* Version 312: V6 (rom, the Mediterranean version) removed at the author's request; the Super Caliphate already holds it and becomes V6 */   /* Version 296: V2 (me8) and V4 (ca) removed at the author's request */   /* Version 283: CALIPH.sas is now the V5 of the Indian subcontinent (the old V5 shape stays in tools/data/v5_shape_v276.json) */
const caliphPage = Object.fromEntries(Object.entries(caliphD).map(([k, v]) => [k, HIDDEN_OUTLINES.includes(k) && v && v.polys ? Object.assign({}, v, {polys: []}) : v]));
/* Version 562: most rings (islands above all) are the same in several outlines: each different ring goes into the page once (ringPool) and the outlines name it by number */
const caliphP = pack(caliphPage), ringPool = [], ringNo = new Map();
for(const v of Object.values(caliphP)) if(v && typeof v === 'object' && !Array.isArray(v) && Array.isArray(v.polys) && v.polys.length > 50) v.polys = {ix: v.polys.map(p => p.map(r => { if(!ringNo.has(r)){ ringNo.set(r, ringPool.length); ringPool.push(r); } return ringNo.get(r); }))};
caliphP.ringPool = ringPool;
const caliphJ = JSON.stringify(caliphP).replace(/</g, '\\u003c');
const coastJ = fs.existsSync(__dirname + '/src/coast_index.json') ? R('src/coast_index.json').replace(/</g, '\\u003c') : 'null';   /* Version 562: which file of coast/ holds the fine coast of each 5-degree square (tools/v562_coast) */
/* Version 534: every river and lake comes with a simpler copy ("lo") for the zoomed-out views, made here once (Douglas-Peucker in the map's own projection, so it is even at every latitude) */
const mercY = lat => Math.log(Math.tan(Math.PI/4 + lat*Math.PI/360))*180/Math.PI;
const rdp = (r, eps) => { const n = r.length; if(n < 3) return r; const X = r.map(q => q[0]), Y = r.map(q => mercY(q[1])), keep = new Uint8Array(n); keep[0] = keep[n-1] = 1; const st = [0, n-1], e2 = eps*eps;
  while(st.length){ const j = st.pop(), i = st.pop(); if(j - i < 2) continue; const dx = X[j]-X[i], dy = Y[j]-Y[i], L2 = dx*dx + dy*dy; let md = -1, mi = -1;
    for(let k = i+1; k < j; k++){ const px = X[k]-X[i], py = Y[k]-Y[i]; let t = L2 ? (px*dx + py*dy)/L2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t; const qx = px - t*dx, qy = py - t*dy, d2 = qx*qx + qy*qy; if(d2 > md){ md = d2; mi = k; } }
    if(md > e2){ keep[mi] = 1; st.push(i, mi, mi, j); } }
  return r.filter((q, i) => keep[i]); };
const LO_EPS = 0.012, rsize = r => { let x0 = 999, x1 = -999, y0 = 999, y1 = -999; r.forEach(([x, y]) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }); return Math.max(x1 - x0, y1 - y0); };
const loLines = P => P.filter(r => rsize(r) > 0.03).map(r => rdp(r, LO_EPS));
const withLo = L => L.map(r => r.parts ? Object.assign({}, r, {lo: r.area ? r.parts : loLines(r.parts)}) : r);
/* rings are turned so that shores run one way and islands the other, so lakes can be drawn as one shape */
const areaS = r => { let a = 0; for(let i = 0; i < r.length; i++){ const p = r[i], q = r[(i+1) % r.length]; a += p[0]*q[1] - q[0]*p[1]; } return a; };
const orient = P => P.flatMap(poly => poly.map((r, i) => (areaS(r) > 0) === (i === 0) ? r : r.slice().reverse()));
const waterD = JSON.parse(R('src/water.json')), loRings = rs => rs.filter(r => rsize(r) > 0.12).map(r => rdp(r, LO_EPS)).filter(r => r.length > 3);
const lakeR = orient(waterD.lakes.flatMap(l => l.polys)), seasR = orient(waterD.seasonal);
const waterJ = JSON.stringify(pack({rivers: waterD.rivers.map(b => ({z: b.z, c: b.c, parts: b.parts, lo: b.z < 2 ? loLines(b.parts) : []})), lakes: lakeR, lakesLo: loRings(lakeR), seas: seasR, seasLo: loRings(seasR)})).replace(/</g, '\\u003c');
/* Version 551: "Nature restored" (tools/v551_nature.py): which of today's lake shores are left out while it shows (reservoirs, and lakes then drawn at full size) */
const inRing = (x, y, r) => { let f = false; for(let i = 0, j = r.length-1; i < r.length; j = i++) if((r[i][1] > y) !== (r[j][1] > y) && x < (r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1]) + r[i][0]) f = !f; return f; };
const natureJ = (() => { const N = JSON.parse(R('src/nature.json')), G = JSON.parse(R('src/nature_tiles.json')), off = {}, hit = new Set(); let i = 0;   /* Version 553: one set for all five versions; every lake, marsh and picture carries a number telling its versions (V1 1, V2 2, V3 4, V4 8, V5 16) */
  waterD.lakes.forEach(l => l.polys.forEach(p => { let b = 0; N.off.forEach((q, n) => { if(inRing(q[0], q[1], p[0])){ hit.add(n); b |= q[2]; } }); if(b) p.forEach((r, j) => { off[i + j] = b; }); i += p.length; }));
  if(hit.size !== N.off.length) throw new Error('src/nature.json: a lake to leave out was not found');
  const lo = {}; lakeR.map((r, n) => [r, off[n] || 0]).filter(q => rsize(q[0]) > 0.12 && rdp(q[0], LO_EPS).length > 3).forEach((q, n) => { if(q[1]) lo[n] = q[1]; });
  const set = L => L.map(([b, rings]) => [b, pack(orient([rings]))]);
  G.pic = Object.fromEntries(G.have.a.map(q => [q[0] + '_' + q[1], 'data:image/webp;base64,' + fs.readFileSync(__dirname + '/nature/a/' + q[0] + '_' + q[1] + '.webp').toString('base64')]));   /* Version 561: the nine pictures for the whole view go inside the page, so nothing has to be fetched for them */
  return JSON.stringify({tiles: G, lakes: set(N.lakes), marsh: set(N.marsh), offLo: lo, off}).replace(/</g, '\\u003c'); })();
const fourRiversJ = JSON.stringify(pack(withLo(JSON.parse(R('src/four_rivers.json')).rivers))).replace(/</g, '\\u003c');   /* Version 430: the four rivers of Muslim 2839 traced end to end (tools/v430_trace_rivers.py) */
const tracedRiversJ = JSON.stringify(pack(withLo(JSON.parse(R('src/traced_rivers.json')).rivers))).replace(/</g, '\\u003c');   /* Version 512: other rivers traced end to end (the Aras, tools/v512_trace_aras.py; Version 534: the Tigris and the rivers of al-Shām, Iraq and western Iran) */
const reliefTilesJ = JSON.stringify(JSON.parse(R('src/relief_tiles.json')));   /* Version 534: which sharp relief pictures there are in relief/ */
const geo = packTopo('geo2.json'), geoLo = packTopo('landlo.json');
/* Version 98: the two coarse coastlines drawn when zoomed out (landLOD levels 0 and 1 in src/eng_b.js) are made here once,
   with the same projection, data and simplifyD as the page, instead of on the reader's phone each time the page opens */
const landLodJ = (() => {
  const d3n = require('./node_modules/d3'), tj = require('./node_modules/topojson-client'), g = baseMap('geo2.json');
  const src = R('src/eng_b.js'), grab = (a, b) => src.slice(src.indexOf(a), src.indexOf(b));
  const simplifyD = new Function(grab('function parseD(', 'function clipRing(') + grab('function simplifyD(', '/* used below k') + 'return simplifyD;')();
  const proj0 = d3n.geoMercator().fitSize([1000,1000], {type:"MultiPoint", coordinates:[[27,9],[61,41]]});
  const PX0 = proj0([0, 0])[0], PXK = proj0([1, 0])[0] - PX0, proj = ll => [PX0 + ll[0]*PXK, proj0([0, ll[1]])[1]];   /* Version 545: as in src/eng_b.js, plain past 180 */
  const t = g.transform, sx = t ? t.scale[0] : 1, sy = t ? t.scale[1] : 1, tx = t ? t.translate[0] : 0, ty = t ? t.translate[1] : 0;
  const projT = (g, t) => { const sx = t ? t.scale[0] : 1, sy = t ? t.scale[1] : 1, tx = t ? t.translate[0] : 0, ty = t ? t.translate[1] : 0; return {type:'Topology', objects:g.objects, arcs:g.arcs.map(arc => { let x = 0, y = 0;
    return arc.map(p => { if(t){ x += p[0]; y += p[1]; } else { x = p[0]; y = p[1]; } return proj([x*sx + tx, y*sy + ty]); }); })}; };
  const geoP = projT(g, t);
  const landD = d3n.geoPath()(tj.merge(geoP, geoP.objects.countries.geometries));
  /* Version 562: a phone opens between the two (k 0.6 to 1.5), so that copy comes ready-made too, and so does the coast the water lines follow */
  const seenD = new Function(grab('function seenD(', 'const seenL =') + 'return seenD;')(), gl = baseMap('landlo.json'), glP = projT(gl, gl.transform), loD = d3n.geoPath()(tj.merge(glP, glP.objects.countries.geometries));
  /* packed like the outlines: each ring is 'Z' (closed) or 'O', then whole-number steps in hundredths of a pixel */
  const packD = d => (d.match(/M[^M]*/g) || []).map(r => { const z = /Z\s*$/.test(r); let px = 0, py = 0, t = z ? 'Z' : 'O';
    for(const m of r.matchAll(/[ML]\s*(-?[\d.]+(?:e-?\d+)?)[ ,]+(-?[\d.]+(?:e-?\d+)?)/g)){ const x = Math.round(+m[1]*100), y = Math.round(+m[2]*100); t += encNum(x - px) + encNum(y - py); px = x; py = y; }
    return t; });
  const wl = [[8, 0.25], [2.8, 0.6], [1.1, 1.5]].map(([e, k]) => packD(seenD(simplifyD(loD, e), 1/k, 5, 0)));
  /* Version 123: the same two coarse copies of V2's outline (the version the page opens with), so the opening view does not wait for
     its full 46,000-point path; n (its number of points) lets the page check they were made from this same outline */
  const ringD = rg => 'M' + rg.map(p => proj(p).map(v => v.toFixed(2)).join(',')).join('L') + 'Z';
  const OPEN_KEY = 'shj';   /* Version 444: opens on V1 */   /* Version 386: the outline the page opens on (keep in step with XV in src/eng_c.js and the pressed buttons in src/body.html) */
  const cxD = caliphD[OPEN_KEY].polys.map(poly => poly.map(ringD).join('')).join(''), cxN = caliphD[OPEN_KEY].polys.flat().reduce((t, r) => t + r.length, 0);
  /* Version 508: the two coarse copies of EVERY version's outline come with the page, not only the opening one's, so the phone does not
     spend seconds after opening simplifying the other six outlines (long tasks that made the first taps slow) */
  const cxs = ['shj', 'me9', 'grm', 'tib', 'sup'].filter(k => caliphD[k]).map(k => { const d = caliphD[k].polys.map(poly => poly.map(ringD).join('')).join('');
    return {k, n:caliphD[k].polys.flat().reduce((t, r) => t + r.length, 0), lod:[simplifyD(d, 3), simplifyD(d, 0.8)].map(packD)}; });
  const sig = g.arcs.length + ':' + g.arcs.reduce((t, a) => t + a.length, 0);   /* Version 528: the page checks this (GEO_SIG in src/eng_b.js) instead of the length of the full land path, which it no longer makes at opening */
  return JSON.stringify({n:landD.length, sig, lod:[simplifyD(landD, 3), simplifyD(landD, 0.8), simplifyD(landD, 0.3)].map(packD), wl, cx:{k:OPEN_KEY, n:cxN, lod:[simplifyD(cxD, 3), simplifyD(cxD, 0.8), simplifyD(cxD, 0.3)].map(packD)}, cxs}).replace(/</g, '\\u003c');
})();
const natJ = JSON.stringify(pack(Object.assign(JSON.parse(R('src/nat.json')), {pol: undefined}))).replace(/</g, '\\u003c');   /* Natural + political was removed in Version 60 */

let js = [R('src/head.js'), R('src/old_data.js'), R('src/new_geom.js').replace('__GENERATED__', gen), R('src/new_info.js'), R('src/eng_a.js'), R('src/new_names.js'), R('src/eng_b.js'), R('src/eng_c.js'), R('src/eng_d.js'), R('src/eng_e.js'), R('src/start.js'), R('src/polish.js')].join('\n');
js = js.replace('__RELIEF__', relief).replace('__RELIEF2__', relief2).replace('__RELIEF3__', relief3) + '\n})();\n';
if(MIN){ const before = js.length; js = esb.transformSync(js, {minify:true, charset:'utf8', target:'es2020', legalComments:'none'}).code; console.log('js', before, '->', js.length); }

const fonts = `<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:ital,wght@0,500;0,700;1,500&family=Alegreya+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Alegreya+Sans+SC:wght@500;700&family=Amiri:wght@400;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap">`;

let css = R('src/style.css').replace('__GRAIN__', 'data:image/png;base64,' + R('src/grain.b64').trim()).replace('__GRAIN2__', 'data:image/png;base64,' + R('src/grain2.b64').trim());
/* Version 554: the oldest browsers that know color-mix(), which the page needs; esbuild then adds the -webkit- forms older iPhones want */
if(MIN){ const before = css.length; css = esb.transformSync(css, {loader:'css', minify:true, charset:'utf8', target:['chrome111', 'firefox113', 'safari16.2', 'ios16.2']}).code; console.log('css', before, '->', css.length); }
let page = `<meta charset="utf-8">
<title>Atlas of the Blessed Lands</title>
<meta name="claude:search" content="An interactive map of the blessed lands of the Qur’an and hadith, with five outlines (V1 to V5) drawn by the author. Pan, zoom, search for a place, switch versions, layers and natural or internal lines, and read sourced notes. Looks like a printed parchment atlas with shaded hills. Also: Bilād al-Shām atlas, historical map, caliphate map.">
${fonts}
<style>
${css}
</style>
${R('src/body.html')}
<script>/* Version 508: only the parts of d3 7.9 the atlas uses (selection, transition, zoom, geo, min), 70 KB instead of 280 KB, inline; made by esbuild from src/vendor/d3_entry.js */${R('src/vendor/d3custom.min.js').replace(/<\/script/gi, '<\\/script')}</script>
<script>/* Version 534: topojson-client 3.1.0 (ISC licence, Mike Bostock) comes inside the page too, so the map needs no other host to open */${R('node_modules/topojson-client/dist/topojson-client.min.js').replace(/<\/script/gi, '<\\/script')}</script>
<script type="application/json" id="geo">${geo}</script>
<script type="application/json" id="geolo">${geoLo}</script>
<script type="application/json" id="caliph">${caliphJ}</script>
<script type="application/json" id="fourrivers">${fourRiversJ}</script>
<script type="application/json" id="tracedrivers">${tracedRiversJ}</script>
<script type="application/json" id="water">${waterJ}</script>
<script type="application/json" id="nature">${natureJ}</script>
<script type="application/json" id="coastindex">${coastJ}</script>
<script type="application/json" id="relieftiles">${reliefTilesJ}</script>
<script type="application/json" id="nat">${natJ}</script>
<script type="application/json" id="landlod">${landLodJ}</script>
<script>
${js}</script>
`;

// honorific after the name of Allah (standalone or possessive), once
const before = (page.match(/Allah|Allāh/g) || []).length;
// (not inside a person's name such as ʿAbd Allāh, "servant of Allah", where the name is the man's, not a mention of Allah)
const NAME = String.raw`(?<!\b[ʿ'‘]?Abd[ -])(?<!\b[ʿ'‘]?Abd-?)`;
page = page.replace(new RegExp(NAME + String.raw`\b(Allah|Allāh)(?!['’]s)(?![\wāḥ-])(?!\s*ﷻ)`, 'g'), '$1 ﷻ').replace(new RegExp(NAME + String.raw`\bAllah['’]s(?!\s*ﷻ)`, 'g'), m => m + ' ﷻ');
page = page.replace(/ﷻ\s*ﷻ/g, 'ﷻ');
fs.writeFileSync('index.html', page);
// local test copy wrapped like the publish skeleton
fs.writeFileSync('test.html', '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><link rel="stylesheet" href="test-fonts.css"><style>:root{color-scheme:light;padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,sans-serif;background:#fafaf9}img{max-width:100%}[hidden]{display:none!important}</style></head><body>' + page + '</body></html>');
const bare = (page.match(new RegExp(NAME + String.raw`(Allah|Allāh)(?!['’]?s? ﷻ)`, 'g')) || []).length;
console.log('written', page.length, 'bytes; Allah mentions', before, 'bare after:', bare);
