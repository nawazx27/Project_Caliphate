/* ================= v4 engine, part B: projection, scaffold, regions ================= */
const proj = d3.geoMercator().fitSize([1000,1000], {type:"MultiPoint", coordinates:[[27,9],[61,41]]});
/* Version 545: the sheet's edge lies in the empty Pacific at 169.3 W (190.7 E), not at 180, which runs through Fiji. Land beyond 180 is stored with longitudes up
   to 190.7 (tools/v545_pacific_seam.js), so points are placed with the plain Mercator formula: d3's own turns 181 back into -179 */
const PX0 = proj([0, 0]), PXK = proj([1, 0])[0] - PX0[0], R2D = 180/Math.PI;
LN.place(PX0[0], PX0[1], PXK); const P = ll => [PX0[0] + ll[0]*PXK, LN.yOf(ll[1])];
const invP = p => { const q = proj.invert([PX0[0], p[1]]); return [(p[0] - PX0[0])/PXK, q[1]]; }, lon180 = l => l > 180 ? l - 360 : l;
const gp = d3.geoPath(proj);
/* the map sheet: everything the base map covers */
const SHEET = {w:-169.3, s:-85, e:190.7, n:85};   /* Version 65: the whole Earth (Mercator is cut at 85° N and S, as web maps are) */
const SHEET_NW = () => P([SHEET.w, SHEET.n]), SHEET_SE = () => P([SHEET.e, SHEET.s]);
/* the shaded relief covers the old sheet of Versions 12–64: the Atlantic to Burma, the Cape of Good Hope to the Baltic */
const RELIEF_BOX = {w:-30, s:-36.5, e:104, n:60};
const lineD = pts => "M" + pts.map(p=>P(p).map(v=>v.toFixed(2)).join(",")).join("L");
const ringD = pts => lineD(pts) + "Z";
const runsRing = runs => { const out=[]; runs.forEach((r,i)=>r.p.forEach((pt,j)=>{ if(i>0&&j===0) return; out.push(pt); })); return out; };
const circleRing = (c, km) => d3.geoCircle().center(c).radius(km/111.32).precision(4)().coordinates[0];

/* The base map (coasts, borders, deserts) comes as arcs, each shared border once, and lists of arcs for what is drawn (build.js). An arc is unpacked and placed on the map the first time
   something needs it. Version 568: before, the whole world was unpacked point by point at opening, twice over, though the opening view draws from the coarse copies */
const baseArcs = (name, q) => { let at = null; const had = []; return i => had[i] || (had[i] = (()=>{ const [s, a, e] = ROWS[name]; if(!at) at = LN.starts(s, a, e); return LN.degrees(s, at[i], e, q); })()); };
const arcLo = baseArcs('lo', 1000), arcFew = baseArcs('few', 10000), arcGeo = baseArcs('geo', 10000);
/* closed: areas, without the point that repeats the first; otherwise open lines */
const joined = (lists, arc, closed) => lists.map(r => { const a = LN.join(r, arc); return LN.mk(closed ? a.subarray(0, a.length - 2) : a, closed); });
const listRow = name => LN.lists(...ROWS[name]), listText = t => LN.lists(t, 0, t.length), once = f => { let v; return () => v || (v = f()); };
const landLo = once(()=>joined(listRow('lo.land'), arcLo, true)), bordersLo = once(()=>joined(listRow('lo.bord'), arcLo, false)), landFull = once(()=>joined(listRow('geo.land'), arcGeo, true)), bordersFull = once(()=>joined(listRow('geo.bord'), arcGeo, false));
const BASE = JSON.parse(blockText('base'));
/* FULL: everything needed for the finest detail has arrived (the outlines, the base map, the rivers and lakes). Until then the page draws its coarser copies at every zoom (set after DEEP in src/eng_c.js) */
let FULL = false;

/* ---------------- main map scaffold ---------------- */
const svg = d3.select('#map');
const wrapEl = document.getElementById('mapwrap');
const sdefs = svg.append('defs');
/* the main map's land outline (landMP), swapped for coarser copies while zoomed out; the detail maps cut theirs from the full one (src/eng_d.js) */
const landMP = sdefs.append('path').attr('id','landMP').attr('d', '');   /* Version 528: filled by the first redraw at the level of detail for its zoom (landLv starts at -1), so opening does not hand the browser the full outline first */
sdefs.append('clipPath').attr('id','landclip').append('use').attr('href','#landMP');
const landLoP = sdefs.append('path').attr('id','landLoP');   /* its shape is set for the zoom in render (wlLOD) */
const arabP = sdefs.append('clipPath').attr('id','arabclip').append('path'); let arabSet = false;   /* the Arabian Peninsula's countries, for Tihāmah's fill: written when that layer is first shown (applyLayers) */
svg.append('rect').attr('width','100%').attr('height','100%').attr('fill','var(--sea)');
/* Version 227: engraved sea, fine horizontal rules as in printed book maps */
{ const pt = sdefs.append('pattern').attr('id','engr').attr('patternUnits','userSpaceOnUse').attr('width',8).attr('height',3.2);
  pt.append('line').attr('x1',0).attr('x2',8).attr('y1',.6).attr('y2',.6).attr('class','engrl'); }
const engrRect = svg.append('rect').attr('width','100%').attr('height','100%').attr('fill','url(#engr)');
const world = svg.append('g');
/* engraved water lines: a thin ring of darker water at three distances from every coast, outermost first */
/* they follow a simplified coastline (much cheaper to stroke) and are drawn only at the smaller scales */
const gWL = world.append('g').attr('class','wlg');
[[20,'w2'],[9,'w1']].forEach(([w,c])=>{
  gWL.append('use').attr('href','#landLoP').attr('class','wl '+c).style('stroke-width', w+'px');
  gWL.append('use').attr('href','#landLoP').attr('class','wlm').style('stroke-width', (w-1.3)+'px');
});
gWL.append('use').attr('href','#landLoP').attr('class','coastglow g1');
world.append('use').attr('href','#landMP').attr('class','land');
const r0 = P([RELIEF_BOX.w, RELIEF_BOX.n]), r1 = P([RELIEF_BOX.e, RELIEF_BOX.s]);   /* relief covers the old sheet, in Mercator rows */
const gRelief = world.append('g').attr('data-layer','relief');
/* the relief image's edges fade to neutral grey (no effect under the overlay blend), so it meets the flat land beyond it without a seam */
/* no clip: the relief's sea is neutral grey, which the overlay blend leaves unchanged, and a clip on this many points is costly to paint */
/* Version 227: the rest of the world's relief (relief_world.webp, tools/relief/make_world_relief.py), made the same way at lower detail;
   neutral inside the old sheet, so the two meet without a seam */
