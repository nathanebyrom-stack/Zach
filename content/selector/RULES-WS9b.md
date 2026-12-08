# WS9b: selector rules

**Rules reflect Nathan's answers to the selector decision pack (REC-ALL, Mon 7 Dec 2026). They screen on published peak figures only. They are not validated engineering logic. Nathan signs off the selector (8 Dec 2026, on Dave Ogden's authority; replaces N8e = A). Agreed between Nathan and Dave: the selector is a call to action and a guide. Nothing is sold from the website; every result leads to a consultation. Work in progress, to be updated after launch.**

Date: 2026-12-01 · Zach, seated by the AOE v2 build loop (run 9). Updated 2026-12-07 for Nathan's REC-ALL answers.
Inputs: Nathan's V2 Prototype Specification and Technical Handover (Drive), `content/selector/selector-data.json` (v0.1.0, WS9a), `content/selector/REPORT-WS9a.md`.

The Handover says an engineer must approve every result. Nothing here replaces that. These rules screen against published figures and send everything on to a person.

---

## 1. The key decision: no result is stronger than "for specialist review"

The data holds **peak capacity, maximum radius and vertical stroke** only. No load curves, no capacity at a given radius, no tooling allowance, centre-of-gravity limits, mounting options, movement options or ATEX ratings (selector-data.json `gaps`).

A model's peak capacity may only apply close in, so passing on peak capacity and on maximum radius does **not** show that it can carry the load at that radius. Without load curves, the selector can't support the Handover's "one or two options".

**Decision (Nathan, S1 = A, 7 Dec 2026):** the strongest result is **Candidates for specialist review**. The V2 "Leading options" state is defined (§5.5) but **switched off** until manufacturer load curves are in the data and Nathan has approved the logic. Every candidate list carries the specialist-review label and the fixed caveat.

---

## 2. Inputs

| # | Input | Type / unit | Valid | Required | Invalid → |
|---|---|---|---|---|---|
| I1 | Load mass | number, kg | > 0 and ≤ `INPUT_MAX_KG` | Yes (no "unknown") | CHECK |
| I2 | Tooling mass | number, kg, **or** "Unknown" | ≥ 0 (0 = "no tooling", known) and ≤ `INPUT_MAX_KG` | Yes: a number or "Unknown" | CHECK |
| I3 | Required radius | number, m, **or** "Unknown" | > 0 and ≤ `INPUT_MAX_M` | Yes: a number or "Unknown" | CHECK |
| I4 | Vertical travel | number, m, **or** "Unknown" | > 0 and ≤ `INPUT_MAX_M` | Yes: a number or "Unknown" | CHECK |
| I5 | Mounting | one of: Floor · Fixed overhead · Travelling rail · Mobile | one option | Yes | CHECK |
| I6 | Movement | one of: Lift · Lift and rotate · Tilt | one option | Yes | CHECK |
| I7 | Environment | one of: Standard · Explosive (ATEX) · Other specialist | one option | Yes | CHECK |
| I8 | Headroom restricted | Yes / No | one option | Yes | CHECK |
| I9 | Centre of gravity | Known, centred · Off-centre · Unknown | one option | Yes | CHECK |

**Number parsing (I1–I4).** Trim spaces. Accept digits with at most one full stop as the decimal point (`2.1`, `365`, `0.5`). A trailing full stop is accepted: `2.` reads as 2 (Nathan, R7 = A, 7 Dec 2026). Reject commas (`2,1` and `1,000`: the error is COMMA), signs other than a leading minus (a minus is parsed, then fails the range check), letters, exponents, `NaN`, `Infinity` and blank. Metres convert to millimetres as `round(m × 1000)`, rounding halves up to match the published mm (selector-data.json `other.*_mm_as_published`).

