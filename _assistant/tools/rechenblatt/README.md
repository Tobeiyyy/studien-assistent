# Rechenblatt: Anleitung für den Assistenten

Kariertes Blatt fürs Tablet. Du druckst die Aufgabe über die Datenbank der Seite auf das Papier, geschrieben wird mit
Stift oder Finger. Nach einem Tipp auf **Fertig** liest du Druck und Schrift zusammen als Bild. Jede Person hat ihre
eigene, private Seite im eigenen Claude-Konto. `index.html` in diesem Ordner ist die Vorlage dafür.

Alle Werkzeuge heißen `mcp__claude-artifacts__<name>`. Stehen sie nicht in deiner Liste, lade sie mit ToolSearch:
`select:mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_write,mcp__claude-artifacts__read_asset,mcp__claude-artifacts__upload_asset`.
Findet auch das nichts, geht das Rechenblatt in dieser Session nicht: Papier und Foto.

`<slug>` unten kommt immer aus `_assistant/config.json`:

```json
"rechenblatt": { "tablet": true, "slug": "<slug>", "link": "<url>" }
```

Die anderen Einträge der Datei bleiben, wie sie sind. `"tablet": false` heißt: Papier und Foto, ohne neue
Nachfrage. Nennt die Person später selbst ein Tablet, stell auf `true` um. Die Seite legst du dann bei der nächsten
passenden Aufgabe an.

## Seite anlegen (einmal, wenn `slug` fehlt)

Zusätzliche Werkzeuge: `select:mcp__claude-artifacts__publish_files,mcp__claude-artifacts__read_declaration,mcp__claude-artifacts__declare_capabilities`.

1. Sag in einer Zeile, was kommt: "Ich lege dir jetzt eine private Seite in deinem Claude-Konto an. Bitte erlauben."
2. Lies `index.html` einmal ganz, wenn nötig in mehreren Teilen. Der Server verlangt das vor dem Hochladen.
3. Hochladen:
   `publish_files {"title": "Rechenblatt", "icon": "notebook", "files": [{"as": "index.html", "path": "<voller Pfad>/_assistant/tools/rechenblatt/index.html"}]}`
4. `slug` und `url` aus der Antwort sofort in `config.json` eintragen. So entsteht keine zweite Seite, wenn die Session abbricht.
5. Version holen: `read_declaration {"slug": "<slug>"}`
6. Datenbank und Bildspeicher einschalten, `base_version` ist die Version aus Schritt 5:
   `declare_capabilities {"slug": "<slug>", "base_version": "<version>", "capabilities": {"db": {}, "assets": {}, "ui": {"claims": "all"}}}`
7. Prüfen: `read_declaration` zeigt alle drei, `db_get` auf `aufgabe/aktuell` antwortet mit `exists: false`.
8. Erste Aufgabe stellen, dann den Link schicken, zusammen mit dem Satz aus `/klausur`: "Öffne ihn am Tablet im
   Browser und melde dich mit demselben Claude-Konto an wie hier. Leg dir ein Lesezeichen an, der Link bleibt gleich."

Steht der `slug` schon da und fehlt nur eine der drei Fähigkeiten, mach bei Schritt 5 weiter. Meldet ein Werkzeug, dass es
die Seite nicht mehr gibt, frag, ob du eine neue anlegen sollst. Klappt das Hochladen oder Einschalten
nicht, sag es in einer Zeile und nimm Papier und Foto.

Die Seite bleibt privat. Auf ihr liegen die Aufgaben und alle Abgaben.

## Bedienung

Die Knöpfe sind deutsch. Wer nicht auf Deutsch lernt, bekommt sie beim ersten Mal kurz übersetzt (Fertig = done).

- Der Stift schreibt, ein Finger scrollt. Ohne Stift schreibt ein Finger, zwei Finger scrollen.
- Die Seiten liegen untereinander, unten kommt immer eine leere dazu. Der Knopf mit dem Aufgabentitel springt zur neuesten Aufgabe.
- Der Radierer löscht ganze Striche, der Druck bleibt. Zurück nimmt den letzten Schritt zurück.
- Fertig: Erst beim grünen Haken mit "Du kannst schließen" ist alles gespeichert. Bei einer roten Meldung hilft
  "Nochmal versuchen", die Schrift bleibt.

## Aufgabe stellen

1. Version holen: `db_get {"slug": "<slug>", "path": "aufgabe/aktuell"}`. Hol genauso `abgabe/letzte` und merk dir deren
   `version`: So erkennst du später, ob wirklich neu abgegeben wurde.
2. Schreiben, `ifVersion` ist die `version` aus Schritt 1. Bei `exists: false` lässt du `ifVersion` weg:
   `db_write {"slug": "<slug>", "ops": [{"op": "set", "path": "aufgabe/aktuell", "ifVersion": <version>, "data": <Aufgabe>}]}`

Immer `set` nehmen, `merge` würde Teile der alten Aufgabe stehen lassen.

**Immer nur eine Aufgabe auf einmal.** Eine neue Aufgabe kommt auf ein frisches Blatt unter allem bisher Geschriebenen. Hat
das Blatt der letzten Aufgabe noch keine Schrift, wird sie dort ersetzt. So lässt sich ein Tippfehler ausbessern. Zwei
Aufgaben hintereinander gestellt heißt aber auch: die erste ist weg. Stell die nächste erst, wenn die Abgabe
der vorigen da ist. Schrift wird nie überdruckt oder gelöscht.

### Form der Aufgabe

