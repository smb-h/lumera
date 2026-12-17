# Open sea

The memory keeps claims. It does not keep a second copy of a duplicate, and it does not keep a chat line that never became a claim. It asks again when a claim is not safe to speak as a measurement.

## Rules

**Keep.** Every claim stays, including one that a later claim disagrees with. Nell's cover rule on 14 October and her cover rule on 11 November both stay. The signed price and the December price both stay.

**Compact.** A duplicate packing row keeps its fact, status, file, and place. The value is not stored again. The link points at the first row. Five production orders at the bottom of `ERP_export_packing_Nov2026.csv` are compacted this way. On the last week the full store was 136231 bytes and the compacted store was 135435 bytes.

**Forget.** A chat line that states no claim is not stored. Across the nine weeks, 19 lines were forgotten. In the week of 26 October that was "Thank you all", "Ravi Lindqvist left", and "Nell Okafor added Kasia Morel".

**Ask again.** Ask when the status is `ambiguous`, `contradicted`, `estimated`, `approximate`, `second_hand`, or `unknown`. Also ask when the claim says a document is missing or not accepted (`gas_bill`, `price_sheet_review`). In the week of 5 October all 5 claims were `ambiguous`, because `05/10/2026` can be 5 October or 10 May and that week's lines do not settle it. The 13 October line settles the calendar the next week. At the end of the replay, 29 claims still need a person: the two cover rules, the November estimated reads, the "$600,000", the pilot's "one third", Imre's "not sure yet", the missing September gas bill, and the price sheet Tomas has not accepted.

## Arrival

A chat line arrives on its timestamp. A bill arrives on the date printed on it. The price workbook arrives on its created date, 13 November. The scan arrives on the date in the filename, 30 November. The packing export has no received date, so each row arrives on its posting date.

## The run

`work/open-replay.py` rebuilds the store at the end of each week from what had arrived, using the same reader as the ingest. `work/open-replay-log.csv` is that run. No model was called. The price assumed is $0 per million tokens. Tokens are 0 and dollars are 0 in every week.

| Week | Arrived | Claims | Kept | Compacted | Forgotten | Ask | ms | Bytes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 5 Oct | chat 8 | 5 | 5 | 0 | 3 | 5 | 0.140 | 3429 |
| 12 Oct | chat 7 | 11 | 11 | 0 | 1 | 6 | 0.233 | 7787 |
| 19 Oct | chat 5 | 15 | 15 | 0 | 1 | 11 | 0.217 | 11115 |
| 26 Oct | chat 6 | 18 | 18 | 0 | 3 | 12 | 0.247 | 12975 |
| 2 Nov | chat 7, packing 30, October bill | 65 | 64 | 1 | 3 | 13 | 0.950 | 42047 |
| 9 Nov | chat 7, packing 34, price workbook | 129 | 128 | 1 | 3 | 16 | 2.085 | 85214 |
| 16 Nov | chat 6, packing 29 | 163 | 160 | 3 | 2 | 20 | 2.423 | 106045 |
| 23 Nov | chat 5, packing 19 | 185 | 180 | 5 | 3 | 20 | 2.692 | 119416 |
| 30 Nov | November bill, scan | 211 | 206 | 5 | 0 | 29 | 2.961 | 135435 |

The nine rebuilds took 11.948 ms and ended at 211 claims, the same store as the full ingest.

## A year

The year figure uses only those measured totals. Runtime: 11.948 / 9 × 52 = 69.033 ms. Storage: 135435 / 9 × 52 = 782513.3 bytes. Tokens stay 0, so at the assumed price of $0 per million tokens the year costs $0.
