/* aggiornamenti dell'app Android: scarica la versione nuova e avvisa («Aggiorna adesso»); con «Più tardi» la usa quando si esce dall'app.
   Sul PC lo fa Setup.exe, sul web il service worker. */
// Android: le barre di sistema prendono il colore del tema (MainActivity.java)
if (window.Capacitor && window.Capacitor.Plugins.Barre) {
  const colora = () => window.Capacitor.Plugins.Barre.colore({ colore: getComputedStyle(document.documentElement).getPropertyValue("--acc").trim() }).catch(() => {});
  new MutationObserver(colora).observe(document.documentElement, { attributes: true, attributeFilter: ["data-tema"] });
  colora();
}
addEventListener("load", async () => {
  const C = window.Capacitor, U = C && C.isNativePlatform && C.isNativePlatform() && C.Plugins.CapacitorUpdater;
  if (!U) return;
  const base = "https://michelexh1.github.io/Itinerari-vacanze-together-1/aggiornamenti/";
  let inCorso = false, fatto = 0, rimandata = "";
  const $ = id => document.getElementById(id);
  const avvisa = (id, v) => {
    $("nuova").hidden = false;
    $("nuovaNo").onclick = () => { rimandata = v; $("nuova").hidden = true };
    $("nuovaSi").onclick = async () => {
      $("nuovaSi").disabled = true;
      try { await U.set({ id }) } // la pagina riparte da sola con la versione nuova
      catch (e) { $("nuovaSi").disabled = false; $("nuovaT").hidden = true; $("nuovaE").hidden = false }
    };
  };
  const controlla = async () => {
    if (inCorso || Date.now() - fatto < 60000) return;
    inCorso = true;
    try {
      const r = await fetch(base + "versione.json?t=" + Date.now(), { cache: "no-store" });
      if (!r.ok) return;
      const j = await r.json();
      fatto = Date.now();
      if (!(j.b > window.BUILD)) return;
      const v = String(j.b), { bundles } = await U.list();
      if (bundles.some(x => x.version === v && x.status === "error")) return;
      const pronto = bundles.find(x => x.version === v && x.status !== "downloading") ||
        await U.download({ url: base + "app.zip?b=" + v, version: v, checksum: j.sha256 });
      await U.next({ id: pronto.id });
      if (rimandata !== v) avvisa(pronto.id, v);
    } catch (e) { fatto = 0; /* senza rete si riprova al prossimo rientro */ } finally { inCorso = false }
  };
  // conferma che questa versione funziona solo se la pagina si è disegnata: altrimenti si torna alla precedente
  try { if (document.querySelector("#popular .tile")) await U.notifyAppReady() } catch (e) {}
  controlla();
  // il telefono tiene l'app in memoria anche per giorni: si ricontrolla ogni volta che si rientra
  document.addEventListener("visibilitychange", () => { if (!document.hidden) controlla() });
});
