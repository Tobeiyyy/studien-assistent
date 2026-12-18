# Änderungen

Jede Version steht auch unter https://github.com/Tobeiyyy/studien-assistent/releases – von dort holt `/update` sie.

## 1.1.1 – 2026-12-18

**Behoben: Sprechernotizen in `/praesi`-Präsentationen waren unsichtbar.** Die Notizen standen in der Datei, aber das
Notizfeld hatte die Größe 0 × 0 – in PowerPoint blieben Notizansicht und Referentenansicht leer. Jetzt hat das Feld
eine echte Größe, und jede Zeile ist ein eigener Absatz. Präsentationen, die du schon gebaut hast: einfach neu bauen.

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
