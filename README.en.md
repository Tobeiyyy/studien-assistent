# Study Assistant for Claude and ChatGPT

*Deutsche Version: [README.md](README.md)*

> **Important:** Do **not** upload or drag the zip into a chat, not even in the desktop app. There the assistant can't
> install anything and can't reach Moodle. Unpack it instead and open the folder in the **Claude desktop app**
> (tab Code) or the **ChatGPT desktop app**. The steps are under "Setup".

A study assistant that lives in your study folder:

- **Moodle arrives by itself:** Slides, exercises, announcements, due dates and grades end up in one folder per subject.
- **Everything is searchable:** Claude finds the slide for any topic in seconds and links it for you.
- **Exam practice in the real format:** Claude looks at demo exams and old exams, works out what is likely to come up,
  quizzes you, writes mock exams and grades them (photos of handwritten answers work too).
- **It remembers where you are:** Mistakes, topics and progress are saved for each subject. You can stop at any time
  and pick up later right where you left off.

## What you need

- a Windows PC (or a Mac, which is in beta, see below)
- an AI subscription, **around $20 a month is recommended**:
  - **Claude Pro** (or higher), tested the most. The free Claude plan does not work.
  - or **ChatGPT Plus** (or higher). ChatGPT **Free** works too. It is enough to try things out, but fairly tight for
    real exam preparation.
- about 20 minutes for setup
- if you have one: a tablet, ideally with a pen, for the worksheet (Claude only, see below)

You don't need to program or use a terminal. The assistant installs everything it needs on its own.
For presentations (`/praesi`), PowerPoint is helpful. With it, the assistant checks every slide before you get it.

## Setup (only once)

1. **Install the Claude app.** Download the desktop app:
   https://claude.ai/claude-code/desktop-download?platform=win-x64
   Open the file, install it, open Claude from the Start menu and sign in with your Claude account.
2. **Save the zip.** Download the newest `Studien-Assistent.zip`:
   https://github.com/Tobeiyyy/studien-assistent/releases/latest/download/Studien-Assistent.zip
   Or use the file you were given. Save it in *Downloads*, for example.
3. **Unpack it.** Right-click the zip file → **Extract All…** → next to "Files will be extracted to this folder", click
   **Browse…** and choose where your studies should live (for example *Documents*, or your Google Drive or OneDrive
   folder if you want to study on several devices) → **Extract**.
   You will then have a folder called `Studien-Assistent` there. You can rename it (for example to `Studies`), but
   don't move it into another folder that already has files of yours in it.
4. **Open Claude Code.** In the Claude app, click the **Code** tab at the top of the sidebar.
5. **Choose the folder.** Look below the message box. In the first dropdown (the environment), pick the top entry under
   **Local**. Next to it, click the folder picker → **Open folder…** → select your `Studien-Assistent` folder.
   If Claude asks whether you trust this folder, confirm. It's your own folder.
6. **Start.** Type `/setup` and press Enter.

From here Claude guides you through everything else step by step: installing Python, signing in to Moodle (normally,
in your browser), creating your subject folders, sorting in old exams and downloading everything for the first time.
When Claude asks for permission ("Allow"), it tells you beforehand what it is for. Just allow it.

### With ChatGPT instead of Claude

In the ChatGPT desktop app (Plus recommended, Free works too):

1. **Install the ChatGPT app:** search for "ChatGPT" in the **Microsoft Store**, install it, open it and sign in.
2. **Save and unpack the zip** as above (steps 2 and 3).
3. **Open the folder:** in the ChatGPT app, **Add new project** (or `Ctrl+O`) → choose your `Studien-Assistent` folder.
   If the app asks whether you trust the project, confirm. Otherwise the assistant can't start its own helpers without
   asking you each time.
4. **Start:** just type `setup` and press Enter.
5. **Allow the automatic download:** at the end of setup, ChatGPT shows **Review hooks** next to the message box (you
   also find it under **Settings → Hooks**). Click it and trust the entry `auto_check.py`. Without this, new things
   from Moodle only arrive when you type `sync`.

In ChatGPT you write commands without a sign in front, so `klausur KoRe` instead of `/klausur KoRe`. You can also pick
them from a list with `@`.

### On a Mac (beta)

It works the same way, with three differences: you get the Claude app at
https://claude.ai/claude-code/desktop-download?platform=mac, you unpack the zip with a double-click, and when you log in
to Moodle the browser asks about "Studien-Assistent Login" instead of a Python program. Allow it. If Python is missing,
the assistant sends you to the installer on python.org.

## Using it

**One session per subject.** For each subject you study, click **+ New** in the Claude app (or press `Ctrl+N`), choose
your study folder again (step 5) and type `/klausur KoRe`, for example. This way each conversation stays on one
subject. Your progress is stored in the folder, so you can close any session at any time and continue later in a new
one. For general things ("What's due?", "What's new?"), just open a short new session in the study folder. That keeps
your subject sessions on topic.

The command names are German, but you never need them: asking in plain English works too, and the assistant answers in
your language.

