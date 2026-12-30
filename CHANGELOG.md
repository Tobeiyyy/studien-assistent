# Änderungen

Jede Version steht auch unter https://github.com/Tobeiyyy/studien-assistent/releases – von dort holt `/update` sie.

## 1.5.0 – 2026-12-30

**Neu: zwei Blätter zum Üben, das Abfrageblatt und das Rechenblatt.** Beide sind private Seiten in deinem Claude-Konto. Der
Assistent stellt die Aufgaben darauf, liest deine Antworten und korrigiert.

- **Abfrageblatt:** Lückentexte, Begriffe, Code mit Lücken, Bilder beschriften, Auswahlfragen, Zuordnen und Reihenfolgen. Du
  siehst nach jeder Karte, ob es stimmt. Falsche Karten kommen am Ende nochmal. Geht am Handy, PC und Tablet.
- **Rechenblatt:** Wer ein Tablet hat, kann direkt auf kariertem Papier zeichnen und rechnen. Für alles, was gezeichnet mehr
  Sinn ergibt als getippt: Diagramme und Modelle (ER, UML, BPMN), Netzpläne, Skizzen, Tabellen und Rechnungen. Der Assistent
  liest deine Handschrift, auch in der Probeklausur.
- Du musst nichts einrichten. Der Assistent legt dir jede Seite an, sobald die erste passende Aufgabe kommt. Fürs Rechenblatt
  fragt er vorher einmal nach einem Tablet.
- Erklärungen und "Warum"-Fragen bleiben im Chat. Willst du auch lieber im Chat abgefragt werden, sag es einfach.
- Ohne Tablet zeichnest und rechnest du wie bisher auf Papier und schickst ein Foto. In ChatGPT bleibt alles wie bisher.

## 1.4.0 – 2026-12-23

**Neu: der Assistent auf Englisch, und am Mac als Beta.** Dazu Korrekturen aus einem kompletten Test mit einer frischen Kopie.

- Englische Anleitung (`README.en.md`). Wer nicht auf Deutsch lernt, bekommt auch `Moodle-Infos.md` und die Abruf-Übersicht
  auf Englisch. Die Befehle heißen weiter `/klausur`, `/lernzettel` usw.
- Mac (Beta): Einrichtung, Moodle-Login, Abruf und Suche. Folien-Vorschau in `/praesi` und der 4-Stunden-Abruf bleiben Windows.
- ChatGPT: Die App hat die Eingabe geändert. Befehle schreibst du dort jetzt einfach ohne Zeichen (`setup`, `klausur KoRe`).
  Neu in der Anleitung: Der automatische Abruf muss einmal über **Review hooks** freigegeben werden, sonst läuft er nie.
- Klare Meldung statt Fehlertext, wenn der Moodle-Login im Browser nicht abgeschlossen wird, die Moodle-Adresse nicht
  stimmt oder Moodle gerade gewartet wird.
- Ab dem 10. Semester wird das richtige Semester als aktuell erkannt.
- Bilder aus Word-Dateien ohne Bilder: kein Absturz mehr (`/praesi`).
- Sicherheit: `git pull` für Fächer mit Git-Repo fragt jetzt nach Erlaubnis. Die alte Freigabe war zu weit gefasst.
- Lizenz: MIT. Du darfst den Assistenten frei nutzen, ändern und weitergeben.
- Einrichtung auf Intel-Macs: nimmt die fertige Version der PDF-Bibliothek, statt sie minutenlang selbst zu bauen.

## 1.3.0 – 2026-12-18

**Neu in `/praesi`: Zeichnungen statt Aufzählungen.** Wenn eine Präsentation einen Ablauf erklärt (einen Algorithmus,
einen Prozess, wie eine Zahl zustande kommt), zeichnet der Assistent ihn jetzt. Alles besteht aus echten
PowerPoint-Formen: Du kannst jede Linie und jeden Punkt verschieben, umfärben oder löschen.

- Neuer Folientyp `flow`: 2–4 Karten nebeneinander mit Pfeilen, in jeder eine kleine Zeichnung und ein, zwei Sätze
  darunter. Als Zeichnung gibt es einen kleinen Graphen (Punkte und Verbindungen, alt gestrichelt, neu farbig, mit
  Beschriftung wie „Länge 8,79“), eine große Zahl oder einen Würfel für „Zufall“.
- Die Folie mit gezeichneten Touren (`tours`) kann jetzt eine große Zeichnung links und Stichpunkte rechts zeigen,
  auf Wunsch mit einer großen Kennzahl darunter.
- Die Titelfolie kann die eigenen Daten als helle Linienzeichnung neben dem Titel tragen.
- Gezeichnet wird nur aus echten Daten oder aus einem kleinen Beispiel, das der Assistent selbst durchrechnet und
  prüft – keine ausgedachten Grafiken und keine reine Deko.

Entstanden ist das aus einer echten Gruppenpräsentation zu Tourenplanung (TSP). Dort hatten wir die Zeichnungen erst
von Hand gebaut, und sie kamen gut an. Jetzt kann der Skill sie selbst erstellen.

## 1.2.0 – 2026-12-18

