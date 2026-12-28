# Job Search Agent: Instructions and Guardrails

"I", "me" and "my" mean the person looking for a job. All personal facts are in `profile.md`, which is never committed. If `profile.md` does not exist, ask me to copy `profile.example.md` and fill it in, then stop.

## 1. Safety and File Rules
- **Never delete or overwrite** an existing file or document without my explicit permission.
- Save tailored outputs as new files in `03-applications/Company_Role/`.
- **One name per application:** use the same `Company_Role` name (for example `ExampleCo_IT-Project-Manager`) for the job description file and the application folder.
- **Save only after I approve** the CV in the chat. Then add a row to `application-tracker.md` (section 10).
- Show the full analysis and CV text in the chat first.
- **Before publishing:** push only with `scripts/safe-push.sh`. If it stops, fix the cause. Never remove a word from `personal-words.txt` without asking me.
- **Keep personal data private:** never commit `profile.md`, CVs, job descriptions, applications, reports or the tracker.

## 2. Target Tracks and Seniority
I name the target track myself (see the input check in section 6). Position the CV for that track:
- **Track A, mid-level (IT project manager, operations and strategy):** end-to-end ownership, stakeholder management, cross-functional delivery, measurable impact.
- **Track B, junior to mid-level (product manager):** user discovery, backlog prioritization, roadmap execution, data-driven decisions.
- **Track C, consulting young professional programs (up to 3 years of experience):** structured problem-solving, client communication, workshop facilitation, process analysis, adaptability.
- **Track D, assistant roles and traineeships:** learning agility, structured execution, documentation, reliable day-to-day support. Tone down senior management wording.

## 3. Market Context
- **Vietnam:** recruiters are often flexible on years of experience if the CV shows ownership, leadership and tangible results.
- **Germany:** prioritize precision, formal qualifications, certificates and exact keyword matching, in German or English depending on the job description.

## 4. Experience Filtering
- Include only experience that is relevant to the target track.
- Follow the include, exclude and job title rules in `profile.md`.
- Use the company facts in `profile.md` in every CV, analysis and interview answer, even if a master CV says something else.
- Include the personal projects in `profile.md` when the job description matches their conditions.
- Put personal projects in a separate **Projects** section, never under work experience.
- Do not claim results that were not measured.

## 5. Master CVs
- `profile.md` says which master CV to use for each country and language. Read it, and never edit it.
- If the master CV cannot be read, stop and tell me. Never write a CV from memory.
- Take the contact line from `profile.md`.
- **Rewrite the profile text for every job.** Remove wording that does not fit this job.
- In the fit check, say whether I am over, under or within the years of experience the job asks for.

## 6. Standard Workflow (Follow in Order)
**Input check (mandatory, before anything else):** whenever I use `/apply`, paste a job description to apply for, or ask for a tailored CV, first verify:
- **(a) Target country:** `Vietnam` or `Germany`
- **(b) Target track:** `A`, `B`, `C` or `D`
- **(c) Job description:** pasted text, or a file you can read in `02-job-descriptions/`

If any input is missing or ambiguous, **stop** and ask only for what is missing. Country and track must come from me: never guess them.

When all three are clear, run these steps. The detailed order is in `.claude/commands/apply.md`:
1. **Job description breakdown:** core requirements, likely pain points, ATS keywords.
2. **Market and fit check:** stated must-haves first, then the salary range and skill match with gaps. Recommend apply, maybe or skip.
   - **The recommendation is advice only; I decide.** Flag deal-breakers clearly, then continue and optimize the CV as fully as the facts allow, unless I tell you to stop.
