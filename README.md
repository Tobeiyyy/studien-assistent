# Studien-Assistent für Claude und ChatGPT

*English version: [README.en.md](README.en.md)*

> **Wichtig:** Die Zip **nicht** in einen Chat hochladen oder hineinziehen – auch nicht in der Desktop-App. Dort kann der Assistent nichts
> installieren und nicht auf Moodle zugreifen. Stattdessen entpacken und den Ordner in der **Claude-Desktop-App**
> (Tab Code) oder der **ChatGPT-Desktop-App** öffnen – Schritt für Schritt unter „Einrichtung“.

Ein Lern-Assistent, der in deinem Studienordner lebt:

- **Moodle kommt automatisch:** Folien, Übungen, Ankündigungen, Abgabetermine und Noten landen in einem Ordner pro Fach.
- **Alles ist durchsuchbar:** Claude findet die Folie zu jedem Thema in Sekunden und verlinkt sie dir.
- **Prüfungstraining im echten Format:** Claude schaut sich Demo- und Altklausuren an, erkennt, was wahrscheinlich
  drankommt, fragt dich ab, schreibt Probeklausuren und korrigiert sie (auch Fotos von handschriftlichen Lösungen).
- **Er merkt sich, wo du stehst:** Fehler, Themen und Fortschritt pro Fach werden gespeichert – du kannst jederzeit
  aufhören und später nahtlos weitermachen.

## Was du brauchst

- einen Windows-PC (oder einen Mac – Beta, siehe unten)
- ein KI-Abo, **empfohlen um die 20 $ im Monat**:
  - **Claude Pro** (oder höher) – am besten getestet; mit dem Gratis-Plan von Claude geht es nicht
  - oder **ChatGPT Plus** (oder höher) – ChatGPT **Gratis** geht auch, reicht zum Ausprobieren, für echte
    Prüfungsvorbereitung aber eher knapp
- ca. 20 Minuten für die Einrichtung
- wenn du hast: ein Tablet, am besten mit Stift, für das Rechenblatt (nur mit Claude, siehe unten)

Programmieren oder ein Terminal brauchst du nicht. Der Assistent installiert alles Nötige selbst.
Für Präsentationen (`/praesi`) ist PowerPoint hilfreich – dann prüft der Assistent jede Folie, bevor du sie bekommst.

## Einrichtung (einmalig)

1. **Claude-App installieren.** Lade die Desktop-App herunter:
   https://claude.ai/claude-code/desktop-download?platform=win-x64
   Datei öffnen, installieren, Claude über das Startmenü öffnen und mit deinem Claude-Konto anmelden.
2. **Zip speichern.** Lade die neueste `Studien-Assistent.zip` herunter – 
   https://github.com/Tobeiyyy/studien-assistent/releases/latest/download/Studien-Assistent.zip – oder nimm die Datei,
   die du bekommen hast. Speichere sie z.B. in *Downloads*.
3. **Entpacken.** Rechtsklick auf die Zip-Datei → **Alle extrahieren…** → bei „Dateien werden in diesen Ordner
   extrahiert“ auf **Durchsuchen…** klicken und den Ort wählen, wo dein Studium liegen soll (z.B. *Dokumente*, oder
   dein Google-Drive-/OneDrive-Ordner, wenn du auf mehreren Geräten lernen willst) → **Extrahieren**.
   Danach gibt es dort einen Ordner `Studien-Assistent`. Du kannst ihn umbenennen (z.B. `Studium`), aber nicht
   in einen anderen Ordner hineinschieben, der schon Dateien von dir enthält.
4. **Claude Code öffnen.** In der Claude-App oben in der Seitenleiste auf den Tab **Code** klicken.
5. **Ordner wählen.** Unten beim Eingabefeld: im ersten Auswahlfeld (Umgebung) den obersten Eintrag unter **Local**
   wählen. Daneben auf die Ordner-Auswahl klicken → **Open folder…** → deinen `Studien-Assistent`-Ordner auswählen.
   Falls Claude fragt, ob du diesem Ordner vertraust: bestätigen – der Ordner ist ja deiner.
6. **Los geht’s.** Tippe `/setup` und drück Enter.

Ab hier führt dich Claude Schritt für Schritt durch alles Weitere: Python installieren, bei Moodle anmelden (ganz
normal im Browser), deine Fächer-Ordner anlegen, Altklausuren einsortieren und alles zum ersten Mal herunterladen.
Wenn Claude um Erlaubnis fragt („Allow“), sagt er dir vorher, wofür – einfach erlauben.

### Mit ChatGPT statt Claude

