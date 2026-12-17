// Ritocchi per la pagina inglese: punti in cui non basta tradurre le parole.
// prima = sul testo italiano, prima di tradurre (ogni pezzo deve esserci una volta sola); dopo = sul testo già inglese.
module.exports={prima:[
 ['<html lang="it"','<html lang="en"'],
 ['const artD=d=>(d===0?"la ":"il ")+DOW[d];','const artD=d=>DOW[d];'],
 ['const andL=a=>a.length>1?a.slice(0,-1).join(", ")+" e "+a[a.length-1]:a[0]||"";','const andL=a=>a.length>1?a.slice(0,-1).join(", ")+" and "+a[a.length-1]:a[0]||"";'],
 ['v.toFixed(1).replace(".",",")','v.toFixed(1)'],
 ['d.toFixed(1).replace(".",",")+" km"','d.toFixed(1)+" km"'],
 ['String(Math.abs(h)).replace(".",",")','String(Math.abs(h))'],
 ['String(x.eur??"").replace(".",",")','String(x.eur??"")'],
 ['accept-language=it&','accept-language=en&'],
 ['"voli da "+ps.city+" a "+s.city','"flights from "+ps.city+" to "+s.city'],
 ['"treno "+ps.city+" "+s.city+" orari"','"train "+ps.city+" to "+s.city+" timetable"'],
 ['cn=/^Cina$/.test','cn=/^China$/.test'],
 ['ci.em.replace(/^Emergenze /,"")','ci.em.replace(/^Emergencies /,"")'],
 ['/^Posizione /.test','/^Position /.test'],
 ['[String(nP),"luoghi"]','[String(nP),"places"]'],
 ['bl("Documenti",','bl("Documents (Italian passport)",'],
 ['bl("Vaccini",','bl("Vaccines (travelling from Italy)",'],
 ['h("Vaccini")','h("Vaccines (travelling from Italy)")'],
 ['"Documenti: "+P.n','"Documents for Italian passports: "+P.n'],
],dopo:[
 ['"it-IT"','"en-GB"'],
]};
