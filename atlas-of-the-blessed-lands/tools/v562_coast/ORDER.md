# Version 562: how the coast was made (order of the steps)
Work in an empty folder; copy the Version 561 files there as geo2_v561.json, landlo_v561.json and cal561.json (git show 'HEAD of Version 561':geo2.json and so on). base.py holds the project's path (RT).
1. get.py, get3.py (land), get4.py (water), get2.py (countries, Caspian): OpenStreetMap through Overture Maps, release 2026-12-16.0, from its open S3 store.
2. uni2.py (joined per 10-degree box), land.py (lagoons and river mouths the map showed as water stay water), canalfill.py (Suez and Corinth canals are not sea).
3. lw1.py (coast lines), part.py (which outline holds which country, whole or cut), lw2.py (borders and the outlines' inner lines joined to the real coast), lw3.py (all lines cut at each other, 5e-5 degree grid).
4. lab.py (every face gets its country and its outlines), close.py (specks on cell edges), bal.py (must print 0 everywhere: every line closes).
5. rebuild.sh: base6.py (light map and outlines), cells_js.py (coast/*.js and coast_index.json -> src/), basemap.js (geo2.json, landlo.json; it must start from the OLD geo2.json), src/caliph.json.
6. Checks: chk.py (countries' areas), odiff.py and side.py (no land may change sides in an outline), leak.py, dang.py.
7. In the project: copy coast/*.js, tools/v386_areas_ellipsoid.py, tools/v553_nature_data/eco.py (new mask), the three v553_nature steps, node build.js.
seap.py (old patches of V1 over closed gulfs) is no longer used.

## Changing an outline afterwards (as Version 563 did for V1)
Work in a COPY of the folder. Write the new outline into cal563.json (cal561.json with that outline replaced; cal561.json's own V1 is the live one since Version 567; the unused Version 566 border is in tools/v565_v1_nile_watershed/shj566.json), point lab.py, part.py and base6.py at it, run part.py, take from part.pkl only the countries the new line touches, then lw2.py, lw3.py, lab.py, close.py, bal.py (all 0), base6.py, cells_js.py, basemap.js from the OLD geo2, the outlines into src/caliph.json, coast/*.js and coast_index.json. About four minutes in all.