In der ChatGPT-Desktop-App (Plus empfohlen, Gratis geht auch):

1. **ChatGPT-App installieren:** im **Microsoft Store** nach „ChatGPT“ suchen, installieren, öffnen und anmelden.
2. **Zip speichern und entpacken** wie oben (Schritte 2 und 3).
3. **Ordner öffnen:** in der ChatGPT-App **Add new project** (oder `Strg+O`) → deinen `Studien-Assistent`-Ordner wählen.
   Wenn die App fragt, ob du dem Projekt vertraust: bestätigen – sonst darf der Assistent seine eigenen Helfer nicht
   ohne Nachfrage starten.
4. **Los geht’s:** einfach `setup` schreiben und Enter.
5. **Automatischen Abruf freigeben:** Am Ende der Einrichtung zeigt ChatGPT beim Eingabefeld **Review hooks** (auch unter
   **Settings → Hooks**). Anklicken und dem Eintrag `auto_check.py` vertrauen – sonst kommt Neues von Moodle nur mit `sync`.

Befehle schreibst du in ChatGPT ohne Zeichen davor – also `klausur KoRe` statt `/klausur KoRe`. Mit `@` kannst du sie auch
aus einer Liste auswählen.

### Am Mac (Beta)

Geht genauso, mit drei Unterschieden: Die Claude-App gibt es unter
https://claude.ai/claude-code/desktop-download?platform=mac, die Zip entpackst du mit einem Doppelklick, und beim
Moodle-Login fragt der Browser nach „Studien-Assistent Login“ statt nach einem Python-Programm – erlauben. Fehlt Python,
schickt dich der Assistent zum Installer von python.org.

## Benutzung

**Pro Fach eine eigene Session.** Für jedes Fach, das du lernst, in der Claude-App auf **+ New** klicken (oder
`Strg+N`), wieder deinen Studienordner wählen (Schritt 5) und z.B. `/klausur KoRe` tippen. So bleibt jede
Unterhaltung bei einem Fach. Dein Fortschritt liegt im Ordner – du kannst jede Session jederzeit schließen und später
in einer neuen weitermachen. Für Allgemeines („Was ist fällig?“, „Was gibt’s Neues?“) einfach eine kurze neue Session
im Studienordner öffnen – so bleiben die Fach-Sessions beim Thema.

| Befehl | Wofür |
|---|---|
| `/hilfe` | Überblick: nächste Prüfungen und Abgaben, was jetzt sinnvoll ist |
| `/sync` | Neues von Moodle holen und neue Dateien (z.B. Altklausuren) erfassen |
| `/klausur <Fach>` | Prüfungstraining im Format der echten Klausur |
| `/klausur <Fach> analyse` | Welche Themen sicher / wahrscheinlich drankommen |
| `/klausur <Fach> plan` | Lernplan bis zum Prüfungstermin |
| `/klausur <Fach> quiz` | Eine Aufgabe nach der anderen, gezielt auf deine Schwächen |
| `/klausur <Fach> probe` | Neue Probeklausur mit Lösung, danach korrigieren |
| `/klausur <Fach> auswerten` | Deine Lösung (Text oder Fotos) korrigieren lassen |
| `/lernzettel <Fach oder Datei>` | Kompakter Lernzettel aus den Folien |
| `/praesi <Arbeitsblatt oder Thema>` | PowerPoint-Präsentation mit echten Diagrammen und Sprechernotizen, z.B. für ein Referat |
| `/setup` | Einrichtung ergänzen (neues Semester, Altklausuren nachreichen) |
| `/update` | Zeigen, was in der neuesten Version neu ist, und sie nach deinem Ja installieren |

Ohne Befehl geht auch alles – einfach normal fragen, zum Beispiel:

- „Was ist bis nächste Woche alles fällig?“
- „Fass mir die Folien von heute in KoRe zusammen.“
- „Was gibt’s Neues auf Moodle?“
- „Erklär mir den Deckungsbeitrag.“ / „Wo war die Folie zu TCP?“
- „Mach mir eine Probeklausur für OOP.“

**Neues kommt von selbst:** Sobald du Claude schreibst und der letzte Abruf älter als 6 Stunden ist, holt er im
Hintergrund neue Moodle-Unterlagen – auch in Sessions, die du schon länger offen hast. Dein PC muss dafür nicht dauernd laufen.

**Fächer ohne Moodle** (z.B. über GitHub, Teams oder E-Mail) gehen auch: einfach Claude sagen, woher die Unterlagen
kommen – GitHub-Repos holt er selbst, sonst legst du die Dateien in den Ordner des Fachs.

