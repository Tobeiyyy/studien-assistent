# Abfrageblatt: Anleitung für den Assistenten

Übungsblatt zum Tippen für Handy, PC und Tablet. Du stellst eine Runde Karten über die Datenbank der Seite. Die Seite prüft
jede Antwort, zeigt danach die Erklärung und bringt falsche Karten am Ende nochmal. Das Ergebnis speichert sie nach jeder
Karte, du liest es am Ende. Jede Person hat ihre eigene, private Seite im eigenen Claude-Konto. `index.html` in diesem
Ordner ist die Vorlage dafür. Was wohin kommt (Abfrageblatt, Rechenblatt, Chat), steht in `/klausur`, Abschnitt 0.

Alle Werkzeuge heißen `mcp__claude-artifacts__<name>`. Stehen sie nicht in deiner Liste, lade sie mit ToolSearch:
`select:mcp__claude-artifacts__db_get,mcp__claude-artifacts__db_write,mcp__claude-artifacts__db_list,mcp__claude-artifacts__upload_asset`.
Findet auch das nichts, geht das Abfrageblatt in dieser Session nicht: Frag im Chat ab.

`<slug>` unten kommt immer aus `_assistant/config.json`:

```json
"abfrageblatt": { "slug": "<slug>", "link": "<url>" }
```

Die anderen Einträge der Datei bleiben, wie sie sind. `"aus": true` heißt: Die Person will lieber im Chat abgefragt werden.
Sagt sie später etwas anderes, nimm `aus` wieder heraus.

## Seite anlegen (einmal, wenn `slug` fehlt)

Genau wie beim Rechenblatt: `_assistant/tools/rechenblatt/README.md`, Abschnitt "Seite anlegen", Schritte 1 bis 8. Anders ist nur:

- Schritt 1: Nimm den Satz aus `/klausur`, Abschnitt 0, und häng "Bitte erlauben." an.
- Schritt 2: Lies `_assistant/tools/abfrageblatt/index.html`. Die Datei ist lang, lies sie in zwei Teilen ganz.
- Schritt 3: `publish_files {"title": "Abfrageblatt", "icon": "quiz", "files": [{"as": "index.html", "path": "<voller Pfad>/_assistant/tools/abfrageblatt/index.html"}]}`
- Schritt 4: Eintragen unter `abfrageblatt`.
- Schritt 8: "Öffne den Link am Handy, PC oder Tablet im Browser und melde dich mit demselben Claude-Konto an wie hier. Leg dir
  ein Lesezeichen an, der Link bleibt gleich."
- Klappt es nicht, sag es in einer Zeile und frag im Chat ab.

