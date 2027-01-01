/* sheet.json -> geo2.json and landlo.json (run with the project folder as first argument) */
const fs=require('fs'),path=require('path'),R=process.argv[2],IN=process.argv[3],m=n=>require(path.join(R,'node_modules',n)),ts=m('topojson-server'),tc=m('topojson-client'),tsimp=m('topojson-simplify');
const old=JSON.parse(fs.readFileSync(path.join(R,'geo2.json'))),sheet=JSON.parse(fs.readFileSync(path.join(IN,'sheet.json')));
const rev=p=>p.map(r=>r.slice().reverse());   /* d3 wants clockwise outer rings */
const order=new Map(old.objects.countries.geometries.map((g,i)=>[g.id+'|'+g.properties.n,i])); const T0={scale:[1e-4,1e-4],translate:[0,0]};
sheet.sort((a,b)=>order.get(a.id+'|'+a.n)-order.get(b.id+'|'+b.n));
const fc={type:'FeatureCollection',features:sheet.map(c=>({type:'Feature',id:c.id,properties:{n:c.n},geometry:{type:'MultiPolygon',coordinates:c.polys.map(rev)}}))};
let t=ts.topology({countries:fc}); const abs=(g)=>{const s=g.transform;return g.arcs.map(a=>{let x=0,y=0;return a.map(d=>{x+=d[0];y+=d[1];return [x*s.scale[0]+s.translate[0],y*s.scale[1]+s.translate[1]];});});};
const oa=abs(old),map=new Map(),walk=a=>Array.isArray(a)?a.map(walk):(()=>{const j=a<0?~a:a;if(!map.has(j)){map.set(j,t.arcs.length);t.arcs.push(oa[j]);}const k=map.get(j);return a<0?~k:k;})();
for(const k of Object.keys(old.objects)) if(k!=='countries'){const o=JSON.parse(JSON.stringify(old.objects[k]));(o.geometries||[o]).forEach(g=>{if(g.arcs)g.arcs=walk(g.arcs);});t.objects[k]=o;}
const q=t.arcs.map(a=>{let px=0,py=0;const o=[];a.forEach((c,i)=>{const x=Math.round(c[0]*1e4),y=Math.round(c[1]*1e4);if(i&&x===px&&y===py&&!(i===a.length-1&&o.length===1))return;o.push([x-px,y-py]);px=x;py=y;});return o;});
const out={type:'Topology',bbox:old.bbox,transform:T0,objects:t.objects,arcs:q,v545:old.v545}; fs.writeFileSync(path.join(R,'geo2.json'),JSON.stringify(out)); const n=x=>x.arcs.reduce((s,a)=>s+a.length,0); console.log('geo2',JSON.stringify(out).length,'points',n(out),'before',n(old),'shared arcs',q.length);
const tIn=+process.argv[4]||2e-5; let lt=tsimp.presimplify(ts.topology({countries:fc}),tsimp.planarTriangleArea);
lt.arcs=lt.arcs.map(a=>a.filter((p,i)=>i===0||i===a.length-1||p[2]>=tIn)); lt=tsimp.filter(lt,tsimp.filterWeight(lt,+process.argv[5]||4e-3,tsimp.planarRingArea)); lt.arcs=lt.arcs.map(a=>a.map(p=>[p[0],p[1]]));
const lo=tc.quantize(lt,{scale:[1e-3,1e-3],translate:[0,0]}); lo.v545=true; fs.writeFileSync(path.join(R,'landlo.json'),JSON.stringify(lo)); console.log('landlo',JSON.stringify(lo).length,'points',n(lo),'before',n(JSON.parse(require('child_process').execSync('git -C '+R+' show HEAD:./landlo.json',{maxBuffer:1e8}))));
console.log(new Set(out.objects.countries.geometries.map(g=>g.properties.n)).size, old.objects.countries.geometries.filter(g=>!sheet.some(s=>s.id===g.id&&s.n===g.properties.n)).map(g=>g.properties.n));
