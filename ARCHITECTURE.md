# Architecture

This page shows what each part does, which files it uses, how work is handed over, where a person decides and what happens when something fails. The [README](README.md) shows the application workflow and the publishing check as diagrams.

The system has **one main agent and three read-only sub-agents**. Commands and skills are not agents: they are written instructions that the main agent follows. A sub-agent works separately, with its own instructions and tools. Scripts are ordinary code and always run the same steps.

## Parts and owners

| Part | Type | Task | Starts when |
|---|---|---|---|
| **Main agent** | Agent | Runs every workflow, writes all files, talks to the user | The user writes to it |
| **`/setup`** | Command | Creates or updates `profile.md`, the folders and the empty tracker | The user types `/setup` |
| **`/apply`** | Command | Job analysis, CV draft, final CV, saving | The user types it or pastes a job description to apply for |
| **`cv-reviewer`** | Sub-agent | Reviews the CV as a recruiter and hiring manager | `/apply` reaches the review step |
| **`cv-fact-checker`** | Sub-agent | Compares the final CV with the master CV, the profile and the user's answers | `/apply` has the final CV, before the re-check |
| **`compare-jobs`** | Skill | Compares two to four roles at one company | The user types `/compare-jobs` |
| **`interview-prep`** | Skill | Prepares interview answers | The user reports a callback |
| **`application-report`** | Skill | Checks and saves the progress report | The user asks, or a scheduled run starts it |
| **`application-reporter`** | Sub-agent | Analyzes the tracker and the KPI log, and writes the report text | `application-report` calls it |
| **`active-time.py`** | Script | Calculates active and total minutes from the session log on this computer | The user approves a CV or stops |
| **`safe-push.sh`** | Script | Checks for personal data, then commits and pushes | The user or the main agent publishes a change |

## Permissions matrix

**R** = reads, **W** = creates or changes, **–** = does not use

| Part | Rules | Profile and master CVs | Job descriptions | Applications | Tracker | KPI log | Reports |
|---|---|---|---|---|---|---|---|
| **Main agent with `/setup`** | R | R, W profile after approval | – | – | W, empty tracker only | – | – |
| **Main agent with `/apply`** | R, W after approval | R | R, W | R, W after approval | R, W | W | – |
| **`cv-reviewer`** | – | – | R | R, CV draft only | – | – | – |
| **`cv-fact-checker`** | – | R | – | R, final CV and answers only | – | – | – |
| **Main agent with `compare-jobs`** | R | R | R | – | – | – | – |
| **Main agent with `interview-prep`** | R | R | R | R | – | – | – |
| **Main agent with `application-report`** | R | – | – | – | R | R | R, W new file only |
| **`application-reporter`** | – | – | – | R | R | R | R |

### What is enforced and what is only instructed

| Limit | How it works |
|---|---|
| Sub-agents cannot change files | **Enforced:** they have no tools for writing or running commands |
| `/setup` and `compare-jobs` cannot start by themselves | **Enforced:** a setting allows only the user to start them |
| Personal files stay out of Git | **Enforced** by `.gitignore`, unless someone adds them by force |
| No listed personal data is published | **Enforced** when `scripts/safe-push.sh` is used. It only finds listed words, companies from the tracker, email addresses, phone numbers and common key formats. |
| Which files a sub-agent reads | **Instructed:** its read tool could technically open other files |
| Main agent never edits master CVs | **Instructed** |
| Approval before saving or changing a rule | **Instructed**, in addition to the permission prompts in Claude Code |

Instructions guide an AI model but do not guarantee its behavior. That is why the most important steps also need a person.

## How information moves

| From | To | What is passed on | How |
|---|---|---|---|
| `compare-jobs` | User | Ranking and recommended role | Chat. The user then starts `/apply` for the chosen role. |
| User | `/apply` | Job description, country, track | Chat or saved file |
| `/setup` | All later stages | Countries, tracks and personal facts | `profile.md` |
| Main agent | `cv-reviewer` | Job description, CV draft, country and track with their guidance only | Direct message with the job description (path or text) and the path of the temporary CV file, without the main agent's score or discussion |
| `cv-reviewer` | Main agent | Verdict, score, red flags, fixes, open questions | Reply, shown unchanged to the user |
| User | Main agent | Answers to the reviewer's open questions | Chat, before the final CV is written |
| Main agent | `cv-fact-checker` | Final CV, master CV, path to `profile.md`, the user's answers | Direct message with the path of the temporary CV file, without the job description |
| `cv-fact-checker` | Main agent | Number and list of unsupported claims | Reply, shown unchanged to the user |
| `/apply` | `interview-prep` | `summary.md` and `tailored-cv.md` | Files in `03-applications/Company_Role/` |
| `/apply` | `application-report` | Status, score, main gap | `application-tracker.md` |
| `/apply` | `application-report` | Active and total minutes, accepted fixes, unsupported claims, approval type | `kpi-log.md` |
| `application-reporter` | `application-report` | Report text | Reply, checked against the tracker and the KPI log, then saved |

Later stages use saved files instead of an earlier chat. They can start in a new session and always use the approved version.

## Where a person decides

1. Which role to apply for, if a company has several
2. Country and track, before anything starts
3. Whether to apply. The recommendation is only advice.
4. How to answer the reviewer's open questions, before the final CV is written
5. The final CV, before it is saved
6. Status changes, such as applied, callback or no reply
7. Every rule change, including suggestions from the report
8. Whether something is personal, when the agent is not sure

The agent never sends an application or a message.

## When something fails

| Problem | What happens |
|---|---|
| `profile.md` does not exist | Ask the user to run `/setup` and stop |
| `profile.md` already exists during `/setup` | Change only the parts the user names, after showing old and new |
| Country, track or job description is missing | Stop and ask only for what is missing |
| Master CV cannot be read | Stop and tell the user. Never write a CV from memory. |
| `cv-reviewer` is not available | The main agent does the review and says that it was not independent |
| `cv-fact-checker` is not available | The main agent does the check and says that it was not independent |
| The fact check finds an unsupported claim | Correct or remove it, or ask the user if a fact is missing |
| A strong CV line needs a missing fact | Ask the user. Never invent it. |
| `application-reporter` is not available | The main agent follows the same instructions and says so |
| Report numbers do not match the tracker or the KPI log | Correct them and say which ones |
| The message times cannot be read | Write "not recorded". Never estimate them. |
| A gap between messages is over 15 minutes | Ask the user once whether they were working |
| A scheduled report fails | The next weekly run tries again, because it looks at the date of the last saved report |
| The push check finds possible personal data | Stop before committing and show the lines |
| A file already exists | Ask before replacing it |
| A file or tracker row is missing after saving | Say what is missing and fix it before calling the task complete |

## Optional setup, not included here

- **Scheduled report:** a weekly task in the Claude desktop app that starts `application-report`. It stops by itself if the last report is less than 12 days old.
- **Rule backup:** a script that commits and pushes changed rule files after each reply. It never touches CVs, applications, reports, the tracker or the KPI log.
