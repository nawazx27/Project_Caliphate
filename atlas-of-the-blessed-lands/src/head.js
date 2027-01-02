(function(){
"use strict";
/* Version 568: the map shows while the rest of the page is still on its way. What the opening view needs stands before this program; the finest coasts, the other versions' shapes and the
   remaining pictures come after it (LATE in build.js), and each of those blocks calls window.__late when it is complete. late(name, f): f runs then, or at once if the block is already here.
   blockText: a block's text, taken out of the page so it is not kept twice */
const LATE = {}, lateOf = id => LATE[id] || (LATE[id] = {on:false, f:[]}), late = (id, f) => { const e = lateOf(id); if(e.on) f(); else e.f.push(f); };
window.__late = id => { const e = lateOf(id); e.on = true; e.f.splice(0).forEach(f => f()); };
const blockText = id => { const el = document.getElementById(id), t = el.textContent; el.textContent = ''; return t; };
/* rows of packed lines ("name line line line…", src/lines.js): found here, unpacked when first needed. row(name): [text, from, to] */
const ROWS = {}, readRows = id => { const s = blockText(id); let i = 0; while(i < s.length){ let e = s.indexOf('\n', i); if(e < 0) e = s.length; const p = s.indexOf(' ', i); if(p > i && p < e) ROWS[s.slice(i, p)] = [s, p + 1, e]; i = e + 1; } };
/* the outline and base-map data come packed (see build.js): each list of points is a text starting with \u0001 or \u0002; turn it back into pairs */
const unpackRings = o => {
  if(typeof o === 'string'){ const kind = o.charCodeAt(0); if(kind !== 1) return o;
    const r = []; let i = 1, x = 0, y = 0; const num = () => { let v = 0, sh = 0, c; do { c = o.charCodeAt(i++) - 63; v |= (c & 0x1f) << sh; sh += 5; } while(c >= 0x20); return v & 1 ? ~(v >> 1) : v >> 1; };
    /* 1: outline points in 0.001° steps from the point before */
    while(i < o.length){ x += num(); y += num(); r.push([x/1000, y/1000]); } return r; }
  if(Array.isArray(o)) return o.map(unpackRings);
  if(o && typeof o === 'object'){ for(const k in o) o[k] = unpackRings(o[k]); return o; }
  return o;
};
readRows('first'); late('lods', ()=>readRows('lods')); late('rings', ()=>readRows('rings')); late('geo', ()=>readRows('geo'));
const q = s => `<span class="q" lang="ar" dir="rtl">${s}</span>`;
/* Layers/Notes as sheets on phones and tablets (up to 980 px) and on any phone held sideways */
if(!document.documentElement.lang) document.documentElement.lang = 'en';
const mobileQ = window.matchMedia('(max-width:980px), (orientation:landscape) and (max-height:520px)');
const shortQ = window.matchMedia('(orientation:landscape) and (max-height:520px)');
let fullOn = false;   /* full-screen map (see eng_e) */

const SRC = {
  rev:{label:"Revelation", tip:"Qur'an or authentic Sunnah", color:"var(--ink)"},
  early:{label:"Companions & early sources", tip:"Companions, Tābiʿūn and early reports", color:"var(--sham)"},
  classical:{label:"Classical scholars & geographers", tip:"Later jurists, lexicographers, geographers and historians", color:"var(--hijaz)"},
  modern:{label:"Modern", tip:"Present-day states and identifications", color:"var(--muted)"}
};
const CERT = {
  firm:{label:"Well established", dash:null, w:2},
  approx:{label:"Approximate", dash:"8 5", w:2},
  uncertain:{label:"Disputed or uncertain", dash:".5 5.5", w:2.6}
};
