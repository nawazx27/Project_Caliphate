"""Version 534: names for the lands the map had left almost nameless (Europe, West Africa, India, Central Asia, China's west, Southeast Asia).
Modern names only; no classical name is claimed here. City places are Natural Earth's (populated places 10m); each river's name is laid along the
straightest fitting stretch of its own drawn line (src/water.json, src/traced_rivers.json). Writes src/new_names.js.
Usage: python3 tools/v534_names.py <folder with ne/>"""
import sys, os, json, math, re
import numpy as np
from shapely.geometry import LineString
from shapely.ops import linemerge, unary_union
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); NE = sys.argv[1] + '/ne/'
places = [f['properties'] for f in json.load(open(NE + 'ne_10m_populated_places_simple.geojson'))['features']]
# zoom from which each group shows: names in Natural Earth's spelling, "NE name=shown name", ":XXX" picks the country where a name is borne twice
CITY = {
 .5: "Kolkata Jakarta Singapore Manila Bangkok Berlin Beijing Yangon Hanoi Casablanca Ürümqi=Urumqi Lhasa",
 .7: "Bengaluru Chennai Hyderabad:IND Ho_Chi_Minh_City Kuala_Lumpur Warsaw Barcelona Milan Amsterdam Stockholm Shanghai Guangzhou Chongqing Chengdu Novosibirsk Abuja Abidjan Port_Moresby Surabaya Phnom_Penh Ahmedabad St.__Petersburg=St_Petersburg Ouagadougou København=Copenhagen",
 1.0: "Pune Nagpur Jaipur Patna Medan Makassar Naples Munich Brussels Prague Dublin Hamburg Sofia Mandalay Vientiane Xian=Xi’an Lanzhou Kunming Wuhan Xining Hami Hotan Qaraghandy=Karaganda Volgograd Kazan Samara Yekaterinburg Omsk Cebu Davao Conakry Yaoundé Lomé Bangui Bissau Freetown Monrovia Marseille Lyon Barcelona Valencia:ESP Thessaloniki Minsk Zagreb Tamanrasset Zinder Palembang Kuching Bandar_Seri_Begawan Chattogram=Chittagong Srinagar Ulaanbaatar Helsinki Oslo Riga Vilnius Bandjarmasin=Banjarmasin Bhopal Hyderabad:PAK",
 1.4: "Lucknow Surat Kanpur Varanasi Indore Agra Amritsar Vishakhapatnam=Visakhapatnam Madurai Coimbatore Kochi Thiruvananthapuram Vijayawada Raipur Guwahati Jodhpur Bandung Semarang Padang Pontianak Balikpapan Banda_Aceh Bandar_Lampung Ambon Jayapura Dili Honiara Zamboanga Naypyidaw Da_Nang Haiphong Hue George_Town Kota_Kinabalu Songkhla Chiang_Mai Thimphu Malé Frankfurt Geneva Zürich Turin Florence Bologna Bordeaux Toulouse Glasgow Manchester Birmingham Bilbao Zaragoza Málaga Kraków Odessa Sarajevo Skopje Tirana Chișinău Rostov=Rostov-on-Don Krasnodar Sevastopol Donetsk Kharkiv Dnipro Lviv Ufa Chelyabinsk Orenburg Semey Pavlodar Oskemen Aqtobe=Aktobe Qyzylorda=Kyzylorda Aksu:CHN Korla Yining Golmud Turpan Xigaze=Shigatse Yinchuan Faisalabad Rawalpindi Sukkur Jalalabad Kondoz=Kunduz Maiduguri Sokoto Kaduna Ibadan Cotonou Bobo_Dioulasso Kumasi Nouadhibou Annaba Ghardaia Béchar Ouargla Agadir Abéché Moundou Garoua Kisangani Mwanza Dodoma Arusha Kisumu Kigali Bujumbura Nyala Leipzig Ulan-Ude Irkutsk Tomsk Barnaul Port_Harcourt",
}
src = open(HERE + '/src/eng_a.js').read(); a = src.index('const CITIES = ['); b = src.index('const HARAM_PTS')
have = [(float(x), float(y)) for x, y in re.findall(r'",(-?\d+\.\d+),(-?\d+\.\d+),', src[a:b])]; cities = []; miss = []
for k, t in CITY.items():
    for w in t.split():
        q, _, show = w.partition('='); q, _, cc = q.partition(':'); q = q.replace('_', ' '); show = (show or q).replace('_', ' ')
        c = [p for p in places if (p['name'] == q or p['nameascii'] == q) and (not cc or p['adm0_a3'] == cc)]
        if not c: miss.append(q); continue
        p = max(c, key=lambda p: p['pop_max']); x, y = p['longitude'], p['latitude']
        if any(abs(x - h[0]) < .25 and abs(y - h[1]) < .25 for h in have): continue
        have.append((x, y)); cities.append([show, '', round(x, 2), round(y, 2), k, 'r', 7 if k < .8 else 8 if k < 1.2 else 9])
