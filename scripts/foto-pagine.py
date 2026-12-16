# Righe ammesse: "luogo => pagina Wikipedia inglese", "luogo => File:foto di Commons", "luogo => -" (nessuna foto)
# Legge scripts/dati/foto-pagine.txt e aggiorna scripts/dati/foto-a-mano.json (poi rilanciare crea-foto.py)
import json, os, re, subprocess, time, urllib.parse, sys
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dati'); UA = 'itinerari-check/1.0'
R = [re.split(r' => ', r.strip()) for r in open(os.path.join(D, 'foto-pagine.txt'), encoding='utf-8') if ' => ' in r and r[0] != '#']
noti = {p['k'] + '|' + p['n'] for p in json.load(open(sys.argv[1], encoding='utf-8'))}
for k, _ in R:
    if k not in noti: print('luogo inesistente:', k)
def curl(*a):
    for k in range(6):
        r = subprocess.run(['curl', '-sS', '--fail', '--compressed', '-m', '70', '-A', UA, *a], capture_output=True)
        try: return json.loads(r.stdout)
        except ValueError: time.sleep(30 * (k + 1))
    raise SystemExit('nessuna risposta')
T = sorted({t for _, t in R if t != '-' and not t.startswith('File:')}); qid, tit = {}, {}
for i in range(0, len(T), 45):
    g = T[i:i+45]; m = {t: t for t in g}
    q = curl('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'formatversion': 2, 'redirects': 1, 'prop': 'pageprops', 'ppprop': 'wikibase_item', 'titles': '|'.join(g)}))['query']
    for tipo in ('normalized', 'redirects'):
        for x in q.get(tipo, []):
            for t in m:
                if m[t] == x['from']: m[t] = x['to']
    pag = {x['title']: x.get('pageprops', {}).get('wikibase_item') for x in q['pages']}
    for t in g: qid[t] = pag.get(m[t]); tit[t] = m[t]
    time.sleep(5)
img = {}; ids = sorted({q for q in qid.values() if q})
for i in range(0, len(ids), 150):
    j = curl('-H', 'Accept: application/sparql-results+json', '--data-urlencode', 'query=SELECT ?i ?img WHERE { VALUES ?i { ' + ' '.join('wd:' + x for x in ids[i:i+150]) + ' } ?i wdt:P18 ?img }', 'https://query.wikidata.org/sparql')
    for x in j['results']['bindings']: img.setdefault(x['i']['value'].split('/')[-1], urllib.parse.unquote(x['img']['value'].split('/')[-1]).replace('_', ' '))
    time.sleep(4)
out = {}
for k, t in R:
    if t == '-': out[k] = {}
    elif t.startswith('File:'): out[k] = {'f': t[5:], 'w': ''}
    elif img.get(qid[t]): out[k] = {'f': img[qid[t]], 'w': 'en:' + tit[t]}
    else:
        print('senza foto:', k, '=>', t)
        out[k] = {}   # meglio nessuna foto che una sbagliata
    if k in out and out[k]: print(k, '=>', out[k]['f'][:70])
json.dump(out, open(os.path.join(D, 'foto-a-mano.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
