# Nomi dei luoghi nella lingua del posto + popolarità (numero di Wikipedie che ne parlano), da Wikidata.
# Risultato in scripts/dati/wikidata.json:  "citta|luogo" -> {q, z, lat, lon, n}
# Uso:  python scripts/crea-nomi.py luoghi.json      (luoghi.json da elenco-luoghi.js; serve prima crea-foto.py)
import json, os, re, subprocess, sys, time, math
sys.stdout.reconfigure(encoding='utf-8')
QUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(QUI, 'dati'); UA = 'itinerari-check/1.0'
L = json.load(open(sys.argv[1], encoding='utf-8'))
LING = {}
for lg, cc in {'en': 'londra newyork singapore dublino edimburgo malta losangeles sanfrancisco lasvegas miami chicago washington sydney', 'fr': 'parigi nizza bruxelles',
               'es': 'barcellona madrid siviglia granada valencia maiorca cittadelmessico buenosaires avana', 'nl': 'amsterdam bruges', 'tr': 'istanbul', 'cs': 'praga',
               'pt': 'lisbona porto rio', 'de': 'berlino vienna monaco salisburgo zurigo', 'da': 'copenaghen', 'sv': 'stoccolma', 'pl': 'cracovia', 'hu': 'budapest', 'el': 'atene santorini',
               'hr': 'dubrovnik', 'is': 'reykjavik', 'ar': 'dubai marrakech cairo', 'vi': 'hanoi', 'id': 'bali', 'ms': 'kualalumpur', 'ja': 'tokyo kyoto osaka', 'ko': 'seul', 'th': 'bangkok',
               'zh': 'pechino shanghai datong hongkong taipei'}.items():
    for c in cc.split(): LING[c] = lg
def sparql(q):
    for k in range(6):
        r = subprocess.run(['curl', '-sS', '-m', '75', '--compressed', '-A', UA, '-H', 'Accept: application/sparql-results+json', '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql'], capture_output=True)
        try: j = json.loads(r.stdout); time.sleep(3); return [{k: v['value'] for k, v in x.items()} for x in j['results']['bindings']]
        except ValueError: print('attesa', flush=True); time.sleep(60 * (k + 1))
    raise SystemExit('Wikidata non risponde')
leggi = lambda f: json.load(open(os.path.join(D, f), encoding='utf-8'))
V = leggi('foto.json'); V.update({k: v for k, v in leggi('foto-a-mano.json').items() if v})
pag = {}
for r in open(os.path.join(D, 'foto-pagine.txt'), encoding='utf-8'):
    if ' => ' in r and r[0] != '#':
        k, t = r.strip().split(' => ')
        if t != '-' and not t.startswith('File:'): pag[k] = 'en:' + t
W = {}
for p in L:
    k = p['k'] + '|' + p['n']; w = (V.get(k) or {}).get('w') or pag.get(k)
    if w: W[k] = w
Q = {}; J = json.dumps
for lg in ('en', 'it'):
    T = sorted({w[3:] for w in W.values() if w.startswith(lg + ':')})
    for i in range(0, len(T), 120):
        for x in sparql('SELECT ?i ?t WHERE { VALUES ?t { ' + ' '.join(J(t, ensure_ascii=False) + '@' + lg for t in T[i:i+120]) + f' }} ?a schema:name ?t; schema:isPartOf <https://{lg}.wikipedia.org/>; schema:about ?i }}'):
            Q[lg + ':' + x['t']] = x['i'].split('/')[-1]
    print(lg, len(T), len(Q), flush=True)
ids = sorted(set(Q.values())); I = {}
per = {}
for p in L:
    q = Q.get(W.get(p['k'] + '|' + p['n']))
    if q and p['k'] in LING: per.setdefault(LING[p['k']], set()).add(q)
for i in range(0, len(ids), 200):
    v = ' '.join('wd:' + x for x in ids[i:i+200])
    for x in sparql(f'SELECT ?i ?c ?n WHERE {{ VALUES ?i {{ {v} }} ?i wikibase:sitelinks ?n. OPTIONAL {{ ?i wdt:P625 ?c }} }}'):
        o = I.setdefault(x['i'].split('/')[-1], {'n': int(x['n']), 'c': []}); m = re.match(r'Point\((\S+) (\S+)\)', x.get('c', ''))
        if m: o['c'].append((float(m[2]), float(m[1])))
for lg, s in per.items():
    s = sorted(s)
    for i in range(0, len(s), 200):
        lgs = '"zh-hans","zh-cn","zh"' if lg == 'zh' else f'"{lg}"'
        for x in sparql(f'SELECT ?i ?l (LANG(?l) AS ?g) WHERE {{ VALUES ?i {{ {" ".join("wd:" + y for y in s[i:i+200])} }} ?i rdfs:label ?l. FILTER(LANG(?l) IN ({lgs})) }}'):
            I[x['i'].split('/')[-1]].setdefault('z', {})[x['g']] = x['l']
def km(a, b):
    r = math.pi / 180; x = math.sin((b[0]-a[0])*r/2)**2 + math.cos(a[0]*r)*math.cos(b[0]*r)*math.sin((b[1]-a[1])*r/2)**2
    return 12742 * math.asin(min(1, math.sqrt(x)))
out = {}
for p in L:
    k = p['k'] + '|' + p['n']; q = Q.get(W.get(k)); o = I.get(q)
    if not o: continue
    d = min((km((p['lat'], p['lon']), c) for c in o['c']), default=None)
    lg = LING.get(p['k']); z = o.get('z', {}); z = z.get('zh-hans') or z.get('zh-cn') or z.get('zh') if lg == 'zh' else z.get(lg)
    out[k] = {'q': q, 'n': o['n'], 'km': None if d is None else round(d, 2), 'c': o['c'][:1], 'z': z or ''}
json.dump(out, open(os.path.join(D, 'wikidata.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('luoghi abbinati', len(out), '· con nome locale', sum(bool(v['z']) for v in out.values()))
