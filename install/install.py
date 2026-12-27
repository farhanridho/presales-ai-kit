#!/usr/bin/env python3
"""Presales AI Kit installer. Standard library only (Python 3.9+).

It COPIES the kit's skills, steering and brand assets into your Kiro folders and never overwrites
anything that already exists. Everything it adds is written to a manifest so `uninstall` removes
only what the kit installed.

  python3 install/install.py --dry-run          show what would happen, change nothing
  python3 install/install.py                    install (asks nothing, skips what exists)
  python3 install/install.py verify             check frontmatter, router, dependencies
  python3 install/install.py uninstall          remove only what this kit installed
  python3 install/install.py list               show what the kit contains

Useful options:
  --home PATH            use another home folder (testing)
  --workspace PATH       install skills/steering/hooks into PATH/.kiro instead of ~/.kiro
  --no-third-party       skip impeccable, hallmark, frontend-slides, docx, xlsx, pptx ...
  --no-customers         skip the customer steering briefs
  --only a,b,c           install only these skill names
  --with-hooks           also install the example hooks (off by default)
  --with-agents          also copy agents/ics-validator.json to ~/.kiro/agents if absent
  --update               replace skills that THIS KIT installed earlier (backup first)
  --install-requirements run pip install -r requirements.txt and npm install
"""
import argparse
import datetime
import json
import os
import shutil
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "1.0.0"
MANIFEST_NAME = "ics-presales-kit-manifest.json"


def p(*a):
    print(*a, flush=True)


def read_frontmatter(path):
    try:
        t = open(path, encoding="utf-8").read()
    except OSError:
        return None
    if not t.startswith("---"):
        return None
    end = t.find("\n---", 3)
    if end < 0:
        return None
    fm = {}
    cur = None
    for ln in t[3:end].split("\n"):
        if ln and not ln.startswith((" ", "\t")) and ":" in ln:
            k, v = ln.split(":", 1)
            cur = k.strip()
            fm[cur] = v.strip().strip("\"'")
        elif cur and ln.strip():
            fm[cur] = (fm[cur] + " " + ln.strip()).strip()
    return fm


def list_dirs(path):
    if not os.path.isdir(path):
        return []
    return sorted(d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d)) and not d.startswith("."))


def list_files(path, ext):
    if not os.path.isdir(path):
        return []
    return sorted(f for f in os.listdir(path) if f.endswith(ext))


class Ctx:
    def __init__(self, a):
        self.a = a
        self.home = os.path.abspath(os.path.expanduser(a.home)) if a.home else os.path.expanduser("~")
        root = os.path.abspath(os.path.expanduser(a.workspace)) if a.workspace else self.home
        self.base = os.path.join(root, ".kiro")  # skills, steering, hooks
        self.global_kiro = os.path.join(self.home, ".kiro")  # assets and hook scripts (paths in skills use ~/.kiro)
        self.manifest_path = os.path.join(self.base, MANIFEST_NAME)
        self.manifest = {"kit": "presales-ai-kit", "version": VERSION, "installed": []}
        if os.path.exists(self.manifest_path):
            try:
                self.manifest = json.load(open(self.manifest_path, encoding="utf-8"))
            except Exception:
                pass
        self.owned = {e["path"] for e in self.manifest.get("installed", [])}
        self.stats = {"installed": 0, "skipped": 0, "updated": 0}
        self.backup_dir = os.path.join(self.global_kiro, "ics-backup", datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))

    def record(self, path, kind):
        if path not in self.owned:
            self.manifest["installed"].append({"path": path, "kind": kind})
            self.owned.add(path)

    def copy(self, src, dst, kind):
        """Copy file or dir. Never overwrites. Returns a status string."""
        exists = os.path.lexists(dst)
        if exists and dst in self.owned and self.a.update:
            if not self.a.dry_run:
                bk = os.path.join(self.backup_dir, os.path.relpath(dst, os.path.dirname(self.base)))
                os.makedirs(os.path.dirname(bk), exist_ok=True)
                shutil.move(dst, bk)
            exists = False
            self.stats["updated"] += 1
            tag = "update (backup kept)"
        elif exists:
            self.stats["skipped"] += 1
            who = "installed by this kit earlier" if dst in self.owned else "yours, left untouched"
            p("  skip     %-34s exists (%s)" % (os.path.basename(dst), who))
            return "skip"
        else:
            tag = "install"
            self.stats["installed"] += 1
        p("  %-8s %s" % (tag.split()[0], os.path.relpath(dst, os.path.expanduser("~")) if dst.startswith(os.path.expanduser("~")) else dst))
        if not self.a.dry_run:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if os.path.isdir(src):
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "node_modules", ".DS_Store"))
            else:
                shutil.copy2(src, dst)
            self.record(dst, kind)
        return "ok"

    def save(self):
        if self.a.dry_run:
            return
        os.makedirs(os.path.dirname(self.manifest_path), exist_ok=True)
        self.manifest["version"] = VERSION
        json.dump(self.manifest, open(self.manifest_path, "w", encoding="utf-8"), indent=2)


