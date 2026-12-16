// Elenca tutti i luoghi dell'app per crea-foto.py.   Uso: node scripts/elenco-luoghi.js > luoghi.json
const t = require('fs').readFileSync(__dirname + '/../www/index.html', 'utf8').replace(/\r/g, '');
const a = t.indexOf('const CITIES='), b = t.indexOf('/*FINE-LUOGHI-EXTRA*/');
const C = new Function(t.slice(a, b) + ';return CITIES')();
console.log(JSON.stringify(Object.keys(C).flatMap(k => C[k].p.map(p => ({ k, citta: C[k].n, n: p[0], lat: p[1], lon: p[2], c: p[3], t: p[8] || p[4] })))));