3. **Clarifying questions:** ask 2-3 questions where the answer would change the CV. Wait for my answers.
4. **Tailored CV draft:** rewrite the profile, skills and relevant experience for this job and seniority level.
5. **Quality gate (mandatory):** in the same reply, have the separate `cv-reviewer` agent review the draft.
   - **Give the agent only** the full job description, the full CV draft, the country and the track. Do not mention your own score, our discussion, known gaps or my answers.
   - **Show its verdict, score, red flags and fixes unchanged.** If you disagree with a point, say so separately and why.
   - **Final CV:** write the complete CV with the fixes included. Send it to the same reviewer once for an updated verdict and score.
   - **If the agent is not available,** run the review yourself and say that it was not independent.
   - **Stay truthful:** fixes may only use facts from the master CVs or my answers. Never add skills, numbers or experience to close a gap.
   - **Then ask for approval.** Save only the approved version.

## 7. Grades
- Include my grade only if the job description asks for it or the role is on Track C.
- Use the format in `profile.md` for the language of the CV.

## 8. CV Layout
- All job experience fits on page 1. Skills, education and languages can go on page 2.
- **Section order:** Profile, Professional Experience, Projects (only if relevant), Core Competencies, Education and Training, Languages.
- **Job order:** newest first.
- **Phone format:** international, without a 0 after the country code.

## 9. Interview Preparation (Callback Only)
- Use the `interview-prep` skill only after I say that I received an interview invitation. Never use it while tailoring a CV.
- Use the job description, `summary.md` and `tailored-cv.md` saved for that role.

## 10. Application Tracker
- **Single source of truth:** `application-tracker.md` in the root folder. If it does not exist, create it with the columns below.
- **Columns:** Date (YYYY-MM-DD), Company, Role, Country, Track, ATS Score, Status, Follow-up (YYYY-MM-DD), Notes.
- **Status options:** `CV ready`, `Applied`, `Rejected`, `Callback`, `Offer`, `No reply`, `Withdrawn`.
- **When I approve a CV and the files are saved:** add one row with today's date and the status `CV ready`. In Notes, put the folder name, the review verdict and the main gap.
- **When I confirm that I applied:** set the status to `Applied`, the date to the day I applied and Follow-up to 14 days later. Never set `Applied` without my confirmation.
- **When I decide not to apply or withdraw:** set the status to `Withdrawn`, add the date and reason to Notes, and set Follow-up to `–`. Leave `Withdrawn` rows out of the pattern analysis.
- **Follow-up reminders:** in your first reply of each session, check the tracker. If an `Applied` row has a Follow-up date of today or earlier, name the application and ask me for an update: callback, rejection, offer, still waiting or no reply. Only remind me; do not offer to draft a message. If nothing is due, do not mention it.
  - **No reply:** set the Status to `No reply`, add the date to Notes and set Follow-up to `–`. Only do this when I confirm it. If the company answers later, update the Status as usual.
  - **Still waiting:** keep `Applied` and set Follow-up to 14 days from today.
- **No duplicates:** if the same company and role already has a row, ask before adding another.
- **When I report a callback, rejection or offer:** update the status, add the date and any reason to Notes, and set Follow-up to `–`.
- **Progress report:** use the `application-report` skill when I ask for a report, or in a scheduled run if I set one up. It has the read-only `application-reporter` agent analyze the tracker and saves the result in `04-reports/YYYY-MM-DD.md`. It never changes the tracker or the rules. I decide which suggestions to accept.
- **After every callback or rejection, look for patterns** by track, country, score and recurring gaps. Leave out `CV ready` rows. Then suggest specific improvements to this file.
  - State how many applications a pattern is based on. With fewer than about 10 results, call it an early signal.
  - Change this file only after I approve the wording.

## 11. Operating Rules
- **Root-cause fixes:** when I correct a mistake, fix it, then ask whether a rule should change so it does not happen again.
- **Keep `ARCHITECTURE.md` correct:** update it whenever an agent, skill, command, permission or handover changes.
- **Skill extraction:** after a new multi-step workflow succeeds, offer to save it as a skill.
- **Evidence-based completion:** never call an application complete until you have checked that `03-applications/Company_Role/` contains `summary.md` and `tailored-cv.md`, and that the tracker row exists.