def kit_skills(a):
    out = [("skills", n) for n in list_dirs(os.path.join(KIT, "skills"))]
    if not a.no_third_party:
        out += [("third-party/skills", n) for n in list_dirs(os.path.join(KIT, "third-party", "skills"))]
    if a.only:
        wanted = {x.strip() for x in a.only.split(",") if x.strip()}
        out = [(g, n) for g, n in out if n in wanted]
    return out


def cmd_install(a):
    c = Ctx(a)
    p("Presales AI Kit %s -> %s%s" % (VERSION, c.base, "   [DRY RUN, nothing is changed]" if a.dry_run else ""))
    if not os.path.isdir(os.path.join(KIT, "skills")):
        p("ERROR: run this from a full clone of the kit (skills/ folder not found).")
        return 1

    p("\n[1/5] Skills -> %s" % os.path.join(c.base, "skills"))
    for grp, name in kit_skills(a):
        c.copy(os.path.join(KIT, grp, name), os.path.join(c.base, "skills", name), "skill")

    p("\n[2/5] Steering -> %s" % os.path.join(c.base, "steering"))
    files = [os.path.join(KIT, "steering", f) for f in list_files(os.path.join(KIT, "steering"), ".md")]
    if not a.no_customers:
        files += [os.path.join(KIT, "steering", "customers", f) for f in list_files(os.path.join(KIT, "steering", "customers"), ".md")]
    for f in files:
        c.copy(f, os.path.join(c.base, "steering", os.path.basename(f)), "steering")

    p("\n[3/5] Brand assets -> %s" % os.path.join(c.global_kiro, "ics-assets"))
    src = os.path.join(KIT, "assets", "ics-brand")
    if os.path.isdir(src):
        c.copy(src, os.path.join(c.global_kiro, "ics-assets", "ics-brand"), "assets")

    if a.with_hooks:
        p("\n[4/5] Hooks -> %s (+ scripts in %s)" % (os.path.join(c.base, "hooks"), os.path.join(c.global_kiro, "ics-hooks")))
        for f in list_files(os.path.join(KIT, "hooks"), ".json"):
            c.copy(os.path.join(KIT, "hooks", f), os.path.join(c.base, "hooks", f), "hook")
        for f in list_files(os.path.join(KIT, "hooks", "scripts"), ".py"):
            if not f.startswith("test_"):
                c.copy(os.path.join(KIT, "hooks", "scripts", f), os.path.join(c.global_kiro, "ics-hooks", f), "hook-script")
    else:
        p("\n[4/5] Hooks: skipped (add --with-hooks to install the 3 examples)")

    if a.with_agents:
        p("\n[5/5] Agents -> %s" % os.path.join(c.global_kiro, "agents"))
        c.copy(os.path.join(KIT, "agents", "ics-validator.json"), os.path.join(c.global_kiro, "agents", "ics-validator.json"), "agent")
    else:
        p("\n[5/5] Agents: skipped (add --with-agents to copy the ics-validator agent definition)")

    c.save()
    s = c.stats
    p("\nDone. installed=%d  updated=%d  skipped(kept yours)=%d" % (s["installed"], s["updated"], s["skipped"]))
    if a.dry_run:
        p("This was a dry run. Run again without --dry-run to apply.")
    else:
        p("Manifest: %s" % c.manifest_path)
        p("Next: python3 install/install.py verify   then restart Kiro (or open a new chat).")

    if a.install_requirements and not a.dry_run:
        install_requirements()
    return 0


def install_requirements():
    import subprocess
    req = os.path.join(KIT, "requirements.txt")
    p("\nInstalling Python requirements ...")
    subprocess.call([sys.executable, "-m", "pip", "install", "-r", req])
    if shutil.which("npm"):
        p("Installing Node packages ...")
        subprocess.call(["npm", "install", "--no-audit", "--no-fund"], cwd=KIT)
    else:
        p("npm not found: Node packages (pptxgenjs, docx) skipped. Install Node 20+ if you need them.")


