# Itinerari di viaggio

App che crea itinerari di viaggio giorno per giorno: luoghi da vedere, mappe, orari, prezzi indicativi, PDF da stampare ed Excel.

## Scaricare l'app

| Dove | File |
|---|---|
| **Telefono Android** | [`uscita/itinerari-di-viaggio.apk`](uscita/itinerari-di-viaggio.apk) |
| **PC Windows** | [`Itinerari di viaggio - da regalare.zip`](Itinerari%20di%20viaggio%20-%20da%20regalare.zip) |
| **iPhone** | cartella [`Versione iPhone`](Versione%20iPhone) (vedi la guida all'interno) |

### Installare su Android
1. Dal telefono apri il file `.apk` qui sopra e premi il pulsante di download.
2. Apri il file scaricato. Se il telefono lo chiede, consenti l'installazione da questa origine.
3. Premi **Installa**. Serve Android 8 o successivo.

Gli aggiornamenti si installano sopra la versione precedente: i viaggi salvati restano.

## Per chi sviluppa
- `www/` è l'app; `scripts/` contiene luoghi, prezzi e consigli. Le città nuove si scrivono in `scripts/dati/*.txt`, poi `python scripts/crea-citta.py` e `python build.py`. Dettagli in `LEGGIMI.txt`.
- `python build.py` rigenera le versioni PC, Android web e iPhone; `crea-app.ps1` crea l'app Android.
- La chiave di firma Android non è in questa cartella: va conservata a parte.
