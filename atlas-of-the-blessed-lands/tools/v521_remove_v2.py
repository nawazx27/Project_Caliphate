"""Version 521 (Nawaz: "Remove v2"). V2 (arb, the whole-Nile version) hidden from the page (HIDDEN_OUTLINES, data kept in src/caliph.json), as Version 517
did for me2. Renumbered: V1 shj, V2 me9, V3 grm (the Grand Caliphate), V4 tib, V5 sup (the Super Caliphate). Page text only; no outline changed. Run once."""
import re, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MAP = {'3': '2', '4': '3', '5': '4', '6': '5'}
ren = lambda s: re.sub(r'\bV([3-6])\b', lambda m: 'V' + MAP[m.group(1)], s)
renl = lambda s: re.sub(r'\bv([3-6]) version \1\b', lambda m: 'v%s version %s' % (MAP[m.group(1)], MAP[m.group(1)]), s)
def rd(f): return open(os.path.join(P, f), encoding='utf-8').read()
def wr(f, s): open(os.path.join(P, f), 'w', encoding='utf-8').write(s)
def sub1(s, a, b):
    assert s.count(a) == 1, (a[:80], s.count(a)); return s.replace(a, b)
# build.js
s = rd('build.js')
s = sub1(s, "'rom', 'v2', 'me2'];", "'rom', 'v2', 'me2', 'arb'];   /* Version 521: V2 (arb, the whole-Nile version) removed at the author's request; data kept; V3-V6 renumbered V2-V5 */")
s = sub1(s, "['shj', 'arb', 'me9', 'grm', 'tib', 'sup'].filter", "['shj', 'me9', 'grm', 'tib', 'sup'].filter")
wr('build.js', s)
# start.js
s = rd('src/start.js'); s = sub1(s, "['tib','me9','sup','shj','arb','grm']", "['tib','me9','sup','shj','grm']"); wr('src/start.js', s)
# body.html: buttons (two toggles) and the versions paragraph
s = rd('src/body.html')
n0 = len(re.findall(r'<button type="button" data-xv="arb"[^>]*>.*?</button>', s)); assert n0 == 2, n0
s = re.sub(r'<button type="button" data-xv="arb"[^>]*>.*?</button>', '', s)
def fix_toggle(m): return ren(m.group(0))
s, k = re.subn(r'<button type="button" data-xv="me9".*?</div>', fix_toggle, s, flags=re.S); assert k == 2, k
i = s.index('<p><b>The versions</b>'); j = s.index('</p>', i); para = s[i:j]
a = para.index('<b>V2</b> is V1 with its African piece'); b = para.index('<b>V3</b> runs from the Atlantic')
para = para[:a] + para[b:]
para = para.replace('from V1 (smallest) to V6 (largest)', 'from V1 (smallest) to V5 (largest)')
head, rest = para.split('(about 12.2 million km²). ', 1)
rest = ren(rest)
rest = rest.replace('(among them the 16-state Middle East map, the heartland version,', '(among them the 16-state Middle East map, the heartland version, the whole-Nile version,')
para = head + '(about 12.2 million km²). ' + rest
s = s[:i] + para + s[j:]
wr('src/body.html', s)
# eng_e.js
s = rd('src/eng_e.js')
s = sub1(s, "'outline-v2':'arb', 'outline-v3':'me9', 'outline-v4':'grm', 'outline-v5':'tib', 'outline-v6':'sup'", "'outline-v2':'me9', 'outline-v3':'grm', 'outline-v4':'tib', 'outline-v5':'sup', 'outline-v6':'sup'")
L = s.split('\n')
for n, line in enumerate(L):
    if line.startswith('CX_LEAD.arb = `'):
        L[n] = "CX_LEAD.arb = `<p>${CX_SPEC} This outline is no longer on the list.</p>`;   /* Version 521: V2 (arb) removed at the author's request; data kept */"
    elif line.startswith(('CX_LEAD.me9 = `', 'CX_LEAD.grm = `', 'CX_LEAD.tib = `', 'CX_LEAD.sup = `')):
        L[n] = ren(line)
    elif line.lstrip().startswith(("addIx('V3'", "addIx('V4'", "addIx('V5'", "addIx('V6'")):
        L[n] = renl(ren(line))
    elif line.startswith(('const XNAME = {', 'const XNUM = {')):
        a, b = line.index('{'), line.index('}')
        d = ren(line[a:b]).replace("arb:'V2'", "arb:'V2'")
        L[n] = line[:a] + d + line[b:]
s = '\n'.join(L)
wr('src/eng_e.js', s)
print('done')
