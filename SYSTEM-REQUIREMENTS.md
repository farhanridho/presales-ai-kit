# System requirements

| Needed | Why | Check | Install |
|---|---|---|---|
| Python 3.9+ | installer and skill scripts | `python3 --version` | python.org, or `brew install python` |
| pip | Python libraries | `python3 -m pip --version` | comes with Python |
| Git | clone the kit | `git --version` | git-scm.com |
| Node 20+ (optional) | `pptxgenjs`, `docx` helpers | `node --version` | nodejs.org |
| LibreOffice (recommended) | render .docx/.pptx/.xlsx to PDF or images to check the layout | `soffice --version` | libreoffice.org |
| Poppler (optional) | PDF to image (`pdftoppm`) | `pdftoppm -v` | `brew install poppler`, or poppler-utils |
| draw.io desktop (optional) | open and export .drawio | open the app | drawio.com |
| Kiro IDE or Kiro CLI | the AI tool that reads skills and steering | `kiro-cli --version` | kiro.dev |

Python libraries: `requirements.txt` (core) and `requirements-optional.txt`.
Node packages: `package.json`.

Without LibreOffice the skills still build files, but the layout check can only inspect the file structure, not a rendered picture. Open the result yourself before sending it to a customer.
