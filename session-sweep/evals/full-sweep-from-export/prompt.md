---
tags: [session-sweep]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

I've got way too many Claude sessions open and I've lost track. I exported my session list with the recent turns of each (sessions.json) and the current state of the GitHub PRs they mention (github_state.json) since you can't reach my account from here. Sweep through all of them and tell me what's waiting on me, what an agent could just go do, how they fit together, and which ones I can archive. Save the report as sweep.md.

Input files: sessions.json, github_state.json
