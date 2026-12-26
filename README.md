# Agent campaign

A skill for AI agents that turns a long to-do list, usually across several repos, into a campaign: parallel agents, an independent review of every change, and a live dashboard. The user stays hands off and still sees everything.

It isn't tied to a model or a vendor. Any capable agent that can read a file and run commands can follow it.

![The dashboard with sample data, in light mode](pictures/dashboard-light.png)

The dashboard shows:

- percent done now and over time, for finished work and for work in progress, with stalls marked
- usage per hour on the same time axis, so you can decide to speed up or slow down
- how many agents are active, and each one's task, model and effort
- one bar and one line per repo, and what each is on
- what needs you or is blocked, every item with its evidence, and the latest updates

It also has a [dark mode](pictures/dashboard-dark.png). Both pictures were drawn from the template with made-up projects, so a browser may space things slightly differently.

## Use it

1. **Install:** put this folder where your agent tool looks for skills, as `agent-campaign`. If your tool has no skills, paste `SKILL.md` into its instructions or tell the agent to read it. `SKILL.md` also works alone.
2. **Start:** give the agent your list and say "run a campaign on this".
3. **Answer one round of questions,** then watch the board.

To see the dashboard first, open `dashboard/index.html` in a browser.

## What's here

- `SKILL.md`: how to run a campaign, with the briefs for coordinator, lead, builder and reviewer
- `REFERENCE.md`: the dashboard's data format, update commands, live database and layout
- `dashboard/`: the template, with sample data
- `pictures/`: the dashboard in light and dark

Fonts load from Google Fonts when online. Remove the `fonts.googleapis.com` line in `index.html` to use system fonts.

Several agents at once use up a plan quickly. The skill asks for a cap before it starts.

## License

MIT, see `LICENSE`.