print(len(cities), 'cities; not in Natural Earth:', miss)
# ---------------- rivers ----------------
nev = {}
for f in json.load(open(NE + 'ne_10m_rivers_lake_centerlines.geojson'))['features']:
    if f['geometry'] and f['properties']['name']:
        g = f['geometry']; nev.setdefault(f['properties']['name'], []).extend([g['coordinates']] if g['type'] == 'LineString' else g['coordinates'])
tr = {r['k']: r for r in json.load(open(HERE + '/src/traced_rivers.json'))['rivers'] if not r.get('area')}
merc = lambda y: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(y) / 2)))
imerc = lambda m: math.degrees(2 * math.atan(math.exp(math.radians(m))) - math.pi / 2)
# shown name, Natural Earth names or a traced river's key (@), zoom it shows from, optional box the name must lie in (w, s, e, n)
RIV = [('Volga', ['Volga'], .5, (44, 48, 52, 58)), ('Danube', ['Danube', 'Donau', 'Dunärea', 'Duna', 'Dunaj', 'Dunav'], .6, None), ('Rhine', ['Rhine', 'Rhein', 'Rhin'], 1.2, None), ('Rhône', ['Rhône'], 1.6, None), ('Loire', ['Loire'], 1.2, None), ('Seine', ['Seine'], 1.8, None),
 ('Elbe', ['Elbe'], 1.4, (9, 51, 13.4, 54)), ('Oder', ['Oder'], 1.6, None), ('Vistula', ['Vistula'], 1.4, None), ('Po', ['Po'], 1.8, None), ('Ebro', ['Ebro'], 1.4, None), ('Tagus', ['Tajo', 'Tejo'], 1.4, None), ('Guadalquivir', ['Guadalquivir'], 1.8, None), ('Dnieper', ['Dnipro', 'Dnepre'], .8, None), ('Don', ['Don'], 1.0, None),
 ('Dniester', ['Dniester'], 1.6, None), ('Ural', ['Ural'], .8, None), ('Kama', ['Kama'], 1.0, None), ('Sava', ['Sava'], 1.8, None), ('Irtysh', ['Ertis', 'Irtysh', 'Ertix'], .6, (70, 46, 86, 56)), ('Ob', ['Ob'], .7, (72, 52, 86, 60)), ('Ishim', ['Esil', 'Ishim'], 1.4, None),
 ('Ili', ['Ile'], 1.1, None), ('Tarim', ['Tarim'], .8, None), ('Yarkand', ['Yarkant'], 1.4, None), ('Helmand', ['Helmand'], 1.2, None), ('Harirud', ['Harirud'], 1.4, None),
 ('Ganges', ['Ganges'], .5, None), ('Yamuna', ['Yamuna'], 1.2, None), ('Brahmaputra', ['Brahmaputra'], .8, None), ('Yarlung Tsangpo', ['Yarlung', 'Maquan'], .6, None), ('Godavari', ['Godävari'], .8, None), ('Krishna', ['Krishna'], 1.0, None), ('Narmada', ['Narmada'], 1.0, None), ('Mahanadi', ['Mahäna Nadï'], 1.2, None),
 ('Kaveri', ['Cauvery'], 1.4, None), ('Sutlej', ['Sutlej'], 1.2, None), ('Chenab', ['Chenab'], 1.6, None), ('Jhelum', ['Jhelum'], 1.8, None), ('Indus', ['Indus'], 1.0, (74, 32, 82, 36)), ('Irrawaddy', ['Ayeyarwady'], .7, None), ('Chindwin', ['Chindwin'], 1.6, None), ('Salween', ['Nu', 'Salween'], .8, None), ('Mekong', ['Lancang', 'Mekong'], .6, None),
 ('Chao Phraya', ['Chao Phraya'], 1.6, None), ('Red River', ['Hong'], 1.4, None), ('Yangtze', ['Jinsha', 'Yangtze', 'Tongtian', 'Chang Jiang'], .5, None), ('Yellow River', ['Huang'], .6, None), ('Kapuas', ['Kapuas'], 1.2, None), ('Mahakam', ['Mahakam'], 1.6, None), ('Sepik', ['Sepik'], 1.4, None), ('Fly', ['Fly'], 1.4, None),
 ('Niger', ['Niger'], .8, (2.5, 4, 8, 14)), ('Benue', ['Benue', 'Bénoué'], 1.0, None), ('Senegal', ['Sénégal'], .9, None), ('Gambia', ['Gambia'], 1.8, None), ('Black Volta', ['Mouhoun'], 1.4, None), ('Chari', ['Chari'], 1.2, None), ('Ubangi', ['Ubangi'], 1.0, None), ('Congo', ['Congo'], .5, None),
 ('Atbara', ['Atbara'], 1.2, None), ('Tekeze', ['Tekeze', 'Setit'], 1.6, None), ('Awash', ['Awash'], 1.6, None), ('Omo', ['Omo'], 1.6, None), ('Tana', ['Tana'], 1.6, (36, -4, 41, 2)), ('Sobat', ['Sobat'], 1.6, None), ('Moulouya', ['Moulouya'], 1.8, None), ('Qezel Owzan', ['Qezel Owzan'], 1.8, None), ('Sakarya', ['Sakarya'], 1.8, None),
 ('al-ʿĀṣī · Orontes', '@orontes', 2.2, None), ('al-Khābūr', '@khabur', 1.8, (39, 34.5, 42, 37)), ('al-Balīkh', '@balikh', 2.6, None), ('Great Zab', '@zab1', 1.8, None), ('Little Zab', '@zab2', 2.0, None), ('Diyālā', '@diyala', 1.8, None), ('al-ʿUẓaym', '@adhaim', 3.0, None), ('Kārūn', '@karun', 1.6, None), ('Dez', '@dez', 2.4, None), ('Karkheh', '@karkheh', 1.8, None),
 ('Zāyanda Rūd', '@zayanda', 2.0, None), ('al-Yarmūk', '@yarmuk', 4.5, None), ('al-Zarqāʾ', '@zarqa', 4.5, None), ('al-Līṭānī', '@litani', 3.6, None), ]
