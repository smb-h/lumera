# Shallows notes

The tests check four things. On `data/`, the fact rows match the Shore extract: 211 facts, the same values and statuses. Each input file gets one `file` row, and the count on that row matches the facts taken from it. A file that is not a known kind, a CSV without the packing columns, and a photo with no JSON reading are `refused`, and none of their text becomes a fact. A packing export separated by commas, with the same columns, is read. Running the folder twice returns the same rows. The Docker image, built from `python:3.12-slim`, writes that same file when the daemon is running. The test skips when Docker is not.

A file the program cannot read stays in the output as one row: `fact` is `file`, `status` is `refused`, `value` is `0`, and `source_place` says why. No other row is written from it.

Photos and the scan are read from the JSON copy beside them. Without that copy the file is refused. The program does not look at the image. A chat is read only when lines match the shift-lead export; other sentences in a recognised chat are left out rather than turned into facts.
