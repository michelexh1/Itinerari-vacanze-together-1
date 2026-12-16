/* Giorni consigliati a ritmo normale (8 ore al giorno, pranzo compreso, voli e arrivi esclusi).
   Metodo: visite + spostamenti dei luoghi imperdibili e molto visitati = minimo; con una parte di quelli di nicchia = massimo.
   Controllo: il giro «Comodo» nato da un viaggio vero ha 8 giorni a Pechino e 4 a Datong.
   città|minimo|massimo|giorni in più|per quali gite|già compreso nei giorni */
const GIORNI=Object.fromEntries(`roma|5|6|1|Tivoli o Ostia Antica
parigi|6|7|1|Versailles
londra|6|8|1|Windsor o Stonehenge
barcellona|5|6|1|Montserrat o Girona
newyork|6|9||
firenze|3|4|1|il Chianti o San Gimignano
venezia|3|4|||Comprese Murano e Burano.
amsterdam|3|4|1|Volendam e Zaanse Schans
istanbul|5|7|1|le Isole dei Principi
praga|3|4|1|Český Krumlov o Kutná Hora
madrid|3|5|1|Toledo o Segovia
lisbona|4|5|1|Sintra e Cascais
milano|3|4|1|il lago di Como
berlino|4|6|1|Potsdam
vienna|5|6|1|Bratislava o la valle della Wachau
napoli|3|5|2|Pompei e Capri o la Costiera
tokyo|5|7|2|Hakone e Nikko o Kamakura
kyoto|4|5|1|Nara
seul|5|6|1|la zona di confine DMZ o Suwon
pechino|7|9|||Compresi un giorno per la Grande Muraglia e uno per il parco Universal.
shanghai|4|5|2|Suzhou e Hangzhou
hongkong|4|5|1|Macao|Compreso il Big Buddha.
bangkok|5|6|1|Ayutthaya
singapore|5|6|||Compresi Sentosa e lo zoo.
dubai|5|6|1|Abu Dhabi
datong|3|4|||Compreso un giorno per il Tempio Sospeso.
torino|3|4|1|la Sacra di San Michele|Compresa la Reggia di Venaria.
bologna|2|3|1|Ravenna o Modena
verona|2|2|1|il lago di Garda
genova|2|3|1|Portofino e Camogli
cinqueterre|3|4||
pisa|1|2|1|Lucca
siena|2|2|2|San Gimignano e la Val d'Orcia
bari|1|2|2|Alberobello, Polignano e Ostuni
matera|2|2||
lecce|2|3|2|Otranto, Gallipoli e le spiagge
palermo|3|4|1|Monreale e Cefalù
catania|2|2|2|l'Etna e Taormina
siracusa|2|2|1|Noto e Marzamemi
trieste|3|3|1|Aquileia
siviglia|3|3|1|Cordova
granada|2|3||
valencia|3|4|1|l'Albufera
maiorca|5|7|||Compresi i giorni di mare in giro per l'isola.
porto|2|3|1|la valle del Douro
atene|3|4|1|Capo Sunio o Delfi
santorini|4|5||
budapest|3|4||
cracovia|2|3|2|Auschwitz e le miniere di sale
monaco|4|5|1|il castello di Neuschwanstein
salisburgo|2|3|1|Hallstatt
zurigo|3|4|1|Lucerna
bruxelles|2|3|1|Gand o Anversa
bruges|2|2||
copenaghen|3|4|1|Kronborg o Malmö
stoccolma|4|5|||Compresi Drottningholm e l'arcipelago.
dublino|3|4|1|le Scogliere di Moher
edimburgo|3|4|1|Loch Ness e le Highlands
nizza|3|3|2|Monaco, Antibes e Cannes
dubrovnik|3|3|1|la Baia di Cattaro o le isole Elafiti
malta|6|7|||Comprese Gozo e Comino.
reykjavik|3|4|2|il Circolo d'Oro e la costa sud
osaka|3|4|2|Himeji e Nara
taipei|3|4|1|Jiufen e Shifen
hanoi|2|3|2|la Baia di Ha Long e Ninh Binh
bali|6|9|||Compresi i templi e le gite in giro per l'isola.
kualalumpur|3|3|1|Malacca
marrakech|2|3|1|Essaouira o le cascate di Ouzoud
cairo|4|5|1|Alessandria|Compresa Saqqara.
losangeles|5|6|1|Disneyland|Compresi gli Universal Studios.
sanfrancisco|4|5||
lasvegas|3|4|1|il Grand Canyon
miami|4|5|1|le Everglades o Key West
chicago|4|5||
washington|4|5||
cittadelmessico|5|6|||Compresa Teotihuacán.
rio|5|6|1|Petrópolis
buenosaires|3|4|1|Colonia del Sacramento
avana|3|4|2|Viñales e Varadero
sydney|5|6|1|le Blue Mountains`.split("\n").map(r=>{const x=r.split("|");return[x[0],[+x[1],+x[2],+x[3]||0,x[4]||"",x[5]||""]]}));
if (typeof module !== "undefined") module.exports = { GIORNI };
