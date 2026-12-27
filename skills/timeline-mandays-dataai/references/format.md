# .xlsx format - the ICS low-level timeline shape

Match the house format (confirmed from Sido Muncul, HungryHub, Erajaya, Surya Semesta, Ucoal,
Durian Pay, ABM and the other references). `scripts/build_timeline.py` writes it for you.

## Layout

Rows 1-2: title and a subtitle line (platform, region, type, total duration).
Header (2 rows): `NO | TASK LIST | RACI (ICS, Customer) | Timeline (Week) | Architect (Days) | Engineer (Days)`.
With a principal co-delivering (for example Databricks), add a third RACI column.
When a per-role rate card is agreed, the day columns become one column per role.

## Phases, activities and numbering

- **Phase row** = whole number (0, 1, 2 ...), title only, shaded. **No RACI, no week, no mandays on the phase row.**
- **Activity row** = decimal number (3.1, 3.2 ...), RACI on every row. ICS-led = `RA / CI`; customer-led (approval, UAT, go-live in the customer environment) = `CI / RA`; customer executes and ICS advises = `C / RA`. Exactly one Accountable per row.
- Phase 0 = **Prerequisites**, phase 1 = **Initial Phase**.

## Timeline (Week) column - filled for every activity

- Prerequisites = `0`. Initial Phase and Provision Infrastructure = `1` (or `1-2` for 15+ services).
- Other activities show the week in which they are done, for example `2`, `3`, or a range `2-4` when the work spans weeks.
- Activities of one **phase** share ONE merged Timeline cell (Prerequisites 4 rows = `0`, Initial Phase 7 rows = `1`, Provision Infrastructure 15 rows = `1`, Source Connectivity 5 rows = `1-2`). A range like `2-3` is allowed when the phase spans weeks.
- **Weeks must be sequential (waterfall):** a phase never starts before the previous phase ends (`2-3` then `3-4`; never `2-3` then `1-2`), even if the work overlaps in the field.
- The **Total row** shows the total number of weeks (as in the references), and a line below says "Total duration: N weeks (about X months), counted from the kickoff meeting".
- Counted from the kickoff meeting; week 0 is not delivery effort. Use real dates instead of week numbers only when the engagement asks for a dated plan (then weekdays only, skip Indonesian public holidays).

## Mandays (Architect / Engineer)

- Written **on the activity rows**, never on the phase row. Activities that share one value are **merged**; the number sits in the merged cell. (If a viewer cannot merge, put the value on the top activity.)
- **Prerequisites carry no mandays** (pre-sales work, not charged).
- **Minimum 0.5; every value is a multiple of 0.5.**
- Blank cell = that role is not involved (do not write 0).

## Bottom blocks (in order)

1. **Total** row: total weeks, SUM of Architect days, SUM of Engineer days (live formulas).
2. **Note** (verbatim): minimum chargeable period is half a day; working hours 09:00-18:00 Monday-Friday excluding public holidays; out of working hours and Saturday x 1.5; Sunday x 2; mandays indicative, final in the SoW.
3. **Assumptions**: every guess made because the assessment did not say (pipeline count, streaming or not, connectivity method, BI tool ...).
4. **Rate card**: `No | Title | Unit | Rate /Day | Mandays | Total`, Technical Architect Rp 4,400,000 and Engineer Rp 3,200,000 with live formulas, Subtotal, PM (+30%), **GRAND TOTAL**.

## Hygiene

- Alignment: the numbers in column A (phase numbers 0, 1, 2 ... and activity numbers 0.1, 1.1 ...), the Timeline cells and the mandays cells are all **centered**, never right-aligned.
- Instrument-style simple formatting: red header, shaded phase rows, thin borders, wrapped task text, frozen header.
- Keep formulas native (SUM, products) so the file stays editable.
- Currency cells `"Rp" #,##0`.
- Avoid array formulas such as `MEDIAN(IF(...))`; other viewers evaluate them badly.
