# Status words

A fact row uses one of these words. The word says whether the assistant may speak the figure.

- `read` — copied as the source states it. October's total, `$56,238.89`, is `read`.
- `estimated` — the document itself marks the figure as an estimate. November's day and night kWh are read type E, so they are `estimated`. The November total is `estimated` because those kWh are inside it.
- `approximate` — a person said "about". Tomas's `$600,000` a year and Dario's `2%` are `approximate`.
- `second_hand` — the source is repeating a document that is not in this pack. The "one third" cooling saving cites the assistant pilot report.
- `duplicate` — the same record is pasted again in the file. The first stays `read`. Five packing orders at the bottom of the export are `duplicate`.
- `contradicted` — someone else, or the same person on another day, states a different value, and neither line takes the other back. Nell's two cover rules are both `contradicted`.
- `corrected` — the same person replaced their own line the same day. Imre's "filler A at 60%" is `corrected`. "Both fillers at 60%" two minutes later stays `read`.
- `unknown` — the speaker says they do not have the number. Imre's "not sure yet" on litres per day from the RO unit is `unknown`.
- `ambiguous` — a date can be read two ways and the file does not settle it. No fact in this pack has this status.

A file row (`fact` is `file`) uses only `read` or `refused`. `read` means the file was a known kind. `value` is how many facts were taken from it. `refused` means the file was left unread. The reason is in `source_place`, and `value` is `0`.