const w0 = P([-180, 85]), w1 = P([180, -85]), RELIEFW_W = w1[0]-w0[0], RELIEFW_PX = 2700;
const reliefWorld = gRelief.append('image').attr('class','relief').attr('x', w0[0]).attr('y', w0[1]).attr('width', w1[0]-w0[0]).attr('height', w1[1]-w0[1]).attr('preserveAspectRatio','none');
/* Version 545: the same picture once more, a world's width to the east, for the strip beyond 180; drawn only while that strip is in view */
const reliefWorld2 = gRelief.append('image').attr('class','relief').attr('x', w1[0]).attr('y', w0[1]).attr('width', w1[0]-w0[0]).attr('height', w1[1]-w0[1]).attr('preserveAspectRatio','none').style('display','none');
/* Version 228: the world relief is decoded after the page has opened (about 0.1-0.2 s of work at start-up otherwise) */
let RELIEF2 = '', RELIEF3 = '';   /* Version 568: these two pictures come after the map's opening view */
late('relief2', ()=>{ RELIEF2 = blockText('relief2'); const setW = ()=>reliefWorld.attr('href', RELIEF2); if(window.requestIdleCallback) requestIdleCallback(setW, {timeout:2500}); else setTimeout(setW, 1200); });
late('relief3', ()=>{ RELIEF3 = blockText('relief3'); if(k0Relief && !MOVING) drawRelief(T.k); }); let k0Relief = false;
const RELIEF_W = r1[0]-r0[0], RELIEF_PX = 2680;   /* the relief picture is 2680 pixels wide and covers the old sheet */
const reliefImg = gRelief.append('image').attr('class','relief').attr('href', blockText('relief1')).attr('x', r0[0]).attr('y', r0[1]).attr('width', r1[0]-r0[0]).attr('height', r1[1]-r0[1]).attr('preserveAspectRatio','none');
/* Version 515: a sharp relief of real elevation for the heartlands, 22-64 E, 8-44 N (relief_heart.webp, tools/v515_relief_detail.py). It holds only
   the shade of the land (single ridges, wadis, scarps) in sepia with transparency, laid over the old picture with the normal blend (the
   old picture's overlay blend can hardly darken pale parchment). It is drawn only when zoomed in, where the old picture is enlarged into
   soft blobs, and decoded the first time it is needed, so opening the page costs nothing more */
const RH0 = P([15, 45]), RH1 = P([66, -5]);
const reliefHeart = gRelief.append('image').attr('class','relief-hd').attr('x', RH0[0]).attr('y', RH0[1]).attr('width', RH1[0]-RH0[0]).attr('height', RH1[1]-RH0[1]).attr('preserveAspectRatio','none').style('display','none');
let reliefHeartSet = false; const RH_W = RH1[0]-RH0[0], RH_PX = 2040;
/* Version 534: sharp relief of real elevation everywhere the versions reach (20 W - 159 E, 12 S - 64 N), in pictures of 1024 x 1024 points beside
   the page (relief/<level>/<x>_<y>.webp, tools/v534_relief_tiles.py), five levels of sharpness: 20, 40, 80, 160 and 320 points to a degree (the last two
   round the heartlands). Only the pictures the view needs are fetched, when it needs them (drawTiles in src/eng_c.js); until they are there, or if they
   cannot be fetched, the pictures inside the page are drawn as before. They sit in their own group, which undoes the map's scale, so their
   edges can be put on whole screen points and no hairline shows between two of them */
const gTiles = gRelief.append('g').attr('class','relief-tiles');
world.append('g').attr('data-layer','desert').selectAll('path').data(BASE.deserts).join('path').attr('class','desert').attr('d', d=>LN.path(joined(listText(d.r), arcFew, true)));
const gCountries = world.append('g').attr('data-layer','modern');
/* Version 528: the countries are never painted, only clicked (.country in style.css), so their click areas come from the simple copy
   (landlo.json); the full-detail shapes would make every redraw walk the whole world's borders for nothing */
/* Version 568: written once the map is on screen (countryAreas, src/start.js); the few countries too small for the simple copy, from the base map when it arrives */
gCountries.selectAll('path').data(BASE.countries).join('path').attr('class','country')
  .on('click', (e,d)=>{ e.stopPropagation(); showInfo('modern', d[1]); markSel(null); openSheet('infocard'); })
  .append('title').text(d=>d[1]);
const countryAreas = small => gCountries.selectAll('path').each(function(d, i){ if(!!d[2] === small) return; const L = d[2] ? joined(listText(d[2]), arcLo, true) : ROWS['geo.c' + i] ? joined(listRow('geo.c' + i), arcGeo, true) : []; this.__rings = L; this.setAttribute('d', this.__d0 = LN.path(L)); });   /* its lines are kept, so render need not read the text back */
/* Version 534: the rivers. Natural Earth's rivers, whole (src/water.json, tools/v534_rivers_lakes.py), in groups by rank: the great rivers and the next
   rank at every zoom, the smaller ones as you come closer (RIV_K). Rivers with their own end-to-end tracing from OpenStreetMap (the four rivers of
   the hadith, Version 430; the Aras, the Amu and Syr Darya, Versions 512-525; the Tigris, the Orontes, the Zabs, the Karun and others, Version 534) are drawn
   from it. Each is drawn from its simpler copy ("lo") until the zoom where every path is cut to the view (k 1.5), then from the full one */
