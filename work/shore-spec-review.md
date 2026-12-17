# Fact store draft, what to change

The draft keeps one row per key and lets a newer value replace the older one. That is the change that makes the assistant answer wrong.

Keep every claim. A new claim can point at the one it disagrees with. It does not delete it.

The October electricity total is `$56,238.89` on `IMG_4471.jpg`, for 1–31 October, and the meter reads are actual. The November bill is a different month, and its day and night reads are estimated. One key such as `elec.bill.total_usd` would keep only the latest bill. Ask for October after November arrives, and the answer is the wrong month, or an estimate spoken as a measurement.

The same wipe hits the cover rule. On 14 October Nell says every product, glass included, keeps two weeks. On 11 November she says glass has no cover target. The later sentence is not a correction of a typo. Both were said. The assistant has to show both.

"If a file does not give a value, keep the last one, so the assistant can always answer" fills a silence with an old number. On 17 November Imre says he does not yet know how many litres a day the fouled RO unit can support. The September gas bill is missing. The answer there is that the store does not have it.

`date` in the draft is the day the file arrived. The October bill arrived on 5 November and covers 1–31 October. A question about October has to use the period on the bill, not the day Tomas received it.

The row also needs the speaker, the place in the file, and a status. Without those, a duplicated production order is counted twice, the pilot's "one third" saving is spoken as a measurement, and an estimated meter read looks like an actual one.
