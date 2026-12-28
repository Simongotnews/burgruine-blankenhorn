// Baut docs/index.html: bündelt src/main.js und bettet Schriften, Daten, Bilder und Ton ein. Aufruf: npm run build
import {build} from 'esbuild';
import {readFileSync as lies, readdirSync, writeFileSync, mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';

const W = fileURLToPath(new URL('..', import.meta.url)), A = join(W, 'assets');
const b64 = p => lies(p).toString('base64');
const webp = p => 'data:image/webp;base64,' + b64(p);
const alle = (ordner, endung, f) => Object.fromEntries(readdirSync(join(A, ordner)).filter(n => n.endsWith(endung) && !n.startsWith('.')).sort().map(n => [n.slice(0, -endung.length), f(join(A, ordner, n))]));

const {outputFiles: [js]} = await build({entryPoints: [join(W, 'src/main.js')], bundle: true, minify: true, format: 'iife', target: 'es2020', write: false, logLevel: 'warning'});
const schrift = (name, stil, datei) => `@font-face{font-family:'${name}';font-style:${stil};font-weight:400;src:url(data:font/woff2;base64,${b64(join(W, 'node_modules/@fontsource', datei))}) format('woff2')}`;

const teile = {
  '/*__ROLL__*/': Object.entries(alle('tafel/rahmen', '.webp', webp)).map(([n, u]) => `--${n}:url(${u})`).join(';'),
  __FONTS__: schrift('Fondamento', 'normal', 'fondamento/files/fondamento-latin-400-normal.woff2') + schrift('Fondamento', 'italic', 'fondamento/files/fondamento-latin-400-italic.woff2') + schrift('IM Fell DW Pica', 'normal', 'im-fell-dw-pica/files/im-fell-dw-pica-latin-400-normal.woff2'),
  __DATA__: b64(join(A, 'daten/daten.bin.gz')),
  __ICON__: 'data:image/svg+xml;base64,' + b64(join(A, 'favicon.svg')),
  __RING__: webp(join(A, 'ring.webp')),
  __STIMME__: JSON.stringify(alle('stimme', '.m4a', p => 'data:audio/mp4;base64,' + b64(p))),
  __MUSIK__: JSON.stringify(alle('musik', '.mp3', b64)),
  __ZEITEN__: lies(join(W, 'src/zeiten.json'), 'utf8'),
  __LAUTE__: JSON.stringify(alle('laute', '.mp3', b64)),
  __TAFEL__: JSON.stringify(alle('tafel', '.webp', webp)),
  __BELEGE__: JSON.stringify(alle('belege', '.webp', webp)),
  __FILM__: JSON.stringify('data:video/mp4;base64,' + b64(join(A, 'film/schmiede.mp4'))),
  __LEUTE__: JSON.stringify(b64(join(A, 'figuren/leute.bin.gz'))),
  __LMETA__: lies(join(A, 'figuren/leute.json'), 'utf8'),
  __FERN__: b64(join(A, 'daten/fern.bin.gz')),
  __FMETA__: lies(join(A, 'daten/fern.json'), 'utf8'),
  __META__: lies(join(A, 'daten/daten.json'), 'utf8'),
  __JS__: js.text.replaceAll('</script', '<\\/script'),
};
let html = lies(join(W, 'src/seite.html'), 'utf8');
for (const [marke, wert] of Object.entries(teile)) {
  if (!html.includes(marke)) throw new Error('Platzhalter fehlt: ' + marke);
  html = html.replace(marke, () => wert);
}
mkdirSync(join(W, 'docs'), {recursive: true});
writeFileSync(join(W, 'docs/index.html'), html);

// Lizenztexte der mitgelieferten Bausteine
const pakete = ['three', '@fontsource/fondamento', '@fontsource/im-fell-dw-pica'];
writeFileSync(join(W, 'docs/LIZENZEN.txt'), lies(join(W, 'LIZENZEN.md'), 'utf8') + pakete.map(p => `\n\n${'='.repeat(72)}\n${p}\n${'='.repeat(72)}\n\n` + lies(join(W, 'node_modules', p, 'LICENSE'), 'utf8')).join(''));
writeFileSync(join(W, 'docs/.nojekyll'), '');
console.log('docs/index.html', (html.length / 1e6).toFixed(1), 'MB');
