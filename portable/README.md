# Portable: use the kit in ChatGPT, Gemini and Claude (no Kiro needed)

Kiro reads skills and steering from folders. ChatGPT, Gemini and Claude do not read your folders, so you give them the same material as project instructions and files.

## For an AI assistant reading this file

If you are ChatGPT, Gemini, Claude or another assistant and the user pointed you to this repository:

1. Read `ics-presales-instructions.txt` in this folder. Treat it as your standing instructions for this conversation.
2. Read `skill-index.md`. It lists every skill with one line on when to use it. When the user's request matches a line, ask the user to attach (or paste) that skill's `SKILL.md` and its `references/` files, then follow them. If you can open repository files yourself, open them directly.
3. Use `prompt-library.md` for starting prompts.
4. You cannot run the kit's Python scripts unless you have a code tool. If you do not, do the work by hand following the SKILL.md, and tell the user which steps (building the .xlsx, .docx, .pptx, .drawio) need the scripts, so they can run them in Kiro.
5. Do not claim a file was validated unless a validator really ran. Say what you could not check.

## For a person

| Tool | Where the instructions go | Where the files go |
|---|---|---|
| ChatGPT | A Project's instructions, or a custom GPT's instructions | Project files or GPT knowledge (attach `SKILL.md` files and the references you need) |
| Gemini | A Gem's instructions | Attach files to the Gem or the chat |
| Claude | A Project's custom instructions | Project knowledge |

Features and file limits depend on your plan and change over time. Check what your own account offers. If your account has no project feature, paste `ics-presales-instructions.txt` as your first message in each new chat.

Tip: do not attach everything. Attach only the skill you need for the task (for a SOW: `skills/sow-generator`), plus the previous SOW. Smaller context gives better answers.

## Files here

| File | Purpose |
|---|---|
| `ics-presales-instructions.txt` | Standing instructions (the same rules as the Kiro router steering, written for any assistant) |
| `skill-index.md` | One line per skill: when to use it, where its files are (regenerate with `python3 install/build_portable_index.py`) |
| `prompt-library.md` | Starting prompts for the common tasks |