Die Seite bleibt privat. Auf ihr liegen die Aufgaben und alle Antworten. Die Knöpfe sind deutsch. Wer nicht auf Deutsch
lernt, bekommt sie beim ersten Mal kurz übersetzt (Prüfen = check, Weiß ich nicht = I don't know, Weiter = next).

## Aufgabe stellen

1. Version holen:
   `db_get {"slug": "<slug>", "path": "aufgabe/aktuell"}`
2. Schreiben, `ifVersion` ist die `version` aus Schritt 1. Bei `exists: false` lässt du `ifVersion` weg:
   `db_write {"slug": "<slug>", "ops": [{"op": "set", "path": "aufgabe/aktuell", "ifVersion": <version>, "data": <Aufgabe>}]}`

Immer `set` nehmen, `merge` würde Teile der alten Aufgabe stehen lassen.

Fragen und Lösungen stehen nur in der Aufgabe. Im Chat steht davon vor der Runde nichts.

### Form der Aufgabe

| Feld | Inhalt |
|---|---|
| `id` | eigener Name, zum Beispiel `kore-2027-01-15-1`. Bei jeder neuen Aufgabe eine neue `id`. Dieselbe Aufgabe mit derselben `id` ist dieselbe Runde und zeigt nur das alte Ergebnis. |
| `title` | kurzer Titel, steht oben links |
| `text` | optional, ein Satz über der ersten Karte |
| `karten` | Liste der Karten, in dieser Reihenfolge |

Jede Karte hat `typ` und `frage`. Dazu bei jeder Art möglich: `id` (sonst `k1`, `k2` ...), `erklaerung` und `quelle` (erst
nach dem Prüfen zu sehen), `bild` (Asset-ID, Bild über der Frage), `alt` (Beschreibung des Bildes, ohne die Lösung zu
verraten). Text ist reiner Text, `\n` macht einen Zeilenumbruch.

Felder einer Lücke (`luecken` bei `luecke`, `felder` bei `bild`):

| Feld | Inhalt |
|---|---|
| `antworten` | Liste aller Antworten, die gelten. Die erste wird als Lösung angezeigt. |
| `hinweis` | optional, zum Beispiel der Anfangsbuchstabe. Erscheint erst nach Tipp auf "Tipp". |
| `erklaerung` | optional, steht nach dem Prüfen bei dieser Lücke |
| `name` | optional, Beschriftung statt "Lücke 1" |
| `gruppe` | optional. Lücken mit demselben Gruppennamen dürfen in beliebiger Reihenfolge beantwortet werden, jede Antwort zählt einmal. |
| `falsch` | optional, Liste ähnlicher Begriffe, die nie als Tippfehler durchgehen dürfen |
| `streng` | optional `true`: Zeichen für Zeichen gleich, nur Leerzeichen am Rand zählen nicht. Geht auch für die ganze Karte. |
| `toleranz` | optional, erlaubte Abweichung bei Zahlen, zum Beispiel `0.01` |

### Lückentext

`{{1}}`, `{{2}}` ... im `text` sind die Lücken, die Nummer zählt durch die Liste `luecken`. In `frage` steht nur die Anweisung. Ohne `text` stehen die Felder
untereinander, gut für Aufzählungen.

```json
{
  "id": "beispiel-luecke",
  "title": "Erdkunde",
  "karten": [
    {
      "typ": "luecke",
      "frage": "Füll die Lücken aus.",
      "text": "Die Hauptstadt von Österreich ist {{1}}. Durch die Stadt fließt die {{2}}.",
      "luecken": [
        { "antworten": ["Wien"], "hinweis": "W" },
        { "antworten": ["Donau"], "hinweis": "D", "erklaerung": "Sie mündet ins Schwarze Meer." }
      ],
      "erklaerung": "Wien liegt am Ostrand der Alpen.",
      "quelle": "Atlas, S. 12"
    },
    {
      "typ": "luecke",
      "frage": "Nenne drei Grundfarben. Die Reihenfolge ist egal.",
      "luecken": [
        { "antworten": ["Rot"], "gruppe": "farbe", "name": "Farbe 1" },
        { "antworten": ["Gelb"], "gruppe": "farbe", "name": "Farbe 2" },
        { "antworten": ["Blau"], "gruppe": "farbe", "name": "Farbe 3" }
      ]
    }
  ]
}
```

### Code mit Lücken

`"code": true` nimmt feste Zeichenbreite und behält Einrückung und Zeilen. Geprüft wird genau, auch Groß und Klein, nur
Leerzeichen dürfen anders sein. Alle richtigen Schreibweisen in `antworten` angeben.

```json
{
  "id": "beispiel-code",
  "title": "Schleifen",
  "karten": [
    {
      "typ": "luecke",
      "code": true,
      "frage": "Was fehlt, damit 0 bis 4 ausgegeben wird?",
      "text": "for (int i = 0; i {{1}} 5; {{2}})\n{\n    Console.WriteLine(i);\n}",
      "luecken": [
        { "antworten": ["<"] },
        { "antworten": ["i++", "++i", "i += 1"] }
      ]
    }
  ]
}
```

### Bild beschriften

1. Bild als PNG oder JPEG ausschneiden (wie in `../rechenblatt/README.md`, Beispiel Bild) und hochladen. Die gefragten
   Teile müssen im Bild nicht abgedeckt sein, die Kästen liegen undurchsichtig darüber. Sie müssen groß genug sein.
   `upload_asset {"slug": "<slug>", "files": [{"name": "bild.png", "path": "<voller Pfad>"}]}`
2. `opaque_id` aus der Antwort als `bild` eintragen.

`x` und `y` sind die linke obere Ecke des Kastens in Prozent der Bildbreite und Bildhöhe, `b` die Breite (sonst 20), `h`
die Höhe. Ein einziges Feld reicht, wenn nur eine Stelle gefragt ist. Getippt wird in ein Feld unter dem Bild, weil Felder
im Bild am Handy zu klein wären.

```json
{
  "id": "beispiel-bild",
  "title": "Wasserkreislauf",
  "karten": [
    {
      "typ": "bild",
      "frage": "Wie heißen diese zwei Schritte?",
      "bild": "<opaque_id>",
      "alt": "Skizze mit Meer, Wolken und Berg",
      "felder": [
        { "x": 76, "y": 46, "b": 23, "h": 8, "antworten": ["Verdunstung", "Verdunsten"], "hinweis": "V" },
        { "x": 30, "y": 43, "b": 24, "h": 8, "antworten": ["Niederschlag", "Regen"], "hinweis": "N" }
      ],
      "erklaerung": "Wasser verdunstet am Meer und fällt als Regen oder Schnee zurück."
    }
  ]
}
```

### Auswahl

Eine richtige Option macht eine Einzelauswahl. Bei mehreren richtigen oder `"mehrere": true` lassen sich mehrere
ankreuzen. Die Optionen werden gemischt, `"fest": true` lässt sie in deiner Reihenfolge.

```json
{
  "id": "beispiel-mc",
  "title": "Weltall",
  "karten": [
    {
      "typ": "mc",
      "frage": "Welche davon sind Planeten?",
      "mehrere": true,
      "optionen": [
        { "text": "Mars", "richtig": true },
        { "text": "Mond", "erklaerung": "Der Mond kreist um die Erde." },
        { "text": "Venus", "richtig": true }
      ]
    }
  ]
}
```

### Zuordnen

Platz antippen, dann unten die Antwort antippen. `extra` sind Antworten, die nirgends passen. Kommt dieselbe rechte Seite
mehrmals vor, lässt sich jede Antwort mehrmals verwenden.

```json
{
  "id": "beispiel-zuordnen",
  "title": "Hauptstädte",
  "karten": [
    {
      "typ": "zuordnen",
      "frage": "Welche Hauptstadt gehört zu welchem Land?",
      "paare": [
        { "links": "Italien", "rechts": "Rom" },
        { "links": "Spanien", "rechts": "Madrid", "erklaerung": "Lissabon liegt in Portugal." },
        { "links": "Polen", "rechts": "Warschau" }
      ],
      "extra": ["Lissabon"]
    }
  ]
}
```

### Reihenfolge

`reihe` in der richtigen Reihenfolge, die Seite mischt.

```json
{
  "id": "beispiel-reihenfolge",
  "title": "Weltall",
  "karten": [
    {
      "typ": "reihenfolge",
      "frage": "Ordne nach der Entfernung von der Sonne. Die nächste zuerst.",
      "reihe": ["Merkur", "Venus", "Erde", "Mars"]
    }
  ]
}
```

### Freie Frage

Wird nicht von selbst bewertet, das machst du. `erklaerung` erscheint nach dem Abgeben.

```json
{
  "id": "beispiel-frage",
  "title": "Physik",
  "karten": [
    {
      "typ": "frage",
      "frage": "Warum schwimmt Eis auf Wasser?",
      "erklaerung": "Wasser dehnt sich beim Gefrieren aus. Eis ist dadurch leichter."
    }
  ]
}
```

## Wie getippte Antworten geprüft werden

- Egal sind: Groß und Klein, Leerzeichen zu viel, ä oder ae, ß oder ss, ein Artikel davor, Satzzeichen am Ende.
- Kleine Tippfehler gelten als richtig, mit dem Hinweis "Schreibweise: ...". Wörter unter 5 Buchstaben müssen stimmen, 5
  bis 9 Buchstaben dürfen einen Fehler haben, ab 10 zwei. Es zählt nur, was beim Tippen passiert: Nachbartaste, Dreher,
  doppelter oder fehlender Buchstabe. In den ersten drei Buchstaben gilt fast nichts als Tippfehler, damit Ausgabe und
  Aufgabe verschieden bleiben.
- Nie als Tippfehler gelten Abkürzungen (DSGVO), andere Ziffern (Art. 6 und Art. 7) und alles, was in derselben Aufgabe
  woanders richtig ist.
- Ganz sicher ist das nicht. Gibt es einen echten Begriff, der fast gleich aussieht, gehört er in `falsch`. Bei Grammatik
  und Endungen `streng` nehmen.
- Andere Wörter mit gleicher Bedeutung kennt die Seite nicht. Alle gültigen Antworten in `antworten` angeben, auch
  Kurzformen und Englisch.
- Zahlen: Komma und Punkt gelten beide, `1.500` ist 1500. Als Antwort Kommazahlen am besten so schreiben: `"3,5"`. Fehlt
  die Einheit, gilt es mit Hinweis. Eine falsche Einheit ist falsch.

## Ablauf auf der Seite

- Eine Karte nach der anderen. "Weiß ich nicht" ist ein normaler Knopf. Falsche und unbekannte Karten kommen am Ende der
  Runde nochmal, höchstens drei Versuche. Nie direkt hintereinander: Ist nur noch eine übrig, kommt eine schon gekonnte
  dazwischen.
- Im Ergebnis zählt die erste Antwort. "Falsche nochmal" am Ende ändert daran nichts.
- Nach dem Schließen geht es an derselben Stelle weiter, auch auf einem anderen Gerät.
- Eine neue Aufgabe ersetzt die alte. Wird gerade getippt, erscheint oben "Eine neue Aufgabe ist da" mit einem Knopf,
  sonst wechselt die Seite von selbst. Das Ergebnis der alten Runde bleibt unter `ergebnis/<runde>` liegen.
- Am Ende steht grün: "Gespeichert. Du kannst schließen. Schreib im Chat: fertig". Klappt das Speichern nicht, steht dort
  rot "Nochmal versuchen", die Seite versucht es auch von selbst weiter.

## Ergebnis lesen

`db_get {"slug": "<slug>", "path": "ergebnis/letzte"}`

Zuerst `aufgabe.id` mit der gestellten Aufgabe vergleichen: `letzte` ist die zuletzt bearbeitete Runde. Steht dort eine
andere `id`, ist die neue Runde noch nicht angekommen: Bitte darum, die Seite nochmal zu öffnen und auf "Gespeichert" zu
warten. Ältere Runden zeigt `db_list {"slug": "<slug>", "collection": "ergebnis"}`. `exists: false` heißt: noch nichts
beantwortet.

| Feld | Inhalt |
|---|---|
| `aufgabe` | `id` und `title` |
| `fertig` | `false`: mittendrin aufgehört. Die beantworteten Karten stehen trotzdem da. |
| `gesamt`, `beantwortet` | Zahl der Karten |
| `richtig`, `falsch`, `weiss_nicht`, `offen` | gezählt nach der ersten Antwort. `offen` bewertest du. |
| `uhrzeit` | letztes Speichern, Zeit am Gerät |
| `karten[]` | siehe unten |
| `entwurf` | getippt, aber noch nicht geprüft |
| `fehler` | Karten, die wegen eines Fehlers in der Aufgabe fehlen, mit Grund |

Je Karte:

| Feld | Inhalt |
|---|---|
| `id`, `typ`, `frage` | aus der Aufgabe |
| `ergebnis` | `richtig`, `falsch`, `weiss_nicht`, `offen` oder `fehlt` (noch nicht beantwortet) |
| `antworten[]` | erste Antwort je Lücke: `antwort` (genau so getippt), `richtig`, bei Fehlern `loesung`, bei Tippfehlern `notiz` |
| `tipp` | `true`, wenn der Tipp offen war |
| `versuche`, `sekunden`, `zeit` | Zahl der Versuche, Dauer bis zur ersten Antwort, Zeitpunkt in UTC |
| `wiederholung[]` | spätere Antworten |
| `ablauf` | für die Seite selbst |

Vor dem Bewerten die Antworten unter `falsch` lesen: Eine gültige andere Formulierung, die in `antworten` gefehlt hat,
zählt für den Lernstand als richtig.

## Nicht anfassen

`ergebnis/...` schreibt nur die Seite. Nicht ändern und nicht löschen, sonst geht der Stand einer laufenden Runde
verloren. Bilder, die in der aktuellen Aufgabe stehen, nicht löschen.

## Neue Vorlage nach einem Update

Nur wenn die Änderungen einer Version eine neue Abfrageblatt-Seite nennen: wie in `_assistant/tools/rechenblatt/README.md`,
letzter Abschnitt, mit dem `slug` und der `index.html` des Abfrageblatts. Link, Ergebnisse und Fähigkeiten bleiben erhalten.