/* the points stay packed until a copy is first drawn, so opening the page does not unpack the full rivers and lakes it is not yet showing */
const FOUR_R = JSON.parse(document.getElementById('fourrivers').textContent);
const TRACED_R = JSON.parse(document.getElementById('tracedrivers').textContent);
const WATER = JSON.parse(document.getElementById('water').textContent);
/* a packed line (or a list of points) in map units */
const lineOf = (p, z) => { if(typeof p === 'string') return LN.mk(LN.degrees(p, 1, p.length, 1000), z); const a = new Float64Array(2*p.length); p.forEach((c, i) => { const q = P(c); a[2*i] = q[0]; a[2*i+1] = q[1]; }); return LN.mk(a, z); };
const to2 = L => { for(const {a} of L) for(let i = 0; i < a.length; i++) a[i] = Math.round(a[i]*100)/100; return L; }, linesOf = parts => to2(parts.map(p => lineOf(p, false))), ringsOf = rings => to2(rings.map(p => lineOf(p, true)));
let WATER_ALL = null; const waterAll = () => WATER_ALL || (WATER_ALL = JSON.parse(blockText('waterfull')));   /* Version 568: the full rivers, lakes and salt lakes, after the opening view */
const RIV_K = [0, 0.75, 1.5];   /* the zoom each rank is drawn from */
const WPATH = [];   /* {el, lo, full, minK}: every water path, its two copies made when first needed (waterLOD in src/eng_c.js); lo and full give lines */
const waterPath = (g, cls, lo, full, minK) => { const el = g.append('path').attr('class', cls); WPATH.push({el, lo, full, minK: minK || 0, d:[null, null], lv:-1, lake:/\blake/.test(cls) || !cls}); return el; };
/* Versions 551 to 553: "Nature restored", a layer of every version (Nawaz: "Do a natural earth for all versions accurately"): the version as if every human damage were undone.
   The green cover is one set of pictures beside the page for all five (nature/a for the whole view, nature/b close in; drawNature in src/eng_c.js), fetched when the layer is first
   switched on and clipped to the outline. The marshes, and the lakes at full size, are shapes; the reservoirs are left out of the lakes while it shows. Every one of them carries a
   number telling its versions, added up (NAT_BIT: V1 1, V2 2, V3 4, V4 8, V5 16) */
let NATURE_ON = null; const NATURE = JSON.parse(document.getElementById('nature').textContent), NAT_V = ['shj','me9','grm','tib','sup'], NAT_BIT = {shj:1, me9:2, grm:4, tib:8, sup:16}, natBit = () => NAT_BIT[NATURE_ON];   /* NATURE_ON: the version it shows with, or null */
/* Versions 556 and 557 (Nawaz: "In nature mode... turn off modern borders", then "Only borders inside caliphates"): while "Nature restored" shows, the modern borders and the country names are left out
   inside the version's outline and stay outside it. The border lines are cut once per version and kept (natCut), so a redraw draws less than on the everyday map and needs no clip path.
   The disputed areas (all inside every version) are hidden by the style sheet */
const NAT_ROOM = {};
/* natRoom(version)(x, y), map units: how far the outline is, straight east or west; below zero inside it. The outline's edges are kept in rows, so one question reads only a few of them */
const natRoom = k => { if(NAT_ROOM[k]) return NAT_ROOM[k];
  const E = []; let y0 = 1e9, y1 = -1e9; for(const {a} of CX.linesOf(k)){ const n = a.length; for(let i = 0; i < n; i += 2){ const j = (i + 2) % n; if(a[i+1] !== a[j+1]) E.push(a[i], a[i+1], a[j], a[j+1]); if(a[i+1] < y0) y0 = a[i+1]; if(a[i+1] > y1) y1 = a[i+1]; } }
  const N = 3000, h = (y1 - y0)/N || 1, rows = Array.from({length:N}, ()=>[]), row = y => Math.max(0, Math.min(N - 1, Math.floor((y - y0)/h)));
  for(let e = 0; e < E.length; e += 4){ const p = row(Math.min(E[e+1], E[e+3])), q = row(Math.max(E[e+1], E[e+3])); for(let r = p; r <= q; r++) rows[r].push(e); }
  return NAT_ROOM[k] = (x, y) => { if(y < y0 || y > y1) return 1e9; let odd = false, gap = 1e9;
    for(const e of rows[row(y)]){ const ay = E[e+1], by = E[e+3]; if((ay > y) === (by > y)) continue; const d = (E[e+2] - E[e])*(y - ay)/(by - ay) + E[e] - x; if(d > 0) odd = !odd; if(Math.abs(d) < gap) gap = Math.abs(d); }
    return odd ? -gap : gap; }; };
/* the stretches of these lines (flat x,y arrays) outside a version's outline; a long straight border is tried every quarter of a degree, a crossing is found by halving */
const natCut = (lines, k) => { const room = natRoom(k), out = (x, y) => room(x, y) >= 0, step = (P([1,0])[0] - P([0,0])[0])/4, res = [];
  for(const {a} of lines){ let cur = null, px = a[0], py = a[1], po = out(px, py); if(po) cur = [px, py];
    for(let i = 2; i < a.length; i += 2){ const ex = a[i], ey = a[i+1], sx = px, sy = py, m = Math.max(1, Math.ceil(Math.hypot(ex - sx, ey - sy)/step));
      for(let t = 1; t <= m; t++){ const x = t === m ? ex : sx + (ex - sx)*t/m, y = t === m ? ey : sy + (ey - sy)*t/m, o = out(x, y);
        if(o !== po){ let ix = o ? px : x, iy = o ? py : y, ox = o ? x : px, oy = o ? y : py; for(let q = 0; q < 14; q++){ const mx = (ix + ox)/2, my = (iy + oy)/2; if(out(mx, my)){ ox = mx; oy = my; } else { ix = mx; iy = my; } }
          if(o) cur = [ox, oy]; else { cur.push(ox, oy); res.push(cur); cur = null; } }
        if(o && (t === m || o !== po)) cur.push(x, y); px = x; py = y; po = o; } }
    if(cur && cur.length > 2) res.push(cur); }
  return res.map(r => LN.mk(Float64Array.from(r), false)); };
