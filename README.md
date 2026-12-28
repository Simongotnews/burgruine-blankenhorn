# Die Geschichte der Burg Blankenhorn

Ein erzählter 3D-Film im Browser über die Burgruine Blankenhorn bei Eibensbach, vom Wald um 1100 über die bewohnte Burg bis zur Ruine von heute. Danach kann man selbst durch die Burg gehen. Grundlage sind ein eigener Scan vom 17. Februar 2024 und das amtliche Geländemodell.

**Ansehen:** https://simongotnews.github.io/burgruine-blankenhorn/ (rund 21 MB, am besten am Rechner und mit Ton)

Ohne Internet geht es auch: `docs/index.html` herunterladen und im Browser öffnen. Die Datei enthält alles und lädt nichts nach.

## Aufbau

| Ordner | Inhalt |
|---|---|
| `docs` | fertige Seite für GitHub Pages, wird vom Bau erzeugt |
| `src` | Programm und Seite. Das Drehbuch steht in `texte.js`, die Belege in `belege.js` |
| `assets` | Stimme, Musik, Laute, Bilder, Figuren, 3D-Daten |
| `modelle` | STL der heutigen Ruine und das Scanmodell in Farben |
| `quellen` | Geländedaten, Kartendaten, Recherche, Entwurf für Wikipedia |
| `werkzeuge` | Bau der Seite, Aufbereitung von Gelände, Tafel, Film und Druckmodellen |

## Bauen

```bash
npm ci
npm run build
```

## Was belegt ist und was nicht

Mauern und Gelände sind gemessen. Dächer, Einrichtung, Menschen, Tiere und der Wald sind Rekonstruktion oder Annahme. Die Seite kennzeichnet das und nennt zu jedem Kapitel ihre Quellen. Dass die Familie Blankenhorn von den Burgherren abstammt, ist nicht belegt.

Der eingesprochene Text ist fertig aufgenommen. Wer `t` in `texte.js` ändert, braucht eine neue Aufnahme und neue Zeiten in `zeiten.json`.

Die Druckskripte in `werkzeuge/druck` und die Skripte in `werkzeuge/tafel` dokumentieren den Weg. Sie brauchen Zwischenstände und Fotos, die nicht im Repo liegen.

## Rechte

Code: [MIT](LICENSE). Eigene Modelle, Bilder, Texte und Musik: CC BY-SA 4.0. Die Stimme ist ausgenommen, alle Rechte vorbehalten. Fremde Bestandteile und Quellen stehen in [LIZENZEN.md](LIZENZEN.md).
