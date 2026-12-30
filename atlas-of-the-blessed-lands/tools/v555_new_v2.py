"""Version 555 (Nawaz: "Make this the new v2"), page text: the new V2 (CALIPH.cau, tools/v555_v2_caucasus.py) goes in and the old V2 to V5 move up one: V1 shj, V2 cau, V3 me9, V4 grm (the Grand
Caliphate), V5 tib, V6 sup (the Super Caliphate). No other outline changes. The layers earthV2 to earthV5 of "Nature restored" move up with the versions. Run once (tools/v521_remove_v2.py shows the way back)."""
import re, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ren = lambda s: re.sub(r'\bV([2-5])\b', lambda m: 'V%d' % (int(m.group(1)) + 1), s)
renl = lambda s: re.sub(r'\bv([2-5]) version \1\b', lambda m: 'v%d version %d' % ((int(m.group(1)) + 1,) * 2), s)
renE = lambda s: re.sub(r"\bearthV([2-5])\b", lambda m: 'earthV%d' % (int(m.group(1)) + 1), s)
def rd(f): return open(os.path.join(P, f), encoding='utf-8').read()
def wr(f, s): open(os.path.join(P, f), 'w', encoding='utf-8').write(s)
def sub1(s, a, b):
    assert s.count(a) == 1, (a[:90], s.count(a)); return s.replace(a, b)