K1 = 27.8; out = []
for show, src_, k, bb in RIV:
    parts = tr[src_[1:]]['parts'] if isinstance(src_, str) else [p for n in src_ for p in nev.get(n, [])]
    if not parts: print('  no line for', show); continue
    g = linemerge([LineString([(x, merc(y)) for x, y in p]) for p in parts if len(p) > 1]); ls = list(getattr(g, 'geoms', [g])); w = (len(show) * 6.4 + 8) / (K1 * k * 1.35); best = None
    for l in ls:
        if l.length < w * .8: continue
        for t in np.arange(0, max(l.length - w, 0) + 1e-9, max(w / 8, .04)):
            q = [l.interpolate(t + w * i / 14) for i in range(15)]; X = np.array([[p.x, p.y] for p in q]); d = X[-1] - X[0]; L = math.hypot(*d)
            if L < .6 * w: continue
            u = d / L; n = np.array([-u[1], u[0]]); s = (X - X[0]) @ n; c = X.mean(0)
            if bb and not (bb[0] < c[0] < bb[2] and bb[1] < imerc(c[1]) < bb[3]): continue
            ang = -math.degrees(math.atan2(d[1], d[0])); ang = ang - 180 if ang > 90 else ang + 180 if ang < -90 else ang
            cost = (s.max() - s.min()) / w + abs(ang) / 420 + .10 * abs((t + w / 2) / l.length - .5)          # straight, not too steep, not at an end
            if best is None or cost < best[0]: best = (cost, X, ang, u)
    if best is None: print('  no stretch for', show, round(w, 2), [round(l.length, 2) for l in ls][:5]); continue
    cost, X, ang, u = best; m = (X[0] + X[-1]) / 2; a = math.radians(ang); up = np.array([math.sin(a), math.cos(a)])       # "up" from the line of text, in map axes (north = +)
    hi = max(0, ((X - m) @ up).max()); c = m + up * hi                                                                        # the text stands clear of the river's bends in its stretch
    out.append([show, round(float(c[0]), 2), round(imerc(float(c[1])), 2), k, round(ang), round(4 * math.sin(a), 1), round(-4 * math.cos(a), 1)])