const natSet = L => NATURE_ON ? L.filter(q => q[0] & natBit()).flatMap(q => q[1]) : [];
const gNature = world.append('g').attr('class','nature').attr('data-layer','earthOn').style('display','none'), gNatPics = gNature.append('g').attr('clip-path','url(#caliphxclip)').append('g');
waterPath(gNature, 'marsh', ()=>ringsOf(natSet(NATURE.marsh)), ()=>ringsOf(natSet(NATURE.marsh))); WPATH[WPATH.length-1].lake = true;   /* drawn anew for each version, like the lakes */
{ const gR = world.append('g'); WATER.rivers.map((b, i)=>({b, i})).sort((a, b)=>b.b.z - a.b.z).forEach(({b, i})=>waterPath(gR, 'river' + (b.c ? ' ' + b.c : b.z ? ' minor' : ''), ()=>linesOf(b.lo), ()=>linesOf(waterAll().rivers[i]), RIV_K[b.z]));
  const gF = world.append('g'); TRACED_R.filter(r=>!r.area).forEach(r=>waterPath(gF, 'river ' + (r.cls || 'minor'), ()=>linesOf(r.lo), ()=>linesOf(r.parts), r.cls ? 0 : RIV_K[1]).attr('data-river', r.k).append('title').text(r.n));
  FOUR_R.forEach(r=>waterPath(gF, 'river major four', ()=>linesOf(r.lo), ()=>linesOf(r.parts)).attr('data-river', r.k).append('title').text(r.n + ' · one of the four rivers of Muslim 2839')); }
const gLava = world.append('g').attr('data-layer','lava');
LAVA.forEach(l=>gLava.append('path').attr('class','lavaf').attr('data-sel','lava').attr('d', ringD(l.p)).on('click', e=>{ e.stopPropagation(); select('lava'); }).append('title').text(l.n+' (approximate)'));
const gFill = world.append('g').attr('clip-path','url(#landclip)');
/* Version 534: seas and lakes that hold water in some years or seasons only (salt lakes, chotts, hamuns from OpenStreetMap; the Aral's eastern basin, Version 533): a pale sheet with a dashed shore */
waterPath(world, 'oldsea', ()=>ringsOf(WATER.seasLo), ()=>ringsOf(waterAll().seas));
TRACED_R.filter(r=>r.area && !r.lake).forEach(r=>waterPath(world, 'oldsea', ()=>ringsOf(r.lo), ()=>ringsOf(r.parts)).attr('data-river', r.k).append('title').text(r.n));
/* today's lakes and reservoirs, from OpenStreetMap where the versions reach (Version 534) with the Aral as it is today (Version 533, tools/v533_aral_current.py), from Natural Earth elsewhere */
const ARAL_R = TRACED_R.filter(r=>r.lake).flatMap(r=>r.polys.flat()), lakesNow = (L, lv)=>{ if(!NATURE_ON) return ringsOf(L.concat(ARAL_R)); const o = lv ? NATURE.off : NATURE.offLo, b = natBit(); return ringsOf(L.filter((r, i)=>!(o[i] & b)).concat(natSet(NATURE.lakes), b > 1 ? [] : ARAL_R)); };
const LAKES = {}, lakeLo = ()=>LAKES['lo' + NATURE_ON] || (LAKES['lo' + NATURE_ON] = lakesNow(WATER.lakesLo, 0)), lakeFull = ()=>LAKES['full' + NATURE_ON] || (LAKES['full' + NATURE_ON] = lakesNow(waterAll().lakes, 1));   /* the four lake paths share one set of lines */
waterPath(world.append('g'), 'lake', lakeLo, lakeFull);
/* lakes ringed inside their shores like the seas (an engraved water line just within the shore) */
const lakeRings = world.append('g').attr('clip-path','url(#lakeclip)');
{ waterPath(sdefs.append('clipPath').attr('id','lakeclip'), '', lakeLo, lakeFull);
  waterPath(lakeRings, 'lakering', lakeLo, lakeFull); waterPath(lakeRings, 'lakeringm', lakeLo, lakeFull); }
const gGrat = world.append('g').attr('data-layer','graticule').style('pointer-events','none');
const gratPath = gGrat.append('path').attr('class','grat');
/* borders: a simplified line at small scales, the full line close in (swapped in render) */
const BORD = {lo: LN.path(bordersLo()), els: null};
{ const gb = world.append('g').attr('data-layer','modern'); BORD.els = [gb.append('path').attr('class','mborder-halo'), gb.append('path').attr('class','mborder')]; }
/* Close in, the browser pays for a long dashed line along its whole length, even the part far off screen: the border
   mesh alone took seconds per frame at the scale of the ḥarams. So the borders and the outlines are redrawn as just the
   stretch near the view (see render and src/lines.js), and very close in (al-Aqṣā, the ḥarams) every other path is cut to the
   area near the view as well: the browser otherwise walks every vertex of the coast, the regions and the land clip on every
   frame, at coordinates hundreds of thousands of pixels wide. */
const projLines = lines => lines.map(r=>{ const a = new Float64Array(r.length*2); r.forEach((c,i)=>{ const p = P(c); a[2*i]=p[0]; a[2*i+1]=p[1]; }); return LN.mk(a, false); });
const LV_K = [0.25, 0.6, 1.5], kStep = () => 2**Math.ceil(Math.log2(T.k));   /* the closest zoom a copy is used at */
/* Level of detail (LN.thin and LN.seen in src/lines.js): which copy a zoom is drawn from: 0 below k 0.25, 1 below 0.6, 2 below 1.5, 3 the full lines. Every copy of the land and the two coarsest of each
   outline come ready-made with the page (build.js). Version 568: if the copy wanted has not arrived yet, the nearest one that has is drawn for the moment */