out = {}
# ---------- build.js, start.js
s = rd('build.js'); assert "'cau'" not in s, 'already run'
s = sub1(s, "['shj', 'me9', 'grm', 'tib', 'sup'].filter", "['shj', 'cau', 'me9', 'grm', 'tib', 'sup'].filter")
s = sub1(s, 'with five outlines (V1 to V5) drawn by the author', 'with six outlines (V1 to V6) drawn by the author')
s = sub1(s, 'one set for all five versions; every lake, marsh and picture carries a number telling its versions (V1 1, V2 2, V3 4, V4 8, V5 16)', 'one set for all versions; every lake, marsh and picture carries a number telling its versions, added up (shj 1, me9 2, grm 4, tib 8, sup 16; Version 555: cau 32)')
out['build.js'] = s
s = rd('src/start.js'); out['src/start.js'] = sub1(s, "['tib','me9','sup','shj','grm']", "['cau','tib','me9','sup','shj','grm']")
# ---------- body.html: the buttons (two rows), the versions paragraph, the key of "Nature restored"
s = rd('src/body.html')
BTN = '<button type="button" data-xv="cau" aria-pressed="false" title="V2: V1 with the lands between the Black Sea and the Caspian: all of Azerbaijan, Georgia and Armenia, and the Caspian coast up to Derbent (the author’s specification)"><span class="lgt">V2</span><span class="sht">V2</span></button>'
s, k = re.subn(r'<button type="button" data-xv="me9".*?<span class="xbreak"', lambda m: BTN + ren(m.group(0)), s, flags=re.S); assert k >= 1, k
print('button rows', k)
i = s.index('<p><b>The versions</b>'); j = s.index('</p>', i); para = s[i:j]
para = sub1(para, 'from V1 (smallest) to V5 (largest)', 'from V1 (smallest) to V6 (largest)')
head, rest = para.split('(about 12.4 million km²). ', 1)
rest = ren(rest)
rest = sub1(rest, 'Every outline except V1 holds the whole of Lake Albert, the whole island of Cyprus, Azerbaijan, Georgia and Armenia.', 'Every outline holds the whole island of Cyprus, every outline from V2 up all of Azerbaijan, Georgia and Armenia, and every outline from V3 up the whole of Lake Albert.')
rest = sub1(rest, 'V6 (largest)', 'V6 (largest)') if 'V6 (largest)' in rest else rest
para = head + '(about 12.4 million km²). <b>V2</b> is V1 with the lands between the Black Sea and the Caspian: all of Azerbaijan, Georgia (with Abkhazia and South Ossetia) and Armenia, and the Caspian coast up to Derbent (Bāb al-Abwāb) (about 12.6 million km²). ' + rest
s = s[:i] + para + s[j:]
s = sub1(s, 'With any of the five versions on the map', 'With any of the six versions on the map'); s = sub1(s, '(from V2 on, the Aral Sea too)', '(from V3 on, the Aral Sea too)')
a = s.index('data-lg="earthV2" hidden'); s = s[:a] + s[a:].replace('data-lg="earthV2" hidden', 'data-lg="earthV3" hidden', 1)   # mangrove: from the old V2 on; snow and ice: from the new V2 on (the Caucasus)
out['src/body.html'] = s
# ---------- eng_b.js, eng_c.js, eng_d.js
s = rd('src/eng_b.js')
s = sub1(s, "NAT_V = ['shj','me9','grm','tib','sup'], natBit = () => 1 << NAT_V.indexOf(NATURE_ON);", "NAT_V = ['shj','cau','me9','grm','tib','sup'], NAT_BIT = {shj:1, me9:2, grm:4, tib:8, sup:16, cau:32}, natBit = () => NAT_BIT[NATURE_ON];")
s = sub1(s, 'number telling its versions (V1 1, V2 2, V3 4, V4 8, V5 16)', 'number telling its versions, added up (NAT_BIT)')
s = sub1(s, 'b > 1 ? [] : ARAL_R', 'b & 33 ? ARAL_R : []')   # V1 and the new V2 have no Aral Sea of their own: today's lakes are drawn there
s = sub1(s, "lazyD('shj', ()=>dOf(CALIPH.shj));", "lazyD('shj', ()=>dOf(CALIPH.shj)); lazyD('cau', ()=>dOf(CALIPH.cau));")
s = sub1(s, 'src.shj = CALIPH.shj;', 'src.shj = CALIPH.shj; src.cau = CALIPH.cau;')
out['src/eng_b.js'] = s
s = renE(rd('src/eng_c.js'))
s = s.replace("'earthV3','earthV4','earthV5','earthV6'", "'earthV2','earthV3','earthV4','earthV5','earthV6'"); assert s.count("'earthV2','earthV3','earthV4','earthV5','earthV6'") == 2
s = sub1(s, "[1,2,3,4].forEach(i=>{ layerOn['earthV' + (i+1)] = n >= i; });", "[1,2,3,4,5].forEach(i=>{ layerOn['earthV' + (i+1)] = n >= i; });")
s = sub1(s, 'earthV2 to earthV6 stand for' if 'earthV2 to earthV6 stand for' in s else 'earthV3 to earthV6 stand for', 'earthV2 to earthV6 (Version 555; earthV5 before) stand for')
s = sub1(s, "/* Version 552: V2's own, and the larger versions'; from k 0.8", "/* Version 552: the old V2's own (now V3), and the larger versions'; from k 0.8")
s = sub1(s, '  /* Version 553: the names of V3, V4 and V5 (each goes with the larger versions too) */', "  /* Version 555: the names of the new V2, the Caucasus (they go with the larger versions too) */\n  [['East Caucasian tur',44.75,42.3],['goitered gazelle',48.0,40.15],['leopard',46.1,39.15]].forEach(s=>addLabel('earthV2', [[s[0]]], [s[1],s[2]], {cls:'fauna', minK:0.75, pri:17}));\n  /* Version 553: the names of today's V4, V5 and V6 (each goes with the larger versions too) */")
s = sub1(s, "XV === 'shj' || XV === 'arb' ||", "XV === 'shj' || XV === 'cau' || XV === 'arb' ||")
out['src/eng_c.js'] = s
s = rd('src/eng_d.js'); out['src/eng_d.js'] = sub1(s, 'a layer of V1 to V5;', 'a layer of every version on the list;')
# ---------- eng_e.js
s = rd('src/eng_e.js')
s = sub1(s, "'outline-v2':'me9', 'outline-v3':'grm', 'outline-v4':'tib', 'outline-v5':'sup', 'outline-v6':'sup'", "'outline-v2':'cau', 'outline-v3':'me9', 'outline-v4':'grm', 'outline-v5':'tib', 'outline-v6':'sup', 'outline-caucasus':'cau', 'outline-azerbaijan':'cau', 'outline-whole-azerbaijan':'cau', 'outline-georgia':'cau', 'outline-armenia':'cau'")
s = sub1(s, 'Every version from V2 up holds whole the four rivers', 'Every version from V3 up holds whole the four rivers')
s = sub1(s, 'V1 holds the Sayḥān, the Jayḥān and the Euphrates whole, and the Nile from Khartoum', 'V1 and V2 hold the Sayḥān, the Jayḥān and the Euphrates whole, and the Nile from Khartoum')
s = sub1(s, 'and Lake Albert, unlike in the larger versions, is not in V1', 'and Lake Albert, held whole from V3 up, is not in V1')
LEAD = """/* Version 555: the new V2 (CALIPH.cau, tools/v555_v2_caucasus.py) = V1 + Azerbaijan, Georgia, Armenia and the coast to Derbent; the old V2-V5 are now V3-V6 */
CX_LEAD.cau = `<p>${CX_SPEC} <b>V2</b> is V1 with the lands between the Black Sea and the Caspian, up to the Caucasus: all of <b>Azerbaijan</b>, <b>Georgia</b> and <b>Armenia</b>, added at the author’s request. Everything else is V1’s, line for line; V1’s own note tells where each of those lines comes from.</p><p><b>What is added.</b> Azerbaijan with Baku, Ganja, Karabakh and Nakhchivan; Georgia with Tbilisi, Kutaisi and Batumi, and with Abkhazia and South Ossetia, which it does not control today; Armenia with Yerevan and Lake Sevan; and a strip of Russia’s Caspian coast, about 2,900 km², up to <b>Derbent</b> (Bāb al-Abwāb). The strip comes from a map of “Whole Azerbaijan” that the author supplied. That is a modern nationalist idea of the 1990s, not a source on the blessed lands; the rest of its area lies in Iran, Azerbaijan, Armenia and Georgia, which V2 holds whole.</p><p><b>In the classical geographers.</b> <a href="https://qaf.ai/passages/cf54574d-4888-5a2c-aa69-ac8e9b59712c" target="_blank" rel="noopener">Al-Iṣṭakhrī</a> and <a href="https://qaf.ai/passages/e6ef4c8b-0770-56d5-abf4-830e5e619c8a" target="_blank" rel="noopener">Ibn Ḥawqal</a> draw Armenia, al-Rān (Arrān) and Azerbaijan on one map as one region: the Caspian and Daylam on its east, the Alans (al-Lān) and the Caucasus (Jabal al-Qabq) on its north, the Armenians and al-Jazīra on its west, Iraq on its south. <a href="https://qaf.ai/passages/3bbaa797-f108-515d-b1ff-16adaa13f037" target="_blank" rel="noopener">Al-Muqaddasī</a> counts Tiflis (Tbilisi), Janza (Ganja), Baku and Bāb al-Abwāb among the towns of al-Rān, with Bardhaʿa as its capital, and names Dabīl, near today’s Yerevan, as the capital of Armenia. <a href="https://qaf.ai/passages/51a8d4d6-30f2-59cc-a4b1-9b4d3d15010e" target="_blank" rel="noopener">Yāqūt</a> tells how Tiflis was taken by treaty in the time of ʿUthmān, when Ḥabīb ibn Maslama marched into Armenia. The Black Sea side of today’s Georgia lay on its edge, under a king of its own: <a href="https://qaf.ai/passages/8111b41e-bd6f-541f-88a9-a9f8bff986df" target="_blank" rel="noopener">al-Iṣṭakhrī</a> names the king of the Abkhaz among the kings there. It is in because Georgia is taken whole. This is geography and conquest history; it gives the land no sacred status.</p><p>About ${(CALIPH.cau.km2/1e6).toFixed(1)} million km².</p>`;"""
L = s.split('\n'); done = set()
for n, line in enumerate(L):
    m = re.match(r'CX_LEAD\.(me9|grm|tib|sup) = `', line)
    if m: L[n] = ren(line); done.add(m.group(1))
    elif line.startswith('CX_LEAD.shj = `'): L[n] = line + '\n' + LEAD; done.add('shj')
    elif re.match(r"\s*addIx\('V[2-5]'", line): L[n] = renl(ren(line)); done.add(L[n].strip()[7:9])
    elif line.startswith(('const XNAME = {', 'const XNUM = {')):
        a, b = line.index('{'), line.index('}'); L[n] = line[:a] + ren(line[a:b]).replace("shj:'V1',", "shj:'V1', cau:'V2',") + line[b:]; done.add(line[6:11])