print(len(out), 'river names')
LAKE = [('Lake Balkhash', 74.0, 46.2, .8), ('Issyk-Kul', 76.4, 42.45, 1.4), ('Lake Baikal', 107.0, 53.0, .8), ('Qinghai Lake', 99.4, 36.9, 1.4), ('Tonlé Sap', 103.7, 12.9, 1.6), ('Lake Tanganyika', 28.6, -6.6, 1.0), ('Lake Albert', 30.4, 1.75, 1.6), ('Lake Volta', -.6, 7.3, 1.6), ('Lake Nasser', 31.9, 22.95, 1.8), ('Zaysan', 83.5, 48.0, 1.8), ('Bosten', 86.7, 42.0, 1.8), ('Namtso', 90.2, 30.75, 1.8), ('Sarygamysh', 57.0, 41.9, 1.8), ('Lake Ladoga', 30.4, 60.9, 1.0), ('Lake Onega', 34.6, 61.7, 1.2), ('Grand Renaissance Dam lake', 34.4, 10.75, 2.6), ('Toshka lakes', 30.4, 23.1, 2.4), ('Buḥayrat al-Asad', 38.0, 36.1, 3.2), ('Tharthar', 43.1, 34.0, 2.6), ('Dead Sea', 35.36, 31.5, 5)]
# name, lon, lat, zoom, slant (degrees clockwise)
PHYS = [('Alps', 9.6, 46.5, .7, -14), ('Pyrenees', .6, 42.65, 1.0, 6), ('Carpathians', 25.0, 47.2, .9, 42), ('Apennines', 13.0, 43.0, 1.4, 42), ('Dinaric Alps', 17.4, 43.9, 1.6, 40), ('Balkan Mountains', 24.8, 42.8, 1.6, 0), ('Ural Mountains', 59.0, 55.6, .6, -78), ('Altai', 88.0, 48.6, .7, 34), ('Kunlun', 85.0, 36.2, .7, 6), ('Tibetan Plateau', 87.6, 32.9, .5, None),
        ('Western Ghats', 74.6, 15.6, 1.0, 72), ('Eastern Ghats', 81.9, 17.8, 1.4, -42), ('Vindhya', 78.4, 23.2, 1.6, -10), ('Dzungaria', 86.2, 45.4, .9, None), ('Kazakh Steppe', 65.4, 48.8, .6, None), ('Arakan Mountains', 94.4, 20.4, 1.4, 70), ('Annamite Range', 105.8, 17.6, 1.4, 52), ('Khorat Plateau', 103.0, 15.7, 1.6, None), ('Barisan Mountains', 101.4, -1.9, 1.2, 50),
        ('New Guinea Highlands', 141.4, -4.9, 1.0, 12), ('Adamawa Plateau', 13.4, 7.2, 1.4, None), ('Fouta Djallon', -12.2, 11.2, 1.8, None), ('Jos Plateau', 9.0, 9.7, 1.8, None), ('Ténéré', 11.2, 17.8, 1.4, None), ('Erg Chech', -2.6, 25.2, 1.2, None), ('Massif Central', 3.0, 45.2, 1.6, None), ('Meseta', -3.9, 41.4, 1.6, None), ('Pannonian Plain', 20.4, 46.6, 1.6, None), ('Chota Nagpur', 84.8, 23.3, 1.8, None), ('Gobi', 104.6, 43.2, .6, None), ('Qaidam Basin', 94.6, 37.3, 1.4, None)]