const wantLv = () => T.k < 0.25 ? 0 : T.k < 0.6 ? 1 : T.k < 1.5 ? 2 : 3;
const landHas = lv => lv === 3 ? FULL : !!ROWS['land' + lv], landLvNow = () => { const w = wantLv(); return landHas(w) ? w : 2; };
const LAND_D = [], WL_D = [], landLOD = lv => LAND_D[lv] || (LAND_D[lv] = LN.path(LN.coarse(...ROWS['land' + lv])));
/* Version 562: the coast the water lines follow, as coarse as their soft strokes allow at each zoom (they are seven wide strokes, the dearest thing on the map to paint) */
const wlLOD = lv => WL_D[lv] || (WL_D[lv] = LN.path(LN.coarse(...ROWS['wl' + lv])));
/* A shape on the page is either path text, or (close in) lines of which render writes the part near the view. putText and putLines tell render which */
const putText = (el, d) => { el.__src = null; el.__dc = undefined; el.setAttribute('d', d); }, putLines = (el, src) => { el.__src = src; el.__new = true; };
const whenIdle = f => (window.requestIdleCallback ? requestIdleCallback(f, {timeout:4000}) : setTimeout(f, 1500));
let landLv = -1, VIEW_SET = false;   /* VIEW_SET: the opening view is in place, so the right coarse coastline can be chosen */
const CLIPS = [];   /* {els, lines(), full(), key()}: strokes swapped for their clipped stretch close in; full gives path text, lines gives lines */
const bordAll = lo => lo || !FULL ? bordersLo() : bordersFull();
const BORD_OUT = {}, bordOut = lo => BORD_OUT[lo + NATURE_ON] || (BORD_OUT[lo + NATURE_ON] = natCut(bordAll(lo), NATURE_ON));   /* Version 557: only the stretches outside the outline */
CLIPS.push({els: BORD.els, fine:()=>FINE.borders(NATURE_ON), key: ()=> (T.k < 2.2 || !FULL ? 'lo' : 'full') + (NATURE_ON || '') + (FULL ? '' : '*'),
  full: ()=> NATURE_ON && FULL ? LN.path(bordOut(true)) : BORD.lo,   /* seen whole only below k 0.9, so always the simple line */
  lines: ()=> NATURE_ON && FULL ? bordOut(false) : bordAll(false)});
const gDisp = world.append('g').attr('data-layer','disputed');
BASE.disputed.forEach(f=>gDisp.append('path').attr('class','dispfill').attr('d', LN.path(joined(listText(f.r), arcFew, true))).on('click', e=>{ e.stopPropagation(); showInfo('modern', f.n); markSel(null); openSheet('infocard'); }).append('title').text(f.n+' · '+f.note));
const gEdges = world.append('g');
const gRoutes = world.append('g');
const gTop = world.append('g');
/* Version 65: the base map covers the whole Earth, so there is no longer a sheet edge to mask */
const layerG = (parent, id) => parent.append('g').attr('data-layer', id);

function region(id, runs, colorVar, infoKey, title, parent){
  const fg = layerG(parent||gFill, id), eg = layerG(gEdges, id);
  fg.append('path').attr('class','rfill').attr('data-sel', infoKey).attr('d', ringD(runsRing(runs)))
    .style('fill', `var(${colorVar})`).on('click', e=>{ e.stopPropagation(); select(infoKey); }).append('title').text(title);
  runs.forEach(r=>{ if(r.c==='sea') return; eg.append('path').attr('class','edge c-'+r.c).attr('d', lineD(r.p)).style('stroke', `var(${colorVar})`); });
  return eg;
}
function coreEdge(id, core, outer, colorVar, hatch, infoKey, title){
  const cores = Array.isArray(core[0]) ? core : [core];
  const fg = layerG(gFill, id), eg = layerG(gEdges, id);
  const coreD = cores.map(c=>ringD(runsRing(c))).join('');
  fg.append('path').attr('class','hfill').attr('data-sel', infoKey).attr('d', ringD(runsRing(outer)) + coreD).attr('fill', `url(#${hatch})`)
    .on('click', e=>{ e.stopPropagation(); select(infoKey); }).append('title').text(title+' (included by some sources)');
  fg.append('path').attr('class','rfill').attr('data-sel', infoKey).attr('d', coreD).style('fill', `var(${colorVar})`)
    .on('click', e=>{ e.stopPropagation(); select(infoKey); }).append('title').text(title+' (included by every major source)');
  [outer].concat(cores).forEach((rs,i)=>rs.forEach(r=>{ if(r.c==='sea') return; eg.append('path').attr('class','edge c-'+(i===0?'uncertain':r.c)).attr('d', lineD(r.p)).style('stroke', `var(${colorVar})`).style('stroke-width', i===0?2:1.6); }));
}
region('jazirah', JAZIRAH, '--jaz', 'jazirah', 'Jazīrat al-ʿArab');
region('yemen', YEMEN, '--yemen', 'yemen', 'al-Yaman');
region('najd', NAJD, '--najd', 'najd', 'Najd (rough indication)');
region('bahrayn', BAHRAYN, '--bahr', 'bahrayn', 'al-Baḥrayn (rough indication)');
const gArab = gFill.append('g').attr('clip-path','url(#arabclip)');
region('tihamah', TIHAMAH, '--tiham', 'tihamah', 'Tihāmah (rough indication)', gArab);
region('rum', RUM, '--rum', 'rum', 'Bilād al-Rūm');
region('upper', UPPER, '--upper', 'upper', 'al-Jazīrah (Upper Mesopotamia)');
region('iraq', IRAQ, '--iraq', 'iraq', 'al-ʿIrāq and the Sawād');
coreEdge('misr', [MISR_CORE, DELTA], MISR_OUTER, '--misr', 'h-misr', 'misr', 'Miṣr');
coreEdge('sham', SHAM_CORE, SHAM_OUTER, '--sham', 'h-sham', 'sham', 'Bilād al-Shām');
const gAj = layerG(gFill, 'ajnad');
AJNAD.forEach(j=>{
  INFO['jund_'+j.id] = {title:j.name, ar:j.ar, src:["early","classical"], cert:"uncertain", body:j.body + `<p class="fine">Borders between the ajnād are schematic.</p>`, refs:INFO.ajnad.refs};
  gAj.append('path').attr('class','jund').attr('data-sel','jund_'+j.id).attr('d', ringD(j.ring)).style('fill',`var(${j.col})`).style('stroke',`var(${j.col})`)
    .on('click', e=>{ e.stopPropagation(); select('jund_'+j.id); }).append('title').text(j.name);
});
coreEdge('hijaz', HIJAZ_CORE, HIJAZ_OUTER, '--hijaz', 'h-hijaz', 'hijaz', 'al-Ḥijāz');
coreEdge('filastin', FIL_CORE, FIL_OUTER, '--fil', 'h-fil', 'filastin', 'Jund Filasṭīn');
layerG(gFill, 'filastin').append('path').attr('class','urd').attr('data-sel','filastin').attr('d', ringD(runsRing(URDUNN))).on('click', e=>{ e.stopPropagation(); select('filastin'); }).append('title').text('Jund al-Urdunn');
const gMuq = layerG(gFill, 'muq');
const gFiqh = layerG(gTop, 'hijazfiqh');
FIQH.forEach(f=>gFiqh.append('path').attr('class','circ').attr('data-sel','hijazfiqh').attr('d', ringD(circleRing(f.c,f.km))).on('click', e=>{ e.stopPropagation(); select('hijazfiqh'); }).append('title').text(f.n+' (district, illustrative size)'));
const CX = {};   /* elements of the user's outline, swapped by the version switch */
/* Dār al-Amān's natural line (your design; tools/nat_gen.js): one ring of coasts, rivers, cliffs, crests and watersheds round the whole
   Complete outline. Its territory is also a version of the outline: each polygon's ring is its coast and natural-boundary segments joined in order. */