**Parameters (decided by Nathan, R3 = A, 7 Dec 2026; settings, not facts):**
- `INPUT_MAX_KG` = 50,000 kg. Above this the entry is treated as a typo (CHECK, TOO_LARGE). Anything between the range maximum and this cap is a real but heavy load, so it goes to SPECIALIST (OVERLOAD).
- `INPUT_MAX_M` = 50 m, for radius and travel. Same reasoning.

---

## 3. Screening (published fields only)

Fields used, per model: `capacity_kg`, `other.radius_mm_as_published`, `other.vertical_stroke_mm_as_published`. Nothing else.

1. **Screening mass** `M = load + tooling`. If tooling is "Unknown", `M = load`, which is a **lower bound only**. Unknown tooling is never taken as zero: it adds flag TOOLING_UNKNOWN, which makes the result at best CONDITIONAL. Customers are told the list may shrink.
2. **Range limits** are calculated from the data at run time, not hard-coded: `MAX_CAP` = the highest `capacity_kg` (today 1,000 kg, ATISmirus 800); `MAX_R` = the highest published radius (today 5,000 mm, ATISacer 150); `MAX_V` = the highest published stroke (today 2,250 mm).
3. **Candidate pool** = models with published radius **and** stroke. ATISlinear (both null) is never in the candidate list. It goes in the Linear panel (§6).
4. A model **passes** when all three of these hold: `capacity_kg ≥ M`; `radius_mm ≥ R` (skipped if radius is unknown); `stroke_mm ≥ V` (skipped if travel is unknown). Being exactly at the limit counts as a pass; NEAR_LIMIT is set only by the rule below.
5. **No interpolation.** No capacity-at-radius figure is calculated, shown or implied. The unsourced Handover figures ("radius m", "capacity at max radius") are not used (REPORT-WS9a).
6. Every family is screened the same way. In the V2 prototype Acer and Ferax went to technical review. Here every candidate is "for specialist review" anyway, so treating them separately adds nothing. **Decided:** all families screened the same (Nathan, R2 = A, 7 Dec 2026).

**NEAR_LIMIT (per candidate). Setting, not a fact:** set it when `M > NEAR_CAP × capacity_kg` or `R > NEAR_RAD × radius_mm`. `NEAR_CAP` = 0.80 and `NEAR_RAD` = 0.90 (Nathan, R3 = A, 7 Dec 2026). No extra capacity margin. It only changes the sort order and adds a line. It never removes a candidate.

---

## 4. Triggers

**Input flags** (any one makes the result CONDITIONAL; candidates are still shown):

| Flag | When |
|---|---|
| TOOLING_UNKNOWN | I2 = Unknown |
| RADIUS_UNKNOWN | I3 = Unknown (capacity and travel only are screened) |
| TRAVEL_UNKNOWN | I4 = Unknown |
| COG_UNKNOWN | I9 = Unknown |
| HEADROOM | I8 = Yes (no height data in source) |
| MOVE_ROTATE | I6 = Lift and rotate (rotation per model not in source) |
| MOVE_TILT | I6 = Tilt (tilt per model not in source) |

**Specialist reasons** (any one makes the result SPECIALIST; no candidate list):

| Reason | When |
|---|---|
| ENV_ATEX | I7 = Explosive (ATEX) |
| ENV_OTHER | I7 = Other specialist |
| MOUNT_RAIL | I5 = Travelling rail |
| MOUNT_MOBILE | I5 = Mobile |
| OVERLOAD | `M > MAX_CAP` |
| BEYOND_REACH | `R > MAX_R` |
| TRAVEL_BEYOND | `V > MAX_V` |
| COG_OFF_CENTRE | I9 = Off-centre (Nathan, R4 = A, 7 Dec 2026: straight to a specialist, no candidates) |
| NO_SINGLE_MATCH | none of the above, but no model passes all of step 4 |

All reasons that apply are listed, not just the first.

---

## 5. Result states

Order of precedence: **CHECK → SPECIALIST → CONDITIONAL → CANDIDATES**.

