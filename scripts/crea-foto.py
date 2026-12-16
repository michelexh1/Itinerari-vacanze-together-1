# Trova su Wikipedia la foto di ogni luogo e scrive scripts/foto.js (usato da build.py).
# Nell'app finiscono solo nome del file, autore e licenza: la foto si scarica da internet quando serve.
# Una foto vale solo se la pagina di Wikipedia si trova vicino al luogo. Risultati salvati in scripts/dati/foto.json.
# Uso:  python scripts/crea-foto.py luoghi.json      (luoghi.json = [{k,citta,n,lat,lon,c}], creato da elenco-luoghi.js)
import json, os, re, math, time, subprocess, urllib.parse, sys, html, unicodedata, hashlib
sys.stdout.reconfigure(encoding='utf-8')
QUI = os.path.dirname(os.path.abspath(__file__)); DATI = os.path.join(QUI, 'dati')
F = os.path.join(DATI, 'foto.json'); UA = 'itinerari-check/1.0'
leggi = lambda f: json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
VOCI = leggi(F)                                   # "citta|luogo" -> {"f": file, "w": "it:Pagina"}  oppure {} se non c'è
MANO = leggi(os.path.join(DATI, 'foto-a-mano.json'))
LUOGHI = json.load(open(sys.argv[1], encoding='utf-8'))
salva = lambda: json.dump(VOCI, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

def get(host, **q):
    u = f'https://{host}/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': 2, 'maxlag': 5, **q})
    for k in range(6):
        r = subprocess.run(['curl', '-sS', '--fail', '--compressed', '-m', '40', '-A', UA, u], capture_output=True)
        if not r.returncode:
            j = json.loads(r.stdout)
            if 'error' not in j: return j.get('query', {})
        time.sleep(20 * (k + 1))                  # troppe richieste: si aspetta
    raise SystemExit('Wikipedia non risponde: rilancia più tardi, riparte da dove era')
def km(a, b):
    r = math.pi / 180
    x = math.sin((b[0]-a[0])*r/2)**2 + math.cos(a[0]*r)*math.cos(b[0]*r)*math.sin((b[1]-a[1])*r/2)**2
    return 12742 * math.asin(min(1, math.sqrt(x)))
NO = re.compile(r'\.(svg|gif|pdf|ogg|ogv|webm|tiff?|djvu|stl)$|logo\.png$|\b(map|mappa|karte|plan|pianta|logo|flag|stemma|coat|wappen|icon|locator|relief|seal|diagram|blank)\b', re.I)
foto = lambda x: (x.get('pageimage') or '').replace('_', ' ')
buona = lambda f: bool(f) and not NO.search(f.replace('-', ' '))
norm = lambda s: re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', s.lower().replace('ı', 'i')).encode('ascii', 'ignore').decode())
VUOTE = set('di del della dei delle degli dello da a al alla e ed il lo la le gli i un una in con su per san santa the of and de la el les du museo museum palazzo chiesa basilica cattedrale piazza parco mercato centro storico castello torre ponte giardini giardino monte quartiere tempio moschea teatro villa galleria'.split())
def parole(s, citta): return {w for w in norm(s).split() if len(w) > 2 and w not in VUOTE} - set(norm(citta).split())

# 1) voci già note (dagli elenchi dei luoghi)
titoli = {}; cur = None
for f in ('aggiunte.txt', 'nuove-italia.txt', 'nuove-europa.txt', 'nuove-mondo.txt'):
    for r in open(os.path.join(DATI, f), encoding='utf-8'):
        r = r.rstrip('\n')
        if r.startswith('++ '): cur = r[3:].strip()
        elif r.startswith('## '): cur = r[3:].split('|')[0]
        elif r and r[0] not in '#@' and r.count('|') == 8:
            n, w = r.split('|')[:2]
            if w[0] != '?': titoli[f'{cur}|{n}'] = w
lim = lambda c: {'esc': 25, 'qua': 3, 'par': 3, 'spi': 4, 'pan': 2.5, 'div': 3}.get(c, 1.5)
da = [p for p in LUOGHI if f"{p['k']}|{p['n']}" not in VOCI]
GIA = leggi(os.path.join(DATI, 'foto-cercate.json')) or []   # voci di Wikipedia già controllate, senza foto utile
noti = [p for p in da if f"{p['k']}|{p['n']}" in titoli and f"{p['k']}|{p['n']}" not in GIA]
for i in range(0, len(noti), 40):
    g = noti[i:i+40]; t = {titoli[f"{p['k']}|{p['n']}"] for p in g}
    q = get('en.wikipedia.org', redirects=1, prop='pageimages|coordinates', piprop='name', pilimit='max', colimit='max', titles='|'.join(t))
    m = {x: x for x in t}
    for tipo in ('normalized', 'redirects'):
        for x in q.get(tipo, []):
            for y in m:
                if m[y] == x['from']: m[y] = x['to']
    pag = {x['title']: x for x in q.get('pages', [])}
    for p in g:
        x = pag.get(m[titoli[f"{p['k']}|{p['n']}"]], {}); c = x.get('coordinates')
        if buona(foto(x)) and (not c or km((p['lat'], p['lon']), (c[0]['lat'], c[0]['lon'])) < max(4, lim(p['c']))):
            VOCI[f"{p['k']}|{p['n']}"] = {'f': foto(x), 'w': 'en:' + x['title']}
    salva(); print('note', i + len(g), '/', len(noti), '->', sum(1 for v in VOCI.values() if v), flush=True); time.sleep(4)