const NAT = unpackRings(JSON.parse(document.getElementById('nat').textContent));
const NB_ALT = false;   /* the Libya variant was removed with the old line (Version 37) */
let NAT_BUILT = false;
let CLEAN = false;   /* "Clean map": while an outline is showing, the key, the outline's captions and markers, the scale, the compass and the coordinates are hidden */
let INTL_OFF = false;   /* the internal lines come on with the natural borders unless you switch them off there */
const inNat = () => false;   /* the natural-borders version was removed in Version 60 */
const XK = () => XV;   /* the key of the drawn version */
['main'].forEach(v=>{ const by = {}; NAT[v].lines.forEach(l=>{ const a = by[l.r] || (by[l.r] = []); for(let i = a.length ? 1 : 0; i < l.p.length; i++) a.push(l.p[i]); }); NAT[v].polys = Object.values(by).map(r=>[r]); });
const NAT_B = [[-18.5,-3.5],[83.0,46.5]];   /* the whole ring, from Saint-Louis to Kailash and from the Danube to the Tana, with a margin */
/* thought experiment: one outline around every best land (my synthesis) */
{
  const d = CALIPH.polys.map(poly=>poly.map(rg=>ringD(rg)).join('')).join('');
  sdefs.append('clipPath').attr('id','caliphclip').append('path').attr('d', d);
  const g = layerG(gEdges, 'caliph');
  const open = e=>{ e.stopPropagation(); select('caliph'); };
  const cb = g.append('g').attr('clip-path','url(#caliphclip)').append('path').attr('class','caliph-band').attr('data-sel','caliph').attr('d', d).on('click', open);
  cb.append('title').text('One outline around every best land (my synthesis)');
  const cl = g.append('g').attr('clip-path','url(#landclip)').append('path').attr('class','caliph-line').attr('d', d);
  let bl = null; CLIPS.push({els:[cb, cl], key:()=>'', full:()=>d, lines:()=> bl || (bl = projLines(CALIPH.polys.flat()))});
  CX.blines = () => bl || (bl = projLines(CALIPH.polys.flat()));   /* Version 176: the lines in map units, so labels can keep off them (part C, outlineGrid) */
  /* the user's expanded outline: their specification, not from the sources; two versions share one set of elements */
  CX.clip = sdefs.append('clipPath').attr('id','caliphxclip').append('path').attr('d', '');
  const gx = layerG(gEdges, 'caliphx');
  const openx = e=>{ e.stopPropagation(); select('caliphx'); };
  CX.band = gx.append('g').attr('clip-path','url(#caliphxclip)').append('path').attr('class','caliphx-band').attr('data-sel','caliphx').attr('d', '').on('click', openx);
  CX.band.append('title').text('The core caliphate (the author’s specification, not from the sources)');
  CX.line = gx.append('g').attr('clip-path','url(#landclip)').append('path').attr('class','caliphx-line').attr('d', '');
  gEdges.node().insertBefore(gx.node(), g.node());
  /* Version 568: the lines of a version (V1 to V5), closed, in map units, unpacked when first needed; a ring that several versions share is unpacked once */
  const xl = {}, pool = []; let at = null;
  CX.linesOf = k => xl[k] || (xl[k] = (()=>{ if(!FULL || !ROWS['ring.' + k]) return []; const [s, a, e] = ROWS.ring; if(!at) at = LN.starts(s, a, e); let n = 0; return listRow('ring.' + k)[0].map(d => { n += d; return pool[n] || (pool[n] = LN.mk(LN.degrees(s, at[n], e, 1000), true)); }); })());
  /* Version 119: while zoomed out the outline is drawn from a coarser copy, as the coastline is (same steps and tolerances, under a pixel on screen). Versions 123 and 508: the copies come ready-made
     with the page; the third one of V2 to V5 is made here when first needed, or in a quiet moment before (src/start.js) */
  const LOD_EPS = 0.3, lodC = {}, has = (k, lv) => lv === 3 ? FULL : !!ROWS[k + lv] || lv === 2 && FULL;
  CX.lvNow = () => { const k = XK(), w = wantLv(); return [w, 2, 1, 0].find(lv => has(k, lv)) ?? -1; };   /* the copy to draw: the one the zoom wants, or the best that has arrived */
  CX.lod = (k, lv) => lodC[k + lv] || (lodC[k + lv] = ROWS[k + lv] ? LN.coarse(...ROWS[k + lv]) : LN.round(LN.thin(LN.round(CX.linesOf(k), 100), LOD_EPS), 100));
  /* Version 562: the copies of an outline for the line, the band and the fills (LN.seen), as path text, kept per level */
  const seenC = {}; CX.seen = (w, k, lv) => { if(lv < 0) return ''; const id = w + k + lv; if(seenC[id] !== undefined) return seenC[id]; const L = CX.lod(k, lv), px = 1/LV_K[lv];
    return seenC[id] = LN.path(w === 'band' ? LN.seen(LN.round(LN.thin(L, 0.9*px), 100), px, 4, 0) : w === 'line' ? LN.seen(L, px, 2, 3) : LN.seen(L, px, 2, 0)); };
  CX.lk2 = () => XK() + '|' + CX.lvNow();
  CX.lines = () => { if(FULL) return CX.linesOf(XK()); const lv = CX.lvNow(); return lv < 0 ? [] : CX.lod(XK(), lv); };
  const textNow = w => CX.seen(w, XK(), CX.lvNow());
  CLIPS.push({els:[CX.band], min:4, fine:()=>FINE.edge(XK()), key:()=>CX.lk2() + (FULL ? '|' : '*|') + (T.k >= 0.9 ? kStep() : ''), full:()=>textNow('band'), lines:CX.lines});
  CLIPS.push({els:[CX.line], fine:()=>FINE.edge(XK()), key:()=>CX.lk2() + (FULL ? '' : '*'), full:()=>textNow('line'), lines:CX.lines});
  CX.linesReady = () => xl[XK()] || null;   /* null until made (in a quiet moment, not while the page opens) */
  /* the outline's clip, wash and the fade outside it follow the version and its level of detail */
  CX.fills = () => { const key = CX.lk2(); if(key === CX.lk) return; CX.lk = key; const lv = CX.lvNow(), els = [CX.clip, CX.wash, CX.dim].map(s => s.node());
    if(lv === 3) els.forEach(el => putLines(el, () => CX.linesOf(XK()))); else { const d = CX.seen('fill', XK(), lv); els.forEach(el => putText(el, el === CX.dim.node() ? CX.DIM_SHEET + d : d)); } };
  /* a faint wash over the land inside your outline, under every other colour */
  const gw = layerG(gFill, 'caliphx'); gFill.node().insertBefore(gw.node(), gFill.node().firstChild);
  CX.wash = gw.append('path').attr('class','caliphx-wash').attr('d', '');
  /* Version 188 (Nawaz chose "Spotlight"): the land outside the outline is softly faded, so the outline's land stands out. One path: a sheet
     over the whole map with the outline cut out of it (even-odd), kept to the land by the existing land clip, above the other fills */
  const gd = layerG(gFill, 'caliphx'); gFill.node().appendChild(gd.node());
  CX.dim = gd.append('g').attr('clip-path','url(#landclip)').append('path').attr('class','caliphx-dim').attr('d', '');
  CX.DIM_SHEET = 'M-100000,-100000H100000V100000H-100000Z';
  /* V6 (Greater Middle East; Complete V2 before Version 66): the province history shading is not drawn since Version 41 (Nawaz: V3 in the same neutral colour as Complete and Greater);
     the history stays in the notes, and the page carries only each province's box (see build.js), so the layer is no longer built (Version 47) */
}
/* ---------- Dār al-Amān: natural borders and internal lines (your design, 2026-10-07; see tools/nat_gen.js) ----------
   (no wide halo or glow strokes under these lines: on a long line they doubled the cost of every redraw)
   Overlays you switch on over any version of the outline. Every land stretch of the ring (river, crest, watershed, escarpment,
   lake shore) is drawn the same, as one natural boundary; where the ring runs at sea, the coast is drawn. */