**Altklausuren:** Woher die kommen, ist je nach Studium und Jahrgang verschieden – meist ein Ordner, der im Jahrgang
geteilt wird (Google Drive, OneDrive, Discord, WhatsApp). Frag ältere Semester oder deine Jahrgangsgruppe. Dann
einfach in den Ordner `Altklausuren` kopieren und `/sync` tippen.

### Abfrageblatt: abfragen lassen am Handy, PC oder Tablet

Mit Claude übst du Begriffe, Lückentexte, Code mit Lücken, Bilder zum Beschriften und Auswahlfragen auf einer eigenen Seite im
Browser, zum Beispiel beim Aufwärmen:

1. Bei der ersten passenden Runde legt dir Claude dein Abfrageblatt an und schickt dir den Link. Er bleibt immer gleich.
2. Öffne ihn auf einem Gerät deiner Wahl. Melde dich dort mit demselben Claude-Konto an.
3. Du siehst nach jeder Karte, ob es stimmt. Falsche Karten kommen am Ende nochmal.
4. Steht am Ende „Gespeichert“, schreib im Chat „fertig“. Claude schaut sich deine Fehler an und merkt sie sich.

Du willst lieber im Chat abgefragt werden? Sag es einfach. In ChatGPT läuft die Abfrage immer im Chat.

### Rechenblatt: zeichnen und rechnen am Tablet

Mit Claude und einem Tablet löst du alles, was gezeichnet mehr Sinn ergibt als getippt, auf einem karierten Blatt im
Browser: Diagramme und Modelle, Netzpläne, Skizzen, Tabellen und Rechnungen.

1. Bei der ersten passenden Aufgabe fragt Claude nach deinem Tablet und legt dir dein Rechenblatt an.
2. Öffne den Link am Tablet und melde dich mit demselben Claude-Konto an. Der Link bleibt immer gleich.
3. Die Aufgabe steht schon auf dem Blatt. Schreib mit Stift oder Finger direkt hinein.
4. Tipp auf **Fertig**, warte auf den grünen Haken und schreib im Chat „fertig“. Claude liest deine Lösung und korrigiert sie.

Auch Probeklausuren mit solchen Aufgaben laufen so. Ohne Tablet oder mit ChatGPT arbeitest du auf Papier und schickst ein Foto.
Du hast später doch ein Tablet? Sag einfach „ich habe jetzt ein Tablet“.

## Was wo liegt

- `Semester …/<Fach>/` – deine Moodle-Unterlagen; `Moodle-Infos.md` darin: Ankündigungen, Abgaben, Noten
- `Altklausuren/` – alte Prüfungen
- `_assistant/notes/<Fach>/` – alles, was Claude für dich erstellt (Lernzettel, Probeklausuren, Analysen)
- `_assistant/lernstand/<Fach>.md` – dein Fortschritt und deine typischen Fehler
- `_assistant/STATUS.md` – Prüfungstermine und Abgaben

## Datenschutz

Dein Moodle-Zugang wird nur auf deinem PC gespeichert (nicht im Studienordner) und nie an Claude gezeigt. Claude liest
nur die Dateien in diesem Ordner, mit denen er gerade arbeitet. Dein Abfrageblatt und dein Rechenblatt sind private
Seiten in deinem Claude-Konto. Aufgaben und Antworten darauf liegen bei Claude und sind nur für dich sichtbar, solange du
die Seiten nicht teilst. Updates kommen nur von
github.com/Tobeiyyy/studien-assistent und werden nie ohne dein Ja installiert.

## Update

Gibt es eine neue Version, sagt dir Claude einmal Bescheid. Tippe dann `/update` (ChatGPT: `update`): Claude zeigt,
was neu ist, und installiert erst nach deinem Ja. Ersetzt werden nur die Dateien des Assistenten selbst – deine
Unterlagen, dein Fortschritt und deine Einstellungen bleiben, und die alten Dateien werden vorher in
`_assistant\backup` gesichert. Alle Versionen und Änderungen: https://github.com/Tobeiyyy/studien-assistent/releases

**Du hast den Assistenten schon vor Version 1.0 bekommen (bei dir gibt es noch kein `/update`)?** Einmalig: aus der
neuen Zip die Ordner `.claude\skills`, `.agents\skills` und `_assistant\tools` in deinen Studienordner kopieren und
ersetzen, dann eine neue Session öffnen und `/update` tippen. Ab dann geht alles über `/update`.

## Lizenz

MIT (Datei `LICENSE`): Du darfst den Assistenten frei nutzen, ändern und weitergeben.
