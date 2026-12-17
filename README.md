# Lumera Drinks

A plant assistant for Lumera. It repeats a figure only when a paper can stand behind it, and it names that paper. Four depths are in `work/`. The team pages are a sketch on top of that.

## How to run

Team pages, from this folder: `./run`, then open http://127.0.0.1:3000. The first run creates `work/.venv` and installs the Python packages. The page server expects `frontend/node_modules` (`npm install` inside `frontend/` if that folder is missing). Leave the command running. It serves the API on http://127.0.0.1:8000 and the pages on port 3000.

No servers: open `index.html`. Same three pages, facts saved in the file. A note you add disappears when you close it. Uploading a file needs `./run`.

Scored ingest, from this folder:

`docker build -t lumera-shallows work/shallows-ingest` then `docker run --rm -v "$PWD/data":/data:ro -v "$PWD/work":/out lumera-shallows /data /out/shallows-facts.csv`

That prints `211` and writes `work/shallows-facts.csv`. Python 3.12 without Docker: `python ingest.py ../../data ../shallows-facts.csv` from `work/shallows-ingest/`.

## What is where

| Path | What it is |
|---|---|
| `data/` | The plant files for this pack. Photos and the scan are read from the JSON beside them. |
| `work/` | Shore, Shallows, Deep water, and Open sea: code, tests, outputs, notes. |
| `hand-over/` | For the interaction designer. What may be said, what must not, and the test results. |
| `owner-note.md` | Note to Dario, plain language. |
| `ai-record/` | This chat, and `how-i-used-ai.md`. No walkthrough recording. |
| `your-ideas.md` | What else for the plant, and how to improve the pack. The later list lives here. |
| `docs/depth-requirements.md` | The brief's four depths, as bullets. `docs/data-layer-later.md` points at `your-ideas.md`. |
| `backend/` `frontend/` | The team pages. Not the scored ingest. |
| `index.html` | The same pages with no server. |
| `DESIGN.md` | Visual notes for the pages. |
| `from-the-seat-before/` | The draft fact-store spec that Shore reviewed. |

## Where this stopped

Shore, Shallows, Deep water, and Open sea are handed in under `work/`. Come ashore is `hand-over/` and `owner-note.md`. The team pages speak the October power bill and refuse a figure that is not a direct read. They do not recommend a plan, and they do not read a photo that has no text copy. The hand-in form is not filled in.
