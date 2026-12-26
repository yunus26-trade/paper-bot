SEITE = """<!doctype html>
<html lang="de"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Paper-Trading</title>
<style>
:root{color-scheme:light dark;--k:#f2f2f7}
@media(prefers-color-scheme:dark){:root{--k:#1c1c1e}}
body{font-family:system-ui;margin:0 auto;padding:16px 16px 90px;max-width:480px}
.k{background:var(--k);border-radius:14px;padding:14px;margin:10px 0;line-height:1.6}
.z{display:block;font-size:1.9em;font-weight:700}
.g{color:#2a9d4a}.r{color:#d1453b}
button{position:fixed;left:16px;right:16px;bottom:16px;padding:15px;border:0;
border-radius:14px;font-size:1.1em;background:#0a7aff;color:#fff}
</style>
<h3>Paper-Trading (nur virtuelles Geld)</h3>
<div id="inhalt">Lädt …</div>
<button id="knopf">Start</button>
<script>
const eur = x => x.toLocaleString("de-DE", {style:"currency", currency:"EUR"});
const farbe = x => x < 0 ? "r" : "g";
let laeuft = false;
async function lade(){
  try {
    const d = await (await fetch("/status")).json();
    laeuft = d.laeuft;
    const summe = d.konten.reduce((s,k) => s + k.wert, 0);
    let h = `<div class="k">Gesamtvermögen<span class="z">${eur(summe)}</span>
      <span class="${farbe(summe-99000)}">${eur(summe-99000)}</span> ·
      ${laeuft ? "🟢 läuft" : "⏸ pausiert"} · Schritt ${d.schritt}</div>`;
    if (d.fehler) h += `<div class="k r">⚠️ Handel gestoppt: ${d.fehler}</div>`;
    for (const k of d.konten) h += `<div class="k"><b>${k.name.toUpperCase()}</b>
      <span class="z">${eur(k.wert)}</span>
      <span class="${farbe(k.gesamt)}">${k.gesamt.toFixed(2)} %</span> ·
      heute <span class="${farbe(k.heute)}">${eur(k.heute)}</span><br>
      Drawdown ${k.drawdown.toFixed(2)} % · Cash ${eur(k.cash)}<br>
      Offen: ${k.positionen.join(", ") || "nichts"}<br>
      Erfolgsquote: ${k.verkaeufe ? Math.round(100*k.gewinner/k.verkaeufe) + " %" : "–"}
      (${k.verkaeufe} Verkäufe)
      ${k.stopp ? `<br><span class="r">⚠️ ${k.stopp}</span>` : ""}</div>`;
    h += `<div class="k"><b>Letzte Entscheidungen</b><br>
      ${d.trades.map(t => t[0] + ": " + t[1]).join("<br>") || "noch keine"}</div>`;
    inhalt.innerHTML = h;
    knopf.textContent = laeuft ? "Stopp" : "Start";
  } catch { inhalt.textContent = "Keine Verbindung zum Server"; }
}
knopf.onclick = async () => {
  await fetch(laeuft ? "/stopp" : "/start", {method: "POST"});
  lade();
};
lade();
setInterval(lade, 2000);
</script>
"""