print(sorted(done)); assert len(done) == 11, done
s = '\n'.join(L)
s = sub1(s, "const cxData = () => XV === 'arb'", "const cxData = () => XV === 'cau' ? CALIPH.cau : XV === 'arb'")
s = sub1(s, "const SHJ_B = [[18.5,-2.5],[64.5,43.0]];", "const CAU_B = [[18.5,-2.5],[64.5,43.8]];   /* Version 555: V2 (cau), V1's view with the top of Georgia */\nconst SHJ_B = [[18.5,-2.5],[64.5,43.0]];")
s = sub1(s, "const WIDEV = v => v === 'shj' ||", "const WIDEV = v => v === 'shj' || v === 'cau' ||")
s = sub1(s, "XV === 'shj' ? SHJ_B :", "XV === 'shj' ? SHJ_B : XV === 'cau' ? CAU_B :")
s = sub1(s, "XV === 'shj' || XV === 'arb' || XV === 'af'", "XV === 'shj' || XV === 'cau' || XV === 'arb' || XV === 'af'")
s = sub1(s, "  addIx('V1', 'View',", "  addIx('V2', 'View', 'V1 with the lands between the Black Sea and the Caspian: all of Azerbaijan, Georgia and Armenia, and the Caspian coast to Derbent · the author’s specification', 'v2 version 2 caucasus south caucasus transcaucasia azerbaijan whole azerbaijan baku ganja karabakh khankendi shusha nakhchivan lankaran georgia tbilisi tiflis kutaisi batumi abkhazia sokhumi south ossetia tskhinvali adjara armenia yerevan gyumri sevan arran aran dabil bardhaa derbent bab al-abwab caspian black sea', ()=>openOutline('cau'), ['outline-caucasus']);\n  addIx('V1', 'View',")
# the notes of "Nature restored"
s = sub1(s, " ${wk('Lake_Sevan','Lake Sevan')} stands at its level before 1933. The reservoirs are gone, among them Lake Nasser, Kapchagay", " The reservoirs are gone, among them Lake Nasser, Kapchagay")
s = sub1(s, "      me9:{desert:'Why the Sahara stays'", """      cau:{desert:'What changes most', dt:'The lands that V2 adds. More than half of them were forest: the wet forests of the Black Sea side (old Colchis), the slopes of the Caucasus, and the woods of Lankaran by the Caspian. Another quarter was open woodland, and the dry plain of the Kura was steppe, today mostly farmland. The rest of V2 is as in V1.', water:`${wk('Lake_Sevan','Lake Sevan')} in Armenia stands at its old level, drawn at about 1,420 km²; from 1933 its water was drawn off for farms and power, and it sank by around 20 m. The dam lakes of the Kura are gone, among them ${wk('Mingachevir_reservoir','Mingachevir')}, filled from 1953, and Shamkir.`,
        fauna:`<li><b>Extinct (†), so it cannot truly return:</b> the ${wk('Caspian_tiger','Caspian tiger')}; the last one known in Georgia was killed near Tbilisi in 1922, and in Azerbaijan in 1932.</li><li><b>Few left:</b> the ${wk('Persian_leopard','leopard')} of the Caucasus, today mostly in the mountains of southern Armenia, Nakhchivan and the Talysh; the ${wk('Goitered_gazelle','goitered gazelle')} of the dry plains by the Caspian; and the ${wk('East_Caucasian_tur','East Caucasian tur')}, a wild goat that lives only in the eastern Caucasus.</li>`, lim:'', ppl:'hundreds of millions'},
      me9:{desert:'Why the Sahara stays'""")
s = sub1(s, "const keyOf = {shj:'earth', me9:'earth2', grm:'earth3', tib:'earth4', sup:'earth5'};", "const keyOf = {shj:'earth', cau:'earth2', me9:'earth3', grm:'earth4', tib:'earth5', sup:'earth6'};")
s = sub1(s, "['forests, floodplains, drained lakes and lost animals',", "['forests, floodplains, drained lakes and lost animals','the forests of the Caucasus and Lake Sevan back, and lost animals',")
s = sub1(s, "hippo animals wildlife','aral sea", "hippo animals wildlife','caucasus georgia azerbaijan armenia colchis kura lake sevan mingachevir tur leopard gazelle tiger','aral sea")
out['src/eng_e.js'] = s
for f, s in out.items(): wr(f, s)
print('done')
