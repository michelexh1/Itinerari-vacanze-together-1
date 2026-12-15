// Crea icona e schermata di avvio dell'app partendo dal logo.
// Uso: node scripts/make-icons.js  poi  npx capacitor-assets generate --android
const sharp = require("sharp");
const fs = require("fs");
const path = require("path");

const out = path.join(__dirname, "..", "assets");
fs.mkdirSync(out, { recursive: true });

const NAVY = "#0e3a8a";
const logo = (size, x = 0, y = 0) => `
<g transform="translate(${x},${y}) scale(${size / 30})">
  <circle cx="15" cy="15" r="14" fill="#ff5a4a"/>
  <path d="M8 20c3-8 6 2 9-6s5-4 5-4" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-dasharray="0.1 4.2"/>
  <circle cx="8" cy="20" r="2.6" fill="#fff"/>
  <path d="M22 6.5a3.6 3.6 0 0 1 3.6 3.6c0 2.6-3.6 6-3.6 6s-3.6-3.4-3.6-6A3.6 3.6 0 0 1 22 6.5z" fill="#ffc23d"/>
</g>`;
const svg = (w, h, body, bg) =>
  Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${bg ? `<rect width="100%" height="100%" fill="${bg}"/>` : ""}${body}</svg>`);

const png = (name, buf) => sharp(buf).png().toFile(path.join(out, name)).then(() => console.log("creato", name));

(async () => {
  // icona classica: logo su fondo blu
  await png("icon-only.png", svg(1024, 1024, logo(760, 132, 132), NAVY));
  // icona adattiva Android: primo piano dentro la zona sicura (66%) + sfondo
  await png("icon-foreground.png", svg(1024, 1024, logo(560, 232, 232)));
  await png("icon-background.png", svg(1024, 1024, "", NAVY));
  // schermata di avvio
  await png("splash.png", svg(2732, 2732, logo(600, 1066, 1066), NAVY));
  await png("splash-dark.png", svg(2732, 2732, logo(600, 1066, 1066), "#0a1020"));

  // icone per la versione web installabile (PC, Android, iPhone) dentro www/
  const www = path.join(__dirname, "..", "www");
  const icon = s => sharp(svg(1024, 1024, logo(760, 132, 132), NAVY)).resize(s, s).png();
  const maskable = s => sharp(svg(1024, 1024, logo(620, 202, 202), NAVY)).resize(s, s).png();
  const round = s => sharp(svg(1024, 1024, logo(1000, 12, 12))).resize(s, s).png(); // solo il cerchio, sfondo trasparente
  await icon(180).toFile(path.join(www, "icon-180.png"));
  await round(192).toFile(path.join(www, "icon-logo-192.png"));
  await round(512).toFile(path.join(www, "icon-logo-512.png"));
  await maskable(192).toFile(path.join(www, "icon-192.png"));
  await maskable(512).toFile(path.join(www, "icon-512.png"));
  await round(64).toFile(path.join(www, "icon.png"));
  // icona .ico per il collegamento sul Desktop di Windows (PNG dentro ICO, 256 px)
  const p256 = await round(256).toBuffer();
  const head = Buffer.alloc(22);
  head.writeUInt16LE(0, 0); head.writeUInt16LE(1, 2); head.writeUInt16LE(1, 4);
  head.writeUInt8(0, 6); head.writeUInt8(0, 7); head.writeUInt8(0, 8); head.writeUInt8(0, 9);
  head.writeUInt16LE(1, 10); head.writeUInt16LE(32, 12); head.writeUInt32LE(p256.length, 14); head.writeUInt32LE(22, 18);
  fs.writeFileSync(path.join(www, "icon.ico"), Buffer.concat([head, p256]));
  console.log("icone web create in www/");
})();
