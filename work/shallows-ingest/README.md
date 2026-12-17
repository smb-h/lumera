From this folder: `python -m unittest discover -s tests -v`

The image runs the same command. From the repo root: `docker build -t lumera-shallows work/shallows-ingest` then `docker run --rm -v "$PWD/data":/data:ro -v "$PWD/work":/out lumera-shallows /data /out/shallows-facts.csv`