/* drawn the first time either overlay is switched on (see applyLayers), so opening the page does not pay for them */
function buildNat(){ if(NAT_BUILT) return; NAT_BUILT = true;
  const openN = e=>{ e.stopPropagation(); select('natb'); }, openI = e=>{ e.stopPropagation(); select('intl'); };
  const clipPathEl = (g, cls, lines) => { const d = lines.map(p=>lineD(p)).join(''); const el = g.append('path').attr('class', cls).attr('d', d);
    let pl = null; CLIPS.push({els:[el], key:()=>'', full:()=>d, lines:()=> pl || (pl = projLines(lines))}); return el; };
  const gN = world.append('g').attr('data-layer','natbAny');
  { const g = layerG(gN, 'natbMain'), by = {coast:[], solid:[]};
    NAT.main.lines.forEach(l=>by[l.k === 'coast' ? 'coast' : 'solid'].push(l.p));   /* every land stretch is the one natural-boundary line; the Balkan piece is a ring of its own, so the kind decides, not the ring */
    /* the coasts are not drawn again: the map's own coastline is the edge there, and a second line along every coast inside the ring
       (the Red Sea, the Gulf, the Aegean islands) made zooming several times slower */
    clipPathEl(g, 'nat-solid', by.solid);
    const hit = clipPathEl(g, 'route-hit nat-hit', by.solid).style('pointer-events','stroke').on('click', openN);
    hit.append('title').text('The natural ring of Dār al-Amān · the author’s design'); }
  /* internal lines: the Taurus divide, the three rivers, the Red Sea as the axis */
  const gI = world.insert('g', ()=>gN.node()).attr('data-layer','intlAny');   /* under the ring, which runs along the Victoria Nile */
  NAT.intl.rivers.forEach(r=>{ clipPathEl(gI, 'intl-river', r.p).append('title').text(`${r.n} · a core waterway`);
    clipPathEl(gI, 'route-hit', r.p).style('pointer-events','stroke').on('click', openI).append('title').text(`${r.n} · a core waterway`); });
  clipPathEl(gI, 'intl-taurus', [NAT.intl.taurus]);
  clipPathEl(gI, 'route-hit', [NAT.intl.taurus]).style('pointer-events','stroke').on('click', openI).append('title').text('Taurus Mountains: the Anatolia · Levant · Mesopotamia divide');
  clipPathEl(gI, 'intl-axis', [NAT.intl.redsea]);
  clipPathEl(gI, 'route-hit', [NAT.intl.redsea]).style('pointer-events','stroke').on('click', openI).append('title').text('The Red Sea: the central axis joining the African and Arabian halves');
}
const gHaram = layerG(gTop, 'haram');
gHaram.append('path').attr('class','haramfill').attr('data-sel','makkah').attr('d', ringD(MAKKAH_HARAM)).on('click', e=>{ e.stopPropagation(); select('makkah'); }).append('title').text('Ḥaram of Makkah (approximate outline)');
gHaram.append('path').attr('class','himaring').attr('data-sel','madinah').attr('d', ringD(circleRing(QIBLA.madinah, HIMA_KM))).on('click', e=>{ e.stopPropagation(); select('madinah'); }).append('title').text('Ḥimā of Madinah: twelve mīl around it (Muslim 1372; approximate)');
gHaram.append('path').attr('class','haramfill').attr('data-sel','madinah').attr('d', ringD(MADINAH_HARAM)).on('click', e=>{ e.stopPropagation(); select('madinah'); }).append('title').text('Ḥaram of Madinah (approximate outline)');
layerG(gTop, 'aqsa').append('path').attr('class','aqsa').attr('data-sel','aqsa').attr('d', ringD(AQSA_ENCL)).on('click', e=>{ e.stopPropagation(); select('aqsa'); }).append('title').text('Enclosure of al-Masjid al-Aqṣā (approximate)');
/* al-Aḥqāf: three reports, three rings */
const gSaba = layerG(gTop, 'saba');
AHQAF.forEach(a=>gSaba.append('path').attr('class','ring3').attr('data-sel','ahqaf').attr('d', ringD(circleRing(a.c, a.km))).on('click', e=>{ e.stopPropagation(); select('ahqaf'); }).append('title').text(`al-Aḥqāf: ${a.n} says ${a.s} (illustrative size)`));
/* ʿAmuq plain, loosely */
const gEsch = layerG(gTop, 'eschat');
gEsch.append('path').attr('class','ring3 esc').attr('data-sel','eg_amaq').attr('d', ringD(circleRing([36.32,36.38], 24))).on('click', e=>{ e.stopPropagation(); select('eg_amaq'); }).append('title').text('al-Aʿmāq (the ʿAmuq plain, loosely)');
/* al-Isrāʾ line (schematic) */
const gLinks = layerG(gTop, 'links');
gLinks.append('path').attr('class','isra').attr('d', gp({type:"LineString", coordinates:[QIBLA.makkah, QIBLA.aqsa]})).attr('data-sel','isra').style('pointer-events','none');
gLinks.append('path').attr('class','route-hit').attr('d', gp({type:"LineString", coordinates:[QIBLA.makkah, QIBLA.aqsa]})).style('pointer-events','stroke').on('click', e=>{ e.stopPropagation(); select('isra'); }).append('title').text('al-Isrāʾ (schematic)');
Object.values(ROUTES).forEach(r=>{
  const g = layerG(gRoutes, r.cls);
  g.append('path').attr('class','route '+r.cls).attr('data-sel', r.info).attr('d', lineD(r.pts));
  g.append('path').attr('class','route-hit').attr('d', lineD(r.pts)).style('pointer-events','stroke').on('click', e=>{ e.stopPropagation(); select(r.info); }).append('title').text(r.name+' (approximate)');
});
{ const g = layerG(gRoutes, 'trade');
  g.append('path').attr('class','route trade saba-r').attr('data-sel','saba').attr('d', lineD(SABA_ROUTE));
  g.append('path').attr('class','route-hit').attr('d', lineD(SABA_ROUTE)).style('pointer-events','stroke').on('click', e=>{ e.stopPropagation(); select('saba'); }).append('title').text('Road from Maʾrib toward al-Shām (approximate)'); }

