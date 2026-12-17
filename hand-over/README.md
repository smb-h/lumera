Stopped after Open sea: the four depths are in work/, and the team pages are a sketch the scored ingest does not depend on.

## What the assistant can say

- One figure, when that claim is a direct read, and it names the paper and the place. The October power bill is 56238.89 USD, from the October bill photo, the total due.
- That it will not speak a single matching claim as a measurement, and why (an estimate, a guess, second hand, a disagreement, a correction, a date that is not settled, or a duplicate).
- That it cannot give one figure when more than one claim matches. Nell's two glass lines stay as two lines.
- "I do not know." when no paper matches. A seam diameter is an example.

The three starter questions on the page are the October power bill, whether the November power bill can be used, and what Nell said about glass.

## What it must not say yet

- The November power total, or the November day and night kWh, as a measurement. Those reads were estimated.
- Either glass cover as the one in force. 14 October says two weeks, glass included. 11 November says glass has no target.
- The December packaging prices as the prices in force. They are written down. Tomas has not accepted that sheet.
- About 600,000 dollars a year, or a one-third cooling saving, as measured.
- A blend limit. Imre said he is not sure yet.
- A number for the September gas bill. Tomas said that bill is missing.
- A weekly plan, a recommendation, or that it knows every decision. Those records are not in this pack.
- Anything read off a photo or scan that has no text copy beside it. The program does not look at the image.

A newer note does not erase an older one. Both stay.

## Test results

On this pack the ingest writes 211 claims plus one row per input file (220 rows). Statuses on the claims: 178 read, 15 contradicted, 7 estimated, 5 duplicate, 2 second hand, 2 approximate, 1 corrected, 1 unknown. The full pack has no unsettled date. The week of 5 October does: all 5 claims that week stay ambiguous until the 13 October line.

Checked by the tests:

- October power is spoken with 56238.89 USD and the October bill photo. November is not spoken as an amount. It stays estimated, on the November bill photo.
- The two glass lines both stay contradicted, and the answer does not pick "2 weeks".
- An unknown question returns "I do not know."
- A file that is not a known kind, a packing export without the expected columns, and a photo with no text copy are refused. Nothing from them becomes a claim.
- A comma-separated packing export with the same columns is read. Reading the folder twice returns the same rows.
- The Docker image writes the same rows as the local run when Docker is running. The test skips when it is not.
- The nine-week replay ends at 211 claims, 206 kept, 5 compacted, 29 still asking for a person. No model ran: 0 tokens and 0 dollars. Year figures in `work/open-memory.md` are that run scaled by 52/9, not a second measurement.

Shore is 8 tests. The ingest is 7, including the Docker one. The spoken answers are 4 tests. The page record (a note and a log line survive, and a failed model call falls back to the paper) is 2 tests.
