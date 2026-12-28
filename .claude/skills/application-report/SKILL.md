---
name: application-report
description: "Progress report on all job applications: numbers, callback rate, follow-ups due, recurring gaps and suggested rule changes. Use when the user asks for an application report, or when the scheduled report task runs. Not for a single application (use /apply) and not for interview preparation."
---

# Application Report

## Steps
1. **Get today's date** and look for the newest `04-reports/YYYY-MM-DD.md`.
2. **Scheduled runs only:** if the newest report is less than 12 days old, reply "No report due" with the date of the last one, and stop. When the user asks for a report, always continue.
3. **Run the `application-reporter` agent.** Give it only today's date, the project folder and the path of the newest report from an earlier day, if there is one. If the agent is not available, follow `.claude/agents/application-reporter.md` yourself and say so.
4. **Check the numbers** against `application-tracker.md` and, if it exists, `kpi-log.md`. If one is wrong, correct it and say which.
5. **Save the report** as `04-reports/YYYY-MM-DD.md`. If that file exists, ask before replacing it. In a scheduled run, stop instead.
6. **Show the report in the chat**, then list the suggested rule changes and ask which ones to approve.

## Rules
- The report file is the only file this skill creates. Never change the tracker, `kpi-log.md`, CVs, job descriptions or `CLAUDE.md`.
- Change a rule only after the user approves the exact wording.
- Never send a message. If a follow-up is due, ask the user for an update on that application.
- Reports contain personal data. Never commit or publish them.
