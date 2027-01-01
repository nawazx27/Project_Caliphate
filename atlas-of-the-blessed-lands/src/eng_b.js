/* ================= v4 engine, part B: projection, scaffold, regions ================= */
const proj = d3.geoMercator().fitSize([1000,1000], {type:"MultiPoint", coordinates:[[27,9],[61,41]]});
/* Version 545: the sheet's edge lies in the empty Pacific at 169.3 W (190.7 E), not at 180, which runs through Fiji. Land beyond 180 is stored with longitudes up
   to 190.7 (tools/v545_pacific_seam.js), so points are placed with the plain Mercator formula: d3's own turns 181 back into -179 */
const PX0 = proj([0, 0]), PXK = proj([1, 0])[0] - PX0[0], R2D = 180/Math.PI;
const P = ll => { const q = proj([0, ll[1]]); return [PX0[0] + ll[0]*PXK, q[1]]; };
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

/* The base map (coasts, borders, rivers, lakes, deserts) is projected once, arc by arc, and then drawn as flat lines.
   Drawing it straight from longitude and latitude projected every shared border twice and ran the globe-curve and
   clipping steps on every point; the lines that come out are the same. */
const projTopo = geo => { const t = geo.transform, sx = t ? t.scale[0] : 1, sy = t ? t.scale[1] : 1, tx = t ? t.translate[0] : 0, ty = t ? t.translate[1] : 0;
  return {type:'Topology', objects:geo.objects, arcs:geo.arcs.map(arc=>{ let x = 0, y = 0;
    return arc.map(p=>{ if(t){ x += p[0]; y += p[1]; } else { x = p[0]; y = p[1]; } return P([x*sx + tx, y*sy + ty]); }); })}; };
const geoP = projTopo(geo), geoLoP = projTopo(geoLo);
const gpP = d3.geoPath();   /* for shapes already projected */
/* Version 534: Natural Earth draws the leased ground of the Baikonur launch site as if it were a country (a ring in the middle of Kazakhstan); it is Kazakhstan's land, so no border is drawn round it */
[geoP, geoLoP].forEach(t=>t.objects.countries.geometries.forEach(g=>{ if(g.properties.n === 'Baikonur') g.properties.n = 'Kazakhstan'; }));
const realBorder = (a, b) => a !== b && a.properties.n !== b.properties.n;
const countries = topojson.feature(geoP, geoP.objects.countries);
/* Version 528: the full land outline (the merged countries and its path) is made the first time it is needed (zoomed in, or the detail maps), not at opening */
const GEO_SIG = geo.arcs.length + ':' + geo.arcs.reduce((t, a) => t + a.length, 0);   /* lets the page check build.js made the coarse copies from this same base map */
let LAND_D_ = null; const landD = () => LAND_D_ || (LAND_D_ = gpP(topojson.merge(geoP, geoP.objects.countries.geometries)));
const arabLand = topojson.merge(geoP, geoP.objects.countries.geometries.filter(g=>ARAB_IDS.includes(String(g.id))));
const borders = topojson.mesh(geoP, geoP.objects.countries, realBorder);
const deserts = topojson.feature(geoP, geoP.objects.deserts);
const disputed = topojson.feature(geoP, geoP.objects.disputed);
let landPSet = false;   /* Version 528: the detail maps' full land outline (landP) is written the first time they are drawn (src/eng_d.js), not at opening */
const landLo = topojson.merge(geoLoP, geoLoP.objects.countries.geometries);
const bordersLo = topojson.mesh(geoLoP, geoLoP.objects.countries, realBorder);

/* ---------------- main map scaffold ---------------- */
const svg = d3.select('#map');
const wrapEl = document.getElementById('mapwrap');
const sdefs = svg.append('defs');
/* the main map has its own copy of the land outline (landMP), so it can be swapped for coarser copies while zoomed out;
   the detail maps keep using the full one (landP) */
/* Version 100: islands the base map does not draw (Kastellorizo, Ro, Strongyli, Psomi; tools/kastellorizo.py) are part of the land.
   Version 101: they are added to the land outline itself, every level of detail, not as a second shape in the land clip: a clip made
   of two shapes put the browser on a slow path that took over 20 seconds to redraw some views */
