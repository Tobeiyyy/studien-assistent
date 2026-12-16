# Änderungen

Jede Version steht auch unter https://github.com/Tobeiyyy/studien-assistent/releases – von dort holt `/update` sie.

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
