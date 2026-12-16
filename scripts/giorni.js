/* Giorni consigliati per città a ritmo normale: città|minimo|massimo|giorni in più|per quali gite */
const GIORNI=Object.fromEntries(`roma|3|5|1|Tivoli o Ostia Antica
parigi|4|5|1|Versailles
londra|4|6|1|Windsor o Stonehenge
barcellona|3|4|1|Montserrat o Girona
newyork|5|7||
firenze|2|3|1|il Chianti e San Gimignano
venezia|2|3|1|Murano, Burano e Torcello
amsterdam|3|4|1|Zaanse Schans e Haarlem
istanbul|3|5|1|le Isole dei Principi
praga|3|4|1|Český Krumlov o Kutná Hora
madrid|3|4|1|Toledo o Segovia
lisbona|3|4|1|Sintra e Cascais
milano|2|3|1|il lago di Como
berlino|3|5|1|Potsdam
vienna|3|4|1|Bratislava o la valle della Wachau
napoli|2|3|2|Pompei e Capri o la Costiera
tokyo|5|7|2|Hakone e Nikko o Kamakura
kyoto|3|4|1|Nara
seul|4|5|1|la zona di confine DMZ o Suwon
pechino|4|6|1|la Grande Muraglia
shanghai|3|4|2|Suzhou e Hangzhou
hongkong|3|4|1|Macao
bangkok|3|4|1|Ayutthaya
singapore|3|4||
dubai|3|5|1|Abu Dhabi
datong|2|3||
torino|2|3|1|Venaria e la Sacra di San Michele
bologna|1|2|1|Ravenna o Modena
verona|1|2|1|il lago di Garda
genova|2|3|1|Portofino e Camogli
cinqueterre|2|3||
pisa|1|1|1|Lucca
siena|1|2|1|la Val d'Orcia
bari|1|2|2|Alberobello, Polignano e Ostuni
matera|1|2||
lecce|1|2|2|Otranto, Gallipoli e le spiagge
palermo|2|3|1|Monreale e Cefalù
catania|1|2|2|l'Etna e Taormina
siracusa|1|2|1|Noto e Marzamemi
trieste|2|2|1|Aquileia e la Grotta Gigante
siviglia|2|3|1|Cordova
granada|2|2||
valencia|2|3|1|l'Albufera
maiorca|5|7||
porto|2|3|1|la valle del Douro
atene|2|3|1|Capo Sunio o Delfi
santorini|2|4||
budapest|3|4||
cracovia|2|3|1|Auschwitz e le miniere di sale
monaco|2|3|1|il castello di Neuschwanstein
salisburgo|1|2|1|Hallstatt
zurigo|1|2|1|Lucerna
bruxelles|1|2|1|Gand o Anversa
bruges|1|2||
copenaghen|2|3|1|Kronborg o Malmö
stoccolma|2|4||
dublino|2|3|1|le Scogliere di Moher
edimburgo|2|3|1|Loch Ness e le Highlands
nizza|2|3|2|Monaco, Antibes e Cannes
dubrovnik|2|3|1|la Baia di Cattaro o le isole Elafiti
malta|4|6||
reykjavik|1|2|2|il Circolo d'Oro e la costa sud
osaka|2|3|1|Himeji o Nara
taipei|3|4|1|Jiufen e Shifen
hanoi|2|3|2|la Baia di Ha Long e Ninh Binh
bali|6|9||
kualalumpur|2|3|1|Malacca
marrakech|2|4|1|Essaouira o le cascate di Ouzoud
cairo|3|4|1|Alessandria
losangeles|3|4|1|Disneyland
sanfrancisco|3|4||
lasvegas|2|3|1|il Grand Canyon
miami|3|4|1|le Everglades o Key West
chicago|3|4||
washington|3|4||
cittadelmessico|3|5|1|Teotihuacán
rio|3|5|1|Petrópolis
buenosaires|3|4|1|Colonia del Sacramento
avana|3|4|2|Viñales e Varadero
sydney|3|5|1|le Blue Mountains`.split("\n").map(r=>{const x=r.split("|");return[x[0],[+x[1],+x[2],+x[3]||0,x[4]||""]]}));
if (typeof module !== "undefined") module.exports = { GIORNI };