const EXTRA_LAND_D = CALIPH.extraLand ? CALIPH.extraLand.polys.map(poly=>poly.map(rg=>ringD(rg)).join('')).join('') : '';
const landMP = sdefs.append('path').attr('id','landMP').attr('d', '');   /* Version 528: filled by the first redraw at the level of detail for its zoom (landLv starts at -1), so opening does not hand the browser the full outline first */
sdefs.append('clipPath').attr('id','landclip').append('use').attr('href','#landMP');
const landLoP = sdefs.append('path').attr('id','landLoP');   /* its shape is set for the zoom in render (wlLOD) */
sdefs.append('clipPath').attr('id','arabclip').append('path').attr('d', gpP(arabLand));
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
{ const setW = ()=>reliefWorld.attr('href', RELIEF2); if(window.requestIdleCallback) requestIdleCallback(setW, {timeout:2500}); else setTimeout(setW, 1200); }
const RELIEF_W = r1[0]-r0[0], RELIEF_PX = 2680;   /* the relief picture is 2680 pixels wide and covers the old sheet */
const reliefImg = gRelief.append('image').attr('class','relief').attr('href', RELIEF).attr('x', r0[0]).attr('y', r0[1]).attr('width', r1[0]-r0[0]).attr('height', r1[1]-r0[1]).attr('preserveAspectRatio','none');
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
world.append('g').attr('data-layer','desert').selectAll('path').data(deserts.features).join('path').attr('class','desert').attr('d', gpP);
const gCountries = world.append('g').attr('data-layer','modern');
/* Version 528: the countries are never painted, only clicked (.country in style.css), so their click areas come from the simple copy
   (landlo.json); the full-detail shapes would make every redraw walk the whole world's borders for nothing */
const COUNTRY_LO = new Map(topojson.feature(geoLoP, geoLoP.objects.countries).features.map(f=>[f.id + '|' + f.properties.n, f]));
gCountries.selectAll('path').data(countries.features).join('path').attr('class','country').attr('d', d=>{ const lo = COUNTRY_LO.get(d.id + '|' + d.properties.n); return (lo && lo.geometry && gpP(lo)) || gpP(d); })
  .on('click', (e,d)=>{ e.stopPropagation(); showInfo('modern', d.properties.n); markSel(null); openSheet('infocard'); })
  .append('title').text(d=>d.properties.n);
/* Version 534: the rivers. Natural Earth's rivers, whole (src/water.json, tools/v534_rivers_lakes.py), in groups by rank: the great rivers and the next
   rank at every zoom, the smaller ones as you come closer (RIV_K). Rivers with their own end-to-end tracing from OpenStreetMap (the four rivers of
   the hadith, Version 430; the Aras, the Amu and Syr Darya, Versions 512-525; the Tigris, the Orontes, the Zabs, the Karun and others, Version 534) are drawn
   from it. Each is drawn from its simpler copy ("lo") until the zoom where every path is cut to the view (k 1.5), then from the full one */
/* the points stay packed until a copy is first drawn, so opening the page does not unpack the full rivers and lakes it is not yet showing */
const FOUR_R = JSON.parse(document.getElementById('fourrivers').textContent);
const TRACED_R = JSON.parse(document.getElementById('tracedrivers').textContent);
const WATER = JSON.parse(document.getElementById('water').textContent);
/* the same drawing as lineD and ringD, straight from the Mercator formula (these are the longest lines on the page) */
const fastD = pts => { let d = ''; for(const p of unpackRings(pts)) d += (d ? 'L' : 'M') + Math.round((PX0[0] + p[0]*PXK)*100)/100 + ',' + Math.round((PX0[1] - Math.log(Math.tan(Math.PI/4 + p[1]*Math.PI/360))*R2D*PXK)*100)/100; return d; };
const linesD = parts => parts.map(fastD).join(''), ringsD = rings => rings.map(r=>fastD(r) + 'Z').join('');
const RIV_K = [0, 0.75, 1.5];   /* the zoom each rank is drawn from */
const WPATH = [];   /* {el, lo, full, minK}: every water path, its two copies made when first needed (waterLOD in src/eng_c.js) */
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
  const E = []; let y0 = 1e9, y1 = -1e9; for(const a of CX.linesOf(k)){ const n = a.length; for(let i = 0; i < n; i += 2){ const j = (i + 2) % n; if(a[i+1] !== a[j+1]) E.push(a[i], a[i+1], a[j], a[j+1]); if(a[i+1] < y0) y0 = a[i+1]; if(a[i+1] > y1) y1 = a[i+1]; } }
  const N = 3000, h = (y1 - y0)/N || 1, rows = Array.from({length:N}, ()=>[]), row = y => Math.max(0, Math.min(N - 1, Math.floor((y - y0)/h)));
  for(let e = 0; e < E.length; e += 4){ const p = row(Math.min(E[e+1], E[e+3])), q = row(Math.max(E[e+1], E[e+3])); for(let r = p; r <= q; r++) rows[r].push(e); }
  return NAT_ROOM[k] = (x, y) => { if(y < y0 || y > y1) return 1e9; let odd = false, gap = 1e9;
    for(const e of rows[row(y)]){ const ay = E[e+1], by = E[e+3]; if((ay > y) === (by > y)) continue; const d = (E[e+2] - E[e])*(y - ay)/(by - ay) + E[e] - x; if(d > 0) odd = !odd; if(Math.abs(d) < gap) gap = Math.abs(d); }
    return odd ? -gap : gap; }; };
