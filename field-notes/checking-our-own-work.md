# Field note: checking our own "done" reports

26 December 2026. After the pilot, the same question was put to real work: when the agent said "done", was it?

This is one evening of one person's agent setup, not an experiment. The claims were picked by hand from recent reports that had no second reviewer, so the counts say nothing about agents in general. Private details are left out.

## How it went

1. **Check.** Six fresh reviewers (Claude Sonnet 5.6, the same model family as the author) each took one claim. They saw the request and the report, not the author's reasoning, and were told to change nothing.
2. **Fix.** Three fixer agents and the author repaired what was found, confirming each fault first.
3. **Check the fixes.** Four more fresh reviewers went over the repairs.

## First check: 4 of 6 reports had a fault that mattered

| What was reported done | Verdict | What was wrong |
|---|---|---|
| A weekly sharing script | Fault | A promised feature could never work. Its test passed because it used made-up data in the wrong shape |
| A note template plugin | Fault | Never seen running in the real app, and the instructions for using its output were wrong |
| A change to the agents' memory | Fault | Old instructions left behind, alerts going somewhere unseen, a stale finish time |
| A project tracker update | Fault | An approved task ticked as finished though never started; finished work shown as pending |
| A reference document | Minor | Small status errors |
| This repository's post-review edits | Held | |

## Second check: 3 of 4 fixes still claimed too much

- The tracker fix held.
- The script's main fault was fixed, but three of its filters were narrower than described.
- "Notes from the template now pass validation" was true only for some file names.
- "Nothing still points to the old memory tool" was false. The author had searched only for the wording he expected, and missed some.

The last gaps in the memory change were then fixed and checked by the author alone. The smaller script and template limits are written down and left.

## What it cost

13 agents, about US$12 at API list prices (an estimate): US$5 for the first check, US$3 for the fixes, US$4 for checking them. The first check took about 11 minutes with all six running together.

## What this suggests for Hollow Bloom

- **The faults looked nothing like the pilot's tasks.** They were tests fed invented data, things never run where they would be used, records refreshed from stale notes, and searches that stopped too early. Round two should be built from these.
- **The checker needs checking too.** At least one finding was a false alarm: a "missing" project existed under an older name. False alarms were not counted systematically.
- **A check needs a stopping rule.** Each round found smaller things. A workable rule: check again only when a fault matters, and say plainly which edits have had only the author's own check.
- **It is worth it for some work, not all.** A sensible trigger is work that changes something a person will rely on.
