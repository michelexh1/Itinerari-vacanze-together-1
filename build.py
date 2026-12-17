# Crea/aggiorna tutte le versioni di Itinerari di viaggio partendo dalla cartella www/:
#   - "Itinerari di viaggio - da regalare.zip"  (PC: INSTALLA.bat + app)
#   - "Versione Android"  (cartella app + GUIDA + zip, app web installabile)
#   - "Versione iPhone"   (cartella app + GUIDA + zip, app web installabile)
# L'app per il Google Play Store si crea a parte con  crea-app.ps1
# Uso:  python build.py
import os, shutil, time, zipfile, json

ROOT = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(ROOT, 'www')
PC = os.path.join(ROOT, 'pc')
NAME = 'Itinerari di viaggio'
PC_ONLY = {'icon.ico'}                      # serve solo al collegamento di Windows
PHONE_ONLY = {'sw.js', 'manifest.webmanifest'}
SKIP = lambda f: f.endswith('.bak')

# 0) luoghi aggiuntivi: da scripts/luoghi-extra.js dentro www/index.html (tra i segnaposto)
import re
_ip = os.path.join(APP, 'index.html'); _h = open(_ip, encoding='utf-8').read()
_x = open(os.path.join(ROOT, 'scripts', 'luoghi-extra.js'), encoding='utf-8').read()
_x = _x[_x.index('const MORE='):_x.index('if (typeof module')].strip()
_i = open(os.path.join(ROOT, 'scripts', 'luoghi-info.js'), encoding='utf-8').read()
_i = _i[_i.index('const INFO='):_i.index('if (typeof module')].strip()
def _js(f, start):
    t = open(os.path.join(ROOT, 'scripts', f), encoding='utf-8').read()
    return t[t.index(start):t.index('if (typeof module')].strip()
_i = _i + '\n' + _js('prezzi.js', 'const PREZZI=') + '\n' + _js('citta-info.js', 'const CINFO=') + '\n' + _js('citta-nuove.js', 'const PIU=') + '\n' + _js('foto.js', 'const FOTO=') + '\n' + _js('nomi.js', 'const NOMI=') + '\n' + open(os.path.join(ROOT, 'scripts', 'ambasciate.js'), encoding='utf-8').read() + '\n' + _js('consigli.js', 'const CONSD=') + '\n' + _js('giorni.js', 'const GIORNI=')
_block = ('/*LUOGHI-EXTRA*/\n' + _x + '\n' + _i +
          '\nfor(const k in MORE)if(CITIES[k])CITIES[k].p.push(...MORE[k]);\nObject.assign(CITIES,NUOVE);\nfor(const k in PIU.agg)CITIES[k].p.push(...PIU.agg[k]);Object.assign(CITIES,PIU.citta);Object.assign(CINFO,PIU.cinfo);for(const k in AMB)if(CINFO[k])CINFO[k].it=AMB[k];\nfor(const[A,B]of[[INFO,PIU.info],[PREZZI,PIU.prezzi]])for(const k in B)A[k]={...A[k],...B[k]};\nfor(const k in NOMI){const I=INFO[k]=INFO[k]||{};for(const n in NOMI[k])I[n]={...I[n],z:NOMI[k][n]}}\nfor(const k in LIV)CITIES[k].p.forEach(r=>{const t=LIV[k][r[0]];if(t){r[8]=r[4];r[4]=t}});\n/*FINE-LUOGHI-EXTRA*/')
_h, n = re.subn(r'/\*LUOGHI-EXTRA\*/[\s\S]*?/\*FINE-LUOGHI-EXTRA\*/', lambda m: _block, _h)
if n != 1: raise SystemExit('Segnaposto dei luoghi non trovato in www/index.html')
open(_ip, 'w', encoding='utf-8').write(_h)

# 0b) numero di versione: si cambia in VERSIONE.txt (es. 1.2); qui finisce nell'app e nell'app Android
_ver = open(os.path.join(ROOT, 'VERSIONE.txt'), encoding='utf-8').read().strip()
_mesi = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic']
_t = time.localtime(); _data = f"{_t.tm_mday} {_mesi[_t.tm_mon-1]} {_t.tm_year}"
_h = open(_ip, encoding='utf-8').read()
_h, n = re.subn(r'/\*VER\*/[^/]*/\*FINE-VER\*/', lambda m: '/*VER*/' + json.dumps({'v': _ver, 'd': _data}) + '/*FINE-VER*/', _h)
if n != 1: raise SystemExit('Segnaposto della versione non trovato in www/index.html')
open(_ip, 'w', encoding='utf-8').write(_h)
_g = os.path.join(ROOT, 'android', 'app', 'build.gradle')
if os.path.exists(_g):
    _gt = open(_g, encoding='utf-8').read()
    _ma, _mi = (_ver.split('.') + ['0'])[:2]
    _gt = re.sub(r'versionName "[^"]*"', f'versionName "{_ver}"', _gt)
    _gt = re.sub(r'versionCode \d+', f'versionCode {int(_ma) * 100 + int(_mi)}', _gt)
    open(_g, 'w', encoding='utf-8').write(_gt)
print('Versione', _ver, '·', _data)

# 0c) pagina inglese: www/en.html dai dizionari in scripts/inglese/ (si ferma se manca una traduzione)
import subprocess
if subprocess.run(['node', '--expose-internals', os.path.join(ROOT, 'scripts', 'lingua.js')]).returncode: raise SystemExit('Versione inglese non creata')

