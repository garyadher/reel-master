# Making videos automatically
Use this when the user wants a video every day or week, or a batch.

- **Batch:** plan all topics first and list them. Give each a different theme, voice, mood and transitions. Draft all, look at every sheet, then build three at a time with `WORKERS=3`.
- **Recurring:** use the scheduled-task tool in this session if there is one, and run it on the computer where this skill is set up, because rendering is local. The computer must be on. The task prompt needs: the topic list, a `made.txt` of topics already used, the output folder, and "stop and report if any check says FAIL".
- **Facts:** every run must look up its facts and save `sources`. Never let an unattended run guess.
- **Posting:** this skill makes files; it does not post. If the user has a scheduler connected (such as Buffer or Typefully), use it only when they ask, and show the plan of dates first. Unattended runs save drafts unless the user clearly said to publish.
