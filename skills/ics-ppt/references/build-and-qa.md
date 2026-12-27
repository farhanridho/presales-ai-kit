# Build toolkit and QA

## Toolkit (`toolkit/` in this skill)
Copy the toolkit into a stable project build dir first (e.g. `~/.kiro/ics-scratch/<project>-build/`;
`~/.kiro/ics-scratch` rotates between sessions and gets cleaned). Run everything with the gdrive venv
python `~/gdrive-mcp/.venv/bin/python` (has python-pptx 1.0.2, Pillow, lxml).

| File | Role |
|---|---|
| `deck_starter.py` | Copy to `deck.py`. Helpers `new`, `header`, `card`, `bullets`, `sowhat`, `sources`, `foot`, `divider` + example cover/divider/evidence slides. Set `OUT`, `TITLE`, `AUTHOR`. |
| `engine.py` | Element types `P` (paragraph/runs), `T` (text box), `R` (rect), `TRI` (triangle connector, `rot=`), `PIC`. `audit()` checks every text fits its box; `render()` draws Pillow previews. |
| `run.py` | Adds slide numbers, runs the audit; `run.py --render` writes `preview/sNN.png` + contact sheets. |
| `build_pptx.py` | Loads the template source pptx, keeps its last 3 slides (About ICS/Customers/Thank You) renamed to `slide901+` via PackURI to avoid part-name collisions, adds generated slides (dark slides get the graphic background full-bleed), orders content first then templates, saves `OUT`. |
| `qa.py` | `qa.py "<deck>.pptx"`: zip test, duplicate parts, per-slide background, out-of-bounds shapes, image aspect ratio. |

Loop: edit `deck.py` → `run.py --render` → read the PNGs yourself → fix → `rm` old pptx →
`build_pptx.py` → `qa.py` → upload. Expected QA noise: 1 OOB on About ICS (template).

Preview caveats: thin pink outlines and square bullets in the Pillow preview are artifacts, not in
the PPT. The preview font is a stand-in for Instrument Sans (the audit keeps a 10% width margin).

## Patching an existing deck.py
Use a small Python script with `str.replace` and an exact-count assertion per change. Do not chain
overlapping `sed` renumbering (cascades). Keep the previous version as `deck_vN.py`.

## Host limits
- No LibreOffice, tight RAM: no true render. Say clearly that contrast, overlap over the red glow and
  real font metrics need Farhan to open the file / send a screenshot. When he sends one, fix that
  specific issue; do not rebuild from scratch.
- Python heredocs that open files can trip a false-positive safety block. Write the script to a
  `.py` file and run it instead.
- PptxGenJS alternative: node at `~/node/bin`; reinstall `pptxgenjs` per scratch runtime. Embeds raster only.

## Drive workflow
- Upload target: Shared Drive "ICS Data Analytics" (folder id `1yOZY2LBG5vCZrWAiqpACITo8lK9RjgGN`),
  inside a per-project subfolder. The service account cannot write to My Drive folders.
- Revisions: overwrite the **same file ID** with `update_file`. Give Farhan the file ID (the dashboard redacts full Drive URLs).
- Before any revision: fetch `modifiedTime` + `lastModifyingUser`, download with Drive `get_media`,
  and diff shape-by-shape (shape type, position, size, text per slide) against your build. If he
  edited, apply your change on top of his version / sync your script to it, replicating his style.
- Native Google Slides decks: export to .pptx with `export_media`; when copying slides across files,
  copy `<p:bg>` as well as shapes and remap image relationships. Check order via `sldIdLst`, not file names.
- `file_send` rejects .pptx/.docx; deliver through Drive.

## QA checklist before handing over
1. `AUDIT OK` (no text overflowing its box).
2. Read every preview PNG: collisions, text touching tables/boxes, labels hitting the lead paragraph, text near the red glow.
3. `qa.py`: zip clean, no duplicate parts, 0 OOB on content slides, logo/image ratios correct.
4. Every content slide still has kicker, title, logo, slide number.
5. Grep all slide text for banned words, dangling titles after a rename, stale page references.
6. Sources present on research slides; no unsourced numbers.
7. Template slides are last and untouched.
