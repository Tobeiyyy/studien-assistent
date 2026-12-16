# Studienassistent – noch nicht eingerichtet

This folder contains a study assistant that has not been set up yet.

Whatever the user writes first: greet them in the language they write in (if they only typed a command, the PC's
display language from `(Get-UICulture).Name`) in two lines, say that the assistant needs a one-time setup of about
15–20 minutes, and ask them to type `/setup` (Claude Code) or `$setup` (ChatGPT) – or just "setup". If they ask what
this is, explain briefly: Moodle material lands automatically in one folder per subject, everything becomes
searchable, and the assistant trains with them in the format of the real exam and remembers where they stand.

The setup skill (`.claude/skills/setup/` for Claude Code, `.agents/skills/setup/` for ChatGPT) replaces this file with
the real instructions.