1. **CHECK** — any input invalid (§2). No screening runs. Field errors are shown on the fields.
2. **SPECIALIST** — any specialist reason applies. No candidates are shown. The reasons are listed, then the consultation CTA. The Linear panel shows when §6 holds.
3. **CONDITIONAL** — at least one model passes and at least one input flag is set. Candidates are shown under the conditional label, with every flag listed above the list.
4. **CANDIDATES** — at least one model passes and no input flags are set. Candidates are shown under the specialist-review label.
5. **LEADING** (V2 "Leading options", max 2) — **disabled**. It needs load curves and Nathan's approval. If it is ever switched on, it still carries "a specialist confirms".

**Sort** (V2 spec: review status, then peak capacity): candidates without NEAR_LIMIT first, then those with it. Within each group, `capacity_kg` ascending, so the closest match comes first. **Decided:** sort as drafted (Nathan, R1 = A, 7 Dec 2026). Ties are broken by model name.
**Display:** first `DISPLAY_TOP` candidates, with a "show all" toggle (V2 spec). `DISPLAY_TOP` = 3 (Nathan, R3 = A, 7 Dec 2026).

---

## 6. ATISlinear panel

Shown separately (V2 spec: "a specialist overhead option") when **all** of these hold: I7 = Standard; I5 = Fixed overhead **or** Travelling rail (Linear is an overhead-rail product, selector-data.json); and `M ≤ 800` (its published `capacity_kg`; internal logic only). If tooling is unknown, TOOLING_UNKNOWN shows on the panel as well. The panel never shows a capacity, radius or stroke figure (Nathan, N8d = B, 7 Dec 2026: "specialist assessment" only), and Linear never counts as a candidate.

---

## 7. Customer-facing wording (fixed)

Humanized (Dave Ogden profile), then slop-gated: 5/5 clean. COG_OFF_CENTRE and the Linear panel message were revised on 7 Dec 2026 (REC-ALL), re-run through humanize (no change) and slop-gate (5/5), and checked by Edie (`claude/edie/reviews/2026-12-07-aoe-v2-rec-all-selector-words.md`). Never "suitable", never a safe-working-load claim, no phone.

**Always visible, unchanged:** "This is a guide. Speak to a consultant to find out more."

| Key | Text |
|---|---|
| CANDIDATES label | Candidates for specialist review |
| CANDIDATES message | On published capacity, radius and stroke, these are worth a closer look. But the published capacity is a maximum, not the capacity at your radius. A specialist has to check your job before anything is decided. |
| CONDITIONAL label | Candidates for specialist review, with details missing |
| CONDITIONAL message | These models could be worth a look, but we're missing some details. Treat the list as a starting point. A specialist has to check your job before anything is decided. |
| SPECIALIST label | Specialist consultation |
| SPECIALIST message | This one needs a proper conversation, not a selector. Book a free consultation and we'll go through it with you. |
| CHECK label | Check your inputs |
| CHECK message | Something in the form doesn't look right. Check the highlighted fields and try again. |
| OVERLOAD | Your total load is above the highest published capacity in the range. |
| BEYOND_REACH | Your radius is beyond the longest published reach in the range. |
| TRAVEL_BEYOND | Your vertical travel is beyond the longest published stroke in the range. |
| NO_SINGLE_MATCH | No single model covers your load, radius and travel on published figures. |
| ENV_ATEX | Explosive atmospheres need equipment specified for them. We don't hold explosive-atmosphere (ATEX) data for these models, so we won't guess. |
| ENV_OTHER | Specialist environments are one for a consultant to check. |
| MOUNT_RAIL | On a travelling rail, the whole layout needs looking at, not just the manipulator. |
| MOUNT_MOBILE | Mobile set-ups are one for a consultant to look at. |
| TOOLING_UNKNOWN | Tooling weight unknown. The tooling adds to the load, so this list may get shorter once we know it. |
| COG_UNKNOWN | Centre of gravity unknown. Where the weight sits matters, and we can't check it here. |
| COG_OFF_CENTRE | Off-centre load. A specialist needs to check where the weight sits on the tooling. |
| RADIUS_UNKNOWN | Radius unknown. We haven't checked reach. |
| TRAVEL_UNKNOWN | Vertical travel unknown. We haven't checked stroke. |
| HEADROOM | Restricted headroom. We'd need to check the height you've got. |
| MOVE_ROTATE | Rotating the load isn't covered by the published figures. That needs confirming. |
| MOVE_TILT | Tilting the load isn't covered by the published figures. That needs confirming. |
| NEAR_LIMIT | Close to its published maximum. |
| Linear panel label | Specialist overhead option: ATISlinear |
| Linear panel message | Runs on linear guides from an overhead rail. ATIS doesn't publish a radius or stroke for it, so it has to be sized for your job. |
| Error NOT_NUMBER | Enter a number, for example 365. |
| Error NOT_POSITIVE | Enter a number above zero. |
| Error NEGATIVE_TOOLING | Tooling weight can't be below zero. If there's no tooling, enter 0. |
| Error COMMA | Use a full stop for decimals, for example 2.1. |
| Error TOO_LARGE | That's more than this guide can screen. If it's right, book a free consultation. |
| Error REQUIRED | Please choose an option. |
| CTA | Book a free consultation · Or email davidogden@aoeengineering.com |