/* muqaddasah views */
let muqView = "tabari";
const muqLabels = [];
function drawMuq(){
  gMuq.selectAll('*').remove(); muqLabels.length = 0;
  const add = (d, cls, title) => gMuq.append('path').attr('class','muqfill '+(cls||'')).attr('data-sel','muq').attr('d', d).on('click', e=>{ e.stopPropagation(); select('muq'); }).append('title').text(title);
  if(muqView==="tabari"){ add(ringD(runsRing(SHAM_OUTER)),'partial',"al-Ṭabarī: somewhere between the Euphrates and al-ʿArīsh"); muqLabels.push(["somewhere between the Euphrates and al-ʿArīsh (al-Ṭabarī)",37.4,31.4,0]); }
  if(muqView==="qatadah"){ add(ringD(runsRing(SHAM_CORE)),'','al-Arḍ al-Muqaddasah: al-Shām (Qatādah)'); muqLabels.push(["al-Shām (Qatādah)",36.6,32.6,0]); }
  if(muqView==="kalbi"){ add(ringD(runsRing(FIL_CORE)),'','Filasṭīn (al-Kalbī)'); add(ringD(runsRing(URDUNN)),'partial','part of al-Urdunn (al-Kalbī); which part is not specified'); add(ringD(circleRing([36.29,33.51],30)),'','Dimashq (al-Kalbī); city or district not specified'); muqLabels.push(["Filasṭīn",34.85,31.2,0],["part of al-Urdunn",35.7,32.75,1.4],["Dimashq",36.3,33.15,1.4]); }
  if(muqView==="dahhak"){ add(ringD(circleRing([35.235,31.777],7)),'','Īliyāʾ and Bayt al-Maqdis (al-Ḍaḥḥāk)'); muqLabels.push(["Īliyāʾ · Bayt al-Maqdis",35.31,31.70,6]); }
  if(muqView==="ikrimah"){ add(ringD(circleRing([35.444,31.857],7)),'','Arīḥāʾ (ʿIkrimah, al-Suddī)'); muqLabels.push(["Arīḥāʾ (Jericho)",35.52,31.80,6]); }
  if(muqView==="mujahid"){ muqLabels.push(["Mujāhid's view is not drawn: the report does not say which mountain",35.3,30.4,1.2]); }
  buildOverlay(); applyLayers();
}
