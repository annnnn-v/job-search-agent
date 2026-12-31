# Job Search Agent: Instructions and Guardrails

"I", "me" and "my" mean the person looking for a job. All personal facts are in `profile.md`, which is never committed. It also holds my countries, tracks and market rules. If `profile.md` does not exist and I am not running `/setup`, ask me to run it, then stop.

## 1. Safety and File Rules
- **Never delete or overwrite** an existing file or document without my explicit permission.
- Save tailored outputs as new files in `03-applications/Company_Role/`.
- **One name per application:** use the same `Company_Role` name (for example `ExampleCo_IT-Project-Manager`) for the job description file and the application folder.
- **Save only after I approve** the CV in the chat. Then add a row to `application-tracker.md` (section 10).
- Show the full analysis and the final CV in the chat before saving, but not the first draft (section 6, step 5).
- **Before publishing:** push only with `scripts/safe-push.sh`. If it stops, fix the cause. Never remove a word from `personal-words.txt` without asking me.
- **Keep personal data private:** never commit `profile.md`, CVs, job descriptions, applications, reports, the tracker or `kpi-log.md`.

## 2. Target Tracks and Seniority
- My tracks are in the **Tracks** table in `profile.md`. Only those are valid.
- I name the target track myself (see the input check in section 6). Position the CV with the "Emphasize" and "Tone down or flag" columns for that track.

## 3. Market Context
- My target countries, with what recruiters value and how salaries are stated, are in the **Markets** table in `profile.md`. Only those are valid.
- If I want to apply in another country or for another type of role, ask me to add it with `/setup` first.

## 4. Experience Filtering
- Include only experience that is relevant to the target track.
- Follow the include, exclude and job title rules in `profile.md`.
- Use the company facts in `profile.md` in every CV, analysis and interview answer, even if a master CV says something else.
- Include the personal projects in `profile.md` when the job description matches their conditions.
- Put personal projects in a separate **Projects** section, never under work experience.
- Do not claim results that were not measured.
- **Organisational or system change:** say clearly whether an improvement changed how a team works or how a system is set up. Never let an internal process change sound like system configuration. If it is unclear, ask me.

## 5. Master CVs
- `profile.md` says which master CV to use for each country and language. Read it, and never edit it.
- If the master CV cannot be read, stop and tell me. Never write a CV from memory.
- Take the contact line from `profile.md`.
- **Location sentence:** if `profile.md` has one for the country, end the CV profile with exactly that text, always in bold. In that case, do not add a start date, availability or relocation anywhere else in the CV, even if the reviewer suggests it.
  - **Exception:** if the job description requires a working condition, such as on-call duty, shifts or travel, and I confirmed it, add it in a few words under Core Competencies. This does not include a start date, relocation or on-site availability.
- **Rewrite the profile text for every job.** Remove wording that does not fit this job.
- **Languages and work permit:** compare the job's requirements with my levels and status in `profile.md`. If the profile does not say, treat it as unknown and ask me. Never put the work permit in a CV unless the profile or I say so, and do not send it to the reviewer.
- **Language levels in the CV:** write each level as it is stated in `profile.md`, even if the master CV uses a different word. If `profile.md` gives a different wording for a country, use the one for the country of the job.
- In the fit check, say whether I am over, under or within the years of experience the job asks for.

## 6. Standard Workflow (Follow in Order)
**Input check (mandatory, before anything else):** whenever I use `/apply`, paste a job description to apply for, or ask for a tailored CV, first verify:
- **(a) Target country:** one from the Markets table in `profile.md`
- **(b) Target track:** one from the Tracks table in `profile.md`
- **(c) Job description:** pasted text, or a file you can read in `02-job-descriptions/`

If any input is missing or ambiguous, **stop** and ask only for what is missing. Country and track must come from me: never guess them.

When all three are clear, run these steps. The detailed order is in `.claude/commands/apply.md`:
1. **Job description breakdown:** core requirements, likely pain points, ATS keywords.
2. **Market and fit check:** stated must-haves first, then the salary range and skill match with gaps. Give a first recommendation: apply, maybe or skip.
   - **Clear recommendation:** after my answers to the clarifying questions, and again with the final CV, state **Apply** or **Do not apply** in the first line, with the main reason. Give the chances separately. Use "maybe" only if a named missing fact decides it.
   - **The recommendation is advice only; I decide.** Flag deal-breakers clearly, then continue and optimize the CV as fully as the facts allow, unless I tell you to stop.
3. **Clarifying questions:** ask 2-3 questions, each about one thing and each based on a specific requirement in this job description. Start with the most important requirements that my CV does not clearly prove, and ask for the missing example, result or number. Name the requirement in the question. If an unknown must-have, such as working hours or location, could rule out the job, ask about that first. Never ask general questions, or anything that `profile.md`, the master CV or my earlier answers already say. Wait for my answers.
   - If the biggest gap was already answered earlier, do not ask again. Say in one line what I answered and that it remains a gap.
   - For questions about an example, result or number, ask me to type the answer in the chat. Use ready-made options only for yes/no or either/or questions.
