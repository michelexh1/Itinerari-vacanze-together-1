// Crea la pagina inglese (www/en.html) da quella italiana (www/index.html) con i dizionari in scripts/inglese/.
// Uso:  node --expose-internals scripts/lingua.js        crea la pagina; si ferma se manca una traduzione
//       node --expose-internals scripts/lingua.js manca  scrive le frasi senza traduzione in scripts/inglese/manca.txt
const fs=require('fs'),path=require('path'),R=path.join(__dirname,'..'),D=path.join(__dirname,'inglese');
const acorn=require('internal/deps/acorn/acorn/dist/acorn');
const SRC=fs.readFileSync(path.join(R,'www/index.html'),'utf8').replace(/\r\n/g,'\n');
// dizionari: una riga per frase,  italiano <TAB> inglese  ("=" resta uguale).  A capo scritto \n
const DIZ=new Map();for(const f of fs.readdirSync(D).filter(f=>f.endsWith('.tsv')).sort())fs.readFileSync(path.join(D,f),'utf8').split(/\r?\n/).forEach((l,n)=>{if(!l||l[0]==='#')return;const i=l.indexOf('\t');if(i<1)throw Error(f+' riga '+(n+1)+': manca il tabulatore');const a=l.slice(0,i).replace(/\\n/g,'\n'),b=l.slice(i+1).replace(/\\n/g,'\n');if(!b)throw Error(f+' riga '+(n+1)+': traduzione vuota');DIZ.set(a,b==='='?a:b)});
const PATCH=fs.existsSync(path.join(D,'modifiche.js'))?require(path.join(D,'modifiche.js')):{prima:[],dopo:[]};
const SOLOCHIAVI=new Set(['FOTO','NOMI','LIV','PREZZI','LINGUE','TZC','FAST','PROF']);
const CODICI=new Set(fs.existsSync(path.join(D,'codici.txt'))?fs.readFileSync(path.join(D,'codici.txt'),'utf8').split(/\r?\n/).filter(Boolean):[]);
const manca=new Map();let dove='';
const LET=/[A-Za-zÀ-ÿ]{2}/;
// testi che sono codice e non parole: si saltano
const codice=t=>!LET.test(t.replace(/\{\d+\}/g,''))||/^(https?:|data:|#|\.|@|\/|--|[MmLl]-?\d)/.test(t)&&!/\s[a-zà-ù]{3,} /.test(t)||/^[a-z][a-zA-Z0-9]*([-_.:][a-zA-Z0-9_]+)+$/.test(t);
function tr(t){const m=t.match(/^(\s*)([\s\S]*?)(\s*)$/),k=m[2];if(!k||codice(k))return t;
 if(/^\d+ [a-z]{3} \d{4}$/.test(k))return t; // data della versione: il mese si traduce più sotto
 if(CODICI.has(k)&&t===k)return t;if(DIZ.has(k))return m[1]+DIZ.get(k)+m[3];
 if(dove>641&&dove<4110&&/^[a-z]{2,5}$/.test(k))return t;if(!manca.has(k))manca.set(k,dove);return t}
// una frase può contenere HTML: si traducono i testi e gli attributi leggibili
const ATTR=/(\b(?:aria-label|title|placeholder|alt)=")([^"]*)(")/g;
function html(t){if(!/<\/?[a-zA-Z!]/.test(t)&&!/[a-z-]+="/.test(t))return tr(t);
 // pezzo che comincia o finisce a metà di un tag
 return t.replace(/<[^<>]*>|^[^<>]*">|<[^<>]*$|[^<>]+|[<>]/g,x=>{if(x[0]==='<'||/^[^<>]*">$/.test(x)||/="[^"]*"?$/.test(x)&&/[a-z-]+="/.test(x))return x.replace(ATTR,(m,a,b,c)=>a+tr(b)+c);return tr(x)})}
