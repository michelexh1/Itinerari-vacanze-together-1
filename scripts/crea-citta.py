# Trasforma gli elenchi di scripts/dati/*.txt in scripts/citta-nuove.js (usato da build.py).
# Le posizioni arrivano da Wikipedia (a gruppi) o dalla ricerca di OpenStreetMap (Photon) e restano salvate
# in scripts/dati/posizioni.json: alle volte successive si cercano solo i luoghi nuovi.
# Uso:  python scripts/crea-citta.py
import json, os, re, math, time, subprocess, urllib.parse, sys
sys.stdout.reconfigure(encoding='utf-8')
QUI = os.path.dirname(os.path.abspath(__file__)); DATI = os.path.join(QUI, 'dati')
UA = 'itinerari-check/1.0'
CAT = 'mon mus chi pia par qua pan mer pal esc spi div'.split()
P_FILE = os.path.join(DATI, 'posizioni.json')
POS = json.load(open(P_FILE, encoding='utf-8')) if os.path.exists(P_FILE) else {}
MANO = json.load(open(os.path.join(DATI, 'posizioni-a-mano.json'), encoding='utf-8')) if os.path.exists(os.path.join(DATI, 'posizioni-a-mano.json')) else {}
LINGUA = {'tokyo': 'ja', 'kyoto': 'ja', 'osaka': 'ja', 'seul': 'ko', 'pechino': 'zh', 'shanghai': 'zh', 'datong': 'zh', 'hongkong': 'zh', 'taipei': 'zh', 'bangkok': 'th'}

def get(url):
    for k in range(4):
        try:
            r = subprocess.run(['curl', '-sS', '--fail', '-m', '40', '-A', UA, url], capture_output=True)
            if r.returncode: raise RuntimeError(r.stderr.decode('utf-8', 'replace'))
            return json.loads(r.stdout)
        except Exception as e:
            if k == 3: raise
            time.sleep(60 * (k + 1))   # troppe richieste: si aspetta

def km(a, b):
    r = math.pi / 180
    x = math.sin((b[0]-a[0])*r/2)**2 + math.cos(a[0]*r)*math.cos(b[0]*r)*math.sin((b[1]-a[1])*r/2)**2
    return 12742 * math.asin(min(1, math.sqrt(x)))