/* the stretches of these lines (flat x,y arrays) outside a version's outline; a long straight border is tried every quarter of a degree, a crossing is found by halving */
const natCut = (lines, k) => { const room = natRoom(k), out = (x, y) => room(x, y) >= 0, step = (P([1,0])[0] - P([0,0])[0])/4, res = [];
  for(const a of lines){ let cur = null, px = a[0], py = a[1], po = out(px, py); if(po) cur = [px, py];
    for(let i = 2; i < a.length; i += 2){ const ex = a[i], ey = a[i+1], sx = px, sy = py, m = Math.max(1, Math.ceil(Math.hypot(ex - sx, ey - sy)/step));
      for(let t = 1; t <= m; t++){ const x = t === m ? ex : sx + (ex - sx)*t/m, y = t === m ? ey : sy + (ey - sy)*t/m, o = out(x, y);
        if(o !== po){ let ix = o ? px : x, iy = o ? py : y, ox = o ? x : px, oy = o ? y : py; for(let q = 0; q < 14; q++){ const mx = (ix + ox)/2, my = (iy + oy)/2; if(out(mx, my)){ ox = mx; oy = my; } else { ix = mx; iy = my; } }
          if(o) cur = [ox, oy]; else { cur.push(ox, oy); res.push(cur); cur = null; } }
        if(o && (t === m || o !== po)) cur.push(x, y); px = x; py = y; po = o; } }
    if(cur && cur.length > 2) res.push(cur); }
  return res; };
const natSet = L => NATURE_ON ? L.filter(q => q[0] & natBit()).flatMap(q => q[1]) : [];
const gNature = world.append('g').attr('class','nature').attr('data-layer','earthOn').style('display','none'), gNatPics = gNature.append('g').attr('clip-path','url(#caliphxclip)').append('g');
waterPath(gNature, 'marsh', ()=>ringsD(natSet(NATURE.marsh)), ()=>ringsD(natSet(NATURE.marsh))); WPATH[WPATH.length-1].lake = true;   /* drawn anew for each version, like the lakes */
{ const gR = world.append('g'); WATER.rivers.slice().sort((a, b)=>b.z - a.z).forEach(b=>waterPath(gR, 'river' + (b.c ? ' ' + b.c : b.z ? ' minor' : ''), ()=>linesD(b.lo), ()=>linesD(b.parts), RIV_K[b.z]));
  const gF = world.append('g'); TRACED_R.filter(r=>!r.area).forEach(r=>waterPath(gF, 'river ' + (r.cls || 'minor'), ()=>linesD(r.lo), ()=>linesD(r.parts), r.cls ? 0 : RIV_K[1]).attr('data-river', r.k).append('title').text(r.n));
  FOUR_R.forEach(r=>waterPath(gF, 'river major four', ()=>linesD(r.lo), ()=>linesD(r.parts)).attr('data-river', r.k).append('title').text(r.n + ' · one of the four rivers of Muslim 2839')); }
