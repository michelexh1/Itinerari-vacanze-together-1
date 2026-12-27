/* aggiornamenti automatici dell'app Android: scarica la versione nuova e la usa al prossimo avvio.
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
  try {
    // conferma che questa versione funziona solo se la pagina si è disegnata: altrimenti si torna alla precedente
    if (document.querySelector("#popular .tile")) await U.notifyAppReady();
    const base = "https://michelexh1.github.io/Itinerari-vacanze-together-1/aggiornamenti/";
    const r = await fetch(base + "versione.json?t=" + Date.now(), { cache: "no-store" });
    if (!r.ok) return;
    const j = await r.json();
    if (!(j.b > window.BUILD)) return;
    const v = String(j.b), { bundles } = await U.list();
    if (bundles.some(x => x.version === v && x.status === "error")) return;
    const pronto = bundles.find(x => x.version === v && x.status !== "downloading") ||
      await U.download({ url: base + "app.zip?b=" + v, version: v, checksum: j.sha256 });
    await U.next({ id: pronto.id });
  } catch (e) { /* senza rete si riprova al prossimo avvio */ }
});