| Command | What for |
|---|---|
| `/hilfe` | Help: an overview of your next exams and due dates, and what makes sense to do now |
| `/sync` | Get new things from Moodle and pick up new files (for example old exams) |
| `/klausur <Fach>` | Exam (Klausur): practice in the format of the real exam. `<Fach>` means the subject |
| `/klausur <Fach> analyse` | Exam analysis: which topics will surely or probably come up |
| `/klausur <Fach> plan` | Exam study plan up to the exam date |
| `/klausur <Fach> quiz` | Exam quiz: one question after another, aimed at your weak spots |
| `/klausur <Fach> probe` | Mock exam: a new one with solutions, then grading |
| `/klausur <Fach> auswerten` | Exam grading: get your answers (text or photos) marked |
| `/lernzettel <Fach oder Datei>` | Study sheet: a compact one made from the slides. Use a subject or a file |
| `/praesi <Arbeitsblatt oder Thema>` | Slides: a PowerPoint presentation with real diagrams and speaker notes, for example for a class talk. Use a worksheet or a topic |
| `/setup` | Add to your setup (new semester, hand in old exams later) |
| `/update` | Show what is new in the latest version and install it after you say yes |

Everything also works without a command. Just ask normally, for example:

- "What's due by next week?"
- "Summarize today's KoRe slides for me."
- "What's new on Moodle?"
- "Explain contribution margin to me." / "Where was the slide about TCP?"
- "Make me a mock exam for OOP."

**New material comes on its own:** as soon as you write to Claude and the last download is more than 6 hours old, it
fetches new Moodle material in the background, also in sessions you have had open for a while. Your PC does not need to
stay on all the time for this.

**Subjects without Moodle** (for example through GitHub, Teams or email) work too: just tell Claude where the material
comes from. It fetches GitHub repos itself. Otherwise, put the files into the subject's folder.

**Old exams (Altklausuren):** where you get them depends on your programme and year. Usually it is a folder that your
year group shares (Google Drive, OneDrive, Discord, WhatsApp). Ask students from higher semesters or your year's group
chat. Then just copy them into the `Altklausuren` folder and type `/sync`.

### Quiz page (Abfrageblatt): on your phone, PC or tablet

With Claude, you practise terms, gap texts, code with gaps, images to label and choice questions on your own page in the
browser, for example in the warm-up:

1. At the first suitable round, Claude creates your quiz page and sends you the link. It always stays the same.
2. Open it on any device and sign in with the same Claude account.
3. After each card you see whether it is right. Wrong cards come back at the end.
4. When the page says "Gespeichert" (saved), write "fertig" or "done" in the chat. Claude looks at your mistakes and
   remembers them.

The buttons on the page are in German. Would you rather be quizzed in the chat? Just say so. In ChatGPT, quizzes always run
in the chat.

### Worksheet (Rechenblatt): draw and calculate on your tablet

With Claude and a tablet, you solve everything that makes more sense drawn than typed on squared paper in the browser:
diagrams and models, network plans, sketches, tables and calculations.

1. At the first suitable task, Claude asks whether you have a tablet and creates your worksheet.
2. Open the link on the tablet and sign in with the same Claude account. The link always stays the same.
3. The task is already on the sheet. Write straight into it with a pen or your finger.
4. Tap **Fertig** (done), wait for the green check, then write "fertig" or "done" in the chat. Claude reads your solution
   and grades it.

Mock exams with such tasks work this way too. The buttons on the page are in German. Without a tablet, or with
ChatGPT, you work on paper and send a photo. Got a tablet later? Just say "I have a tablet now".

## Where everything is

File and folder names are German. They stay as they are.

- `Semester …/<Fach>/`: your Moodle material, one folder per subject. `Moodle-Infos.md` inside it: announcements, due
  dates, grades
- `Altklausuren/`: old exams
- `_assistant/notes/<Fach>/`: everything Claude makes for you (study sheets, mock exams, analyses)
- `_assistant/lernstand/<Fach>.md`: your progress and your typical mistakes
- `_assistant/STATUS.md`: exam dates and due dates

## Privacy

Your Moodle login is stored only on your PC (outside the study folder) and is never shown to Claude. Claude only reads
the files in this folder that it is working with. Your quiz page and your worksheet are private pages in your
Claude account. The tasks and answers on them are stored with Claude, and only you can see them unless you share the pages.
Updates come only from
github.com/Tobeiyyy/studien-assistent and are never installed without your yes.

## Updating

When there is a new version, Claude tells you once. Then type `/update` (ChatGPT: `update`): Claude shows what is new
and installs it only after you say yes. Only the assistant's own files are replaced. Your material, your progress and
your settings stay, and the old files are backed up to `_assistant\backup` first. All versions and changes:
https://github.com/Tobeiyyy/studien-assistent/releases

**Did you get the assistant before version 1.0 (you have no `/update` yet)?** Do this once: copy the folders
`.claude\skills`, `.agents\skills` and `_assistant\tools` from the new zip into your study folder and replace the old
ones. Then open a new session and type `/update`. From then on everything goes through `/update`.

## License

MIT (see `LICENSE`): you may use, change and share the assistant freely.
