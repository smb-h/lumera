From the repo root: `docker build -t lumera-shallows work/shallows-ingest` then `docker run --rm -v "$PWD/data":/data:ro -v "$PWD/work":/out lumera-shallows /data /out/shallows-facts.csv`

That is the Shallows command. It reads `data/` and writes `shallows-facts.csv` here. The same reader is what Shore, the week replay, and the team pages use.

| Path | What it is |
|---|---|
| `shore-facts.csv` `shore-statuses.md` `shore-spec-review.md` | Shore: the facts, the status words, and what to change in the draft spec. |
| `shore/` | The small service the Shore tests call. It reads through `shallows-ingest/`. |
| `shallows-ingest/` | The program, its tests, `requirements.txt`, `statuses.md`, and its own README for the tests. |
| `shallows-facts.csv` `shallows-notes.md` | The ingest output on this pack, and what the tests check. |
| `deep-design.md` | Deep water: the assistant on one page. |
| `open-memory.md` `open-replay.py` `open-replay-log.csv` | Open sea: memory rules, the replay, and one row per week. |
| `requirements.txt` | Python packages for `./run` and the Shore service. The ingest itself uses the standard library. |

Other commands, from the repo root unless noted:

- Tests for the ingest: `python -m unittest discover -s tests -v` inside `work/shallows-ingest/`. The Docker check skips when Docker is not running.
- Without Docker: `python ingest.py ../../data ../shallows-facts.csv` inside `work/shallows-ingest/`. Use Python 3.12.
- Shore tests: `python -m unittest discover -s tests -v` inside `work/`, with `work/.venv` after `./run` has created it.
- Week replay: `python open-replay.py` inside `work/`. It rewrites `open-replay-log.csv`. The milliseconds will not match the note on a second run. The claim counts should.