# 1) sw.js: elenco dei file da tenere offline + versione nuova (così i telefoni scaricano l'aggiornamento)
version = time.strftime('%Y%m%d-%H%M%S')
files = sorted(f for f in os.listdir(APP) if f not in PC_ONLY and f != 'sw.js' and not SKIP(f))
sw = f"""// generato da build.py: non modificare a mano
const V = 'itin-{version}';
const FILES = {json.dumps(['./'] + files, indent=0)};
self.addEventListener('install', e => {{ e.waitUntil(caches.open(V).then(c => c.addAll(FILES))); self.skipWaiting(); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.match(e.request, {{ ignoreSearch: true }}).then(r => r || fetch(e.request)));
}});
"""
open(os.path.join(APP, 'sw.js'), 'w', encoding='utf-8').write(sw)

GUIDE_PUBLISH = """COME METTERLA ONLINE (una volta sola, gratis)
Sul telefono l'app si installa da un indirizzo internet, non da un file.
Basta pubblicarla UNA volta: lo stesso indirizzo va bene sia per Android sia per iPhone.

1. Dal PC vai su  https://app.netlify.com/drop  e crea un account gratuito
   (puoi entrare con Google). Senza account il sito viene cancellato dopo poco.
2. Trascina la cartella "app" (quella dentro questa cartella) nel riquadro della pagina.
3. Dopo pochi secondi Netlify ti da' un indirizzo tipo https://nome-a-caso.netlify.app
   Nelle impostazioni del sito (Site configuration > Change site name) puoi
   cambiarlo, per esempio in https://itinerari-di-viaggio.netlify.app
4. Quello e' il link da mandare a chi vuole l'app.

AGGIORNAMENTI
Quando c'e' una versione nuova: apri il sito su Netlify > Deploys e trascina di
nuovo la cartella "app". Chi ha gia' l'app la riceve aggiornata da sola: a volte
bisogna chiuderla e riaprirla un paio di volte.
"""
GUIDE_NOTES = """
DA SAPERE
- E' gratis e non passa dagli store: nessuna licenza, nessun costo.
- Funziona anche senza internet (tranne le foto, le strade sulla mappa del PDF, Google Maps e i caratteri grafici).
- I viaggi salvati e i biglietti caricati restano sul telefono: tieni gli originali nella tua email.
- "Scarica PDF" crea l'itinerario da stampare o mandare su WhatsApp.
"""
GUIDES = {
    'Versione Android': ('Android', """ITINERARI DI VIAGGIO PER ANDROID
================================

""" + GUIDE_PUBLISH + """
COME SI INSTALLA SU ANDROID
1. Apri il link con Google Chrome.
2. Premi il menu (i tre puntini in alto a destra) > "Installa app"
   (oppure "Aggiungi a schermata Home").
3. Conferma: l'icona di Itinerari di viaggio compare tra le app.
4. Aprila dall'icona: si apre a schermo intero, come un'app normale.

GOOGLE PLAY STORE
C'e' anche la versione da pubblicare sul Play Store: vedi GUIDA-PLAY-STORE.md
nella cartella del progetto.
""" + GUIDE_NOTES),
    'Versione iPhone': ('iPhone', """ITINERARI DI VIAGGIO PER IPHONE
===============================

""" + GUIDE_PUBLISH + """
COME SI INSTALLA SU IPHONE (senza App Store e senza licenza)
1. Apri il link con Safari.
2. Premi il tasto Condividi (il quadrato con la freccia verso l'alto).
3. Scorri e scegli "Aggiungi alla schermata Home", poi "Aggiungi".
4. Aprila dall'icona sulla schermata Home: si apre a schermo intero, come un'app normale.
- Se il PDF si apre in anteprima, premi Condividi > "Salva in File" o mandalo su WhatsApp.
""" + GUIDE_NOTES),
}

def make_zip(path, entries):
    if os.path.exists(path): os.remove(path)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for src, arc in entries: z.write(src, arc)

# 2) versioni telefono
for folder, (short, guide) in GUIDES.items():
    dst = os.path.join(ROOT, folder); os.makedirs(dst, exist_ok=True)
    shutil.rmtree(os.path.join(dst, 'app'), ignore_errors=True)
    shutil.copytree(APP, os.path.join(dst, 'app'), ignore=lambda d, names: [n for n in names if n in PC_ONLY or SKIP(n)])
    # sul telefono il manifest va scritto nella pagina (sul PC, aprendo il file, darebbe errore)
    for pag in ('index.html', 'en.html'):
        ip = os.path.join(dst, 'app', pag); h = open(ip, encoding='utf-8').read()
        if 'rel="manifest"' not in h: h = h.replace('<link rel="apple-touch-icon"', '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon"', 1)
        open(ip, 'w', encoding='utf-8').write(h)
    open(os.path.join(dst, 'GUIDA.txt'), 'w', encoding='utf-8-sig', newline='\r\n').write(guide)
    entries = [(os.path.join(dst, 'GUIDA.txt'), f'{NAME}/GUIDA.txt')]
    entries += [(os.path.join(dst, 'app', f), f'{NAME}/app/' + f) for f in sorted(os.listdir(os.path.join(dst, 'app')))]
    make_zip(os.path.join(dst, f'{NAME} - {short}.zip'), entries)
    print(folder, '->', len(entries), 'file')

# 3) versione PC
pc = ['INSTALLA.bat', 'DISINSTALLA.bat', 'LEGGIMI.txt', 'installa.ps1', 'disinstalla.ps1']
entries = [(os.path.join(PC, f), f'{NAME}/' + f) for f in pc]
entries += [(os.path.join(APP, f), f'{NAME}/app/' + f) for f in sorted(os.listdir(APP)) if f not in PHONE_ONLY and not SKIP(f)]
make_zip(os.path.join(ROOT, f'{NAME} - da regalare.zip'), entries)
print('PC ->', len(entries), 'file · versione', version)