const gLava = world.append('g').attr('data-layer','lava');
LAVA.forEach(l=>gLava.append('path').attr('class','lavaf').attr('data-sel','lava').attr('d', ringD(l.p)).on('click', e=>{ e.stopPropagation(); select('lava'); }).append('title').text(l.n+' (approximate)'));
const gFill = world.append('g').attr('clip-path','url(#landclip)');
/* Version 534: seas and lakes that hold water in some years or seasons only (salt lakes, chotts, hamuns from OpenStreetMap; the Aral's eastern basin, Version 533): a pale sheet with a dashed shore */
waterPath(world, 'oldsea', ()=>ringsD(WATER.seasLo), ()=>ringsD(WATER.seas));
TRACED_R.filter(r=>r.area && !r.lake).forEach(r=>waterPath(world, 'oldsea', ()=>ringsD(r.lo), ()=>ringsD(r.parts)).attr('data-river', r.k).append('title').text(r.n));
/* today's lakes and reservoirs, from OpenStreetMap where the versions reach (Version 534) with the Aral as it is today (Version 533, tools/v533_aral_current.py), from Natural Earth elsewhere */
const ARAL_R = TRACED_R.filter(r=>r.lake).flatMap(r=>r.polys.flat()), lakesNow = (L, lv)=>{ if(!NATURE_ON) return ringsD(L.concat(ARAL_R)); const o = lv ? NATURE.off : NATURE.offLo, b = natBit(); return ringsD(L.filter((r, i)=>!(o[i] & b)).concat(natSet(NATURE.lakes), b > 1 ? [] : ARAL_R)); }, lakeLo = ()=>lakesNow(WATER.lakesLo, 0), lakeFull = ()=>lakesNow(WATER.lakes, 1);
waterPath(world.append('g'), 'lake', lakeLo, lakeFull);
/* lakes ringed inside their shores like the seas (an engraved water line just within the shore) */
const lakeRings = world.append('g').attr('clip-path','url(#lakeclip)');
{ waterPath(sdefs.append('clipPath').attr('id','lakeclip'), '', lakeLo, lakeFull);
  waterPath(lakeRings, 'lakering', lakeLo, lakeFull); waterPath(lakeRings, 'lakeringm', lakeLo, lakeFull); }
const gGrat = world.append('g').attr('data-layer','graticule').style('pointer-events','none');
const gratPath = gGrat.append('path').attr('class','grat');
/* borders: a simplified line at small scales, the full line close in (swapped in render) */
const BORD = {full: gpP(borders), lo: gpP(bordersLo), cur: null, els: null};
{ const gb = world.append('g').attr('data-layer','modern'); BORD.els = [gb.append('path').attr('class','mborder-halo'), gb.append('path').attr('class','mborder')]; }
/* Close in, the browser pays for a long dashed line along its whole length, even the part far off screen: the border
   mesh alone took seconds per frame at the scale of the ḥarams. So above zoom 4 the borders and the outlines are
   redrawn as just the stretch near the view (see render). Lines are projected once and clipped as straight segments. */
const projLines = lines => lines.map(r=>{ const a = new Float64Array(r.length*2); r.forEach((c,i)=>{ const p = P(c); a[2*i]=p[0]; a[2*i+1]=p[1]; }); return a; });
function clipD(lines, x0, y0, x1, y1){
  let out = ''; const f = v => v.toFixed(3);
  const code = (x,y)=> (x<x0?1:x>x1?2:0) | (y<y0?4:y>y1?8:0);
  for(const a of lines){
    let pen = false;
    for(let i=0; i+3<a.length; i+=2){
      const ax=a[i], ay=a[i+1], bx=a[i+2], by=a[i+3], ca=code(ax,ay), cb=code(bx,by);
      if(ca & cb){ pen = false; continue; }
      if(!(ca|cb)){ if(!pen){ out += 'M'+f(ax)+','+f(ay); pen = true; } out += 'L'+f(bx)+','+f(by); continue; }
      const dx=bx-ax, dy=by-ay; let t0=0, t1=1, ok=true;
      for(const [pp,q] of [[-dx,ax-x0],[dx,x1-ax],[-dy,ay-y0],[dy,y1-ay]]){
        if(pp===0){ if(q<0){ ok=false; break; } continue; }
        const r = q/pp; if(pp<0){ if(r>t1){ ok=false; break; } if(r>t0) t0=r; } else { if(r<t0){ ok=false; break; } if(r<t1) t1=r; }
      }
      if(!ok){ pen = false; continue; }
      if(t0>0 || !pen) out += 'M'+f(ax+t0*dx)+','+f(ay+t0*dy);
      out += 'L'+f(ax+t1*dx)+','+f(ay+t1*dy);
      pen = t1 === 1;
    }
  }
  return out;
}
/* Very close in (al-Aqṣā, the ḥarams) every other path is cut to the area near the view as well: the browser otherwise
   walks every vertex of the coast, the regions and the land clip on every frame, at coordinates hundreds of thousands
   of pixels wide. Paths are read back from their own d strings (M, L and Z only); anything else is left alone. */
