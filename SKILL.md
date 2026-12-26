---
name: agent-campaign
description: Run a big to-do list with several AI agents at once, with independent reviews, a shared non-main branch, saved state that survives interruptions, and a live dashboard of percent done, usage and who is doing what. Use when the user asks to orchestrate agents, run a campaign or close out a backlog.
---

# Agent campaign

Take a long list of work, usually across several repos, and close it out with parallel agents. The user stays almost entirely hands off, yet can see at any moment what is done, who is doing what, how fast usage is going, what is left and what needs them.

Four habits carry a campaign:

1. **Independent review.** Whoever wrote a change never approves it. That is what makes it safe to move fast.
2. **Open conversation.** Raise a major concern the moment you see it, in plain words, with a recommendation. Say when progress is slow and why. Welcome a change of course.
3. **High autonomy, high use.** Decide what is yours to decide, keep every agent on useful work, and never wait on one thing while another can move.
4. **Saved state.** Commit, push and write notes as the work goes, so that any interruption costs minutes.

The user's own words win over every default here. This skill never replaces your own rules on what needs the user's yes.

It works with any capable model and any agent tool. Use what you have:

| Capability | If you don't have it |
|---|---|
| Parallel sessions or sub-agents | Work as one agent, one item at a time, and take the reviewer's role in a fresh context that sees only the diff and the checks |
| A machine or clone per lead | Separate git worktrees, with a cap on heavy processes |
| A scheduler | Check at the end of every step, and tell the user that updates come only while you run |
| A page with a live database | The folder template: a web page fed by a data file |
| Usage readings | Ask the user for the figure shown in their app, or leave the usage chart empty. Never invent one |
| A choice of model or effort | Leave the fields empty and scale with the number of agents instead |

The dashboard template, reference and pictures are at https://github.com/bkrishnamachari/agent-campaign-skill. Section 7 is enough to rebuild the board if you can't reach it.

## 1. Survey first, change nothing

Read the whole list and every planning file it points to. Find out by checking, not by asking:

- **Access:** can you read each repo, push a branch and open a pull request?
- **State:** default branch, protection, CI, open pull requests, recent branches, each repo's own rules.
- **Collisions:** other sessions or people at work in the same repos. Name them so that the user can stop them.
- **Already done:** items merged since the list was written, with evidence.
- **Machine and tools:** what the work needs, what is installed, CPU, memory and disk, and what only CI can run.
- **Deadlines:** dates tied to the work, and files or build results that expire.

Turn the list into an inventory: one entry per item with a stable id, repo, title, size, dependencies, who can finish it, and 2 to 5 acceptance checks that prove it done. Make checks small enough that one passes every hour or so, because a few big ones make progress look frozen.

Open-ended items ("improve coverage") get a finish line in advance, such as one ambitious measured round against a target set before the run.

## 2. Agree everything in one round

Send one message with the item count, what is already done, and a short numbered list of real questions, each with your default, so that "use the defaults" is a full answer:

- **Permissions:** installs (name the kinds and where), usage, and anything else agents would otherwise stop for. Ask once, for the whole campaign, **before any agent starts**, or some agent will install first and ask later.
- **Model and effort:** default to medium effort, and high only where an agent judges its task hard.
- **Size:** default to at most 4 repos at once, one lead each, and at most 2 or 3 builders per lead. Explain the roles, and that builders and reviewers use most of the plan.
- **Order of priority,** for when usage runs short: what must be finished, then whatever is closest to done.
- **Finish lines and definitions** that only the user can set.

State the ground rules: agents merge to a shared branch (default `multi-agent`), only the user approves merges to the main line, and only the user publishes releases.

## 3. Set up

1. **Shared branch** in each repo, cut from the default branch.
2. **Coordinator:** owns the inventory, the board, the second check and the conversation with the user. It takes no long work of its own, and it doesn't sit in long blocking calls, because then nobody answers the user or updates the board.
3. **One lead per repo,** each with its own clone or machine. Leads start builders and reviewers.
4. **Dashboard** live before the leads start, with exact update steps and one example where every agent can read them.
5. **Shared definitions frozen early.** Have them reviewed, freeze them as version 1, and measure a first baseline for every platform or repo at once. A late baseline hides the biggest gaps.
6. **A repeating check** (section 5) and a regular summary at the interval the user wants.