# centri delle città già presenti nell'app
html = open(os.path.join(QUI, '..', 'www', 'index.html'), encoding='utf-8').read()
def centro_app(k):
    m = re.search(r'\n' + k + r':\{n:[^\n]*\n((?:\[.*\n)+)', html)
    c = [(float(a), float(b)) for a, b in re.findall(r'^\[".*?",(-?[\d.]+),(-?[\d.]+),', m.group(1), re.M)]
    c = [sorted(x[i] for x in c)[len(c)//2] for i in (0, 1)]
    return tuple(c)

citta, aggiunte, errori = {}, {}, []
for f in ('aggiunte.txt', 'nuove-italia.txt', 'nuove-europa.txt', 'nuove-mondo.txt'):
    cur = None
    for n, r in enumerate(open(os.path.join(DATI, f), encoding='utf-8'), 1):
        r = r.rstrip('\n')
        if not r or r.startswith('# '): continue
        if r.startswith('++ '):
            k = r[3:].strip(); cur = aggiunte[k] = {'k': k, 'c': centro_app(k), 'p': []}; continue
        if r.startswith('## '):
            k, nome, paese, c, cont, terra, al = r[3:].split('|')
            cur = citta[k] = {'k': k, 'n': nome, 'paese': paese, 'c': tuple(map(float, c.split(','))), 'reg': cont, 'terra': terra,
                              'alias': [a for a in al.split(';') if a], 'p': [], 'i': {'em': 'Emergenze 112'}}; continue
        if r[0] == '@':
            t, *a = r[1:].split('|')
            if t in ('em', 'tip'): cur['i'][t] = a[0]
            else: cur['i'].setdefault(t, []).append([a[0], '', a[1]] if len(a) > 1 else [a[0]])
            continue
        x = r.split('|')
        if len(x) > 2 and x[2] == 'desc': continue       # riga annullata
        if len(x) != 9 or x[2] not in CAT: errori.append(f'{f}:{n} riga non valida: {r[:70]}'); continue
        cur['p'].append(dict(n=x[0], w=x[1], c=x[2], t=int(x[3]), m=int(x[4]), k=int(x[5]), e=float(x[6]), d=x[7], f=x[8].split()))
if errori: print('\n'.join(errori)); raise SystemExit(1)
tutte = list(aggiunte.values()) + list(citta.values())

# 1) Wikipedia, 50 voci alla volta
wiki = {}
for c in tutte:
    lg = LINGUA.get(c['k'], '')
    for p in c['p']:
        if p['w'][0] != '?' and f"{c['k']}|{p['n']}" not in POS: wiki.setdefault(lg, []).append((c, p))
for lg, l in wiki.items():
    tit = list(dict.fromkeys(p['w'] for _, p in l)); ris = {}
    for i in range(0, len(tit), 40):
        q = {'action': 'query', 'format': 'json', 'redirects': 1, 'prop': 'coordinates' + ('|langlinks' if lg else ''), 'colimit': 'max', 'titles': '|'.join(tit[i:i+40])}
        if lg: q.update(lllang=lg, lllimit='max')
        j = get('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(q))['query']
        mappa = {t: t for t in tit[i:i+40]}
        for tipo in ('normalized', 'redirects'):
            for x in j.get(tipo, []):
                for t in mappa:
                    if mappa[t] == x['from']: mappa[t] = x['to']
        pag = {x['title']: x for x in j['pages'].values()}
        for t, v in mappa.items():
            x = pag.get(v, {})
            if x.get('coordinates'): ris[t] = (x['coordinates'][0]['lat'], x['coordinates'][0]['lon'], (x.get('langlinks') or [{}])[0].get('*', ''))
        for c, p in l:
            if p['w'] not in ris: continue
            a, o, z = ris[p['w']]
            if km(c['c'], (a, o)) < (320 if p['c'] == 'esc' else 28): POS[f"{c['k']}|{p['n']}"] = [round(a, 5), round(o, 5), 'w', re.sub(r'\s*[\((].*', '', z)]
        json.dump(POS, open(P_FILE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(lg or 'en', i, len(POS), flush=True); time.sleep(12)
json.dump(POS, open(P_FILE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# 2) Photon per gli altri (con calma: una richiesta al secondo)
def photon(q, c, lim):
    u = 'https://photon.komoot.io/api/?' + urllib.parse.urlencode({'q': q, 'lat': c[0], 'lon': c[1], 'limit': 5})
    for x in get(u).get('features', []):
        o, a = x['geometry']['coordinates']
        if km(c, (a, o)) < lim: return a, o, x['properties'].get('name', '') or x['properties'].get('street', '')
    return None
for c in tutte:
    for p in c['p']:
        key = f"{c['k']}|{p['n']}"
        if key in POS or key in MANO: continue
        q = p['w'].lstrip('?'); lim = 320 if p['c'] == 'esc' else 28
        nome = c.get('n') or c['k']
        r = None
        for tent in dict.fromkeys([q, re.sub(r'\s*\(.*?\)|,.*', '', q) + ' ' + nome, p['n'] + ' ' + nome]):
            r = photon(tent, c['c'], lim); time.sleep(1)
            if r: break
        if r: POS[key] = [round(r[0], 5), round(r[1], 5), 'o', r[2]]
    json.dump(POS, open(P_FILE, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# 3) scrittura
MANCA = []
def righe(c):
    out, info, prezzi = [], {}, {}
    for p in c['p']:
        key = f"{c['k']}|{p['n']}"; q = MANO.get(key) or POS.get(key)
        if not q: MANCA.append(key + '   <' + p['w'] + '>'); continue
        out.append([p['n'], round(q[0], 4), round(q[1], 4), p['c'], p['t'], p['m'], p['k'], p['d']])
        i, cl = {}, []
        for f in p['f']:
            if f in 'ms': i['o'] = f
            elif f == 'x': i['man'] = 1                # mai scelto in automatico (eventi di pochi giorni, luoghi chiusi)
            elif f[0] == 'c': cl.append(int(f[1:]))
            elif f[0] == 'b': i['b'] = int(f[1:])
        if cl: i['cl'] = cl
        if c['k'] in LINGUA and len(q) > 3 and q[3] and (q[2] == 'w' or re.search('[฀-๿぀-ヿ一-鿿가-힯]', q[3])): i['z'] = q[3]
        if p['c'] in ('mus', 'div'): i['x'] = 0
        if i: info[p['n']] = i
        if p['k']: prezzi[p['n']] = int(p['e']) if p['e'] == int(p['e']) else p['e']
    return out, info, prezzi
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
A, N, I, PZ, CI, AL, T, R = {}, {}, {}, {}, {}, {}, {}, {}
for c in aggiunte.values(): A[c['k']], I[c['k']], PZ[c['k']] = righe(c)
for c in citta.values():
    p, I[c['k']], PZ[c['k']] = righe(c); N[c['k']] = {'n': c['n'], 'c': c['paese'], 'p': p}; CI[c['k']] = c['i']
    for a in c['alias']: AL[a] = c['k']
    T[c['k']] = c['terra']; R.setdefault(c['reg'], []).append(c['k'])
with open(os.path.join(QUI, 'citta-nuove.js'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('// generato da crea-citta.py partendo da scripts/dati: non modificare a mano\n')
    f.write('const PIU={agg:{\n' + ',\n'.join(f'{k}:[\n' + ',\n'.join(map(J, v)) + ']' for k, v in A.items()) + '},\ncitta:{\n')
    f.write(',\n'.join(f'{k}:{{n:{J(v["n"])},c:{J(v["c"])},p:[\n' + ',\n'.join(map(J, v['p'])) + ']}' for k, v in N.items()) + '},\n')
    f.write(',\n'.join(f'{n}:{J(v)}' for n, v in (('info', I), ('prezzi', PZ), ('cinfo', CI), ('alias', AL), ('terra', T), ('reg', R))) + '};\n')
    f.write('if (typeof module !== "undefined") module.exports = PIU;\n')
print(len(N), 'città nuove,', sum(len(v['p']) for v in N.values()), 'luoghi;', sum(map(len, A.values())), 'luoghi aggiunti alle città di prima')
print('posizioni da Wikipedia:', sum(v[2] == 'w' for v in POS.values()), '· da OpenStreetMap:', sum(v[2] == 'o' for v in POS.values()), '· mancanti:', len(MANCA))
print('\n'.join(MANCA))
