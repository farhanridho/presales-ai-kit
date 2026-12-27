#!/usr/bin/env python3
"""Stop-hook gate: before a turn ends, make sure every deliverable this turn produced was validated.

Register on the Hooks page (Customize > Hooks):
    event: Stop    matcher: (empty)    timeout: 20
    command: python3 ~/.kiro/skills/ics-validator/scripts/stop_gate.py

How it decides (stdin = hook-event JSON from Kiro Crew):
  * Ignores subagent turns (the validator itself, workers); their parent's turn is checked instead.
  * Candidates = .xlsx .docx .pptx .drawio .pdf under the watched roots, modified since this
    session's previous Stop (first Stop: last 60 min), AND named in the final assistant text
    (the reply that hands the file over). Naming filters out files other sessions are writing.
  * A candidate passes when validate.py stamped exactly this version (mtime + size), including a
    deliberate `--skip --reason` stamp.
  * Otherwise it prints {"decision":"block","reason":...}; Kiro Crew injects the reason and the agent
    takes another turn to run the validator. After MAX_ROUNDS validations of the same file in one
    session it stops blocking, so a stubborn file can never loop a session.
Never fails the turn: any error -> exit 0 with no output (warn-only by design).
"""
import json, os, re, sys, time

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, ".kiro/ics-state/validator")
ROOTS = [os.path.join(HOME, ".kiro/crew/workspace"), os.path.join(HOME, ".kiro/ics-scratch"),
         os.path.join(HOME, ".kiro/crew/uploads-out")]
EXTS = (".xlsx", ".docx", ".pptx", ".drawio", ".pdf")
SKIP_DIRS = {"validator", "render", "qa_render", "preview", "__pycache__", "node_modules", ".git", "vis", "imgs",
             "parts", "batchout", "cmp", "r2", "skill-backups"}
MAX_ROUNDS = 3
FIRST_WINDOW = 3600
VALIDATE = os.path.join(HOME, ".kiro/crew/skills/ics-validator/scripts/validate.py")


def main():
    try:
        ev = json.loads(sys.stdin.read() or "{}")
    except Exception:
        ev = {}
    if ev.get("subagent_id"):
        return
    key = re.sub(r"[^\w.-]", "_", str(ev.get("session_key") or ev.get("session_id") or "unknown"))[:120]
    text = ev.get("assistant_text") or ""
    now = time.time()
    os.makedirs(os.path.join(STATE, "sessions"), exist_ok=True)
    sp = os.path.join(STATE, "sessions", key + ".json")
    try:
        sess = json.load(open(sp))
    except Exception:
        sess = {"last_stop": now - FIRST_WINDOW, "rounds": {}}
    since = sess.get("last_stop", now - FIRST_WINDOW) - 5
    try:
        stamps = json.load(open(os.path.join(STATE, "stamps.json")))
    except Exception:
        stamps = {}
    pending = []
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(("r_", "."))]
            for fn in fns:
                if not fn.lower().endswith(EXTS) or fn.startswith(("~$", "_", ".")) or fn in ("render.pdf", "doc.pdf"):
                    continue
                p = os.path.join(dp, fn)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                if st.st_mtime < since or fn not in text:
                    continue
                s = stamps.get(os.path.realpath(p))
                if s and abs(s["mtime"] - st.st_mtime) < 1e-6 and s["size"] == st.st_size:
                    continue
                if sess["rounds"].get(p, 0) >= MAX_ROUNDS:
                    continue
                pending.append(p)
    if pending:
        for p in pending:
            sess["rounds"][p] = sess["rounds"].get(p, 0) + 1
    else:
        sess["last_stop"] = now  # move the window only when the turn is clean
    json.dump(sess, open(sp, "w"))
    if not pending:
        return
    files = " ".join(f'"{p}"' for p in pending[:8])
    reason = (
        "ICS VALIDATOR GATE: you produced deliverable file(s) that have not been validated in this version: "
        + ", ".join(pending[:8]) + ". Before handing them over: "
        "(1) spawn a reviewer with spawn_sub_agents (agent_or_mode='ics-validator' if that agent exists, else the default agent), "
        "prompt='Act as the ICS validator: read and follow ~/.kiro/skills/ics-validator/agent/reviewer-prompt.md. "
        "Validate " + files + ". Context: <what the file is, customer-facing or internal, which template/skill built it>.' "
        "If the spawn is refused or queued for memory, run `python3 " + VALIDATE + " " + files + "` yourself, open the "
        "renders it lists and do the review in skills/ics-validator/SKILL.md. "
        "(2) Fix every FAIL item and the warnings that are real, then validate again (max 2 fix rounds). "
        "Drive uploads keep the usual rule: a new file name, never overwrite. "
        "(3) In your reply, give the verdict and list what is still open. "
        "If a file is only an intermediate build artefact, stamp it instead: `python3 " + VALIDATE + " --skip <file> --reason \"...\"`."
    )
    print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