**`/praesi` ist zurück auf der ersten Fassung, weil die Erweiterungen aus 1.1.0 schlechter waren.** In 1.1.0 kamen
Funktionen aus dem Präsentations-Skill eines Kollegen dazu. Beim ersten echten Einsatz (eine bewertete
Gruppenpräsentation) haben wir die alte und die neue Fassung Folie für Folie verglichen. Die alte war klar besser:
weniger Pflichtfolien, mehr Platz für den Inhalt, Grafiken, die du in PowerPoint noch bearbeiten kannst. Deshalb
nehmen wir 1.1.0 zurück. `/praesi` ist jetzt wieder so, wie es vor der Erweiterung war (das war bisher nicht öffentlich).

Wieder entfernt:
- die Quellenfolie (APA) und die KI-Dokumentationsfolie im Anhang
- Klick-Animationen, Folienübergänge und Diagramme, die sich Balken für Balken aufbauen
- die Bild-Folie mit „Abb. N“ und Pflicht-Quelle, Quellenzeilen unter Diagrammen
- den Abbruch des Baus bei zu langen Texten (ob Text passt, sieht Claude weiterhin auf den gerenderten Folien)
- Kopfzeilen und „[Klick N]“-Marken in den Sprechernotizen

Behoben: Sprechernotizen waren in PowerPoint unsichtbar. Der Text stand in der Datei, aber das Notizfeld hatte die
Größe 0 × 0, so dass Notizansicht und Referentenansicht leer blieben. Der Fehler kommt aus der verwendeten Bibliothek
und steckte in beiden Fassungen. Jetzt hat das Feld eine echte Größe.

Wenn du mit 1.1.0 schon eine Präsentation gebaut hast: Die fertige .pptx bleibt, wie sie ist. Ihre `.spec.json` lässt
sich nur noch bauen, wenn du die Folien vom Typ `sources`, `ai` und `image` herausnimmst. Felder wie `clicks`,
`build` oder `source` werden einfach ignoriert.

## 1.1.0 – 2026-12-17

**Neu: Präsentationen mit `/praesi`.** Aus einem Arbeitsblatt, einer Fallstudie oder einem Datensatz baut der
Assistent eine PowerPoint-Präsentation zum Vortragen: eine Aussage pro Folie, echte PowerPoint-Diagramme, die du noch
bearbeiten kannst, Kennzahlen-Karten, KPI-Tabelle, Empfehlungen und Sprechernotizen mit den Formulierungen aus der LV.

- Werte, die aus einem Bild abgelesen sind, werden als „(approx.)“ markiert – nur Zahlen aus Tabellen gelten als exakt.
- Quellenfolie nach APA 7 und eine Folie zur KI-Dokumentation (Werkzeug, Zeitraum, Verwendung, deine Prompts wörtlich);
  dort steht „Kontrolle: noch offen“, bis du sagst, dass du den Inhalt geprüft hast.
- Für Referate auf Wunsch Klick-Animationen und Folienübergänge; Diagramme können sich Kategorie für Kategorie aufbauen,
  und die Sprechernotizen zeigen, wo geklickt wird.
- Bilder mit nummerierter Beschriftung („Abb. 1: …“) und Quellenzeile; selbst gezeichnete Diagramme (SVG) zeigen auch
  in Google Slides und älterem PowerPoint.
- Zu lange Texte stoppen den Bau mit einer Liste – nichts wird klein gequetscht. Mit PowerPoint am PC schaut sich der
  Assistent jede Folie als Bild an, bevor du die Datei bekommst.
- Braucht Node.js; fehlt es, fragt der Assistent, bevor er es installiert. Die Präsentation landet in
  `_assistant/notes/<Fach>/`, nie in den Fach-Ordnern.

## 1.0.0 – 2026-12-16

**Neu: Updates mit `/update`.** Gibt es eine neue Version, sagt Claude einmal Bescheid. `/update` zeigt, was neu ist,
und installiert erst nach deinem Ja – nur die Dateien des Assistenten, nie deine Unterlagen, deinen Lernstand oder
deine Einstellungen. Die alten Dateien werden vorher gesichert.

- Allgemeine Regeln liegen jetzt in `_assistant/RULES.md`, persönliche Angaben (Name, Fächer, Ordner) in `AGENTS.md` –
  so erreichen Verbesserungen auch Leute, die schon eingerichtet sind. Ältere Installationen baut `/update` einmal um.
- Moodle-Hook liegt jetzt in der persönlichen `.claude/settings.local.json` und überlebt Updates.
- Wiederholung am Anfang jedes Fachblocks, ca. 10 Minuten (offene Fehler, Vortag, ältere Themen im Wechsel) –
  beim Setup einstellbar, jederzeit änderbar.
- Übungsfragen nie mehr mit Auswahl-Buttons (die verrieten die Antwort); Multiple Choice als Text a), b), c).
- Graue Eingabe-Vorschläge („Tab“) im Studienordner aus – sie haben beim Quiz die Antwort vorgeschlagen.
- Freigabe für `pip install` nur noch für die zwei Setup-Befehle.
- Indexer überspringt `.obsidian` und `.trash`; die Anleitung nennt alle indexierten Dateitypen (auch eigene Notizen).
- Hinweis, wenn die Zip in einen Chat hochgeladen wird; vor dem Setup erledigt der Assistent keine anderen Aufgaben.
- Hook läuft ohne Shell und ohne Konsolenfenster; erst nach der Python-Installation eingeschaltet.
- README: Warnung vor Chat-Upload, kurze Session für Allgemeines, vollständige Update-Anleitung.

## 0.9 – 2026-12-02

Erste Version, als Zip weitergegeben.
