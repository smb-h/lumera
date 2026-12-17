# Deep water

The assistant answers a planning or energy question only from claims it can point at. A newer claim does not delete an older one. If no claim it is allowed to say answers the question, it says it does not know.

```
files → reader (code) → claims → links (code) → memory
question → retrieve (code) → allowed? (code) → sentence (model) + source
                         ↘ no → "I do not know" (code)
a second reader disagrees → hold the file for a person (code)
```

## Memory

A claim is one row: what, value, unit, period, status, file, place, speaker, date. Rows are append-only. The graph stores those rows and the links: document, speaker, duplicate, a later price pointing at the signed price, and a contradiction. Status stays on the row. The December price points at the April price. It does not replace it.

## Code and the model

Code reads a known file, accepts a date or a number only when one reading is possible, sets status, links claims, refuses an unknown file, and chooses which claims may be spoken. The model writes the sentence from those claims and keeps the citation. It does not pick the number, fill a silence, or choose a winner.

## Parts, and the test from these files

**Read.** `ERP_export_packing_Nov2026.csv` is semicolon-separated, with comma decimals and five repeated orders. A comma reader splits the rows, and a sum counts the repeats. `IMG_4502.jpg` is a sideways photo with no text. Result: 112 packing rows. Row 4 is 19896 L on 2026-11-02. Five later rows are `duplicate`. The photo is read from the JSON beside it: day energy 293600 kWh, `estimated`.

**Remember.** `Halvorsen_price_list_2026.xlsx` has a signed list and a December list that says to ignore the first. One key per code would keep only the later price. Result: CAN-330-B stays 96.4 and 106.04. END-202-T is only on the December sheet, 25.31.

**Speak.** `IMG_4471.jpg` is October's actual total. `IMG_4502.jpg` is the next month, and its energy reads are estimated. Newest-wins answers October with November. The chat adds "about", a same-day correction, and "not sure yet". Result: October total 56238.89 USD, `read`, 1–31 Oct. November total 54956 USD, `estimated`. "A at 60%" is `corrected`. "$600,000" is `approximate`. "not sure yet" is `unknown`.

**Answer.** `shift-leads-group-chat.txt`. A passage search returns one message and drops the other. Result: both cover rules stay `contradicted`, "2 weeks, glass included" on 14 Oct and "glass has no target" on 11 Nov. The reply shows both places, or says it does not know which rule stands.

**Hold.** A second reading of `scan_20261130_0912.pdf` that disagrees on one field. A majority would still store the page. Result: not run. One dissent holds the file until a person resolves it. This pass is one reader: 14 facts, and the handwritten "off" stays apart from the typed report.

Shore, 8 tests, passed: duplicates, the comma decimal, October against November, both prices, both cover rules, the status words, the handwriting. Shallows, 7 tests on Python 3.12, passed: the same 211 facts, one row per file, unknown files refused, a comma packing export read. The `python:3.12-slim` image wrote the same 220 rows.
