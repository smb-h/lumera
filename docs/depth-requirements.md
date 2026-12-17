# Depth requirements

From `01-your-brief.pdf`. Bullets are what the brief asks for.

## Shore

- Turn every file in `data/` into facts.
- A fact is one thing the plant can use: what it is, its value, its unit, and the period it covers.
- Give every fact its source: the file, and the place in it (page, cell, row, or message time).
- Give every fact a status. Choose the status words, and explain each one.
- Read `from-the-seat-before/fact-store-draft-spec.md`. Say what in it would make the assistant give a wrong answer. Use examples from these files.
- Hand in `work/shore-facts.csv`, one row per fact, columns: `fact`, `value`, `unit`, `period_start`, `period_end`, `status`, `source_file`, `source_place`, `stated_by`, `stated_on`.
- Write dates as `YYYY-MM-DD`.
- Hand in `work/shore-statuses.md`: each status word and what it means.
- Hand in `work/shore-spec-review.md`: what to change in the spec, and why.

## Shallows

- Build the Shore step as a small, well-structured program with tests.
- They run it on a second set of files. Same kinds of file as `data/`, not always the same formats.
- When the program meets something it does not know, it says so and does not guess.
- All code in `work/shallows-ingest/`.
- One command, from that folder: `python ingest.py INPUT_FOLDER OUTPUT.csv`.
- Output has one row per fact and the Shore columns.
- Add one row per input file: `fact` is `file`, `value` is the number of facts read, `status` is `read` or `refused`. Put the refusal reason in `source_place`.
- Free tools only: no paid model, no API key, no internet.
- They run it with Python 3.12 on Ubuntu 24.04.
- Provide `requirements.txt`, and any system packages in `apt.txt`, or a Dockerfile.
- Before hand-in, run the command on `data/` in a clean environment.
- Hand in `work/shallows-ingest/`: code, tests, `requirements.txt`, `statuses.md`, and a README on running the tests.
- Hand in `work/shallows-notes.md`: what the tests check, and what happens to a file it cannot read.

## Deep water

- Design the whole assistant on one page.
- Show its memory.
- Show where code decides and where a model decides.
- Show how each stage is tested.
- For each part, name the file in `data/` that would break a simple version, and say how.
- For each test, give a result from these files.
- Hand in `work/deep-design.md` or `work/deep-design.pdf`.

## Open sea

- Decide what the memory keeps, what it compacts, what it forgets, and what it asks again.
- Give each rule an example from these files.
- Replay the files through the program, one week at a time, in the order the files and messages arrived.
- Log what the memory holds and what it costs each week.
- Report numbers from that run, not estimates.
- Say what a year would cost, and how that figure was worked out.
- Cost means runtime and storage, plus tokens and dollars if a model is used. State the price assumed.
- Local open models are allowed.
- Hand in `work/open-memory.md`.
- Hand in `work/open-replay-log.csv`, one row per week.

## Wherever you stop

- Hand in `hand-over/` for the interaction designer. First line: where you stopped.
- In that hand-over: what the assistant can say, what it must not say yet, and the test results.
- Hand in `owner-note.md` to Dario, plain language, at most 200 words.