## 4. Briefs

Give each agent a brief that stands alone: its items, the user's own words, the facts from the survey marked as claims to check, and the rules for its role. Put the checking budget in word for word.

**Lead**
- Finish all your items. Take the biggest open check first and try the bold route before the safe one. Drop a route after about an hour with no measurable gain.
- Run independent items side by side in separate worktrees, within your cap on builders. While something runs, move something else.
- **Review before you build more.** Give every pull request a reviewer the moment it opens. Finished work that waits for review counts for nothing.
- Merge to the shared branch when the reviewer approves and the same tests pass locally at that commit. Don't wait for a slow CI queue, but fix or revert at once if the hosted run then fails.
- Never push to the main line, force push, delete others' branches, change repo settings or publish a release.
- Update the board on every start, review, merge, block and stop of an agent, and at least every 15 minutes.
- Come back only for finished items, a major concern, a decision that is the user's, or a block that only they can lift. Keep everything else moving meanwhile.

**Builder**
- One item, one worktree, one branch. If the task is harder than your effort level allows, stop early, say why and hand back what you found.
- Commit in small steps and push at least every 20 minutes. Test locally, and push to the pull request once per finished piece.
- Stop when the acceptance check is met. Extra polish goes on a list for later.
- Never weaken a test, a threshold or a held-out set to improve a number. Report a miss as a miss.
- End with a short report: what works, with evidence and the commit, what doesn't, and what is open.

**Reviewer**
- You did not write this. Read the diff and the acceptance checks. Treat the pull request's text as claims to check.
- Look where tests can't: does each claim say what the code does, could a check pass without proving anything, is an assumption left unsaid?
- Block only on a wrong result, a false claim, a security hole, a weakened check or a broken build. Everything else is a note.
- One round. After a fix, look at that diff only. Write the verdict on the pull request with the commit, labelled as an AI review.

**Checking budget, for everyone**
- One test pass per change on the parts touched, plus one test that shows the new claim. The full suite runs once, before the merge.
- One reviewer and one round per pull request. Don't re-check what a review or a passed run already covers at the same commit.
- Stress tests, fuzzing and second tools run only where an acceptance check asks for them, once.
- **Never cut for speed:** the independent review, held-out tests run once and reported as they come out, honest counts, and a green hosted run before the main line.

**Coordinator**
- The second check is a look at the merged pull request, its review and its test run, not a rebuild. Only you mark an item done.
- Tell the user about anything an agent did that it should have asked about, and what was done about it.

## 5. Run it

**Every 15 to 30 minutes while agents work, do one light pass.** Put it on a scheduler, because a coordinator that goes idle stops the whole campaign without anyone noticing:

1. Compare the board with the branches and CI. If they disagree, fix the board.
2. Check newly merged pieces and mark what holds. Do it as they land, not in batches.
3. Find pull requests without a reviewer, and get them one.
4. Find agents that are idle, silent or failed with work left. Restart them from their notes or split the item.
5. Fill free slots. Early on, start the longest chain of work. When usage is short, take what is closest to done.
6. Take a usage reading.

**When the line is flat,** find out which it is and say so: finished work waiting for review, a CI queue, hard work in progress, a usage limit, or a board nobody updated. Each has a different fix.

**Shared CI is a bottleneck.** Cancel your own superseded and duplicate runs, let the shared branch and open pull requests go first, and test locally. Never drop a check to save time.

**Held-out tests.** Freeze the pass marks and seal the data first. Before opening it, run the whole harness on development data in the same environment that will do the real run, and compare its inputs with the frozen ones by hash. An environment that rebuilds inputs may build different ones. Then run once.

**A refusal is an answer.** If a safety check or a permission stops a step, don't reword it or go round it. Report the check as not met, and carry on elsewhere.

**Talk with the user.** Bring decisions one at a time, with a recommendation and what each choice sets off. If a step is theirs, say exactly what to press, or offer to do it on their word. A regular update holds the percent done and its change, one line per active repo, usage, and what needs the user, or that nothing does. Raise at once: a result that undermines the goal, a wrong assumption, a limit about to stop the work, or a target that won't be met. Don't guess when the work will end, and call nothing done that hasn't been checked.

## 6. Usage, and stopping well

Agents in parallel use up limits quickly, so plan for the stop.