function parseD(d){
  if(!d || /[^MLZ0-9.,\-\se]/.test(d)) return null;
  const rings = []; let cur = null; const re = /([MLZ])([^MLZ]*)/g; let m;
  while((m = re.exec(d))){
    if(m[1] === 'Z'){ if(cur) cur.z = true; continue; }
    if(m[1] === 'M'){ cur = {p:[], z:false}; rings.push(cur); }
    if(!cur) return null;
    const nums = m[2].split(/[ ,]+/); for(const v of nums) if(v !== '') cur.p.push(+v);
  }
  return rings.map(r=>{ const a = Float64Array.from(r.p); let x0=Infinity, y0=Infinity, x1=-Infinity, y1=-Infinity;
    for(let i=0;i<a.length;i+=2){ const x=a[i], y=a[i+1]; if(x<x0) x0=x; if(x>x1) x1=x; if(y<y0) y0=y; if(y>y1) y1=y; }
    return {a, z:r.z, bb:[x0,y0,x1,y1]}; });
}
function clipRing(a, x0, y0, x1, y1){   /* Sutherland–Hodgman against the box */
  let pts = Array.from(a);
  const n0 = pts.length; if(n0 >= 4 && pts[0] === pts[n0-2] && pts[1] === pts[n0-1]) pts.length = n0 - 2;
  for(const [ax, val, sg] of [[0,x0,1],[0,x1,-1],[1,y0,1],[1,y1,-1]]){
    const n = pts.length/2; if(!n) break; const out = [];
    const inside = (x,y)=> sg*((ax ? y : x) - val) >= 0;
    for(let i=0;i<n;i++){
      const cx = pts[2*i], cy = pts[2*i+1], j = (i+n-1)%n, px = pts[2*j], py = pts[2*j+1];
      const ci = inside(cx,cy), pi = inside(px,py);
      if(ci !== pi){ const t = ((ax ? py : px) - val)/((ax ? py - cy : px - cx) || 1e-12); out.push(px + t*(cx-px), py + t*(cy-py)); }
      if(ci) out.push(cx, cy);
    }
    pts = out;
  }
  return pts;
}
function clipPathD(rings, x0, y0, x1, y1){
  const f = v => v.toFixed(3); let out = '';
  for(const r of rings){
    const b = r.bb;
    if(b[2] < x0 || b[0] > x1 || b[3] < y0 || b[1] > y1) continue;   /* wholly outside */
    if(b[0] >= x0 && b[2] <= x1 && b[1] >= y0 && b[3] <= y1){   /* wholly inside: as drawn */
      out += 'M' + f(r.a[0]) + ',' + f(r.a[1]); for(let i=2;i<r.a.length;i+=2) out += 'L' + f(r.a[i]) + ',' + f(r.a[i+1]); if(r.z) out += 'Z'; continue; }
    if(r.z){ const p = clipRing(r.a, x0, y0, x1, y1); if(p.length < 6) continue;
      out += 'M' + f(p[0]) + ',' + f(p[1]); for(let i=2;i<p.length;i+=2) out += 'L' + f(p[i]) + ',' + f(p[i+1]); out += 'Z'; }
    else out += clipD([r.a], x0, y0, x1, y1);
  }
  return out;
}
/* Level of detail. The land outline has about 52,000 points, far more than the screen can show when zoomed out, and
   the browser walks every one of them each time the map is redrawn (as the fill, the stroke and the clip for every
   region). So coarser copies are drawn at small scales; each keeps the shape to within about a third of a pixel at the
   largest scale it is used at. Douglas-Peucker on every ring; a ring smaller than the tolerance disappears. */
function simplifyD(d, eps){
  const rings = parseD(d); if(!rings) return d;
  let out = ''; const f = v => v.toFixed(2), e2 = eps*eps;
  for(const r of rings){
    const a = r.a, n = a.length/2, b = r.bb; if(n < 3 || Math.max(b[2]-b[0], b[3]-b[1]) < eps) continue;
    const keep = new Uint8Array(n); keep[0] = keep[n-1] = 1; const st = [0, n-1];
    while(st.length){
      const j = st.pop(), i = st.pop(); if(j - i < 2) continue;
      const ax = a[2*i], ay = a[2*i+1], dx = a[2*j]-ax, dy = a[2*j+1]-ay, L2 = dx*dx + dy*dy; let md = -1, mi = -1;
      for(let k = i+1; k < j; k++){ const px = a[2*k]-ax, py = a[2*k+1]-ay; let d2;
        if(L2 === 0) d2 = px*px + py*py; else { let t = (px*dx + py*dy)/L2; t = t < 0 ? 0 : t > 1 ? 1 : t; const qx = px - t*dx, qy = py - t*dy; d2 = qx*qx + qy*qy; }
        if(d2 > md){ md = d2; mi = k; } }
      if(md > e2){ keep[mi] = 1; st.push(i, mi, mi, j); }
    }
    let s = '', c = 0; for(let i = 0; i < n; i++) if(keep[i]){ s += (c ? 'L' : 'M') + f(a[2*i]) + ',' + f(a[2*i+1]); c++; }
    if(c >= (r.z ? 3 : 2)) out += s + (r.z ? 'Z' : '');
  }
  return out;
}
/* Version 562: with every islet on the map, thousands of them are smaller than a dot when zoomed out. What cannot be seen on them is not painted: the gold band under 4 pixels (the line covers it),
   fills under 2 pixels (the same), and of specks closer together than 2 pixels one line stands for all. d: a path; px: one pixel in its units */