---

## 8. Acceptance tests

Model figures used (selector-data.json; capacity kg / radius mm / stroke mm): Mirus 80 115/3,100/1,500 · Mirus 100 180/4,000/2,250 · Mirus 200 260/3,250/2,250 · Mirus 300 440/4,400/2,250 · Mirus 500 600/4,000/2,100 · Mirus 800 1,000/4,200/2,250 · Acer 55 55/4,000/1,600 · Acer 80 95/4,100/1,800 · Acer 150 150/5,000/1,800 · Ferax 80/4,000/1,500 · Linear 800/–/–.
Unless stated: Environment Standard, Movement Lift, Headroom No, CoG Known centred. Parameters as decided by Nathan (R3 = A: `NEAR_CAP` 0.80, `NEAR_RAD` 0.90, `DISPLAY_TOP` 3). Order = sort order (§5); "near" = NEAR_LIMIT. All results were worked out from the data with a throwaway script and agree with the hand working.

| # | Input | Working | Expected state · candidates (order) · panel |
|---|---|---|---|
| T01 Handover demo | 365 kg, tooling Unknown, 2.1 m, 1.5 m, Fixed overhead, Lift and rotate, CoG Unknown | M = 365 (lower bound). Cap ≥ 365: Mirus 300, 500, 800 (Linear goes to the panel). Radius 2,100 and stroke 1,500 within all three. Mirus 300: 365/440 = 83% > 80%, so near. | **CONDITIONAL**; flags TOOLING_UNKNOWN, COG_UNKNOWN, MOVE_ROTATE · Mirus 500, Mirus 800, Mirus 300 (near) · Linear panel shown (365 ≤ 800) with TOOLING_UNKNOWN |
| T02 Overload | 1,050 kg, tooling 0, 2.0 m, 1.0 m, Floor | M 1,050 > MAX_CAP 1,000 | **SPECIALIST** · OVERLOAD · none |
| T03 Overload boundary | 1,000 kg, tooling 0, 2.0 m, 1.0 m, Floor | Mirus 800: 1,000 ≥ 1,000, passes; 100% > 80%, so near | **CANDIDATES** · Mirus 800 (near) |
| T04 Tooling counted | 990 kg, tooling 20, 2.0 m, 1.0 m, Floor | M = 1,010 > 1,000 | **SPECIALIST** · OVERLOAD |
| T05 Beyond reach | 100 kg, tooling 10, 5.2 m, 1.0 m, Floor | R 5,200 > MAX_R 5,000 | **SPECIALIST** · BEYOND_REACH |
| T06 Reach boundary | 100 kg, tooling 10, 5.0 m, 1.0 m, Floor | M 110. Cap ≥ 110: Mirus 80–800, Acer 150. Only Acer 150 has radius ≥ 5,000. 5,000/5,000 > 90%, so near | **CANDIDATES** · Acer 150 (near) |
| T07 No single match | 500 kg, tooling 0, 4.5 m, 1.0 m, Floor | Cap ≥ 500: Mirus 500 (4,000), Mirus 800 (4,200); both radii < 4,500. 4,500 ≤ MAX_R | **SPECIALIST** · NO_SINGLE_MATCH |
| T08 Travel beyond | 100 kg, tooling 0, 2.0 m, 2.5 m, Floor | V 2,500 > MAX_V 2,250 | **SPECIALIST** · TRAVEL_BEYOND |
| T09 Off-centre | 150 kg, tooling 20, 3.0 m, 1.2 m, Floor, CoG Off-centre | Off-centre is a specialist reason (R4 = A), so no candidate list, even though models would pass on published figures | **SPECIALIST** · COG_OFF_CENTRE · none |
| T10 Restricted headroom | 60 kg, tooling 5, 2.5 m, 1.0 m, Fixed overhead, Headroom Yes | M 65. Fails: Acer 55 (55 kg). Ferax 65/80 = 81%, near; no radius near (2,500/3,100 = 81%) | **CONDITIONAL**; HEADROOM · Acer 80, Mirus 80, Acer 150, Mirus 100, 200, 300, 500, 800, Ferax (near) · Linear panel shown |
| T11 Explosive | 200 kg, tooling 20, 2.0 m, 1.0 m, Floor, Explosive (ATEX) | Environment trigger | **SPECIALIST** · ENV_ATEX · no panel |
| T12 Other specialist env. | 80 kg, tooling 0, 2.0 m, 1.0 m, Floor, Other specialist | Environment trigger | **SPECIALIST** · ENV_OTHER |
| T13 Unknowns | 120 kg, tooling Unknown, radius Unknown, travel Unknown, Floor, CoG Unknown | Capacity screen only. Cap ≥ 120: Acer 150, Mirus 100–800 (Mirus 80 at 115 fails). Acer 150 at 120/150 = 80%, not > 80%, so not near | **CONDITIONAL**; TOOLING_UNKNOWN, RADIUS_UNKNOWN, TRAVEL_UNKNOWN, COG_UNKNOWN · Acer 150, Mirus 100, 200, 300, 500, 800 |
| T14 Travelling rail | 300 kg, tooling 30, 2.0 m, 1.5 m, Travelling rail | Mounting trigger. M 330 ≤ 800 | **SPECIALIST** · MOUNT_RAIL · Linear panel shown |
| T15 Mobile | 50 kg, tooling 5, 2.0 m, 1.0 m, Mobile | Mounting trigger | **SPECIALIST** · MOUNT_MOBILE · no panel |
| T16 Linear only | 700 kg, tooling Unknown, 4.3 m, 1.5 m, Fixed overhead | Cap ≥ 700: Mirus 800 only, radius 4,200 < 4,300 | **SPECIALIST** · NO_SINGLE_MATCH · Linear panel shown with TOOLING_UNKNOWN |
| T17 Tilt | 40 kg, tooling 10, 3.5 m, 1.0 m, Floor, Tilt | M 50. Radius fails: Mirus 80 (3,100), Mirus 200 (3,250). Acer 55 50/55 = 91%, near | **CONDITIONAL**; MOVE_TILT · Ferax, Acer 80, Acer 150, Mirus 100, 300, 500, 800, Acer 55 (near) |
| T18 All known, clean | 200 kg, tooling 30, 3.0 m, 2.0 m, Floor | M 230. Pass: Mirus 200, 300, 500, 800. Mirus 200 230/260 = 88% and 3,000/3,250 = 92%, near | **CANDIDATES** · Mirus 300, 500, 800, 200 (near) |
| X2b Trailing full stop | 200., tooling 30, 3., 2., Floor | "200." = 200, "3." = 3, "2." = 2 (R7 = A); same as T18 | **CANDIDATES** · Mirus 300, 500, 800, 200 (near) |
| T19 Invalid: negative | load −5 | fails > 0 | **CHECK** · NOT_POSITIVE on load |
| T20 Invalid: zero | load 0; or radius 0; or travel 0 | fails > 0 | **CHECK** · NOT_POSITIVE |
| T21 Invalid: text | load "abc"; blank load; "NaN"; "1e3" | not a number | **CHECK** · NOT_NUMBER |
| T22 Invalid: comma | radius "2,1"; load "1,000" | comma | **CHECK** · COMMA |
| T23 Invalid: absurd | load 999,999 kg; radius 100 m | > INPUT_MAX | **CHECK** · TOO_LARGE |
| T24 Heavy but plausible | load 5,000 kg, tooling 0, 2.0 m, 1.0 m, Floor | ≤ INPUT_MAX_KG, > MAX_CAP | **SPECIALIST** · OVERLOAD (not CHECK) |
| T25 Invalid: tooling | tooling −10 | < 0 | **CHECK** · NEGATIVE_TOOLING |
| T26 Missing option | mounting not chosen | required | **CHECK** · REQUIRED |
| T27 Multiple reasons | 1,200 kg, tooling 0, 6.0 m, 1.0 m, Mobile, ATEX | all apply | **SPECIALIST** · ENV_ATEX, MOUNT_MOBILE, OVERLOAD, BEYOND_REACH (all listed) |
| T28 Mobile layout | any | n/a | **Belongs to WS9c** (layout and accessibility: stacking, caveat always visible, CTA reachable at 320 px). Not a rules test. |

