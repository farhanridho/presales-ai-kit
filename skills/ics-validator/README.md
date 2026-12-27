# ics-validator: setup

## Files
- `SKILL.md`: what is checked and how to run it.
- `references/rubric.md`: the reviewer's checklist per file type.
- `scripts/validate.py`: automated checks, renders, and stamps.
- `scripts/stop_gate.py`: the Stop-hook gate.
- `agent/reviewer-prompt.md`: instructions for the reviewer subagent.
- `agent/ics-validator.json`: optional custom agent definition.
- Steering: `~/.kiro/steering/ics-deliverable-validation.md`. This is what makes every session ask for a review.
- State: `~/.kiro/ics-state/validator/stamps.json` (one stamp per validated file version) and `sessions/` (gate windows).

## 1. Turn on the automatic gate (one time, by Farhan)
Agents cannot write hook config, so add the hook in the dashboard: Customize > Hooks > New hook.

| Field | Value |
|---|---|
| Name | ICS validator gate |
| Event | Stop |
| Matcher | (empty) |
| Command | `python3 ~/.kiro/skills/ics-validator/scripts/stop_gate.py` |
| Timeout | 20 |

Press **Test** once. The expected result is exit 0 with empty output.

How it behaves:
- It blocks the end of a turn only when the final reply names a deliverable (.xlsx/.docx/.pptx/.drawio/.pdf) that changed during the turn and has no validation stamp for that version.
- It blocks at most 3 times per file per session.
- It never runs for subagents.
- Any error inside the gate is ignored and the turn ends normally.

To switch it off, use the hook's toggle.

## 2. Optional: a dedicated reviewer agent
Without this, the review runs on the default agent with `agent/reviewer-prompt.md`. That works today.

A dedicated agent adds a smaller toolset (read, grep, glob, shell, write for the report only) and lets you pin a stronger model just for reviews. Agents cannot write `~/.kiro/agents/`, so Farhan creates it: Customize > Custom agents > New. Paste the fields from `agent/ics-validator.json` (name `ics-validator`).

Once it exists, the steering and the gate use it automatically.

## 3. Use by hand
```
python3 ~/.kiro/skills/ics-validator/scripts/validate.py /path/file.pptx
```
Or ask in chat: "validate file X".
