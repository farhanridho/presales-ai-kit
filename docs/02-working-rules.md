# Eight working habits

These are the habits behind the results in the session. They work in any AI tool.

1. **Edit, do not create from scratch.** AI is still unreliable at building a Word, Excel or PowerPoint file from nothing: layouts break, tables shift, numbers drift. Give it the last SOW, the ICS template or the customer's edited file, and ask for changes only. Keep your own edits: when you changed a file by hand, give the AI your version.
2. **Give the template and the previous example before the request.** One good earlier timeline beats a long description.
3. **Connect the AI to where the work lives.** Paste a Drive link and let it read; let it upload the result to the project folder; let it list unread mail and draft a reply. Less copy and paste, fewer transcription errors.
4. **Ask for a plan first.** For anything with more than two steps: "give me the plan in five lines, wait for my go."
5. **Put rules in files, not in your head.** If you correct the AI twice for the same thing, write it in a steering file or skill. Then everybody gets the fix.
6. **One task per conversation.** A long chat mixes customers and drifts. New task, new chat. Put the context in files so the new chat can start fast.
7. **Validate before sending.** A second pass (the `ics-validator` skill or agent, or a different model) checks layout, template, facts and customer safety. Say what could not be verified.
8. **Check the numbers yourself.** Prices, mandays, counts, dates. Every number needs a source in the files you gave. If the AI cannot name the source, it is a guess.

## Skill descriptions: how to write a good one

The description decides when a skill loads. Include:
- What it produces (the file type and the standard it follows).
- "Use when ..." with the real triggers, in English and Indonesian.
- What it is not for, when another skill is close.
- At most 1,024 characters. The folder name and `name:` must match: lowercase, numbers, hyphens.

Example:

```yaml
---
name: timeline-mandays-dataai
description: "Build an ICS Compute Data and AI project timeline and mandays estimate (.xlsx) ... Use when asked to size, estimate or plan delivery effort, mandays, timeline, WBS, or in Indonesian: bikin timeline, hitung mandays, estimasi effort."
---
```

## Share back

Good prompt, template or skill? Add it by branch and pull request (see the README, "Contributing"). A good skill has a clear description, numbered steps, one real example, a checklist for the result, and no customer secrets you do not want shared.
