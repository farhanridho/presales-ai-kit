import zipfile, re, sys, os, html, json

DECK = sys.argv[1]
OUT = sys.argv[2]
z = zipfile.ZipFile(DECK)
names = z.namelist()

# slide order from presentation.xml + rels
pres = z.read("ppt/presentation.xml").decode("utf8", "ignore")
rels = z.read("ppt/_rels/presentation.xml.rels").decode("utf8", "ignore")
rid2t = dict(re.findall(r'<Relationship [^>]*?Id="(rId\d+)"[^>]*?Target="([^"]+)"', rels))
rid2t.update({a: b for b, a in re.findall(r'<Relationship [^>]*?Target="([^"]+)"[^>]*?Id="(rId\d+)"', rels)})
order = re.findall(r'<p:sldId [^>]*?r:id="(rId\d+)"', pres)
slides = ["ppt/" + rid2t[r] for r in order]
print("slides:", len(slides))

def texts(xml):
    out = []
    for para in re.findall(r"<a:p>.*?</a:p>|<a:p [^>]*>.*?</a:p>", xml, re.S):
        t = "".join(re.findall(r"<a:t>(.*?)</a:t>", para, re.S))
        t = html.unescape(t).strip()
        if t:
            out.append(t)
    return out

res = []
for i, s in enumerate(slides, 1):
    xml = z.read(s).decode("utf8", "ignore")
    relp = s.replace("slides/", "slides/_rels/") + ".rels"
    rl = z.read(relp).decode("utf8", "ignore") if relp in names else ""
    media = re.findall(r'Target="\.\./media/([^"]+)"', rl)
    notes_t = re.findall(r'Target="\.\./notesSlides/([^"]+)"', rl)
    notes = []
    if notes_t:
        nx = z.read("ppt/notesSlides/" + notes_t[0]).decode("utf8", "ignore")
        notes = texts(nx)
    pics = len(re.findall(r"<p:pic>", xml))
    res.append({"n": i, "file": s, "text": texts(xml), "media": media, "pics": pics, "notes": notes})

json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
for r in res[:40]:
    print(f"\n--- SLIDE {r['n']} (pics={r['pics']}, media={len(r['media'])}) ---")
    print(" | ".join(r["text"])[:900])
    if r["notes"]:
        print("NOTES:", " | ".join(r["notes"])[:600])
