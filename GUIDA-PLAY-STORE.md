# Come pubblicare «Itinerari di viaggio» sul Google Play Store

## I file importanti

| File | A cosa serve |
|---|---|
| `uscita\itinerari-di-viaggio.apk` | Per provare l'app sul tuo telefono prima di pubblicarla |
| `uscita\itinerari-di-viaggio.aab` | Il file da caricare sul Play Store |
| `android\itinerari-upload.jks` + `android\keystore.properties` | **La chiave di firma dell'app.** Copiali su una chiavetta o un cloud privato. Senza questa chiave non puoi pubblicare aggiornamenti (se la perdi, Google può sostituirla, ma ci vogliono alcuni giorni). Non darli a nessuno. |
| `play-store\privacy.html` | Informativa sulla privacy (Google la chiede) |
| `play-store\scheda-store.txt` | Testi pronti per la scheda dell'app |
| `assets\icon-only.png` | Icona 512×512 da caricare (Play Console la ridimensiona) |

## 1. Provare l'app sul telefono

1. Copia `uscita\itinerari-di-viaggio.apk` sul telefono (cavo USB, Google Drive o email a te stesso).
2. Aprilo dal telefono. Android chiede di consentire l'installazione da «origini sconosciute» per l'app con cui lo apri: consenti.
3. Installa e prova.

## 2. Creare l'account sviluppatore (una volta sola)

1. Vai su https://play.google.com/console e accedi con il tuo account Google.
2. Scegli l'account **personale**, compila i dati e paga **25 $** (una tantum).
3. Google verifica la tua identità con un documento: può richiedere qualche giorno.

## 3. Pubblicare l'informativa sulla privacy

Google vuole un link pubblico. Il modo più semplice:
1. Apri `play-store\privacy.html` e sostituisci `[inserisci qui il tuo indirizzo email di contatto]` con la tua email.
2. Crea una pagina gratis con **Google Sites** (sites.google.com) e incollaci il testo, oppure usa GitHub Pages.
3. Tieni da parte il link.

## 4. Creare l'app nella Play Console

1. **Crea app** → nome «Itinerari di viaggio», lingua Italiano, App, Gratuita.
2. Completa la sezione **Configura l'app**:
   - Norme sulla privacy → incolla il link del punto 3
   - Accesso all'app → «Tutte le funzionalità sono disponibili senza restrizioni»
   - Annunci → «No, l'app non contiene annunci»
   - Classificazione dei contenuti → questionario (categoria: Utility/Viaggi, rispondi «No» a tutto)
   - Pubblico di destinazione → 18+ (o 13+)
   - Sicurezza dei dati → «L'app non raccoglie né condivide dati»
   - Categoria → **Viaggi e info locali**
3. **Scheda dello store principale**: usa i testi di `play-store\scheda-store.txt`, carica l'icona e almeno 2 screenshot del telefono (fai screenshot dall'app installata al punto 1). Serve anche un'immagine in evidenza 1024×500.

## 5. Caricare l'app

1. **Test → Test chiuso** → crea una release → carica `uscita\itinerari-di-viaggio.aab`.
   Accetta «Firma dell'app di Google Play» (consigliato).
2. Per gli account personali nuovi Google chiede un **test chiuso con almeno 12 tester per 14 giorni** prima di poter pubblicare per tutti. Aggiungi le email Gmail di amici e parenti e invia loro il link di iscrizione.
3. Dopo i 14 giorni: **Produzione → Richiedi l'accesso alla produzione**, poi crea la release di produzione con lo stesso `.aab`.
4. Revisione Google: di solito da qualche ora a qualche giorno.

## Aggiornare l'app in futuro

1. Modifica `www\index.html`.
2. In `android\app\build.gradle` aumenta `versionCode` (1 → 2 → 3…) e `versionName` ("1.1"…).
3. Da PowerShell, nella cartella del progetto:
   ```powershell
   .\crea-app.ps1
   ```
4. Carica il nuovo `.aab` nella Play Console.