def cmd_uninstall(a):
    c = Ctx(a)
    items = c.manifest.get("installed", [])
    if not items:
        p("Nothing to uninstall: no manifest at %s" % c.manifest_path)
        return 0
    p("Uninstall: removing only what the kit installed%s" % ("   [DRY RUN]" if a.dry_run else ""))
    for e in reversed(items):
        path = e["path"]
        if os.path.lexists(path):
            p("  remove   %s" % path)
            if not a.dry_run:
                shutil.rmtree(path) if os.path.isdir(path) and not os.path.islink(path) else os.remove(path)
        else:
            p("  gone     %s" % path)
    if not a.dry_run:
        os.remove(c.manifest_path)
        p("Done. Backups (if any) are in %s" % os.path.join(c.global_kiro, "ics-backup"))
    return 0


def cmd_verify(a):
    c = Ctx(a)
    problems = 0
    p("Verify %s\n" % c.base)
    skills_dir = os.path.join(c.base, "skills")
    kit_names = {n for _, n in kit_skills(argparse.Namespace(no_third_party=False, only=None))}
    found = 0
    for n in list_dirs(skills_dir):
        if n not in kit_names:
            continue
        if os.path.join(skills_dir, n) not in c.owned:
            p("  --   %-28s yours (same name as a kit skill), not checked" % n)
            continue
        found += 1
        fm = read_frontmatter(os.path.join(skills_dir, n, "SKILL.md"))
        if fm is None:
            p("  FAIL %-28s SKILL.md or frontmatter missing" % n)
            problems += 1
            continue
        issues = []
        if fm.get("name") != n:
            issues.append("name '%s' != folder" % fm.get("name"))
        d = fm.get("description", "")
        if not d:
            issues.append("no description")
        elif len(d) > 1024:
            issues.append("description %d chars (max 1024)" % len(d))
        elif len(d) < 60:
            issues.append("description very short, Kiro may not match it")
        if "triggers" in fm:
            p("  note %-28s has an extra 'triggers:' field; Kiro ignores it, only the description is matched" % n)
        if issues:
            problems += 1
            p("  WARN %-28s %s" % (n, "; ".join(issues)))
        else:
            p("  ok   %-28s" % n)
    p("\n  %d kit skills found in %s" % (found, skills_dir))
    router = os.path.join(c.base, "steering", "ics-presales-router.md")
    if os.path.exists(router) and "inclusion: always" in open(router, encoding="utf-8").read(400):
        p("  ok   steering router present (inclusion: always)")
    else:
        p("  WARN steering router missing or not 'always'. Skills may not trigger on their own.")
        problems += 1
    brand = os.path.join(c.global_kiro, "ics-assets", "ics-brand", "logo")
    p("  %s brand assets (%s)" % ("ok  " if os.path.isdir(brand) else "WARN", brand))
    if sys.version_info < (3, 9):
        p("  WARN Python %s is old; use 3.9+" % sys.version.split()[0])
    mods = ["PIL", "docx", "pptx", "openpyxl", "lxml", "pdfplumber", "pymupdf", "pypdf", "reportlab", "defusedxml"]
    miss = []
    for m in mods:
        try:
            __import__(m)
        except Exception:
            miss.append(m)
    if miss:
        p("  WARN Python packages missing: %s  -> pip install -r requirements.txt" % ", ".join(miss))
    else:
        p("  ok   Python packages importable")
    p("  %s node: %s" % ("ok  " if shutil.which("node") else "WARN", shutil.which("node") or "not found (needed only for pptxgenjs / docx-js helpers)"))
    p("\n%s" % ("All checks passed." if not problems else "%d item(s) need attention." % problems))
    return 0 if not problems else 2


def cmd_list(a):
    p("Skills (ICS):")
    for n in list_dirs(os.path.join(KIT, "skills")):
        p("  " + n)
    p("Skills (third party, copied with their licenses):")
    for n in list_dirs(os.path.join(KIT, "third-party", "skills")):
        p("  " + n)
    p("Steering:")
    for f in list_files(os.path.join(KIT, "steering"), ".md"):
        p("  " + f)
    for f in list_files(os.path.join(KIT, "steering", "customers"), ".md"):
        p("  customers/" + f)
    p("Hooks:")
    for f in list_files(os.path.join(KIT, "hooks"), ".json"):
        p("  " + f)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="install", choices=["install", "uninstall", "verify", "list"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--home")
    ap.add_argument("--workspace")
    ap.add_argument("--no-third-party", action="store_true")
    ap.add_argument("--no-customers", action="store_true")
    ap.add_argument("--only")
    ap.add_argument("--with-hooks", action="store_true")
    ap.add_argument("--with-agents", action="store_true")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--install-requirements", action="store_true")
    a = ap.parse_args()
    return {"install": cmd_install, "uninstall": cmd_uninstall, "verify": cmd_verify, "list": cmd_list}[a.command](a)


if __name__ == "__main__":
    sys.exit(main())
