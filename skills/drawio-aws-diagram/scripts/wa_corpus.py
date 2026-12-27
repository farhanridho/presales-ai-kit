#!/usr/bin/env python3
"""Acquire the live AWS Well-Architected question / best-practice inventory (ACQUIRE_CORPUS).

Usage: wa_corpus.py OUTDIR
Reads https://docs.aws.amazon.com/wellarchitected/latest/framework/toc-contents.json over HTTPS only,
and writes OUTDIR/questions.jsonl, OUTDIR/best-practices.jsonl and OUTDIR/manifest.json following the
schema of the aws-well-architected-review skill (references/phase-live-inventory.md).
Structure of the index: Appendix > pillar > category > question > best practice. Pillar names are
discovered from the index, never hard-coded. Exit code 1 when validation fails. Stdlib only.
"""
import datetime
import json
import os
import re
import sys
import urllib.request

BASE = "https://docs.aws.amazon.com/wellarchitected/latest/framework/"
INDEX = BASE + "toc-contents.json"
BP = re.compile(r"^([A-Z]{2,5}\d{2})-BP\d{2}\b")


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    req = urllib.request.Request(INDEX, headers={"User-Agent": "kirocrew-wa-corpus"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    bps, questions = {}, {}

    def walk(node, parent, pillar):
        title = node.get("title", "")
        m = BP.match(title)
        if m:
            bp_id = title.split()[0]
            qid = m.group(1)
            bps.setdefault(bp_id, {
                "schema_version": "wa-review.corpus.v1", "pillar_id": slug(pillar), "pillar_name": pillar,
                "question_id": qid, "question_title": parent.get("title", "") if parent else "",
                "question_url": BASE + parent.get("href", "") if parent else "", "bp_id": bp_id,
                "bp_title": title[len(bp_id):].strip(), "bp_url": BASE + node.get("href", ""), "retrieved_at": now})
            questions.setdefault(qid, {"question_id": qid, "pillar_id": slug(pillar), "pillar_name": pillar,
                                       "question_title": parent.get("title", "") if parent else "",
                                       "question_url": BASE + parent.get("href", "") if parent else "", "bps": 0})
            questions[qid]["bps"] += 1
        for child in node.get("contents", []) or []:
            walk(child, node, pillar)

    for top in data.get("contents", []):
        if top.get("title", "").lower().startswith("appendix"):
            for pillar in top.get("contents", []):
                for child in pillar.get("contents", []) or []:
                    walk(child, pillar, pillar.get("title", ""))

    with open(os.path.join(out, "best-practices.jsonl"), "w", encoding="utf-8") as fh:
        for bp in sorted(bps.values(), key=lambda b: b["bp_id"]):
            fh.write(json.dumps(bp, ensure_ascii=False) + "\n")
    with open(os.path.join(out, "questions.jsonl"), "w", encoding="utf-8") as fh:
        for q in sorted(questions.values(), key=lambda b: b["question_id"]):
            fh.write(json.dumps(q, ensure_ascii=False) + "\n")

    per_pillar = {}
    for bp in bps.values():
        per_pillar.setdefault(bp["pillar_name"], set()).add(bp["bp_id"])
    problems = []
    if not bps:
        problems.append("zero best practices parsed")
    if any(not q["question_title"] for q in questions.values()):
        problems.append("some questions have no title")
    if any(not q["bps"] for q in questions.values()):
        problems.append("some questions have no best practice")
    if per_pillar and max(len(v) for v in per_pillar.values()) > 0.6 * len(bps):
        problems.append("one pillar holds most best practices (implausible spread)")
    manifest = {"schema_version": "wa-review.manifest.v1", "valid": not problems, "problems": problems,
                "source": INDEX, "retrieved_at": now,
                "pillars": {k: len(v) for k, v in sorted(per_pillar.items())},
                "questions": len(questions), "best_practices": len(bps)}
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    print(json.dumps(manifest, indent=1))
    sys.exit(0 if manifest["valid"] else 1)


if __name__ == "__main__":
    main()