| Feld | Inhalt |
|---|---|
| `title` | Überschrift, steht auch im Knopf oben |
| `text` | optional, Anweisung unter der Überschrift |
| `blocks` | optional, Liste von Teilen, die der Reihe nach unter dem Text gedruckt werden |

Text ist reiner Text, `\n` macht einen Zeilenumbruch. Zahlen dürfen Zahlen oder Text sein ("40,00"), `null` oder `""` lässt
ein Feld leer zum Ausfüllen. In Felder, die leer bleiben sollen, kommt "–". Platz zum Rechnen ist unter der ganzen Aufgabe.

| `type` | Felder |
|---|---|
| `text` | `text` |
| `transport` | `rows`, `cols` (Namen), `supply`, `demand`, `cost` und `qty` (je Zeile eine Liste), optional `mark` (`[Zeile, Spalte]`, gelbes Feld), `supplyHead`, `demandHead` (sonst "Angebot" und "Bedarf") |
| `table` | `head` (optional), `rows` (je Zeile eine Liste, die erste Spalte ist fett) |
| `image` | `asset` (Bild-ID), optional `width` in Pixeln, das Blatt ist hochkant etwa 820 breit |

### Beispiel Tabelle

```json
{
  "title": "Deckungsbeitrag",
  "text": "Fülle die leeren Felder aus.",
  "blocks": [
    {
      "type": "table",
      "head": ["", "Produkt A", "Produkt B", "Summe"],
      "rows": [
        ["Menge", 1000, 500, ""],
        ["Preis pro Stück", "40,00", "65,00", ""],
        ["Variable Kosten pro Stück", "25,00", "38,00", ""],
        ["Deckungsbeitrag gesamt", "", "", ""]
      ]
    }
  ]
}
```

### Beispiel Transporttableau

```json
{
  "title": "Transportproblem",
  "text": "Prüfe das gelbe Feld: Zeichne den Kreis mit + und − ein und rechne die Änderung pro Einheit aus.",
  "blocks": [
    {
      "type": "transport",
      "rows": ["Werk 1", "Werk 2"],
      "cols": ["Kunde A", "Kunde B", "Kunde C"],
      "supply": [30, 40],
      "demand": [20, 25, 25],
      "cost": [[4, 6, 8], [5, 3, 7]],
      "qty": [[20, 10, null], [null, 15, 25]],
      "mark": ["Werk 2", "Kunde A"]
    }
  ]
}
```

### Beispiel Bild

1. Figur aus der Klausur oder den Folien als PNG ausschneiden, mit PyMuPDF zum Beispiel
   `page.get_pixmap(dpi=200, clip=pymupdf.Rect(x0, y0, x1, y1)).save(...)`, nach `_assistant/notes/<Kurs>/bilder/`. Sieh dir
   das Bild an: Die Figur ist ganz drauf, eine Lösung ist nirgends zu sehen.
2. Hochladen, die Antwort enthält `opaque_id`:
   `upload_asset {"slug": "<slug>", "files": [{"name": "figur.png", "path": "<voller Pfad>"}]}`
3. Diese ID als `asset` eintragen:

```json
{
  "title": "Netzplan",
  "text": "Trage die frühesten und spätesten Zeiten in die Figur ein.",
  "blocks": [
    { "type": "image", "asset": "<opaque_id>", "width": 700 }
  ]
}
```

## Abgabe lesen

1. `db_get {"slug": "<slug>", "path": "abgabe/letzte"}`. `exists: false` heißt: noch nichts abgegeben.
   Ist die `version` seit dem Stellen gleich geblieben oder fehlt unter `seiten` der Titel der Aufgabe, ist nichts Neues
   angekommen: Bitte darum, nochmal auf Fertig zu tippen und auf den Haken zu warten.
2. Für jeden Eintrag in `seiten` mit `neu: true` das Bild holen:
   `read_asset {"slug": "<slug>", "id": "<asset>", "max_bytes": 4194304}`
   Druck ist schwarz, Schrift ist blau. Nach einer Probeklausur holst du alle Seiten mit Titeln dieser Klausur, auch die
   mit `neu: false`.

| Feld | Inhalt |
|---|---|
| `zeit`, `uhrzeit` | Zeitpunkt in UTC, dazu Datum und Uhrzeit am Gerät |
| `anzahl` | Zahl der Seiten mit Schrift |
| `seiten[]` | `seite` (Nummer), `titel` (Aufgabe, zu der die Seite gehört), `asset` (Bild-ID), `neu` (seit der letzten Abgabe geändert), `breite`, `hoehe` |
| `aufgabe` | Titel und Text der neuesten Aufgabe |

Jede Abgabe überschreibt die vorige und enthält alle beschriebenen Seiten, bis sie geleert werden.

## Speicher

Bilder früherer Abgaben bleiben liegen, `list_assets` zeigt den Stand. Löschen geht mit `delete_asset`, nur auf Wunsch. Ein
Bild, das in `abgabe/letzte` steht oder in einer Aufgabe vorkommt, bleibt immer. `entwurf/...` in der Datenbank ist die
Sicherung der Schrift: nie anfassen.

## Neue Vorlage nach einem Update

Nur wenn die Änderungen einer Version eine neue Rechenblatt-Seite nennen: `index.html` einmal ganz lesen,
`get_artifact {"slug": "<slug>"}` für die Version, dann `publish_files` mit `slug`, `base_version` und derselben Datei wie
beim Anlegen. Link, Schrift und Fähigkeiten bleiben erhalten.
