/* ================= lines: the map's shapes as numbers (Version 568) ================= */
/* Until Version 567 every long shape (coasts, borders, outlines, lakes, rivers) was written out as path text, and zoomed in that text was read back into numbers at each
   redraw, hundreds of thousands of points at a time: most of the wait after a zoom. Now a shape stays numbers from the packed data to the screen, and only the part near the view
   is written out. Nothing about what is drawn has changed. build.js uses this same file for the coarse copies, so nothing here may touch the page.
   A shape is a list of lines; a line is {a: x,y,x,y… in map units, z: closed or not, bb: its box, cb: the boxes of its stretches of 32 points} */
const LN = (() => {
  const CH = 32, mk = (a, z) => ({a, z, bb:null, cb:null});
  const box = o => { if(o.bb) return o.bb; const a = o.a, n = a.length >> 1; let X0 = 1/0, Y0 = 1/0, X1 = -1/0, Y1 = -1/0;
    const cb = n > 3*CH ? new Float64Array(4*Math.ceil((n - 1)/CH)) : null;
    if(cb) for(let c = 0; c < cb.length; c += 4){ const i0 = c/4*CH, i1 = Math.min(n - 1, i0 + CH); let x0 = 1/0, y0 = 1/0, x1 = -1/0, y1 = -1/0;   /* a stretch ends on the first point of the next one */
      for(let i = i0; i <= i1; i++){ const x = a[2*i], y = a[2*i+1]; if(x < x0) x0 = x; if(x > x1) x1 = x; if(y < y0) y0 = y; if(y > y1) y1 = y; }
      cb[c] = x0; cb[c+1] = y0; cb[c+2] = x1; cb[c+3] = y1; if(x0 < X0) X0 = x0; if(x1 > X1) X1 = x1; if(y0 < Y0) Y0 = y0; if(y1 > Y1) Y1 = y1; }
    else for(let i = 0; i < a.length; i += 2){ const x = a[i], y = a[i+1]; if(x < X0) X0 = x; if(x > X1) X1 = x; if(y < Y0) Y0 = y; if(y > Y1) Y1 = y; }
    o.cb = cb; return o.bb = [X0, Y0, X1, Y1]; };
  const span = o => { const b = box(o); return Math.max(b[2] - b[0], b[3] - b[1]); };

  /* writing path text: digit by digit into one buffer, several times faster than joining numbers as text */
  let B = new Uint8Array(1 << 16), bn = 0; const TD = new TextDecoder();
  const room = n => { if(bn + n > B.length){ const b = new Uint8Array(Math.max(B.length*2, bn + n)); b.set(B.subarray(0, bn)); B = b; } };
  const num = v => { v = Math.round(v*1000); if(v < 0){ B[bn++] = 45; v = -v; } let q = Math.floor(v/1000), r = v - q*1000;   /* to a thousandth of a map unit, as before */
    if(q < 10) B[bn++] = 48 + q; else { let p = 10; while(p*10 <= q) p *= 10; for(; p >= 1; p = Math.floor(p/10)){ const d = Math.floor(q/p); B[bn++] = 48 + d; q -= d*p; } }
    if(r){ B[bn++] = 46; for(let p = 100; r; p /= 10){ const d = Math.floor(r/p); B[bn++] = 48 + d; r -= d*p; } } };
  const pt = (c, x, y) => { B[bn++] = c; num(x); B[bn++] = 44; num(y); };   /* c: 77 M, 76 L */
  const done = () => { const t = TD.decode(B.subarray(0, bn)); bn = 0; return t; };
  const whole = (a, n, z) => { room(n*26 + 2); pt(77, a[0], a[1]); for(let i = 1; i < n; i++) pt(76, a[2*i], a[2*i+1]); if(z) B[bn++] = 90; };
  const path = L => { for(const o of L) if(o.a.length) whole(o.a, o.a.length >> 1, o.z); return done(); };

  /* an open line, cut to the box x0..x1, y0..y1 as straight segments (Liang–Barsky); a stretch wholly beyond one side is passed over at once */
  const open = (o, x0, y0, x1, y1) => { const a = o.a, n = a.length >> 1, b = box(o), cb = o.cb; if(b[2] < x0 || b[0] > x1 || b[3] < y0 || b[1] > y1) return;
    let pen = false;
    for(let c = 0, i0 = 0; i0 < n - 1; c += 4, i0 += CH){ const i1 = cb ? Math.min(n - 1, i0 + CH) : n - 1;
      if(cb && (cb[c+2] < x0 || cb[c] > x1 || cb[c+3] < y0 || cb[c+1] > y1)){ pen = false; continue; }
      room((i1 - i0)*52);
      let ax = a[2*i0], ay = a[2*i0+1], ca = (ax < x0 ? 1 : ax > x1 ? 2 : 0) | (ay < y0 ? 4 : ay > y1 ? 8 : 0);
      for(let i = i0 + 1; i <= i1; i++){ const bx = a[2*i], by = a[2*i+1], cc = (bx < x0 ? 1 : bx > x1 ? 2 : 0) | (by < y0 ? 4 : by > y1 ? 8 : 0);
        if(ca & cc) pen = false;
        else if(!(ca | cc)){ if(!pen){ pt(77, ax, ay); pen = true; } pt(76, bx, by); }
        else { const dx = bx - ax, dy = by - ay; let t0 = 0, t1 = 1, ok = true;
          for(let e = 0; e < 4; e++){ const pp = e === 0 ? -dx : e === 1 ? dx : e === 2 ? -dy : dy, q = e === 0 ? ax - x0 : e === 1 ? x1 - ax : e === 2 ? ay - y0 : y1 - ay;
            if(pp === 0){ if(q < 0){ ok = false; break; } continue; }
            const r = q/pp; if(pp < 0){ if(r > t1){ ok = false; break; } if(r > t0) t0 = r; } else { if(r < t0){ ok = false; break; } if(r < t1) t1 = r; } }
          if(!ok) pen = false; else { if(t0 > 0 || !pen) pt(77, ax + t0*dx, ay + t0*dy); pt(76, ax + t1*dx, ay + t1*dy); pen = t1 === 1; } }
        ax = bx; ay = by; ca = cc; }
      if(!cb) break; } };

  /* a closed line, cut to the box as an area (Sutherland–Hodgman). A run of points all beyond one and the same side adds nothing inside the box, so only its two ends are taken along */
  let U = new Float64Array(1 << 14), V = new Float64Array(1 << 14); const grow = (A, n) => { if(A.length >= n) return A; const C = new Float64Array(Math.max(n, 2*A.length)); C.set(A); return C; };
  const area = (o, x0, y0, x1, y1) => { const a = o.a, b = o.bb, cb = o.cb; let n = a.length >> 1; const last = n > 1 && a[0] === a[2*n-2] && a[1] === a[2*n-1] ? n - 1 : n;   /* the point that repeats the first one is left out */
    U = grow(U, 2*n + 4); let m = 0;
    if(!cb){ for(let i = 0; i < 2*last; i++) U[i] = a[i]; m = last; }
    else { let was = 0; for(let c = 0, i0 = 0; i0 < last; c += 4, i0 += CH){ const sd = c >= cb.length ? 0 : cb[c+2] < x0 ? 1 : cb[c] > x1 ? 2 : cb[c+3] < y0 ? 4 : cb[c+1] > y1 ? 8 : 0;
        if(sd){ if(sd !== was){ U[2*m] = a[2*i0]; U[2*m+1] = a[2*i0+1]; m++; } } else for(let i = i0, e = Math.min(last, i0 + CH); i < e; i++){ U[2*m] = a[2*i]; U[2*m+1] = a[2*i+1]; m++; }
        was = sd; }
      if(was){ U[2*m] = a[2*last-2]; U[2*m+1] = a[2*last-1]; m++; } }
    for(let e = 0; e < 4; e++){ const ax = e >> 1, val = e === 0 ? x0 : e === 1 ? x1 : e === 2 ? y0 : y1, sg = e & 1 ? -1 : 1;
      if(e === 0 ? b[0] >= x0 : e === 1 ? b[2] <= x1 : e === 2 ? b[1] >= y0 : b[3] <= y1) continue;   /* wholly on the inner side of this edge */
      if(!m) return; V = grow(V, 4*m + 4); let k = 0, px = U[2*m-2], py = U[2*m-1], pi = sg*((ax ? py : px) - val) >= 0;
      for(let i = 0; i < m; i++){ const cx = U[2*i], cy = U[2*i+1], ci = sg*((ax ? cy : cx) - val) >= 0;
        if(ci !== pi){ const t = ((ax ? py : px) - val)/((ax ? py - cy : px - cx) || 1e-12); V[k++] = px + t*(cx - px); V[k++] = py + t*(cy - py); }
        if(ci){ V[k++] = cx; V[k++] = cy; } px = cx; py = cy; pi = ci; }
      const t = U; U = V; V = t; m = k >> 1; }
    if(m >= 3) whole(U, m, true); };
  /* the part of a shape near the view, as path text; min: closed lines smaller than this are left out */
  const cut = (L, x0, y0, x1, y1, min) => { for(const o of L){ const b = box(o); if(b[2] < x0 || b[0] > x1 || b[3] < y0 || b[1] > y1 || min && Math.max(b[2] - b[0], b[3] - b[1]) < min) continue;
      if(b[0] >= x0 && b[2] <= x1 && b[1] >= y0 && b[3] <= y1) whole(o.a, o.a.length >> 1, o.z); else if(o.z) area(o, x0, y0, x1, y1); else open(o, x0, y0, x1, y1); }
    return done(); };
  /* the same for shapes drawn as strokes only: every line is cut as a line, closed or not */
  const cutLines = (L, x0, y0, x1, y1, min) => { for(const o of L){ if(min){ const a = o.a, n = a.length; if(a[0] === a[n-2] && a[1] === a[n-1] && span(o) < min) continue; } open(o, x0, y0, x1, y1); } return done(); };

  /* path text back to numbers, for the small shapes that are still written as text (regions, lava fields, rings); M, L and Z only, anything else is left alone */
  const read = d => { if(!d || /[^MLZ0-9.,\-\se]/.test(d)) return null; const L = [];
    for(const t of d.match(/M[^M]*/g) || []){ const z = /Z\s*$/.test(t), v = t.replace(/[MLZ]/g, ' ').trim().split(/[ ,]+/); L.push(mk(Float64Array.from(v, Number), z)); } return L; };

  /* Level of detail. A phone cannot show half a million points when zoomed out, and the browser walks every one of them each time the map is redrawn. So coarser copies are
     drawn at small scales, each true to about a third of a pixel at the largest scale it is used at: Douglas–Peucker on every line; a line smaller than the tolerance disappears */
  const thin = (L, eps) => { const out = [], e2 = eps*eps;
    for(const o of L){ const a = o.a, n = a.length >> 1; if(n < 3 || span(o) < eps) continue;
      const keep = new Uint8Array(n), st = [0, n - 1]; keep[0] = keep[n-1] = 1; let c = 2;
      while(st.length){ const j = st.pop(), i = st.pop(); if(j - i < 2) continue;
        const ax = a[2*i], ay = a[2*i+1], dx = a[2*j] - ax, dy = a[2*j+1] - ay, L2 = dx*dx + dy*dy; let md = -1, mi = -1;
        for(let k = i + 1; k < j; k++){ const px = a[2*k] - ax, py = a[2*k+1] - ay; let d2;
          if(L2 === 0) d2 = px*px + py*py; else { let t = (px*dx + py*dy)/L2; t = t < 0 ? 0 : t > 1 ? 1 : t; const qx = px - t*dx, qy = py - t*dy; d2 = qx*qx + qy*qy; }
          if(d2 > md){ md = d2; mi = k; } }
        if(md > e2){ keep[mi] = 1; c++; st.push(i, mi, mi, j); } }
      if(c < (o.z ? 3 : 2)) continue; const r = new Float64Array(2*c); let m = 0; for(let i = 0; i < n; i++) if(keep[i]){ r[m++] = a[2*i]; r[m++] = a[2*i+1]; }
      out.push(mk(r, o.z)); }
    return out; };
  const round = (L, s) => L.map(o => mk(o.a.map(v => Math.round(v*s)/s), o.z));
  /* Version 562: with every islet on the map, thousands of them are smaller than a dot when zoomed out. What cannot be seen on them is not painted: the gold band under 4 pixels (the line covers it),
     fills under 2 pixels (the same), and of specks closer together than 2 pixels one line stands for all. px: one pixel in map units */
  const seen = (L, px, min, one) => { const had = new Set(); return L.filter(o => { if(!o.z) return true; const b = box(o), m = span(o)/px; if(m >= min) return true; if(!one) return false;
    const c = Math.round((b[0] + b[2])/2/(one*px)) + ',' + Math.round((b[1] + b[3])/2/(one*px)); if(had.has(c)) return false; had.add(c); return true; }); };

  /* Packed rows: lines parted by a space, each a run of whole numbers (5 bits a character from '?', as in the polyline format), x and y in turn, every point from the one before. */
  /* a coarse copy: 'Z' (closed) or 'O' first, then steps of a hundredth of a map unit */
  let Q = new Float64Array(1 << 12);
  const coarse = (s, i, e) => { const L = []; let v = 0, sh = 0, c = 0;
    while(i < e){ const z = s.charCodeAt(i++) === 90; let x = 0, y = 0, m = 0;
      while(i < e && (c = s.charCodeAt(i)) !== 32){ i++; c -= 63; v = c & 31; sh = 5; while(c >= 32){ c = s.charCodeAt(i++) - 63; v |= (c & 31) << sh; sh += 5; } x += v & 1 ? ~(v >> 1) : v >> 1;
        c = s.charCodeAt(i++) - 63; v = c & 31; sh = 5; while(c >= 32){ c = s.charCodeAt(i++) - 63; v |= (c & 31) << sh; sh += 5; } y += v & 1 ? ~(v >> 1) : v >> 1;
        if(m + 2 > Q.length){ const q = new Float64Array(2*Q.length); q.set(Q); Q = q; } Q[m++] = x/100; Q[m++] = y/100; }
      i++; L.push(mk(Q.slice(0, m), z)); }
    return L; };
  /* lines of longitude and latitude in steps of 1/q degree, straight into map units: X0 + lon*K, Y0 - Mercator(lat)*K; one line from i on */
  let PX = 0, PY = 0, PK = 1; const place = (x0, y0, k) => { PX = x0; PY = y0; PK = k; }, R2D = 180/Math.PI, yOf = lat => PY - Math.log(Math.tan(Math.PI/4 + lat*Math.PI/360))*R2D*PK;
  const degrees = (s, i, e, q) => { let x = 0, y = 0, m = 0, v = 0, sh = 0, c = 0;
    while(i < e && (c = s.charCodeAt(i)) !== 32){ i++; c -= 63; v = c & 31; sh = 5; while(c >= 32){ c = s.charCodeAt(i++) - 63; v |= (c & 31) << sh; sh += 5; } x += v & 1 ? ~(v >> 1) : v >> 1;
      c = s.charCodeAt(i++) - 63; v = c & 31; sh = 5; while(c >= 32){ c = s.charCodeAt(i++) - 63; v |= (c & 31) << sh; sh += 5; } y += v & 1 ? ~(v >> 1) : v >> 1;
      if(m + 2 > Q.length){ const p = new Float64Array(2*Q.length); p.set(Q); Q = p; } Q[m++] = PX + x/q*PK; Q[m++] = yOf(y/q); }
    return Q.slice(0, m); };
  /* where each line of a row starts */
  const starts = (s, i, e) => { const r = []; while(i < e){ r.push(i); const n = s.indexOf(' ', i); i = n < 0 || n > e ? e : n + 1; } return r; };
  /* whole numbers, a list for each line */
  const lists = (s, i, e) => { const L = []; while(i < e){ const r = []; let c; while(i < e && (c = s.charCodeAt(i)) !== 32){ let v = 0, sh = 0; do { c = s.charCodeAt(i++) - 63; v |= (c & 31) << sh; sh += 5; } while(c >= 32); r.push(v & 1 ? ~(v >> 1) : v >> 1); } i++; L.push(r); } return L; };
  /* stretches of a base map joined end to end: n is an arc forwards, ~n backwards; each arc starts where the one before ended, and that point is taken once */
  const join = (list, arc) => { if(list.length === 1 && list[0] >= 0) return arc(list[0]); let n = 2; const P = list.map(i => { const a = arc(i < 0 ? ~i : i); n += a.length - 2; return a; }), r = new Float64Array(n); let m = 0;
    P.forEach((a, j) => { if(m) m -= 2; if(list[j] >= 0){ r.set(a, m); m += a.length; } else for(let i = a.length - 2; i >= 0; i -= 2){ r[m++] = a[i]; r[m++] = a[i+1]; } }); return r; };
  return {mk, box, span, path, cut, cutLines, read, thin, round, seen, coarse, degrees, starts, lists, join, place, yOf, CH};
})();