function seenD(d, px, min, one){ const seen = new Set(); let out = '';
  for(const s of d.match(/M[^M]*/g) || []){ if(s.length > 400 || s[s.length-1] !== 'Z'){ out += s; continue; }
    let x0 = 1/0, y0 = 1/0, x1 = -1/0, y1 = -1/0; const v = s.slice(1, -1).split(/[L,]/); for(let i = 0; i < v.length; i += 2){ const x = +v[i], y = +v[i+1]; if(x < x0) x0 = x; if(x > x1) x1 = x; if(y < y0) y0 = y; if(y > y1) y1 = y; }
    const m = Math.max(x1 - x0, y1 - y0)/px; if(m >= min){ out += s; continue; } if(!one) continue;
    const c = Math.round((x0 + x1)/2/(one*px)) + ',' + Math.round((y0 + y1)/2/(one*px)); if(!seen.has(c)){ seen.add(c); out += s; } }
  return out; }
const seenL = (L, px, min) => L.filter(a => { if(a.sz === undefined){ const n = a.length; if(a[0] !== a[n-2] || a[1] !== a[n-1]) a.sz = 1/0; else { let x0 = 1/0, y0 = 1/0, x1 = -1/0, y1 = -1/0; for(let i = 0; i < n; i += 2){ if(a[i] < x0) x0 = a[i]; if(a[i] > x1) x1 = a[i]; if(a[i+1] < y0) y0 = a[i+1]; if(a[i+1] > y1) y1 = a[i+1]; } a.sz = Math.max(x1 - x0, y1 - y0); } } return a.sz >= min*px; });
const LV_K = [0.25, 0.6, 1.5], kStep = () => 2**Math.ceil(Math.log2(T.k));   /* the closest zoom a copy is used at */
/* used below k 0.6, below k 1.5, and from there on; each coarse copy is made the first time it is needed, and the
   other one a moment after the page has settled, so opening the page does not wait for both */
const LAND_EPS = [3, 0.8, 0.3], LAND_LODC = [null, null, null, null], WL_C = [];   /* Version 386: the extra islands stay drawn at full detail (they used to drop out after the first zoom) */
let PRE_CX = null, PRE_CXS = {};   /* Version 123: V2's coarse outline copies made by build.js */   /* Version 65: a coarsest copy for the whole-world view */
/* Version 98: the two coarsest copies come ready-made with the page (build.js); they are used only if they were made from this same coastline */
{ const pre = JSON.parse(document.getElementById('landlod').textContent);
  const unpackD = rings => rings.map(s => { let i = 1, x = 0, y = 0, out = '';
    const num = () => { let r = 0, sh = 0, b; do { b = s.charCodeAt(i++) - 63; r |= (b & 0x1f) << sh; sh += 5; } while(b >= 0x20); return (r & 1) ? ~(r >> 1) : r >> 1; };
    while(i < s.length){ x += num(); y += num(); out += (out ? 'L' : 'M') + (x/100).toFixed(2) + ',' + (y/100).toFixed(2); }
    return out + (s[0] === 'Z' ? 'Z' : ''); }).join('');
  const lazy = (o, i, v) => Object.defineProperty(o, i, {configurable:true, get(){ const d = unpackD(v); Object.defineProperty(o, i, {value:d, writable:true}); return d; }, set(d){ Object.defineProperty(o, i, {value:d, writable:true}); }});
  if(pre.sig === GEO_SIG){ pre.lod.forEach((v, i) => { if(i < 2 || !EXTRA_LAND_D) lazy(LAND_LODC, i, v); }); pre.wl.forEach((v, i) => lazy(WL_C, i, v)); }
  if(pre.cx) PRE_CX = {k:pre.cx.k || 'sas', n:pre.cx.n, lod:pre.cx.lod.map(unpackD)};
  PRE_CXS = {}; (pre.cxs || []).forEach(c => { PRE_CXS[c.k] = {n:c.n, packed:c.lod, unpack:unpackD}; }); }   /* Version 508: every version's coarse copies, unpacked when first drawn */