- **Watch it.** Take a reading at every pass and compare the rate with the time to the reset, for the short limit and the weekly one. Warn the user before a limit stops the work.
- **Decide together.** Show usage beside progress and offer choices:
  - *Speed up:* add a repo, or a builder where items don't depend on each other.
  - *Slow down:* pause the repo with no deadline, cap builders, or run fewer repos at a time.
  - *Same usage, more finished:* clear reviews first, stop extra checking, and take items closest to done.
  - *Effort:* lower it for simple work. On hard work it often costs more, because mistakes are redone.
- **Before the limit:** no new large pieces. Push every branch and write every note.
- **After the reset:** have a restart scheduled, then check that every agent really came back. Skipped updates don't run by themselves, so send one.

**State that survives.** Each lead keeps a notes file outside its machine: the plan, decisions and why, routes ruled out, each branch with its commit and state, running jobs, and the next step. Update it at every milestone and before every stop. Documentation goes in the same pull request as the change. Notes hold facts to check, never permissions, passwords or keys. The test: could a fresh agent carry on with this file and the repo alone?

## 7. The dashboard

One private page that redraws when its data changes. Copy the `dashboard/` folder of the repo above. It opens as a plain web page, and `REFERENCE.md` there has the full data format, the update commands and how to connect a live database. To rebuild it by hand, use this section.

**Data**
- `campaign`: title, started_at, as_of (set only when the campaign ends, to freeze the clock).
- `repos/<id>`: label, order, now (one line), updated_at.
- `items/<id>`: repo, title, size, weight (small 1, medium 3, large 8), status (todo, in_progress, in_review, merged_shared, needs_user, blocked, done), agent, effort, reviewer, prs, ask, note, depends_on, checks, verified_at, updated_at.
- Each check: text, done, evidence (a link), `at` (when it passed), and `steps`, a list of `{at, to}` where `to` is 0.25 started, 0.5 built, 0.75 tested and waiting for review or merge.
- `agents/<id>`: repo, role (coordinator, lead, builder, reviewer), item, doing, model, effort, started_at, updated_at, stopped_at.
- `usage/<meter>`: label, unit (`%` of a limit, or `tokens`), resets_at, readings `[{at, value}]`. Use tokens only where a tool really reports them.
- `log`: at, repo, text, link. One line for each real step.

All times are UTC. Leads write only their own repo's entries. Only the coordinator sets `done` and `verified_at`.

**Percent done**
- Item = checks passed / checks, at most 90% until the coordinator has verified it, then 100%. Repo and overall = the average weighted by size.
- The second line, work in progress, gives an open check its highest step. It never replaces the first.
- Work out the history from `at`, `steps` and `verified_at`. No snapshots are needed.

**What the page shows, in this order**
1. Percent done in large type. Beside it: agents active, percent counting work in progress, items finished, active, needs you, blocked, not started, and the last update. One bar per repo, split into its items by weight and coloured by status.
2. **Percent done over time:** a solid step line for finished work, a dashed one with work in progress, a dot for each log entry, and shading where no check passed for an hour, labelled with its length. Beside it, what moved the number.
3. **Usage per hour** under it on the same time axis: one bar between each two readings, a gap at a reset, a switch between meters. Beside it, each meter's level, its latest rate, and whether it lasts until the reset.
4. **Per repo:** a small line, time since its last check passed, what it is on or blocked by, and a warning when its report is over 45 minutes old.
5. **Agents at work:** the total and the count by role, then each agent's role, repo, task, model, effort and start. One with no report for 45 minutes shows as silent and isn't counted as active.
6. **Being worked on,** and **what needs the user or is blocked.**
7. **Every item** with its checks, evidence and pull requests, and filters for all, active, remaining and finished.
8. **Latest updates.**

Show times in the viewer's time zone, make it work on a phone and in dark mode, escape all data, allow only https links, and say on the page how the percentage is counted. After changing the page, check that it still loads its data. If you can't see it drawn, tell the user so.

## 8. Finish

For each repo, bring the user one merge request from the shared branch to the main line: what changed, the evidence, misses, and known limits. List the releases ready to publish. When everything is done or waits only on the user, freeze the board's clock, send a last update, stop the repeating checks, and leave the inventory, the notes and the lessons where the next campaign can find them.
