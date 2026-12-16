# Unisce wikidata.json + nomi-a-mano.txt + livelli-a-mano.txt in scripts/nomi.js (usato da build.py).
# Uso:  node scripts/elenco-luoghi.js > luoghi.json ; python scripts/crea-nomi-js.py luoghi.json
import json, math, os, re, sys, unicodedata
sys.stdout.reconfigure(encoding='utf-8')
QUI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(QUI, 'dati')
L = json.load(open(sys.argv[1], encoding='utf-8')); W = json.load(open(os.path.join(D, 'wikidata.json'), encoding='utf-8'))
K = {(p['k'], p['n']) for p in L}; C = {}
for p in L: C.setdefault(p['k'], []).append(p)
ITA = 'roma firenze venezia milano napoli torino bologna verona genova cinqueterre pisa siena bari matera lecce palermo catania siracusa trieste'.split()
ASIA = 'tokyo kyoto osaka seul pechino shanghai datong hongkong taipei bangkok'.split()
LING = {c: g for g, cc in re.findall(r"'(\w\w)': '([a-z ]+)'", open(os.path.join(QUI, 'crea-nomi.py'), encoding='utf-8').read()) for c in cc.split()}
righe = lambda f: (r.strip() for r in open(os.path.join(D, f), encoding='utf-8') if r.strip() and r[0] != '#')
nz = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalnum())
def esiste(c, n):
    if (c, n) not in K: raise SystemExit(f'luogo inesistente: {c} | {n}')
M, NM, LV = {}, {}, {}
for r in righe('nomi-a-mano.txt'):
    c, x = r.split(': ', 1)
    for y in x.split(' | '): n, z = y.split(' > '); esiste(c, n); M[c, n] = z
for c, P in C.items():
    if c in ITA: continue
    for p in P:
        w = W.get(c + '|' + p['n'], {}); z = M.get((c, p['n'])); qui = w.get('km') is not None and w['km'] <= (5 if p['c'] == 'esc' else .7)
        if z == '-': z = p['n'] if qui else ''      # il nome usato nell'app è già quello locale
        if z is None and c in ASIA: continue        # nomi già presi da Wikipedia con crea-citta.py / luoghi-info.js
        if z is None:
            z = w.get('z', '') if qui else ''
            z = re.sub(r'\s*\(.*?\)', '', z).strip(); z = z[:1].upper() + z[1:]
        if z and nz(z) == nz(p['n']): z = p['n']
        if z: NM.setdefault(c, {})[p['n']] = z
# gruppi: nelle città aggiunte dopo si calcolano (livello dato + popolarità), poi valgono le scelte a mano
for c, P in C.items():
    if len(P) > 30 or c == 'datong': continue
    R = []
    for i, p in enumerate(P):
        w = W.get(c + '|' + p['n'], {}); q = w.get('n', 0) if w.get('km') is not None and w['km'] < .7 else 0
        R.append((p['t'] - math.log2(1 + (q or 9)) * .33 + i * .01 + (.5 if p['c'] == 'esc' else 0), p['n'], p['t']))
    R.sort(); N = len(R); T = [round(N * x) for x in (.28, .60, .84)]
    for i, (_, n, t) in enumerate(R): LV.setdefault(c, {})[n] = 1 + sum(i >= x for x in T)
for r in righe('livelli-a-mano.txt'):
    m = re.match(r'(\w+) ([1-4]): (.*)', r)
    for n in m[3].split(' | '): esiste(m[1], n); LV.setdefault(m[1], {})[n] = int(m[2])
J = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(QUI, 'nomi.js'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('// generato da crea-nomi-js.py: non modificare a mano\nconst NOMI={\n' + ',\n'.join(f'{k}:{J(v)}' for k, v in NM.items()) + '};\nconst LIV={\n' + ',\n'.join(f'{k}:{J(v)}' for k, v in LV.items()) + '};\nconst LINGUE=' + J(LING) + ';\nif (typeof module !== "undefined") module.exports = { NOMI, LIV, LINGUE };\n')
print('nomi locali', sum(map(len, NM.values())), '· gruppi', sum(map(len, LV.values())), '· byte', os.path.getsize(os.path.join(QUI, 'nomi.js')))