const cxLv = () => T.k < 0.25 ? 0 : T.k < 0.6 ? 1 : T.k < 1.5 ? 2 : 3;   /* the level of detail for the zoom (the coastline's steps) */
const landLOD = lv => LAND_LODC[lv] || (LAND_LODC[lv] = lv === 3 ? landD() + EXTRA_LAND_D : simplifyD(lv === 2 ? landD() + EXTRA_LAND_D : landD(), LAND_EPS[lv]));
/* Version 562: the coast the water lines follow, as coarse as their soft strokes allow at each zoom (they are seven wide strokes, the dearest thing on the map to paint) */
const wlLOD = lv => WL_C[lv] || (WL_C[lv] = lv === 3 ? gpP(landLo) : seenD(simplifyD(wlLOD(3), [8, 2.8, 1.1][lv]), 1/LV_K[lv], 5, 0));
const whenIdle = f => (window.requestIdleCallback ? requestIdleCallback(f, {timeout:4000}) : setTimeout(f, 1500));
let landLv = -1, VIEW_SET = false;   /* VIEW_SET: the opening view is in place, so the right coarse coastline can be chosen */
const CLIPS = [];   /* {els, lines(), full(), key()}: strokes swapped for their clipped stretch close in */
const flatL = m => m.coordinates.map(r=>Float64Array.from(r.flat()));   /* already projected */
const bordAll = lo => lo ? BORD.plLo || (BORD.plLo = flatL(bordersLo)) : BORD.pl || (BORD.pl = flatL(borders));
const BORD_OUT = {}, bordOut = lo => BORD_OUT[lo + NATURE_ON] || (BORD_OUT[lo + NATURE_ON] = natCut(bordAll(lo), NATURE_ON));   /* Version 557: only the stretches outside the outline */
CLIPS.push({els: BORD.els, fine:()=>FINE.borders(NATURE_ON), key: ()=> (T.k < 2.2 ? 'lo' : 'full') + (NATURE_ON || ''),
  full: ()=> { const lo = T.k < 2.2; return NATURE_ON ? bordOut(lo).map(a=>{ let d = 'M'; for(let i = 0; i < a.length; i += 2) d += (i ? 'L' : '') + a[i].toFixed(3) + ',' + a[i+1].toFixed(3); return d; }).join('') : BORD[lo ? 'lo' : 'full']; },
  lines: ()=> NATURE_ON ? bordOut(false) : bordAll(false)});
