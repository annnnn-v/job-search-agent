# Job Search Agent

An AI agent workflow for job applications, built in [Claude Code](https://claude.com/claude-code). It analyzes a job description, drafts a tailored CV, has a separate agent review it and tracks the application. A person approves every CV before it is saved.

It is made of written rules, a command, two agents and three skills. There is no application code, only one small safety script.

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
    G --> H["Final CV and short re-check"]
    H --> I{"Approved by a person?"}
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
| **Separate reviewer agent** | It is given only the job description, the CV, the country and the track. It is not told the first agent's score or the discussion. |
| **Facts only** | Fixes may use only facts from the CV or the person's answers. Real gaps are named, not hidden. |
| **Human approval** | Nothing is saved and no rule changes without a clear yes. |
| **Check the files before saying "done"** | The agent must confirm that the files and the tracker row exist. |
| **Interview preparation kept separate** | `/apply` follows fixed steps with approval points, while `interview-prep` runs only after a callback. They are connected through the files in `03-applications/Company_Role/`, so preparation starts from the approved CV and does not depend on an earlier chat. |
| **One tracker for all results** | Every application has one row with its status, estimated score and main gap. Follow-up reminders and the search for patterns use the same data. |
| **Read-only report agent** | It can read the tracker but has no tools to change it. It shows the numbers behind every rate and calls a pattern from fewer than about 10 results an early signal. |
| **Check before publishing** | A script searches files, file names and commits for listed words, companies from the tracker, email addresses and phone numbers. If it finds one, it stops before committing. |
| **Personal data in a separate file** | Rules can be shared, while `profile.md` stays on the computer. |

## Example

The [`example`](example/) folder shows the review step with an invented person and company:

1. [Job description](example/job-description.txt)
2. [CV draft](example/cv-draft.md) with some deliberately weak lines
3. [Review](example/review.md) written by the reviewer agent

## Set up

1. Install Claude Code and copy this repository.
2. Copy `profile.example.md` to `profile.md` and fill in your details.
3. Put your CVs in `01-base-cvs/`.
4. Open Claude Code in the folder and run:

```text
/apply Country: Germany | Track: B
[paste the full job description here]
```

For a progress report, ask for an application report. To get one every two weeks, create a weekly scheduled task in the Claude desktop app that runs the `application-report` skill as a scheduled run. It stops by itself if the last report is less than 12 days old.

If you keep your copy on GitHub, check it for personal data before every push:

1. Copy `scripts/personal-words.example.txt` to `personal-words.txt` in the main folder and replace the invented entries with your own words.
2. Run `scripts/safe-push.sh --check` to check only, or `scripts/safe-push.sh "message"` to check, commit and push.

The rules cover Germany and Vietnam and four types of role. Change sections 2 and 3 of `CLAUDE.md` for other markets or roles.

## Files

| Path | Purpose |
|---|---|
| `CLAUDE.md` | Rules for the whole workflow |
| `ARCHITECTURE.md` | Parts, permissions, handovers and failures |
| `profile.example.md` | Template for personal details |
| `.claude/commands/apply.md` | The `/apply` command, step by step |
| `.claude/agents/cv-reviewer.md` | The separate CV reviewer |
| `.claude/agents/application-reporter.md` | The read-only report agent |
| `.claude/skills/application-report/` | Creates and saves the progress report |
| `.claude/skills/compare-jobs/` | Compares two to four roles at the same company, only when the user types `/compare-jobs` |
| `.claude/skills/interview-prep/` | Interview preparation after an invitation |
| `scripts/safe-push.sh` | Stops a push if it finds personal data |
| `scripts/personal-words.example.txt` | Example word list with invented entries |
| `example/` | Fictional example of the review step |

## Limits

- Scores are estimates by an AI model, not results from a real applicant tracking system.
- The reviewer is separate but not fully blind: it may still see the project rules.
- The rules guide the model but do not guarantee its behavior, so a person checks every CV.
- I have not measured time savings or a higher interview rate.
- The agent never sends applications or messages.
