# Recapiti delle sedi italiane all'estero, dalle schede ufficiali della Farnesina:
#   https://www.viaggiaresicuri.it/schede_paese/pdf/<ISO3>_contactDetails.pdf
# Scrive scripts/ambasciate.js (usato da build.py). Uso:  python scripts/ambasciate.py
# città | nome | nome locale | indirizzo | telefono | cellulare per emergenze
import json, os
DATA = 'dicembre 2026'
T = '''
parigi|Consolato Generale d'Italia a Parigi||5 Boulevard Emile Augier, 75016 Paris|+33 1 44 30 47 00|+33 6 07 22 72 56
londra|Consolato Generale d'Italia a Londra||Harp House, 83-86 Farringdon Street, London EC4A 4BL|+44 20 7936 5900|+44 7850 752895
edimburgo|Consolato Generale d'Italia a Edimburgo||20-22 East London Street, Edinburgh EH7 4BQ|+44 131 226 3631|+44 7713 159591
barcellona,valencia,maiorca|Consolato Generale d'Italia a Barcellona||Calle Aribau 185, 08021 Barcelona|+34 93 033 8000|+34 659 790266
madrid,siviglia,granada|Consolato Generale d'Italia a Madrid||Calle Agustín de Betancourt 3, 28003 Madrid|+34 646 437890|+34 629 842287
newyork|Consolato Generale d'Italia a New York||690 Park Avenue, New York, NY 10065|+1 212 737 9100|+1 917 294 9881
losangeles,lasvegas|Consolato Generale d'Italia a Los Angeles||12424 Wilshire Blvd, Suite 1400, Los Angeles, CA 90025|+1 310 820 0622|+1 310 433 5422
lasvegas|Consolato Onorario a Las Vegas||1700 Pavilion Center Drive, Suite 500, Las Vegas, NV 89135|+1 702 862 8300|
sanfrancisco|Consolato Generale d'Italia a San Francisco||2590 Webster Street, San Francisco, CA 94115|+1 415 292 9200|+1 415 999 0094
miami|Consolato Generale d'Italia a Miami||4000 Ponce de León Blvd, Suite 590, Coral Gables, FL 33146|+1 305 374 6322|+1 305 753 0532
chicago|Consolato Generale d'Italia a Chicago||500 North Michigan Avenue, Suite 1850, Chicago, IL 60611|+1 312 467 1550|+1 312 909 0304
washington|Ambasciata d'Italia a Washington||3000 Whitehaven Street NW, Washington, DC 20008|+1 202 612 4400|+1 202 257 3753
amsterdam|Ambasciata d'Italia all'Aia||Parkstraat 28, 2514 JK Den Haag|+31 70 302 1030|+31 65 154 1399
istanbul|Consolato Generale d'Italia a Istanbul||Tom Tom Kaptan Sokak 5, Beyoğlu, Istanbul|+90 212 243 1024|+90 555 458 5844
praga|Ambasciata d'Italia a Praga||Nerudova 20, 118 00 Praha 1|+420 233 080 111|+420 603 517770
lisbona,porto|Ambasciata d'Italia a Lisbona, ufficio consolare||Calçada Conde Pombeiro 24, 1150-100 Lisboa|+351 21 351 5320|+351 919 523500
porto|Consolato Onorario a Porto||Rua da Restauração 409, 4050-506 Porto|+351 226 006 546|
berlino|Ambasciata d'Italia a Berlino, ufficio consolare||Hildebrandstraße 1, 10785 Berlin|+49 30 254400|+49 173 6262965
monaco|Consolato Generale d'Italia a Monaco di Baviera||Möhlstraße 3, 81675 München|+49 89 4180030|
vienna,salisburgo|Ambasciata d'Italia a Vienna, ufficio consolare||Ungargasse 43, 1030 Wien|+43 1 7135671|+43 676 7084884
salisburgo|Consolato Onorario a Salisburgo||Rupertgasse 24, 5020 Salzburg|+43 662 24 31 05|
zurigo|Consolato Generale d'Italia a Zurigo||Tödistrasse 65, 8002 Zürich|+41 44 286 6111|+41 79 675 3271
bruxelles,bruges|Consolato Generale d'Italia a Bruxelles||Rue de Livourne 38, 1000 Bruxelles|+32 2 543 15 50|+32 477 278680
copenaghen|Ambasciata d'Italia a Copenaghen, ufficio consolare||Østergade 24B, 1100 København K|+45 39 18 34 44|+45 21 80 40 69
stoccolma|Ambasciata d'Italia a Stoccolma, ufficio consolare||Djurgårdsvägen 176, 115 21 Stockholm|+46 8 5456 7100|+46 70 317 7132
dublino|Ambasciata d'Italia a Dublino||63-65 Northumberland Road, Ballsbridge, Dublin 4|+353 1 660 1744|+353 87 238 6802
nizza|Consolato Generale d'Italia a Nizza||72 Boulevard Gambetta, 06048 Nice|+33 4 92 14 40 90|+33 6 03 69 03 57
atene,santorini|Ambasciata d'Italia ad Atene, ufficio consolare||Patriarchou Ioakim 38, Kolonaki, 106 75 Athina|+30 210 953 8180|+30 693 745 3142
santorini|Consolato Onorario a Santorini||Mitropoleos Street, Thira (presso Travel To Greece)|+30 228 602 3012|+30 698 022 5751
budapest|Ambasciata d'Italia a Budapest||Stefánia út 95, 1143 Budapest|+36 1 460 6200|+36 30 952 3053
cracovia|Ambasciata d'Italia a Varsavia||Plac Dąbrowskiego 6, 00-055 Warszawa|+48 22 826 3471|+48 605 322772
cracovia|Consolato Onorario a Cracovia||Rynek Główny 12, 31-042 Kraków|+48 12 617 02 08|
dubrovnik|Ambasciata d'Italia a Zagabria||Radnička cesta 50, 10000 Zagreb|+385 1 48 46 386|+385 98 417660
dubrovnik|Consolato Onorario a Dubrovnik||Liechtensteinov put 3 (hotel Rixos Libertas), 20000 Dubrovnik|+385 20 200262|+385 98 941 4654
malta|Ambasciata d'Italia a La Valletta||5 Vilhena Street, Floriana FRN1040|+356 2248 9800|+356 9942 1506
reykjavik|Ambasciata d'Italia a Oslo (segue anche l'Islanda)||Inkognitogata 7, 0258 Oslo|+47 23 08 49 00|+47 92 42 42 70
reykjavik|Consolato Onorario a Reykjavik||Suðurlandsbraut 6, Reykjavík|+354 698 1223|
tokyo|Ambasciata d'Italia a Tokyo|在日イタリア大使館|2-5-4 Mita, Minato-ku, Tokyo|+81 3 3453 5291|+81 90 3908 1006
osaka,kyoto|Consolato Generale d'Italia a Osaka|在大阪イタリア総領事館|Nakanoshima Festival Tower 17F, 2-3-18 Nakanoshima, Kita-ku, Osaka|+81 6 4706 5820|+81 90 3350 1561
seul|Ambasciata d'Italia a Seul|주한 이탈리아 대사관|Ilshin Building, 3° piano, 98 Hannam-daero, Yongsan-gu|+82 2 750 0200|+82 10 2242 0491
pechino,datong|Ambasciata d'Italia a Pechino|意大利大使馆|北京市朝阳区三里屯东二街2号 · San Li Tun Dong Er Jie 2|+86 10 8532 7600|+86 139 0103 2957
shanghai|Consolato Generale d'Italia a Shanghai|意大利驻上海总领事馆|The Center, 19° piano, 989 Chang Le Road|+86 21 6596 5900|+86 139 0199 3054
hongkong|Consolato Generale d'Italia a Hong Kong|意大利駐香港總領事館|Central Plaza, Suite 3201, 18 Harbour Road, Wanchai|+852 2522 0033|+852 9131 5535
taipei|Ufficio Italiano a Taipei (aiuta anche i turisti)|義大利經濟貿易文化推廣辦事處|International Trade Building, 18° piano, 333 Keelung Road Sec. 1|+886 2 2345 0320|+886 921 226046
bangkok|Ambasciata d'Italia a Bangkok|สถานเอกอัครราชทูตอิตาลี|CRC Tower, All Seasons Place, 87 Wireless Road (uffici consolari al 27° piano)|+66 2 250 4970|+66 81 825 6103
singapore|Ambasciata d'Italia a Singapore||9 Raffles Place, #33-01 Republic Plaza, 048919|+65 6250 6022|+65 9062 9004
kualalumpur|Ambasciata d'Italia a Kuala Lumpur||7 Jalan Penggawa, Taman U Thant, 55000 Kuala Lumpur|+60 3 4256 5122|+60 12 382 1200
hanoi|Ambasciata d'Italia a Hanoi|Đại sứ quán Ý|9 Lê Phụng Hiểu, Hà Nội|+84 24 3825 6256|+84 903 430950
bali|Ambasciata d'Italia a Giacarta||Jalan Diponegoro 45, Menteng, Jakarta 10310|+62 21 319 37445|+62 815 181 1344
bali|Consolato Onorario a Bali||Jl. Padatkarya GSM Kauh 12, Pering, Gianyar 80581|+62 851 2694 6068|
dubai|Consolato Generale d'Italia a Dubai||World Trade Centre, Dubai|+971 4 331 4167|+971 50 656 3375
cairo|Ambasciata d'Italia al Cairo, ufficio consolare|السفارة الإيطالية بالقاهرة|Nile City Towers, torre sud, 7° piano, 2005 Corniche El Nil|+20 2 2461 9680|+20 100 669 0079
marrakech|Ambasciata d'Italia a Rabat||2 Zankat Idriss Al Azhar, Quartier Hassan, Rabat|+212 537 21 97 30|+212 661 221324
marrakech|Vice Consolato Onorario a Marrakech||2 Rue Ibn Aicha, 4° piano, interno 16, Gueliz|+212 524 420276|
cittadelmessico|Ambasciata d'Italia a Città del Messico||Av. de las Palmas 1994, Lomas de Chapultepec, 11000 CDMX|+52 55 5596 3655|+52 55 5437 2596
rio|Consolato Generale d'Italia a Rio de Janeiro||Avenida Presidente Antônio Carlos 40, 7° piano|+55 21 3534 1315|+55 21 9 8119 5631
buenosaires|Consolato Generale d'Italia a Buenos Aires||Reconquista 572, Buenos Aires|+54 11 4114 4800|+54 9 11 4530 5629
avana|Ambasciata d'Italia all'Avana||5ta Avenida 402, esquina 4, Miramar|+53 7204 5615|+53 5280 5417
sydney|Consolato Generale d'Italia a Sydney||Level 19, 44 Market Street, Sydney NSW 2000|+61 2 9392 7900|+61 410 308 768
'''
A = {}
for r in T.strip().split('\n'):
    c, n, z, i, t, e = r.split('|')
    for k in c.split(','): A.setdefault(k, []).append([n, z, i, t, e])
if __name__ == '__main__':
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ambasciate.js')
    open(p, 'w', encoding='utf-8', newline='').write('const AMB=' + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + f',AMBD="{DATA}";')
    print(len(A), 'città')
