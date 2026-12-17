# Your ideas

## What else would you do for this plant?

Reading this pack is done. `work/shallows-ingest/` turns the known files into claims, keeps both price sheets and both glass lines, marks the five repeated packing orders as duplicates, and refuses a file it does not know. Photos and the scan are still read from the text copy beside them. A year of runtime and storage is in `work/open-memory.md`. What is left:

### Read the images

The unseen set will not include the text copies.

- Read the bill photos and the image-only scan.
- Straighten a rotated photo first. The November bill photo is sideways.
- Keep typed print and handwriting apart. The maintenance report has a handwritten line under the signature.
- Emit the same fields as the copies already in `data/`: supplier, tables, notes, page, and source file.
- Mark a token the reader is unsure of, and refuse a layout that is not a known kind. Do not fill a missing cell.
- Stay offline. No paid vision service.
- Check the reader against the copies in `data/` before trusting it on a new file.

### A second reader

- Run more than one extractor over a document.
- No majority vote.
- If one disagrees, hold that document out of answers until a person resolves it.

### Records the pack does not have

Gather these before the assistant recommends anything.

- The weekly plan sheets Nell builds from
- Stock on hand and demand
- Recipes and line rates
- Gas bills and submeters
- The pilot report behind the one-third cooling claim
- Lab release records
- Downtime and shift logs
- A decision record: what was decided, by whom, on which evidence

### The team pages

`./run` and `index.html` are a sketch. Still open: a checked free model that may only phrase the claims it was given, upload of a new known file shape, and a phone layout where the question button does not cover the last row. Notes must stay out of `data/`.

### One check the ingest does not do yet

Compare a meter delta with the billed kWh, and the charge lines with the total. Label a calculated figure as derived. Do not call it a measurement.

## How would you improve this pack?

- Give the packing export a received date. Arrival is taken from the posting date because no received date is on the file.
- Label the text copies beside the photos as a stand-in. The next set will not include them.
- The chat lines from 5 to 9 October can be read as October or as May. The 13 October line is what settles the file. Say that next to the export.
- Put an acceptance mark on the December price sheet. The prices are present, and Tomas has not accepted them.
- Say which status words are in force. The program uses read, estimated, approximate, second_hand, duplicate, contradicted, corrected, unknown, and ambiguous. A file row is only read or refused.