ISL = [('Sumatra', 102.0, -.4, .6), ('Borneo', 113.6, .9, .6), ('Java', 110.0, -7.35, .9), ('Sulawesi', 120.6, -2.2, 1.0), ('New Guinea', 138.2, -4.2, .6), ('Luzon', 121.2, 16.6, .8), ('Mindanao', 124.9, 7.8, .9), ('Halmahera', 128.0, 1.0, 2.0), ('Timor', 124.6, -9.5, 1.5), ('Flores', 121.2, -8.7, 2.0), ('New Britain', 151.0, -5.8, 1.4), ('Bougainville', 155.2, -6.2, 1.8), ('Andaman Islands', 92.8, 12.4, 1.2), ('Nicobar Islands', 93.8, 8.0, 1.6), ('Hainan', 109.8, 19.2, 1.2), ('Corsica', 9.1, 42.2, 1.6), ('Palawan', 118.7, 9.8, 1.8), ('Bali', 115.1, -8.4, 2.6), ('Mafia', 39.8, -7.9, 3)]
SEA = [('Andaman Sea', 95.2, 10.6, .7), ('Strait of Malacca', 98.7, 4.3, 1.4), ('Celebes Sea', 121.2, 3.4, .8), ('Banda Sea', 126.4, -5.6, .8), ('Sulu Sea', 119.0, 8.2, 1.0), ('Arafura Sea', 134.0, -9.6, .8), ('Bismarck Sea', 147.4, -4.0, 1.1), ('Solomon Sea', 152.0, -8.6, 1.0), ('Flores Sea', 119.0, -7.6, 1.4), ('Molucca Sea', 125.0, .2, 1.6), ('Gulf of Tonkin', 106.8, 19.8, 1.4), ('Yellow Sea', 121.8, 35.6, .7), ('Gulf of Suez', 32.6, 28.9, 3.2), ('Gulf of Aqaba', 34.55, 28.75, 3.2), ('English Channel', -3.6, 50.0, 1.2), ('Irish Sea', -5.6, 53.6, 1.6), ('Ligurian Sea', 7.9, 43.5, 1.6), ('Balearic Sea', 1.6, 40.7, 1.4), ('Palk Strait', 79.3, 9.9, 2.4), ('Gulf of Khambhat', 71.9, 21.0, 2.4), ('Gulf of Bothnia', 18.8, 61.6, .9)]
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
open(HERE + '/src/new_names.js', 'w').write(f'''/* Version 534: names for the lands the map had left almost nameless (made by tools/v534_names.py; modern names, no classical name is claimed here) */
CITIES.push(...{J(cities)});
/* name, lon, lat, zoom it shows from, slant (degrees clockwise), and how far the letters stand off the line (px) */
const RIVER_ALONG = {J(out)};
RIVER_LBL.push(...{J([list(v) for v in LAKE])});
/* name, lon, lat, zoom, slant */
PHYS_LBL.push(...{J([[v for v in t if v is not None] for t in PHYS])});
ISLAND_LBL.push(...{J([list(v) for v in ISL])});
SEA_LBL.push(...{J([[n, '', x, y, k] for n, x, y, k in SEA])});
''')
for r in out: print('  ', r)