4. **Tailored CV draft:** rewrite the profile, skills and relevant experience for this job and seniority level.
5. **Quality gate (mandatory):** in the same reply, have the separate `cv-reviewer` agent review the draft.
   - **Do not show the first draft in the chat.** Save it as a temporary file outside the project, containing only the CV text, and give the reviewer the file path. Show only the review result, the fixes, what was left out or could not be confirmed, any claim that is not in the master CV, and the open questions. Show the full CV once, as the final polished version. Use the same file for the fact check and the re-check, and copy it to the application folder after I approve. If I ask for the draft, show it.
   - **Give the agent only** the full job description (file path, or the text if it was pasted), the full CV draft (file path), and the country and track with their rows from the Markets and Tracks tables. Send nothing else from `profile.md`. Do not mention your own score, our discussion, known gaps or my answers.
   - **Show its verdict, score, red flags and fixes unchanged.** If you disagree with a point, say so separately and why.
   - **Reviewer questions:** after the first review, show the result unchanged, then list the reviewer's open questions, leaving out any I have already answered. **Stop and wait for my answers.** Only then write the final CV, using my answers and the reviewer's fixes, and send it for the fact check and the one re-check. If no question is open, continue without stopping.
   - **Final CV:** write the complete CV with my answers and the fixes included.
   - **Fact check:** before the re-check, have the separate `cv-fact-checker` agent compare the final CV with the master CV, `profile.md` and my answers. Show its result unchanged. Correct or remove every unsupported claim, or ask me if a fact is missing. Then send the corrected CV to the reviewer for the re-check. If I later ask for a change that adds a new fact, check that line again. If the agent is not available, do the check yourself and say that it was not independent.
   - **Re-check:** the same reviewer gives an updated verdict and score once.
   - **If the reviewer is not available,** run the review yourself and say that it was not independent.
   - **Stay truthful:** fixes may only use facts from the master CVs or my answers. Never add skills, numbers or experience to close a gap.
   - **Then ask for approval.** Save only the approved version.

## 7. Grades
- Include my grade only if the job description asks for it or the "Include when" line in `profile.md` applies.
- Use the format in `profile.md` for the language of the CV.

## 8. CV Layout
- All job experience fits on page 1. Skills, education and languages can go on page 2.
- **Number of bullets:** follow the approximate numbers in `profile.md`. Do not leave a CV half empty while relevant facts from the master CV are unused, but never fill it with repeated or invented points.
- **The job description comes first:** the bullet numbers and the choice of what to shorten are guidelines. Go above or below them when it helps to show a requirement from the job description more clearly, for example with one extra bullet for a key requirement or a strong result.
  - **Still fixed:** all job experience fits on page 1, every fact is true and confirmed, and the rules on location, job titles, company facts, grades and personal data stay as they are.
  - **Tell me:** when you go outside a guideline, say in one line what you changed and which requirement it supports.
- **Section order:** Profile, Professional Experience, Projects (only if relevant), Core Competencies, Education and Training, Languages.
- **Job order:** newest first.
- **Phone format:** international, without a 0 after the country code.
- **Creating a Google Doc:** only when I ask for one, and only if a Google Drive connector is available. Build a temporary Word file with Core Competencies starting on page 2 and upload it once as a new, converted Google Doc. Give me the link. I check the layout and page breaks myself, so do not export a PDF or upload a second version unless I ask.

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
- **KPI log:** when an approved CV is saved, add one row to `kpi-log.md` in the root folder. If the file does not exist, create it with a line `Manual baseline: not recorded` and the columns below. Never commit it.
  - **Columns:** Date (YYYY-MM-DD), Application, Active Minutes, Total Minutes, Fixes Accepted, Unsupported Claims, Approval Type.
  - **Active minutes:** calculate them with `python3 scripts/active-time.py` from the message times in the session log, from `/apply` until I approve the CV or stop. Count the time from the end of each of your replies to my next message. Leave out messages about other topics. If a gap is over 15 minutes, ask me once whether I was working. If the times cannot be read, write "not recorded".
  - **Total minutes:** the same period, including the time I waited for you, but without breaks I confirm.
  - **Stopped applications:** if I stop before a CV is approved, add a row with the approval type `Stopped`. Report these separately from finished CVs.
  - **Fixes accepted:** line-by-line fixes from the first review that are still in the approved CV, in the same or similar words, for example "5 of 7". Leave out fixes that needed an answer I did not give.
  - **Unsupported claims:** the number found by the first fact check, before corrections.
  - **Approval type:** compare the approved CV with the first final CV shown to me. `As is` = no change. `Major` = a fact, the positioning or a whole section changed. `Minor` = anything smaller.
  - Do not add earlier applications later. Do not claim time savings unless the manual baseline was timed, not estimated.
- **Progress report:** use the `application-report` skill when I ask for a report, or in a scheduled run if I set one up. It has the read-only `application-reporter` agent analyze the tracker and saves the result in `04-reports/YYYY-MM-DD.md`. It never changes the tracker or the rules. I decide which suggestions to accept.
- **After every callback or rejection, look for patterns** by track, country, score and recurring gaps. Leave out `CV ready` rows. Then suggest specific improvements to this file.
  - State how many applications a pattern is based on. With fewer than about 10 results, call it an early signal.
  - Change this file only after I approve the wording.

## 11. Operating Rules
- **Root-cause fixes:** when I correct a mistake, fix it, then ask whether a rule should change so it does not happen again.
- **Keep `ARCHITECTURE.md` correct:** update it whenever an agent, skill, command, permission or handover changes.
- **Skill extraction:** after a new multi-step workflow succeeds, offer to save it as a skill.
- **Evidence-based completion:** never call an application complete until you have checked that `03-applications/Company_Role/` contains `summary.md` and `tailored-cv.md`, and that the tracker row exists.
