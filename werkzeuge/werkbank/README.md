# Werkbank

Legt mehrere Fotos derselben Vorlage übereinander, holt das schärfste Bild heraus und macht Schrift besser lesbar.
Alles rechnet auf diesem Mac. Es gibt keine bezahlten Aufrufe und nichts geht ins Netz.

## Starten

```bash
./einrichten.sh
```

```bash
.venv/bin/python werkbank.py alles tafel
```

Das Ergebnis liegt in `privat/tafel/`, die Übersicht ist `bericht.html`. Einzelne Schritte: `stich`, `mischen`, `restaurieren`, `lesen`. `pruefen` zeigt, was installiert ist.

## Neues Projekt

1. Fotos nach `privat/` legen.
2. `projekte/tafel.json` kopieren und anpassen. Das erste Foto ist die Bezugslage, seine vier Ecken werden von Hand eingetragen. Die übrigen Fotos findet das Programm selbst.
3. Unter `bereiche` die Ausschnitte eintragen, `box` ist links, oben, rechts, unten in Pixeln des Blatts.

Gut werden Fotos, die gerade von vorn, ohne Blitz und mit etwas Überlappung aufgenommen sind.

## Mit n8n

1. Dienst starten und das Fenster offen lassen:

```bash
.venv/bin/python werkbank.py dienst
```

2. In n8n `n8n/werkbank_tafel.json` importieren (Workflows, Import from File).
3. „Von Hand starten“ ausführen oder das Formular benutzen.

Der Dienst nimmt nur Anfragen von diesem Mac an. Ein n8n in Docker Desktop auf demselben Mac erreicht ihn über `host.docker.internal`. Läuft n8n ohne Docker, im Knoten „Werkbank“ `127.0.0.1` eintragen. Ein n8n auf einem anderen Gerät, etwa dem Raspberry Pi, erreicht ihn absichtlich nicht.

## Grenzen

- Ollama hilft nur beim Lesen, und nur mit einem Bildmodell. Ohne Bildmodell wird der Schritt übersprungen.
- Vorschläge aus der Texterkennung sind keine Abschrift. Die geprüften Abschriften stehen in `projekte/*.txt`, Lücken sind mit […] markiert.
- Die Werkbank erfindet nichts. Was auf keinem Foto lesbar ist, bleibt unlesbar.
- `privat/` enthält Familienfotos und Namen und gehört nicht ins Netz.

`../tafel/tafel_landschaft.py` übernimmt das Ergebnis in die Webseite, `../tafel/fahne_manesse.py` erzeugt das Banner.