On every result: the caveat is visible, no capacity-at-radius figure appears, and the words "suitable" and "safe working load" never appear.

---

## 9. Questions answered by Nathan (REC-ALL, Mon 7 Dec 2026)

Carried from REPORT-WS9a:
- **W1.** Acer 80 = 95 kg. **Answered: N8a = A**, confirmed.
- **W2.** Load curves and tooling allowances from Dave or ATIS. **Answered: N8b = A.** Open action, not a rule: Leo drafts the load-curve request for Nathan's approval. Until curves are in the data, nothing in these rules changes.
- **W3.** Any source for the Mirus "radius" and "capacity at max radius" figures. **Answered: N8c = A**; the unsourced figures stay out (§3.5).
- **W4.** ATISlinear: show 800 kg, or "specialist assessment" only. **Answered: N8d = B**, no figure in the selector; "specialist assessment" only (§6, §7).
- **W5.** Who signs off selector results. **Answered: Nathan** (8 Dec 2026, on Dave Ogden's authority; replaces N8e = A, Dave).

From this draft:
- **Q1.** Sort order. **Answered: R1 = A**, capacity ascending as drafted.
- **Q2.** Acer and Ferax "technical review" split. **Answered: R2 = A**, all families screened the same.
- **Q3.** Parameters. **Answered: R3 = A**: `INPUT_MAX_KG` 50,000; `INPUT_MAX_M` 50; `NEAR_CAP` 0.80; `NEAR_RAD` 0.90; `DISPLAY_TOP` 3; no extra capacity margin.
- **Q4.** Off-centre load. **Answered: R4 = A**, straight to SPECIALIST with no candidates (§4, T09).
- **Q5.** No result stronger than candidates for specialist review. **Answered: S1 = A.**

Also accepted in the same pack: R5, R6 (radius hint used now; Dave may correct it later), R7 (`2.` reads as 2, §2), R8, R9 (no extra consent line), R10, R11.