json.dump(sorted(set(GIA) | {f"{p['k']}|{p['n']}" for p in noti}), open(os.path.join(DATI, 'foto-cercate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

# 2) gli altri: Wikidata, poche richieste per città; si confrontano posizione e parole del nome
CACHE = os.path.join(DATI, '..', '..', 'build-foto'); os.makedirs(CACHE, exist_ok=True)   # risposte salvate: si può rilanciare
TESTA = 'WHERE { hint:Query hint:optimizer "None". SERVICE wikibase:around { ?item wdt:P625 ?loc. bd:serviceParam wikibase:center "Point(%s %s)"^^geo:wktLiteral; wikibase:radius "%s". } ?item wikibase:sitelinks ?n. FILTER(?n>=%d) ?item wdt:P18 ?img. '
def sparql(q):
    f = os.path.join(CACHE, hashlib.md5(q.encode()).hexdigest() + '.json')
    for k in range(5):
        if os.path.exists(f): break
        h = f + '.h'; t0 = time.time()
        r = subprocess.run(['curl', '-sS', '--compressed', '-m', '75', '-D', h, '-A', UA, '-H', 'Accept: application/sparql-results+json', '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql'], capture_output=True)
        try: json.loads(r.stdout); open(f, 'wb').write(r.stdout); time.sleep(max(3, 1.5 * (time.time() - t0)))
        except ValueError:
            m = re.search(r'retry-after: (\d+)', open(h, encoding='utf-8', errors='replace').read(), re.I) if os.path.exists(h) else None
            print('  attesa', m and m[1], flush=True); time.sleep(int(m[1]) + 5 if m else 60)
    if not os.path.exists(f): print('  senza risposta', flush=True); return []
    return [{k: v['value'] for k, v in x.items()} for x in json.load(open(f, encoding='utf-8'))['results']['bindings']]
def wikidata(c, raggio, minimo):
    t = TESTA % (c[1], c[0], raggio, minimo); o = {}
    for x in sparql('SELECT ?item ?img ?loc ?n ' + t + '}'): o.setdefault(x['item'], {**x, 'nomi': []})
    for x in sparql('SELECT ?item ?l ' + t + '?item rdfs:label ?l. FILTER(lang(?l) IN ("it","en")) }'):
        if x['item'] in o: o[x['item']]['nomi'].append(x['l'])
    return list(o.values())
STRANE = re.compile(r'\b(m[eé]tro|metro station|subway|u-?bahn|underground station|station|mairie|h[oô]tel de ville|stazione|bahnhof|tram|bus|plaque|targa)\b', re.I)
STRANI = set('stazione station metro metropolitana metropolitan via street rue calle strasse hotel ospedale hospital scuola school ambasciata embassy incidente attentato battaglia universita university'.split())
da = [p for p in LUOGHI if f"{p['k']}|{p['n']}" not in VOCI]      # per ricercare un luogo: toglierlo da foto.json
for k in dict.fromkeys(p['k'] for p in da):
    tutti_k = [p for p in da if p['k'] == k]; vicini = [p for p in tutti_k if p['c'] != 'esc']; gruppi = []
    if vicini:
        c = tuple(round(sorted(p[z] for p in vicini)[len(vicini) // 2], 3) for z in ('lat', 'lon'))
        dentro = [p for p in vicini if km(c, (p['lat'], p['lon'])) < 14]; fuori = [p for p in vicini if p not in dentro]
        gruppi.append((dentro, c, math.ceil(max(km(c, (p['lat'], p['lon'])) for p in dentro)) + 1, 3))
        gruppi += [([p], (p['lat'], p['lon']), 2.5, 2) for p in fuori]
    gruppi += [([p], (p['lat'], p['lon']), 8, 4) for p in tutti_k if p['c'] == 'esc']
    for g, c, rag, mi in gruppi:
        ris = []
        for x in wikidata(c, rag, mi):
            m = re.match(r'Point\((\S+) (\S+)\)', x['loc']); f = urllib.parse.unquote(x['img'].split('/')[-1])
            if m and buona(f): ris.append((f, (float(m[2]), float(m[1])), x['nomi'], int(x['n']), x))
        for p in g:
            rg = lim(p['c']) if p['c'] != 'esc' else 8
            nome = norm(re.sub(r'\s*\(.*?\)', '', p['n'])).strip(); par = parole(p['n'], p['citta']); best = None
            tutti = set(norm(p['n']).split())
            for f, pos, nomi, n, x in ris:
                d = km((p['lat'], p['lon']), pos)
                if d > float(rg) or (STRANE.search(f.replace('_', ' ')) and not STRANE.search(p['n'])): continue
                for z in nomi:
                    zn = norm(re.sub(r'\s*\(.*?\)|,.*', '', z)).strip(); zp = parole(zn, p['citta'])
                    if not zn or zn == norm(p['citta']).strip(): continue
                    com = len(par & zp); ug = zn == nome
                    if not ug and not (com and com * 2 >= len(par) and com * 2 >= len(zp)): continue
                    if (set(zn.split()) & STRANI) - tutti: continue
                    v = 5 * ug + 3 * com / max(1, len(par)) + 2 * com / max(1, len(zp)) - 1.5 * d / float(rg) + min(n, 60) / 60
                    if best is None or v > best[0]: best = (v, f, x)
            x = best and best[2]
            VOCI[f"{k}|{p['n']}"] = {'f': best[1], 'w': 'wd:' + x['item'].split('/')[-1], 'v': round(best[0], 1)} if best else {}
    salva(); print(k, '->', sum(1 for v in VOCI.values() if v), flush=True)

# 2b) titolo della pagina di Wikipedia per i luoghi trovati su Wikidata
wd = sorted({v['w'][3:] for v in VOCI.values() if v and v['w'].startswith('wd:')}); tit = {}
for i in range(0, len(wd), 150):
    for lg in ('en', 'it'):
        for x in sparql('SELECT ?item ?l WHERE { VALUES ?item { ' + ' '.join('wd:' + q for q in wd[i:i+150]) + f' }} ?a schema:about ?item; schema:isPartOf <https://{lg}.wikipedia.org/>; schema:name ?l. }}'): tit[x['item'].split('/')[-1]] = f"{lg}:{x['l']}"
for v in VOCI.values():
    if v and v['w'].startswith('wd:'): v['w'] = tit.get(v['w'][3:], '')
salva()

# 3) autore e licenza da Wikimedia Commons (solo foto libere)
tutte = {k: (MANO[k] if k in MANO else v) for k, v in VOCI.items()}
CRED = leggi(os.path.join(DATI, 'foto-autori.json'))
file = sorted({v['f'] for v in tutte.values() if v} - set(CRED))
pul = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
for i in range(0, len(file), 40):
    q = get('commons.wikimedia.org', prop='imageinfo', iiprop='extmetadata|mime|size', iiextmetadatafilter='Artist|LicenseShortName', titles='|'.join('File:' + f for f in file[i:i+40]))
    nn = {x['to']: x['from'] for x in q.get('normalized', [])}
    for x in q.get('pages', []):
        f = nn.get(x['title'], x['title'])[5:]; ii = (x.get('imageinfo') or [None])[0]
        if not ii or ii['mime'] not in ('image/jpeg', 'image/png', 'image/webp'): CRED[f] = None; continue
        e = ii.get('extmetadata', {}); a = pul(e.get('Artist', {}).get('value')); l = pul(e.get('LicenseShortName', {}).get('value'))
        CRED[f] = [a if len(a) < 60 else a[:57].rsplit(' ', 1)[0] + '…', l, ii['width'], ii['height']] if l else None
    json.dump(CRED, open(os.path.join(DATI, 'foto-autori.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('autori', i + 40, '/', len(file), flush=True); time.sleep(4)

# 4) scrittura: {citta:{luogo:[file, cartella, autore, licenza, pagina, larghezza]}}
valid = {p['k'] + '|' + p['n'] for p in LUOGHI}; out = {}; n = 0
for k, v in tutte.items():
    if k not in valid or not v or not CRED.get(v['f']): continue
    c, l = k.split('|', 1); cr = CRED[v['f']]; out.setdefault(c, {})[l] = [(fn := v['f'].replace(' ', '_')), hashlib.md5(fn.encode()).hexdigest()[:2], cr[0], cr[1], v.get('w', ''), cr[2]]; n += 1
with open(os.path.join(QUI, 'foto.js'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('// generato da crea-foto.py: non modificare a mano\nconst FOTO={\n' + ',\n'.join(f'{c}:' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for c, v in out.items()) + '};\nif (typeof module !== "undefined") module.exports = FOTO;\n')
print('luoghi con foto:', n, 'su', len(LUOGHI))