const gDisp = world.append('g').attr('data-layer','disputed');
disputed.features.forEach(f=>gDisp.append('path').attr('class','dispfill').attr('d', gpP(f)).on('click', e=>{ e.stopPropagation(); showInfo('modern', f.properties.n); markSel(null); openSheet('infocard'); }).append('title').text(f.properties.n+' · '+f.properties.note));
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
  const dOf = o => o.polys.map(poly=>poly.map(rg=>ringD(rg)).join('')).join('');
  /* each version's path is built the first time it is shown, not all of them at startup */
  /* Version 123: V2's full path is built when first needed too (the opening view uses the coarse copies made by build.js) */
  CX.d = {};
  const lazyD = (k, f) => Object.defineProperty(CX.d, k, {configurable:true, enumerable:true, get(){ const v = f(); Object.defineProperty(CX.d, k, {value:v, enumerable:true}); return v; }});
  lazyD('full', ()=>dOf(CALIPH.x)); lazyD('v2', ()=>dOf(CALIPH.v2)); lazyD('v3', ()=>dOf(CALIPH.x3)); lazyD('me', ()=>dOf(CALIPH.me)); lazyD('me2', ()=>dOf(CALIPH.me2)); lazyD('me8', ()=>dOf(CALIPH.me8)); lazyD('me9', ()=>dOf(CALIPH.me9)); lazyD('af', ()=>dOf(CALIPH.af)); lazyD('eu', ()=>dOf(CALIPH.eu)); lazyD('ca', ()=>dOf(CALIPH.ca)); lazyD('sah', ()=>dOf(CALIPH.sah)); lazyD('sas', ()=>dOf(CALIPH.sas)); lazyD('rom', ()=>dOf(CALIPH.rom)); lazyD('shj', ()=>dOf(CALIPH.shj)); lazyD('grm', ()=>dOf(CALIPH.grm)); lazyD('sup', ()=>dOf(CALIPH.sup)); lazyD('tib', ()=>dOf(CALIPH.tib)); lazyD('arb', ()=>dOf(CALIPH.arb));
  CX.clip = sdefs.append('clipPath').attr('id','caliphxclip').append('path').attr('d', '');
  const gx = layerG(gEdges, 'caliphx');
  const openx = e=>{ e.stopPropagation(); select('caliphx'); };
  CX.band = gx.append('g').attr('clip-path','url(#caliphxclip)').append('path').attr('class','caliphx-band').attr('data-sel','caliphx').attr('d', '').on('click', openx);
  CX.band.append('title').text('The core caliphate (the author’s specification, not from the sources)');
  CX.line = gx.append('g').attr('clip-path','url(#landclip)').append('path').attr('class','caliphx-line').attr('d', '');
  gEdges.node().insertBefore(gx.node(), g.node());
  const xl = {}, src = {full:CALIPH.x, v2:CALIPH.v2};
  src.v3 = CALIPH.x3; src.me = CALIPH.me; src.me2 = CALIPH.me2; src.me8 = CALIPH.me8; src.me9 = CALIPH.me9; src.af = CALIPH.af; src.eu = CALIPH.eu; src.ca = CALIPH.ca; src.sah = CALIPH.sah; src.sas = CALIPH.sas; src.rom = CALIPH.rom; src.shj = CALIPH.shj; src.grm = CALIPH.grm; src.sup = CALIPH.sup; src.tib = CALIPH.tib; src.arb = CALIPH.arb;
  /* Version 119: while zoomed out the outline is drawn from a coarser copy, as the coastline is (same steps and tolerances, under a pixel
     on screen); the outline has grown to about 46,000 points, and painting all of them at the whole-region view was most of a redraw */
  CX.lodC = {};
  if(PRE_CX && CALIPH[PRE_CX.k] && PRE_CX.n === CALIPH[PRE_CX.k].polys.flat().reduce((t, r)=>t + r.length, 0)) CX.lodC[PRE_CX.k] = PRE_CX.lod.slice();   /* drawn until the full path is needed */
  /* a coarse copy is made in a quiet moment, not while the page opens or a version is switched: until it is ready the full outline is drawn,
     and the next redraw picks the copy up */
  CX.lod = (key, lv) => { if(lv >= 3) return CX.d[key]; const c = CX.lodC[key] || (CX.lodC[key] = []);
    if(c[lv]) return c[lv];
    const pc = PRE_CXS[key]; if(lv < 2 && pc && src[key] && pc.n === src[key].polys.flat().reduce((t, r)=>t + r.length, 0)) return (c[lv] = pc.unpack(pc.packed[lv]));   /* Version 508: made by build.js */
    if(!c['q'+lv]){ c['q'+lv] = 1; whenIdle(()=>{ c[lv] = simplifyD(CX.d[key], LAND_EPS[lv]); }); }
    return (c.full = CX.d[key]); };
  /* Version 562: the copies of an outline for the line, the band and the fills (seenD), kept per level */
  const seenC = {}; CX.seen = (w, key, lv) => { const d = CX.lod(key, lv), o = seenC[w + key + lv]; if(lv >= 3 || d === CX.lodC[key].full) return d; if(o && o[0] === d) return o[1]; const px = 1/LV_K[lv], r = w === 'band' ? seenD(simplifyD(d, 0.9*px), px, 4, 0) : w === 'line' ? seenD(d, px, 2, 3) : seenD(d, px, 2, 0); seenC[w + key + lv] = [d, r]; return r; };
  CX.lk2 = () => { const k = XK(), lv = cxLv(); return k + '|' + lv + (lv >= 3 || (CX.lodC[k] && CX.lodC[k][lv]) ? '' : '*'); };   /* '*': the coarse copy is not ready yet */
  CLIPS.push({els:[CX.band], min:4, fine:()=>FINE.edge(XK()), key:()=>CX.lk2() + '|' + (T.k >= 0.9 ? kStep() : ''), full:()=>CX.seen('band', XK(), cxLv()), lines:()=> xl[XK()] || (xl[XK()] = projLines(src[XK()].polys.flat()))});
  CLIPS.push({els:[CX.line], fine:()=>FINE.edge(XK()), key:CX.lk2, full:()=>CX.seen('line', XK(), cxLv()), lines:()=> xl[XK()] || (xl[XK()] = projLines(src[XK()].polys.flat()))});
  CX.lines = () => xl[XK()] || (xl[XK()] = projLines(src[XK()].polys.flat()));
  CX.linesOf = k => xl[k] || (xl[k] = projLines(src[k].polys.flat()));
  CX.linesReady = () => xl[XK()] || null;   /* null until made (in a quiet moment, not while the page opens) */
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
