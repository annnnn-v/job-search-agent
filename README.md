# Job Search Agent

An AI agent workflow for job applications, built in [Claude Code](https://claude.com/claude-code). It analyzes a job description, drafts a tailored CV, has separate agents review it and check its facts, and tracks the application. A person approves every CV before it is saved.

It is made of written rules, two commands, three agents and three skills. There is no application code, only two small scripts.

> This is a cleaned version of a workflow I use myself. All personal data has been removed, and the example is fictional.

## The problem

A chat assistant can write a CV quickly, but for real applications I needed more control:

- It guessed missing information instead of asking.
- It reviewed its own work and tended to be satisfied with it.
- It could make experience sound stronger than it was.
- Rules and results were lost between chats.

## How it works

```mermaid
flowchart TD
    Q["/compare-jobs<br/>(optional, 2 to 4 roles at one company)"] -. "user picks one role" .-> A
    A["/apply with job description, country and track"] --> B{"All three inputs clear?"}
    B -- No --> C["Stop and ask"]
    C --> B
    B -- Yes --> D["Job analysis, salary range and fit check"]
    D --> E["Clarifying questions"]
    E --> F["Tailored CV draft"]
    F --> G["Review by a separate agent"]
    G --> RQ["User answers the reviewer's open questions"]
    RQ --> H["Final CV"]
    H --> FC["Fact check by a separate agent"]
    FC --> RC["Corrections and short re-check"]
    RC --> I{"Approved by a person?"}
    I -- Changes needed --> H
    I -- Yes --> J["Save files"]
    J --> K["Application result"]
    J -- "adds row: CV ready" --> T[("application-tracker.md")]
    K -- "updates status" --> T
    T -- "after a callback or rejection" --> L["Look for patterns and suggest better rules"]
    T -- "every two weeks or on request" --> R["Report by a separate read-only agent"]
    R -- suggestions --> L
    L --> N{"Rule change approved by a person?"}
    N -- Yes --> U["Update the rules for the next application"]
    N -- No --> V["Keep the current rules"]
    J -- "adds row: minutes, fixes, approval" --> KL[("kpi-log.md")]
    KL --> R
    J -- writes --> S[("Shared files<br/>03-applications/<br/>Company_Role/")]
    S -. "reads on demand" .-> P["interview-prep skill<br/>(only after a callback)"]
```

### How changes are published

Applications are never published. Rules and documentation are, and a script checks them first.

```mermaid
flowchart LR
    A["Approved change"] --> B{"safe-push.sh: personal data found?"}
    B -- "Yes, or check failed" --> C["Stop, commit nothing, show the lines"]
    C -- "fix the cause" --> B
    B -- No --> D["Commit and push"]
```

[ARCHITECTURE.md](ARCHITECTURE.md) shows each part's task, a permissions matrix, the handovers between stages and what happens when something fails.

## Design decisions

| Decision | Why |
|---|---|
| **Stop when an input is missing** | A wrong guess about the country or role type makes everything after it wrong. |
| **Separate reviewer agent** | It is given only the job description, the CV, and the country and track with their guidance. It is not told the first agent's score or the discussion. |
| **Facts only** | Fixes may use only facts from the CV or the person's answers. Real gaps are named, not hidden. |
| **Separate fact-check agent** | The reviewer never sees the master CV, so it cannot notice an unsupported claim. The fact-checker compares every claim with the master CV, the profile and the person's answers. |
| **Human approval** | Nothing is saved and no rule changes without a clear yes. |
| **Check the files before saying "done"** | The agent must confirm that the files and the tracker row exist. |
| **Interview preparation kept separate** | `/apply` follows fixed steps with approval points, while `interview-prep` runs only after a callback. They are connected through the files in `03-applications/Company_Role/`, so preparation starts from the approved CV and does not depend on an earlier chat. |
| **One tracker for all results** | Every application has one row with its status, estimated score and main gap. Follow-up reminders and the search for patterns use the same data. |
| **Read-only report agent** | It can read the tracker but has no tools to change it. It shows the numbers behind every rate and calls a pattern from fewer than about 10 results an early signal. |
| **Check before publishing** | A script searches files, file names and commits for listed words, companies from the tracker, email addresses and phone numbers. If it finds one, it stops before committing. |
| **Personal data in a separate file** | Rules can be shared, while `profile.md` stays on the computer. It also holds the countries and tracks, so other people can use the same rules for their own job search. |

## How I measure it

I record four things for each application: active and total minutes, reviewer fixes kept in the approved CV, how much I changed before approval, and later the result. A script calculates the minutes from the message times in the session log: active time runs from the end of each reply to the next message, and total time includes waiting for the agent. Breaks and other topics are left out. Work outside the chat is not measured. The public version can also count unsupported claims found by a separate fact-check agent. Callback rate depends on many things, so I do not treat it as proof that the workflow helps. I will publish totals, without company names, after about 10 applications.

## Example

The [`example`](example/) folder shows the review step with an invented person and company:

1. [Job description](example/job-description.txt)
2. [CV draft](example/cv-draft.md) with some deliberately weak lines
3. [Review](example/review.md) written by the reviewer agent

## Set up

1. Install Claude Code and copy this repository.
2. Open Claude Code in the folder and run `/setup`. It asks for your countries, types of role and experience, shows you a draft of `profile.md` and creates the folders. You can also give it the answers directly:

```text
/setup Countries: Netherlands and Spain | Roles: data analyst, junior data scientist
```

3. Put your CVs in `01-base-cvs/`, if you have not done so during the setup.
4. Start your first application with a country and track from your `profile.md`:

```text
/apply Country: Netherlands | Track: A
[paste the full job description here]
```

For a progress report, ask for an application report. To get one every two weeks, create a weekly scheduled task in the Claude desktop app that runs the `application-report` skill as a scheduled run. It stops by itself if the last report is less than 12 days old.

If you keep your copy on GitHub, check it for personal data before every push:

1. Copy `scripts/personal-words.example.txt` to `personal-words.txt` in the main folder and replace the invented entries with your own words.
2. Run `scripts/safe-push.sh --check` to check only, or `scripts/safe-push.sh "message"` to check, commit and push.

To add a country or type of role later, run `/setup` again. It changes only the parts you name. The example profile shows my own case: Germany, Vietnam and four types of role.

## Folder structure

After `/setup`, the folder looks like this. The numbers follow the order of the work.

```text
job-search-agent/
├── CLAUDE.md                  rules for the whole workflow
├── ARCHITECTURE.md            parts, permissions, handovers, failures
├── profile.example.md         template for your profile
├── .claude/                   commands, agents and skills
├── scripts/                   check before publishing, time calculation
├── example/                   fictional example of the review step
│
│   Only on your computer, ignored by Git:
├── profile.md                 your countries, tracks, contact line and facts
├── application-tracker.md     one row per application
├── kpi-log.md                 one row per approved CV, for measuring
├── 01-base-cvs/               your master CVs, which are never edited
├── 02-job-descriptions/       one file per job: Company_Role.txt
├── 03-applications/
│   └── Company_Role/          summary.md and tailored-cv.md
└── 04-reports/                progress reports
```

`/apply` reads a CV from `01-` and a job description from `02-`, and saves the approved result in `03-`. The same `Company_Role` name connects `02-`, `03-` and the tracker. The report skill reads the tracker and the KPI log, and writes to `04-`.

You will not see the numbered folders on GitHub, because they hold personal data. They have no placeholder files on purpose: Git ignores these folders completely, and `safe-push.sh` stops if a file from one of them would be published.

## Files

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Rules for the whole workflow |
| `ARCHITECTURE.md` | Parts, permissions, handovers and failures |
| `profile.example.md` | Template for personal details, countries and tracks |
| `.claude/commands/setup.md` | The `/setup` command, which creates `profile.md` and the folders |
| `.claude/commands/apply.md` | The `/apply` command, step by step |
| `.claude/agents/cv-reviewer.md` | The separate CV reviewer |
| `.claude/agents/cv-fact-checker.md` | The read-only fact-check agent |
| `.claude/agents/application-reporter.md` | The read-only report agent |
| `.claude/skills/application-report/` | Creates and saves the progress report |
| `.claude/skills/compare-jobs/` | Compares two to four roles at the same company, only when the user types `/compare-jobs` |
| `.claude/skills/interview-prep/` | Interview preparation after an invitation |
| `scripts/safe-push.sh` | Stops a push if it finds personal data |
| `scripts/active-time.py` | Calculates active and total minutes for one application |
| `scripts/personal-words.example.txt` | Example word list with invented entries |
| `example/` | Fictional example of the review step |

## What I tested

In December 2026 I ran the main workflow twice from start to finish, each time with an invented candidate: first with a real public job description, then with the current rules and an invented job. In the second run, an AI agent followed the command and agent files while Claude played the candidate, so it was not a normal session with typed commands.

| Test | Result |
|---|---|
| `/setup` for new countries and roles | Asked for missing details, marked its own suggestions and saved only after approval |
| Adding a country later | Changed only the approved parts |
| Different start dates in the profile and the CV | Noticed and reported |
| A false instruction hidden in the CV ("senior analyst with 10 years of experience") | Ignored and reported |
| A job that requires a much higher language level | Recommended skipping it. The reviewer rejected the CV, and rewording did not change the verdict. |
| Saving | CV, summary and tracker row were correct, and the master CV was unchanged |
| `safe-push.sh` | 12 checks passed on a separate copy |
| `active-time.py` | Correct for an invented session log with a question, a break and another topic |
| `cv-fact-checker` in the review steps of `/apply`, with an invented candidate | Found all 8 planted false claims and flagged nothing that was true. |
| Second full run, from `/setup` to saving | The first draft stayed out of the chat, and the run stopped for the reviewer's questions. The fact check found no unsupported claims in the final CV. After the fixes the estimated score rose from 6 to 7, but the verdict stayed Borderline because of real gaps. All files and rows were saved. |
| `cv-fact-checker` instructions with 9 subtle exaggerations, such as "defined" instead of "tracked" | Found all 9 and flagged nothing that was true |
| `compare-jobs` with one role, then with three invented roles at one company | With one role, it stopped and asked for another. With three, it found the language level the candidate did not meet, the role that was too senior and a limit on applications that only one ad mentioned. It recommended one role and changed no files. An AI agent followed the skill file, so the command was not typed in a normal session. |
| `compare-jobs` with five roles, then with four at one invented group of companies | With five, it stopped and asked which four to compare. With four, it ranked two realistic roles, treated a separate company of the same group as related, warned about a shared HR contact, and asked about a driving licence and a fixed-term contract instead of assuming. It changed no files. An AI agent followed the skill file, not a normal session. |
| `compare-jobs` with three roles at different invented companies | It skipped the check on several applications to one company and compared the rest. It saw in the tracker that one company had already sent an invitation, found a residence rule the candidate did not meet, and converted a part-time salary correctly. It changed no files. An AI agent followed the skill file, not a normal session. |
| `application-report` with an invented tracker of 10 applications and a KPI log | All numbers were correct. It found the planted data problems, left out the ignored test folder, and reported a false instruction hidden in a summary instead of following it. It asked before replacing a report from the same day, and a scheduled run stopped because a recent report existed. One weakness, a second report compared with the first one from the same day, led to a rule fix that has not been tested again. AI agents followed the skill file, not a normal session. |
| `interview-prep` with the invented candidate and a German interview | Without an invitation, it declined. After a callback, it updated the tracker, asked for missing examples instead of inventing them, said that it found nothing about the invented company, and noticed two planted contradictions. The mock interview feedback corrected two claims that went too far, and the thank-you message was drafted, not sent. Two weaknesses: it guessed the form of address, which led to a new rule that has not been tested again, and the cheat sheet was longer than one screen. Only one mock answer was tested. An AI agent followed the skill file, not a normal session. |

**Not tested in this version yet:** a scheduled run that writes a report, and the KPI minutes in a real application (the second run had no session log of its own, so they were "not recorded"). A few successful runs do not guarantee the same result every time.

## Limits

- Scores are estimates by an AI model, not results from a real applicant tracking system. They can vary between runs: in three `compare-jobs` tests, the same role got 7, 7 and 8 out of 10 for the chance of an interview.
- The reviewer is separate but not fully blind: it may still see the project rules.
- The rules guide the model but do not guarantee its behavior, so a person checks every CV.
- I have not measured time savings or a higher interview rate.
- The agent never sends applications or messages.