// elenchi con | e a capo, e chiavi "luogo>luogo"
const lista=t=>t.split(/(\||\n)/).map(x=>x==='|'||x==='\n'?x:tr(x)).join('');
function js(code,base){
 const ast=acorn.parse(code,{ecmaVersion:'latest',sourceType:'script',allowAwaitOutsideFunction:true});const ed=[];
 const riga=p=>base+code.slice(0,p).split('\n').length-1;
 const q=s=>JSON.stringify(s);
 const testo=(v)=>/^[^<>]+>[^<>]+$/.test(v)&&!/="/.test(v)?v.split('>').map(tr).join('>'):v[0]==='*'?'*'+tr(v.slice(1)):/\|/.test(v)&&!/</.test(v)?lista(v):html(v);
 function nodo(n,s,out){ // ritorna il codice tradotto di n
  if(n.type==='Literal'&&typeof n.value==='string'){const v=n.value,t=testo(v);return t===v?code.slice(n.start,n.end):q(t)}
  if(n.type==='TemplateLiteral'){let j='';n.quasis.forEach((x,i)=>{j+=x.value.raw;if(i<n.expressions.length)j+='\u0001'+i+'\u0002'});
   // i segnaposto si rinumerano dentro ogni frase: {0}, {1}...
   const E=n.expressions.map(e=>trad(e));
   const pezzo=x=>{const ids=[];const k=x.replace(/\u0001(\d+)\u0002/g,(m,i)=>{ids.push(i);return'{'+(ids.length-1)+'}'});const y=(/\n/.test(k)&&/\|/.test(k)?lista:tr)(k);return y.replace(/\{(\d+)\}/g,(m,i)=>ids[i]!=null?'\u0001'+ids[i]+'\u0002':m)};
   let t;if(/<\/?[a-zA-Z!]/.test(j)||/[a-z-]+="/.test(j))t=j.replace(/<(?:[^<>"]|"[^"]*")*>|^[^<>]*">|<[^<>]*$|[^<>]+|[<>]/g,x=>{if(x[0]==='<'||/^[^<>]*">$/.test(x)||/^\s*[a-z-]+="[^"]*"?/.test(x))return x.replace(ATTR,(m,a,b,c)=>a+pezzo(b)+c);return pezzo(x)});else t=pezzo(j);
   return'`'+t.replace(/\u0001(\d+)\u0002/g,(m,i)=>'${'+E[i]+'}')+'`'}
  return null}
 function trad(n){const E=[];visita(n,E,n);let s=code.slice(n.start,n.end);E.sort((a,b)=>b[0]-a[0]).forEach(([a,b,t])=>{s=s.slice(0,a-n.start)+t+s.slice(b-n.start)});return s}
 function chiavi(n,E){if(n.type!=='ObjectExpression')return;for(const p of n.properties){if(p.type!=='Property')continue;const k=p.key.type==='Identifier'?p.key.name:p.key.value;if(DIZ.has(k)&&DIZ.get(k)!==k)E.push([p.key.start,p.key.end,q(DIZ.get(k))]);chiavi(p.value,E)}}
 function visita(n,E,root){if(!n||typeof n.type!=='string')return;dove=riga(n.start);
  if(n.type==='Literal'||n.type==='TemplateLiteral'){const t=nodo(n);if(t!=null)E.push([n.start,n.end,t]);return}
  if(n.type==='TaggedTemplateExpression')return;
  if(n.type==='VariableDeclarator'&&n.init&&SOLOCHIAVI.has(n.id.name)){chiavi(n.init,E);return}
  if(n.type==='Property'&&!n.computed&&n.key.type==='Identifier'&&/^[A-ZÀ-Ý]/.test(n.key.name)&&!n.shorthand&&DIZ.has(n.key.name)&&DIZ.get(n.key.name)!==n.key.name)E.push([n.key.start,n.key.end,q(DIZ.get(n.key.name))]);
  for(const k in n){if(k==='type'||k==='start'||k==='end')continue;const v=n[k];if(Array.isArray(v))v.forEach(x=>x&&visita(x,E,root));else if(v&&typeof v.type==='string')visita(v,E,root)}}
 return trad(ast)}
let pag=SRC;for(const[a,b]of PATCH.prima){const n=pag.split(a).length-1;if(n!==1)throw Error('modifica «'+a.slice(0,70)+'» trovata '+n+' volte');pag=pag.replace(a,()=>b)}
let out='',p=0;const re=/<style[\s\S]*?<\/style>|<script[^>]*>([\s\S]*?)<\/script>/g;let m;
const riga=i=>pag.slice(0,i).split('\n').length;
const corpo=(t,i)=>{dove=riga(i);return t.replace(/<!--[\s\S]*?-->|<(?:[^<>"]|"[^"]*")*>|[^<>]+/g,x=>x[0]==='<'?x.replace(ATTR,(m,a,b,c)=>a+tr(b)+c):tr(x))};
while(m=re.exec(pag)){out+=corpo(pag.slice(p,m.index),p);if(m[1]){const i=m.index+m[0].indexOf('>')+1;out+=pag.slice(m.index,i)+js(m[1],riga(i))+'</script>'}else out+=m[0];p=m.index+m[0].length}
out+=corpo(pag.slice(p),p);
for(const[a,b]of PATCH.dopo){const n=out.split(a).length-1;if(n<1)throw Error('modifica finale «'+a.slice(0,70)+'» non trovata');out=out.split(a).join(b)}
// nomi italiani nei viaggi salvati -> nomi inglesi (paesi e titoli proposti)
const PAE=SRC.slice(SRC.indexOf('const PAESI=`')+13);const ALTRI={};PAE.slice(0,PAE.indexOf('`')).split('\n').forEach(r=>{const a=r.split('|')[0],b=DIZ.get(a);if(b&&b!==a)ALTRI[a]=b});
const metti=(k,o)=>{const r=new RegExp('/\\*'+k+'\\*/[^]*?/\\*FINE-'+k+'\\*/');if(!r.test(out))throw Error('segnaposto '+k+' non trovato');out=out.replace(r,()=>JSON.stringify(o))};
const MESI={gen:'Jan',mag:'May',giu:'Jun',lug:'Jul',ago:'Aug',set:'Sep',ott:'Oct',dic:'Dec',feb:'Feb',mar:'Mar',apr:'Apr',nov:'Nov'};out=out.replace(/(\/\*VER\*\/[^/]*?"d": "\d+ )([a-z]{3})/,(m,a,b)=>a+MESI[b]);
metti('ALTRI',ALTRI);metti('NOMIV',Object.fromEntries(['Il mio viaggio','Roma e Firenze'].map(x=>[x,DIZ.get(x)])));
if(process.argv[2]==='manca'){fs.writeFileSync(path.join(D,'manca.txt'),[...manca].map(([k,l])=>l+'\t'+k.replace(/\n/g,'\\n')).join('\n'));console.log('frasi senza traduzione:',manca.size)}
else if(manca.size){console.error('TRADUZIONE INGLESE: mancano '+manca.size+' frasi, per esempio:\n'+[...manca].slice(0,15).map(([k,l])=>l+': '+k).join('\n')+'\nAggiungile in scripts/inglese/ (elenco completo: node --expose-internals scripts/lingua.js manca)');process.exit(1)}
else{fs.writeFileSync(path.join(R,'www/en.html'),out);console.log('Inglese: www/en.html,',DIZ.size,'frasi')}
